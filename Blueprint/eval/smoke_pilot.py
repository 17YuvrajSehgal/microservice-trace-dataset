#!/usr/bin/env python3
"""smoke_pilot.py - the agent's tool chain on the pilot runs, with NO model (02-12-2026).

For each run of test_lists/montreal-v1/pilot.csv it does what the agent's tools would do, through the same code:
  1. the index tools (ctf_tool.ctf_timespan, ctf_timeline) on the new per-run index;
  2. the blueprint's decisive commands through blueprints.Runner (slices at the catalog's injection time, then the
     verdict tool), with the event lists read from the blueprint's own yaml;
  3. every result through leakguard exactly as agent_v2 does it (Guard + _hide_paths), then the leak audit's hard
     check (Blueprint/eval/audit_leakage.py) on what the model would see.
It prints, per call: exit code, seconds, the VERDICT line, and any leak. Exit code 1 if any call failed or leaked.

    python smoke_pilot.py [--index-root DIR] [--dataset-root DIR]
"""
import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "Blueprint", "agent")]   # audit_leakage.py is in HERE since 10-12-2026
import yaml  # noqa: E402
import blueprints  # noqa: E402
import ctf_tool  # noqa: E402
import leakguard  # noqa: E402
from audit_leakage import _HARD_FULL  # noqa: E402
from agent_v2 import _hide_paths  # noqa: E402

# the decisive commands of the pilot blueprints, as their yaml writes them (<placeholders> filled below)
PLAN = {
    "1_svc_cpu_cap": (10, ["extract_slice.sh $TRACE <day> <base> 10 $WORK/b.txt",
                           "extract_slice.sh $TRACE <day> <fault> 10 $WORK/f.txt",
                           "cap_check.py $WORK/b.txt $WORK/f.txt 10"]),
    "3_slow_db": (10, ["dep_slice.sh $TRACE <day> <base> 10 $WORK/b.txt",
                       "dep_slice.sh $TRACE <day> <fault> 10 $WORK/f.txt",
                       "dep_lag.py --slices $WORK/b.txt $WORK/f.txt 10"]),
    "62_gc_pause": (20, ["extract_slice.sh $TRACE <day> <base> 20 $WORK/b.txt $EV",
                         "extract_slice.sh $TRACE <day> <fault> 20 $WORK/f.txt $EV",
                         "gc_work.py $WORK/b.txt $WORK/f.txt 20"]),
}


def yaml_vars(bp_dir):
    spec = yaml.safe_load(open(os.path.join(bp_dir, "blueprint.yaml"), encoding="utf-8")) or {}
    for v in spec.values():
        if isinstance(v, dict) and v and all(isinstance(k, str) and k.isupper() for k in v):
            return v
    return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset-root", default="/scratch/yuvraj17/stratatrace/dataset")
    ap.add_argument("--index-root", default="/scratch/yuvraj17/stratatrace/dataset/index")
    ap.add_argument("--work", default=os.path.join(os.getcwd(), "bp_work_smoke"))
    a = ap.parse_args()
    os.environ["CTF_INDEX_ROOT"] = a.index_root
    cat = {r["run_id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "dataset", "catalog", "runs.csv")))}
    pilot = list(csv.DictReader(open(os.path.join(HERE, "test_lists", "montreal-v1", "pilot.csv"))))
    bad = 0
    for p in pilot:
        rid, bp = p["run_id"], p["blueprint"]
        run = os.path.join(a.dataset_root, p["path"])
        bp_dir = os.path.join(ROOT, "Blueprint", "latency", bp)
        r = blueprints.Runner(os.path.join(bp_dir, "tools"), run, workdir=os.path.join(a.work, rid))
        g = leakguard.Guard()
        _hide_paths(g, run, rid, leakguard.alias_run(rid), r)
        inj = datetime.strptime(cat[rid]["injection_start_utc"], "%Y-%m-%dT%H:%M:%SZ")
        print(f"\n=== {rid} ({p['mode']}) blueprint {bp}; trace dir found: {bool(r.trace_dir)}")
        calls = [("ctf_timespan", lambda: ctf_tool.ctf_timespan(run)),
                 ("ctf_timeline sched_switch", lambda: ctf_tool.ctf_timeline(run, "sched_switch", buckets=10))]
        secs, cmds = PLAN[bp]
        fill = {"<day>": inj.strftime("%Y-%m-%d"), "<base>": (inj - timedelta(seconds=40)).strftime("%H:%M:%S"),
                "<fault>": (inj + timedelta(seconds=30)).strftime("%H:%M:%S")}
        ev = yaml_vars(bp_dir)
        for c in cmds:
            for k, v in fill.items():
                c = c.replace(k, v)
            parts = c.split()
            args = [ev.get(x[1:], x) if x.startswith("$") and x[1:] in ev else x for x in parts[1:]]
            calls.append((parts[0], lambda s=parts[0], ar=args: r.run(s, ar)))
        for name, fn in calls:
            t0 = time.time()
            res = fn()
            dt = time.time() - t0
            shown = json.dumps(g.mask_obj(res), default=str)
            leak = sorted({m.group(0) for m in _HARD_FULL.finditer(shown)})
            failed = isinstance(res, dict) and (res.get("error") or res.get("exit") not in (None, 0))
            verdict = next((ln for ln in str(res.get("stdout", "") if isinstance(res, dict) else "").splitlines()
                            if ln.startswith("VERDICT")), "")
            print(f"  {name:28s} {'FAIL' if failed else 'ok  '} {dt:6.1f}s  {verdict[:110]}"
                  + (f"  LEAK {leak}" if leak else "") + (f"  ERROR {str(res.get('error'))[:120]}" if failed else ""))
            bad += bool(failed or leak)
    print(f"\n{bad} failed or leaking calls")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
