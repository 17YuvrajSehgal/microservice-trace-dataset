#!/usr/bin/env python3
# blk_wait.py - a disk writer's syncs got slow: is the DEVICE slow, or is its I/O held back BEFORE the device?
#
# A sync (fsync/fdatasync) waits until the writer's data is on the device. It gets slower when:
#   SLOW DEVICE    each I/O takes longer in the device stack: the time from the I/O being queued on a stacked
#                  device to being passed down (block_bio_queue -> block_bio_remap, e.g. device-mapper), or
#                  from the request being issued to the device to its completion (block_rq_issue -> complete)
#   HELD BEFORE    the device stack is as fast as before, so the time is lost BEFORE the block layer - an I/O
#   THE DEVICE     limit on the writer's cgroup (io.max) holds its I/O back, and the block tracepoints never
#                  see the wait; only fewer I/Os arrive
# A wait of seconds with no I/O at all is a frozen file system (blueprint 58), not either of these.
# Only sync calls count: a writer slowed by the dirty-page limit (blueprint 74) waits in write(), not in fsync.
#
# Usage:
#   python3 blk_wait.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 blk_wait.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_(entry|exit)_(fsync|fdatasync)|block_(bio_queue|bio_remap|rq_issue|rq_complete)|sched_switch'
import re
import sys
from collections import defaultdict

SLOW_X = 5        # the writer's mean sync time is at least 5x its baseline ...
MIN_MS = 5        # ... and at least 5 ms
MIN_SYNCS = 20    # a writer: at least this many syncs in the baseline
DEV_X = 5         # SLOW DEVICE: one device stage's median at least 5x its baseline
DEV_FLAT = 2      # HELD BEFORE: every device stage within 2x of its baseline
FREEZE_S = 1.0    # any sync of a second or more: a freeze (blueprint 58), not this
MIN_IO = 20       # a device stage needs this many timed I/Os in both slices to count
# Bars set 09-12-2026 from the mechanism, before the labelled runs were tested. C run 1 of slow_device and io_cap
# (and one healthy twin) were looked at only to see where the time goes: dm-delay's remap 0.001 -> 20.5 ms with the
# disk below unchanged; io.max changed no block stage at all.
# CHANGED AFTER THE FIRST TEST (09-12-2026; slow_device 15/15, io_cap 3/15, no false alarm): the writer's sync was
# compared by its MEDIAN. io.max is a budget per time slice: about half the syncs still pass at once (~5 ms) and the
# rest wait out the slice (~99 ms), so the median hardly moved (x1.3-2.5) while the mean rose ~12x and p90 ~22x;
# healthy twins flat on all three. The writer's MEAN sync time (the time it loses) is used now; bars unchanged.
# CHANGED AFTER THE SWEEP OF ALL 1079 RUNS (10-12-2026, IN-SAMPLE; 66 fired on 7 other runs, 5 of them rt_hog):
# a writer starved of CPU (a real-time hog, a CPU cap) also takes longer in fsync - but it waits RUNNABLE, for a
# CPU, not blocked on I/O. Now only the time the syncing thread was off the CPU BLOCKED (sched_switch prev_state
# not 0) counts. A slow device and an I/O limit both block the thread; CPU starvation does not. Bars unchanged.
SYNCS = ("fsync", "fdatasync")
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"(.*)$')
SW = re.compile(r"prev_tid = (\d+), prev_prio = -?\d+, prev_state = (\d+), next_comm = \"[^\"]*\", next_tid = (\d+)")
BLK = re.compile(r"\{ dev = (\d+), sector = (\d+)")
OLD = re.compile(r"old_dev = (\d+), old_sector = (\d+)")


def med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else 0.0


def read(lines):
    syncs = defaultdict(list); names = {}
    stage = defaultdict(list)                     # (dev, "remap"|"device") -> seconds
    pend, q, iss = {}, {}, {}
    out_at, blocked = {}, {}            # tid -> (time it left the CPU, blocked?); tid -> blocked s in this sync
    last, day = 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        ev, pid, tid, name, rest = m.group(4), m.group(5), m.group(6), m.group(7), m.group(8)
        if ev == "sched_switch":
            w = SW.search(rest)
            if w:
                prev, state, nxt = w.groups()
                if prev in pend:
                    out_at[prev] = (t, state != "0")
                if nxt in out_at:
                    t0, blk = out_at.pop(nxt)
                    if blk and nxt in pend:
                        blocked[nxt] = blocked.get(nxt, 0.0) + t - t0
            continue
        if ev.startswith("block_"):
            b = BLK.search(rest)
            if not b:
                continue
            k = b.groups()
            if ev == "block_bio_queue":
                q.setdefault(k, t)
            elif ev == "block_bio_remap":
                o = OLD.search(rest)
                if o and o.groups() in q:
                    stage[(o.group(1), "remap")].append(t - q.pop(o.groups()))
            elif ev == "block_rq_issue":
                iss[k] = t
            elif ev == "block_rq_complete" and k in iss:
                stage[(k[0], "device")].append(t - iss.pop(k))
            continue
        kind, _, sc = ev[8:].partition("_")
        if sc not in SYNCS:
            continue
        names[pid] = name
        if kind == "entry":
            pend[tid] = t; blocked[tid] = 0.0
        elif tid in pend:
            pend.pop(tid); out_at.pop(tid, None)
            syncs[pid].append(blocked.pop(tid, 0.0))    # blocked time only (see the header)
    return {"syncs": syncs, "names": names, "stage": stage}


