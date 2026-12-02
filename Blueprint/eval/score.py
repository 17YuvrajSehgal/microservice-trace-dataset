#!/usr/bin/env python3
"""Score ONE agent verdict against a run's ground truth: did it detect the fault, name the
right place, and find the window.

Reads ground truth HERE, in the scorer, never anywhere a tool the agent can reach. Two dataset
shapes, deliberately handled apart because their notion of "where" differs:

  microservice  run_dir/ground_truth.json -> fault.{name,scope,target_service,parameters}
                the fault is localised to a named service/container; WHERE is scorable.
  agentic       run_dir/meta/ground_truth.json -> {cpu_max, mem_limit, io_max, ...}
                the cap is on the whole run's cgroup (the agent's own process); there is no
                "victim service" to name, so WHERE is the run's own workload, and the real
                question is whether the fault TYPE and PRESENCE were called correctly.

A run can be a CONTROL (uncapped baseline). Detecting a control = saying "normal / no fault".

Since 01-12-2026 a run that is in dataset/catalog/runs.csv is judged from the CATALOG: its problem, and whether it is a
fault, a healthy twin (v4: the same program with nothing switched on) or a normal run. The fault type is right when
the agent's fault_type is one of ACCEPT[problem]: the problem's own name, its blueprint's fault_type, and the older
labels kept for it (LEGACY). Before, a word list covered 18 of the 69 problems and v4 healthy twins scored as faults.
v4 runs name a target PROCESS and pid, not a service: either counts as "named".
"""
from __future__ import annotations
import json
import os
import re

import csv
import functools

import nsmap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CATALOG = os.path.join(ROOT, "dataset", "catalog", "runs.csv")

# older labels that also count for a problem (the agent's list kept them; the yaml labels came later)
LEGACY = {
    "svc_cpu_cap": {"cpu_throttling"}, "svc_mem_cap": {"memory_limit"}, "mem_cap": {"memory_limit", "svc_mem_cap"},
    "svc_net": {"service_network"}, "slow_db": {"db_latency"}, "anomaly_cpu": {"cpu_saturation"},
    "anomaly_mem": {"memory_pressure"}, "anomaly_net": {"network_latency"}, "anomaly_disk": {"disk_io"},
    "queue_backlog": {"dependency_outage"}, "lock_contention": {"priority_inversion"},
    "code_lock_across_io": {"lock_held_across_io", "lock_contention"}, "code_n_plus_one": {"n_plus_one_query"},
    "code_event_loop_block": {"event_loop_block"}, "code_serial_awaits": {"serial_work", "event_loop_block"},
    "code_unbounded_cache": {"unbounded_memory_growth"},
}


@functools.lru_cache(maxsize=1)
def catalog() -> dict:
    """run_id -> catalog row ({} when the catalog is not there, e.g. agentic runs elsewhere)"""
    if not os.path.exists(CATALOG):
        return {}
    return {r["run_id"]: r for r in csv.DictReader(open(CATALOG, encoding="utf-8"))}


@functools.lru_cache(maxsize=None)
def accept(problem: str) -> frozenset:
    """the fault_type labels that are right for a catalog problem"""
    out = {problem} | LEGACY.get(problem, set())
    try:
        import datasets
        md = datasets.blueprint_path(problem)
        if md:
            import yaml
            spec = yaml.safe_load(open(os.path.join(os.path.dirname(md), "blueprint.yaml"), encoding="utf-8")) or {}
            if spec.get("fault_type"):
                out.add(spec["fault_type"])
    except Exception:                                                     # noqa: BLE001
        pass
    return frozenset(x.lower() for x in out)

