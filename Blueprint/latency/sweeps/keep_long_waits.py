#!/usr/bin/env python3
# keep_long_waits.py - filter a babeltrace text stream down to the long waits db_waits.py reads.
#
#   babeltrace2 ... | grep -E 'syscall_(entry|exit)_(poll|...|read):' | python3 keep_long_waits.py > out.txt
#
# db_waits.py (blueprint 63) counts only waits of 0.5 s or more. On a busy service the read, recv
# and poll calls of 20 s are 37+ million lines (16.7 GB of text, measured 30-11-2026 on a Train
# Ticket run), almost all of them microseconds long. This keeps an entry line and its exit line
# only when the call lasted MIN_S or more, so db_waits.py gives the same answer from a file that
# is a few kilobytes. Streaming: nothing but the pending entries is held in memory.
import re
import sys

MIN_S = 0.4            # below db_waits.LONG_S (0.5 s), so no wait it counts can be dropped
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_(\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = \d+, tid = (\d+),')


def run(inp, out):
    pend, last, day = {}, 0.0, 0.0
    for line in inp:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        tid = m.group(6)
        if m.group(4) == "entry":
            pend[tid] = (t, line)
            continue
        p = pend.pop(tid, None)
        if p and t - p[0] >= MIN_S:
            out.write(p[1]); out.write(line)


def selftest():
    import io
    def ev(t, kind, tid, ret=""):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host syscall_{kind}_poll: {{ cpu_id = 1 }}, '
                f'{{ pid = 7, tid = {tid}, procname = "c", cgroup_ns = 1 }}, {{ {ret or "nfds = 1"} }}\n')
    lines = [ev(0.0, "entry", 1), ev(0.001, "exit", 1, "ret = 1"),        # short: dropped
             ev(1.0, "entry", 2), ev(2.0, "exit", 2, "ret = 1"),          # 1 s: kept
             ev(3.0, "entry", 3), ev(3.45, "exit", 3, "ret = 0")]         # 0.45 s: kept (>= MIN_S)
    out = io.StringIO()
    run(lines, out)
    kept = out.getvalue().splitlines()
    assert len(kept) == 4 and "tid = 2" in kept[0] and "tid = 3" in kept[2], kept
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    run(sys.stdin, sys.stdout)
