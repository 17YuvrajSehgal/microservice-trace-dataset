#!/usr/bin/env python3
# io_freeze.py - find a disk writer whose writes stop for seconds at a time.
#
# When the file system or the device under a program stops taking writes (a frozen file
# system, a device that hangs, a storage path that fails over), a write or fsync that normally
# takes microseconds waits for seconds, and in that time the writer sends nothing to the disk.
# When it comes back, everything goes at once.
#
# For each process that WRITES TO DISK (it issued block requests in the baseline):
#   long     write/fsync-type calls that lasted at least LONG_S, and the longest
#   before   the same in the baseline (a writer that is always slow is not frozen now)
#
# A process that only writes to sockets is never a candidate: a socket write can also block for
# seconds (a slow reader), but that process issues no block requests of its own.
#
# Usage:
#   python3 io_freeze.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 io_freeze.py --selftest
#
#   both slices cut with: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_entry_(write|pwrite64|writev|pwritev|fsync|fdatasync)|syscall_exit_(write|pwrite64|writev|pwritev|fsync|fdatasync)|block_rq_issue'
import re
import sys
from collections import defaultdict

LONG_S = 1.0           # one write or sync that waits this long
MIN_LONG = 2           # ... at least this many in the slice
BASE_LONG_S = 0.5      # ... and none of even half that length in the baseline
MIN_BASE_IO = 5        # a disk writer: at least this many block requests per second in the baseline
# Bars set before the first labelled run was read in full (30-11-2026), from what a freeze is.
# Run 1 of the C program was looked at only to see the calls (a 2.04 s write; 15 ms at most before).
CALLS = ("write", "pwrite64", "writev", "pwritev", "fsync", "fdatasync")
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
COMM = re.compile(r'comm = "([^"]*)"')


def read(lines):
    """pid -> {name, long: [durations >= BASE_LONG_S], max, io: block requests, issuer: names}"""
    out = defaultdict(lambda: {"name": "", "long": [], "max": 0.0, "n": 0})
    io = defaultdict(int)                         # issuer name -> block requests
    pend, last, day = {}, 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        ev, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7)
        if ev == "block_rq_issue":
            c = COMM.search(line)
            io[c.group(1) if c else name] += 1
            continue
        kind, _, sc = ev[8:].partition("_")
        if sc not in CALLS:
            continue
        if kind == "entry":
            pend[tid] = t
            continue
        start = pend.pop(tid, None)
        if start is None:
            continue
        d = t - start
        p = out[pid]
        p["name"] = name; p["n"] += 1; p["max"] = max(p["max"], d)
        if d >= BASE_LONG_S:
            p["long"].append(d)
    return out, io


def report(base, fault, secs):
    (bp, bio), (fp, _) = base, fault
    rows = []
    for pid, p in fp.items():
        n_long = sum(d >= LONG_S for d in p["long"])
        b = bp.get(pid, {"long": [], "max": 0.0})
        disk = bio.get(p["name"], 0) / secs
        rows.append((n_long, p["max"], pid, p["name"], len(b["long"]), b["max"], disk, p["n"]))
    rows.sort(reverse=True)
    print(f"{'pid':>9} {'name':16s} {'calls':>6} {'>=1s':>5} {'longest':>9} {'before':>9} {'disk req/s before':>18}")
    for n_long, mx, pid, name, bl, bmx, disk, n in rows[:8]:
        print(f"{pid:>9} {name:16s} {n:6d} {n_long:5d} {mx * 1000:7.0f}ms {bmx * 1000:7.1f}ms {disk:18.1f}")
    hit = [r for r in rows if r[0] >= MIN_LONG and r[4] == 0 and r[6] >= MIN_BASE_IO]
    bars = (f"the bars are {MIN_LONG} writes or syncs of {LONG_S:.0f} s or more, none of {BASE_LONG_S} s in the "
            f"baseline, by a process that sent {MIN_BASE_IO}+ requests a second to the disk before")
    if hit:
        n_long, mx, pid, name, bl, bmx, disk, n = hit[0]
        print(f"VERDICT: A DISK WRITER IS FROZEN: {name} (pid {pid}) waited {LONG_S:.0f} s or more in {n_long} "
              f"writes or syncs (longest {mx:.2f} s); in the baseline its longest was {bmx * 1000:.1f} ms and it "
              f"sent {disk:.0f} requests a second to the disk")
    elif rows:
        n_long, mx, pid, name, bl, bmx, disk, n = rows[0]
        print(f"VERDICT: NO FROZEN WRITER (most: {name} (pid {pid}) {n_long} waits of {LONG_S:.0f} s+, longest "
              f"{mx * 1000:.0f} ms, {bl} long ones before, {disk:.0f} disk requests/s before; {bars})")
    else:
        print(f"VERDICT: NO FROZEN WRITER (no write in the slice; {bars})")
    return bool(hit)


def selftest():
    def ev(t, e, pid, name="w", extra="{ fd = 3 }"):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host {e}: {{ cpu_id = 1 }}, '
                f'{{ pid = {pid}, tid = {pid}, procname = "{name}", cgroup_ns = 1 }}, {extra}')
    def writer(durs, pid=7, name="w", disk=True):
        out, t = [], 0.0
        for d in durs:
            out += [ev(t, "syscall_entry_write", pid, name), ev(t + d, "syscall_exit_write", pid, name)]
            if disk:
                out.append(ev(t + d + 0.0001, "block_rq_issue", 9, "kworker", f'{{ dev = 1, comm = "{name}" }}'))
            t += d + 0.004
        return sorted(out)
    base = read(writer([0.0001] * 2000), )
    assert report(base, read(writer([0.0001] * 500 + [2.0] + [0.0001] * 500 + [2.04] + [0.0001] * 300)), 10)
    assert not report(base, read(writer([0.0001] * 2000)), 10)                           # healthy
    assert not report(read(writer([0.0001] * 200, disk=False)),
                      read(writer([2.0, 2.0, 2.0], disk=False)), 10)                      # socket writer (slow reader)
    assert not report(read(writer([0.0001] * 500 + [1.5])),
                      read(writer([0.0001] * 500 + [2.0, 2.0])), 10)                      # always freezes
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    if len(sys.argv) != 4:
        sys.exit("usage: io_freeze.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>")
    b, f, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
    report(read(open(b, errors="replace")), read(open(f, errors="replace")), s)