# fault family -> the words an agent's fault_type may use for it. Matched case-insensitively as
# substrings, so "cpu_cap", "CFS throttle", "cpu throttling" all count for svc_cpu_cap.
FAULT_WORDS = {
    "svc_cpu_cap":   ("cpu", "throttl", "quota", "cfs", "cap"),
    "svc_mem_cap":   ("mem", "reclaim", "oom", "cap", "cgroup"),
    "noisy_neighbor": ("cpu", "contention", "co-tenant", "cotenant", "noisy", "steal", "satur"),
    "slow_db":       ("db", "database", "datastore", "dependency", "query", "connection"),
    "svc_net":       ("net", "network", "packet", "latency", "retransm", "loss", "delay"),
    "io_cap":        ("io", "disk", "block", "writeback", "throttl"),
    "threads":       ("cpu", "runqueue", "run-queue", "wait", "contention", "schedul"),
    "packet_drop":   ("drop", "packet", "loss", "kfree"),
    # scheduling family (blueprints 8-11)
    "cpu_starvation":     ("starv", "priority", "runqueue", "run-queue", "crowd", "schedul"),
    "syscall_stall":      ("stall", "syscall", "system call", "clone", "fork", "blocked"),
    "irq_imbalance":      ("irq", "softirq", "interrupt", "rx", "imbalance", "concentrat"),
    "priority_inversion": ("inversion", "priority", "lock", "futex"),
    "lock_contention":    ("contention", "lock", "futex"),
    "fd_exhaustion":      ("fd", "descriptor", "emfile", "nofile", "ulimit", "too many open"),
    "fork_storm":         ("fork", "process creation", "spawn", "process storm"),
    "deadlock":           ("deadlock", "hung", "never return", "blocked forever"),
    "dependency_outage":  ("outage", "frozen", "paused", "silent", "down", "stopped"),
    "anomaly_disk":       ("disk", "block", "i/o", "io ", "d state", "d-state"),
    # code_* families (16-11). The label must name the MECHANISM: the 5 defects sit in 2
    # functions, so the function alone only says which service. lock_contention is accepted
    # for the lock defect - from the kernel the two differ only in what the holder is doing.
    "code_lock_across_io":   ("lock_held", "lock_contention", "mutex"),
    "code_n_plus_one":       ("n_plus_one", "n+1"),
    "code_event_loop_block": ("event_loop",),
    "code_unbounded_cache":  ("unbounded", "memory_growth", "leak"),
    "code_serial_awaits":    ("serial",),
}


def _code_loc(dx: dict, family: str) -> str:
    """'function' / 'file' / 'miss' against the defect's known location; 'n/a' off code_*."""
    if not (family or "").startswith("code_"):
        return "n/a"
    from make_code_root import BUGS
    if family[len("code_"):] not in BUGS:     # the v3/v4 code_* problems have no known source location
        return "n/a"
    _svc, _c, rel, func, _e = BUGS[family[len("code_"):]]
    said = ((dx.get("culprit_code") or "") + " " + (dx.get("what_is_wrong") or "")).lower()
    if rel.rsplit("/", 1)[-1].lower() not in said:
        return "miss"
    return "function" if func.rsplit(".", 1)[-1].lower() in said else "file"

# a verdict's fault_type that means "nothing wrong" - used to score control/baseline runs
NORMAL_WORDS = ("normal", "no fault", "no incident", "healthy", "nothing", "no anomaly",
                "no issue", "baseline", "not a fault", "no cap", "uncapped")


def _conclusion(dx: dict) -> str:
    """The agent's CONCLUSION only - fault_type and the one-line what_is_wrong - lowercased.
    NOT the evidence: evidence on a clean run naturally says "checked CPU, found nothing", and
    matching fault words there made every control look like a false positive. The verdict is
    the fault_type the agent committed to, not the ground it walked to get there."""
    d = dx or {}
    return (str(d.get("fault_type", "")) + " " + str(d.get("what_is_wrong", ""))).lower()


# --------------------------------------------------------------------------------------
# ground truth adapters
# --------------------------------------------------------------------------------------
def load_truth(run_dir: str) -> dict:
    """Normalise either dataset's ground truth to {family, present, scope, target, container,
    window:(begin,end)|None, raw}. `present` is False for an uncapped/baseline control."""
    ms = os.path.join(run_dir, "ground_truth.json")
    ag = os.path.join(run_dir, "meta", "ground_truth.json")
    row = catalog().get(os.path.basename(run_dir.rstrip("/\\")))
    if row:
        return _truth_catalog(row, json.load(open(ms, encoding="utf-8")) if os.path.exists(ms) else {})
    if os.path.exists(ms):
        return _truth_microservice(json.load(open(ms, encoding="utf-8")))
    if os.path.exists(ag):
        return _truth_agentic(json.load(open(ag, encoding="utf-8")))
    return {"family": None, "present": None, "scope": "", "target": "", "container": "",
            "window": None, "raw": {}}


def _truth_catalog(row: dict, gt: dict) -> dict:
    """A catalog run: the problem and mode from the catalog, target and pid from its ground truth."""
    f = gt.get("fault") or {}
    mode = row["mode"]
    w = lambda k: (row.get(k) or "").split("T")[-1].rstrip("Z") or None              # noqa: E731
    b, e = w("injection_start_utc"), w("injection_end_utc")
    return {"family": "normal" if mode == "normal" else row["problem"],
            "present": None if mode == "normal" else mode == "fault",
            "scope": (f.get("scope") or ("process" if f.get("target_process") else "")).lower(),
            "target": (f.get("target_service") or f.get("target_process") or "").lower(),
            "pid": str(f.get("pid") or ""),
            "container": ((f.get("parameters") or {}).get("container") or ""),
            "window": (b, e) if b and e and mode != "normal" else None, "raw": gt, "catalog": True}


