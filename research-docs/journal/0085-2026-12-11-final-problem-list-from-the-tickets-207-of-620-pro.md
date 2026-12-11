# 0085 · result · Final problem list from the tickets: 207 of 620 problems are OS-level; library covers 82; 10 new families proposed

- **type:** result
- **date:** 2026-12-11T00:05-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.0
- **engine:** 0.7.0

All 620 records read in full by eight reader agents against one brief and labelled (existing family, new candidate, or not OS-level); merged and counted by Blueprint/ticket-mining/coverage.py. 413 (67%) are not operating-system problems. Of 207 OS-level ones, 82 fall in 24 existing families (disk_full 30, anomaly_cpu 6, slow_query 5, db_table_lock 5, ...). 125 fall in new candidates: blocked for ever in one system call 22, crash by signal 15, hypervisor effects 14, timeout too short 13, network file system 11, OOM kill 11, unknown signal sender 8, leftover lock 7, boot/hardware 6, orphan processes 5, kernel-limit errors 4, syscall overhead 3. Ten are proposed for collection; with them coverage of OS-level problems would be 181 of 207. Limits: labels from one model reading, strict matching, build-infrastructure tickets, and the readers flagged 72 records (12%) that may still hold identifying items the automatic check cannot find.

**Evidence:** research-docs/docs/t0_0-problem-list.md; Blueprint/ticket-mining/coverage.py
