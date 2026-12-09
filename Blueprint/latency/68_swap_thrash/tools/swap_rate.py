#!/usr/bin/env python3
# swap_rate.py - find a process whose own memory is being swapped out and read back again and again.
#
# When a program's memory limit (or the host) is too small for the memory it keeps using, the kernel writes
# some of its pages to swap; the program touches them again a moment later and has to fault them back in.
# Each fault on a swapped-out page goes through do_swap_page, recorded by the kprobe kp_do_swap_page (kernel
# profile v5.1, 08-12-2026), which names the process that faulted.
#
# For each process seen in the baseline:
#   swap-ins     kp_do_swap_page naming it, in the suspect slice and in the baseline
#   reclaim      memcg reclaim it had to do itself (mm_vmscan_memcg_reclaim_begin)
# and, for the host, pages written to swap (kp_swap_writeout).
#
# Usage:
#   python3 swap_rate.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 swap_rate.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'kp_|mm_vmscan_memcg_reclaim_begin|sched_switch'
#   (sched_switch only marks who was alive in the baseline)
import re
import sys
from collections import Counter

MIN_SWAPIN = 1000      # swap-ins naming one process in the slice (50 a second over 20 s)
BASE_FRAC = 0.1        # ... and the baseline had at most a tenth of that
# Bars set 09-12-2026 from what thrashing is (a steady stream of faults on swapped pages, not a few), before
# any labelled run was tested. Go run 1 was looked at only to see the events: 0 before, ~221 000 in 20 s during.
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    swapin, reclaim, names, alive = Counter(), Counter(), {}, set()
    out = 0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        ev, pid, name = m.groups()
        names[pid] = name; alive.add(pid)
        if ev == "kp_do_swap_page":
            swapin[pid] += 1
        elif ev == "kp_swap_writeout":
            out += 1
        elif ev == "mm_vmscan_memcg_reclaim_begin":
            reclaim[pid] += 1
    return {"in": swapin, "rec": reclaim, "names": names, "alive": alive, "out": out}


def report(b, f, secs):
    rows = sorted(((f["in"][p], p) for p in f["in"] if p in b["alive"]), reverse=True)
    print(f"host: pages written to swap {b['out']} before, {f['out']} now (in {secs:g} s)")
    print(f"{'pid':>8} {'process':16} {'swap-ins':>9} {'before':>7} {'own reclaim':>11} {'before':>7}")
    for n, p in rows[:8]:
        print(f"{p:>8} {f['names'][p][:16]:16} {n:>9} {b['in'][p]:>7} {f['rec'][p]:>11} {b['rec'][p]:>7}")
    hit = [(n, p) for n, p in rows if n >= MIN_SWAPIN and b["in"][p] <= BASE_FRAC * n]
    if hit:
        n, p = hit[0]
        print(f"VERDICT: A PROCESS IS THRASHING ON SWAP: {f['names'][p]} (pid {p}) faulted {n} pages back from swap in "
              f"{secs:g} s ({n / secs:.0f} a second; {b['in'][p]} before) while the host wrote {f['out']} pages to swap "
              f"({b['out']} before)")
    elif rows:
        n, p = rows[0]
        print(f"VERDICT: NO SWAP THRASHING (most: {f['names'][p]} (pid {p}) {n} swap-ins, {b['in'][p]} before; the bar is "
              f"{MIN_SWAPIN} in the slice and at most a tenth of that before)")
    else:
        print("VERDICT: NO SWAP THRASHING (no swap-ins by a process seen in the baseline)")


def selftest():
    def ev(e, pid="7", name="p"):
        return f'[00:00:01.000000] (+0.0) h {e}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "{name}" }}'
    base = [ev("sched_switch")]
    import io, contextlib
    for f, want in ((base + [ev("kp_do_swap_page")] * 1500, "THRASHING"), (base + [ev("kp_do_swap_page")] * 50, "NO SWAP"),
                    ([ev("kp_do_swap_page", "9")] * 5000, "NO SWAP")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: swap_rate.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
