#!/usr/bin/env python3
# create_fail.py - find a file system that refuses NEW files while writes to existing ones still work.
#
# A file system can run out of two things: space (blocks) or inodes (one per file). Both fail with ENOSPC
# (-28). When the SPACE is gone, writes that grow a file fail too. When only the INODES are gone, a write to
# a file that exists goes on, and only creating a new file or directory fails. So:
#   creates   openat/open/creat with O_CREAT, mkdir/mkdirat returning -28, per process
#   writes    write-type calls returning -28 (anywhere: any write failing -28 means space is short too)
#
# Usage:
#   python3 create_fail.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 create_fail.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_(entry|exit)_(openat|open|creat|mkdir|mkdirat)|syscall_exit_(write|pwrite64|writev|pwritev)|sched_switch'
import re
import sys
from collections import Counter

MIN_FAIL = 20      # create calls failing -28 for one process in the slice (one a second over 20 s)
O_CREAT = 0o100
# Bars set 09-12-2026 from the mechanism, before any labelled run was tested (C run 1 seen only for the calls:
# 0 failures before, 800 openat -28 during, no write -28).
CREATES = ("openat", "open", "creat", "mkdir", "mkdirat")
WRITES = ("write", "pwrite64", "writev", "pwritev")
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
FLAGS = re.compile(r"flags = (\d+)")
FILE = re.compile(r'(?:filename|pathname) = "([^"]*)"')
RET = re.compile(r"ret = (-?\d+)")


def read(lines):
    fail, tries, wfail, names, alive, where = Counter(), Counter(), Counter(), {}, set(), {}
    pend = {}
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        ev, pid, tid, name = m.groups()
        names[pid] = name; alive.add(pid)
        kind, _, sc = ev[8:].partition("_")
        if not ev.startswith("syscall_"):
            continue
        if kind == "entry" and sc in CREATES:
            fl = FLAGS.search(line)
            if sc.startswith("mkdir") or sc == "creat" or (fl and int(fl.group(1)) & O_CREAT):
                f = FILE.search(line)
                pend[tid] = f.group(1) if f else "?"
        elif kind == "exit" and sc in CREATES and tid in pend:
            path = pend.pop(tid); tries[pid] += 1
            r = RET.search(line)
            if r and r.group(1) == "-28":
                fail[pid] += 1; where[pid] = path
        elif kind == "exit" and sc in WRITES:
            r = RET.search(line)
            if r and r.group(1) == "-28":
                wfail[pid] += 1
    return {"fail": fail, "tries": tries, "wfail": wfail, "names": names, "alive": alive, "where": where}


def report(b, f, secs):
    rows = sorted(((f["fail"][p], p) for p in f["fail"] if p in b["alive"]), reverse=True)
    wf_now, wf_before = sum(f["wfail"].values()), sum(b["wfail"].values())
    print(f"writes failing -28 (any process): {wf_before} before, {wf_now} now (in {secs:g} s)")
    print(f"{'pid':>8} {'process':16} {'creates failing -28':>19} {'of':>5} {'before':>7}  last path")
    for n, p in rows[:8]:
        print(f"{p:>8} {f['names'][p][:16]:16} {n:>19} {f['tries'][p]:>5} {b['fail'][p]:>7}  {f['where'][p][:60]}")
    hit = [(n, p) for n, p in rows if n >= MIN_FAIL and b["fail"][p] == 0]
    if hit and wf_now == 0:
        n, p = hit[0]
        print(f"VERDICT: NEW FILES FAIL, WRITES DO NOT: {f['names'][p]} (pid {p}) failed to create {n} of {f['tries'][p]} "
              f"files with -28 in {secs:g} s (none before), e.g. {f['where'][p]}; no write failed -28, so space is "
              f"left and the file system is out of inodes")
    elif hit:
        n, p = hit[0]
        print(f"VERDICT: CREATES AND WRITES FAIL -28: {f['names'][p]} (pid {p}) {n} creates and {wf_now} writes failed with "
              f"-28: the space itself is short (a full disk, blueprint 27), not only the inodes")
    elif rows:
        n, p = rows[0]
        print(f"VERDICT: NO CREATE FAILURES (most: {f['names'][p]} (pid {p}) {n}; the bar is {MIN_FAIL} in the slice and "
              f"none before)")
    else:
        print("VERDICT: NO CREATE FAILURES (no create failed -28 for a process seen in the baseline)")


def selftest():
    def ev(e, extra="", pid="5"):
        return (f'[00:00:01.000000] (+0.0) h {e}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "s" }}, '
                f'{{ {extra} }}')
    mk = lambda ret: [ev("syscall_entry_openat", 'dfd = -100, filename = "/m/t/a.tmp", flags = 577, mode = 420'),
                      ev("syscall_exit_openat", f"ret = {ret}")]
    base = mk(3) * 30
    import io, contextlib
    for fault, want in ((mk(-28) * 30, "NEW FILES FAIL"), (mk(-28) * 30 + [ev("syscall_exit_write", "ret = -28")], "CREATES AND WRITES"),
                        (mk(3) * 30, "NO CREATE")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(fault), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: create_fail.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
