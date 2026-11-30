#!/usr/bin/env python3
"""plan_moves.py - step 2 of the data re-organisation: plan every move, change nothing.

    python3 plan_moves.py <data_root> <runs.csv> <dataset_root> <out_plan.tsv>

Writes one "source<TAB>target" line per move and checks, before anything is moved:
every source exists, no target exists, no two moves share a target, source and target are on
the same filesystem (so mv renames and copies nothing), and nothing in the old trees is left
unplanned except what is listed as kept back.

New layout (dataset_root):
  runs/<category>/<problem>/<environment>/<run_id>/     a fault or healthy run
  reference/<environment>/<run_id>/                     a fault-free v2 'normal' run
  provenance/<name>/                                    v4 batch provenance, v2 Prometheus TSDBs
Each Sock Shop / Train Ticket run's three sibling entries move inside the run:
  <run>_load.csv -> load/load.csv, <run>_load.log -> load/load.log, <run>_metrics -> metrics/
"""
import csv
import os
import sys

DATA, RUNS, DST, OUT = sys.argv[1:5]
TREES = ["stratatrace-v2/sockshop", "stratatrace-v2/trainticket", "stratatrace-v3/sockshop", "stratatrace-v4/controlled"]
SIBLINGS = (("_load.csv", "load/load.csv"), ("_load.log", "load/load.log"), ("_metrics", "metrics"))
PROVENANCE = {"stratatrace-v4/controlled/v4_provenance_batch1": "v4-batch1",
              "stratatrace-v4/controlled/v4_provenance_batch2": "v4-batch2",
              "stratatrace-v2/sockshop/prometheus": "v2-sockshop-prometheus",
              "stratatrace-v2/trainticket/prometheus": "v2-trainticket-prometheus"}
KEPT_BACK = {"stratatrace-v2/sockshop/_superseded_no_memcg_20261029"}   # retired, stays out of dataset/

moves, problems = [], []
for r in csv.DictReader(open(RUNS)):
    env_dir = r["environment"].split("-")[0]           # controlled-go -> controlled
    if r["mode"] == "normal":
        target = os.path.join(DST, "reference", env_dir, r["run_id"])
    else:
        target = os.path.join(DST, "runs", r["category"], r["problem"], env_dir, r["run_id"])
    src = os.path.join(DATA, r["old_path"])
    moves.append((src, target))
    for suffix, inside in SIBLINGS:
        if os.path.exists(src + suffix):
            if os.path.exists(os.path.join(src, inside.split("/")[0])):
                problems.append(f"{src}: already has {inside.split('/')[0]}/ - sibling would collide")
            moves.append((src + suffix, os.path.join(target, inside)))
for rel, name in PROVENANCE.items():
    if os.path.exists(os.path.join(DATA, rel)):
        moves.append((os.path.join(DATA, rel), os.path.join(DST, "provenance", name)))

# --- checks ---------------------------------------------------------------------------------------
targets = [t for _, t in moves]
if len(set(targets)) != len(targets):
    problems.append("two moves share a target")
for s, t in moves:
    if not os.path.lexists(s):
        problems.append(f"missing source {s}")
    if os.path.lexists(t):
        problems.append(f"target exists {t}")
dev_src = os.stat(DATA).st_dev
probe = DST
while not os.path.exists(probe):
    probe = os.path.dirname(probe)
if os.stat(probe).st_dev != dev_src:
    problems.append(f"{DST} is on another filesystem: mv would copy {DATA}")

planned = {s for s, _ in moves}
left = []
for tree in TREES:
    base = os.path.join(DATA, tree)
    for fam in sorted(os.listdir(base)):
        fdir = os.path.join(base, fam)
        rel = os.path.relpath(fdir, DATA)
        if fdir in planned or rel in KEPT_BACK:
            continue
        for name in sorted(os.listdir(fdir)) if os.path.isdir(fdir) else [""]:
            p = os.path.join(fdir, name) if name else fdir
            if p not in planned:
                left.append(p)

with open(OUT, "w") as fh:
    for s, t in moves:
        fh.write(f"{s}\t{t}\n")
n_runs = sum(1 for _, t in moves if "/runs/" in t or "/reference/" in t) - sum(1 for _, t in moves if t.endswith(("load.csv", "load.log", "/metrics")))
print(f"moves {len(moves)} (runs and reference runs {n_runs}, provenance {sum('/provenance/' in t for _, t in moves)})")
print(f"same filesystem: {'yes' if not any('filesystem' in p for p in problems) else 'NO'}")
print(f"kept back (retired): {', '.join(sorted(KEPT_BACK))}")
print(f"left unplanned in the old trees: {len(left)}")
for p in left[:40]:
    print("   ", os.path.relpath(p, DATA))
print(f"problems: {len(problems)}")
for p in problems[:40]:
    print("   ", p)