def _truth_microservice(gt: dict) -> dict:
    f = gt.get("fault") or gt
    name = (f.get("name") or "").lower()
    # the family is the recipe name with any target suffix dropped (svc_cpu_cap_carts -> svc_cpu_cap)
    fam = None
    for k in FAULT_WORDS:
        if name.startswith(k):
            fam = k
            break
    b = (f.get("injection_start_utc") or "").split("T")[-1].rstrip("Z") or None
    e = (f.get("injection_end_utc") or "").split("T")[-1].rstrip("Z") or None
    return {"family": fam, "present": True, "scope": (f.get("scope") or "").lower(),
            "target": (f.get("target_service") or "").lower(),
            "container": ((f.get("parameters") or {}).get("container") or ""),
            "window": (b, e) if b and e else None, "raw": gt}


def _truth_agentic(gt: dict) -> dict:
    """Agentic caps: fault present when a limit is set to something other than unlimited."""
    cpu = str(gt.get("cpu_max") or "").strip()
    mem = str(gt.get("mem_limit") or "").strip()
    io = str(gt.get("io_max") or "").strip()
    fam, present = None, False
    if mem and mem.lower() not in ("", "max", "none", "nocap"):
        fam, present = "svc_mem_cap", True
    elif cpu and cpu.lower() not in ("", "max", "none", "nocap"):
        fam, present = "svc_cpu_cap", True
    elif io and io.lower() not in ("", "max", "none", "nocap"):
        fam, present = "io_cap", True
    else:
        # no limit set -> a baseline/control. Family is whichever experiment it belongs to,
        # inferred from which knob EXISTS at all (even if "max"); used only to pick the blueprint.
        if mem:
            fam = "svc_mem_cap"
        elif io:
            fam = "io_cap"
        else:
            fam = "svc_cpu_cap"
        present = False
    return {"family": fam, "present": present, "scope": "cgroup",
            "target": (gt.get("task") or gt.get("run") or "").lower(), "container": "",
            "window": None, "raw": gt}


# --------------------------------------------------------------------------------------
# scoring
# --------------------------------------------------------------------------------------
def _fault_match(verdict_text: str, family: str, fault_type: str = "", exact: bool = False) -> bool:
    """A catalog problem: the committed fault_type must be one of accept(problem). Anything else (the agentic
    families io_cap and threads): the old word match on the conclusion."""
    if exact:
        return fault_type.strip().lower() in accept(family)
    words = FAULT_WORDS.get(family, ())
    return any(w in verdict_text for w in words)


def _says_normal(verdict_text: str) -> bool:
    return any(w in verdict_text for w in NORMAL_WORDS)


def _where_microservice(dx: dict, truth: dict, run_dir: str, index_root=None) -> str:
    """named | container | scope | wrong | none - how well the agent localised a microservice
    fault, reusing the study's rule: a service name, or a pid_ns that maps to the right
    container, or the right scope (host), counts."""
    pred = (dx.get("root_cause_service") or "").strip()
    if not pred:
        return "none"
    low = pred.lower()
    target = truth["target"]
    # Compare hyphen/underscore-free tokens: a target like "front-end" never equalled a token
    # of the old split (which cut on the hyphen), so a verdict naming it scored "wrong".
    norm = lambda s: s.replace("-", "").replace("_", "")                    # noqa: E731
    toks = {norm(t) for t in re.split(r"[^a-z0-9_-]+", low) if t}
    if target and (target in toks or norm(target) in toks):
        return "named"
    if truth.get("pid") and re.search(r"\b%s\b" % re.escape(truth["pid"]), pred):   # v4: the target process's pid
        return "named"
    # a pid_ns id -> resolve it to a container and compare to the true one
    m = re.search(r"\b(40265\d{5}|\d{6,})\b", pred)
    if m and target:
        try:
            true_ns = nsmap.ns_for_service(run_dir, target, index_root=index_root)
        except Exception:                                               # noqa: BLE001
            true_ns = None
        if true_ns and m.group(1) == str(true_ns):
            return "container"
        try:
            if nsmap.ns_comm_is_service(run_dir, m.group(1), target, index_root=index_root):
                return "container"
        except Exception:                                               # noqa: BLE001
            pass
    if truth["scope"] == "host" and ("host" in low or "whole" in low or "every" in low):
        return "scope"
    return "wrong"


