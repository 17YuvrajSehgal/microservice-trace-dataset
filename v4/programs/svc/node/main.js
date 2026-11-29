// svc (Node.js, one event loop for the server and the client). See ../README.md.
// No zombie_procs (libuv waits for every child) and no thread_leak (a worker thread is a whole
// JavaScript engine; a leak of them exhausts memory long before anything else).
// spin_loop and slow_accept block the event loop, so in Node they stop the whole program.
const net = require('net');
const fs = require('fs');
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
const now = () => Number(process.hrtime.bigint()) / 1e6;
const sleepSync = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
let mode = '';
const c = { reqs: 0, errs: 0, calls: 0, accepted: 0, open: 0, nth: 0 };
let lat = [];
const leaked = [];
const readBuf = Buffer.alloc(65536);

function spinUs(us) { const t0 = now(); while ((now() - t0) * 1000 < us) { } }
function work(done) {
  c.calls++;
  spinUs(WORK_US);
  if (readFd !== null) fs.readSync(readFd, readBuf, 0, 65536, Math.floor(Math.random() * (readSize / 65536)) * 65536);
  if (mode === 'spin_loop') spinUs(2000);
  else if (mode === 'fd_leak' && ++c.nth % 10 === 0) leaked.push(fs.openSync('/etc/passwd', 'r'));
  if (mode === 'slow_server') setTimeout(done, 30); else done();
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
function dial() {
  return new Promise((ok, bad) => {
    const s = net.connect({ port: PORT, host: '127.0.0.1' });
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
async function client() {
  let s = null, next = now();
  for (;;) {
    next += 10;
    const d = next - now();
    if (d > 0) await new Promise((r) => setTimeout(r, d)); else next = now();
    const t0 = now();
    let ok = false;
    for (let i = 0; i < (RETRY ? 4 : 1) && !ok; i++) {
      try {
        if (!s) s = await dial();
        await request(s, RETRY ? 20 : 3000);
        ok = true;
      } catch (e) { if (s) s.destroy(); s = null; }
    }
    if ((CHURN || mode === 'conn_churn') && s) { s.destroy(); s = null; }
    if (!ok) { c.errs++; continue; }
    c.reqs++;
    lat.push(now() - t0);
  }
}
setTimeout(() => { for (let i = 0; i < 4; i++) client(); }, 300);

let tick = 0;
setInterval(() => {
  try { mode = fs.readFileSync(FLAG, 'utf8').trim(); } catch (e) { mode = ''; }
  if (++tick % 10) return;
  lat.sort((a, b) => a - b);
  const p99 = lat.length ? lat[Math.floor(lat.length * 99 / 100)] : 0;
  console.log(`stats reqs=${c.reqs} p99_ms=${p99.toFixed(3)} errs=${c.errs} calls=${c.calls} calls_per_req=${(c.reqs + c.errs ? c.calls / (c.reqs + c.errs) : 0).toFixed(2)} accepted=${c.accepted} open_conns=${c.open}`);
  lat = []; c.reqs = c.errs = c.calls = c.accepted = 0;
}, 100);
