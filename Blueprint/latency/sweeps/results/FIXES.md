# Fixes after the tools 33-64 sweep (30-11-2026)

The sweep (`tools33_64_summary_*`) ran every tool on all 895 runs with one fixed window per run
(baseline from injection - 40 s, suspect from injection + 30 s; 60 s slices from - 70 s and + 20 s).
Each fix below is checked first on the saved verdict lines (a strong sign, not proof: only each
run's last VERDICT line was kept), then by a re-test on fresh slices of the runs it touches.

| tool | false alarms before | cause | fix | simulated after | re-tested |
|---|---|---|---|---|---|
| 50 `call_fanout` | 160 (24 problems) | the 1.35x rule (fitted on 6 v2 N+1 runs) passes the natural 1.4x drift of Java -> MongoDB calls per request, and fractions of a call (0.2 -> 0.3 to the span collector, 0.0 -> 0.1 to the v4 noise server) | blueprint 50's copy only: base rule 2.0x, both rules need 0.5 more calls per request | 0 false alarms, own 5/5 | no |
| 36 `cpu_runs` (and 38's identical copy) | 113 (12 problems) | mostly REAL CPU stretches of a program that started at injection in its own container (stress-ng in anomaly_cpu/noisy_neighbor, the Python loops of priority_inversion/resource_abuse): a CPU hog, not a loop in a service. Also: host-namespace processes were one group, so v4 stretches were named after the noise generator (`curl`) | report only a program that already ran in the baseline (a new one is a NOTE); host processes grouped one by one | to be re-tested (presence in the baseline is not in the saved verdicts) | no |
LIMIT 36: misses all 15 v4 spin_loop runs - the v4 program busy-waits 2 ms per request, under the 5 ms stretch bar; lowering it would catch ordinary 2 ms computation everywhere. Not changed.
| 42 `new_programs` | 105 (25 problems) | a container that starts or restarts gets a NEW pid namespace, so all its programs look new (Train Ticket's front-end: docker-entrypoint.sh, npm, node; Sock Shop java.sh/java killed by a memory cap) | optional 3rd input: a baseline slice with any events; a namespace absent from it is a NOTE (container started), not a verdict. The sweep passes the 10 s baseline slice | to be re-tested | no |
| 63 `db_waits` | 87 (31 problems) | 65 were background daemons with 5-6 long waits in 20 s (containerd-shim, rsyslog); 22 were ONE fixed timeout (connection pool 10 s, a load generator's 5 s timeout during an outage, rt_hog 0.8 s) | MIN_LONG 5 -> 20, ON_GRID 0.8 -> 0.9, and a LADDER: waits at 1x, 2x and 3x the unit (a retried transaction caught again by the deadlock detector) | 0 false alarms, own 6/6 | no |
| 41 `log_errors`, 54 `breaker_cause` | 41: 50, 54: 2; both missed their own 5 runs | the SWEEP's window: suspect from injection + 20 s, so the "baseline" held 20 s of the fault (brute force: 383 -> 1,118 lines, 2.9x < 10x). The 50 are real new error streams of other faults (gateway errors, circuit breakers, MySQL exceptions), none about logins - blueprint 41 confirms only when the message is about failed logins, so 0 false alarms at the blueprint level | no tool change; the re-test calls both at the injection time, as their blueprints do | 41: 0 blueprint-level false alarms | no |
| 53 `slow_answers` | 44 tool verdicts, but blueprint 53 confirms only "THE SERVER WORKS LONGER": 42 say "THE SERVER WAITS" (real slow tails of other faults: CPU caps, table lock, bandwidth) | 2 real false alarms (v4 rt_hog): on the v4 host every program shares 127.0.0.1 and one pid namespace, so the server's "CPU" included the real-time hog | the server is named from the packets it sends; in the host namespace a server is one process | 0 blueprint-level false alarms expected | no |
| 60 `crash_restarts` | 39 (19 problems) | host noise at 0.1-0.3 per second (sshd: failed SSH logins from outside; modprobe during tc/stress-ng set-up; grep exits 1 when nothing matches); real but slow Docker restart loops (front-end node under fd_exhaustion/dns_delay, java.sh under the memory cap: about 0.1 per second); v3 zombie children (229 failed exits, never reaped) | MIN_RATE 0.5 failed starts per second (labelled runs: 4.6-9.7); MIN_REAPED 0.5 of the failed instances reaped by the parent (needs sched_process_free in the slice) | rate rule alone: own 15/15, 34 of 39 gone; the 5 zombie runs wait for the re-test (reaping) | no |
| 47 `fd_growth` | 27 (6 problems), all docker-proxy | Docker's port forwarder opens one pipe pair per forwarded connection (504 pipe fds beside 510 sockets in 20 s); when a fault slows the services its connections stay open | pipes counted apart; only pipes beyond the process's socket growth count as files | 0 expected (all 27 are this pattern) | no |
| 51 `dev_delay` | 26 (3 problems) | REAL: anomaly_net (netem in every container), svc_net (netem + loss in one), net_bandwidth (tbf; blueprint 32 uses this same tool) all make packets wait at the sender's interface | no tool change: lookalikes, told apart in the blueprints (loss -> svc_net, many delayed senders -> anomaly_net, wait growing with load -> bandwidth) | - | - |
| 62 `gc_work` | 21 (5 problems) | 13: munmap of thread stacks in thread-per-connection servers under connection churn (C, Java, Python 400-800/s); 8: real collector work (a TT JVM under a memory cap or restarting; toxiproxy, Go, collecting more under 3x load) | hand-back route counts madvise only (Go GC 1,060-1,210/s, Node 90-108/s, about 0 before) | 13 expected gone; 8 stay as lookalikes | own family re-tested below |
| 55 `paced_calls` | 18, all v4 | the v4 test client waits for each answer before its next call, so a slowed server sets a "clock" at its own answer time (6-9 ms; retry_storm's 20 ms timeout) | MIN_HOLD: the clock's period must be 1.5x the median answer time (a timer holds calls back longer than answers take); otherwise a NOTE | to be re-tested (answer times are not in the saved verdicts) | no |
| 64 `hand_off` | 18 (incl. healthy) | hand-offs of 102-190 per second that stop for other reasons: dockerd's internal threads, v4 programs stuck elsewhere | MIN_BASE 100 -> 300 (set from the sweep; the 9 labelled runs hand off 500 items per second) | 0 false alarms, own 9/9 | no |
| 40 `big_resends` | 7; missed its own 5 | the SWEEP's window: blueprint 40 cuts the suspect slice AT the injection (its RESULTS: "a slice at 40 s finds nothing"); at +30 s the baseline already held 160 resends | no tool change; the re-test calls it at the injection | - | no |

Lookalikes (real effects of other faults; no tool change; to be written into the blueprints):
- 46 `pkt_order` (16): netem jitter in anomaly_net / svc_net really reorders packets.
- 35 `thread_growth` (12): Java thread pools grow under a CPU or memory squeeze at about the v3 leak's rate (3/s); over a longer window a pool stops at its maximum, a leak does not.
- 45 `conn_rate` (11): real churn - retry_storm reconnects on every retry; a gateway reconnects while its upstream restarts.
- 52 `dns_retry` (10): dns_delay is the sibling family (same dropped queries, musl); under fd_exhaustion node cannot open sockets.
- 39 `rt_cpu` (9): priority_inversion's mid threads are real-time spinners.
- 56 `half_open` (8): the memory cap kills the target, so connection attempts never complete.
- 57 `sync_rate` (7): stress-ng --hdd really syncs 70-100 times per second.
- 40 `big_resends` (7): svc_net / anomaly_net really drop packets.
- 33 `cpu_starved` (6), 43 `switch_rate` (5), 49 `busy_sleep` (1): real starvation, a real thread storm, a real stalling busy thread.
- 51 `dev_delay` (26), 62 `gc_work` (8 of 21): see their rows.

## After the re-test (01-12-2026)
| tool | re-test result | cause | second fix |
|---|---|---|---|
| 62 `gc_work` | 21 -> 21 | the first fix was wrong: a thread-per-connection server releases each thread's stack with madvise too (C server: 800 thread starts and 800 madvise in 2 s) | MAX_STARTS: the program starts fewer threads than half its madvise calls (a collector starts none) |
| 36 `cpu_runs` | 113 -> 36 | mostly real CPU work (lookalikes); one bug: kcompactd0, a kernel thread | kcompactd/kswapd/khugepaged skipped like kworker |
| 42 `new_programs` | 105 -> 21 | a service restarted INSIDE its container re-runs its start programs in a namespace that existed | if the new programs include the program already running there, it is a restart (a NOTE) |
| 40 `big_resends` | own 0/5 -> 5/5 at the injection; 12 alarms | real loss (svc_net, anomaly_net) and a bulk transfer's huge segments; tried "the same segment sent 3+ times" - every resent segment, blackhole or not, is seen exactly twice in 10 s, so it does not separate them | none: lookalikes |
| 55 `paced_calls` | 18 -> 12 | the v4 test client paces its 4 workers with a timer, so its calls really leave on a clock once a fault puts the workers in step | none: a test-client artifact, noted in the blueprint |

## Final re-test of the second fixes (01-12-2026, job 2990124: 111 runs, 0 failed)
| tool | own | false alarms: sweep -> re-test -> final | what remains |
|---|---|---|---|
| 42 `new_programs` | 5/5 | 105 -> 21 -> 0 | none (an entrypoint script running again also marks a restart: Java containers' threads are not named java) |
| 62 `gc_work` | 9/9, healthy quiet | 21 -> 21 -> 11 | real collector work: toxiproxy and otelcol-contrib (Go) under more load or a memory cap; Train Ticket JVMs' GC threads under a memory cap or a network fault - lookalikes |
| 36 `cpu_runs` | Sock Shop 10/10 (v4 spin loop: known limit) | 113 -> 36 -> 35 | real CPU stretches: stress-ng run INSIDE an existing Train Ticket container, node blocking its event loop, mongod on the slow query, JVMs under memory pressure - lookalikes |

Final state, all tools: 50, 60, 63, 64, 47, 42 have 0 false alarms; 53 and 41 have 0 at the blueprint level (their next
step rejects the rest); 40, 41, 54 find all their own runs at the injection time; everything else that still fires is
a real effect of another fault (lookalikes, listed above) or the v4 test client's timer (55).
