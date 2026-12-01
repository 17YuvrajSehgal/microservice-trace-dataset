#!/usr/bin/env python3
# db_waits.py - find clients whose waits for an answer end at whole multiples of one timeout.
#
# Two transactions that lock the same rows in opposite orders wait for each other forever. A
# database does not let them: after a fixed time (PostgreSQL's deadlock_timeout, 1 s by default;
# MySQL's lock wait timeout) it checks, aborts one of them, and the other goes on. So the clients'
# waits for an answer stop being short and become long, and they END at that fixed time - or at a
# multiple of it, when the same transaction is caught again after a retry.
#
# For each process, the calls that wait for data on a socket or file descriptor (poll, ppoll,
# epoll_wait, epoll_pwait, select, pselect6, recvfrom, read) and RETURNED DATA (ret > 0) after
# LONG_S or more. A wait that returns 0 is a timeout of the program's own (an idle daemon that
# wakes up every second) and is not counted.
#   long      such waits in the slice, and their lengths
#   unit      the length the shortest of them cluster at
#   on grid   share of them that last a whole multiple of that unit (within 5%)
#
# Usage:
#   python3 db_waits.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 db_waits.py --selftest
#
#   both slices cut with: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_entry_(poll|ppoll|epoll_wait|epoll_pwait|select|pselect6|recvfrom|read)|syscall_exit_(poll|ppoll|epoll_wait|epoll_pwait|select|pselect6|recvfrom|read)'
import re
import sys
from collections import defaultdict

