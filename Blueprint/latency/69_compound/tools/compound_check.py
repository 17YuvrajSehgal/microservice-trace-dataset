#!/usr/bin/env python3
# compound_check.py - two faults at once: a CPU cap on a service AND a new connection for every call.
#
# A compound fault is two known problems together. Each half keeps its own tool and bars, unchanged:
#   cap_check.py  (blueprint 1)   CPU CAP ON ONE SERVICE
#   conn_rate.py  (blueprint 45)  A NEW CONNECTION FOR EVERY CALL
# This wrapper runs both on the same two slices and names the fault only when BOTH fire. One alone is that
# blueprint's fault, not this one. The point of the blueprint is the habit it teaches: after the first cause
# is found, keep looking - a second cause can sit under it.
#
# Usage:
#   python3 compound_check.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'sched_switch|sched_waking|sched_wakeup|net_dev_queue'
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def verdict(args):
    out = subprocess.run([sys.executable, os.path.join(HERE, args[0])] + args[1:], capture_output=True, text=True).stdout
    lines = [l for l in out.splitlines() if l.startswith("VERDICT")]
    return lines[-1] if lines else "VERDICT: (no output)"


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: compound_check.py <baseline_slice> <fault_slice> <secs>")
    base, fault, secs = sys.argv[1:]
    cap = verdict(["cap_check.py", base, fault, secs])
    churn = verdict(["conn_rate.py", fault, secs, base])
    print("cap_check: " + cap)
    print("conn_rate: " + churn)
    a, b = "CPU CAP ON ONE SERVICE" in cap, "A NEW CONNECTION FOR EVERY CALL" in churn
    if a and b:
        print("VERDICT: TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; "
              "see the two lines above)")
    else:
        print("VERDICT: NOT BOTH (" + ("only the CPU cap - blueprint 1" if a else "only connection churn - blueprint 45" if b
                                       else "neither fires") + ")")
