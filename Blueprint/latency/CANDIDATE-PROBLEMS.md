# Candidate problems for the next collection (towards about 100)

**Updated 12-12-2026**, from `dataset/catalog/` (1291 runs, 88 problems; includes v4 batches 3, 4 and 5). The row
notes inside tables A to H below were last edited on 08-12: for the 10 candidates of batches 3 and 4, this status
table and the section "Collected in v4" are the current state. Status of every candidate, in one place:

| status | count | which |
|---|---|---|
| collected in v3 | 32 | A1, A2, A3, A4, A8, C1, D1, D3, D4, D5, D6, D8, D9, D11, E5, E6, E11, F1, F2, F3, F4, F5, F6, F7, F8, G1, G2, G3, G5, H2, H3, and `slow_client` (new, in place of E3) |
| collected in v4 only (controlled test programs) | 18 | B2, B4, B5, C2, C3, C4, C5, C7, D2, D10, E1, E7, E8, E10, E12, G6, H4, H6 (see "Collected in v4") |
| parked | 5 | D7, B1, B6, E2, H5 (reasons in "Parked") |
| removed (cancelled) | 6 | B3, B8, D12, E3, E13, G4 (reasons in "Removed") |
| left, not started (no data) | 10 | A5, A6, A7, B7, C6, C8, E4, E9, E14, H1 (see "Left") |
| from the partner's tickets, collected in v4 batch 5 | 10 | I1 to I10 (section I; 212 runs, all valid; `stuck_call` setting `tty` not built, see the fault catalog's 2026-12-12 amendment) |
| from a web search, not started (no data) | 9 | J1 to J9 (section J), plan task T0.8 |

So 60 candidates have data and 30 do not (10 left, 5 parked, 9 from the web search, 6 removed; E3 is counted as
removed and its replacement `slow_client` as collected). **The 10 left, the 5 parked and J1-J9 are the collection list
of plan task T0.8** (`research-docs/PLAN.md`, version 4); the ticket problems were task T0.1.

The 32 collected families have 5 aggressive runs each (Sock Shop, on Trillium) and three of
them also 3 subtle runs. Rows in the tables are marked with their status.

Written 17-11-2026. **Everything in the tables below is a prediction, not a measurement.**
Nothing here has been injected or traced. The "expected signal" and "best modality" columns
are guesses to be checked on data before any blueprint is written.

## Where we are

- 28 fault families in v2 (304 runs). 27 have a tool-level blueprint; `code_lock_across_io`
  has no kernel signal at the collected load.
- 3 more problems come from the partner traces (`cpu_starvation`, `syscall_stall`,
  `irq_imbalance`).
- Counted by mechanism it is about 25: `queue_backlog` equals `dependency_outage` in the
  trace, `anomaly_cpu` is close to `noisy_neighbor`, `code_serial_awaits` reads as
  `event_loop_block`.

## Rules for new families (lessons from the v2 blueprints)

1. **One family, one mechanism.** If two recipes leave the same trace, they are one problem.
   The "nearest existing family" column is there to catch this before collecting.
2. **Inject inside a real service when possible.** A helper `python3` or `stress-ng`
   container gives the fault a name and a new container to find. Blueprint 11 then fired on
   the helper of another family.
3. **Collect a subtle setting for every family**, not only the aggressive one.
4. **Make the baseline steady.** Start the load, let it settle, then open the baseline window
   (campaign issue 20). Blueprint 23 could not use the current baselines.
5. **Check that the target is on the request path** before each run (as done for `svc_net`).
6. **Record the full shared kernel profile on every run** (`dataset/preparation/microservice-lttng-data-collection-scripts/kernel_profile.sh`, v5 since 08-12-2026), even events the family does not need, and verify what the trace recorded with `check_profile.py` (the `mm_vmscan_*` lesson). A new group goes into that one file, never into one collector. The last column of each table was written before v5: reclaim, writeback, timers, page faults and signals are now in the profile.
7. **Add the family to `dataset/preparation/fault_catalog.md` through its section 7 amendment log** before
   collecting, with the predicted modality, so the prediction is on record.

Column "best": K = kernel trace, L = logs, M = metrics, T = distributed traces (spans).

## A. CPU and scheduler (8)

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| A1 | cpuset too small **(collected: `svc_cpuset`, blueprint 26)** | `docker update --cpuset-cpus` to 1 core on a busy service | service runs on one CPU only while others idle; run-queue waits | K | `svc_cpu_cap` (quota, has a period; this has none) | - |
| A2 | low CPU weight **(collected: `cpu_weight`, blueprint 33; also 3 subtle runs)** | `--cpu-shares 2` on one service plus a busy neighbour | waits only when the neighbour runs; no fixed period | K | `noisy_neighbor` | - |
| A3 | context-switch storm **(collected: `code_ctxswitch_storm`)** | thread pool of 2,000 in one service | very high `sched_switch` rate for one pid, short runs | K | `lock_contention` | - |
| A4 | spin loop **(collected: `code_spin_loop`, blueprint 36)** | a busy-wait in a handler (code flag) | one thread 100% on CPU with no system calls, requests still served | K | `event_loop_block` (there requests stop) | - |
| A5 | interrupt storm | flood one NIC queue with small packets from outside the stack | `irq_handler_entry` rate, softirq time on one CPU | K | `irq_imbalance` | irq events on the VM |
| A6 | timer jitter | a periodic thread plus CPU pressure on its core | wake-up latency of one periodic thread grows | K | `cpu_starvation` | - |
| A7 | CPU frequency drop | cap `scaling_max_freq` on the host | `power_cpu_frequency` falls; same work takes longer on CPU | K, M | `anomaly_cpu` | power events (now in the profile) |
| A8 | real-time thread hog **(collected: `rt_hog`, blueprint 39)** | one `SCHED_FIFO` thread that never sleeps | one CPU never schedules normal threads | K | `cpu_starvation` | - |

