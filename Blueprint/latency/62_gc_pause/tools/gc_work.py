#!/usr/bin/env python3
# gc_work.py - find a garbage-collected program that spends far more of its time collecting.
#
# A program in Java, Go, Node and the like frees memory by running a garbage collector. When
# its live data comes close to the heap limit, the collector runs again and again; in Java and
# Node it also stops the program's own threads while it works, so answers pause. The kernel
# sees the collector's threads (Java names them "GC Thread#n", "G1 Conc#n", "VM Thread") on the
# CPU, and - in runtimes that hand memory back to the kernel after a collection (Go, Node) -
# a stream of madvise and munmap calls.
#
# For each process, in a baseline slice and a suspect slice:
#   gc cpu     CPU time of its threads with a collector's name (ms per second)
#   hand-back  madvise calls per second (munmap is not counted: it also frees thread stacks)
#   cpu        CPU time of the whole process
#
# Usage:
#   python3 gc_work.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 gc_work.py --selftest
#
#   both slices cut with: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'sched_switch|syscall_entry_madvise|syscall_entry_munmap|sched_process_fork'
import re
import sys
from collections import defaultdict

GC_NAMES = re.compile(r"^(GC Thread|G1 |VM Thread|ZWorker|ZDirector|Shenandoah|ParGC|V8 GC|v8:gc|Go GC)")
MIN_GC_CPU = 0.05      # route 1: collector-named threads use 50 ms of CPU per second
MIN_GC_RISE = 5        # ... 5 times their baseline (baseline counted as 2 ms/s at least)
MIN_BACK = 50          # route 2: madvise calls per second
MIN_BACK_RISE = 10     # ... 10 times the baseline (baseline counted as 2/s at least)
MIN_CPU_RISE = 1.5     # ... and the process uses 1.5 times its baseline CPU
MAX_STARTS = 0.5       # ... and it starts fewer threads than this share of its madvise calls
# CHANGED AFTER THE RE-TEST (01-12-2026): MAX_STARTS added. Counting madvise only (the first change) did not stop
# the 13 connection-churn alarms: a thread-per-connection server releases each finished thread's stack with
# madvise too - the C server made 800 thread starts and 800 madvise calls in 2 s, one release per thread. A
# collector starts no threads. Thread starts are sched_process_fork events (cut them into the slice).
# Bars set before the first labelled run was read in full (30-11-2026), from what a collector
# under pressure does. Runs 1 of Java, Go and Node were looked at only to see the events
# (Java: 6 GC threads at ~21 ms/s, none before; Go: madvise 4 -> 1,067/s; Node: munmap 0 -> 178/s).
# CHANGED AFTER THE SWEEP OF ALL 895 RUNS (30-11-2026): the hand-back route counts madvise only. munmap also
# frees thread stacks, so a server with a thread per connection fired it under connection churn (C, Java,
# Python: 400-800 munmap per second; 13 of the 21 alarms). The labelled runs pass on madvise alone: Go about
# 1,060-1,210 per second, Node about 90-108 (both about 0 before). The other 8 alarms are real collector work
# (a Train Ticket JVM under a memory cap or restarting; toxiproxy, a Go program, collecting more under 3x load).
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
SW = re.compile(r'prev_comm = "([^"]*)", prev_tid = (\d+), .*?next_tid = (\d+)')


def read(lines):
    """pid -> {name, cpu, gc, back}"""
    out = defaultdict(lambda: {"name": "", "cpu": 0.0, "gc": 0.0, "back": 0, "starts": 0})
    on = {}                                        # tid -> time it went on CPU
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
        if ev == "sched_switch":
            s = SW.search(line)
            if not s:
                continue
            pcomm, ptid, ntid = s.groups()
            st = on.pop(ptid, None)
            if st is not None and pid != "0":      # the event runs in the context of the task leaving
                p = out[pid]
                p["cpu"] += t - st
                if GC_NAMES.match(pcomm):
                    p["gc"] += t - st
                if pcomm == m.group(7) or not p["name"]:
                    p["name"] = m.group(7)
            on[ntid] = t
        elif ev == "sched_process_fork":             # runs in the parent's context: one thread or process started
            out[pid]["starts"] += 1
        elif ev == "syscall_entry_madvise":
            out[pid]["back"] += 1
            out[pid]["name"] = out[pid]["name"] or m.group(7)
    return out


