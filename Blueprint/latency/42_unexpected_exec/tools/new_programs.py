#!/usr/bin/env python3
# new_programs.py - find programs started inside a container that never started there before.
#
# Every container runs the same few programs all day. A program that appears in one container
# for the first time (a shell, `id`, `uname`, `ps`...) is what a compromised service looks like.
#
# For each container (pid namespace) the tool lists the program names (the basename of the
# executed file) started in the suspect slice that were never started in that container in the
# baseline slice. The host's own namespace is left out: monitoring scripts start hundreds of
# programs per minute there (about 1,280 per minute on the collection VM).
#
# Usage:
#   python3 new_programs.py <baseline_slice.txt> <fault_slice.txt>
#   python3 new_programs.py --selftest
#
#   both slices cut with: extract_slice.sh TRACE DAY HH:MM:SS 60 out.txt 'sched_process_exec'
#   (a long baseline helps: a program started once a minute in normal operation must be in it)
import os
import re
import sys
from collections import defaultdict, Counter

MIN_NEW = 2            # different new programs in one container
# CHANGED AFTER THE SWEEP OF ALL 895 RUNS (30-11-2026): a container that STARTS or RESTARTS gets a new pid
# namespace, so all its programs (docker-entrypoint.sh, npm, node; java.sh, java) were "new there" - 105 alarms,
# mostly Train Ticket's front-end restarting and Sock Shop services killed by a memory cap. An optional third
# slice of the baseline (any events, e.g. 'sched_switch') tells which namespaces were already running; a
# namespace not in it is reported as a NOTE (a container started), not as programs run inside a service.
# Bar set before the first run on labelled data (26-11-2026) and not fitted to it.

re_ex = re.compile(r'procname = "([^"]*)".*?pid_ns = (\d+).*filename = "([^"]*)"')


def read(lines):
    progs = defaultdict(Counter)                 # pid_ns -> program -> starts
    for line in lines:
        if ' sched_process_exec:' not in line:
            continue
        m = re_ex.search(line)
        if m:
            progs[m.group(2)][os.path.basename(m.group(3))] += 1
    return progs


def alive_ns(lines):
    """pid namespace -> names of the programs running there in a slice: the containers that were running"""
    out = {}
    for l in lines:
        m = re.search(r'procname = "([^"]*)".*?pid_ns = (\d+)', l)
        if m:
            out.setdefault(m.group(2), set()).add(m.group(1))
    return out


def report(base, fault, alive=None):
    allns = Counter({ns: sum(c.values()) for ns, c in base.items()})
    host = allns.most_common(1)[0][0] if allns else None   # the busiest namespace is the host's
    out = [f"Programs started per container (host namespace {host} left out)",
           f"  {'pid_ns':>12} {'starts':>7} {'before':>7} {'new programs (starts)'}"]
    hits = 0
    rows = []
    for ns, c in fault.items():
        if ns == host:
            continue
        new = {p: n for p, n in c.items() if p not in base.get(ns, {})}
        # CHANGED AFTER THE RE-TEST (01-12-2026): a service restarted INSIDE its own container (a start script
        # relaunching java or node) re-runs its start programs in a namespace that already existed. If the new
        # programs include the program that was already running there, it is a restart (21 alarms: java under a
        # memory cap, node under fd exhaustion), not programs run inside a service.
        # A Java container's threads carry their own names (http-nio-..., C1 CompilerThre), not "java", so the
        # name check can miss it; a container's entrypoint script running again is the other sign of a restart.
        restarted = (isinstance(alive, dict) and ns in alive and set(new) & alive[ns]) or any("entrypoint" in p for p in new)
        if alive is not None and ns in alive and restarted:
            if len(new) >= MIN_NEW:
                own = sorted(set(new) & alive[ns]) if isinstance(alive, dict) else []
                own = own or [p for p in sorted(new) if "entrypoint" in p]
                out.append(f"NOTE: pid_ns {ns} re-ran its own program ({', '.join(own)}) with "
                           f"{', '.join(sorted(set(new) - alive[ns])[:5])}: the service restarted inside its container")
            continue
        if alive is not None and ns not in alive:
            if len(new) >= MIN_NEW:
                out.append(f"NOTE: pid_ns {ns} did not exist in the baseline: a container started or restarted "
                           f"({', '.join(sorted(new)[:6])}), not programs run inside a running service")
            continue
        rows.append((len(new), ns, c, new))
    rows.sort(key=lambda r: -r[0])
    for k, ns, c, new in rows[:10]:
        out.append(f"  {ns:>12} {sum(c.values()):>7} {sum(base.get(ns, {}).values()):>7} "
                   + (", ".join(f"{p} ({n})" for p, n in sorted(new.items(), key=lambda kv: -kv[1])) or "-"))
    for k, ns, c, new in rows:
        if k < MIN_NEW:
            continue
        out.append(f"VERDICT: NEW PROGRAMS IN A CONTAINER: pid_ns {ns} started {k} programs never started there in the baseline: "
                   + ", ".join(sorted(new)) + f" ({sum(new.values())} starts) - a shell or tools run inside the service")
        hits += 1
    if not hits:
        top = rows[0] if rows else None
        why = (f"most: {top[0]} new in pid_ns {top[1]}" if top else "no program started in a container")
        out.append(f"VERDICT: NO NEW PROGRAMS ({why}; the bar is {MIN_NEW} different new programs in one container)")
    return out


