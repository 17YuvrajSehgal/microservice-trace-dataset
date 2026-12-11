# T0.0: problem list from the partner's tickets (rewritten 11-12-2026 after review)

All numbers below come from `Blueprint/ticket-mining/coverage.py` over one label file (git-ignored). Population:
**all 620 problem records**, unless a line says otherwise. An independent review of this task found gaps; the
section "Limits and open review points" lists them. This file replaces the family tables of
`t0_0-ticket-findings.md`, which was a first reading by hand.

## How the labels were made

- A local model on the cluster rewrote each ticket as a generic record (2,405 tickets mined, 620 problems).
- Eight reader agents each read about 78 records in full and gave every record one label: one of our 79 existing
  problems, a new group, or "not operating-system-level". **One reading. No second rater, no human check.**
- 33 records labelled "new, other" were grouped by hand from the readers' short notes.
- Two reader labels are counted under an existing family by our rule "one family, one mechanism": a thread
  waiting on a network peer that stopped answering (13) is `dependency_outage`; a process ended by the OOM killer
  (11) is `svc_mem_cap`. The readers had both families on their list and did not choose them, so the coverage
  below is given both ways.

## Counts

Population: 620 records.

- Operating-system-level cause: 207 (33%). Not operating-system-level: 413 (67%).
- In an existing family: **106** = 51% of the operating-system-level records, 17% of all records.
  - by the readers' labels alone: 82 (40% of operating-system-level)
  - plus 13 records folded into `dependency_outage` by rule 1
  - plus 11 records folded into `svc_mem_cap` by rule 1
- In the nine new families registered for collection: 68. With them: 174 of 207 operating-system-level records (84%), 28% of all records.

### Existing families (26 families, 106 records)

| Family | Records | Reader judged a kernel trace would show the cause: yes | partly | no |
|---|---|---|---|---|
| `disk_full` | 30 | 11 | 19 | 0 |
| `dependency_outage` | 13 | 6 | 7 | 0 |
| `svc_mem_cap` | 11 | 9 | 2 | 0 |
| `anomaly_cpu` | 6 | 6 | 0 | 0 |
| `slow_query` | 5 | 0 | 5 | 0 |
| `db_table_lock` | 5 | 0 | 5 | 0 |
| `code_large_payload` | 4 | 0 | 4 | 0 |
| `code_n_plus_one` | 3 | 1 | 2 | 0 |
| `net_bandwidth` | 3 | 0 | 3 | 0 |
| `db_deadlock` | 3 | 0 | 2 | 1 |
| `gc_pause` | 2 | 1 | 1 | 0 |
| `code_chatty_calls` | 2 | 0 | 2 | 0 |
| `retry_storm` | 2 | 0 | 2 | 0 |
| `slow_client` | 2 | 0 | 2 | 0 |
| `dns_delay` | 2 | 1 | 1 | 0 |
| `lock_contention` | 2 | 2 | 0 | 0 |
| `code_serial_awaits` | 2 | 0 | 2 | 0 |
| `code_unbounded_cache` | 1 | 0 | 1 | 0 |
| `anomaly_mem` | 1 | 0 | 1 | 0 |
| `code_spin_loop` | 1 | 1 | 0 | 0 |
| `code_rate_limit` | 1 | 0 | 1 | 0 |
| `anomaly_net` | 1 | 0 | 1 | 0 |
| `mtu_blackhole` | 1 | 0 | 1 | 0 |
| `code_blocking_wait` | 1 | 1 | 0 | 0 |
| `anomaly_disk` | 1 | 0 | 1 | 0 |
| `code_regex_backtrack` | 1 | 0 | 1 | 0 |

### New groups (101 records); the first nine are registered for collection

| Family | Records | Reader judged a kernel trace would show the cause: yes | partly | no |
|---|---|---|---|---|
| **Process crashes on a fault signal (SIGSEGV, SIGBUS, SIGABRT)** (`crash_signal`) | 15 | 3 | 12 | 0 |
| **A configured timeout shorter than the operation normally needs** (`short_timeout`) | 13 | 0 | 10 | 3 |
| **Stuck for ever in one system call on a pipe, a terminal or a child** (`stuck_call`) | 9 | 6 | 3 | 0 |
| **Killed by a signal from another process** (`signal_kill`) | 8 | 8 | 0 | 0 |
| **Network file system: many small operations, each waiting a round trip** (`slow_network_fs`) | 7 | 5 | 2 | 0 |
| **A leftover lock file or lock blocks later work** (`stale_lock`) | 7 | 0 | 7 | 0 |
| **Children outlive their killed parent and keep using resources** (`orphan_procs`) | 5 | 3 | 2 | 0 |
| **An audit service or interception library slows every file call** (`audit_overhead`) | 3 | 2 | 1 | 0 |
| **Leaked System V semaphores use up a kernel limit** (`sem_leak`) | 1 | 1 | 0 | 0 |
| The virtual machine's host: CPU steal, emulated devices, resets, migration | 14 | 0 | 9 | 5 |
| Reboot, boot-time or hardware fault | 6 | 0 | 4 | 2 |
| Network file system: stale handle, late visibility, truncated file | 4 | 1 | 3 | 0 |
| Another kernel limit: no memory to start a process, argument list too long, entropy | 3 | 2 | 1 | 0 |
| Application-level race or worker crash | 3 | 0 | 3 | 0 |
| Many clients retry at the same moment | 2 | 1 | 1 | 0 |
| A loop writes without end and fills a disk | 1 | 1 | 0 | 0 |

