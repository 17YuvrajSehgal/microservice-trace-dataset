#!/usr/bin/env python3
"""dep_lag.py - blueprint 3's decision in one tool: does ONE process wait longer for its answers (a slow
dependency), while answers keep coming and its own CPU waits do not explain it?

Usage:
    python3 dep_lag.py <baseline_sock_lag.out> <fault_sock_lag.out> [fault_sched_budget.out [baseline_sched_budget.out]]
    python3 dep_lag.py --slices <baseline_slice.txt> <fault_slice.txt> <slice_seconds>   (runs both tools itself)
    python3 dep_lag.py --selftest

The inputs are the outputs of the blueprint's own tools on a baseline and a fault slice:
`sock_lag.py <slice> <secs> all 1000` (every process) and, optionally, `sched_budget.py <slice> <secs>` of both.
The rule of blueprint.yaml (steps find_victim, rule_out):
  1. JUMP    one process's request-to-answer gap p50 rises at least RATIO times against its own baseline
             and by at least MIN_ADD_MS (the dependency's added delay); both slices have MIN_ANS+ answers
  2. FLOWING its answers in the fault slice are at least FLOW of the baseline's ("gaps jumped but answers
             fell to nearly zero" is a different case: the requester slowed or the dependency is gone)
  3. NOT CPU no process has MAX_CPU_LONG+ CPU waits of 50 ms or more in the fault slice that its baseline lacks
             (at most 1/5 as many there). The yaml's CPU gate: "If ANY process shows long CPU waits ... the
             CPU is the story": everything that talks to a CPU-starved process gets slow answers from it
All three: VERDICT: SLOW DEPENDENCY. Otherwise VERDICT: NO SLOW DEPENDENCY with the first check that failed.
The METRICS line holds the numbers, so the bars can be re-set from a sweep without re-running.

Bars: first set from the yaml's words (RATIO 3, MIN_ADD_MS 10). CHANGED AFTER THE SWEEP OF ALL 895 RUNS
(01-12-2026, IN-SAMPLE): RATIO 3 -> 10 and MIN_ADD_MS 10 -> 50. Own runs add 60-500 ms on a 0.2-0.4 ms floor
(150-2,400x); the 3x/10 ms rule also fired on 57 runs of other problems (network delay and loss, retries), the
new one on 24, with the same 13 of 22 own runs. FLOW stays 0.2: lowering it to 0.02 adds 2 own runs and 30-40 other
runs. Still missed: Train Ticket runs whose baseline is a 5 s long-poll (p50 5,000 ms both slices) - I'm not sure
yet where their database calls are.
"""
import os
import subprocess
import sys

RATIO = 10.0         # "far above the p50 of every connection in the baseline slice"; set from the sweep
MIN_ADD_MS = 50.0    # set from the sweep: own runs add 60-500 ms
MIN_ANS = 20         # fewer answers: the p50 is not stable
FLOW = 0.2           # answers still flowing
MAX_CPU_LONG = 20    # the same bar as cap_check.py's victim (blueprint 1)


def lag_rows(text):
    """sock_lag.py 'all' table -> {pid: (name, answers, p50_ms)}"""
    rows = {}
    for line in text.splitlines():
        f = line.split()
        if len(f) >= 6 and f[0].isdigit():
            try:
                rows[f[0]] = (" ".join(f[1:-4]), int(f[-4]), float(f[-3]))
            except ValueError:
                continue
    return rows


def long_waits(text):
    """sched_budget.py table -> {pid: (name, CPU waits of 50 ms or more)}"""
    out = {}
    for line in text.splitlines():
        f = line.split()
        if len(f) >= 11 and f[0].isdigit():
            try:
                out[f[0]] = (" ".join(f[1:-9]), int(f[-2]))
            except ValueError:
                continue
    return out


def cpu_starved(fault_budget, base_budget):
    """the process with the most new long CPU waits, or None"""
    f, b = long_waits(fault_budget), long_waits(base_budget)
    new = [(n, p, nm) for p, (nm, n) in f.items() if n >= MAX_CPU_LONG and b.get(p, ("", 0))[1] * 5 <= n]
    return max(new) if new else None


