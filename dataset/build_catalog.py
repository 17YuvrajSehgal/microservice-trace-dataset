#!/usr/bin/env python3
"""build_catalog.py - one row per run (runs.csv) from the current data trees. Read-only.

    python3 build_catalog.py <data_root> <problems.csv> <out_runs.csv>

data_root is /scratch/yuvraj17/stratatrace/data on Trillium. problems.csv maps every old folder
name (v2:svc_cpu_cap ...) to one canonical problem; a folder it does not name stops the build.
The new run id is <recipe>__<environment>__<setting>__<mode>__r<n>, where <recipe> is the script
that collected the run (so v4's fd_leak and v3's code_fd_leak stay told apart under one problem); if two runs would get the
same id (a merged problem collected twice in one environment) the campaign is appended and the
pair is reported.
"""
import csv
import json
import os
import re
import sys
from collections import Counter

ROOT, PROBLEMS, OUT = sys.argv[1:4]
TREES = [("v2", "sockshop", "stratatrace-v2/sockshop"), ("v2", "trainticket", "stratatrace-v2/trainticket"),
         ("v3", "sockshop", "stratatrace-v3/sockshop"), ("v4", "controlled", "stratatrace-v4/controlled")]
RE_APP = re.compile(r"^(tt_)?(?P<fam>.+)_(?P<int>aggressive|subtle|none)_(?P<shape>steady|burst)_r(?P<rep>\d+)$")
RE_PROOF = re.compile(r"^proof_(?P<fam>.+)_r(?P<rep>\d+)$")   # v2 recipe re-check runs (one: proof_n_plus_one_r1)
RE_V4 = re.compile(r"^v4_(?P<fam>.+)_(?P<lang>c|go|java|python|node)_(?P<mode>fault|healthy)_r(?P<rep>\d+)$")
RE_DATE = re.compile(r"20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ")
RE_LOSS = re.compile(r"(\d+) (?:events? (?:were|was) discarded|packets? (?:were|was) lost)", re.I)

V4_BATCH1 = {"deadlock", "lock_contention", "priority_inversion", "cpu_starvation", "slow_consumer", "io_stall"}
V4_LATER = {**dict.fromkeys(["slow_device", "io_cap", "page_cache_stolen", "swap_thrash", "compound"], "v4-batch3"),
            **dict.fromkeys(["file_scan", "bad_port", "wrong_dns", "inode_full", "writeback_throttle"], "v4-batch4"),
            **dict.fromkeys(["signal_kill", "orphan_procs", "slow_network_fs", "audit_overhead", "oom_kill", "short_timeout",
                             "stale_lock", "stuck_call", "stuck_call_child", "sem_leak", "crash_signal"], "v4-batch5")}
# v4 recipes that are one setting of a problem (batch 5): the setting goes into the run id instead of "default"
V4_SETTING = {"stuck_call": "fifo", "stuck_call_child": "child", "oom_kill": "oom-kill"}
problems, cat = {}, {}
for row in csv.DictReader(open(PROBLEMS)):
    cat[row["problem"]] = row["category"]
    for old in row["old_names"].split(";"):
        problems[old.strip()] = row["problem"]


def walk_size(paths):
    size = n = 0
    for p in paths:
        if os.path.isfile(p):
            size += os.lstat(p).st_size; n += 1
            continue
        for d, _, files in os.walk(p):
            for f in files:
                try:
                    size += os.lstat(os.path.join(d, f)).st_size; n += 1
                except OSError:
                    pass
    return size, n


def load_json(p):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return {}


def event_loss(run):
    meta = os.path.join(run, "meta")
    stops = [f for f in os.listdir(meta) if "stop" in f] if os.path.isdir(meta) else []
    if not stops:
        return "unknown"
    lost = sum(int(m) for f in stops for m in RE_LOSS.findall(open(os.path.join(meta, f), errors="replace").read()))
    return str(lost) if lost else "none"


