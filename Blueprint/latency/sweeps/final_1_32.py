#!/usr/bin/env python3
"""final_1_32.py - the final tool table of blueprints 1-32 (01-12-2026), from three sources:

  results/tools1_32_summary_verdicts.csv  the sweep of all 895 runs (job 2994313), for every blueprint except:
  results/tools4_14_summary_verdicts.csv  blueprint 4 from the re-run (job 2995686): pid_ns fix + its yaml's 30 s
                                          slice. (Blueprint 14 keeps the first sweep: its new lockup rule became a
                                          NOTE, and the earlier window gave more false alarms with the same hits.)
  results/tools1_32_lines.tsv.gz          the saved METRICS and verdict lines, RE-SCORED with the bars set after the
                                          sweep (IN-SAMPLE): 1 cap_check (MIN_LONG 3, MIN_HEADROOM 0.5), 3 dep_lag
                                          (RATIO 10, MIN_ADD_MS 50), 15 ns_silence (RATE_MIN 100).
Re-scoring approximations, said so in MONTREAL-RESULTS.md: 3 picks its victim with the old 10 ms bar, and 15 sees
only the namespace its verdict line named; a re-run of the new tools can differ by a few runs.

    python3 final_1_32.py      # writes results/tools1_32_final_{verdicts.csv,table.md,false_alarms.tsv}
"""
import csv
import gzip
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sweep_summary  # noqa: E402

R = os.path.join(HERE, "results")


def load(name):
    rows = list(csv.DictReader(open(os.path.join(R, name), encoding="utf-8")))
    for r in rows:
        r["fired"] = "" if r["fired"] == "" else int(r["fired"])
    return rows


def lines():
    by = defaultdict(list)
    with gzip.open(os.path.join(R, "tools1_32_lines.tsv.gz"), "rt", encoding="utf-8", errors="replace") as f:
        for ln in f:
            rid, tool, text = ln.rstrip("\n").split("\t", 2)
            by[(tool, rid)].append(text)
    return by


def metrics(texts):
    for x in texts:
        if x.startswith("METRICS:"):
            return dict(kv.split("=", 1) for kv in re.findall(r"(\w+=[^ ]+)", x[8:]))
    return None


def cap(m):          # cap_check.py's rule with its new bars
    if not m or m.get("headroom", "None") == "None":
        return 0
    g, b = int(m["ge50_fault"]), int(m["ge50_base"])
    return int(g >= 3 and b * 5 <= g and float(m["idle_while_waiting"]) >= 0.4 and float(m["headroom"]) >= 0.5)


def dep(m):          # dep_lag.py's rule with its new bars
    if not m or "jump" not in m:
        return 0
    pb, pf, ab, af = float(m["p50_base_ms"]), float(m["p50_fault_ms"]), int(m["answers_base"]), int(m["answers_fault"])
    return int(float(m["jump"]) >= 10 and pf - pb >= 50 and af >= 0.2 * ab and int(m["new_cpu_ge50"]) == 0)


def silence(texts):  # ns_silence.py with RATE_MIN 100
    for x in texts:
        m = re.match(r"VERDICT: SERVICE (FROZEN|GONE): .*? went from ([\d.]+)/s", x)
        if m:
            return int(float(m.group(2)) >= 100), x
    return 0, next((x for x in texts if x.startswith("VERDICT")), "")


def main():
    rows = [r for r in load("tools1_32_summary_verdicts.csv") if r["tool"] != "04_mem_pressure"]
    rows += [r for r in load("tools4_14_summary_verdicts.csv") if r["tool"] == "04_mem_pressure"]
    by = lines()
    for r in rows:
        key = (r["tool"], r["run_id"])
        if r["tool"] == "01_cap_check":
            m = metrics(by[key]); r["fired"] = cap(m)
            r["verdict"] = "re-scored (MIN_LONG 3, MIN_HEADROOM 0.5): " + " ".join(f"{k}={v}" for k, v in (m or {}).items())
        elif r["tool"] == "03_dep_lag":
            m = metrics(by[key]); r["fired"] = dep(m)
            r["verdict"] = "re-scored (RATIO 10, MIN_ADD_MS 50): " + " ".join(f"{k}={v}" for k, v in (m or {}).items())
        elif r["tool"] == "15_ns_silence":
            f, line = silence(by[key]); r["fired"] = f
            r["verdict"] = "re-scored (RATE_MIN 100): " + line
        r["verdict"] = r["verdict"][:300]
    sweep_summary.write(rows, os.path.join(R, "tools1_32_final"))


if __name__ == "__main__":
    main()