def selftest():
    def ex(t, ns, prog, comm="x"):
        return (f'[10:00:{t:012.9f}] (+0.0) h sched_process_exec: {{ cpu_id = 3 }}, {{ pid = 5, tid = 5, procname = "{comm}", '
                f'cgroup_ns = 1, pid_ns = {ns}, net_ns = 1 }}, {{ filename = "/usr/bin/{prog}", tid = 5, old_tid = 5 }}')
    base = [ex(i * 0.1, 1, p) for i, p in enumerate(["sleep", "cat", "docker", "ps"] * 50)] + [ex(5, 7, "java")]
    fault = base[:] + [ex(9 + i, 8, p) for i, p in enumerate(["sh", "id", "uname", "ls"])]
    out = "\n".join(report(read(base), read(fault)))
    assert "NEW PROGRAMS IN A CONTAINER: pid_ns 8 started 4 programs never started there in the baseline: id, ls, sh, uname (4 starts)" in out, out
    assert out.count("VERDICT") == 1, out
    out = "\n".join(report(read(base), read(base)))
    assert "NO NEW PROGRAMS" in out, out
    out = "\n".join(report(read(base), read(fault), alive={"1", "7"}))     # pid_ns 8 is a container that started
    assert "NOTE: pid_ns 8 did not exist" in out and "NO NEW PROGRAMS" in out, out
    out = "\n".join(report(read(base), read(fault), alive={"1", "7", "8"}))  # it was running: programs inside it
    assert "NEW PROGRAMS IN A CONTAINER: pid_ns 8" in out, out
    out = "\n".join(report(read(base), read(fault), alive={"1": {"sleep"}, "7": {"java"}, "8": {"node"}}))
    assert "NEW PROGRAMS IN A CONTAINER: pid_ns 8" in out, out                  # node ran there; sh, id, ... are new
    restart = base[:] + [ex(9 + i, 8, p) for i, p in enumerate(["docker-entrypoint.sh", "node"])]
    out = "\n".join(report(read(base), read(restart), alive={"1": {"sleep"}, "7": {"java"}, "8": {"node"}}))
    assert "NOTE: pid_ns 8 re-ran its own program (node)" in out and "NO NEW PROGRAMS" in out, out
    jrestart = base[:] + [ex(9 + i, 8, p) for i, p in enumerate(["__cacert_entrypoint.sh", "bash", "java"])]
    out = "\n".join(report(read(base), read(jrestart), alive={"1": {"sleep"}, "8": {"http-nio-8080"}}))
    assert "NOTE: pid_ns 8 re-ran its own program (__cacert_entrypoint.sh)" in out and "NO NEW PROGRAMS" in out, out
    print("selftest OK")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    if len(sys.argv) < 3:
        print("usage: new_programs.py <baseline_slice.txt> <fault_slice.txt> [baseline_any_events.txt]", file=sys.stderr)
        sys.exit(1)
    with open(sys.argv[1], errors="replace") as f:
        b = read(f)
    with open(sys.argv[2], errors="replace") as f:
        fa = read(f)
    alive = None
    if len(sys.argv) > 3:
        with open(sys.argv[3], errors="replace") as f:
            alive = alive_ns(f)
    print("\n".join(report(b, fa, alive)))
