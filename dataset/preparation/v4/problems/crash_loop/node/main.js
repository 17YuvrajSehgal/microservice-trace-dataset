// crash_loop (Node.js): supervisor and worker in one program (V4_ROLE=worker). See ../problem.sh.
const { spawn } = require('child_process');
const fs = require('fs');
const flag = process.env.V4_FLAG || '/dev/shm/v4_fault';
const word = () => { try { return fs.readFileSync(flag, 'utf8').trim(); } catch (e) { return null; } };
if (process.env.V4_ROLE === 'worker') {
  if (word() !== null && word() !== 'abort') {
    console.error(`worker ${process.pid}: fatal: bad configuration, exiting`);
    process.exit(1);
  }
  console.log(`worker ${process.pid}: up`);
  setInterval(() => {                 // the worker re-reads its configuration every 100 ms
    const w = word();
    if (w === 'abort') { if (process.uptime() >= 2) process.abort(); }   // crash_signal: 2 s of normal life, then SIGABRT
    else if (w !== null) { console.error(`worker ${process.pid}: fatal: bad configuration after reload, exiting`); process.exit(1); }
  }, 100);
} else {
  const cmd = process.env.V4_CMD || 'node main.js';
  let restarts = 0, up = 0;
  const start = () => {
    up = 1;
    const c = spawn('/bin/sh', ['-c', 'exec ' + cmd], { env: { ...process.env, V4_ROLE: 'worker' }, stdio: 'inherit' });
    c.on('exit', () => { restarts++; up = 0; setTimeout(start, 100); });
  };
  start();
  setInterval(() => { console.log(`stats restarts=${restarts} worker_up=${up}`); restarts = 0; }, 1000);
}
