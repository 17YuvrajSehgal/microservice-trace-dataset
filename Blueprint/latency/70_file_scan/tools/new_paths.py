#!/usr/bin/env python3
# new_paths.py - find a process that starts READING many files it never read before.
#
# A service reads a fairly fixed set of files (its config, its libraries, its data). One that suddenly opens
# hundreds of different files it never touched (a path traversal, a compromised dependency walking the disk,
# a debug feature dumping the file system) shows up as NEW PATHS: files opened for reading in the suspect slice
# that it did not open in the baseline. Counting opens is not enough - a busy host opens thousands a second;
# distinct new paths per process is the sign. Files it creates (O_CREAT: temp files, logs) are not counted.
# A process's own normal churn is measured too: new paths in the second half of the baseline vs the first.
# Lookalikes: a new PROGRAM started (blueprint 42) - a new process, not a known one reading new files;
# data sent out over the network (blueprint 19).
#
# Usage:
#   python3 new_paths.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 new_paths.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_(entry|exit)_(openat|open)|sched_switch'
import re
import sys
from collections import defaultdict

MIN_NEW = 100     # distinct paths opened for reading, not opened in the baseline (5 a second over 20 s)
CHURN_X = 5       # ... and at least 5x the process's own normal churn (scaled to the slice length)
O_CREAT = 0o100
PSEUDO = re.compile(r"(^|/)(proc|sys|dev)(/|$)")   # kernel pseudo-files, under any mount prefix (see above)
# Bars set 09-12-2026 from the mechanism, before the labelled runs were tested. C run 1 was looked at only to see
# the calls: host opens rose only ~18% (41 000 -> 49 000 in 20 s); the program itself read ~400 files a second.
# CHANGED AFTER THE FIRST TEST (09-12-2026; own runs 15/15, 8 false alarms on other new runs): two real scanners
# fired - the run's own /proc sampler (new /proc/<pid>/task/<tid>/stat paths when the program starts threads) and
# the cloud guest agent, which walks ~900 files every few minutes, nearly all under /proc. Kernel pseudo-files
# (/proc, /sys, /dev) are monitoring, not data on disk; they are no longer counted. Bars unchanged.
# CHANGED AFTER THE SWEEP OF ALL 1079 RUNS (10-12-2026, IN-SAMPLE; 98 other runs fired, every one a container
# monitor reading the HOST's /proc and /sys mounted under a prefix, e.g. /rootfs/proc): pseudo-files are now
# recognised under any mount prefix (a path component proc, sys or dev). Bars unchanged.
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
FILE = re.compile(r'filename = "([^"]*)"')
FLAGS = re.compile(r"flags = (\d+)")
RET = re.compile(r"ret = (-?\d+)")


def read(lines):
    """pid -> list of (t, path) for successful opens without O_CREAT; also names and who is alive"""
    opened, names, alive, pend = defaultdict(list), {}, set(), {}
    t0 = None; last, day = 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t; t0 = t if t0 is None else t0
        ev, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7)
        names[pid] = name; alive.add(pid)
        if ev in ("syscall_entry_openat", "syscall_entry_open"):
            f, fl = FILE.search(line), FLAGS.search(line)
            if f and not (fl and int(fl.group(1)) & O_CREAT) and not PSEUDO.search(f.group(1)):
                pend[tid] = f.group(1)
        elif ev in ("syscall_exit_openat", "syscall_exit_open") and tid in pend:
            path = pend.pop(tid); r = RET.search(line)
            if r and int(r.group(1)) >= 0:
                opened[pid].append((t - t0, path))
    return {"opened": opened, "names": names, "alive": alive}


def report(b, f, secs):
    rows = []
    for pid, opens in f["opened"].items():
        if pid not in b["alive"]:
            continue                                       # a process that appeared now: blueprint 42's question
        before = {p for _, p in b["opened"].get(pid, [])}
        new = {p for _, p in opens} - before
        half = secs / 2
        first = {p for t, p in b["opened"].get(pid, []) if t < half}
        churn = len({p for t, p in b["opened"].get(pid, []) if t >= half} - first) * 2   # per slice length
        rows.append((len(new), pid, f["names"][pid], len(opens), churn, sorted(new)[:3]))
    rows.sort(reverse=True)
    print(f"{'pid':>8} {'process':16} {'new paths':>9} {'opens':>6} {'own churn':>9}  e.g.")
    for n, pid, name, opens, churn, eg in rows[:8]:
        print(f"{pid:>8} {name[:16]:16} {n:>9} {opens:>6} {churn:>9}  {', '.join(eg)[:80]}")
    hit = [r for r in rows if r[0] >= MIN_NEW and r[0] >= CHURN_X * max(r[4], 1)]
    if hit:
        n, pid, name, opens, churn, eg = hit[0]
        print(f"VERDICT: A PROCESS READS FILES IT NEVER READ BEFORE: {name} (pid {pid}) opened {n} different files for "
              f"reading in {secs:g} s that it did not open in the baseline (its own churn there: {churn}), e.g. "
              f"{', '.join(eg)}")
    elif rows:
        n, pid, name, opens, churn, _ = rows[0]
        print(f"VERDICT: NO UNUSUAL FILE READING (most: {name} (pid {pid}) {n} new paths, own churn {churn}; the bars are "
              f"{MIN_NEW} new paths and {CHURN_X}x its churn)")
    else:
        print("VERDICT: NO UNUSUAL FILE READING (no process alive in the baseline opened files now)")


def selftest():
    def ev(t, e, extra, pid="4"):
        return f'[00:00:{t:09.6f}] (+0.0) h {e}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}, {{ {extra} }}'
    def op(t, path, flags=0):
        return [ev(t, "syscall_entry_openat", f'dfd = -100, filename = "{path}", flags = {flags}, mode = 0'),
                ev(t + 0.0001, "syscall_exit_openat", "ret = 5")]
    base = [x for i in range(200) for x in op(i * 0.1, f"/etc/conf{i % 5}")]
    import io, contextlib
    for fault, want in ((base + [x for i in range(150) for x in op(i * 0.1, f"/usr/share/doc/p{i}/copyright")], "READS FILES IT NEVER"),
                        (base + [x for i in range(150) for x in op(i * 0.1, f"/tmp/t{i}.tmp", 577)], "NO UNUSUAL"),
                        (base + [x for i in range(150) for x in op(i * 0.1, f"/proc/{i}/stat")], "NO UNUSUAL"),
                        (base + [x for i in range(150) for x in op(i * 0.1, f"/rootfs/proc/{i}/stat")], "NO UNUSUAL"),
                        (base, "NO UNUSUAL")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(fault), 20)
        assert want in buf.getvalue(), (want, buf.getvalue())
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: new_paths.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