## B. Memory (6)

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| B1 | slow memory leak (parked as `memory_leak`) | leak 1 MB/s in a Go or Java service for 10 minutes | steady `brk`/`mmap` growth below today's 0.5 MB/s bar | M, K | `code_unbounded_cache` (14 MB/s) | long runs |
| B2 | swap thrash | lower `memory.high` on a JVM with swap on | swap-in faults, D-state on swap device | K | `svc_mem_cap` | swap + `mm_vmscan_*` |
| B4 | garbage-collection pauses **(collected in v4: `gc_pause`, blueprint 62)** | small `-Xmx` on a JVM service | all application threads stopped together for 100 ms+, GC threads busy | K, L | `dependency_outage` (freeze) | - |
| B5 | page cache stolen by a neighbour | a container reading a huge file repeatedly | others' file reads go to disk again | K | `anomaly_disk` | - |
| B6 | cold start (parked as `cold_start`) | restart one service under load | exec, burst of page faults and file reads, JIT threads busy | K, T | `svc_mem_cap` restart | page-fault events |
| B7 | kernel slab growth | create millions of files or sockets | host reclaim with small process memory | K, M | `anomaly_mem` | `mm_vmscan_*` |

## C. Disk and filesystem (6)

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| C1 | disk full **(collected: `disk_full`, blueprint 27)** | fill the volume of one database | `write` returns -28 (ENOSPC) | L, K | `fd_exhaustion` (error-return pattern) | - |
| C3 | `fsync` storm **(collected in v4: `fsync_storm`, blueprint 57)** | a service that syncs after every write | very many `fsync` calls, journal thread in D-state | K | `anomaly_disk` | fsync syscalls |
| C5 | slow device | `dm-delay` under one database volume | block latency up for everyone on the device, few requests | K | `anomaly_disk` | - |
| C6 | blocking log writes | synchronous logging to a slow volume | request threads in D-state inside `write` to a log file | K, T | `slow_db` | - |
| C7 | writeback throttle | a writer over the dirty limit | writer sleeps in `balance_dirty_pages` | K | `anomaly_disk` | `writeback_*` |
| C8 | read errors | `dm-flakey` returning I/O errors | block completions with `error != 0` | L, K | `error_storm` | - |

## D. Network (11)

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| D1 | ephemeral port exhaustion **(collected: `port_exhaustion`, blueprint 28)** | shrink `ip_local_port_range` in one netns | `connect` returns -99 (EADDRNOTAVAIL) | K, L | `fd_exhaustion` | - |
| D2 | listen queue overflow **(collected in v4: `listen_overflow`, blueprint 59)** | `somaxconn` 1 on a busy service | SYN retransmits to one port, slow accepts | K | `svc_net` (loss) | - |
| D3 | slow reader (zero window) **(collected: `slow_reader`)** | a client that reads slowly | zero-window advertisements, sender blocked in `sendmsg` | K | `nagle_delayed_ack` | - |
| D4 | bandwidth cap **(collected: `net_bandwidth`)** | `tc tbf` on one container | steady low throughput, queue drops at one device | K, M | `svc_net` | - |
| D5 | MTU blackhole **(collected: `mtu_blackhole`, blueprint 40)** | lower MTU on a path and drop ICMP | small packets pass, large ones retransmit forever | K | `svc_net` | - |
| D6 | connection churn **(collected: `code_conn_churn`)** | disable keep-alive in one client | one SYN per request, many short connections | K, T | `error_storm` (opens then resets) | - |
| D7 | conntrack table full **(PARKED: calibrated, a host-wide outage; see "Parked")** | tiny `nf_conntrack_max` | new connections dropped, old ones fine | K, L | `conn_pool_exhaustion` | - |
| D8 | pure latency **(collected: `net_latency`)** | `netem delay` on one service | no loss, every exchange slower by one constant | T, K | `anomaly_net`, `nagle_delayed_ack` | - |
| D9 | packet reordering **(collected: `net_reorder`)** | `netem reorder` | duplicate ACKs without loss | K | `svc_net` | - |
| D10 | wrong DNS answer **(PARKED: front-end crash loop; see "Parked")** | resolver returns a dead address | connects to an address nothing answers on | L, T | `dependency_outage` | - |
| D11 | DNS slow on a glibc or JVM resolver **(collected: `dns_delay_jvm`)** | delay the resolver for a Java service | lookups slow in a resolver `dns_retry.py` cannot see today | K | `dns_delay` (musl only) | - |

