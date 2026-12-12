// svc (Node.js, one event loop for the server and the client). See ../README.md.
// No zombie_procs (libuv waits for every child) and no thread_leak (a worker thread is a whole
// JavaScript engine; a leak of them exhausts memory long before anything else).
// spin_loop and slow_accept block the event loop, so in Node they stop the whole program.
const net = require('net');
const fs = require('fs');
const { spawn } = require('child_process');
const FLAG = process.env.V4_FLAG || '/dev/shm/v4_fault';
const PORT = +(process.env.V4_PORT || 9100);
const BACKLOG = +(process.env.V4_BACKLOG || 128);
const WORK_US = +(process.env.V4_WORK_US || 100);
const CHURN = process.env.V4_CHURN === '1';
const RETRY = process.env.V4_RETRY === '1';
const READ = process.env.V4_READ_FILE;
const readFd = READ ? fs.openSync(READ, 'r') : null;
const readSize = READ ? fs.fstatSync(readFd).size : 0;
const BIG = Buffer.alloc(1 << 20, 'x');
const HOST = process.env.V4_HOST || '127.0.0.1';     // looked up on every new connection (batch 4: wrong_dns)
const TMP = process.env.V4_TMP_DIR || null;           // every 10th request: a small temp file (batch 4: inode_full)
const FILES = fs.readdirSync('/usr/share/doc').sort().map((d) => `/usr/share/doc/${d}/copyright`)
  .filter((p) => { try { fs.accessSync(p, fs.constants.R_OK); return true; } catch (e) { return false; } });
const SLEEP_MS = +(process.env.V4_SERVER_SLEEP_MS || 0);   // batch 5: the server sleeps this long in every request
const STUCK = process.env.V4_STUCK;                       // batch 5: fifo or child, used only under the word stuck_call
const FIFO = process.env.V4_FIFO || '/dev/shm/v4_fifo';
const LOCK = process.env.V4_LOCK_FILE;                    // batch 5: worker i holds <path>.<i> around every request
const scanBuf = Buffer.alloc(4096);
const now = () => Number(process.hrtime.bigint()) / 1e6;
const sleepSync = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
let mode = '';
const c = { reqs: 0, errs: 0, calls: 0, accepted: 0, open: 0, nth: 0, opens: 0, ferrs: 0, tmpn: 0, lockw: 0, watchn: 0, watcherrs: 0 };
const WATCH = process.env.V4_WATCH_DIR;                   // T0.8 J6: an inotify watch (fs.watch) on a new file every 10th request
const watchers = [];
// T0.8 J7: V4_UDP=1 - a numbered UDP stream to port+2 (100 datagrams of 512 bytes every 50 ms); the receiver counts
// gaps (udp_lost); the word small_rcvbuf sets its buffer to 4 KB
const dgram = require('dgram');
let udpRs = null, udpBound = false, smallOn = false;
c.udplost = 0;
if (process.env.V4_UDP === '1') {
  udpRs = dgram.createSocket('udp4');
  let expect = -1;
  udpRs.on('message', (m) => { if (m.length < 4) return; const s = m.readUInt32LE(0); if (expect >= 0 && s > expect) c.udplost += s - expect; expect = s + 1; });
  udpRs.bind(PORT + 2, '127.0.0.1', () => { udpBound = true; });
  const out = dgram.createSocket('udp4');
  let seq = 0;
  setInterval(() => { for (let i = 0; i < 100; i++) { const b = Buffer.alloc(512); b.writeUInt32LE(seq >>> 0, 0); seq = (seq + 1) >>> 0; out.send(b, PORT + 2, '127.0.0.1'); } }, 50);
}
let lat = [];
const leaked = [];
const readBuf = Buffer.alloc(65536);

function spinUs(us) { const t0 = now(); while ((now() - t0) * 1000 < us) { } }
function work(done) {
  c.calls++;
  spinUs(WORK_US);
  if (readFd !== null) fs.readSync(readFd, readBuf, 0, 65536, Math.floor(Math.random() * (readSize / 65536)) * 65536);
  if (TMP && c.tmpn++ % 10 === 0) {
    const p = `${TMP}/svc_${process.pid}_${c.tmpn - 1}.tmp`;
    try { fs.writeFileSync(p, '0123456789abcdef'); fs.unlinkSync(p); } catch (e) { c.ferrs++; }
  }
  if (WATCH && c.watchn++ % 10 === 0) {
    const p = `${WATCH}/w_${process.pid}_${c.watchn - 1}`;
    try {
      fs.writeFileSync(p, '');
      const w = fs.watch(p);   // one inotify watch; close() removes it
      w.on('error', () => {});
      if (mode === 'inotify_leak') watchers.push(w); else { w.close(); fs.unlinkSync(p); }
    } catch (e) { c.watcherrs++; try { fs.unlinkSync(p); } catch (e2) { } }
  }
  if (mode === 'file_scan' && FILES.length) {
    try { const fd = fs.openSync(FILES[c.nth++ % FILES.length], 'r'); fs.readSync(fd, scanBuf, 0, 4096, 0); fs.closeSync(fd); } catch (e) { }
    c.opens++;
  }
  if (mode === 'spin_loop') spinUs(2000);
  else if (mode === 'fd_leak' && ++c.nth % 10 === 0) leaked.push(fs.openSync('/etc/passwd', 'r'));
  const ms = (mode === 'slow_server' ? 30 : 0) + SLEEP_MS;   // a timer, so the event loop stays free
  if (ms) setTimeout(done, ms); else done();
}

