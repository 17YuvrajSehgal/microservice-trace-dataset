# Report: RCAStudio: Agentic Blueprints for Root Cause Analysis from observability data

Verified findings only. Each section matches a research question or task in `PLAN.md`. Every claim points to its evidence (a file in `Blueprint/eval/`, a table, a figure). The paper is written from this file.

## Shared prerequisites

### T0.0: Mine the partner's Jira tickets for problems we do not cover

- **Result:** A local model on the cluster turned 2,405 tickets into generic records (1 ticket was too long to read): 620 describe a performance or reliability problem. Reader agents labelled every record once. 207 of the 620 (33%) have an operating-system-level cause; 413 do not (wrong build logic 159, wrong settings 98, slow algorithms 46, an outside service down 44, no cause given 43, too few machines 23). Of the 207, existing families hold 82 by the readers' labels, and 106 when two groups are counted under existing families by the rule "one family, one mechanism" (silent network peer 13 as `dependency_outage`, OOM kill 11 as `svc_mem_cap`): 40% to 51%. Nine mechanisms have no family and are registered for collection, with `oom_kill` as a new setting: `stuck_call`, `slow_network_fs`, `signal_kill`, `short_timeout`, `crash_signal`, `stale_lock`, `orphan_procs`, `sem_leak`, `audit_overhead` (68 records). By label that would bring coverage to 174 of 207 (84%), an upper bound.
- **Evidence:** `research-docs/docs/t0_0-problem-list.md` (counts and limits); `Blueprint/ticket-mining/coverage.py` (every count); `Blueprint/latency/CANDIDATE-PROBLEMS.md` section I; `dataset/preparation/fault_catalog.md` amendment of 2026-12-11; `research-docs/RUNLOG.md` (cluster jobs); journal 0089 (independent review).
- **What it means:** Real incidents stand behind 26 existing families, and the tickets give nine new problems that are motivated by practice. Two thirds of the problems in this ticket set are outside what a kernel trace can explain.
- **Limits / threats to validity:** Labels come from one model reading of model-written records; no human check and no second rater (plan version 2). The ticket set is mostly build and CI infrastructure (465 of 620); 32 problems are product software on a device. "A kernel trace would show the cause" is a reader's judgement; no ticket has a trace. The keyword filter dropped 12,019 tickets; a sample of 300 held 15 problems (2 operating-system-level), so the interval is wide. 72 records are set aside because readers reported possibly identifying items.

## RQ1

### T1.1: (name)

- **Result:**
- **Evidence:** (path to output, table or figure)
- **What it means:**
- **Limits / threats to validity:**