## E. Dependency and application behaviour (12)

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| E1 | retry storm **(collected in v4: `retry_storm`, blueprint 61)** | short timeout plus retries against a slow service | calls per request up AND answers slower | T, K | `code_n_plus_one` (answers not slower) | - |
| E2 | wrong timeout (parked) | timeout far too long or too short in one client | waits end at one constant; or resets by the client | T, L | `nagle_delayed_ack` | - |
| E4 | cache stampede | flush a cache under load | sudden burst of identical calls to the store | T, K | `code_n_plus_one` | a cache in the app |
| E5 | slow query **(collected: `slow_query`)** | drop an index | one statement type slow, database CPU up | T, M | `slow_db` (proxy delay, DB idle) | - |
| E6 | row lock wait **(collected as a TABLE lock: `db_table_lock`, blueprint 30; a row lock does nothing to a service that only reads)** | a long transaction holding a row lock | database threads sleep, queries hang then finish together | K, L | `lock_contention` | - |
| E7 | database deadlock **(collected in v4: `db_deadlock`, blueprint 63; still not possible on Sock Shop: no service writes to MySQL)** | two transactions in opposite order | one is aborted with an error; no hang | L | `deadlock` (threads hang forever) | - |
| E8 | slow consumer **(collected in v4: `slow_consumer`, blueprint 64; on Sock Shop it still needs a queue-master code change)** | consumer sleeps per message | queue grows, consumer alive and slow | M, K | `queue_backlog` (consumer frozen) | - |
| E9 | poison message | one message that always fails | same message redelivered in a loop | L | `error_storm` | - |
| E10 | crash loop **(collected in v4: `crash_loop`, blueprint 60)** | service exits on start | exec and exit of one name, port refused in between | L, K | `fd_exhaustion` restarts | - |
| E11 | rate limiting **(collected: `code_rate_limit`)** | limit one upstream to N requests/s | fast error answers above N, nothing slow | L, T | `error_storm` | - |
| E12 | bad configuration | wrong address for one dependency after a restart | connects refused or to nowhere from the first request | L | `dependency_outage` | - |
| E14 | wrong results | handler returns wrong data, same speed | none expected | T, L | none | a correctness check in the load generator |

## F. Code defects inside a service (8)

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| F1 | lock across I/O at real load **(collected: `code_lock_contended`, blueprint 25)** | rerun `code_lock_across_io` at 4-8 times the load | calls to the dependency stop overlapping | K, T | `lock_contention` | higher load |
| F2 | thread leak **(collected: `code_thread_leak`, blueprint 35)** | a thread per request that never ends | thread count of one pid only grows | K, M | `dependency_outage` pile-up (blueprint 24 note) | - |
| F3 | slow descriptor leak **(collected: `code_fd_leak`)** | never close one file or socket per N requests | highest fd climbs for minutes, then EMFILE | K, M | `fd_exhaustion` (step) | long runs |
| F4 | regex backtracking **(collected: `code_regex_backtrack`, blueprint 38)** | a bad pattern on user input | one thread on CPU for seconds on some requests only | K, T | `event_loop_block` | - |
| F5 | large payloads **(collected: `code_large_payload`, blueprint 37)** | return the whole table | bytes per answer up, calls unchanged | K, T | `data_exfiltration` | - |
| F6 | chatty calls **(collected: `code_chatty_calls`)** | N small calls where one would do, between services | calls per request up between two services | T, K | `code_n_plus_one` | - |
| F7 | unbounded queue **(collected: `code_unbounded_queue`)** | producer faster than an in-process worker | memory grows, latency grows with it | M, K | `code_unbounded_cache` | - |
| F8 | blocking call in async code **(collected: `code_blocking_wait`)** | a sync file read in a Node or async Java handler | event thread in D-state or long syscall, requests stall | K | `event_loop_block` (on CPU) | - |

## G. Security (5)

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| G1 | port scan **(collected: `port_scan`, blueprint 34)** | one container connects to every port of every peer | many refused connects from one source to many ports | K | `resource_abuse` | - |
| G2 | login brute force **(collected: `login_bruteforce`, blueprint 41)** | repeated failing logins at one endpoint | steady stream of fast error answers from one client | L, T | `error_storm` | - |
| G3 | unexpected program start **(collected: `unexpected_exec`, blueprint 42)** | a service spawns a shell | `exec` of a program never seen in that container | K | `fork_storm` (rate; here once) | - |
| G5 | SYN flood **(collected: `syn_flood`)** | half-open connections from outside | SYNs with no third packet, listen queue full | K | D2 | - |
| G6 | unusual file access | read many files outside the service's normal set | `openat` on paths never seen before | K | `data_exfiltration` | `openat` with file names |