### Not operating-system-level (413 records)

| Family | Records | Reader judged a kernel trace would show the cause: yes | partly | no |
|---|---|---|---|---|
| Wrong script or tool logic | 159 | 0 | 15 | 144 |
| Wrong setting, permission, credential | 98 | 0 | 21 | 77 |
| Slow algorithm or unneeded work | 46 | 0 | 15 | 31 |
| Another service down or slow | 44 | 0 | 19 | 25 |
| No cause given | 43 | 0 | 17 | 26 |
| Too few machines for the work | 23 | 0 | 5 | 18 |

Keyword filter, problems of any kind in 300 random dropped tickets: 15 (5.0%; 95% interval 3.1% to 8.1%), so 367 to 972 in the 12,019 dropped tickets.

Keyword filter, operating-system-level problems in 300 random dropped tickets: 2 (0.7%; 95% interval 0.2% to 2.4%), so 22 to 288 in the 12,019 dropped tickets.

For the 548 records that remain after 72 were set aside (possibly identifying items):

Population: 548 records (72 set aside).

- Operating-system-level cause: 195 (36%). Not operating-system-level: 353 (64%).
- In an existing family: **101** = 52% of the operating-system-level records, 18% of all records.
  - by the readers' labels alone: 79 (41% of operating-system-level)
  - plus 11 records folded into `dependency_outage` by rule 1
  - plus 11 records folded into `svc_mem_cap` by rule 1
- In the nine new families registered for collection: 63. With them: 164 of 195 operating-system-level records (84%), 30% of all records.

## What this supports, and what it does not

- **Supported:** most problems in this ticket set (two thirds) are not operating-system-level. Of the ones that
  are, about half fall in families we have, between 40% (readers' labels alone) and 51% (with the two fold-ins).
- **Supported:** nine mechanisms with no family in the library, registered for collection as v4 batch 5
  (`Blueprint/latency/CANDIDATE-PROBLEMS.md` section I). `oom_kill` is collected too, as a new setting of the
  existing `svc_mem_cap` mechanism in the controlled programs, not as a new family.
- **An upper bound, not a result:** "174 of 207 with the nine new families". It counts records by label. Whether
  a blueprint for a family diagnoses those incidents is not tested by anything here.
- **Not supported:** any statement about the partner's product in the field. 465 of 620 problems are build and CI
  infrastructure; 32 are product software on a device.
- **Not measured:** the column "reader judged a kernel trace would show the cause". No ticket has a trace. Three
  registered families have no or few "yes" judgements (`short_timeout` 0 of 13, `stale_lock` 0 of 7,
  `crash_signal` 3 of 15). They are registered because we predict a signal (see the fault catalog entry), and each
  is dropped if the first labelled run shows no clear difference between fault and baseline.

## Groups not registered, and why

| Group | Records | Reason |
|---|---|---|
| The virtual machine's host | 14 | The cause is outside the traced machine (argued, not measured) |
| Reboot, boot-time or hardware fault | 6 | Not a software fault we can switch on and off in a run |
| Network file system: stale handle, late visibility, truncated file | 4 | Three different mechanisms with 1 to 2 records each |
| Another kernel limit (no memory to start a process, argument list too long, entropy) | 3 | One record each; the same error-return pattern as families we have |
| Application-level race or worker crash | 3 | No operating-system mechanism in common |
| Many clients retry at the same moment | 2 | Too few records; close to `retry_storm` but not the same |
| A loop writes without end and fills a disk | 1 | One record; it ends as `disk_full` |

## Limits and open review points

1. **The pilot of the task contract was not done.** The plan asks the owner to label 50 tickets by hand and to
   report agreement with the model before the full run. Without it the 1,784 "not a problem" decisions and the
   207 / 413 split have no measured accuracy.
2. **Labels from one model reading.** The readers listed about 40 doubtful choices; these were not re-labelled.
   94 of 620 records were rated "poor" (vague or no cause).
3. **The keyword filter.** Its misses are estimated from 300 random dropped tickets (last lines of the counts): 15
   problems of any kind, 2 of them operating-system-level. The intervals are wide. The 620 records mix 605 from
   kept tickets with these 15 unweighted.
4. **Ticket selection.** One ticket file, mostly one infrastructure project.
5. **Data rule.** The plan says only a cleaned table leaves the cluster after the owner has read it. In practice
   the owner allowed the assistant, and then reader agents, to read the generic records; the readers found
   possibly identifying items in 72 of them. This departure needs a recorded owner decision (see QUESTIONS.md).
6. **Result files** are in `research-docs/docs/` (the engine's place for documents), not in `Blueprint/eval/t0_0/`.
