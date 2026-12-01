#!/usr/bin/env python3
# hand_off.py - find a producer that has stopped handing work to a waiting consumer.
#
# A producer thread puts items in a queue and a consumer thread takes them out. While the
# consumer keeps up, it empties the queue and goes to sleep, and the producer wakes it for the
# next item: one wake-up per item, producer -> consumer. When the consumer becomes slower than
# the producer, the queue never empties: the consumer never sleeps waiting for work, so the
# producer never needs to wake it. Both threads keep running; the queue (and the memory under
# it) grows, and every item waits longer.
#
# For each pair of threads in one process (waker -> woken), from sched_waking:
#   wakes/s       how often the waker woke that thread, baseline and suspect
#   still running the woken thread's switches onto the CPU in the suspect slice, against the
#                 baseline (a consumer that stopped working altogether is a different problem)
#
# Usage:
#   python3 hand_off.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 hand_off.py --selftest
#
#   both slices cut with: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'sched_waking|sched_switch'
import re
import sys
from collections import defaultdict

MIN_BASE = 300         # the hand-off: at least this many wake-ups per second in the baseline
MAX_LEFT = 0.1         # ... falling to at most this share of it in the suspect slice
MIN_ACTIVE = 0.3       # ... while the woken thread still goes on the CPU this share of its baseline times
MIN_WAKER = 0.5        # ... and the waker still runs this share of its baseline times (it keeps producing)
# Bars set before the first labelled run was read in full (30-11-2026), from what a hand-off is.
# Run 1 of C and Java were looked at only to see the events (C: producer futex 500/s -> 2.3/s,
# consumer still cycling at 325/s).
# CHANGED AFTER THE SWEEP OF ALL 895 RUNS (30-11-2026): MIN_BASE 100 -> 300, set from the sweep (not before it).
# 18 alarms came from hand-offs of 102-190 per second that stop for other reasons: dockerd's internal threads
# (102-112 -> about 7), and v4 programs whose helper thread is no longer woken while the program is stuck
# elsewhere (fsync_storm Go 145, mem_cap Python 110-190). The 9 labelled runs hand off 500 items per second.
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (sched_waking|sched_switch): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
WAKE = re.compile(r'comm = "([^"]*)", tid = (\d+)')
SW = re.compile(r'next_comm = "([^"]*)", next_tid = (\d+)')


def read(lines):
    """(edges {(pid, waker tid, woken tid): n}, runs {tid: n switched in}, names {tid: comm}, pid_of {tid: pid})"""
    edges, runs, names, pid_of = defaultdict(int), defaultdict(int), {}, {}
    pending = []
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        ev, pid, tid, comm = m.group(4), m.group(5), m.group(6), m.group(7)
        if pid != "0":
            pid_of[tid] = pid; names[tid] = comm
        if ev == "sched_waking":
            w = WAKE.search(line)
            if w:
                pending.append((pid, tid, w.group(2)))
                names.setdefault(w.group(2), w.group(1))
        else:
            s = SW.search(line)
            if s:
                runs[s.group(2)] += 1
                names.setdefault(s.group(2), s.group(1))
    for pid, waker, woken in pending:
        if pid != "0" and pid_of.get(woken) == pid and waker != woken:
            edges[(pid, waker, woken)] += 1
    return edges, runs, names


