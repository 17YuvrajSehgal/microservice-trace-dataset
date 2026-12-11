# 0083 · result · Ticket records read: 17 existing families supported by real incidents, 11 new candidates, leak check has gaps

- **type:** result
- **date:** 2026-12-10T23:37-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.0
- **engine:** 0.7.0

Read all 384 shareable records (122 in detail, 262 as one line each). The ticket set is build and CI infrastructure; 32 of 620 problems are product software on a device. Existing families with real incidents behind them: disk_full (about 25), OOM kills from too many parallel jobs (8), CPU oversubscription (6), DNS failures (6), database locks and slow queries (13), network loss, MTU mismatch, throughput limits, retry storms, crash loops, long system calls. New candidates, by ticket support: slow network file system (8), blocked for ever on a silent TCP peer (6), killed by an unknown signal sender (5), timeout too short (7), orphaned processes (3), System V semaphore leak (2), per-system-call audit overhead (3), synchronized retries (3), stale file handle (2), runaway writer (1), hypervisor CPU steal (2). Synthetic candidates with ticket support: E2, H1, partly E4, B1, C6; none for the other ten. The leak check missed several items in the shareable file (a part number, a release number, internal file and option names); the file is only on the laptop (git-ignored) and Trillium. This is a reading by hand; the scripted coverage table of the task is still to do.

**Evidence:** research-docs/docs/t0_0-ticket-findings.md
