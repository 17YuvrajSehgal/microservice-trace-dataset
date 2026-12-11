# T0.1: recipe designs for the 15 missing families (draft, 10-12-2026)

Status: **design only.** Nothing here is injected, traced or registered. Every "expected signal" is a
prediction. Before a family is collected it is registered in `dataset/preparation/fault_catalog.md`
(section 7 amendment log) and one pilot run is checked.

## Where they run

All 15 fit the **v4 controlled tier** (`dataset/preparation/v4/`): a small program in five languages, a fault
switched on at run time, a healthy twin per fault run, 20 s settle + 60 s baseline + 90 s fault + 45 s recovery.
Reasons: the blockers on Sock Shop (front-end crash loop, start-up-only settings, no cache, no queue we control)
do not exist there, and 18 problems were already collected this way. A recipe is one `problems/<name>/problem.sh`
plus, for some, a new fault word in the shared `programs/svc`.

## Three duplicates to decide first

The rule is "one family, one mechanism". Three candidates, as written in `CANDIDATE-PROBLEMS.md`, repeat a family
we already have. Each needs a decision: redesign, merge, or drop.

| # | As written | Same as | Proposal |
|---|---|---|---|
| A6 timer jitter | a periodic thread plus CPU pressure on its core | `cpu_starvation` in v4 (a 10 ms periodic task, 3 busy processes on its CPU) | Redesign as **timer slack**: the thread's timer fires late although its CPU is idle (below) |
| C6 blocking log writes | synchronous logging to a slow volume | `slow_device` (same injector) or `fsync_storm` (a sync per write) | Keep only as a **two-volume** case: data volume fast, log volume slow (below); otherwise drop |
| E2 wrong timeout | timeout too short in one client | `retry_storm` (a 20 ms timeout against a 30 ms server) | Keep only the **no-retry** variant: calls are given up, not repeated (below); otherwise drop |

## Designs

"Reuse" names the existing program or helper. "New work" is what must be written.

