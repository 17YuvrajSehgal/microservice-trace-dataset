# 0042 · lesson · Batch 2: code_serial_awaits mislabel found (Q-010); more blueprint limits

- **type:** lesson
- **date:** 2026-12-10T13:56-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

New notes: Mining root-cause knowledge, Mogul 2001 Nagle, ASFC, Yang 2018 DB perf bugs, Davis 2018 Node timeouts, MSoFSAnomaly, Beyond Fault Localization, cryptomining. Found via DrAsync: code_serial_awaits is injected as a 40 ms busy-wait (inject_defects.py 335-339), i.e. an event-loop block, not true serialized awaits (Q-010, default: describe as a blocking variant). More limits for the next blueprint version: 11 'chained inversion' is Sha 1990's 'transitive blocking' (rename/define); 17 misses sync-file-call blocks and libuv worker-pool exhaustion; 20 needs a Linux source for the 40 ms delayed-ACK timer. Evidence for the plan: Beyond Fault Localization shows agents at 4.1% (node) and 2.1% (disk I/O) on held-out faults below the service tier, but 79-90% Acc@1 on Train Ticket without procedures (strong no-blueprint baseline needed); MSoFSAnomaly flags post-fault 'pseudo-normal' windows (state how windows near fault end are labelled).

**Why:** Record findings that affect dataset labels, blueprints and evaluation design.

**Evidence:** inject_defects.py; research-docs/notes/drasync-2022.md; beyond-fault-localization-2026.md
