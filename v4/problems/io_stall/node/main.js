// io_stall (Node.js): append 4 KB and fsync every 5 ms with the synchronous calls (so the event
// loop thread itself blocks), reporting how long each write+fsync took. See ../problem.sh.
// V4_BUFFERED=1 (batch 4, writeback_throttle): 1 MB per write, no fsync, every 1 ms (up to ~1 GB/s of dirty pages),
// at positions cycling over 256 MB so the file stays that size. Unset: the io_stall/fsync behaviour above, unchanged.
const fs = require('fs');
const BUFFERED = process.env.V4_BUFFERED === '1';
const fd = fs.openSync('/mnt/v4io/node.dat', BUFFERED ? 'w' : 'a');
const buf = Buffer.alloc(BUFFERED ? (1 << 20) : 4096, 'x');
const STEP = BUFFERED ? 1 : 5;
let pos = 0;
const now = () => Number(process.hrtime.bigint()) / 1e6;    // ms
let ops = 0, sum = 0, mx = 0, next = now(), report = next + 1000;
function op() {
  const t0 = now();
  if (BUFFERED) { fs.writeSync(fd, buf, 0, buf.length, pos); pos = (pos + buf.length) % (256 << 20); }
  else { fs.writeSync(fd, buf); fs.fsyncSync(fd); }
  const d = now() - t0;
  ops++; sum += d; mx = Math.max(mx, d);
  if (now() >= report) {
    console.log(`stats ops=${ops} op_avg_ms=${(ops ? sum / ops : 0).toFixed(3)} op_max_ms=${mx.toFixed(3)}`);
    ops = sum = mx = 0;
    report += 1000;
    if (now() > report) report = now() + 1000;
  }
  next += STEP;
  if (now() > next) next = now();
  setTimeout(op, Math.max(0, next - now()));
}
op();
