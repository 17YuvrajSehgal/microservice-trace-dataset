# T0.8: status of the 24 families (live; started 12-12-2026)

Development and pilots on the local VM (`dataset/preparation/v4/local/`), final runs on GCP. Each local pilot is one
fault run and one healthy twin per language. A family is "local pass" when every planned language passes; it then
gets a GCP pilot (C) and the final collection (3 fault + 1 healthy per language). Predictions: fault catalog
amendment 2026-12-12; designs: `t0_1-recipe-designs.md` (15 synthetic) and `t0_8-recipe-designs-j.md` (J1-J9).

**Lesson applied from J8 on:** the injection check measures the mechanism itself, read from outside the program where
possible (sampler columns), not the program's own latency, which differs by language and stops when a program freezes.

| family | recipe | languages | check | state |
|---|---|---|---|---|
| J8 `ptrace_attached` | strace -f on the program | 5 | voluntary context switches x3 | **local pass** (check changed from p99 after Node missed) |
| J6 `inotify_limit` | watches leaked, limit 1,000 | C, Go, Python, Node | refused watches > 0 | **local pass** (first pilot ran an old program: helper fixed) |
| J3 `mem_high` | memory.high at 95% of use, no swap | C, Go, Python | memory.high events/s (sampler) | **local pass** (80% froze the program; Python froze at 95% on p99) |
| J2 `trim_storm` | glibc trim threshold 0 | C, Python | minor faults/s (sampler) | **local pass** |
| J9 `flock_contention` | flock holder sleeps 5 ms | C, Go, Python | blocked lock requests in /proc/locks | **local pass** (0 -> 3 in all three) |
| J1 `mmap_lock` | a thread maps/unmaps 1 MB in a loop | C, Go, Python | minor faults x3 | **blocked**: the churn runs (faults x29-x55) but the request threads do not wait (p99 x0.8-x1.4) even at 1 MB; per-VMA locks (kernel 6.4+) remove the contention. Not re-scoped: it would duplicate J2 |
| J4 `direct_reclaim` | neighbour near the low watermark, 4 MB per request | C, Go, Python | host direct-reclaim stalls/s, p90 | **blocked on the collection machine**: passed on the 4-vCPU laptop VM, but on the 12-vCPU GCP VM kswapd keeps up (C: 89 stalls in 90 s, per-second 0); all three gate runs unconfirmed. Local runs kept (T0.9 case) |
| J7 `udp_drops` | receiver buffer 4 KB | 5 | host Udp RcvbufErrors/s | **local pass** (all five, first try) |
| J5 `accept_herd` | 32 pre-forked epoll children without EPOLLEXCLUSIVE | C, Python | failed accepts/s (shared counters), floor 50/s | **local pass** (floor added: a twin 0 -> 1 counted as moved) |
| E9 `poison_message` | an item retried for ever | C, Go, Python | failed deliveries/s | **local pass** (first try) |
| A6 `timer_slack` | prctl timer slack 50 ms | C, Python | wake-up lateness p99 x4 | **local pass** (0.5 -> 50.4 ms; Go skipped: runtime timer threads) |
| E4 `cache_stampede` | client cache emptied every 5 s | C, Go, Python | server calls/s, p90 | **local pass** (first try) |
| C6 `slow_log_volume` | O_SYNC log line, dm-delay 20 ms | C, Go, Python | p99 x3 | **local pass** after a check change (D state was at its top without the fault; runs re-scored) |
| C8 `disk_read_errors` | dm error on the file's second half | C, Go, Python | failed reads/s | **local pass** on the rerun (about half the reads fail, as designed) |
| B7 `slab_growth` | negative dentries, memory.high 32 MB above use | C, Go, Python | memory.high events/s, p90 | **local pass** on the rerun |
| H1 `kernel_hot_path` | 20,000 netfilter rules | C, Go, Python | host softirq time x2.5 | **local pass** after a check change (p99 rose only about x2; runs re-scored) |
| A5 `softirq_storm` | UDP flood from v4ns at about 50,000 packets/s on the program's CPU | C, Go, Python | host softirq time x2 | **local pass** (mild: a faster flood makes LTTng lose events; check x5 -> x2, runs re-scored) |
| E14 `wrong_results` | wrong bytes, same speed (negative control) | C | bad answers/s | **local pass** (negative control) |
| B1 `slow_memory_leak` | 1 MB/s for a 10-minute window | C, Go, Python | RSS x3 | **local pass** (first try; 10-minute windows) |
| B6 `cold_start` | svc re-executes itself every 15 s, page cache dropped | C, Go, Python | major faults/s, p90 | **attempted, not working**: C restarts nearly free (libc stays cached), Go died after its first re-exec, Python no signal; a real cold start needs a heavy runtime warming up (owner to decide) |
| A7 `cpu_freq_drop` | - | - | - | **blocked** (no cpufreq directory, no frequency driver: local VM and GCP VM, 12-12-2026) |
| H5 `clock_step` | - | - | - | **blocked** (registered: a clock step corrupts the run's own timestamps and ground truth) |
| D7 `conntrack_full` | - | - | - | **blocked** (nf_conntrack_max is host-wide: a full table cuts the whole host, the collector's SSH included; measured 25-11-2026) |
| E2 `wrong_timeout` | - | - | - | **covered** by `short_timeout` (T0.1) |

Count towards 100: 75 + 9 (T0.1) + the families above that pass the evidence step at T0.5. Collectable here: 17
(J2, J3, J5-J9, A5, A6, B1, B7, C6, C8, E4, E9, H1, E14; J1 and J4 blocked); E14 is a control and gets no
blueprint, so at most 16 new blueprints: 100 if all pass, about 97-98 if 2-3 fail. B6 (deferred) would add one.
