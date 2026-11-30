#!/usr/bin/env python3
"""runs.py - find runs by the catalog, not by folder layout. Python import or shell CLI.

    python3 dataset/runs.py dirs <problem> [--env sockshop] [--campaign v2] [--mode fault]
    python3 dataset/runs.py path <run_id or old run name>       # e.g. anomaly_cpu_aggressive_steady_r1

    import runs; runs.path("tt_slow_db_aggressive_burst_r1"); runs.dirs("svc_cpu_cap", env="sockshop")

The dataset root is $STRATA_DATASET (default /scratch/yuvraj17/stratatrace/dataset); a row's
`path` column is relative to it. Old run names (the folder names before 30-11-2026) still
resolve, so results keyed by them can be traced to their run.
"""
import csv
import os
import sys

ROOT = os.environ.get("STRATA_DATASET", "/scratch/yuvraj17/stratatrace/dataset")
CATALOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog", "runs.csv")
_rows = None


def rows():
    global _rows
    if _rows is None:
        _rows = list(csv.DictReader(open(CATALOG)))
    return _rows


def path(run):
    """Absolute folder of a run, by new run id or old run name; None if unknown."""
    run = os.path.basename(run.rstrip("/"))
    for r in rows():
        if run in (r["run_id"], os.path.basename(r["old_path"])):
            return os.path.join(ROOT, r["path"])
    return None


def dirs(problem, env=None, campaign=None, mode=None):
    """Folders of a problem's runs. env: sockshop | trainticket | controlled (any language)."""
    return [os.path.join(ROOT, r["path"]) for r in rows()
            if r["problem"] == problem
            and (env is None or r["environment"].split("-")[0] == env)
            and (campaign is None or r["campaign"].startswith(campaign))
            and (mode is None or r["mode"] == mode)]


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dirs"); d.add_argument("problem"); d.add_argument("--env"); d.add_argument("--campaign"); d.add_argument("--mode")
    p = sub.add_parser("path"); p.add_argument("run")
    a = ap.parse_args()
    if a.cmd == "path":
        out = path(a.run)
        if not out:
            sys.exit(f"unknown run {a.run}")
        print(out)
    else:
        print("\n".join(dirs(a.problem, a.env, a.campaign, a.mode)))