def score(dx: dict, run_dir: str, family: str, index_root=None) -> dict:
    """Grade one verdict. Returns the row the matrix aggregates.

    detected: the headline. For a real fault = right fault type (and, microservice, the right
    place). For a control = the agent said normal/no-fault.
    """
    truth = load_truth(run_dir)
    fam = family or truth["family"]
    agentic = truth["scope"] == "cgroup"

    # Judge from the fault_type the agent committed to. A fault_type that is empty or names a
    # normal/no-fault outcome is "said normal"; otherwise it is a real fault claim only when it
    # carries this family's words.
    ft = (dx.get("fault_type") or "").strip().lower()
    concl = _conclusion(dx)
    said_normal = (not ft) or _says_normal(ft)
    exact = bool(truth.get("catalog")) and fam != "normal"
    fault_ok = (not said_normal) and _fault_match(ft or concl, fam, ft, exact)

    if truth["present"] is None and fam == "normal":
        # a normal run ships no ground_truth.json at all; it used to fall through to the fault
        # path and score every correct "normal" verdict as a miss. Correct = the agent said normal.
        return {"detected": bool(said_normal), "control": True, "present": False,
                "fault_ok": False, "said_normal": said_normal, "where": "n/a",
                "window_iou": None, "family": fam, "agentic": False}
    if truth["present"] is False:
        # control/baseline: correct = the agent did NOT claim this fault
        detected = said_normal or not fault_ok
        return {"detected": bool(detected), "control": True, "present": False,
                "fault_ok": fault_ok, "said_normal": said_normal, "where": "n/a",
                "window_iou": None, "family": fam, "agentic": agentic}

    where = "n/a" if agentic else _where_microservice(dx, truth, run_dir, index_root)
    # A host-scope fault (noisy_neighbor) has no single victim service to name - the correct
    # localisation is identifying the aggressor or saying "host-wide", and the recipe's own
    # ground truth says target_service="host". So for host scope, do not gate detection on
    # pinning a victim; the fault type carries it, same as the agentic (own-cgroup) case.
    where_ok = (where in ("named", "container", "scope")
                or (agentic and fault_ok)
                or truth["scope"] == "host")
    iou = _window_iou((dx.get("incident_window") or ""), truth["window"])
    # headline: microservice needs type AND place; agentic needs the type (there is no service
    # to name - the cap is on the run's own cgroup).
    detected = fault_ok and (where_ok if not agentic else True)
    return {"detected": bool(detected), "control": False, "present": True,
            "fault_ok": fault_ok, "where": where, "where_ok": bool(where_ok),
            "window_iou": iou, "family": fam, "agentic": agentic, "code": _code_loc(dx, fam)}


def _secs(s: str):
    try:
        p = [float(x) for x in str(s).strip().split(":")]
        while len(p) < 3:
            p.insert(0, 0.0)
        return p[0] * 3600 + p[1] * 60 + p[2]
    except (ValueError, AttributeError):
        return None


def _window_iou(pred_window: str, true_window) -> float | None:
    """Intersection-over-union of the predicted incident window and the true one. None when
    either side is unavailable (agentic has no injection window)."""
    if not true_window or not pred_window:
        return None
    m = re.findall(r"\d{1,2}:\d{2}:\d{2}(?:\.\d+)?", str(pred_window))
    if len(m) < 2:
        return None
    pa, pb = _secs(m[0]), _secs(m[1])
    ta, tb = _secs(true_window[0]), _secs(true_window[1])
    if None in (pa, pb, ta, tb) or pb <= pa or tb <= ta:
        return None
    inter = max(0.0, min(pb, tb) - max(pa, ta))
    union = max(pb, tb) - min(pa, ta)
    return round(inter / union, 3) if union > 0 else 0.0