## H. Kernel and host (6)

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| H1 | kernel hot path | a table the kernel scans per event (large route or rule table) | one syscall long ON CPU inside the kernel | K | `syscall_stall` | function durations (kprobe or function_graph) |
| H2 | process limit reached **(collected: `pid_limit`, blueprint 29)** | `pids.max` on one container | `clone` returns -11 (EAGAIN) | K, L | `fd_exhaustion` | - |
| H3 | zombie build-up **(collected: `code_zombie_procs`)** | a parent that never waits for children | exits with no reaping, process table grows | K | `fork_storm` | - |
| H4 | uninterruptible I/O stall **(collected in v4: `io_stall`, blueprint 58; on Sock Shop it stays parked with `io_cap`)** | freeze the block device briefly | long D-state for all writers, no completions | K | `anomaly_disk` | - |
| H5 | clock step (parked as `clock_skew`) | step the clock on one container's host view | timers fire early or late; span times inconsistent | T | none | risky: can corrupt run timestamps |
| H6 | compound fault (parked) | two existing recipes at once | both signatures present | all | each of its parts | a wrapper that runs two recipes |

## I. From the partner's tickets (10, added 11-12-2026)

Problems found by mining the partner's engineering tickets (plan task T0.0; counts and method in
`research-docs/docs/t0_0-problem-list.md`). "Tickets" is how many of the 620 mined problem records one model reading labelled with this
mechanism (counts from `Blueprint/ticket-mining/coverage.py`). Everything in the two "expected" columns
is a prediction. All ten are planned for the controlled test programs (v4), as batch 5.

I2 (`oom_kill`) is not a new family: by rule 1 it is the `svc_mem_cap` mechanism (a process ended by the OOM
killer), collected here as a new setting in the controlled programs. So this section adds nine families.

One ticket group is NOT here on purpose: a thread blocked for ever on a network peer that stopped answering (13
tickets). By rule 1 that is `dependency_outage`, which we have.

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Tickets | Needs |
|---|---|---|---|---|---|---|---|
| I1 | stuck for ever in one system call on a local object (`stuck_call`) | the worker opens a named pipe with no writer (setting `fifo`), reads a terminal that never answers (`tty`), or waits for a child that sleeps for ever (`child`) | one thread asleep inside `openat`, `read` or `wait4` for the whole fault window; no CPU use, no lock, no network; served work falls to 0 | K | `dependency_outage` (there the thread waits on a network peer), `deadlock` (a futex) | 9 | - |
| I2 | the kernel's OOM killer ends a worker because too many run in parallel (`oom_kill`) | a supervisor starts 8 workers that each keep 100 MB; with the fault it starts 24 in a cgroup limited to 1.5 GB (no swap) | `oom_*` and `mark_victim` events naming a worker; SIGKILL from the kernel; memcg reclaim just before; the supervisor starts a new worker | K, L | `svc_mem_cap` (one service under a limit set too low, killed in a loop), `mem_cap` (cache pushed out, nobody killed) | 11 | - |
| I3 | many small file operations on a network file system, each waiting one round trip (`slow_network_fs`) | the worker makes, stats and removes 50 small files a second on an NFS mount served from a second network namespace; with the fault a 10 ms delay is added on that link | `openat`, `newfstatat`, `unlinkat` each 20 ms or longer with the thread asleep inside them; one request and one answer on TCP port 2049 per call; little CPU | K | `slow_device` (a block device, block events), `net_latency` (application sockets) | 7 | an NFS server and client on the VM |
| I4 | a process is killed by a signal that another process sends (`signal_kill`) | an outside script sends SIGKILL to the worker every 5 s; the supervisor starts a new one | `signal_generate` with signal 9, the worker as target and the outside script as sender; no `oom_*` event; exit without a fault | K | `crash_loop` (the worker exits by itself), `oom_kill` (the kernel is the sender) | 8 | - |
| I5 | a client timeout shorter than the server's normal answer time, no retries (`short_timeout`) | the server needs 10 ms per request and the client waits 50 ms; with the fault the client waits 5 ms and gives up | the client closes each connection at a constant 5 ms; the server finishes and writes to a closed connection (reset, EPIPE); calls per request stay 1 | T, K | `retry_storm` (calls per request rise) | 13 | - |
| I6 | a worker crashes on a fault signal again and again (`crash_signal`) | with the fault the worker aborts (SIGABRT) or touches a bad address (SIGSEGV) 2 s after it starts; the supervisor restarts it | `signal_generate` of signal 6 or 11 sent by the kernel or the thread to itself, a page fault at a bad address before SIGSEGV; exit by signal; exec of a new worker | L, K | `crash_loop` (clean exit code), `signal_kill` (another process sends it) | 15 | - |
| I7 | a lock file left by a dead process blocks every later job (`stale_lock`) | each job takes a lock file with create-exclusive; with the fault an outside script leaves that file in place and no process holds it | the worker's `openat` with O_EXCL returning -17 (EEXIST) at a fixed retry period; no process has the file open; served work 0 | K, L | `deadlock` and `lock_contention` (a futex, a live holder) | 7 | - |
| I8 | children outlive their killed parent and keep using CPU (`orphan_procs`) | a job runner starts a job with 4 busy children every 10 s and ends it after 5 s; with the fault only the parent is killed, so the children stay | exit of the parent while its children live; the children re-parented and still on CPU; the count of such processes grows by 4 every 10 s | K, M | `noisy_neighbor` (one fixed hog), `code_zombie_procs` (dead and unreaped), `fork_storm` | 5 | - |
| I9 | leaked System V semaphores use up the kernel limit (`sem_leak`) | each job makes one semaphore set and removes it; with the fault it never removes it; the limit of sets is lowered to 200 | `semget` returning -28 (ENOSPC) once the limit is reached while disk and memory are free; no `semctl` remove calls before that | K, L | `fd_exhaustion`, `pid_limit`, `inode_full` (the same error-return pattern, other resources) | 1 | - |
| I10 | an audit rule makes every file system call slower (`audit_overhead`) | the worker does 400 file opens and stats a second; with the fault the audit daemon logs every file call of that user | each `openat` and `newfstatat` longer while ON the CPU in the kernel; the audit kernel thread busy; nothing sleeps longer | K | `fsync_storm`, `file_scan` (more calls, not slower calls) | 3 | the audit daemon on the VM |

