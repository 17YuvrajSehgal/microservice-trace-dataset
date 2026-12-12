# cpu_starvation (Python): a 10 ms periodic task with 1 ms of work, reporting its wake-up lateness.
# See ../problem.sh.
import ctypes
import os
import time

# T0.8 A6: the word timer_slack (read once a second) sets a 50 ms timer slack on this thread; otherwise 0 = default
FLAG = os.environ.get("V4_FLAG", "/dev/shm/v4_fault")
libc = ctypes.CDLL(None)
slack_on = False

late = []
nxt = time.monotonic()
report = nxt + 1
while True:
    nxt += 0.010
    d = nxt - time.monotonic()
    if d > 0:
        time.sleep(d)
    t = time.monotonic()
    late.append(t - nxt)
    while time.monotonic() - t < 0.001:      # 1 ms of work
        pass
    if t >= report:
        s = sorted(late)
        n = len(s)
        print(f"stats ticks={n} late_p50_ms={s[n // 2] * 1e3:.3f} late_p99_ms={s[n * 99 // 100] * 1e3:.3f} late_max_ms={s[-1] * 1e3:.3f}", flush=True)
        late = []
        report += 1
        try:
            with open(FLAG) as f:
                want = f.read().strip() == "timer_slack"
        except OSError:
            want = False
        if want != slack_on:
            libc.prctl(29, ctypes.c_ulong(50000000 if want else 0), 0, 0, 0)   # PR_SET_TIMERSLACK
            slack_on = want
    if time.monotonic() > nxt + 0.010:
        nxt = time.monotonic()