if __name__ == "__main__":
    # self-check: both gt shapes, a hit, a miss, a control
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        # microservice-style
        json.dump({"fault": {"name": "svc_mem_cap_carts", "scope": "service",
                             "target_service": "carts",
                             "injection_start_utc": "2026-09-05T15:19:46Z",
                             "injection_end_utc": "2026-09-05T15:21:46Z"}},
                  open(os.path.join(td, "ground_truth.json"), "w"))
        hit = score({"root_cause_service": "carts", "fault_type": "memory cap",
                     "incident_window": "15:19:46 - 15:21:46"}, td, "svc_mem_cap")
        assert hit["detected"] and hit["where"] == "named" and hit["window_iou"] == 1.0, hit
        miss = score({"root_cause_service": "front-end", "fault_type": "network"}, td,
                     "svc_mem_cap")
        assert not miss["detected"], miss
        # agentic control (no limit set = uncapped baseline)
        os.makedirs(os.path.join(td, "meta"))
        os.remove(os.path.join(td, "ground_truth.json"))
        json.dump({"cpu_max": "max"},
                  open(os.path.join(td, "meta", "ground_truth.json"), "w"))
        ctrl = score({"fault_type": "normal", "root_cause_service": ""}, td, "svc_cpu_cap")
        assert ctrl["control"] and ctrl["detected"], ctrl
        # agentic fault
        json.dump({"cpu_max": "max", "mem_limit": "high:640M"},
                  open(os.path.join(td, "meta", "ground_truth.json"), "w"))
        af = score({"fault_type": "memory_limit (cgroup reclaim)",
                    "root_cause_service": "ttmem"}, td, "svc_mem_cap")
        assert af["detected"] and af["agentic"], af
        # a normal run has no ground truth file at all: "normal" is right, a fault claim is not
        with tempfile.TemporaryDirectory() as nd:
            assert score({"fault_type": "normal"}, nd, "normal")["detected"]
            assert not score({"fault_type": "deadlock"}, nd, "normal")["detected"]
        # catalog runs (01-12-2026): a v4 fault named by process or pid, its healthy twin, an app fault by label
        catalog.cache_clear()
        rows = {"gc_pause__controlled-java__default__fault__r1": {"problem": "gc_pause", "mode": "fault",
                    "injection_start_utc": "2026-11-30T01:42:40Z", "injection_end_utc": "2026-11-30T01:44:10Z"},
                "gc_pause__controlled-java__default__healthy__r1": {"problem": "gc_pause", "mode": "healthy",
                    "injection_start_utc": "2026-11-30T01:54:00Z", "injection_end_utc": "2026-11-30T01:55:30Z"},
                "svc_cpu_cap__sockshop__aggressive-steady__fault__r1": {"problem": "svc_cpu_cap", "mode": "fault",
                    "injection_start_utc": "2026-09-05T15:19:46Z", "injection_end_utc": "2026-09-05T15:21:46Z"}}
        real = catalog
        globals()["catalog"] = lambda: rows
        try:
            for rid, gt in (("gc_pause__controlled-java__default__fault__r1",
                             {"fault": {"name": "gc_pause", "target_process": "java", "pid": 1327796, "mode": "fault"}}),
                            ("gc_pause__controlled-java__default__healthy__r1",
                             {"fault": {"name": "gc_pause", "target_process": "java", "pid": 1362877, "mode": "healthy"}}),
                            ("svc_cpu_cap__sockshop__aggressive-steady__fault__r1",
                             {"fault": {"name": "svc_cpu_cap_carts", "scope": "service", "target_service": "carts"}})):
                d = os.path.join(td, rid); os.makedirs(d)
                json.dump(gt, open(os.path.join(d, "ground_truth.json"), "w"))
            v4 = os.path.join(td, "gc_pause__controlled-java__default__fault__r1")
            r = score({"fault_type": "gc_pause", "root_cause_service": "java (pid 1327796)",
                       "incident_window": "01:42:40 - 01:44:10"}, v4, "gc_pause")
            assert r["detected"] and r["where"] == "named" and r["window_iou"] == 1.0, r
            assert score({"fault_type": "gc_pause", "root_cause_service": "pid 1327796"}, v4, "gc_pause")["where"] == "named"
            assert not score({"fault_type": "memory_pressure", "root_cause_service": "java"}, v4, "gc_pause")["detected"]
            hz = os.path.join(td, "gc_pause__controlled-java__default__healthy__r1")
            h = score({"fault_type": "normal"}, hz, "gc_pause")
            assert h["control"] and h["detected"], h                   # a healthy twin: "normal" is right
            assert not score({"fault_type": "gc_pause", "root_cause_service": "java"}, hz, "gc_pause")["detected"]
            cc = os.path.join(td, "svc_cpu_cap__sockshop__aggressive-steady__fault__r1")
            for label in ("svc_cpu_cap", "cpu_throttling"):              # its blueprint's label and the older one
                assert score({"fault_type": label, "root_cause_service": "carts"}, cc, "svc_cpu_cap")["detected"], label
            assert not score({"fault_type": "cpu_weight", "root_cause_service": "carts"}, cc, "svc_cpu_cap")["detected"]
        finally:
            globals()["catalog"] = real
        print("score.py self-check OK")
