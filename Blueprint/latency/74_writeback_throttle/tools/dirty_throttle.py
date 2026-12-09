#!/usr/bin/env python3
# dirty_throttle.py - find a writer the kernel holds back because too much of the host's memory is dirty.
#
# A buffered write only copies data into the page cache. When the dirty pages pass the host's dirty limit
# (vm.dirty_bytes / dirty_ratio), the kernel makes the WRITER itself wait inside write() (balance_dirty_pages)
# until writeback catches up. The tracepoint writeback_balance_dirty_pages names that writer each time.
#
# For each process that wrote in the baseline:
#   throttled   writeback_balance_dirty_pages events naming it, in the suspect slice and in the baseline
#   writes      its write-type calls and their mean time, before and now (how much the wait costs it)
#
# Usage:
#   python3 dirty_throttle.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 dirty_throttle.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'writeback_balance_dirty_pages|syscall_(entry|exit)_(write|pwrite64|writev|pwritev)'
import re
import sys
from collections import defaultdict

MIN_THROTTLED = 50     # throttle events naming one writer in the slice (2.5 a second over 20 s)
MAX_BASE = 5           # ... and at most this many in the baseline: a writer always at the limit is not a change
MIN_BASE_WRITES = 100  # a writer: at least this many write calls in the baseline
# Bars set 09-12-2026 from what the mechanism is, before any labelled run was tested. C run 1 was looked at
# only to see the events: 0 throttle events before, about 10 000 in 20 s during the fault.
CALLS = ("write", "pwrite64", "writev", "pwritev")
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')


def read(lines):
    """pid -> {name, thr: throttle events, n: write calls, t: total seconds in them}"""
    out = defaultdict(lambda: {"name": "", "thr": 0, "n": 0, "t": 0.0})
    pend, last, day = {}, 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        ev, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7)
        p = out[pid]; p["name"] = name
        if ev == "writeback_balance_dirty_pages":
            p["thr"] += 1
            continue
        kind, _, sc = ev[8:].partition("_")
        if sc not in CALLS:
            continue
        if kind == "entry":
            pend[tid] = t
        elif tid in pend:
            p["n"] += 1; p["t"] += t - pend.pop(tid)
    return out


def report(base, fault, secs):
    rows = []
    for pid, f in fault.items():
        b = base.get(pid)
        if not b or b["n"] < MIN_BASE_WRITES:          # not a writer before (or a process that only appeared now)
            continue
        mean = lambda p: p["t"] / p["n"] * 1e3 if p["n"] else 0.0
        rows.append((f["thr"], pid, f["name"], b["thr"], b["n"] / secs, f["n"] / secs, mean(b), mean(f)))
    rows.sort(reverse=True)
    print(f"{'pid':>8} {'process':16} {'throttled':>9} {'before':>6} {'writes/s before':>15} {'now':>7} "
          f"{'mean write ms before':>20} {'now':>8}")
    for thr, pid, name, bthr, bw, fw, bm, fm in rows[:8]:
        print(f"{pid:>8} {name[:16]:16} {thr:>9} {bthr:>6} {bw:>15.0f} {fw:>7.0f} {bm:>20.3f} {fm:>8.3f}")
    hit = [r for r in rows if r[0] >= MIN_THROTTLED and r[3] <= MAX_BASE]
    if hit:
        thr, pid, name, bthr, bw, fw, bm, fm = hit[0]
        print(f"VERDICT: A WRITER IS HELD AT THE DIRTY LIMIT: {name} (pid {pid}) was made to wait in balance_dirty_pages "
              f"{thr} times in {secs:g} s ({bthr} before); its writes took {fm:.3f} ms on average ({bm:.3f} ms before), "
              f"{fw:.0f} a second ({bw:.0f} before)")
    elif rows:
        thr, pid, name, bthr, *_ = rows[0]
        print(f"VERDICT: NO WRITER HELD AT THE DIRTY LIMIT (most: {name} (pid {pid}) {thr} times, {bthr} before; the bars are "
              f"{MIN_THROTTLED} in the slice and at most {MAX_BASE} before, for a process with {MIN_BASE_WRITES}+ writes before)")
    else:
        print("VERDICT: NO WRITER HELD AT THE DIRTY LIMIT (no process wrote in both slices)")


def selftest():
    def ev(t, e, pid="10", name="w"):
        return f'[00:00:{t:09.6f}] (+0.0) h {e}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "{name}" }}'
    base = [x for i in range(200) for x in (ev(i * 0.01, "syscall_entry_pwrite64"), ev(i * 0.01 + 0.0001, "syscall_exit_pwrite64"))]
    fault = base + [ev(5 + i * 0.01, "writeback_balance_dirty_pages") for i in range(60)]
    import io, contextlib
    for f, want in ((fault, "A WRITER IS HELD"), (base, "NO WRITER HELD")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit(__doc__ or "usage: dirty_throttle.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