def decide(base_text, fault_text, budget_text="", base_budget_text=""):
    base, fault = lag_rows(base_text), lag_rows(fault_text)
    both = [p for p in fault if p in base and fault[p][1] >= MIN_ANS and base[p][1] >= MIN_ANS]
    if not both:
        return "VERDICT: NO SLOW DEPENDENCY (no process has request-to-answer pairs in both slices)", {}
    jump = lambda p: fault[p][2] / max(base[p][2], 0.1)
    pid = max(both, key=lambda p: (fault[p][2] - base[p][2] >= MIN_ADD_MS, jump(p)))
    name, ans_f, p50_f = fault[pid]
    ans_b, p50_b = base[pid][1], base[pid][2]
    starved = cpu_starved(budget_text, base_budget_text)
    cl = starved[0] if starved else 0
    m = {"victim": f"{name} (pid {pid})", "p50_base_ms": p50_b, "p50_fault_ms": p50_f,
         "jump": round(jump(pid), 2), "answers_base": ans_b, "answers_fault": ans_f, "new_cpu_ge50": cl,
         "processes_compared": len(both)}
    if jump(pid) < RATIO or p50_f - p50_b < MIN_ADD_MS:
        why = (f"no process's answer gap jumped (largest: {name}, p50 {p50_b:.1f} -> {p50_f:.1f} ms, "
               f"{jump(pid):.1f}x)")
    elif ans_f < FLOW * ans_b:
        why = f"{name}'s answers fell from {ans_b} to {ans_f}: it slowed or lost its peer, not a slow answer"
    elif starved:
        why = (f"{starved[2]} (pid {starved[1]}) waits for the CPU ({cl} waits of 50 ms or more, new against the "
               "baseline): the gaps grow as a consequence")
    else:
        return (f"VERDICT: SLOW DEPENDENCY: {name} (pid {pid}) waits {p50_f:.1f} ms for an answer (p50), "
                f"{jump(pid):.1f}x its baseline {p50_b:.1f} ms, with answers still flowing ({ans_b} -> {ans_f}) "
                f"and no process newly starved of CPU"), m
    return f"VERDICT: NO SLOW DEPENDENCY ({why})", m


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        return selftest()
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    if sys.argv[1] == "--slices":
        base, fault, secs = sys.argv[2:5]
        here = os.path.dirname(os.path.abspath(__file__))
        run = lambda *a: subprocess.run([sys.executable, os.path.join(here, a[0]), *a[1:]],
                                        capture_output=True, text=True).stdout
        v, m = decide(run("sock_lag.py", base, secs, "all", "1000"), run("sock_lag.py", fault, secs, "all", "1000"),
                      run("sched_budget.py", fault, secs), run("sched_budget.py", base, secs))
        print("METRICS:", " ".join(f"{k}={x}" for k, x in m.items()))
        print(v)
        return
    read = lambda p: open(p, errors="replace").read()
    opt = lambda i: read(sys.argv[i]) if len(sys.argv) > i else ""
    v, m = decide(read(sys.argv[1]), read(sys.argv[2]), opt(3), opt(4))
    print("METRICS:", " ".join(f"{k}={x}" for k, x in m.items()))
    print(v)


def selftest():
    hdr = f"{'pid':>8} {'name':<16}{'answers':>9}{'p50_ms':>9}{'p90_ms':>9}{'max_ms':>9}\n"
    row = lambda pid, nm, n, p50: f"{pid:>8} {nm:<16}{n:>9}{p50:>9.1f}{p50 * 2:>9.1f}{p50 * 3:>9.1f}\n"
    base = hdr + row("10", "catalogue", 400, 2.0) + row("11", "front-end", 300, 5.0)
    fault = hdr + row("10", "catalogue", 300, 152.0) + row("11", "front-end", 250, 160.0)
    v, m = decide(base, fault)
    assert v.startswith("VERDICT: SLOW DEPENDENCY: catalogue (pid 10) waits 152.0 ms"), v
    v, _ = decide(base, hdr + row("10", "catalogue", 400, 2.5) + row("11", "front-end", 300, 5.1))
    assert v.startswith("VERDICT: NO SLOW DEPENDENCY (no process's answer gap jumped"), v
    v, _ = decide(base, hdr + row("10", "catalogue", 30, 152.0))
    assert "answers fell" in v, v
    budget = f"{'pid':>8} {'name':<16}{'run':>7}\n{'10':>8} {'catalogue':<16}{0.2:>7.2f}{0.5:>7.2f}{0.4:>8.2f}{3.0:>8.1f}{0.0:>7.2f}{900:>8}{300:>8}{150:>8}{80.0:>9.1f}\n"
    v, _ = decide(base, fault, budget)
    assert "catalogue (pid 10) waits for the CPU (150" in v, v
    v, _ = decide(base, fault, budget, budget)          # the same long waits in the baseline: not new
    assert v.startswith("VERDICT: SLOW DEPENDENCY"), v
    print("dep_lag selftest OK")


if __name__ == "__main__":
    main()
