#!/usr/bin/env python3
# accept_backlog.py - find a server whose listening socket always has connections waiting.
#
# The kernel completes a TCP handshake by itself and puts the new connection in the listening
# socket's queue; the program takes it out with accept(). A server that keeps up empties the
# queue: its accept then either blocks (waits for the next client) or, non-blocking, returns
# EAGAIN. A server that accepts too slowly never empties it: every accept returns a connection
# at once, the clients' requests sit in the queue unanswered, and when the queue is full the
# kernel starts dropping new handshakes.
#
# For each process, from its accept/accept4 calls:
#   accepted   calls that returned a connection, per second
#   empty      calls that found the queue empty: returned EAGAIN, or blocked for EMPTY_S or more
#
# Usage:
#   python3 accept_backlog.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 accept_backlog.py --selftest
#
#   both slices cut with: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_entry_accept|syscall_exit_accept'
import re
import sys
from collections import defaultdict

EMPTY_S = 0.001        # an accept that blocked this long waited for a client: the queue was empty
MIN_RATE = 20          # connections accepted per second
MAX_EMPTY = 0.05       # ... finding the queue empty in at most this share of the calls
MIN_BASE_EMPTY = 0.1   # ... while in the baseline it was empty in at least this share
MAX_RATE_LEFT = 0.5    # ... and the server now accepts at most half its baseline rate (it fell behind)
# Bars set before the first labelled run was read in full (30-11-2026), from what a backlog is.
# Runs 1 of C and Go were looked at only to see the calls (C: accept blocked 983 ms/s before,
# 0.7 ms/s in the fault; Go: 1,148 EAGAIN before, none in the fault).
# CHANGED AFTER THE OWN-FAMILY TEST (30-11-2026): MIN_BASE_EMPTY 0.3 -> 0.1. The baseline queue was
# empty in only 20-22% of the accept calls (4 clients that reconnect at once often find the next
# connection already queued), so 0 of 15 runs passed the first bar. The rate guard MAX_RATE_LEFT was
# added at the same time, so a server that simply got more load (its queue also never empties) is
# not taken for one that fell behind. Node is NOT covered: its accept loop met an empty queue in 0%
# of the calls before and after, and so does an ordinary idle server (the noise generator's).
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_(accept4?): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
RET = re.compile(r'ret = (-?\d+)')


def read(lines):
    """pid -> [name, accepted, empty]"""
    out = defaultdict(lambda: ["", 0, 0])
    pend, last, day = {}, 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        pid, tid = m.group(6), m.group(7)
        if m.group(4) == "entry":
            pend[tid] = t
            continue
        start = pend.pop(tid, None)
        r = RET.search(line)
        ret = int(r.group(1)) if r else -1
        p = out[pid]
        p[0] = m.group(8)
        if ret >= 0:
            p[1] += 1
            if start is not None and t - start >= EMPTY_S:
                p[2] += 1                          # it waited for this connection
        elif ret == -11:
            p[2] += 1
    return out


def share(p):
    return p[2] / (p[1] + p[2]) if p[1] + p[2] else 1.0


def report(base, fault, secs):
    rows = []
    for pid, p in fault.items():
        b = base.get(pid, ["", 0, 0])
        rows.append((p[1] / secs, pid, p[0], share(p), b[1] / secs, share(b) if b[1] + b[2] else None))
    rows.sort(reverse=True)
    print(f"{'pid':>9} {'name':16s} {'accepted/s':>10} {'empty':>6} {'before/s':>9} {'empty before':>13}")
    for rate, pid, name, emp, brate, bemp in rows[:8]:
        print(f"{pid:>9} {name:16s} {rate:10.1f} {emp:6.0%} {brate:9.1f} {('-' if bemp is None else f'{bemp:.0%}'):>13}")
    hit = [r for r in rows if r[0] >= MIN_RATE and r[3] <= MAX_EMPTY and r[5] is not None and r[5] >= MIN_BASE_EMPTY
           and r[0] <= MAX_RATE_LEFT * r[4]]
    bars = (f"the bars are {MIN_RATE} connections accepted per second, the queue found empty in at most "
            f"{MAX_EMPTY:.0%} of the calls, in {MIN_BASE_EMPTY:.0%} or more in the baseline, and at most "
            f"{MAX_RATE_LEFT:.0%} of the baseline rate")
    if hit:
        rate, pid, name, emp, brate, bemp = hit[0]
        print(f"VERDICT: A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: {name} (pid {pid}) accepted {rate:.0f} "
              f"connections per second and found its listening queue empty in {emp:.0%} of its accept calls "
              f"({bemp:.0%} in the baseline, at {brate:.0f} per second): connections wait in the queue")
    elif rows:
        rate, pid, name, emp, brate, bemp = rows[0]
        print(f"VERDICT: NO ACCEPT BACKLOG (most: {name} (pid {pid}) {rate:.1f} accepted per second, queue empty "
              f"in {emp:.0%} of the calls, {('-' if bemp is None else f'{bemp:.0%}')} before; {bars})")
    else:
        print(f"VERDICT: NO ACCEPT BACKLOG (no accept call in the slice; {bars})")
    return bool(hit)


def selftest():
    def ev(t, kind, sc, pid, ret=None):
        tail = f", {{ ret = {ret}, upeer_addrlen = 0 }}" if kind == "exit" else ", { fd = 3 }"
        return (f'[10:00:{t:012.9f}] (+0.000000001) host syscall_{kind}_{sc}: {{ cpu_id = 1 }}, '
                f'{{ pid = {pid}, tid = {pid}, procname = "srv", cgroup_ns = 1 }}{tail}')
    def blocking(n, wait):
        out = []
        for i in range(n):
            t = i * (10.0 / n)
            out += [ev(t, "entry", "accept", 7), ev(t + wait, "exit", "accept", 7, 9)]
        return read(out)
    def nonblocking(n, eagain):
        out = []
        for i in range(n):
            t = i * (10.0 / n)
            out += [ev(t, "entry", "accept4", 8), ev(t + 1e-5, "exit", "accept4", 8, 9)]
            if eagain:
                out += [ev(t + 2e-5, "entry", "accept4", 8), ev(t + 3e-5, "exit", "accept4", 8, -11)]
        return read(out)
    assert report(blocking(4000, 0.002), blocking(500, 0.00001), 10)          # blocked before, never now
    assert report(nonblocking(4000, True), nonblocking(480, False), 10)        # EAGAIN before, never now
    assert not report(blocking(500, 0.002), blocking(4000, 0.00001), 10)      # more load, not a backlog
    assert not report(blocking(4000, 0.002), blocking(4000, 0.002), 10)       # keeps up
    assert not report(nonblocking(4000, False), nonblocking(4000, False), 10)  # always busy (no change)
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    if len(sys.argv) != 4:
        sys.exit("usage: accept_backlog.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>")
    b, f, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
    report(read(open(b, errors="replace")), read(open(f, errors="replace")), s)