## J. Kernel-level problems from a web search (9, added 12-12-2026)

Added to reach about 100 blueprints before the freeze (owner, 12-12-2026, Q-027). Each has public reports of real
impact (sources below). None is in A-I under another name: checked against rule 1 (a new mechanism, not a new
setting). Everything in the "expected" column is a prediction. All nine are planned for the controlled test programs
(v4). Before collecting, each one's kernel events are checked on the VM kernel; a family whose events are missing is
recorded as blocked, as `io_cap` was.

| # | Problem | How to inject | Expected kernel signal | Best | Nearest existing family | Needs |
|---|---|---|---|---|---|---|
| J1 | mmap lock contention (`mmap_lock`) | one thread maps and unmaps memory in a tight loop while the worker threads take page faults in the same process | worker threads wait on the process's memory-map lock in page faults; `mmap`/`munmap` rate high; served work falls | K | `lock_contention` (futex, user space) | `mmap_lock_*` tracepoints on the VM kernel, else `sched_switch` waits in page faults |
| J2 | allocator trim storm (`trim_storm`) | the worker frees and re-allocates a large buffer every request with the trim threshold set to 0 | thousands of `madvise(MADV_DONTNEED)` calls and page faults a second; system CPU high; TLB flushes | K | `code_unbounded_cache` (memory growth) | a C and Go setting; the others use their own allocators (may be C-only) |
| J3 | memory.high throttling (`mem_high`) | set `memory.high` just under the worker's working set, with `memory.max` far above | the worker sleeps in reclaim on every allocation; no OOM kill; memory flat at the limit; `memory.events` high counter climbs | K, M | `svc_mem_cap` (hard limit, OOM kills) | cgroup v2 (have) |
| J4 | direct reclaim stalls (`direct_reclaim`) | a neighbour fills host memory with anonymous pages so the worker's allocations must reclaim first | `mm_vmscan_direct_reclaim_begin/end` in the worker's threads, long gaps between them; kswapd busy | K | `page_cache_stolen` (file pages re-read from disk) | the vmscan tracepoints in the profile |
| J5 | accept thundering herd (`accept_herd`) | 32 worker processes wait on one listening socket in `epoll` without `EPOLLEXCLUSIVE` | every new connection wakes all 32 workers; 31 go back to sleep with nothing; wake-ups per connection about 32 instead of 1 | K | `listen_overflow` (queue full) | a server setting with many processes |
| J6 | inotify watch limit (`inotify_limit`) | the worker watches a growing set of files; `fs.inotify.max_user_watches` is lowered for the run | `inotify_add_watch` returns -28 (ENOSPC) while the disk is not full | K | `sem_leak`, `fd_exhaustion` (other limits) | none |
| J7 | UDP receive buffer drops (`udp_drops`) | a UDP receiver with a small `SO_RCVBUF` and a burst sender | packets dropped at the socket (`udp_fail_queue_rcv_skb`, `kfree_skb` with a receive-buffer reason); the receiver sees gaps, no errors | K | `packet_drop` (drops on the device, TCP retransmits) | a UDP path in the test program |
| J8 | tracer attached (`ptrace_attached`) | attach `strace -f` to the worker for the fault window | every system call of the worker stops twice (`ptrace` stops, signals to the tracer); one extra process wakes per call; latency up many times | K | `audit_overhead` (kernel audit, no stops) | none |
| J9 | file lock contention (`flock_contention`) | several worker processes take one `flock` around each request; the holder sleeps 5 ms inside it | workers asleep in `flock`/`fcntl` waiting for one holder; no futex waits | K | `lock_contention` (futex), `stale_lock` (no holder) | none |

