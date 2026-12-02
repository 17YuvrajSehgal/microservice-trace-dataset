#!/usr/bin/env python3
"""make_test_lists.py - the fixed run lists for the agent tests of MONTREAL-RESULTS.md section 2.

Written and committed BEFORE any agent run (02-12-2026), with a fixed seed, so the sample cannot be chosen after
seeing results. Re-running it gives the same lists. Output: Blueprint/eval/test_lists/montreal-v1/*.csv

  pilot.csv     4 runs: a Sock Shop CPU cap, a Train Ticket slow DB, a v4 Java GC pause and its healthy twin
  test2.csv     correct blueprint given: one fault run per (problem, environment) that has a blueprint
  test3.csv     wrong blueprint given: one run per problem, with a blueprint for a different problem
                (never one whose labels would also count as right for this problem)
  test6.csv     no blueprint: the test2 runs, plus one run per (problem, environment) of the 4 problems with no
                blueprint
  controls.csv  "nothing is wrong" runs, given to every test: one v4 healthy twin per v4 problem (a random
                language) and 2 normal runs per application

Columns: test, run_id, path (under the dataset root), problem, environment, mode, blueprint (folder, or empty),
needs_unpack (1 = a v3 run whose kernel trace is still gzipped on disk; unpack before the agent can slice it).

    python make_test_lists.py
"""
import csv
import functools
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import datasets as D  # noqa: E402
import score as S  # noqa: E402

SEED = 20261202
OUT = os.path.join(HERE, "test_lists", "montreal-v1")
PILOT = ["svc_cpu_cap__sockshop__aggressive-steady__fault__r1",
         "slow_db__trainticket__aggressive-steady__fault__r1",
         "gc_pause__controlled-java__default__fault__r1",
         "gc_pause__controlled-java__default__healthy__r1"]


@functools.lru_cache(maxsize=None)          # datasets.blueprint_path reads all 65 yamls on every call
def folder(problem):
    md = D.blueprint_path(problem)
    return os.path.basename(os.path.dirname(md)) if md else ""


def main():
    rnd = random.Random(SEED)
    rows = list(csv.DictReader(open(os.path.join(ROOT, "dataset", "catalog", "runs.csv"), encoding="utf-8")))
    cat = {r["run_id"]: r for r in rows}
    row = lambda test, r, bp=None: {                                                  # noqa: E731
        "test": test, "run_id": r["run_id"], "path": r["path"], "problem": r["problem"] or "normal",
        "environment": r["environment"], "mode": r["mode"],
        "blueprint": folder(r["problem"]) if bp is None else bp,
        "needs_unpack": int(r["campaign"].startswith("v3"))}
    pairs = defaultdict(list)
    for r in sorted(rows, key=lambda r: r["run_id"]):
        if r["mode"] == "fault":
            pairs[(r["problem"], r["environment"])].append(r)
    picks = {k: rnd.choice(v) for k, v in sorted(pairs.items())}

    test2 = [row("test2", r) for (p, e), r in sorted(picks.items()) if folder(p)]
    nobp = [row("test6", r, "") for (p, e), r in sorted(picks.items()) if not folder(p)]
    test6 = [dict(x, test="test6", blueprint="") for x in test2] + nobp

    # test3: one run per problem with a WRONG blueprint - one whose labels do not count for this problem
    bps = sorted({folder(p) for p, _ in pairs if folder(p)})
    label = {}
    for p, _ in pairs:
        if folder(p):
            label.setdefault(folder(p), set()).update(S.accept(p))
    test3 = []
    for p in sorted({p for p, _ in pairs if folder(p)}):
        r = rnd.choice([x for (q, e), x in sorted(picks.items()) if q == p])
        wrong = [b for b in bps if b != folder(p) and not (label[b] & S.accept(p))]
        test3.append(row("test3", r, rnd.choice(wrong)))

    healthy = defaultdict(list)
    for r in sorted(rows, key=lambda r: r["run_id"]):
        if r["mode"] == "healthy":
            healthy[r["problem"]].append(r)
    controls = [row("controls", rnd.choice(v)) for p, v in sorted(healthy.items())]
    for env in ("sockshop", "trainticket"):
        normals = sorted((r for r in rows if r["mode"] == "normal" and r["environment"] == env), key=lambda r: r["run_id"])
        controls += [row("controls", r) for r in rnd.sample(normals, 2)]
    pilot = [row("pilot", cat[rid]) for rid in PILOT]

    os.makedirs(OUT, exist_ok=True)
    for name, lst in (("pilot", pilot), ("test2", test2), ("test3", test3), ("test6", test6), ("controls", controls)):
        with open(os.path.join(OUT, name + ".csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(lst[0]))
            w.writeheader(); w.writerows(lst)
        print(f"{name:9s} {len(lst):4d} runs, {sum(x['needs_unpack'] for x in lst):3d} need unpacking")
    allruns = {x["run_id"] for lst in (pilot, test2, test3, test6, controls) for x in lst}
    unpack = sorted(x for x in allruns if cat[x]["campaign"].startswith("v3"))
    open(os.path.join(OUT, "unpack_v3.txt"), "w").write("\n".join(cat[x]["path"] for x in unpack) + "\n")
    print(f"distinct runs {len(allruns)}; v3 runs to unpack {len(unpack)} (unpack_v3.txt)")


if __name__ == "__main__":
    main()
