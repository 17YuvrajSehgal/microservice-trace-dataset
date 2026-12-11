# 0087 · decision · Ten ticket-derived families added to the candidates and registered for v4 batch 5

- **type:** decision
- **date:** 2026-12-11T12:31-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.0
- **engine:** 0.7.0

Owner decision: add the new problems from the ticket mining to the candidate list and start collecting. Ten families (I1-I10) are in CANDIDATE-PROBLEMS.md section I and their predictions are in fault_catalog.md section 7 (amendment of 2026-12-11), before any run: stuck_call, oom_kill, slow_network_fs, signal_kill, short_timeout, crash_signal, stale_lock, orphan_procs, sem_leak, audit_overhead. Check against existing mechanisms first: 'blocked on a silent network peer' (13 records) is dependency_outage by rule 1, so it is counted as an existing family and not collected again; coverage.py updated (existing 95 of 207 OS-level records, 46%). This uses the 'at most 10 picks' that the locked plan gives T0.0, so no plan change. Q-018 (dropping the unsupported synthetic candidates) is still open.

**Why:** Ticket-derived problems are motivated by real incidents; the ten have no family in the library.

**Options rejected:** Three blueprints for the blocked-call family (rejected: one mechanism); collecting the silent-peer case as new (rejected: duplicate of dependency_outage).

**Evidence:** Blueprint/latency/CANDIDATE-PROBLEMS.md; dataset/preparation/fault_catalog.md; research-docs/docs/t0_0-problem-list.md
