# T0.0: final problem list from the partner's tickets (11-12-2026)

All 620 problem records were read in full by eight reader agents (about 78 records each) and labelled against one
brief: one of our 79 existing problems, a new candidate family, or "not an operating-system problem". The labels
were merged and counted by `Blueprint/ticket-mining/coverage.py`. Label files and records stay git-ignored.
Method limits are at the end.

## Correction, 11-12-2026 (after the list below was written)

Before registering the families, each was checked against the mechanisms we already have. **"Blocked on a silent
network peer" (13 records) is our existing `dependency_outage`** (one service frozen, its callers block), so it is
counted there now. The new family 1 is narrower: a thread stuck for ever on a pipe, a terminal or a child (9
records). With that, the existing library covers **95 of the 207** operating-system-level problems (46%), and the
ten new families registered for collection (`Blueprint/latency/CANDIDATE-PROBLEMS.md` section I) would raise it to
**181 of 207 (87%)**. The table "what to build next" below still shows the first grouping; the exact counts further
down are regenerated and current.

## Result in three numbers

- **620** real problems. **207 (33%)** have a cause at operating-system level; **413 (67%)** do not (wrong build
  logic, wrong settings, an outside service down, no cause given).
- Of the 207, our existing library covers **82 (40%)**, in 24 families.
- The other **125** fall into 15 new candidate families.

## The problem list: what to build next

Ranked by ticket count and by how well a kernel trace should show the cause. "Yes" in the last column means
kernel-visible in most of its records.

| # | New family | Tickets | Kernel trace | What the tickets describe | Proposal |
|---|---|---|---|---|---|
| 1 | **Blocked for ever in one system call** | 22 | yes | a thread sleeps for hours in `read`, `recv`, `poll`, `open` or `wait`: the network peer went silent, a named pipe or terminal has no writer, a child never exits; no timeout | **Build.** One family, three settings (socket, pipe, child) |
| 2 | **Killed by the OOM killer** | 11 | yes | too many parallel compile or link jobs; the kernel kills one | **Build**, or extend the memory-limit family |
| 3 | **Network file system** | 11 | yes | very many small file operations, each waiting a round trip; stale handles; files visible late | **Build.** Needs an NFS server on the testbed |
| 4 | **Killed by an unknown sender** | 8 | yes | SIGTERM or SIGKILL arrives; nobody knows from where | **Build.** Cheap, and only a kernel trace names the sender |
| 5 | **Timeout too short** | 13 | partly | limits of 1 s to 1 min cut operations that normally need longer | **Build.** This is synthetic candidate E2 |
| 6 | **Crash by signal** | 15 | partly | SIGSEGV, SIGBUS, SIGABRT from bad memory, an assertion, a wrong library | **Build small**, next to `crash_loop` |
| 7 | **Leftover lock** | 7 | partly | a lock file from a dead process blocks later work | Build if cheap: retries on "file exists" |
| 8 | **Orphaned processes** | 5 | yes | children outlive a killed job and use CPU and memory | **Build small** |
| 9 | **A system call fails on a kernel limit** | 4 | yes | no memory to start a process, argument list too long, semaphore limit, entropy | Extend the error-return tool (as for `pid_limit`) |
| 10 | **Overhead on every file call** | 3 | yes | an audit service slows each operation | **Build.** A realistic form of synthetic candidate H1 |
| - | The virtual machine's host | 14 | no | CPU steal, emulated devices, resets, migration | Skip: not visible from inside the guest |
| - | Reboot, boot or hardware fault | 6 | no | | Skip |
| - | Synchronized retries, runaway writer, application races | 6 | partly | | Skip: too few, or covered by `retry_storm` and `disk_full` |

With families 1 to 10 the library would cover **181 of the 207** operating-system-level problems (87%), up from 82.

## Exact counts

Records: 620. Operating-system-level: 207 (33%) = existing families 95 + new candidates 112. Not operating-system-level: 413 (67%).

### Existing families (25 families, 95 records)

| Family | Records | Kernel trace shows the cause: yes | partly | no |
|---|---|---|---|---|
| `disk_full` | 30 | 11 | 19 | 0 |
| `dependency_outage` | 13 | 6 | 7 | 0 |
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

### New candidate families (112 records)

| Family | Records | Kernel trace shows the cause: yes | partly | no |
|---|---|---|---|---|
| Process crashes with SIGSEGV, SIGBUS or SIGABRT | 15 | 3 | 12 | 0 |
| The virtual machine's host: CPU steal, emulated devices, resets, migration | 14 | 0 | 9 | 5 |
| A configured timeout is shorter than the operation normally needs | 13 | 0 | 10 | 3 |
| Network file system: slow per-operation round trips, stale handles, late visibility | 11 | 6 | 5 | 0 |
| The kernel's OOM killer ends a process (too much in parallel, too little memory) | 11 | 9 | 2 | 0 |
| Stuck for ever in one system call on a local object (pipe or terminal with no writer, child that never exits) | 9 | 6 | 3 | 0 |
| Killed by SIGTERM or SIGKILL from an unknown sender | 8 | 8 | 0 | 0 |
| A leftover lock file or lock blocks later operations | 7 | 0 | 7 | 0 |
| Reboot, boot-time or hardware fault | 6 | 0 | 4 | 2 |
| Children outlive their parent or a job timeout and keep using resources | 5 | 3 | 2 | 0 |
| A system call fails on a kernel limit (ENOMEM on spawn, E2BIG, semaphore limit, entropy) | 4 | 3 | 1 | 0 |
| Application-level race or worker crash | 3 | 0 | 3 | 0 |
| An audit service or interception library slows every file call | 3 | 2 | 1 | 0 |
| Many clients retry at the same moment | 2 | 1 | 1 | 0 |
| A loop writes without end and fills a disk | 1 | 1 | 0 | 0 |

### Not operating-system-level (413 records)

| Family | Records | Kernel trace shows the cause: yes | partly | no |
|---|---|---|---|---|
| Wrong script or tool logic | 159 | 0 | 15 | 144 |
| Wrong setting, permission, credential | 98 | 0 | 21 | 77 |
| Slow algorithm or unneeded work | 46 | 0 | 15 | 31 |
| Another service down or slow | 44 | 0 | 19 | 25 |
| No cause given | 43 | 0 | 17 | 26 |
| Too few machines for the work | 23 | 0 | 5 | 18 |

## What this means for the 15 synthetic candidates of T0.1

Supported by tickets: E2 wrong timeout (13 records), H1 kernel hot path as audit overhead (3), B1 slow memory leak
(seen inside the OOM and heap records), E4 partly (synchronized retries, 2). No ticket support: A5, A6, A7, B6, B7,
C6, C8, D7, E9, E14, H5. Replacing the unsupported ones by families 1 to 10 is decision Q-018 (a change to the
locked plan).

## Limits

- **The ticket set is about build and CI infrastructure.** 32 of 620 problems are product software on a device.
- **Labels come from one reading by a language model**, not from two human raters. Each reader listed its doubtful
  choices (about 40 records); they were not re-labelled. Counts of small families can move by one or two.
- **"Existing family" is a strict match of mechanism.** A looser hand reading on 10-12 found more matches.
- **The keyword filter drops about half of all problems** (15 of 300 sampled dropped tickets were problems).
- **The records are not fully anonymous.** The readers reported 72 of 620 records (12%) that may still hold an
  identifying item (release and build numbers, internal tool or component names, site names, exact dates). The
  automatic check cannot find these. The record file must not be published.
