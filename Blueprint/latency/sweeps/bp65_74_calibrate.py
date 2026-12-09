#!/usr/bin/env python3
"""bp65_74_calibrate.py - run one verdict tool on the cut slices of all 184 new runs (bp65_74_cut.sbatch).

    python3 bp65_74_calibrate.py <tool.py> <own problem[,problem]> '<FIRE regex on the VERDICT line>' [out.tsv]

For every run: the tool on (baseline, suspect). For the tool's own runs also reversed (suspect as the baseline):
a tool that fires reversed sees a difference, not the fault. Prints own fault runs found per language, own
healthy twins and reversed runs that fired, and every other new run that fired (a first false-alarm test; the
sweep of all 1079 runs comes after). Tool only, no LLM.
"""
import csv, os, re, subprocess, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

S = "/scratch/yuvraj17/stratatrace"; W = f"{S}/work/bp65_74_slices"
tool, own, fire = sys.argv[1], set(sys.argv[2].split(",")), re.compile(sys.argv[3])
out = sys.argv[4] if len(sys.argv) > 4 else None
runs = [r for r in csv.DictReader(open(f"{S}/repo/dataset/catalog/runs.csv")) if r["campaign"] in ("v4-batch3", "v4-batch4")]


def verdict(b, f):
    p = subprocess.run(["python3", tool, b, f, "20"], capture_output=True, text=True, timeout=1800)
    v = [l for l in p.stdout.splitlines() if l.startswith("VERDICT")]
    return v[-1][9:] if v else "ERROR " + (p.stderr.strip().splitlines() or ["no output"])[-1]


def job(r):
    d = f"{W}/{r['run_id']}"
    rows = [(r, "forward", verdict(f"{d}/base.txt", f"{d}/fault.txt"))]
    if r["problem"] in own:
        rows.append((r, "reversed", verdict(f"{d}/fault.txt", f"{d}/base.txt")))
    return rows


with ThreadPoolExecutor(int(os.environ.get("JOBS", "24"))) as ex:
    res = [x for rows in ex.map(job, runs) for x in rows]
found, missed, healthy_fp, rev_fp, other_fp, errors = defaultdict(int), [], [], [], [], []
total = defaultdict(int)
for r, how, v in res:
    hit = bool(fire.search(v)); tag = f"{r['run_id']}: {v[:230]}"
    if v.startswith("ERROR"):
        errors.append(tag)
    elif r["problem"] in own and how == "reversed":
        hit and rev_fp.append(tag)
    elif r["problem"] in own and r["mode"] == "fault":
        total[r["language"]] += 1
        if hit: found[r["language"]] += 1
        else: missed.append(tag)
    elif r["problem"] in own:
        hit and healthy_fp.append(tag)
    else:
        hit and other_fp.append(tag)
print(f"== {os.path.basename(tool)} on {len(runs)} new runs (own: {','.join(sorted(own))})")
print(f"own fault runs found: {sum(found.values())} of {sum(total.values())}  ("
      + ", ".join(f"{l} {found[l]}/{total[l]}" for l in sorted(total)) + ")")
for name, lst in (("missed", missed), ("healthy twins that fired", healthy_fp), ("reversed that fired", rev_fp),
                  ("OTHER new runs that fired", other_fp), ("errors", errors)):
    print(f"{name}: {len(lst)}")
    for t in lst[:12]:
        print("   ", t)
if out:
    with open(out, "w") as fh:
        for r, how, v in res:
            fh.write(f"{r['run_id']}\t{r['problem']}\t{r['mode']}\t{how}\t{v}\n")
