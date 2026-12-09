#!/usr/bin/env python3
# cache_steal.py - did ANOTHER process push this one's cached files out of memory?
#
# Two processes in one memory group (a pod, a parent cgroup) share its limit. When one of them reads a lot of
# new data, the group reaches its limit and the kernel reclaims - from everything in the group, including the
# other one's cached files. The other one then reads them from disk again. So:
#   victim   alive in the baseline; its disk reads rise sharply; it does little reclaiming itself
#   thief    another process that does memcg reclaim (mm_vmscan_memcg_reclaim_begin names who) - often new
# Lookalikes: its OWN memory limit too small (blueprint 4): the victim reclaims itself. Disk saturation
# (blueprint 16): reads slow, but nobody reclaims.
#
# Usage:
#   python3 cache_steal.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 cache_steal.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'mm_vmscan_memcg_reclaim_begin|block_rq_issue|sched_switch'
import re
import sys
from collections import Counter

READ_X = 10          # the victim's disk reads are at least 10x its baseline ...
MIN_MBS = 1.0        # ... and at least 1 MB a second
MIN_RECLAIM = 100    # the thief: at least this many memcg reclaims in the slice (5 a second over 20 s)
SELF_FRAC = 0.1      # the victim's own reclaims are under a tenth of the thief's
# Bars set 09-12-2026 from the mechanism, before the labelled runs were tested. C run 1 was looked at only to see
# the events: 0 memcg reclaims before, ~14 000 during, all by a new reader; host block reads up ~12x.
READ_FLAG = 4        # LTTng rwbs: bit 2 is a read
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, procname = "([^"]*)"')
BYTES = re.compile(r"bytes = (\d+)")
RWBS = re.compile(r"rwbs = (\d+)")


def read(lines):
    rd, rec, names, alive = Counter(), Counter(), {}, set()
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        ev, pid, name = m.groups()
        names.setdefault(pid, name); alive.add(pid)
        if ev == "mm_vmscan_memcg_reclaim_begin":
            rec[pid] += 1
        elif ev == "block_rq_issue":
            w, b = RWBS.search(line), BYTES.search(line)
            if w and b and int(w.group(1)) & READ_FLAG:
                rd[pid] += int(b.group(1))
    return {"rd": rd, "rec": rec, "names": names, "alive": alive}


def report(b, f, secs):
    mbs = lambda x: x / 1e6 / secs
    thieves = sorted(((n, p) for p, n in f["rec"].items()), reverse=True)
    print(f"memcg reclaims in {secs:g} s: " + (", ".join(f"{f['names'][p]} (pid {p}) {n} ({b['rec'][p]} before)" for n, p in thieves[:4])
                                               or "none"))
    rows = sorted(((f["rd"][p], p) for p in f["rd"] if p in b["alive"]), reverse=True)
    print(f"{'pid':>8} {'process':16} {'disk reads MB/s':>15} {'before':>7} {'own reclaims':>12}")
    for n, p in rows[:6]:
        print(f"{p:>8} {f['names'][p][:16]:16} {mbs(n):>15.2f} {mbs(b['rd'][p]):>7.2f} {f['rec'][p]:>12}")
    victims = [(n, p) for n, p in rows if mbs(n) >= MIN_MBS and n >= READ_X * max(b["rd"][p], 1)]
    for n, p in victims:
        th = [(r, q) for r, q in thieves if q != p and r >= MIN_RECLAIM and b["rec"][q] * READ_X <= r]
        if th and f["rec"][p] < SELF_FRAC * th[0][0]:
            r, q = th[0]
            print(f"VERDICT: A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT: {f['names'][p]} (pid {p}) now reads "
                  f"{mbs(n):.1f} MB/s from disk ({mbs(b['rd'][p]):.2f} before) and reclaimed {f['rec'][p]} times itself, while "
                  f"{f['names'][q]} (pid {q}) reclaimed {r} times in its memory group ({b['rec'][q]} before)")
            return
        if f["rec"][p] >= MIN_RECLAIM:
            print(f"VERDICT: NO NEIGHBOUR (but {f['names'][p]} (pid {p}) reads {mbs(n):.1f} MB/s from disk and reclaims "
                  f"{f['rec'][p]} times itself: its own memory limit - blueprint 4)")
            return
    print(f"VERDICT: NO NEIGHBOUR PUSHING A CACHE OUT (the bars: a process alive before reading {READ_X}x more and "
          f"{MIN_MBS} MB/s+ from disk, while another does {MIN_RECLAIM}+ memcg reclaims and it does under "
          f"{SELF_FRAC:.0%} of that itself)")


def selftest():
    def ev(e, pid, name, extra=""):
        return f'[00:00:01.000000] (+0.0) h {e}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "{name}" }}, {{ {extra} }}'
    rd = lambda pid, n: [ev("block_rq_issue", pid, "svc", "dev = 1, sector = 1, nr_sector = 128, bytes = 65536, tid = 1, rwbs = 4")] * n
    base = rd("5", 10) + [ev("sched_switch", "5", "svc")]
    import io, contextlib
    for fault, want in ((rd("5", 400) + [ev("mm_vmscan_memcg_reclaim_begin", "9", "cat")] * 200, "A NEIGHBOUR PUSHED"),
                        (rd("5", 400) + [ev("mm_vmscan_memcg_reclaim_begin", "5", "svc")] * 200, "its own memory limit"),
                        (rd("5", 400), "NO NEIGHBOUR PUSHING")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(fault), 20)
        assert want in buf.getvalue(), (want, buf.getvalue())
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: cache_steal.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
