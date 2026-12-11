# T0.0: what the partner's tickets contain (first reading, 10-12-2026)

Status: **a first reading by hand, not the scripted coverage table the task asks for.** Counts marked "about"
are from reading; exact counts come later from one script. Source: 384 shareable records (generic rewrites made by
a local model; the tickets themselves stay on Trillium). 236 more records are still blocked by the leak check and
were not read. Run details: `research-docs/RUNLOG.md`.

## The numbers

| Step | Count |
|---|---|
| Tickets in the file | 14,124 |
| Kept by the keyword filter | 2,105 |
| Mined (kept + 300 random dropped ones) | 2,405 |
| Not a performance or reliability problem | 1,784 |
| Problem records | 620 (384 shareable, 236 blocked) |

Where the 620 problems happened (model's label): build and CI infrastructure 465, internal tools 98, **product
software on a device 32**, lab or test system 25. Kernel-trace visible according to the model: 125.

Two limits:
- **This ticket set is about build infrastructure, not about the product.** Problems of line cards in the field
  are rare here (32 of 620, and most of those are upgrade or logic defects).
- **The keyword filter misses about half of the problems.** 15 of 300 random dropped tickets were problems (5%),
  which is about 600 more in the 12,019 dropped tickets.

## Problems that match blueprints we already have

Real incidents behind existing families. Useful as evidence that the library covers problems that happen.

| Our family | What the tickets show | Tickets (about) |
|---|---|---|
| `disk_full` | writes fail with "No space left on device" on local and network volumes; cause is almost always kept artifacts and logs | 25 |
| `mem_cap`, `anomaly_mem` | too many parallel compile or link jobs; the kernel's OOM killer ends a compiler or linker (peak 43 GiB on a 32 GB machine; 97.9% memory used) | 8 |
| `noisy_neighbor` | more build threads than CPUs ("overloaded 4 times"); 13 virtual machines on 8 CPU threads, load 23 | 6 |
| `code_spin_loop`, `cpu_starvation` | on a device: a routing task hogs the CPU during an upgrade and a watchdog fires; a periodic integrity check burns CPU and devices near their limit reboot | 3 (product) |
| `lock_contention` | a coverage tool's shared-memory locks slow a 32-thread build; 16 threads are faster | 1 |
| `dns_delay`, `wrong_dns` | name lookups fail or take 10 s; clients without a cache or retry abort | 6 |
| `svc_net`, `packet_drop` | a faulty network card gives ping times of 1 to 4 s and TLS handshake timeouts | 4 |
| `mtu_blackhole` | switches set to 1,500 bytes on a 9,216-byte network: connections reset on large transfers | 1 |
| `net_bandwidth`, `code_rate_limit` | a server limits throughput: uploads take 120 to 150 s and are rejected; a job queue is full | 5 |
| `retry_storm` | 10 retries with short waits overload the server they retry against | 3 |
| `code_n_plus_one`, `slow_query` | 219 queries and one directory lookup per item: 64 s per request; missing or unusable indexes | 8 |
| `db_table_lock`, `db_deadlock` | lock timeouts and one deadlock in a relational database | 5 |
| `slow_client`, `conn_pool_exhaustion` | slow requests occupy every worker; other clients time out | 3 |
| `queue_backlog` | 2,000 to 5,600 queued jobs | 3 |
| `crash_loop` | a device reboots in a loop because a script is missing; a card reboots in a loop during an upgrade | 3 |
| `syscall_stall` | `open` of a named pipe with no writer blocks for ever; a parent waits for a child that never exits | 4 |
| `gc_pause` | garbage collection takes all CPU and starves a web service | 1 |

## Problems we have no blueprint for

Ranked by ticket support and by how well a kernel trace should show them. Each still has to be reproduced on
our testbed; "signal" is a prediction.

| # | Candidate | What the tickets describe | Tickets (about) | Predicted kernel signal |
|---|---|---|---|---|
| N1 | Slow network file system | very many small file operations over NFS, each waiting one round trip: 134,000 hard links in 41 min (1 s after the fix); a backup on the file server makes every `stat`/`unlink` take 10 to 20 ms; low CPU time, long wall time | 8 | file system calls each long; the thread asleep in the call, not on CPU; network traffic to one server per call |
| N2 | Blocked for ever on a silent peer | a client waits in `read` or `poll` on a TCP connection whose other side stopped sending but did not close it; no timeout, no keep-alive; hangs of hours (one kernel stack shows `tcp_recvmsg` -> `sk_wait_data`) | 6 | one thread asleep in `recvfrom`/`read`/`poll` for the whole trace; no packets arrive on that connection; no retransmissions |
| N3 | Killed by an unknown sender | jobs end with SIGTERM or SIGKILL (exit codes 143, 137); no OOM message; the engineers could not find who sent the signal | 5 | `signal_generate` names the sending process; no `oom_*` event. A trace answers the engineers' open question |
| N4 | Timeout too short | fixed limits of 1 s, 30 s, 1 min kill operations that normally need longer; a proxy timeout shorter than its worker's | 7 | the client closes or resets at one constant time; the server finishes work nobody reads. **Supports synthetic candidate E2** |
| N5 | Orphaned processes after a timeout | a job is killed but its children keep running and use CPU and memory; later jobs fail to start (load 12, a JVM cannot reserve its heap) | 3 | processes whose parent exited, re-parented to pid 1, still on CPU; new processes fail in `mmap` or `clone` |
| N6 | Kernel object leak (System V semaphores) | killed processes leave semaphore sets behind; `semget` then fails with "No space left on device" although disk and memory are free | 2 | `semget` returning -28 (ENOSPC); the same error-return pattern as `pid_limit` and `port_exhaustion` |
| N7 | Overhead on every system call | an audit service or a library that intercepts file calls makes each file operation slower (a `find -delete` takes 25 min) | 3 | every file call a little longer, on CPU inside the kernel. **A realistic way to inject synthetic candidate H1** |
| N8 | Retries at the same moment | after a restart all clients retry on the same fixed timer and overload the server again; fixed by adding random waits | 3 | bursts of connects at a fixed period from many clients. **Close to synthetic candidate E4** |
| N9 | Stale network file handle | after maintenance on the file server, `read` fails with errno 116 (ESTALE) on files that open fine | 2 | `read` returning -116 |
| N10 | Runaway writer | a parser loop appends the same lines for ever; a log reaches 2.4 TB in 13 hours | 1 | one process writing at a constant high rate to one file; nothing else changes until the disk is full |
| N11 | CPU taken by the hypervisor | a virtual machine loses up to 9.8% of its CPU to "steal"; builds take twice as long | 2 | hard: steal time is not an event in the guest's trace |

## What this says about the 15 synthetic candidates of T0.1

| Synthetic candidate | Ticket support |
|---|---|
| E2 wrong timeout | **Yes**, 7 tickets (N4), plus timeouts that are too long (N2) |
| H1 kernel hot path | **Yes** as audit overhead, 3 tickets (N7) |
| E4 cache stampede | Partly: synchronized retries, 3 tickets (N8) |
| B1 slow memory leak | Yes, 2 tickets (a build server's Java heap fills slowly) |
| C6 blocking log writes | Partly: logs written to a slow network volume |
| A5, A6, A7, B6, B7, C8, D7, E9, E14, H5 | None seen in this ticket set |

## Leak check: gaps found and closed (10-12-2026)

Reading the first shareable file showed items the automatic check had missed. New rules were added for each kind:
hardware part numbers, two-part release numbers, internal file names, long command-line options, plural
acronyms, build target names, host names, container image names and product numbers. Public technical names seen
in real records (exception classes, file-open flags, kernel and library functions, options of common tools) were
added to the allowed list so they are kept.

A mechanical clean-up (`mine_tickets.py --sanitize`, no model) then replaced every flagged item by a generic word
("a version", "a path", "an internal name") in both output files, and nine copied sentences were rewritten by hand.

| | Before | After |
|---|---|---|
| Shareable records | 384 (some with missed items) | **620** |
| Blocked records | 236 | 0 |

Cost of the clean-up: 161 of 4,262 list items (4%) were dropped because they were copied text; 14 records carry six
or more generic replacements and read less well. No record lost all its operating-system evidence.

Limit: the check finds names by their shape and by lists. An internal name written as an ordinary lower-case word
can still pass; a few such words were found by hand and removed. The file stays git-ignored and is not published.
