// fsync_storm (Node.js, synchronous calls on the event loop). See ../problem.sh.
const fs = require('fs');
const flag = process.env.V4_FLAG || '/dev/shm/v4_fault';
const fd = fs.openSync('/mnt/v4io/node.log', 'a');
const rec = Buffer.concat([Buffer.alloc(255, 'r'), Buffer.from('\n')]);
const now = () => Number(process.hrtime.bigint()) / 1e6;
let lat = [], fsyncs = 0, fault = 0, next = now(), lastSync = next, report = next + 1000;
function op() {
  const t0 = now();
  fs.writeSync(fd, rec);
  if (fault || t0 - lastSync >= 1000) { fs.fdatasyncSync(fd); fsyncs++; lastSync = t0; }
  lat.push(now() - t0);
  if (now() >= report) {
    lat.sort((a, b) => a - b);
    console.log(`stats writes=${lat.length} fsyncs=${fsyncs} write_p99_ms=${(lat.length ? lat[Math.floor(lat.length * 99 / 100)] : 0).toFixed(3)} fault=${fault}`);
    lat = []; fsyncs = 0;
    report += 1000;
    if (now() > report) report = now() + 1000;
    fault = fs.existsSync(flag) ? 1 : 0;
  }
  next += 2;
  if (now() > next) next = now();
  setTimeout(op, Math.max(0, next - now()));
}
op();