def report(base, fault, secs):
    rows = []
    for pid, p in fault.items():
        b = base.get(pid, {"cpu": 0.0, "gc": 0.0, "back": 0})
        gc, bgc = p["gc"] / secs, b["gc"] / secs
        back, bback = p["back"] / secs, b["back"] / secs
        cpu, bcpu = p["cpu"] / secs, b["cpu"] / secs
        r1 = gc >= MIN_GC_CPU and gc >= MIN_GC_RISE * max(bgc, 0.002)
        r2 = (back >= MIN_BACK and back >= MIN_BACK_RISE * max(bback, 2) and bcpu > 0 and cpu >= MIN_CPU_RISE * bcpu
              and p["starts"] / secs < MAX_STARTS * back)
        rows.append((r1 or r2, gc + back / 1000, pid, p["name"], gc, bgc, back, bback, cpu, bcpu, r1))
    rows.sort(reverse=True)
    print(f"{'pid':>9} {'name':16s} {'gc cpu':>8} {'before':>7} {'hand-back/s':>11} {'before':>7} {'cpu':>7} {'before':>7}")
    for _, _, pid, name, gc, bgc, back, bback, cpu, bcpu, _ in rows[:8]:
        print(f"{pid:>9} {name:16s} {gc * 1000:6.1f}ms {bgc * 1000:5.1f}ms {back:11.1f} {bback:7.1f} {cpu * 1000:5.0f}ms {bcpu * 1000:5.0f}ms")
    bars = (f"the bars are collector threads at {MIN_GC_CPU * 1000:.0f} ms/s and {MIN_GC_RISE}x the baseline, or "
            f"{MIN_BACK} madvise per second at {MIN_BACK_RISE}x the baseline with {MIN_CPU_RISE}x the CPU")
    if rows and rows[0][0]:
        _, _, pid, name, gc, bgc, back, bback, cpu, bcpu, r1 = rows[0]
        how = (f"its collector threads used {gc * 1000:.0f} ms of CPU per second ({bgc * 1000:.1f} before)" if r1 else
               f"it handed memory back {back:.0f} times per second ({bback:.0f} before) while its CPU rose from "
               f"{bcpu * 1000:.0f} to {cpu * 1000:.0f} ms per second")
        print(f"VERDICT: THE GARBAGE COLLECTOR IS BUSY: {name} (pid {pid}) - {how}")
    elif rows:
        _, _, pid, name, gc, bgc, back, bback, cpu, bcpu, _ = rows[0]
        print(f"VERDICT: NO BUSY COLLECTOR (most: {name} (pid {pid}) collector {gc * 1000:.1f} ms/s, hand-back "
              f"{back:.0f}/s ({bback:.0f} before), cpu {bcpu * 1000:.0f} -> {cpu * 1000:.0f} ms/s; {bars})")
    else:
        print(f"VERDICT: NO BUSY COLLECTOR (nothing in the slice; {bars})")
    return bool(rows and rows[0][0])


def selftest():
    def sw(t, pid, ptid, pcomm, ntid):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host sched_switch: {{ cpu_id = 1 }}, {{ pid = {pid}, tid = {ptid}, '
                f'procname = "{pcomm}", cgroup_ns = 1 }}, {{ prev_comm = "{pcomm}", prev_tid = {ptid}, prev_prio = 20, '
                f'prev_state = 1, next_comm = "x", next_tid = {ntid}, next_prio = 20 }}')
    def sc(t, pid, name, call):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host syscall_entry_{call}: {{ cpu_id = 1 }}, {{ pid = {pid}, '
                f'tid = {pid}, procname = "{name}", cgroup_ns = 1 }}, {{ start = 1 }}')
    def prog(gc_ms, main_ms, back, name="java", gcname="GC Thread#0"):
        out = []
        for i in range(100):                       # 100 rounds of 0.1 s
            t = i * 0.1
            out += [sw(t, 0, 0, "swapper/1", 11), sw(t + gc_ms / 1e4, 7, 11, gcname, 12),
                    sw(t + gc_ms / 1e4 + main_ms / 1e4, 7, 12, name, 0)]
            out += [sc(t + 0.05 + j * 1e-5, 7, name, "madvise") for j in range(back // 10)]
        return read(sorted(out))
    assert report(prog(0.1, 15, 0), prog(130, 26, 0), 10)                                     # Java
    assert report(prog(0, 50, 4, "gcpause_go", "gcpause_go"), prog(0, 150, 1067, "gcpause_go", "gcpause_go"), 10)  # Go
    assert not report(prog(0.1, 15, 0), prog(0.1, 15, 0), 10)                                 # healthy
    assert not report(prog(0, 50, 4, "a", "a"), prog(0, 50, 1000, "a", "a"), 10)             # hand-back, no CPU rise
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    if len(sys.argv) != 4:
        sys.exit("usage: gc_work.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>")
    b, f, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
    report(read(open(b, errors="replace")), read(open(f, errors="replace")), s)
