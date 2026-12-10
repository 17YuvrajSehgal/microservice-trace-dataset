// gc_pause (Node.js, run with --max-old-space-size=256). See ../problem.sh.
// The live set is made of plain JavaScript arrays (on the V8 heap; Buffers would live outside it).
const fs = require('fs');
const flag = process.env.V4_FLAG || '/dev/shm/v4_fault';
const target = +(process.env.LIVE_MB_node || 190);
const now = () => Number(process.hrtime.bigint()) / 1e6;
let tickMax = 0, next = now() + 10;
function tick() {                                   // wants to run every 10 ms; measures how late it is
  const late = now() - next;
  if (late > tickMax) tickMax = late;
  next += 10;
  if (now() > next) next = now() + 10;
  setTimeout(tick, Math.max(0, next - now()));
}
setTimeout(tick, 10);
let live = [], sink = null, i = 0;
setInterval(() => {
  for (let k = 0; k < 16; k++) sink = new Array(512).fill(k);   // about 64 KB of garbage per ms
  if (++i % 100 === 0) {
    const fault = fs.existsSync(flag);
    for (let k = 0; fault && k < 10 && live.length < target; k++) live.push(new Array(131072).fill(1.5));   // about 1 MB each
    for (let k = 0; fault && live.length >= target && k < 10; k++) live[Math.floor(Math.random() * live.length)] = new Array(131072).fill(1.5);   // the live set keeps changing
    if (!fault && live.length) live = [];
  }
}, 1);
setInterval(() => { console.log(`stats pause_max_ms=${tickMax.toFixed(3)} live_mb=${live.length}`); tickMax = 0; }, 1000);
