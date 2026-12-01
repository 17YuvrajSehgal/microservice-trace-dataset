#!/usr/bin/env python3
# crash_restarts.py - find one program that is started again and again and fails each time.
#
# A crash loop is a program that exits with an error soon after it starts (a bad configuration,
# a missing dependency, a failed check), and something - a supervisor, systemd, a container
# runtime - starts it again. In the kernel each round is an exec of the same program file, a
# short life, and an exit_group with a non-zero code.
#
# For each program file started in the slice:
#   starts   exec events of that file
#   failed   of those processes, how many ended with exit_group(code != 0) in the slice
#   life     median time from exec to that exit
#
# A program that is started often and exits with 0 (a health check, a cron job, /bin/true) is
# not a crash loop; neither is one start that fails once.
#
# Usage:
#   python3 crash_restarts.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 crash_restarts.py --selftest
#
#   both slices cut with: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'sched_process_exec|syscall_entry_exit_group|sched_process_exit|sched_process_free'
import re
import sys
from collections import defaultdict

MIN_FAILED = 3         # failed starts of one program in the slice
MIN_SHARE = 0.5        # ... at least this share of its starts
MAX_BASE_FAILED = 1    # ... and at most this many failed starts of it in the baseline
MIN_RATE = 0.5         # ... at least this many failed starts per second
MIN_REAPED = 0.5       # ... and this share of the failed instances reaped by their parent (sched_process_free)
# CHANGED AFTER THE SWEEP OF ALL 895 RUNS (30-11-2026): MIN_RATE and MIN_REAPED added. The first bars fired on
# 39 runs of other problems: host noise at 0.1-0.3 per second (sshd for failed SSH logins from outside, modprobe
# during tc/stress-ng set-up, grep exiting 1 when nothing matches), Docker restart loops that back off to about
# 0.1 per second, and v3 code_zombie_procs children (229 exits with an error, never reaped: blueprint 48's
# problem). The 15 labelled runs restart 4.6-9.7 times per second, and a supervisor reaps every worker. The
# reaped share is used only when the slice has sched_process_free events (cut them in: see Usage).
# Bars set before the first labelled run was read in full (30-11-2026), from what a crash loop
# is. Run 1 of the C program was looked at only to see the events (90 execs and 90 exit_group(1)).
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
FILE = re.compile(r'filename = "([^"]*)"')
FREED = re.compile(r', tid = (\d+)')
CODE = re.compile(r'error_code = (-?\d+)')


def read(lines):
    """program file -> {starts, failed, lives}"""
    started = {}                                     # pid -> (file, t)
    out = defaultdict(lambda: {"starts": 0, "failed": 0, "ok": 0, "lives": [], "pids": set(), "reaped": 0})
    freed, has_free = set(), False
    last, day = 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        ev, pid = m.group(4), m.group(5)
        if ev == "sched_process_exec":
            f = FILE.search(line)
            prog = f.group(1).rsplit("/", 1)[-1] if f else m.group(7)
            started[pid] = (prog, t)
            out[prog]["starts"] += 1
        elif ev == "syscall_entry_exit_group" and pid in started:
            c = CODE.search(line)
            prog, t0 = started.pop(pid)
            if c and int(c.group(1)) != 0:
                out[prog]["failed"] += 1
                out[prog]["lives"].append(t - t0)
                out[prog]["pids"].add(pid)
            else:
                out[prog]["ok"] += 1
        elif ev == "sched_process_free":
            has_free = True
            f = FREED.search(line.split("}, {", 2)[-1])
            if f:
                freed.add(f.group(1))
    for p in out.values():
        p["reaped"] = len(p["pids"] & freed) if has_free else None
    return out


