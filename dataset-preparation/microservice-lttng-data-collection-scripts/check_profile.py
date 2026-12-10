#!/usr/bin/env python3
"""check_profile.py - what did a recorded trace ACTUALLY capture, per group of the kernel profile?

    python3 check_profile.py <ctf_trace_dir> [--bt babeltrace2] [--seconds N]

`lttng list` only says what was REQUESTED (and LTTng 2.15 changed its format, so counting its lines read 0
with the events on). This reads the trace itself: events per group of kernel_profile.sh, the share of the
trace each group takes, MB of trace per second, and whether the tracer discarded events. Run it on the gate
run of every new VM (run_gate.sh does), and on the first v4 run of a batch, BEFORE a campaign.

  OK       the group recorded events
  QUIET    no events, but the group only fires on some faults (oom, module loads, compaction ...)
  MISSING  no events from a group that fires on any busy host: the kernel or LTTng lacks it, or the
           wildcard is wrong (the 2026 `vmscan_*` bug). Exit code 1.
  LOST     the tracer discarded events: raise KERNEL_NUM_SUBBUF before the campaign. Exit code 1.

--seconds N decodes only the first N seconds (a gate trace is short; a campaign run need not be read whole).
"""
import argparse
import fnmatch
import os
import re
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
# groups that fire on any busy host within a minute; the others fire only on some faults
# softirq_* is not here: LTTng names those events irq_softirq_*, so they count under irq_* (checked 08-12-2026
# on a v4 trace: softirq_* 0 events, irq_* 168k). The wildcard is dead but harmless; it stays for other kernels.
# x86_exceptions_page_fault_* is not here: its LTTng probe is not built for the VM's kernel (09-12-2026); the
# kprobe kp_filemap_fault stands for "faults happen" instead. net_* is not here: a v4 run with no network traffic
# (the disk programs) records none in 30 s.
ALWAYS = {"sched_*", "irq_*", "timer_*", "napi_*", "skb_*", "block_*", "writeback_*", "signal_*", "kp_filemap_fault"}


def groups():
    txt = open(os.path.join(HERE, "kernel_profile.sh"), encoding="utf-8").read()
    base = re.search(r"STRATA_KERNEL_GROUPS_BASE='([^']*)'", txt).group(1).split()
    v5 = re.search(r"STRATA_KERNEL_GROUPS_V5='([^']*)'", txt).group(1).split()
    kp = re.search(r"STRATA_KERNEL_KPROBES='([^']*)'", txt)
    return base + v5 + ["kp_" + f for f in (kp.group(1).split() if kp else [])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("trace")
    ap.add_argument("--bt", default=os.environ.get("BT2", "babeltrace2"))
    ap.add_argument("--seconds", type=float, default=0)
    a = ap.parse_args()
    grp = groups()
    files = [f for _, _, fs in os.walk(a.trace) for f in fs]
    if any(f.endswith('.gz') for f in files) and not any(f.startswith('channel') and not f.endswith('.gz') for f in files):
        print(f"trace {a.trace} is gzipped (a packaged run): unpack a copy first - babeltrace reads plain CTF only")
        sys.exit(2)
    counts, other, first, last = Counter(), Counter(), None, None
    p = subprocess.Popen([a.bt, a.trace], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace")
    ev_re = re.compile(r"^\[(\d+):(\d+):(\d+)\.(\d+)\] \(\+[^)]*\) \S+ (\w+):")
    for line in p.stdout:
        m = ev_re.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1e9
        first = t if first is None else first
        last = t
        if a.seconds and t - first > a.seconds:
            p.kill()
            break
        ev = m.group(5)
        if ev.startswith(("syscall_entry_", "syscall_exit_", "compat_syscall_")):
            counts["syscalls (all)"] += 1
            continue
        for g in grp:
            if fnmatch.fnmatch(ev, g):
                counts[g] += 1
                break
        else:
            other[ev] += 1
    err = p.stderr.read() if p.poll() is not None or not a.seconds else ""
    lost = sum(int(x) for x in re.findall(r"(\d+) (?:discarded|lost) event", err, re.I))
    span = max((last or 0) - (first or 0), 1e-9)
    total = sum(counts.values()) + sum(other.values())
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(a.trace) for f in fs)
    print(f"trace {a.trace}\n{total:,} events in {span:.1f} s; trace on disk {size / 1e6:,.0f} MB "
          f"(~{size / 1e6 / span:,.1f} MB/s over the decoded span)" + (f" [first {a.seconds:.0f} s only]" if a.seconds else ""))
    print(f"{'group':34s} {'events':>12s} {'share':>7s}  status")
    bad = 0
    for g in ["syscalls (all)"] + grp:
        n = counts[g]
        st = "OK" if n else ("MISSING" if g in ALWAYS else "QUIET")
        bad += st == "MISSING"
        print(f"{g:34s} {n:12,d} {100 * n / max(total, 1):6.1f}%  {st}")
    if other:
        print("events outside the profile:", dict(other.most_common(5)))
    if lost:
        print(f"LOST: the tracer discarded {lost:,} events - raise KERNEL_NUM_SUBBUF before the campaign")
    print("RESULT:", "FAIL" if (bad or lost) else "OK")
    sys.exit(1 if (bad or lost) else 0)


if __name__ == "__main__":
    main()