def devname(d):
    d = int(d)
    return f"{d >> 20}:{d & 0xFFFFF}"


def report(b, f, secs):
    print(f"{'device':>8} {'stage':7} {'I/Os before':>11} {'median ms':>10} {'now':>6} {'median ms':>10} {'x':>6}")
    grown, keys = [], sorted(set(b["stage"]) & set(f["stage"]))
    for k in keys:
        nb, nf = len(b["stage"][k]), len(f["stage"][k])
        if nb < MIN_IO or nf < MIN_IO:
            continue
        mb, mf = med(b["stage"][k]), med(f["stage"][k])
        x = mf / mb if mb > 0 else 0.0
        grown.append((x, devname(k[0]), k[1], mb, mf))
        print(f"{devname(k[0]):>8} {k[1]:7} {nb:>11} {mb * 1e3:>10.3f} {nf:>6} {mf * 1e3:>10.3f} {x:>6.1f}")
    grown.sort(reverse=True)
    writers = []
    for pid, v in f["syncs"].items():
        bv = b["syncs"].get(pid, [])
        if len(bv) < MIN_SYNCS or not v:
            continue
        mean = lambda x: sum(x) / len(x)
        writers.append((mean(v) / max(mean(bv), 1e-9), pid, f["names"][pid], mean(bv), mean(v), max(v), len(bv), len(v)))
    writers.sort(reverse=True)
    print(f"{'pid':>8} {'writer':16} {'syncs before':>12} {'mean ms':>10} {'now':>5} {'mean ms':>10} {'longest ms':>10}")
    for x, pid, name, mb, mf, mx, nb, nf in writers[:5]:
        print(f"{pid:>8} {name[:16]:16} {nb:>12} {mb * 1e3:>10.3f} {nf:>5} {mf * 1e3:>10.3f} {mx * 1e3:>10.1f}")
    slow = [w for w in writers if w[0] >= SLOW_X and w[4] * 1e3 >= MIN_MS]
    if not slow:
        top = writers[0] if writers else None
        print("VERDICT: NO SLOW SYNCS" + (f" (most: {top[2]} (pid {top[1]}) x{top[0]:.1f}, mean {top[4] * 1e3:.2f} ms; the bar is "
              f"{SLOW_X}x and {MIN_MS} ms for a process with {MIN_SYNCS}+ syncs before)" if top else " (no process synced in both slices)"))
        return
    x, pid, name, mb, mf, mx, nb, nf = slow[0]
    what = f"{name} (pid {pid}) syncs are blocked {mf * 1e3:.1f} ms on average ({mb * 1e3:.2f} ms before, x{x:.0f})"
    if mx >= FREEZE_S:
        print(f"VERDICT: NOT A SLOW DEVICE OR AN I/O LIMIT: {what}, but one waited {mx:.1f} s - a frozen file system "
              f"(blueprint 58)")
    elif grown and grown[0][0] >= DEV_X:
        g = grown[0]
        print(f"VERDICT: THE DEVICE IS SLOW: {what}; on device {g[1]} each I/O's {g[2]} stage takes {g[4] * 1e3:.2f} ms "
              f"({g[3] * 1e3:.3f} ms before, x{g[0]:.0f})")
    elif not grown or grown[0][0] < DEV_FLAT:
        change = f"largest change x{grown[0][0]:.1f}" if grown else "no timed device stage"
        print(f"VERDICT: I/O IS HELD BACK BEFORE THE DEVICE: {what}, while every device stage is as fast as before "
              f"({change}) - an I/O limit on the writer (io.max) or a throttle above the block layer")
    else:
        print(f"VERDICT: SLOW SYNCS, CAUSE UNCLEAR: {what}; the device stack slowed x{grown[0][0]:.1f} (between {DEV_FLAT}x and "
              f"{DEV_X}x)")


def selftest():
    def ev(t, e, extra="", pid="9"):
        return f'[00:00:{t:09.6f}] (+0.0) h {e}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "w" }}, {{ {extra} }}'
    def sw(t, prev, state, nxt):
        return ev(t, "sched_switch", f'prev_comm = "x", prev_tid = {prev}, prev_prio = 20, prev_state = {state}, '
                                     f'next_comm = "y", next_tid = {nxt}, next_prio = 20')
    def run(sync_s, remap_s, state=2):
        out = []
        for i in range(40):
            t = i * 0.2
            out += [ev(t, "syscall_entry_fsync", "fd = 3"), sw(t + 0.00001, 9, state, 0), sw(t + sync_s - 0.00001, 0, 0, 9),
                    ev(t + sync_s, "syscall_exit_fsync", "ret = 0"),
                    ev(t, "block_bio_queue", f"dev = 264241152, sector = {i}"),
                    ev(t + remap_s, "block_bio_remap", f"dev = 7340038, sector = {i}, old_dev = 264241152, old_sector = {i}")]
        return out
    base = run(0.001, 0.000002)
    import io, contextlib
    for fault, want in ((run(0.04, 0.02), "THE DEVICE IS SLOW"), (run(0.04, 0.000002), "HELD BACK BEFORE"),
                        (run(0.001, 0.000002), "NO SLOW SYNCS"), (run(1.5, 0.000002), "frozen file system"),
                        (run(0.04, 0.000002, state=0), "NO SLOW SYNCS")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(fault), 20)
        assert want in buf.getvalue(), (want, buf.getvalue())
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: blk_wait.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
