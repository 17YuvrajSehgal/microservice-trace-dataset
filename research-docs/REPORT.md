# Report: RCAStudio: Agentic Blueprints for Root Cause Analysis from observability data

Verified findings only. Each section matches a research question or task in `PLAN.md`. Every claim points to its evidence (a file in `Blueprint/eval/`, a table, a figure). The paper is written from this file.

## Shared prerequisites

### T0.0: Mine the partner's Jira tickets for problems we do not cover

- **Result:** A local model on the cluster turned 2,405 tickets into generic records (1 ticket was too long to read): 620 describe a performance or reliability problem. Reader agents labelled every record once. 207 of the 620 (33%) have an operating-system-level cause; 413 do not (wrong build logic 159, wrong settings 98, slow algorithms 46, an outside service down 44, no cause given 43, too few machines 23). Of the 207, existing families hold 82 by the readers' labels, and 106 when two groups are counted under existing families by the rule "one family, one mechanism" (silent network peer 13 as `dependency_outage`, OOM kill 11 as `svc_mem_cap`): 40% to 51%. Nine mechanisms have no family and are registered for collection, with `oom_kill` as a new setting: `stuck_call`, `slow_network_fs`, `signal_kill`, `short_timeout`, `crash_signal`, `stale_lock`, `orphan_procs`, `sem_leak`, `audit_overhead` (68 records). By label that would bring coverage to 174 of 207 (84%), an upper bound.
- **Evidence:** `research-docs/docs/t0_0-problem-list.md` (counts and limits); `Blueprint/ticket-mining/coverage.py` (every count); `Blueprint/latency/CANDIDATE-PROBLEMS.md` section I; `dataset/preparation/fault_catalog.md` amendment of 2026-12-11; `research-docs/RUNLOG.md` (cluster jobs); journal 0089 (independent review).
- **What it means:** Real incidents stand behind 26 existing families, and the tickets give nine new problems that are motivated by practice. Two thirds of the problems in this ticket set are outside what a kernel trace can explain.
- **Limits / threats to validity:** Labels come from one model reading of model-written records; no human check and no second rater (plan version 2). The ticket set is mostly build and CI infrastructure (465 of 620); 32 problems are product software on a device. "A kernel trace would show the cause" is a reader's judgement; no ticket has a trace. The keyword filter dropped 12,019 tickets; a sample of 300 held 15 problems (2 operating-system-level), so the interval is wide. 72 records are set aside because readers reported possibly identifying items.

### T0.1: Collect the problems found in the partner's tickets

- **Result:** All 10 problems picked in T0.0 (nine new families and `oom_kill` as a setting of `svc_mem_cap`) were collected in the controlled test programs (v4 batch 5, 11-12 December 2026) on two GCP VMs of the usual shape: 212 runs, 3 fault runs and 1 healthy twin per language, in all five languages (`sem_leak` in C, Go and Python). 212 of 212 runs are valid: 159 fault runs confirmed, 53 twins quiet, full kernel profile, no lost events. The runs are on Trillium and in the catalog (1,291 runs, 88 problems). `stuck_call` has two settings (`fifo`, `child`); the registered `tty` setting was not built.
- **Evidence:** `Blueprint/eval/t0_1/validity.csv` and `summary.md` (from `validity_table.py`); `research-docs/docs/t0_1-calibration.md` (each check, its source, pilot and run values, per-family status, departures); `dataset/preparation/fault_catalog.md` amendments of 2026-12-11 (registration) and 2026-12-12 (as collected); `dataset/catalog/runs.csv` (campaign `v4-batch5`) and `collection/v4_manifest_batch5a.csv`, `5b.csv`; `research-docs/RUNLOG.md`; journal 0122 (deviation).
- **What it means:** Every problem from the partner's tickets now has fault and healthy runs whose injection is confirmed, ready for the authoring agent (T0.3) and the new blueprints (T0.5). The two engineering findings (Ubuntu's libuv opens a FIFO through io_uring without waiting; Go catches SIGABRT unless traceback is set to crash) show that a recipe can fail for runtime reasons, not only for the mechanism.
- **Limits / threats to validity:** Small and single-intensity (3 + 1 runs per language, one strength; some faults stronger than most real cases, about 100 OOM kills a second). `audit_overhead` is kernel-only: the service does not slow down, and its check (host CPU) includes the collector's own processes. Some registered language differences are not tested (Java error file switched off; the oom-kill victims are `stress-ng` workers, not the language program). One check changed after data (`audit_overhead` factor 3 -> 2, all runs now scored at 2). Node `stuck_call` was re-collected after a fix instead of skipped. The method text of T0.1 was written after most runs. Lost events come from `lttng stop`'s own count only. All runs are on one machine shape; portability is T0.9.

## RQ1

### T1.1: (name)

- **Result:**
- **Evidence:** (path to output, table or figure)
- **What it means:**
- **Limits / threats to validity:**
