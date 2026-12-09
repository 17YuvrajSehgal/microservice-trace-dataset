# io_stall (Python): append 4 KB and fsync every 5 ms, reporting how long each write+fsync took.
# See ../problem.sh.
# V4_BUFFERED=1 (batch 4, writeback_throttle): 1 MB per write, no fsync, every 1 ms (up to ~1 GB/s of dirty pages),
# at positions cycling over 256 MB so the file stays that size. Unset: the io_stall/fsync behaviour above, unchanged.
import os
import time

BUFFERED = os.environ.get("V4_BUFFERED") == "1"
fd = os.open("/mnt/v4io/python.dat", os.O_WRONLY | os.O_CREAT | (0 if BUFFERED else os.O_APPEND), 0o644)
buf = b"x" * ((1 << 20) if BUFFERED else 4096)
STEP, pos = (0.001 if BUFFERED else 0.005), 0
ops, total, mx = 0, 0.0, 0.0
nxt = time.monotonic()
report = nxt + 1
while True:
    t0 = time.monotonic()
    if BUFFERED:
        os.pwrite(fd, buf, pos)
        pos = (pos + len(buf)) % (256 << 20)
    else:
        os.write(fd, buf)
        os.fsync(fd)
    d = time.monotonic() - t0
    ops += 1
    total += d
    mx = max(mx, d)
    if time.monotonic() >= report:
        print(f"stats ops={ops} op_avg_ms={(total / ops * 1e3) if ops else 0:.3f} op_max_ms={mx * 1e3:.3f}", flush=True)
        ops, total, mx = 0, 0.0, 0.0
        report += 1
        if time.monotonic() > report:
            report = time.monotonic() + 1
    nxt += STEP
    if time.monotonic() > nxt:
        nxt = time.monotonic()
    time.sleep(max(0, nxt - time.monotonic()))