def report(base, fault, secs):
    rows = sorted(((p["failed"], p["starts"], prog) for prog, p in fault.items()), reverse=True)
    print(f"{'program':24s} {'starts':>7} {'failed':>7} {'failed before':>14} {'median life':>12}")
    for failed, starts, prog in rows[:8]:
        lives = sorted(fault[prog]["lives"])
        life = f"{lives[len(lives) // 2] * 1000:.0f} ms" if lives else "-"
        print(f"{prog:24s} {starts:7d} {failed:7d} {base.get(prog, {'failed': 0})['failed']:14d} {life:>12}")
    def reaped_ok(prog):
        p = fault[prog]
        return p["reaped"] is None or p["reaped"] >= MIN_REAPED * p["failed"]
    hit = [r for r in rows if r[0] >= MIN_FAILED and r[0] >= MIN_SHARE * r[1] and r[0] >= MIN_RATE * secs
           and base.get(r[2], {"failed": 0})["failed"] <= MAX_BASE_FAILED and reaped_ok(r[2])]
    bars = (f"the bars are {MIN_FAILED} failed starts of one program and {MIN_RATE} per second, {MIN_SHARE:.0%} of its "
            f"starts, {MIN_REAPED:.0%} of them reaped by the parent, at most {MAX_BASE_FAILED} in the baseline")
    if hit:
        failed, starts, prog = hit[0]
        lives = sorted(fault[prog]["lives"])
        print(f"VERDICT: A PROGRAM IS IN A CRASH LOOP: {prog} was started {starts} times in {secs:.0f} s "
              f"({starts / secs:.1f} per second) and {failed} of those ended with a non-zero exit code after "
              f"a median {lives[len(lives) // 2] * 1000:.0f} ms; {base.get(prog, {'failed': 0})['failed']} "
              f"failed starts in the baseline")
    elif rows:
        failed, starts, prog = rows[0]
        print(f"VERDICT: NO CRASH LOOP (most: {prog} {failed} failed of {starts} starts; {bars})")
    else:
        print(f"VERDICT: NO CRASH LOOP (no program started in the slice; {bars})")
    return bool(hit)


def selftest():
    def ev(t, e, pid, extra):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host {e}: {{ cpu_id = 1 }}, '
                f'{{ pid = {pid}, tid = {pid}, procname = "p", cgroup_ns = 1 }}, {{ {extra} }}')
    def rounds(n, prog, code, pid0=100, life=0.1):
        out = []
        for i in range(n):
            t = i * 0.11
            out += [ev(t, "sched_process_exec", pid0 + i, f'filename = "/app/{prog}", tid = {pid0 + i}'),
                    ev(t + life, "syscall_entry_exit_group", pid0 + i, f"error_code = {code}")]
        return out
    empty = read([])
    assert report(empty, read(rounds(90, "worker", 1)), 10)                     # crash loop
    assert not report(empty, read(rounds(90, "true", 0)), 10)                   # many clean exits (zombie test, cron)
    assert not report(empty, read(rounds(1, "worker", 1)), 10)                  # one failure
    assert not report(read(rounds(30, "probe", 2)), read(rounds(30, "probe", 2)), 10)   # always failing (a probe)
    assert not report(empty, read(rounds(3, "sshd", 255)), 10)                  # 3 failed logins: 0.3 per second
    def reaped(n, prog, free):
        out = rounds(n, prog, 1)
        for i in range(n if free else 0):
            out.append(ev(i * 0.11 + 0.105, "sched_process_free", 1, f'comm = "{prog}", tid = {100 + i}, prio = 120'))
        out.append(ev(9.9, "sched_process_free", 1, 'comm = "other", tid = 9, prio = 120'))
        return read(sorted(out))
    assert report(empty, reaped(90, "worker", True), 10)                        # a supervisor reaps each one
    assert not report(empty, reaped(90, "app", False), 10)                      # never reaped: zombies, not restarts
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    if len(sys.argv) != 4:
        sys.exit("usage: crash_restarts.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>")
    b, f, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
    report(read(open(b, errors="replace")), read(open(f, errors="replace")), s)
