# fsync_storm (Python). See ../problem.sh.
import os
import time

flag = os.environ.get("V4_FLAG", "/dev/shm/v4_fault")
fd = os.open("/mnt/v4io/python.log", os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
rec = b"r" * 255 + b"\n"
lat, fsyncs, fault = [], 0, 0
nxt = time.monotonic()
last_sync, report = nxt, nxt + 1
while True:
    t0 = time.monotonic()
    os.write(fd, rec)
    if fault or t0 - last_sync >= 1:
        os.fdatasync(fd)
        fsyncs += 1
        last_sync = t0
    lat.append((time.monotonic() - t0) * 1e3)
    if time.monotonic() >= report:
        lat.sort()
        print(f"stats writes={len(lat)} fsyncs={fsyncs} write_p99_ms={lat[len(lat) * 99 // 100] if lat else 0:.3f} fault={fault}", flush=True)
        lat, fsyncs = [], 0
        report += 1
        if time.monotonic() > report:
            report = time.monotonic() + 1
        fault = int(os.path.exists(flag))
    nxt += 0.002
    if time.monotonic() > nxt:
        nxt = time.monotonic()
    time.sleep(max(0, nxt - time.monotonic()))