Sources: J1 [LWN](https://lwn.net/Articles/1073071/), [mmap_lock tracepoints](https://tangled.org/tjh.dev/kernel/commit/2b5067a8143e34aa3fa57a20fb8a3c40d905f942);
J2 [glibc bug 17195](https://inbox.sourceware.org/glibc-bugs/bug-17195-131@http.sourceware.org%2Fbugzilla%2F/t);
J3 [LKML](https://lore.kernel.org/all/20200409105048.GA1040020@chrisdown.name/T/), [KEP-2570](https://www.kubernetes.dev/resources/keps/2570/);
J4 [Red Hat](https://access.redhat.com/node/7140393), [LKML](https://lkml.indiana.edu/2110.1/00610.html);
J5 [Cloudflare](https://blog.cloudflare.com/the-sad-state-of-linux-socket-balancing);
J6 [watchexec](https://watchexec.github.io/docs/inotify-limits.html), [cPanel](https://support.cpanel.net/hc/en-us/articles/4685816057239-Services-Fail-With-The-inotify-resources-exhausted-Error-Message);
J7 [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/network_troubleshooting_and_performance_tuning/tuning-udp-connections), [rsyslog](https://docs.rsyslog.com/doc/faq/imudp-packet-loss.html);
J8 [Brendan Gregg](https://www.brendangregg.com/blog/2014-05-12/strace-wow-much-syscall.html);
J9 [man7](https://www.man7.org/linux/man-pages/man2/fcntl_locking.2.html).

## Collected in v3 (Sock Shop)

| # | family | runs | tool, blueprint | note |
|---|---|---|---|---|
| F1 | `code_lock_contended` | 5 | `inside_wait.py` + `wait_cause.py`, 25 | needs a 5 ms database delay and extra load to show |
| A1 | `svc_cpuset` | 5 | `cpu_confine.py`, 26 | subtle (2 cores) had no effect, not collected |
| C1 | `disk_full` | 5 | `new_errors.py`, 27 | no metric signature; the tool needs a slice with a crash |
| D1 | `port_exhaustion` | 5 | `new_errors.py`, 28 | subtle (1,500 ports) had no effect, not collected |
| H2 | `pid_limit` | 5 | `new_errors.py`, 29 | subtle (8 tasks of headroom) had no effect |
| E6 | `db_table_lock` | 5 + 3 subtle | `inside_wait.py` + `wait_cause.py`, 30 | a table lock, not a row lock |
| (E3) | `slow_client` | 5 | `unanswered.py`, 31 | thread pool exhaustion without a restart |
| D4 | `net_bandwidth` | 5 + 3 subtle | `dev_delay.py`, 32 | |
| A2 | `cpu_weight` | 5 + 3 subtle | `cpu_starved.py`, 33 | its baseline is a busy host; kept for now, to look at again |
| G1 | `port_scan` | 5 | `scan_fanout.py`, 34 | no metric signature |
| A4 | `code_spin_loop` | 5 | `cpu_runs.py`, 36 | catalogue p95 3.4 -> 17.5 ms (spans), 0 errors |
| F5 | `code_large_payload` | 5 | `bytes_per_call.py`, 37 | catalogue sends about 7 times more bytes; answer times barely change |
| F4 | `code_regex_backtrack` | 5 | `cpu_runs.py`, 38 | front-end p95 about 0.09 -> 0.21 s, p50 barely moves |
| F2 | `code_thread_leak` | 5 | `thread_growth.py`, 35 | catalogue threads 16 -> about 300 in the fault, about 520 after (by design) |
| A8 | `rt_hog` | 5 | `rt_cpu.py`, 39 | last CPU idle 0.35-0.40 -> about 0.03; no service moves |
| D5 | `mtu_blackhole` | 5 | `big_resends.py`, 40 | every catalogue request fails (not only large answers); errors last through the recovery window |
| G2 | `login_bruteforce` | 5 | `log_errors.py`, 41 | user service 500/s 0 -> 12-17; the front-end has no 401 series |
| G3 | `unexpected_exec` | 5 | `new_programs.py`, 42 | no metric signature; shell rounds in the front-end |
| F3 | `code_fd_leak` | 5 | `fd_growth.py`, 47 | catalogue open files about 20 -> 290 in the fault; nothing slows; the files stay open after cleanup (by design) |
| H3 | `code_zombie_procs` | 5 | `unreaped.py`, 48 | no metric signature; about 3 zombies per second |
| F8 | `code_blocking_wait` | 5 | `busy_sleep.py`, 49 | front-end span p95 about 140 -> 190 ms, p50 50 -> 80 ms; the Prometheus p95 has little room (tops out near 0.24 s); run 5 was re-collected (noisy baseline) |
| F6 | `code_chatty_calls` | 5 | `call_fanout.py --slower-ok`, 50 | catalogue calls about 190 -> 555/s; front-end span p95 about 145 -> 300 ms |
| D9 | `net_reorder` | 5 | `pkt_order.py`, 46 | catalogue p95 6 -> 89 ms with only a 10 ms delay; nothing is lost |
| D3 | `slow_reader` | 5 | `zero_window.py`, 44 | no metric signature; 200 clients, about 40 zero-window messages per second |
| D6 | `code_conn_churn` | 5 | `conn_rate.py`, 45 | 248 new connections per second to the catalogue; front-end p50 about 49 -> 93 ms |
| A3 | `code_ctxswitch_storm` | 5 | `switch_rate.py`, 43 | 400 threads, context switches 126k -> 328k/s; catalogue p95 6 -> 87 ms in the traced runs (32 ms in calibration) |
| D8 | `net_latency` | 5 | `dev_delay.py`, 51 | 20 ms constant delay; catalogue span p50 1.5 -> 43 ms, p95 7.5 -> 110 ms, 0 errors; the delay also sits on the catalogue's database calls |
| D11 | `dns_delay_jvm` | 5 | `dns_retry.py`, 52 | 90% of the orders service's DNS queries dropped; front-end 5xx 0 -> 7-12/s; errors continue into the recovery window in 4 of 5 runs |
| E5 | `slow_query` | 5 | `slow_answers.py`, 53 | `username` index dropped on users.customers; user service p95 4.8 -> about 24 ms, user-db CPU 5 -> 35%; nothing else moves |
| E11 | `code_rate_limit` | 5 | `log_errors.py` + `breaker_cause.py`, 54 | limit 8/s on the catalogue's list path; the catalogue's own circuit breaker opens, so most failures are 500 "circuit breaker is open" (about 31 errors per second), few are 429 |
| F7 | `code_unbounded_queue` | 5 | `paced_calls.py`, 55 | worker serves 200 calls/s; front-end p50 65-74 -> about 147 ms; memory flat (the 150 users wait, so the queue cannot grow without limit) |
| G5 | `syn_flood` | 5 | `half_open.py`, 56 | 20,000 SYNs/s from an unused address on the front-end's network; about 12,000 SYN cookies/s; front-end p95 +30 to +75 ms under tracing |

Group 8 (images `catalogue-bugs:v7` and `frontend-bugs:v6`) collected 28-11-2026.
Group 7 collected 27-11-2026.
Group 6 (images `catalogue-bugs:v5` and `frontend-bugs:v5`) collected 27-11-2026.
Group 5 (code defects, images `catalogue-bugs:v4` and `frontend-bugs:v4`) collected 27-11-2026.
Group 2 (code defects, images `catalogue-bugs:v3` and `frontend-bugs:v3`) collected 26-11-2026.

## Collected in v4 (controlled test programs, 08-12-2026 from the catalog)

v4 runs small test programs in five languages (C, Go, Java, Node, Python) on one host, each problem with fault runs
and healthy twins (the same program with nothing switched on). These 18 candidates exist ONLY there: no Sock Shop or
Train Ticket runs yet.

| # | family | fault runs | healthy twins | languages | blueprint |
|---|---|---|---|---|---|
| B4 | `gc_pause` | 9 | 3 | Go, Java, Node | 62 |
| C3 | `fsync_storm` | 15 | 5 | all five | 57 |
| D2 | `listen_overflow` | 15 | 5 | all five | 59 |
| E1 | `retry_storm` | 15 | 5 | all five | 61 |
| E7 | `db_deadlock` | 6 | 2 | C, Python | 63 |
| E8 | `slow_consumer` | 15 | 5 | all five | 64 |
| E10 | `crash_loop` | 15 | 5 | all five | 60 |
| H4 | `io_stall` | 15 | 5 | all five | 58 |
| C5 | `slow_device` | 15 | 5 | all five | 65 |
| C4 | `io_cap` | 15 | 5 | all five | 66 |
| B5 | `page_cache_stolen` | 15 | 5 | all five | 67 |
| B2 | `swap_thrash` | 3 | 1 | Go only | 68 |
| H6 | `compound` (a new connection per request plus a CPU quota) | 15 | 5 | all five | 69 |
| G6 | `file_scan` | 15 | 5 | all five | 70 |
| E12 | `bad_port` | 15 | 5 | all five | 71 |
| D10 | `wrong_dns` | 15 | 5 | all five | 72 |
| C2 | `inode_full` | 15 | 5 | all five | 73 |
| C7 | `writeback_throttle` | 15 | 5 | all five | 74 |

The last ten rows are v4 batches 3 and 4 (collected 10-12-2026). C2 and C4 were "removed" and D10 and H6 "parked"
for Sock Shop; in the controlled programs the fault can be switched on at run time, so they were collected there.

Batch 5 (11-12 December 2026, plan task T0.1): the ten problems from the partner's tickets, 212 runs, every run
confirmed (fault) or quiet (twin) with the full kernel profile and no lost events. Blueprints come in T0.5.

| # | family | fault runs | healthy twins | languages | blueprint |
|---|---|---|---|---|---|
| I1 | `stuck_call` (settings `fifo` and `child`) | 30 | 10 | all five, both settings | - |
| I2 | `oom_kill` (a setting of `svc_mem_cap`) | 15 | 5 | all five | 4 (existing) |
| I3 | `slow_network_fs` | 15 | 5 | all five | - |
| I4 | `signal_kill` | 15 | 5 | all five | - |
| I5 | `short_timeout` | 15 | 5 | all five | - |
| I6 | `crash_signal` | 15 | 5 | all five | - |
| I7 | `stale_lock` | 15 | 5 | all five | - |
| I8 | `orphan_procs` | 15 | 5 | all five | - |
| I9 | `sem_leak` | 9 | 3 | C, Go, Python | - |
| I10 | `audit_overhead` | 15 | 5 | all five | - |

v4 also re-collected 15 existing families in the same programs (422 v4 runs in all): from v3 `code_spin_loop`,
`rt_hog`, `slow_reader`, `code_conn_churn`, `code_thread_leak`, `code_fd_leak`, `port_scan`, `syn_flood`,
`code_zombie_procs`; from v2 `svc_cpu_cap`, `mem_cap` (as `svc_mem_cap`), `deadlock`, `lock_contention`,
`priority_inversion`, `cpu_starvation`.

## Parked (may come back; not cancelled)

| # | Problem | Why parked |
|---|---|---|
| D7 | conntrack table full | calibrated 25-11-2026: at the current entry count the whole host stops (site, metrics, name resolution) and the load generator does not recover; very likely the front-end crash loop after a restart under load (progress-notes 25-11). Needs a milder setting first. Recipe `faults/conntrack_full.sh` |
| D10 | wrong DNS answer | calibrated 27-11-2026: a wrong hosts entry alone does nothing (Node reuses its open connections); with the connections closed the front-end crash-loops and the site stays down after cleanup. Same blocker as D7. Recipe `faults/wrong_dns.sh` |
| B1 | slow memory leak | needs runs of 10 minutes or more |
| B6 | cold start | needs page-fault events and a restart that does not crash-loop the front-end |
| E2 | wrong timeout | needs a design that keeps the baseline clean (a start-up change) |
| H5 | clock step | can corrupt the run's own timestamps |
| H6 | compound fault | needs a wrapper that runs two recipes |
| - | `io_cap` (C4) | kept as a possible kernel-only family: the limit holds the database's writes back (68.6 -> 16.0 KB/s) but no service notices. User decision 25-11: leave for now |

## Left, not started (10; no data)

| group | candidates | what they need |
|---|---|---|
| ready with what we have | A6, C6, E4, E9 | a recipe and a calibration; E4 needs a cache in the app |
| needed events we did not record (profile v5 since 08-12-2026 records them; still to check on a recorded trace) | A5 (irq_*; needs traffic from another machine), A7 (power_*; the VM must allow frequency changes), B7 (mm_vmscan_*, page faults), C8 (block_* errors; a device-mapper target on the VM), H1 (kernel function timing: still NOT in the profile) | a recipe, and the gate run's check_profile.py |
| need a change to the application or load | E14 (a correctness check in the load generator) | |

Counted in "ready" are 4; "events" 5; "application" 1. (C3 and the three that needed a start-up change - B4, D2, E10 - were collected in v4 as test programs, where the fault can be switched on at run time.)

## Removed (cancelled)

| # | Problem | Why removed |
|---|---|---|
| C4 | I/O cap on one container (kept as `io_cap`, see "Parked") | measured 25-11-2026: `io.max` at 16 KB/s and 5 operations/s on carts-db, orders-db and user-db changed no service's rate, errors or answer time. These databases acknowledge a write before it reaches the disk. Recipe kept in `faults/io_cap.sh` |
| E3 | thread pool exhaustion by a small pool | the pool size is a start-up option, so the fault would also be in the baseline. `slow_client` gives the same exhaustion at run time |
| G4 | slow-request flood | the same mechanism as `slow_client`, already collected |
| B8 | huge-page compaction stalls | the compaction tracepoints are absent on the GCP kernel |
| B3 | kill-and-restart loop | already in v2. Calibrated 25-11-2026: at 160 MB (the v2 `svc_mem_cap` aggressive limit) carts is killed and restarted 9 times in 2 minutes and serves nothing. The v2 logs agree: the subtle runs (300 MB) show 8-9 JVM start banners per run and the aggressive runs none until the limit is lifted. So `svc_mem_cap` IS a restart loop at both settings. Recipe kept in `faults/oom_restart_loop.sh` |
| C2 | inode exhaustion | measured 25-11-2026 with bpftrace: no program on the host created a file or a directory in 20 s of the 150-user load, so a volume with no free inodes changes nothing |
| D12 | TLS handshake storm | neither application uses TLS between services |
| E7 | database deadlock | for Sock Shop only: measured 28-11-2026, no Sock Shop service writes to MySQL (the catalogue only reads) and MongoDB has no lock-order deadlock. **Since collected in v4** (`db_deadlock`, C and Python test programs). Train Ticket, whose services write to MySQL, could still have it |
| E13 | certificate expiry | neither application uses TLS between services |

## Cost to plan for (rough)

- 70 families at 10 runs each (5 per application, where both apply) is about 700 runs. The
  first batch of 15 is about 150 runs, plus 3 subtle runs per family.
- v2 is 304 runs and about 8 TB extracted, so 150 more runs is about 4 TB and 700 is about
  18 TB. Check the scratch quota before a large batch.
- Each family also costs one full false-alarm sweep per new tool (one Trillium node for 15 to
  50 minutes on today's numbers), and group priority there fell from 71.7 to 14.2 in one day
  of sweeps.
- A fresh collection VM is needed (`vm_bootstrap.sh`, then `run_gate.sh gate01`).