def report(base, fault, secs):
    (be, br, bn), (fe, fr, fn) = base, fault
    rows = []
    for (pid, waker, woken), n in be.items():
        b, f = n / secs, fe.get((pid, waker, woken), 0) / secs
        if b < MIN_BASE:
            continue
        act = fr.get(woken, 0) / max(br.get(woken, 0), 1)
        wact = fr.get(waker, 0) / max(br.get(waker, 0), 1)
        rows.append((f / b <= MAX_LEFT and act >= MIN_ACTIVE and wact >= MIN_WAKER, b, pid, waker, woken, f, act, wact))
    rows.sort(key=lambda r: (not r[0], -r[1]))
    names = {**bn, **fn}
    print(f"{'pid':>9} {'waker -> woken':36s} {'before/s':>9} {'now/s':>7} {'woken runs':>11} {'waker runs':>11}")
    for ok, b, pid, waker, woken, f, act, wact in rows[:8]:
        pair = f"{names.get(waker, '?')}({waker}) -> {names.get(woken, '?')}({woken})"
        print(f"{pid:>9} {pair:36s} {b:9.0f} {f:7.1f} {act:10.0%} {wact:10.0%}")
    bars = (f"the bars are a hand-off of {MIN_BASE}+ wake-ups per second in the baseline falling to "
            f"{MAX_LEFT:.0%} or less, with the woken thread still running {MIN_ACTIVE:.0%} and the waker "
            f"{MIN_WAKER:.0%} of their baseline")
    if rows and rows[0][0]:
        ok, b, pid, waker, woken, f, act, wact = rows[0]
        print(f"VERDICT: A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid {pid}, {names.get(waker, '?')} (tid {waker}) "
              f"woke {names.get(woken, '?')} (tid {woken}) {b:.0f} times per second before and {f:.1f} now, while "
              f"both still run ({act:.0%} and {wact:.0%} of their baseline switches): the consumer never waits for work "
              f"any more, so its queue is never empty")
    elif rows:
        ok, b, pid, waker, woken, f, act, wact = rows[0]
        print(f"VERDICT: NO STALLED HAND-OFF (largest: {names.get(waker, '?')} -> {names.get(woken, '?')} "
              f"{b:.0f}/s -> {f:.0f}/s, woken {act:.0%}, waker {wact:.0%}; {bars})")
    else:
        print(f"VERDICT: NO STALLED HAND-OFF (no hand-off of {MIN_BASE}+ per second in the baseline; {bars})")
    return bool(rows and rows[0][0])


def selftest():
    def wk(t, pid, tid, comm, wtid, wcomm):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host sched_waking: {{ cpu_id = 1 }}, {{ pid = {pid}, tid = {tid}, '
                f'procname = "{comm}", cgroup_ns = 1 }}, {{ comm = "{wcomm}", tid = {wtid}, prio = 120, target_cpu = 1 }}')
    def sw(t, pid, tid, comm, ntid, ncomm):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host sched_switch: {{ cpu_id = 1 }}, {{ pid = {pid}, tid = {tid}, '
                f'procname = "{comm}", cgroup_ns = 1 }}, {{ prev_comm = "{comm}", prev_tid = {tid}, prev_prio = 20, '
                f'prev_state = 1, next_comm = "{ncomm}", next_tid = {ntid}, next_prio = 20 }}')
    def prog(items, cons_runs, handoff):
        out = []
        for i in range(items):                     # producer runs and (maybe) wakes the consumer
            t = i * (10.0 / items)
            out.append(sw(t, 0, 0, "swapper/1", 11, "producer"))
            if handoff:
                out.append(wk(t + 1e-5, 7, 11, "producer", 12, "consumer"))
            out.append(sw(t + 2e-5, 7, 11, "producer", 0, "swapper/1"))
        for i in range(cons_runs):
            t = i * (10.0 / cons_runs) + 3e-5
            out += [sw(t, 0, 0, "swapper/2", 12, "consumer"), sw(t + 1e-5, 7, 12, "consumer", 0, "swapper/2")]
        return read(sorted(out))
    base = prog(5000, 5000, True)
    assert report(base, prog(5000, 3250, False), 10)          # consumer behind: no hand-off, both run
    assert not report(base, prog(5000, 5000, True), 10)       # healthy
    assert not report(base, prog(5000, 0, False), 10)         # consumer dead: another problem
    assert not report(base, prog(200, 200, True), 10)         # load fell: the producer slowed too
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    if len(sys.argv) != 4:
        sys.exit("usage: hand_off.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>")
    b, f, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
    report(read(open(b, errors="replace")), read(open(f, errors="replace")), s)
