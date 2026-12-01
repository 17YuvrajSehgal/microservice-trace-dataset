#!/usr/bin/env python3
"""Where the 5 blueprints live, and how to find the runs that match a problem.

Blueprints are the Blueprint/latency folders. A run "matches" a problem when its ground truth
says so (score.load_truth), which works across both dataset shapes without hard-coding paths.
A run is only runnable when its index (<run_id>.tsv.gz) exists under the given index root.
"""
from __future__ import annotations
import os

import score as S

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BP_ROOT = os.path.join(ROOT, "Blueprint", "latency")

# problem -> blueprint folder under Blueprint/latency
BLUEPRINTS = {
    "svc_cpu_cap":    "1_svc_cpu_cap",
    "noisy_neighbor": "2_noisy_neighbor",
    "slow_db":        "3_slow_db",
    "svc_mem_cap":    "4_svc_mem_cap",
    "svc_net":        "5_svc_net",
    "packet_drop":    "7_packet_drop",   # host dropping packets (kfree_skb); for switch/router traces
    # scheduling family (bare-metal / embedded hosts; built from the partner's solved cases)
    "cpu_starvation":     "8_cpu_starvation",      # one thread starved behind a same-prio crowd
    "syscall_stall":      "9_syscall_stall",       # one thread stuck in fork/clone, ioctl, mmap...
    "irq_imbalance":      "10_irq_imbalance",      # softirq / RX piled on one CPU (+ SMT sibling)
    "priority_inversion": "11_priority_inversion", # lock held by a thread that cannot run
    "host_triage":        "0_host_triage",         # one-shot screen for a bare-metal host: routes to 8-11
    "fd_exhaustion":      "12_fd_exhaustion",      # a service hit RLIMIT_NOFILE: EMFILE returns + restart loop
    "fork_storm":         "13_fork_storm",         # one namespace creates processes at a runaway rate
    "deadlock":           "14_deadlock",           # new threads block forever in untimed futex waits
    "dependency_outage":  "15_dependency_outage",  # one container goes silent (paused/stopped) or dies
    "anomaly_disk":       "16_anomaly_disk",       # one process floods the disk; others wait in D state
    # a service's own thread computes without entering the kernel (both visible code defects)
    "code_event_loop_block": "17_event_loop_block",
    "code_serial_awaits":    "17_event_loop_block",
    # problems read with another problem's blueprint (01-12-2026)
    "mem_cap":         "4_svc_mem_cap",          # v4 memory cap: blueprint 4's mem_pressure.py found it unchanged
    "lock_contention": "11_priority_inversion",  # blueprint 11's locks step ends in LOCK CONTENTION, its sibling verdict
    "queue_backlog":   "15_dependency_outage",   # the same trace as dependency_outage (consumer frozen)
    # no blueprint: anomaly_cpu, anomaly_mem, anomaly_net (host-wide stress), code_lock_across_io (no kernel signal)
    # agentic experiments map onto the same blueprints
    "io_cap":         None,          # no blueprint yet
    "threads":        None,          # no blueprint yet
}


def _from_yaml():
    """problem -> folder for every blueprint, from its own blueprint.yaml (id and fault_type). The hand-written
    BLUEPRINTS above wins: it holds the aliases (one problem read with another problem's blueprint)."""
    import glob
    import yaml
    out = {}
    for y in glob.glob(os.path.join(BP_ROOT, "*", "blueprint.yaml")):
        spec = yaml.safe_load(open(y, encoding="utf-8")) or {}
        for key in (spec.get("id"), spec.get("fault_type")):
            if key:
                out.setdefault(key, os.path.basename(os.path.dirname(y)))
    return out


def blueprint_path(problem: str):
    folder = BLUEPRINTS.get(problem, _from_yaml().get(problem) if problem not in BLUEPRINTS else None)
    if not folder:
        return None
    md = os.path.join(BP_ROOT, folder, "BLUEPRINT.md")
    return md if os.path.exists(md) else None


def has_index(run_dir: str, index_root: str) -> bool:
    rid = os.path.basename(run_dir.rstrip("/\\"))
    return os.path.exists(os.path.join(index_root, rid + ".tsv.gz"))


def iter_run_dirs(runs_root: str):
    """Every directory under runs_root that carries ground truth (either dataset shape)."""
    for dirpath, dirnames, filenames in os.walk(runs_root):
        if "ground_truth.json" in filenames or \
           os.path.exists(os.path.join(dirpath, "meta", "ground_truth.json")):
            yield dirpath
            dirnames[:] = []          # a run dir has no nested runs


def discover(problem: str, runs_root: str, index_root: str, include_controls=True):
    """Run dirs that match `problem` by ground truth AND have an index to read. Sorted."""
    out = []
    for rd in iter_run_dirs(runs_root):
        truth = S.load_truth(rd)
        if truth["family"] != problem:
            continue
        if not include_controls and truth["present"] is False:
            continue
        if has_index(rd, index_root):
            out.append(rd)
    return sorted(out)


if __name__ == "__main__":
    import sys
    prob = sys.argv[1] if len(sys.argv) > 1 else "svc_cpu_cap"
    print("blueprint for %s: %s" % (prob, blueprint_path(prob)))
    if len(sys.argv) > 3:
        runs = discover(prob, sys.argv[2], sys.argv[3])
        print("%d runnable runs under %s" % (len(runs), sys.argv[2]))
        for r in runs[:10]:
            print("  ", r)
