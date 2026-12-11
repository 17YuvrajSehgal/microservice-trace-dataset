# crash_loop (Python): supervisor and worker in one program (V4_ROLE=worker). See ../problem.sh.
import os
import subprocess
import sys
import time

flag = os.environ.get("V4_FLAG", "/dev/shm/v4_fault")

def word():
    try:
        with open(flag) as f:
            return f.read().strip()
    except OSError:
        return None                  # no flag file


if os.environ.get("V4_ROLE") == "worker":
    start = time.monotonic()
    if word() not in (None, "abort"):
        print(f"worker {os.getpid()}: fatal: bad configuration, exiting", file=sys.stderr, flush=True)
        sys.exit(1)
    print(f"worker {os.getpid()}: up", flush=True)
    while True:                      # the worker re-reads its configuration every 100 ms
        time.sleep(0.1)
        w = word()
        if w == "abort":             # crash_signal: run 2 s, then die on SIGABRT
            if time.monotonic() - start >= 2:
                os.abort()
        elif w is not None:
            print(f"worker {os.getpid()}: fatal: bad configuration after reload, exiting", file=sys.stderr, flush=True)
            sys.exit(1)

cmd = os.environ.get("V4_CMD", "python3 -u main.py")
env = dict(os.environ, V4_ROLE="worker")
child, restarts, restart_at = None, 0, 0.0
report = time.monotonic() + 1
while True:
    now = time.monotonic()
    if child is None and now >= restart_at:
        child = subprocess.Popen(["/bin/sh", "-c", "exec " + cmd], env=env)
    if child is not None and child.poll() is not None:
        child, restarts, restart_at = None, restarts + 1, now + 0.1
    if now >= report:
        print(f"stats restarts={restarts} worker_up={int(child is not None)}", flush=True)
        restarts = 0
        report += 1
    time.sleep(0.01)