rows, unmapped = [], Counter()
for ver, app, rel in TREES:
    base = os.path.join(ROOT, rel)
    if not os.path.isdir(base):     # since 30-11 only new batches are staged in the old layout (add_runs.sh)
        continue
    for fam in sorted(os.listdir(base)):
        fdir = os.path.join(base, fam)
        if fam.startswith("_") or fam == "prometheus" or "provenance" in fam or not os.path.isdir(fdir):
            continue
        for name in sorted(os.listdir(fdir)):
            run = os.path.join(fdir, name)
            m = RE_V4.match(name) if ver == "v4" else (RE_APP.match(name) or RE_PROOF.match(name))
            if not m or not os.path.isdir(run):
                continue
            gt, ver_j = load_json(os.path.join(run, "ground_truth.json")), load_json(os.path.join(run, "verification.json"))
            f = gt.get("fault", {})
            if ver == "v4":
                old = f"v4:{m['fam']}"
                env, lang, setting, mode = f"controlled-{m['lang']}", m["lang"], V4_SETTING.get(m["fam"], "default"), m["mode"]
                verdict, target = ver_j.get("verdict", ""), f.get("target_process", "")
                loss = gt.get("event_loss", "unknown")
            else:
                old = f"{ver}:{fam}"
                env, lang = app, ""
                setting = f"{m['int']}-{m['shape']}" if "int" in m.re.groupindex else "proof"
                mode = "normal" if fam == "normal" else "fault"
                verdict, target = ver_j.get("verification_status", "n/a" if mode == "normal" else ""), f.get("target_service", "")
                loss = event_loss(run)
            problem = "" if mode == "normal" else problems.get(old)
            recipe = old.split(":")[1]   # the run id starts with the name of the script that collected it
            recipe_path = (f"dataset/preparation/v4/problems/{recipe}/" if ver == "v4" else
                           "" if mode == "normal" else f"dataset/preparation/microservice-lttng-data-collection-scripts/faults/{recipe}.sh")
            if problem is None:
                unmapped[old] += 1
                continue
            start = f.get("injection_start_utc", "")
            if not start:
                found = RE_DATE.findall(open(os.path.join(run, "MANIFEST.json"), errors="replace").read()) if os.path.exists(os.path.join(run, "MANIFEST.json")) else []
                start = min(found) if found else ""
            day = start[:10]
            if ver == "v2":
                cutoff = "2026-09-14" if app == "sockshop" else "2026-09-17"
                campaign = f"v2-{app}-" + ("recollected" if day and day >= cutoff else "original")
            elif ver == "v3":
                campaign = "v3-sockshop"
            else:
                campaign = "v4-batch1" if m["fam"] in V4_BATCH1 else V4_LATER.get(m["fam"], "v4-batch2")
            sibs = [run + s for s in ("_load.csv", "_load.log", "_metrics") if os.path.exists(run + s)]
            size, nfiles = walk_size([run] + sibs)
            has = lambda d: os.path.isdir(os.path.join(run, d)) and bool(os.listdir(os.path.join(run, d)))
            metrics = "prometheus" if os.path.exists(run + "_metrics") else ("proc_sampler" if os.path.exists(os.path.join(run, "metrics.csv")) else "none")
            rows.append({
                "run_id": f"{recipe}__{env}__{setting}__{mode}__r{m['rep']}",
                "recipe_path": recipe_path,
                "problem": problem, "category": cat.get(problem, ""), "environment": env, "language": lang,
                "setting": setting, "mode": mode, "repeat": int(m["rep"]), "campaign": campaign,
                "old_family": old, "old_path": os.path.relpath(run, ROOT), "fault_name": f.get("name", ""),
                "target": target, "injection_start_utc": start, "injection_end_utc": f.get("injection_end_utc", ""),
                "verdict": verdict, "operator_review": ver_j.get("operator_review_required", ""),
                "event_loss": loss, "predicted_modality": f.get("expected_winning_modality", ""),
                "trace_visibility": f.get("target_trace_visibility", ""),
                "kernel": has("kernel"), "ust": has("ust"), "spans": has("otlp"), "logs": has("logs"),
                "metrics": metrics, "load": os.path.exists(run + "_load.csv"),
                "siblings": ";".join(os.path.basename(s) for s in sibs),
                "size_gb": round(size / 1e9, 3), "files": nfiles, "caveats": "",
            })

if unmapped:
    sys.exit(f"folders not named in problems.csv: {dict(unmapped)}")
ids = Counter(r["run_id"] for r in rows)
for r in rows:
    if ids[r["run_id"]] > 1:
        print("same id, campaign appended:", r["run_id"], r["old_path"])
        r["run_id"] += f"__{r['campaign']}"
assert len({r["run_id"] for r in rows}) == len(rows), "run ids still not unique"
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: (r["category"], r["problem"], r["environment"], r["setting"], r["mode"], r["repeat"])))
print(f"runs {len(rows)}  problems {len({r['problem'] for r in rows if r['problem']})}  size {sum(r['size_gb'] for r in rows) / 1000:.2f} TB")
for k, v in sorted(Counter(r["campaign"] for r in rows).items()):
    print(f"  {k:28s} {v}")
