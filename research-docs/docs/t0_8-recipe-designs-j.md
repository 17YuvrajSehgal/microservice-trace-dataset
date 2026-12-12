# T0.8: recipe designs for the nine kernel-level families J1-J9 (draft, 12-12-2026)

Section J of `Blueprint/latency/CANDIDATE-PROBLEMS.md` (sources there). All nine are planned for the controlled test
programs (v4): the shared `svc` program unless said otherwise. Designs are developed and piloted on the local VM
(`dataset/preparation/v4/local/`), then collected on the GCP VMs. Every "expected" column is a prediction; the
registered version goes into `dataset/preparation/fault_catalog.md` section 7 before the first pilot.

Before a recipe is written, its kernel events are checked on both kernels (local `-generic`, GCP `-gcp`): record a
short trace with the full profile and read the event back. A family whose events are missing is recorded as blocked
with that reason, or uses the fallback named in the table.

## Designs

| # | Name | Program and fault | Expected kernel signal (prediction) | Best | Look-alike to rule out | Languages | New work |
|---|---|---|---|---|---|---|---|
| J1 | `mmap_lock` | `svc`: each request touches 256 KB of fresh memory (page faults; healthy too); fault word `mmap_churn`: one extra thread maps and unmaps 64 KB in a tight loop | worker threads wait on the process's memory-map lock inside page faults (`mmap_lock_start_locking` long before `acquire_returned`); `mmap`/`munmap` thousands a second from one thread; requests slower | K | `lock_contention` (a futex in user space), `trim_storm` | C, Go, Python (direct `mmap`/`munmap`); Java and Node have no `munmap` | per-request touch (`V4_TOUCH_KB`); the churn thread; **check** `mmap_lock` tracepoints are in the profile, else fall back to page-fault time and `sched_switch` waits |
| J2 | `trim_storm` | `svc`: each request allocates and frees a 1 MB buffer (healthy too); fault word `trim_storm`: the program sets the allocator's trim threshold to 0 (`mallopt(M_TRIM_THRESHOLD, 0)`, `M_MMAP_THRESHOLD` high) | about one `madvise(MADV_DONTNEED)` or `brk` shrink per request and a burst of page faults right after; system CPU of the program up; TLB-flush IPIs if the profile has them | K | `mmap_lock` (one thread maps), `code_unbounded_cache` (memory grows) | C, Python (glibc `malloc` underneath; Python through `ctypes`); Go, Java, Node use their own allocators | `mallopt` at the word change |
| J3 | `mem_high` | `svc` holds a 300 MB working set and touches part of it per request (`V4_WORKSET_MB`; healthy too), in its own cgroup; fault: `memory.high` set to 80% of the set, `memory.max` unlimited | the program's threads in memory-cgroup reclaim (`mm_vmscan_memcg_reclaim_*`) and short sleeps after each allocation (throttling); page faults on pages it had; no OOM event; memory flat at the limit | K, M | `svc_mem_cap` (OOM kills), `page_cache_stolen` (file pages), `swap_thrash` (swap) | all five | `V4_WORKSET_MB` in the five programs |
| J4 | `direct_reclaim` | `svc` allocates and touches 1 MB of new memory per request (healthy too); fault: a neighbour (`stress-ng --vm`) fills host memory to about 300 MB above the low watermark | `mm_vmscan_direct_reclaim_begin/end` inside the program's own threads, with long gaps between them; `kswapd` busy; request latency up | K | `mem_high` (the group's own limit), `page_cache_stolen`, `swap_thrash` | all five | per-request allocation (shares `V4_TOUCH_KB` with J1); a neighbour sized from `/proc/meminfo` at run time (the VM sizes differ) |
| J5 | `accept_herd` | a new pre-forked server: 32 processes wait on one shared listening socket with `epoll`; healthy: `EPOLLEXCLUSIVE`; fault word `herd`: each process registers again without it; client: a new connection per request | about 32 wake-ups (`sched_wakeup`) per new connection, 31 of them followed by `accept` returning -11 (EAGAIN) and a return to `epoll_wait`; CPU spent on nothing | K | `listen_overflow` (queue full), `code_conn_churn` (connection rate) | C, Python (`select.epoll` has `EPOLLEXCLUSIVE`); Go, Java and Node manage epoll inside the runtime | a pre-fork server mode (`V4_PREFORK=32`) in C and Python |
| J6 | `inotify_limit` | `svc` adds a watch on a new temp file every 10th request and removes it (healthy too); fault word `inotify_leak`: it never removes the watch; `fs.inotify.max_user_watches` is 2,000 for the run | `inotify_add_watch` returning -28 (ENOSPC) while the disk and memory are free; no `inotify_rm_watch` before that | K, L | `sem_leak`, `fd_exhaustion`, `inode_full` (other limits, other calls) | C, Go, Python, Node (Java skipped: `WatchService` needs one folder per watch) | the watch calls in five programs; the limit saved and restored |
| J7 | `udp_drops` | `svc` gets a UDP path: the client sends numbered datagrams in bursts of 200 every 50 ms; the server reads them (healthy: default receive buffer); fault word `small_rcvbuf`: the server sets its receive buffer to 4 KB | packets dropped at the socket: `udp_fail_queue_rcv_skb` or `kfree_skb` with a receive-buffer reason; the server sees gaps in the numbers (`udp_lost` up) and no error; nothing slow on CPU | K | `packet_drop` (drops at the device; TCP resends) | all five | a UDP path and a `udp_lost` stats field in five programs; **check** the drop event is in the profile |
| J8 | `ptrace_attached` | `svc` as it is; fault: `strace -f -o /dev/null -p <pid>` attached for the fault window | every system call of the program followed by a stop (task state traced) and a switch to the `strace` process and back; one extra process woken per call; latency up many times; `ptrace` calls by `strace` | K | `audit_overhead` (kernel cost, no stops), `cpu_starvation` (waits for CPU, not stops) | all five | `strace` installed; nothing in the programs |
| J9 | `flock_contention` | `svc`: each of the 4 client workers opens one shared lock file and takes `flock(LOCK_EX)` around each request (healthy too, held for microseconds); fault word `flock_hold`: the holder sleeps 5 ms inside the lock | workers asleep inside the `flock` system call, one holder at a time, waits up to 15 ms; no futex waits; requests per second fall to about 200 | K | `lock_contention` (futex), `stale_lock` (no holder; `openat` EEXIST) | C, Go, Python (`flock`); Java `FileLock` is per process and Node has no `flock` | the lock in three programs |

## Languages

Owner, 12-12-2026: a family is collected only in the languages where its fault is easy to build; a language that
needs a workaround is skipped and listed with its reason. The language column above follows that rule.

## Order and size

- Cheapest first (no program code): J8. Then the error-return family J6, the cgroup family J3, then J2, J9, J1, J4, J7,
  and J5 last (a new server mode).
- Runs at the final collection: 3 fault runs and 1 healthy twin per language. J1 12, J2 8, J3 20, J4 20, J5 8, J6 16, J7 20, J8 20, J9 12: about 156 runs.

## Risks

- J1 and J7 depend on tracepoints that may be missing on one kernel; each has a fallback above.
- J4 is hard to make repeatable: the neighbour must stop just above the watermark on both VM sizes. If the pilot
  shows OOM kills or no direct reclaim, it is recorded as blocked rather than forced.
- J2 and J5 work in two languages only; their blueprints will say so.
