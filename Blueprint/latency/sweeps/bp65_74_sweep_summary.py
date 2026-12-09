#!/usr/bin/env python3
"""bp65_74_sweep_summary.py - score the bp65-74 sweep (bp65_74_sweep.sbatch) over all 1079 runs.

    python3 bp65_74_sweep_summary.py [sweep_dir] [catalog]

Per blueprint: own fault runs found, own healthy twins that fired, and every OTHER run that fired (a false
alarm), grouped by problem. blk_wait and conn_fail serve two blueprints each; each verdict is scored apart.
"""
import csv, os, sys
from collections import Counter, defaultdict

W = sys.argv[1] if len(sys.argv) > 1 else "/scratch/yuvraj17/stratatrace/work/sweep_bp65_74"
CAT = sys.argv[2] if len(sys.argv) > 2 else "/scratch/yuvraj17/stratatrace/repo/dataset/catalog/runs.csv"
BP = [  # blueprint, own problem, tool output file, the verdict text that means "fires"
    ("65", "slow_device", "65_blk_wait", "THE DEVICE IS SLOW"),
    ("66", "io_cap", "65_blk_wait", "HELD BACK BEFORE"),
    ("67", "page_cache_stolen", "67_cache_steal", "A NEIGHBOUR PUSHED"),
    ("68", "swap_thrash", "68_swap_rate", "THRASHING ON SWAP"),
    ("69", "compound", "69_compound_check", "TWO FAULTS AT ONCE"),
    ("70", "file_scan", "70_new_paths", "READS FILES IT NEVER"),
    ("71", "bad_port", "71_conn_fail", "WRONG PORT"),
    ("72", "wrong_dns", "71_conn_fail", "WRONG ADDRESS"),
    ("73", "inode_full", "73_create_fail", "NEW FILES FAIL, WRITES DO NOT"),
    ("74", "writeback_throttle", "74_dirty_throttle", "HELD AT THE DIRTY LIMIT:"),
]
runs = {r["run_id"]: r for r in csv.DictReader(open(CAT))}
done = {d for d in os.listdir(f"{W}/out") if os.path.exists(f"{W}/out/{d}/.done")}
failed = sorted(d for d in done if os.path.exists(f"{W}/out/{d}/FAILED"))
print(f"runs in catalog {len(runs)}, swept {len(done)}, slice failures {len(failed)}")
for d in failed[:10]:
    print("   FAILED", d, open(f"{W}/out/{d}/FAILED").read().strip()[:150])


def verdict(rid, f):
    p = f"{W}/out/{rid}/{f}"
    if not os.path.exists(p):
        return None
    v = [l for l in open(p, errors="replace") if l.startswith("VERDICT")]
    return v[-1].strip() if v else "NO VERDICT"


for bp, own, f, fire in BP:
    found = tot = hfp = 0; other = defaultdict(list)
    for rid in done - set(failed):
        r = runs.get(rid)
        v = verdict(rid, f)
        if not r or v is None:
            continue
        hit = fire in v
        if r["problem"] == own and r["mode"] == "fault":
            tot += 1; found += hit
        elif r["problem"] == own:
            hfp += hit
        elif hit:
            other[r["problem"] or "normal"].append((rid, v))
    n_other = sum(len(v) for v in other.values())
    print(f"\n== {bp} {own} ({f}): own fault runs {found}/{tot}, own healthy fired {hfp}, OTHER runs fired {n_other}")
    for prob, lst in sorted(other.items(), key=lambda x: -len(x[1])):
        print(f"   {prob}: {len(lst)}  e.g. {lst[0][0]}: {lst[0][1][9:200]}")
