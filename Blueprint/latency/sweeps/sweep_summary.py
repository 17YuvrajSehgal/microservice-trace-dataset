#!/usr/bin/env python3
"""sweep_summary.py <sweep_out_dir> <runs.csv> <out_prefix> - the tool x problem table of a sweep.

For every run folder <out>/<run_id>/ and every tool output file in it (NN_name), the tool "fires"
when its last VERDICT line does not start with "VERDICT: NO". Writes:
  <out_prefix>_verdicts.csv   run_id, problem, environment, mode, campaign, tool, fired, verdict
  <out_prefix>_table.md       per tool: own problem hits by environment; false alarms by problem
"""
import csv
import glob
import os
import sys
from collections import defaultdict

# the problem(s) each tool is FOR (its own family); a tool firing anywhere else is a false alarm
OWN = {"33": {"cpu_weight"}, "34": {"port_scan"}, "35": {"code_thread_leak"},
       "36": {"code_spin_loop", "code_regex_backtrack"}, "37": {"code_large_payload"}, "39": {"rt_hog"},
       "40": {"mtu_blackhole"}, "41": {"login_bruteforce"}, "42": {"unexpected_exec"},
       "43": {"code_ctxswitch_storm"}, "44": {"slow_reader"}, "45": {"code_conn_churn"}, "46": {"net_reorder"},
       "47": {"code_fd_leak"}, "48": {"code_zombie_procs"}, "49": {"code_blocking_wait"},
       "50": {"code_chatty_calls"}, "51": {"net_latency"}, "52": {"dns_delay_jvm"}, "53": {"slow_query"},
       "54": {"code_rate_limit"}, "55": {"code_unbounded_queue"}, "56": {"syn_flood"},
       "57": {"fsync_storm"}, "58": {"io_stall"}, "59": {"listen_overflow"}, "60": {"crash_loop"},
       "61": {"retry_storm"}, "62": {"gc_pause"}, "63": {"db_deadlock"}, "64": {"slow_consumer"},
       # blueprints 2-32 (tools1_32_sweep.sbatch, 01-12-2026); aliases as in Blueprint/eval/datasets.py
       "01": {"svc_cpu_cap"}, "03": {"slow_db"}, "05": {"svc_net"}, "05_net_loss_hostwide": {"anomaly_net"},
       "02": {"noisy_neighbor"}, "04": {"svc_mem_cap", "mem_cap"}, "06": {"conn_pool_exhaustion"},
       "11": {"lock_contention", "priority_inversion"}, "12": {"fd_exhaustion"}, "13": {"fork_storm"},
       "14": {"deadlock"}, "15": {"dependency_outage", "queue_backlog"}, "16": {"anomaly_disk"},
       "17": {"code_event_loop_block", "code_serial_awaits"}, "18": {"resource_abuse"},
       "19": {"data_exfiltration"}, "20": {"nagle_delayed_ack"}, "21": {"dns_delay", "dns_delay_jvm"},
       "22": {"error_storm"}, "23": {"code_n_plus_one"}, "24": {"code_unbounded_cache"},
       "25": {"code_lock_contended", "db_table_lock"}, "26": {"svc_cpuset"}, "27": {"disk_full"},
       "28": {"port_exhaustion"}, "29": {"pid_limit"}, "30": {"code_lock_contended", "db_table_lock"},
       "31": {"slow_client"}, "32": {"net_bandwidth"}}


def verdict(path):
    v = [l.strip() for l in open(path, errors="replace") if l.startswith("VERDICT")]
    if not v:
        return None, ""
    return not v[-1].startswith("VERDICT: NO"), v[-1]


def main():
    out, runs_csv, prefix = sys.argv[1:4]
    runs = {r["run_id"]: r for r in csv.DictReader(open(runs_csv))}
    rows = []
    for d in sorted(glob.glob(os.path.join(out, "*", ""))):
        rid = os.path.basename(d.rstrip("/"))
        r = runs.get(rid)
        if r is None:
            continue
        for f in sorted(glob.glob(os.path.join(d, "[0-9][0-9]_*"))):
            tool = os.path.basename(f)
            fired, line = verdict(f)
            rows.append({"run_id": rid, "problem": r["problem"] or "normal", "environment": r["environment"],
                         "mode": r["mode"], "campaign": r["campaign"], "event_loss": r["event_loss"],
                         "tool": tool, "fired": "" if fired is None else int(fired), "verdict": line[:300]})
    write(rows, prefix)


def write(rows, prefix):
    """the verdicts csv, the per-tool table and the false-alarm list of a list of result rows"""
    with open(prefix + "_verdicts.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    by_tool = defaultdict(list)
    for r in rows:
        by_tool[r["tool"]].append(r)
    md = ["| tool | own: fault runs found (by env) | own healthy/normal fired | false alarms (other problems) | no verdict |",
          "|---|---|---|---|---|"]
    fa_detail = []
    for tool in sorted(by_tool):
        own = OWN.get(tool, OWN.get(tool[:2], set()))   # a full name first: one tool can score two outcomes
        rs = by_tool[tool]
        env_hit, env_n = defaultdict(int), defaultdict(int)
        own_quiet_fired, fa, none = 0, defaultdict(int), 0
        for r in rs:
            if r["fired"] == "":
                none += 1
                continue
            env = r["environment"].split("-")[0]
            if r["problem"] in own and r["mode"] == "fault":
                env_n[env] += 1; env_hit[env] += r["fired"]
            elif r["problem"] in own:
                own_quiet_fired += r["fired"]
            elif r["fired"]:
                fa[r["problem"]] += 1
                fa_detail.append(f"{tool}\t{r['run_id']}\t{r['event_loss']}\t{r['verdict'][:160]}")
        own_s = ", ".join(f"{e} {env_hit[e]}/{env_n[e]}" for e in sorted(env_n)) or "-"
        fa_s = ", ".join(f"{p} {n}" for p, n in sorted(fa.items(), key=lambda kv: -kv[1])) or "none"
        md.append(f"| {tool} | {own_s} | {own_quiet_fired} | {sum(fa.values())}: {fa_s} | {none} |")
    open(prefix + "_table.md", "w").write("\n".join(md) + "\n")
    open(prefix + "_false_alarms.tsv", "w").write("\n".join(sorted(fa_detail)) + "\n")
    print("\n".join(md))
    print(f"\n{len(rows)} tool results on {len({r['run_id'] for r in rows})} runs; {len(fa_detail)} false alarms")


if __name__ == "__main__":
    main()