const server = net.createServer((s) => {
  c.open++;
  let buf = '';
  s.on('data', (d) => {
    buf += d.toString('latin1');
    let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, i); buf = buf.slice(i + 1);
      if (line[0] === 'R') {
        let n = parseInt(line.slice(1), 10);
        if (!(n > 0 && n <= BIG.length)) n = 1024;
        work(() => { if (!s.destroyed) s.write(BIG.subarray(0, n)); });
      } else if (line.startsWith('GET')) s.write(BIG);
    }
  });
  s.on('error', () => {});
  s.on('close', () => c.open--);
});
server.on('connection', () => { c.accepted++; if (mode === 'slow_accept') sleepSync(20); });
server.listen({ port: PORT, host: '0.0.0.0', backlog: BACKLOG });

// The client: one connection per worker, kept alive unless churning.
function dial(port) {
  return new Promise((ok, bad) => {
    const s = net.connect({ port, host: HOST });
    const t = setTimeout(() => { s.destroy(); bad(new Error('connect timeout')); }, 3000);
    s.once('connect', () => { clearTimeout(t); ok(s); });
    s.once('error', (e) => { clearTimeout(t); bad(e); });
  });
}
function request(s, timeoutMs) {
  return new Promise((ok, bad) => {
    let got = 0;
    const onData = (d) => { got += d.length; if (got >= 1024) { end(); ok(); } };
    const onErr = () => { end(); bad(new Error('closed')); };
    const t = setTimeout(() => { end(); bad(new Error('timeout')); }, timeoutMs);
    function end() { clearTimeout(t); s.off('data', onData); s.off('error', onErr); s.off('close', onErr); }
    s.on('data', onData); s.on('error', onErr); s.on('close', onErr);
    s.write('R 1024\n');
  });
}
// One blocking call with no timeout. fs.open waits in the thread pool, so the stats line keeps printing.
function block() {
  return new Promise((r) => {
    if (STUCK === 'fifo') fs.open(FIFO, 'r', (e, fd) => { if (e) r(); else fs.close(fd, r); });
    else if (STUCK === 'child') spawn('sleep', ['1000000'], { stdio: 'ignore' }).on('exit', r).on('error', r);
    else r();
  });
}
function takeLock(p) {
  return new Promise((r) => {
    const go = () => fs.open(p, 'wx', 0o644, (e, fd) => {
      if (!e) return fs.close(fd, r);
      if (e.code === 'EEXIST') c.lockw++;
      setTimeout(go, 10);
    });
    go();
  });
}
async function client(id) {
  let s = null, next = now(), stuck = false;
  for (;;) {
    if (mode !== 'stuck_call') stuck = false;   // block once each time the word is switched on
    else if (!stuck) { stuck = true; await block(); }
    next += 10;
    const d = next - now();
    if (d > 0) await new Promise((r) => setTimeout(r, d)); else next = now();
    if (LOCK) await takeLock(`${LOCK}.${id}`);
    const t0 = now();
    let ok = false;
    const badPort = mode === 'bad_port';   // a client set to the wrong port: drop the connection, dial where nothing listens
    if (badPort && s) { s.destroy(); s = null; }
    const short = mode === 'short_timeout';   // 5 ms per call and one attempt, even with V4_RETRY
    for (let i = 0; i < (RETRY && !short ? 4 : 1) && !ok; i++) {
      try {
        if (!s) s = await dial(badPort ? PORT + 1 : PORT);
        await request(s, short ? 5 : RETRY ? 20 : 3000);
        ok = true;
      } catch (e) { if (s) s.destroy(); s = null; }
    }
    if (LOCK) await new Promise((r) => fs.unlink(`${LOCK}.${id}`, r));
    if ((CHURN || mode === 'conn_churn') && s) { s.destroy(); s = null; }
    if (!ok) { c.errs++; continue; }
    c.reqs++;
    lat.push(now() - t0);
  }
}
setTimeout(() => { for (let i = 0; i < 4; i++) client(i); }, 300);

let tick = 0;
setInterval(() => {
  try { mode = fs.readFileSync(FLAG, 'utf8').trim(); } catch (e) { mode = ''; }
  if (udpBound && (mode === 'small_rcvbuf') !== smallOn) { smallOn = mode === 'small_rcvbuf'; udpRs.setRecvBufferSize(smallOn ? 4096 : 106496); }
  if (++tick % 10) return;
  lat.sort((a, b) => a - b);
  const p99 = lat.length ? lat[Math.floor(lat.length * 99 / 100)] : 0;
  console.log(`stats reqs=${c.reqs} p99_ms=${p99.toFixed(3)} errs=${c.errs} calls=${c.calls} calls_per_req=${(c.reqs + c.errs ? c.calls / (c.reqs + c.errs) : 0).toFixed(2)} accepted=${c.accepted} open_conns=${c.open} opens=${c.opens} file_errs=${c.ferrs} lock_waits=${c.lockw} watch_errs=${c.watcherrs} udp_lost=${c.udplost}`);
  lat = []; c.reqs = c.errs = c.calls = c.accepted = c.opens = c.ferrs = c.lockw = c.watcherrs = c.udplost = 0;
}, 100);
