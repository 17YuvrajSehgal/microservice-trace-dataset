#!/usr/bin/env python3
# sync_rate.py - find one process that forces its writes to disk far more often than before.
#
# A program that writes a file normally lets the kernel collect the writes and send them to the
# disk later, in large pieces. fsync/fdatasync force it to send them NOW and wait until the disk
# confirms. Called once a second this costs nothing; called after every small record, the
# program waits for the disk on every record, the disk gets many tiny writes, and the
# program's speed is set by the disk's answer time.
#
# For each process, in a baseline slice and a suspect slice:
#   syncs/s   calls of fsync, fdatasync, sync_file_range, msync, syncfs and sync
#   in sync   share of the slice it spent waiting inside them
#
# Usage:
#   python3 sync_rate.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 sync_rate.py --selftest
#
#   both slices cut with: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_entry_(fsync|fdatasync|sync_file_range|msync|syncfs|sync)|syscall_exit_(fsync|fdatasync|sync_file_range|msync|syncfs|sync)'
import re
import sys
from collections import defaultdict

MIN_RATE = 50          # sync calls per second by one process
MIN_RISE = 10          # ... at least this many times its baseline rate (baseline counted as 1/s at least)
MIN_SHARE = 0.2        # ... and it spends at least this share of the slice inside them
# Bars set before the first labelled run was read in full (30-11-2026), from what a sync storm
# is: one sync per small record. Run 1 of the C program was looked at only to see that the
# calls are in the trace (fdatasync 1/s -> 374/s).
SYNCS = ("fsync", "fdatasync", "sync_file_range", "msync", "syncfs", "sync")
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_(\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')


def read(lines):
    """pid -> [name, calls, seconds inside]"""
    out = defaultdict(lambda: ["", 0, 0.0])
    pend, last, day = {}, 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m or m.group(5) not in SYNCS:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:                      # the slice crossed midnight
            day += 86400; t += 86400
        last = t
        pid, tid = m.group(6), m.group(7)
        if m.group(4) == "entry":
            pend[tid] = t
            continue
        start = pend.pop(tid, None)
        p = out[pid]
        p[0] = m.group(8); p[1] += 1
        if start is not None:
            p[2] += t - start
    return out


def report(base, fault, secs):
    rows = []
    for pid, (name, n, inside) in fault.items():
        rate, share = n / secs, inside / secs
        brate = base.get(pid, ["", 0, 0.0])[1] / secs
        rows.append((rate, pid, name, share, brate))
    rows.sort(reverse=True)
    print(f"{'pid':>9} {'name':16s} {'syncs/s':>8} {'before':>7} {'in sync':>8}")
    for rate, pid, name, share, brate in rows[:8]:
        print(f"{pid:>9} {name:16s} {rate:8.1f} {brate:7.1f} {share:8.0%}")
    hit = [r for r in rows if r[0] >= MIN_RATE and r[0] >= MIN_RISE * max(r[4], 1.0) and r[3] >= MIN_SHARE]
    bars = (f"the bars are {MIN_RATE} syncs per second, {MIN_RISE} times the baseline and "
            f"{MIN_SHARE:.0%} of the time inside them")
    if hit:
        rate, pid, name, share, brate = hit[0]
        print(f"VERDICT: A PROCESS FORCES EVERY WRITE TO DISK: {name} (pid {pid}) made {rate:.0f} sync calls "
              f"per second, {brate:.1f} in the baseline, and spent {share:.0%} of the slice waiting in them")
    elif rows:
        rate, pid, name, share, brate = rows[0]
        print(f"VERDICT: NO SYNC STORM (most: {name} (pid {pid}) {rate:.1f} per second, {brate:.1f} before, "
              f"{share:.0%} inside; {bars})")
    else:
        print(f"VERDICT: NO SYNC STORM (no sync call in the slice; {bars})")
    return bool(hit)


def selftest():
    def ev(t, kind, sc, pid, name="w"):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host syscall_{kind}_{sc}: {{ cpu_id = 1 }}, '
                f'{{ pid = {pid}, tid = {pid}, procname = "{name}", cgroup_ns = 1 }}, {{ fd = 3 }}')
    def calls(n, sc, pid, dur, name="w"):
        out = []
        for i in range(n):
            t = i * (10.0 / n)
            out += [ev(t, "entry", sc, pid, name), ev(t + dur, "exit", sc, pid, name)]
        return out
    base = read(calls(10, "fdatasync", 7, 0.003))
    assert report(base, read(calls(3700, "fdatasync", 7, 0.0026)), 10)          # storm
    assert not report(base, read(calls(10, "fdatasync", 7, 0.003)), 10)         # unchanged
    steady = read(calls(2000, "fsync", 7, 0.002))
    assert not report(steady, read(calls(2000, "fsync", 7, 0.002)), 10)         # always this busy (io_stall)
    assert not report(base, read(calls(3700, "fdatasync", 7, 0.00001)), 10)     # free syncs (no device wait)
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    if len(sys.argv) != 4:
        sys.exit(__doc__ or "usage: sync_rate.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>")
    b, f, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
    report(read(open(b, errors="replace")), read(open(f, errors="replace")), s)