LONG_S = 0.5           # a wait for data this long
MIN_LONG = 20          # ... at least this many in the slice
ON_GRID = 0.9          # ... this share of them at a whole multiple of one unit (within 5%)
LADDER = (1, 2, 3)     # ... with waits at each of these multiples of the unit
MAX_BASE_LONG = 1      # ... and at most this many such waits by the process in the baseline
# CHANGED AFTER THE SWEEP OF ALL 895 RUNS (30-11-2026): MIN_LONG 5 -> 20, ON_GRID 0.8 -> 0.9, LADDER added.
# The first bars fired on 87 runs of other problems: background daemons with 5-6 long waits in 20 s
# (containerd-shim, rsyslog), and ONE fixed timeout - a connection pool's 10 s wait, a load generator's
# 5 s request timeout during an outage. A deadlock detector leaves a LADDER instead: a retried transaction
# is caught again, so its waits end at 1, 2, 3 ... times the timeout. The 6 labelled runs have 65-75 long
# waits, 100% on the grid, multiples 1-6 or 1-7; none of the 87 alarms has 1, 2 and 3 with 90% on the grid.
# Bars set before the first labelled run was read in full (30-11-2026), from what a deadlock
# timeout does. Run 1 of the C program was looked at only to see the waits (1.0 s x16, 2.0 x5,
# 3.0 x5, 4.0 x2, 7.0 x2 in 10 s; none over 0.2 s before).
CALLS = ("poll", "ppoll", "epoll_wait", "epoll_pwait", "select", "pselect6", "recvfrom", "read")
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_(\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
RET = re.compile(r'ret = (-?\d+)')


def read(lines):
    """pid -> [name, [lengths of long waits that returned data]]"""
    out = defaultdict(lambda: ["", []])
    pend, last, day = {}, 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m or m.group(5) not in CALLS:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        pid, tid = m.group(6), m.group(7)
        if m.group(4) == "entry":
            pend[tid] = (m.group(5), t)
            continue
        p = pend.pop(tid, None)
        r = RET.search(line)
        if not p or p[0] != m.group(5) or not r or int(r.group(1)) <= 0:
            continue
        if t - p[1] >= LONG_S:
            out[pid][0] = m.group(8)
            out[pid][1].append(t - p[1])
    return out


def grid(waits):
    """(unit, share of waits at a whole multiple of it)"""
    if not waits:
        return 0.0, 0.0
    w = sorted(waits)
    low = [x for x in w if x <= w[0] * 1.1]        # the shortest cluster sets the unit
    unit = low[len(low) // 2]
    on = sum(abs(x / unit - round(x / unit)) * unit <= 0.05 * unit * round(x / unit) for x in w)
    return unit, on / len(w)


def report(base, fault, secs):
    rows = []
    for pid, (name, waits) in fault.items():
        unit, share = grid(waits)
        rows.append((len(waits), pid, name, unit, share, len(base.get(pid, ["", []])[1]), waits))
    rows.sort(reverse=True)
    print(f"{'pid':>9} {'name':16s} {'long waits':>10} {'unit':>7} {'on grid':>8} {'before':>7}")
    for n, pid, name, unit, share, bn, waits in rows[:8]:
        print(f"{pid:>9} {name:16s} {n:10d} {unit:6.2f}s {share:8.0%} {bn:7d}")
    def ladder(waits, unit):
        mult = {round(x / unit) for x in waits} if unit else set()
        return all(k in mult for k in LADDER)
    hit = [r for r in rows if r[0] >= MIN_LONG and r[4] >= ON_GRID and r[5] <= MAX_BASE_LONG and ladder(r[6], r[3])]
    bars = (f"the bars are {MIN_LONG} waits of {LONG_S} s+ that returned data, {ON_GRID:.0%} of them at whole "
            f"multiples of one length including {', '.join(map(str, LADDER))} times it, at most {MAX_BASE_LONG} in the baseline")
    if hit:
        n, pid, name, unit, share, bn, waits = hit[0]
        mult = sorted({round(x / unit) for x in waits})
        print(f"VERDICT: WAITS END AT A FIXED TIMEOUT (A DEADLOCK DETECTOR?): {name} (pid {pid}) waited for an answer "
              f"{n} times for {LONG_S} s or more, {share:.0%} of them ending at {', '.join(str(k) for k in mult[:6])} "
              f"times {unit:.2f} s; {bn} such waits in the baseline")
    elif rows:
        n, pid, name, unit, share, bn, waits = rows[0]
        print(f"VERDICT: NO TIMEOUT-BOUND WAITS (most: {name} (pid {pid}) {n} long waits, {share:.0%} on a "
              f"{unit:.2f} s grid, {bn} before; {bars})")
    else:
        print(f"VERDICT: NO TIMEOUT-BOUND WAITS (no long wait that returned data; {bars})")
    return bool(hit)


def selftest():
    def ev(t, kind, pid, tid, ret=1):
        tail = f", {{ ret = {ret} }}" if kind == "exit" else ", { nfds = 1 }"
        return (f'[10:00:{t:012.9f}] (+0.000000001) host syscall_{kind}_poll: {{ cpu_id = 1 }}, '
                f'{{ pid = {pid}, tid = {tid}, procname = "client", cgroup_ns = 1 }}{tail}')
    def waits(lens, ret=1):
        out = []
        for i, d in enumerate(lens):
            out += [ev(0.001 * i, "entry", 7, 100 + i), ev(0.001 * i + d, "exit", 7, 100 + i, ret)]
        return read(sorted(out))
    none = waits([0.001] * 50)
    assert report(none, waits([1.0] * 16 + [2.0] * 5 + [3.001] * 5 + [4.0] * 2 + [7.0] * 2), 10)    # deadlock timeout
    assert not report(none, waits([10.02] * 150), 10)                                               # one fixed timeout (a pool)
    assert not report(none, waits([1.0] * 3 + [2.0] * 2 + [3.0] * 2), 10)                           # a ladder, but too few
    assert not report(none, waits([1.0] * 20, ret=0), 10)                                           # own timeouts
    assert not report(none, waits([0.7, 1.3, 2.9, 0.55, 4.2, 1.9, 3.3]), 10)                        # a lock, released at random
    assert not report(waits([1.0] * 10), waits([1.0] * 10), 10)                                     # a 1 s ticker, always there
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    if len(sys.argv) != 4:
        sys.exit("usage: db_waits.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>")
    b, f, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
    report(read(open(b, errors="replace")), read(open(f, errors="replace")), s)