| # | Name | Program and fault | Expected kernel signal (prediction) | Best | Look-alike to rule out | New work |
|---|---|---|---|---|---|---|
| A6 | `timer_slack` | periodic task (reuse `cpu_starvation` program, no hogs); fault: the task sets a 50 ms timer slack on itself (`prctl PR_SET_TIMERSLACK`) | wake-ups late by up to 50 ms while its CPU is idle; the timer expires after its programmed time (`timer_hrtimer_*`); no runnable wait | K | `cpu_starvation` (there the thread waits runnable) | flag handling in 5 programs; check `timer_*` volume |
| C6 | `slow_log_volume` | `svc` answers each request and appends one log line with `O_SYNC` to a file on `/mnt/v4io`; fault: dm-delay 20 ms under that mount (reuse `lib/dm.sh`) | request threads in D state inside `write` to the log file; the request path itself has no other I/O | K, T | `slow_device`, `fsync_storm` | a log-line option in `svc` |
| E4 | `cache_stampede` | `svc` client keeps a 256-key cache in front of the server (5 ms per call); fault: the cache is emptied every 10 s | bursts of several hundred calls in under a second, every 10 s, quiet in between; answer times rise inside each burst | T, K | `retry_storm` (steady), `code_chatty_calls` (steady) | cache + flush word in `svc` |
| E9 | `poison_message` | `slow_consumer` program; fault: one item always fails and goes back to the head of the queue | the consumer busy on CPU on the same item, the same error line written again and again; the queue grows | L, K | `slow_consumer` (there the consumer sleeps) | fault branch in 5 programs |
| B7 | `slab_growth` | `svc` in its own cgroup (memory.high 200 MB); fault: it looks up 2 million file names that do not exist (negative dentries) | memcg reclaim (`mm_vmscan_*`, shrink of slab) while the program's own memory stays flat; `stat` calls at high rate | K, M | `mem_cap` (program memory grows there) | fault word in `svc`; pilot to see if reclaim starts |
| C8 | `disk_read_errors` | `svc` reads a file on `/mnt/v4io` with the cache dropped; fault: the dm map returns errors for part of the device (dm-flakey or dm-error via `lib/dm.sh`) | `read` returning -5 (EIO); block completions with an error code | L, K | `disk_full` and `inode_full` (other error codes) | an error table in `lib/dm.sh` |
| A5 | `softirq_storm` | a second network namespace floods the server's CPU with small UDP packets | `irq_softirq_*` NET_RX time high on one CPU, `ksoftirqd` busy, the server late | K | `syn_flood`, `irq_imbalance` | flood helper. **Limit:** no hardware interrupts on a virtual link; a true interrupt storm needs a second machine |
| H1 | `kernel_hot_path` | `svc` traffic through 20,000 netfilter rules added with the fault | the same system calls (`sendto`, `recvfrom`) take much longer **on CPU** (no sleep inside them); softirq time up | K | `syscall_stall` (there the call sleeps) | rule loader. Works with today's profile (call durations); naming the kernel function would need function timing, which is NOT in the profile |
| E14 | `wrong_results` | `svc` server answers with wrong bytes at the same speed; the client checks a checksum and counts mismatches | **none expected.** A negative control: the agent should answer "normal" from the kernel trace | L, T | every healthy twin | checksum in the `svc` client stats |
| D7 | `conntrack_full` | `svc` with a new connection per request through a namespace with a tiny connection-tracking table | new connections dropped (SYN sent again, kernel "table full" message via `printk_*`), open connections fine | K, L | `listen_overflow`, `port_exhaustion` | netfilter setup; no front-end here, so no crash loop |
| B1 | `slow_memory_leak` | `svc` leaks 1 MB/s; **long run**: 10 min fault window | `brk`/`mmap` growth of 1 MB/s, page faults steady; nothing slows | M, K | `code_unbounded_cache` (14 MB/s) | a long-timeline option in `lib/collect_v4.sh` |
| B6 | `cold_start` | the supervisor of `crash_loop` restarts the worker **once** under load | one exec, a burst of page faults and file reads, runtime start-up threads busy; first requests slow | K, T | `crash_loop` (repeats) | a one-restart fault word |
| E2 | `short_timeout` | `svc` client timeout 5 ms against a 10 ms server, **no retries** | the client closes or resets each call at 5 ms; the server finishes work nobody reads; call count unchanged | T, L | `retry_storm` (call count rises) | fault word in `svc` |
| A7 | `cpu_freq_drop` | cap `scaling_max_freq` on the host | `power_cpu_frequency` falls; same work takes longer on CPU | K, M | `svc_cpu_cap` | **Probably blocked:** a GCP VM normally has no frequency driver. Check `/sys/devices/system/cpu/cpu0/cpufreq` on the VM first; if absent, record as blocked (needs bare metal) |
| H5 | `clock_step` | step the wall clock under the program | timers early or late; inconsistent span times | T | none | **Propose: record as blocked.** A clock step corrupts the run's own timestamps and ground truth, and the kernel trace clock (monotonic) does not show it |

## Order and size

1. **No blocker, small change (first batch):** E9, E4, E2, B6, E14, C6, A6.
2. **Needs a pilot to know if the signal exists:** B7, C8, H1, D7, A5.
3. **Needs a tooling change:** B1 (long timeline).
4. **Check, then likely record as blocked:** A7, H5.

Per family: 5 languages x (3 fault + 1 healthy twin) = 20 runs, as in batches 3 and 4. For 13 families that is
about 260 runs. Plus the T0.0 picks (at most 10 families, about 200 runs). The subtle setting asked for in the
task (3 more fault runs per language) adds about 15 runs per family; say which families need it after the pilots.

Cost to estimate before starting: VM hours (batches 3 and 4 are the reference), scratch space on Trillium, and
one false-alarm sweep per new tool.

## Open points for the owner

- The three duplicates above: redesign as proposed, or drop?
- E14 has no kernel signal by design. Keep it as a negative control, or leave it out of a kernel-trace library?
- H5 and A7: accept "recorded as blocked" if the checks confirm it?
