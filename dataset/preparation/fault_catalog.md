# Fault catalog and pre-registered modality predictions

**Status: PRE-REGISTRATION.** This document records, *before any
modality-ablation experiment is run*, which observability modality we expect
to be most informative for each fault and task. The git history of this file
is the timestamp proof. Predictions freeze at the start of the Phase-2
collection campaign; after that, changes may only be made as dated entries in
the Amendment log (§7) — the original predictions are never edited.

Companion documents: `DOCS/msr-research.md` (study design, §5–§7),
`microservice-lttng-data-collection-scripts/faults/README.md` (recipe
implementation + local verification record).

---

## 1. Why pre-register

The study's headline question — *which modality is informative for which
diagnostic task* — invites hindsight bias: any result can be rationalized
after the fact. Committing predictions (with rationale and expected
per-modality signatures) before data collection turns the study from
description into hypothesis testing, and the failed predictions become
findings rather than embarrassments.

## 2. Scoring rules (frozen with the predictions)

For each (fault, task) pair, the ablation study (DOCS/msr-research.md §7) yields a
per-modality single-modality performance score.

- A **winner prediction is confirmed** if the predicted modality is top-1 on
  that (fault, task), or statistically indistinguishable from top-1
  (overlapping 95% CIs over runs/repeats).
- A **signature prediction is confirmed** if the expected evidence (§5 cards)
  is present in the collected data for ≥80% of that fault's confirmed runs —
  checked mechanically where possible (grep patterns, metric thresholds),
  manually on a sample otherwise.
- **Rival hypotheses** (explicitly listed per card) are scored the same way;
  "rival wins" is reported as a refutation of the primary prediction, not
  reframed.
- Results are reported for ALL predictions, confirmed or not.

## 3. Catalog design

Two axes (DOCS/msr-research.md §5): **scope** (host-wide vs service-targeted) ×
**layer** (resource vs application/dependency vs infrastructure). Each fault
runs at two intensities (`subtle`, `aggressive`) except the pause-based
faults (binary by nature). Fault runs cross with workload conditions
(`steady` all faults; `low`/`burst` for a selected subset). Every run's
recipe emits `ground_truth.json` with the injection window, parameters, and
this catalog's predictions embedded (`expected_winning_modality`,
`target_trace_visibility`).

**Trace-coverage alignment rule** (DOCS/msr-research.md §3/M3): each fault's
target is either trace-covered (Tier 1/2 instrumented) or a deliberate,
labeled blind spot. No accidental gaps.

## 4. Summary prediction matrix

Informativeness prediction per modality: **H**igh / **M**edium / **L**ow /
**0** ≈ none. "Winner (T1/T2/T3)" = predicted most-informative modality for
anomaly detection / root-cause analysis / incident explanation.

| # | Fault | Scope | Metrics | Logs | Traces | Kernel | Winner T1 | Winner T2 | Winner T3 |
|---|---|---|---|---|---|---|---|---|---|
| F1 | host CPU saturation | host | H | L | M | H | metrics | **kernel**¹ | kernel |
| F2 | host disk saturation | host | H | L | M | H | metrics | **kernel**¹ | kernel |
| F3 | host memory pressure | host | H | M | M | H | metrics | **kernel**¹ | kernel |
| F4 | host network impairment | host | M | L | H | H | metrics | traces | kernel |
| F5 | slow DB (catalogue-db, blind spot) | service | M | L | M | H | metrics | **kernel** | kernel |
| F6 | error storm (catalogue) | service | H | H | M | L | metrics | logs | **logs** |
| F7 | service CPU cap | service | H² | L | M | H | metrics | kernel² | kernel |
| F8 | service memory cap | service | H² | H | M | H | metrics | logs² | logs |
| F9 | dependency outage (payment) | service | M | H | H | M | metrics | **traces** | traces |
| F10 | queue backlog (blind spot, silent) | service | L³ | 0 | 0 | H | **kernel** | kernel | kernel |
| F11 | noisy neighbor (blind spot) | host | L³ | 0 | 0 | H | **kernel** | kernel | kernel |
| F12 | per-container netem (planned, VM) | service | M | L | H | H | traces | traces | kernel |

¹ Metrics *detect* host-resource faults cheaply and even name the resource
(node-exporter series are resource-explicit). The kernel prediction for
T2/T3 is about **cause attribution**: identifying the aggressor process
(stress-ng procname in sched/syscall events) and the victims' wait states —
information no metrics series carries. If reviewers' intuition ("metrics
suffice for resource faults") holds at T2 as well, that is a *finding
against* the kernel modality's added value at this fault family.
² Rival hypothesis registered (see cards F7/F8): cAdvisor exposes
`container_cpu_cfs_throttled_*` and `container_memory_*` which may match
kernel/logs evidence at far lower cost. We predict kernel/logs win on
mechanism detail, but flag metrics as a serious rival.
³ Detectable in metrics only as a slow trend (rabbitmq memory growth /
new-container CPU appearing), not an alarm-shaped signal.

**Aggregate hypotheses (H1–H4), also frozen:**
- **H1**: kernel is the only modality with ≥M informativeness across *every*
  fault in the catalog (no blind spots), but is never the cheapest detector.
- **H2**: for the three blind-spot faults (F5, F10, F11), removing the
  kernel modality causes the largest single-modality ablation drop of any
  (fault, modality) pair in the study.
- **H3**: metrics win T1 detection on all aggressive-intensity faults;
  their advantage shrinks or disappears at subtle intensity.
- **H4**: no single modality is top-1 for T2 across all fault families —
  the task→modality prescription table (RQ2) is non-trivial.

## 5. Per-fault cards: expected signatures per modality

Each card lists the evidence each modality is *expected* to contain. These
double as the fact-checklists for grading T3 (incident explanation) output.

### F1 host CPU saturation — `1_cpu_stress.sh`
Mechanism: stress-ng, 2×nproc matrixprod workers, host-wide.
- metrics: node CPU ~100% (non-idle); all services' p95 up together.
- logs: largely silent; occasional client-side timeout lines.
- traces: uniform span inflation across services; no broken edges.
- kernel: stress-ng procnames dominating sched_switch; services
  runnable-but-waiting; run-queue latency up host-wide.
- Rival: none registered.

### F2 host disk saturation — `2_disk_stress.sh`
- metrics: node disk io_time ≈ 1; write throughput saturated.
- logs: possible slow-flush warnings from DBs.
- traces: DB-touching routes inflate more than static routes (weak
  localization signal).
- kernel: block-rq events dominated by stress-ng; DB threads in D-state
  (uninterruptible) waits.

### F3 host memory pressure — `3_mem_stress.sh`
- metrics: MemAvailable collapse; swap/reclaim counters.
- logs: possible JVM GC storms; OOM-killer messages if it fires.
- traces: GC-pause span inflation on Java services.
- kernel: reclaim/pgfault/kswapd activity; allocation-stall waits.

### F4 host network impairment — `4_net_stress.sh`
- metrics: netdev throughput drop; inter-service latency up.
- logs: sporadic connection resets/timeouts.
- traces: inter-hop gap inflation (client-send→server-recv), uniform across
  edges — distinguishes network from service slowness.
- kernel: netem qdisc effects, retransmissions, socket backlog waits.

### F5 slow DB — `faults/slow_db.sh` (blind spot showcase)
Mechanism: Toxiproxy latency toxic on catalogue→catalogue-db.
- metrics: catalogue p95 up; *DB container metrics near-normal* (it is not
  working harder — the delay is in the path).
- logs: **silent** (slow ≠ failing) — locally verified.
- traces: catalogue server span inflated; NO DB child span exists to blame
  (no otelsql); blast stops at catalogue.
- kernel: catalogue threads blocked on socket read to catalogue-db's
  endpoint ≈ full added latency; catalogue-db itself quiet. This is the L2
  wait-attribution showcase.
- Prediction: kernel wins T2/T3; fastest T1 is metrics (latency alarm).

### F6 error storm — `faults/error_storm.sh`
Mechanism: reset_peer/timeout toxic on the same proxy.
- metrics: 5xx rate spike on catalogue (alarm-shaped, cheap detection).
- logs: explicit mechanism strings — locally verified: mysql
  "connection reset by peer", "driver: bad connection", per-request error
  lines with route context.
- traces: 500-status spans at catalogue; localization but thin mechanism.
- kernel: RST packets/short-lived connections — redundant given logs.
- Prediction: logs win T2/T3.

### F7 service CPU cap — `faults/svc_cpu_cap.sh`
Mechanism: docker update --cpus on one service (default carts).
- metrics: carts latency up; **rival:** cAdvisor
  `container_cpu_cfs_throttled_seconds_total` names throttling directly.
- logs: silent.
- traces: carts spans inflate; upstream (front-end) sees slow carts.
- kernel: cfs throttle events + runnable-gaps on carts threads only;
  per-thread timing of when throttling bites.
- Prediction: kernel wins T2 mechanism; explicit rival = metrics via the
  throttled counter (if the rival wins, cadvisor's counter is simply the
  cheaper sufficient signal — report as such).

### F8 service memory cap — `faults/svc_mem_cap.sh`
Mechanism: docker update -m below/near JVM heap ceiling.
- metrics: container_memory_usage flat-lining at the limit (**rival**, with
  container_memory_failcnt); latency degradation from GC.
- logs: GC storm lines; on aggressive, container OOM kill (docker events,
  JVM death) — terminal evidence.
- traces: growing GC-pause inflation, then span stream stops on OOM.
- kernel: reclaim + pgfault ramp on the capped cgroup *before* app-level
  signals move (early-warning prediction: kernel leads by ≥1 metric scrape
  interval).
- Prediction: logs win T2/T3 terminal diagnosis; kernel wins early
  detection lead-time (secondary measurement).

### F9 dependency outage — `faults/dependency_outage.sh`
Mechanism: docker pause payment (freezer cgroup; connections hang).
- metrics: orders error rate up; payment container CPU → 0 (subtle to spot).
- logs: orders-side exception storms with payment hostnames.
- traces: orders spans with erroring/timing-out payment client calls — the
  broken edge is directly visible.
- kernel: payment cgroup total silence (absence-of-activity signal);
  orders threads parked in connect/read waits.
- Prediction: traces win T2 (edge localization); logs close second.

### F10 queue backlog — `faults/queue_backlog.sh` (silent failure)
Mechanism: pause queue-master, sole consumer of the shipping queue.
- metrics: NO error signal anywhere; rabbitmq container memory grows slowly
  (trend, not alarm).
- logs: nothing — orders complete normally.
- traces: nothing — the async boundary hides the stall (queue-master emits
  no spans while paused; absence is not an event).
- kernel: queue-master cgroup silent while rabbitmq socket activity
  continues inbound-only; the imbalance is directly observable.
- Prediction: kernel is the ONLY modality that detects within the run
  window (H2's strongest case). If nothing detects it, that itself is a
  headline finding about silent failures.

### F11 noisy neighbor — `faults/noisy_neighbor.sh` (kernel-only by construction)
Mechanism: cgroup-capped stress-ng container co-located with the stack;
caps tuned (VM calibration) so service KPIs stay within normal variance.
- metrics: service KPIs ~normal by design; cAdvisor *does* show a new
  container consuming its cap (rival: an analyst who inventories containers
  can spot it — but nothing flags it as anomalous).
- logs/traces: nothing.
- kernel: neighbor procname prominent in sched events; services' runnable
  wait and cache-pressure up subtly.
- Prediction: kernel only. The subtle intensity is the modality-ablation
  study's hardest detection case.

### F12 per-container netem (planned; VM-only)
Mechanism: tc netem inside one container's netns (nsenter/pumba).
Predictions registered now: traces win localization (single edge inflates);
kernel confirms via socket-level waits on one path. To be implemented in
the VM phase; parameters TBD before the campaign freeze.

## 6a. Realized verification panel

The per-fault "expected metric movement" table is realized as
`faults/verification_targets.json` (canonical + corroborating Prometheus
targets per fault, with direction, σ-threshold, absolute threshold, and
min-fraction-of-window gates) and evaluated by `verify_injection.py`, which
writes a `confirmed | borderline | unconfirmed` verdict + impact PNG per run
from the ground-truth injection window. `run_scenario.sh` wires this into
every fault run (baseline → inject → recover → verify → audit). The verdict
math is regression-tested offline (`verify_injection.py --self-test`);
thresholds calibrate against real KPIs on the VM in Phase 1.

## 6. Verification status

**Phase-1 calibration COMPLETE on the VM (28-07-2026)** — see
`progress-notes/28-07-2026/calibration-summary.md` for the full baseline→
injection deltas. Full pipeline (run_scenario → verify_injection → audit)
validated end-to-end on a real slow_db run (verify CONFIRMED; all 6 audit
modalities aligned).

| Fault | Recipe status | VM calibration result |
|---|---|---|
| F1–F4 (host stressors) | existing | targets set; empirical VM re-check pending in campaign |
| F5 slow_db | implemented | CONFIRMED: catalogue p95 4.8ms→2.2s (465×) |
| F6 error_storm | implemented | CONFIRMED: catalogue 5xx 0→139/s |
| F7 svc_cpu_cap | implemented | CONFIRMED: carts p95 20ms→7s (throttle-metric pivot to latency) |
| F8 svc_mem_cap | implemented | CONFIRMED: mem limit 42GB→cap (usage-ratio unusable; limit-drop used) |
| F9 dependency_outage | implemented | METRICS-WEAK: payment CPU −58%; hangs-not-errors (kernel finding) |
| F10 queue_backlog | implemented | METRICS-WEAK: queue-master CPU −77% (silent failure) |
| F11 noisy_neighbor | implemented | CONFIRMED + premise validated: neighbor 0.75 core, service KPIs flat |
| F12 per-container netem | planned | — |

**Calibration corrections** (verification_targets.json): metric-name split
by runtime (http_ for Go/Node, plain for Java); no cfs-throttle metric on this
cadvisor build; svc_mem_cap uses limit-drop; verify_injection settle_s skip for
rate-window ramp-up. Campaign requirement: **INJECTION_S ≥ 120s**.

## 7. Amendment log

*(Predictions above are as originally registered; any post-freeze change appears here as a
dated entry with rationale, never as an edit above.)*

### 2026-11-25: v3 families added (Sock Shop, 5 aggressive runs each)

**Honest status of these entries.** The rule is to register a family here BEFORE collecting
it. That was not done: the nine families below were collected on 24 and 25 November and are
entered here afterwards. The prediction of each family was written in the header of its recipe
before its first run, and those headers are in git with their dates, so the "predicted" column
is copied from there and was not changed after seeing data. Where the measurement disagreed, the
last column says so. No H1-H4 claim may count these as pre-registered in the strict sense.

| family | recipe | mechanism | predicted best modality | what was measured |
|---|---|---|---|---|
| `code_lock_contended` | `faults/code_lock_contended.sh` | a lock held across a database call in the catalogue, with enough load for it to queue | kernel | as predicted; needed a 5 ms database delay and 40 extra requests/s to show at all |
| `svc_cpuset` | `faults/svc_cpuset.sh` | carts confined to one core | kernel | as predicted; metrics see about 2x on answer time |
| `disk_full` | `faults/disk_full.sh` | the carts database's volume is full | logs, kernel | NO metric signature (the database aborts at about 8 s and 70 s); logs name the cause at once |
| `port_exhaustion` | `faults/port_exhaustion.sh` | 200 local ports for the catalogue | kernel, logs | as predicted; a circuit-breaker tail runs into the recovery window |
| `pid_limit` | `faults/pid_limit.sh` | task limit at the current count on orders | kernel | as predicted on orders only; on every other service the limit does nothing (fixed thread pools) |
| `db_table_lock` | `faults/db_table_lock.sh` | a session write-locks the catalogue's tables 2 s of every 3 s | trace | as predicted; no errors, only waiting |
| `slow_client` | `faults/slow_client.sh` | 220 slow request bodies hold carts' 200 worker threads | kernel | the prediction "service idle, almost no CPU" was WRONG: the JVM polls the sockets in a tight loop; carts' own metrics vanish during the fault |
| `net_bandwidth` | `faults/net_bandwidth.sh` | 2 Mbit/s cap on what the catalogue sends | kernel | as predicted; the cap is readable from the trace |
| `cpu_weight` | `faults/cpu_weight.sh` | CPU weight 10 on carts on a host kept busy for the whole run | kernel | collection in progress on 25-11; its baseline is a busy host, not comparable with other families |

Calibrated and NOT collected, with the reason: `io_cap` (no service waits for the disk),
`oom_restart_loop` (v2 `svc_mem_cap` is already a restart loop), inode exhaustion (nothing
creates files at steady load). Details: `progress-notes/24-11-2026` and `25-11-2026`,
`Blueprint/latency/CANDIDATE-PROBLEMS.md` section "Removed".

### 2026-11-26: four more v3 families, registered BEFORE their first run

Written before calibration or collection. The "predicted" column is the claim to be tested; the
measured result is added below it as a later entry, never by editing this one.

| family | recipe | mechanism | predicted best modality | predicted signal |
|---|---|---|---|---|
| `rt_hog` (A8) | `faults/rt_hog.sh` | one SCHED_FIFO busy process pinned to the last CPU | kernel | one CPU about 95% real-time; normal threads there wait or migrate; metrics show at most a small rise; logs and spans nothing |
| `mtu_blackhole` (D5) | `faults/mtu_blackhole.sh` | MTU 576 on the host side of the catalogue's link, 1500 inside | kernel, spans | large segments from the catalogue sent again and again, small ones normal; requests with large answers time out |
| `login_bruteforce` (G2) | `faults/login_bruteforce.sh` | 50 wrong-password logins per second for one account, from the host | logs, metrics | 401s at the front-end and in the user service; kernel only more short requests |
| `unexpected_exec` (G3) | `faults/unexpected_exec.sh` | a shell with read-only reconnaissance commands inside the front-end container, every 20 s | kernel | exec of sh, id, uname, ls, cat, ps in the front-end's namespaces, never seen there before; metrics, logs, spans nothing |

### 2026-11-26: calibration of the four families above (measured, after the registration)

- `rt_hog`: as predicted. Last CPU 57% -> 100% busy; no service moves.
- `mtu_blackhole`: NOT as predicted. Every catalogue request fails with 5xx (100-255/s), not only
  large answers: the database's answers to the catalogue are dropped too. Errors last 60-90 s
  after the restore. Best modality is metrics (catalogue 5xx) as much as kernel.
- `login_bruteforce`: as predicted for logs (2,206 lines); the front-end's metrics have no 401
  series at all, the user service's 500 rate is what moves (0 -> 20-24/s).
- `unexpected_exec`: as predicted; nothing outside the kernel.

### 2026-11-27: five more v3 families (group 5), registered BEFORE their first run

| family | recipe | mechanism | predicted best modality | predicted signal |
|---|---|---|---|---|
| `code_fd_leak` (F3) | `faults/code_fd_leak.sh` | catalogue keeps a file open on every 10th list request | kernel, metrics | one process opening a file at a steady rate and never closing it; open descriptors grow; nothing else moves |
| `code_zombie_procs` (H3) | `faults/code_zombie_procs.sh` | catalogue starts a child on every 10th list request and never waits for it | kernel | steady fork and exec of a child, every child exits, none reaped; metrics barely move |
| `code_chatty_calls` (F6) | `faults/code_chatty_calls.sh` | front-end makes 3 extra identical calls per forwarded request | spans, kernel, metrics | four client calls per request to the same service; the callee's rate up four times |
| `code_blocking_wait` (F8) | `faults/code_blocking_wait.sh` | front-end's thread blocks in a futex wait (30 ms on 2% of requests) | kernel | the main thread asleep in a futex wait with requests waiting and no CPU used; p95 up, p50 almost unchanged |
| `wrong_dns` (D10) | `faults/wrong_dns.sh` | front-end's hosts file maps the catalogue's name to 10.255.255.1 | kernel, logs | connection attempts to an address that never answers, no packets to the real catalogue; catalogue pages fail or are slow; the catalogue's own rate drops |

### 2026-11-27: four more v3 families (group 6), registered BEFORE their first run

| family | recipe | mechanism | predicted best modality | predicted signal |
|---|---|---|---|---|
| `code_ctxswitch_storm` (A3) | `faults/code_ctxswitch_storm.sh` | catalogue starts a pool of 400 threads that each sleep 5 ms in a loop | kernel | a very high `sched_switch` rate for one process over hundreds of threads with very short runs; CPU up a little; answer times about the same |
| `code_conn_churn` (D6) | `faults/code_conn_churn.sh` | front-end sends `Connection: close` on every call to the catalogue | kernel | one TCP handshake and one close per call where the baseline has almost none; same number of calls, a little slower |
| `net_reorder` (D9) | `faults/net_reorder.sh` | netem on the catalogue: 10 ms delay, 25% of packets skip it | kernel | out-of-order segments, duplicate ACKs and resends with no packet dropped; answer time up by about the delay |
| `slow_reader` (D3) | `faults/slow_reader.sh` | 200 clients read a large catalogue answer at 256 bytes per second through a 2 kB receive buffer | kernel | zero-window advertisements from one peer, the service's sends to it stalled; the service answers everyone else, so metrics may show nothing |

### 2026-11-27: two more v3 families (group 7), registered BEFORE their first run

| family | recipe | mechanism | predicted best modality | predicted signal |
|---|---|---|---|---|
| `net_latency` (D8) | `faults/net_latency.sh` | netem on the catalogue: a constant 20 ms delay, no jitter, no loss | spans, kernel | every exchange slower by one constant, no resends; the caller's view of the service slower by about the delay, the service's own time unchanged |
| `dns_delay_jvm` (D11) | `faults/dns_delay_jvm.sh` | 60% of the orders service's DNS queries are dropped in its own namespace | kernel | repeated DNS queries from the JVM seconds apart and a stall before a new connection; lookups are rare (JVM cache, pooled connections), so metrics may show nothing |

### 2026-11-28: four more v3 families (group 8), registered BEFORE their first run

| family | recipe | mechanism | predicted best modality | predicted signal |
|---|---|---|---|---|
| `slow_query` (E5) | `faults/slow_query.sh` | the `username` index on `users.customers` is dropped; every login reads the whole collection | kernel, metrics | user-db's mongod on the CPU for each login, the user service waiting on its database socket; the user service's login answer time and user-db's CPU up |
| `code_rate_limit` (E11) | `faults/code_rate_limit.sh` | the catalogue's list path accepts 60 requests per second and answers the rest at once with 429 | metrics, kernel | catalogue 429s with an unchanged or lower answer time; short answers with no database call; logs may show nothing |
| `code_unbounded_queue` (F7) | `faults/code_unbounded_queue.sh` | the front-end puts its calls to services in a queue served at 150 per second | metrics, spans | the front-end's memory and answer time rising together through the window; its main thread mostly idle, waking every 10 ms; server spans growing while client spans stay short |
| `syn_flood` (G5) | `faults/syn_flood.sh` | 20,000 SYNs per second to the front-end's port from an unused address on its own network | kernel | thousands of attempts per second to one port from one address, all answered and none finished, the answers sent again; little or nothing in metrics (SYN cookies) |

Not collected from the planned batch, decided 28-11-2026 from measurements on the VM:
- E7 database deadlock: no Sock Shop service writes to MySQL (the catalogue only reads), and MongoDB has no lock-order deadlock. Moved to the Train Ticket list (its services write to MySQL).
- E8 slow consumer: only 3 shipping messages arrive in 20 s, and slowing each one needs a code change in `queue-master`, which has no fork. Parked.
- H4 I/O stall: the databases acknowledge a write before it reaches the disk (the same finding as `io_cap`), so freezing the device is not expected to reach any service. Parked with `io_cap`.
- 2026-11-28, after check run r1 of `code_rate_limit` (the prediction above is kept as written): the 429s were few (27 in the run); the catalogue's stock circuit breaker opened and answered about 4,190 list requests with 500 ("circuit breaker is open"). The family is a rate limit that trips a circuit breaker. Its verification target now counts 429 and 5xx; r1 was deleted and the family re-collected.

### 2026-11-28: v4 (the controlled tier) batch 1, registered BEFORE the first collection run

Small programs on the VM's host, one problem each, in C, Go, Java, Python and Node.js (priority inversion: no Node), with the same background noise in every run and a healthy twin for each. Same LTTng kernel profile as v2 and v3. Short smoke runs were made first to check the programs work; they are not part of the dataset.

| family | mechanism | predicted best modality | predicted kernel signal | expected differences between languages |
|---|---|---|---|---|
| `v4_deadlock` | 8 workers lock A then B; one thread locks B then A; a pair waits forever and the rest wait behind it | kernel | the workers asleep in futex waits that never end, no CPU, the program's work drops to 0 | Go parks goroutines in its own scheduler, so its OS threads go idle with no per-goroutine futex wait; Python and Node show futex waits as in C and Java |
| `v4_lock_contention` | 16 workers share one lock held 2 ms instead of 20 us | kernel | many short futex waits on one address, threads waking each other in turn, CPU near one core | Python's GIL adds a second shared lock; Go's mutex spins a little before parking |
| `v4_priority_inversion` | low (normal) holds L 5 ms in 20; high (FIFO 50) needs L; mid threads (FIFO 30) spin on the same CPU | kernel | the high-priority thread waiting on a lock while real-time mid threads run and the low thread that holds the lock waits runnable | Python's GIL makes every thread wait for the same lock as well |
| `v4_cpu_starvation` | a 10 ms periodic task pinned to CPU 10; 3 busy processes start on the same CPU | kernel | the task waiting runnable on CPU 10 behind stress-ng processes, its wake-up lateness up | small: the fault is outside the program |
| `v4_slow_consumer` | producer 500 items/s; consumer 1 ms per item, 3 ms sleeping with the fault | metrics, kernel | the consumer thread sleeping 3 ms per item while the producer keeps its pace; the program's memory growing | Node runs both on one thread (timers); the others use two threads and a queue |
| `v4_io_stall` | 4 KB write + fsync every 5 ms on /mnt/v4io; the file system frozen 2 s in every 6 s | kernel | the writer blocked for about 2 s inside write or fsync, no block I/O for that device meanwhile, then a burst | Node blocks its event loop (synchronous calls); the others block one thread |
- 2026-11-28, after the smoke runs (before any collection run; the predictions above are kept as written): `v4_priority_inversion` has no Python program. In two smoke runs no inversion formed under Python's interpreter lock (the high thread's longest wait stayed at 0.005-0.006 ms with the fault on), so the prediction "Python's GIL makes every thread wait for the same lock" was wrong in that form. `v4_lock_contention` in Python is checked on the work done, not on the lock wait: the waiting moves to the interpreter lock. `v4_io_stall` is checked on the 90th percentile of the per-second write times, because only 1 second in 6 holds a frozen write.

### 2026-11-29: v4 batch 2, 17 families, registered BEFORE the first collection run

All in C, Go, Java, Python and Node unless the languages are named. "svc" is the shared service program (`v4/programs/svc`). The checks are written in each `problem.sh`.

| family | mechanism | predicted best modality | predicted kernel signal | expected differences between languages |
|---|---|---|---|---|
| `v4_fd_leak` | svc: every 10th request opens a file and keeps it | kernel, metrics | openat with no close, the process's descriptor count climbing | none |
| `v4_zombie_procs` (C, Go, Python) | svc: every 10th request starts a child, never waited for | kernel | fork/exit of children with no free (no wait) | Java and Node cannot make zombies (their runtimes reap); left out |
| `v4_thread_leak` (C, Go, Java, Python) | svc: every 10th request starts a thread that blocks forever | kernel, metrics | thread creations with no exits, thread count climbing | Node left out (worker threads cost too much memory) |
| `v4_spin_loop` | svc: every request spins 2 ms more | kernel | long CPU runs with no system call in the request threads | Node: the single thread stops, so the client stalls too |
| `v4_conn_churn` | svc: the client opens a new connection per request | kernel | one handshake and one close per request where there were none | none |
| `v4_slow_reader` | 200 outside clients read a 1 MB answer at 256 bytes/s | kernel | zero-window advertisements, the server's sends stalled | Node buffers the answers in memory instead of blocking a thread |
| `v4_syn_flood` | 10,000 SYN/s to port 9100 from an unused address (namespace v4ns) | kernel, metrics | attempts that are never completed; SYN cookies sent | none (the program is unchanged) |
| `v4_port_scan` | a scanner tries all ports of 127.0.0.1, 1,000 per second | kernel | many refused connects from one source to many ports | none |
| `v4_rt_hog` | the program on CPU 9; a SCHED_FIFO 50 loop on CPU 9 | kernel | one CPU held by a real-time task, the program's threads waiting runnable | none |
| `v4_cpu_cap` | cgroup cpu.max 5 ms per 100 ms on the program | kernel | the program waiting runnable in a fixed rhythm while CPUs are idle | none |
| `v4_mem_cap` | cgroup memory.high 64 MB on a program that reads a 512 MB file at random | kernel, metrics | reclaim (mm_vmscan) in the program's cgroup, reads going to the disk | none |
| `v4_retry_storm` | svc client: 20 ms timeout and 3 retries; with the fault the server needs 30 ms | kernel, metrics | calls per request up to 4 times, connections reset by the client, and slower answers | none |
| `v4_listen_overflow` | svc: backlog 8, a new connection per request; with the fault the server waits 20 ms after each accept | kernel | SYNs dropped at the listener and sent again after 1 s | Node's wait blocks its whole loop |
| `v4_fsync_storm` | 500 records/s; fsync once a second normally, after every record with the fault | kernel | fdatasync 500 times a second, the writer blocked in it, many small block writes | none |
| `v4_crash_loop` | a supervisor restarts its worker; with the fault the worker exits at start | kernel, logs | exec and exit of the same program about 10 times a second | Java restarts far fewer times (each start is a JVM) |
| `v4_gc_pause` (Java, Go, Node) | 64 MB/s of garbage; with the fault a live set near the heap limit | kernel, metrics | GC threads busy; in Java and Node all program threads stopped together | Go's collector is concurrent: little stopping, much more GC CPU |
| `v4_db_deadlock` (C, Python) | 8 workers update rows 1 then 2; with the fault 4 of them update 2 then 1 | logs, kernel | PostgreSQL backends waiting on each other for 1 s, then one aborted | little: the deadlock is in the database |
- 2026-12-01, outcomes of the v4-only problems on their own runs (the predictions above are kept as written; tools and
  per-run numbers in `Blueprint/latency/57-64_*/RESULTS.md`):
  - `v4_listen_overflow`: **the prediction was wrong.** No SYN was dropped or sent again: 4 client workers never fill a
    backlog of 8. What shows is connections waiting in the accept queue - every accept finds one waiting (0% of accept
    calls found the queue empty, 20-22% before) and 48-50 connections are accepted per second instead of 400. Node is
    not seen this way (its accept loop met an empty queue in 0% of the calls before and after).
  - `v4_mem_cap`: as predicted (memcg reclaim, reads going to the disk); found by blueprint 4's existing tool
    (`mem_pressure.py`), unchanged - no new blueprint.
  - `v4_fsync_storm`, `v4_crash_loop`, `v4_retry_storm`, `v4_io_stall`: as predicted, in all 5 languages.
    retry_storm: every call is given up 20-21 ms after its request and sent again; "calls per request up to 4 times" is
    seen as one new connection per retry.
  - `v4_gc_pause`: as predicted for Java (collector threads busy) and Go (much more GC CPU, memory handed back with
    madvise); Node shows it the Go way (madvise and CPU), not as all threads stopped together.
  - `v4_db_deadlock`: kernel-visible after all - the clients' waits end at 1, 2, 3 ... times the 1 s deadlock timeout.
  - `v4_slow_consumer`: kernel-visible as a stalled producer -> consumer hand-off in C, Java and Python; not in Go
    (goroutines) or Node (one thread), against "Node runs both on one thread" predicted.

### 2026-12-08: v4 batch 3, 5 families, registered BEFORE the first collection run

No program changes: the faults come from outside the programs (device-mapper, cgroup limits, swap, a neighbour
process), on the io_stall writer, the shared svc, or the gc_pause program without its own fault. All recorded with
the full kernel profile v5 (`kernel_profile.sh`: also reclaim, writeback, signals, timers, page faults). Each
`problem.sh` names its nearest existing family and why it differs. The checks are written in each `problem.sh`.

| family | mechanism | predicted best modality | predicted kernel signal | expected differences between languages |
|---|---|---|---|---|
| `v4_slow_device` (C5) | io_stall writer (4 KB + fsync every 5 ms); the dm map under /mnt/v4io delays every I/O by 20 ms | kernel, metrics | every block request on the dm device takes about 20 ms from issue to completion, with few requests in flight; the writer in D state inside fsync and write; no other process busy on the disk | Node blocks its event loop (synchronous calls); the others block one thread |
| `v4_io_cap` (C4) | io_stall writer; io.max wiops=20 on its cgroup | kernel, metrics | the writer's fsync takes about 50 ms; its block requests leave at most 20 a second, but each one completes FAST once issued (the wait is before the device, not in it) - the difference from slow_device | as slow_device |
| `v4_page_cache_stolen` (B5) | svc reads 64 KB at random in a cached 512 MB file; program and neighbour share an 800 MB parent limit; the neighbour reads a 3 GB file in a loop | kernel, metrics | a new process (cat) reading at high rate; memcg reclaim in the shared parent; the program's reads, which issued no block I/O before, now issue block reads; the program itself does nothing new | none (the fault is outside the program) |
| `v4_swap_thrash` (B2, Java, Go, Node) | gc_pause program without its fault, own cgroup, 4 GB swap on; memory.high 96M | kernel, metrics | user page faults in the program up many times; block writes and reads on the swap file's device; memcg reclaim in the program's cgroup; program threads in D state on swap-in; no file reads | Java (256 MB heap, all committed) the strongest; Go grows its heap to GOMEMLIMIT before collecting, so it pages a lot too; Node the weakest (smaller resident heap) |
| `v4_compound` (H6) | svc: a new connection per request (conn_churn) AND cpu.max 5 ms per 100 ms (cpu_cap), together | kernel | both signatures at once: one handshake and close per request, and the program waiting runnable in a 100 ms rhythm while CPUs are idle. A tool for either fault fires; an agent may name only one | as conn_churn and cpu_cap |

Not in this batch, on purpose: C8 read errors (with a failing dm target, ext4 may remount read-only after one
journal write error and stay broken; needs a trial first), D7 conntrack full (the limit is host-wide: new SSH
connections would fail too; needs a design inside a network namespace).
- 2026-12-09, after the pilot runs (before any collection run; the predictions above are kept as written):
  - `v4_swap_thrash` is collected in **Go only**. Without a live data set, the Java and Node programs actively use about
    12 and 30 MB: under limits of 96, 32 and 16 MB Java settled below each limit and swapped 169-182 MB of unused heap
    out but brought nothing back (0 major faults); Node never reached 48 or 32 MB. So "Java the strongest, Node the
    weakest" could not be tested. Go at 96 MB: about 1,500 major faults a second, and in the kernel trace about 1 million
    swap-ins (kprobe `do_swap_page`) and 1 million swap-outs in 90 s, against 0 before.
  - The page-fault tracepoints are not available on the VM's kernel (LTTng's x86-exceptions probe is not built), so
    swap and file faults are recorded with kprobes (`kernel_profile.sh` v5.1). Its check is the program's major faults
    per second (`/proc/<pid>/io` read_bytes does not count swap-ins).
  - `v4_slow_device`, `v4_io_cap`, `v4_page_cache_stolen`, `v4_compound` confirmed in their pilot runs (C).


### 2026-12-09: v4 batch 4, 5 families, registered BEFORE the first collection run

On a second collection VM (`stratatrace-v4-b4`, same shape, kernel 7.0.0-1021-gcp, LTTng 2.15.1, babeltrace 2.1.2),
full kernel profile v5.1. Four run on the shared svc (new words and settings, all 5 languages), one on the io_stall
writer in a new buffered mode. C6 (blocking log writes) is NOT collected: by rule 1 it is slow_device (or
fsync_storm) seen from the request path, not a mechanism of its own. Checks are in each `problem.sh`.

| family | mechanism | predicted best modality | predicted kernel signal | expected differences between languages |
|---|---|---|---|---|
| `v4_file_scan` (G6) | svc: every request also opens and reads a different file under /usr/share/doc (about 400 opens/s) | kernel | `openat` of hundreds of paths the process never opened before, each closed at once; nothing slows | none in the syscalls; Java and Node may open through extra layers (the same `openat` underneath) |
| `v4_bad_port` (E12) | svc: the client drops its connection and dials port+1, where nothing listens, for every request | kernel, logs | `connect` returning -111 (ECONNREFUSED) at about the request rate; no accepted connections; the server idle | none (every runtime gets the same refusal) |
| `v4_wrong_dns` (D10) | svc client dials the name v4svc, new connection per request; the hosts entry changed to 10.250.0.99, where nothing answers | kernel, logs | `connect` calls that hang about 3 s and fail (-113 or a timeout) toward 10.250.0.99, ARP requests on v4a with no answer, the server idle | Go reads /etc/hosts itself and caches it up to 5 s; Java is set to cache nothing (sun.net.inetaddr.ttl=0); the others call getaddrinfo every time |
| `v4_inode_full` (C2) | svc makes and removes a temp file every 10th request on a 512-inode file system; a filler takes every free inode | kernel, logs | `openat` (O_CREAT) returning -28 (ENOSPC) about 40 a second while the file system still has free blocks | none |
| `v4_writeback_throttle` (C7) | io_stall writer buffered: 64 KB every 1 ms, no fsync; host vm.dirty_bytes 4 MB, dirty_background_bytes 1 MB | kernel, metrics | the writer sleeping inside `write` (writeback_balance_dirty_pages events, D state) while its device keeps up; writeback events in bursts; writes slower, no I/O errors | Node blocks its event loop (synchronous writes); Java writes through a FileChannel - the same `pwrite` underneath |

### 2026-12-11: v4 batch 5, 10 families from the partner's tickets, registered BEFORE the first collection run

Source: 620 problem records mined from the partner's engineering tickets (plan task T0.0), labelled by mechanism;
these ten are the mechanisms with a cause at operating-system level that no existing family has
(`Blueprint/latency/CANDIDATE-PROBLEMS.md` section I; `research-docs/docs/t0_0-problem-list.md`). The tickets give the
mechanism; the recipes and every prediction below are ours and are not taken from any trace. Nothing has been
injected yet. Planned on the v4 collection VM with the full kernel profile (`signal_*`, `oom_*`, `mm_vmscan_*`,
`timer_*` and page-fault events are in it since v5). A thread blocked on a silent network peer (13 tickets) is not
registered: by rule 1 it is `dependency_outage`.

| family | mechanism | predicted best modality | predicted kernel signal | expected differences between languages |
|---|---|---|---|---|
| `v4_stuck_call` (I1) | the worker opens a named pipe with no writer (setting `fifo`), reads a terminal that never answers (`tty`), or waits for a child that sleeps for ever (`child`) | kernel | one thread asleep inside `openat`, `read` or `wait4` for the whole fault window; no CPU use, no lock, no network; served work falls to 0 | Node cannot block its event loop on `wait`; its setting `child` waits through an event (a thread asleep in `epoll_wait` instead of `wait4`); Java reads a pipe through a FileInputStream (the same `read`) |
| `v4_oom_kill` (I2) | a supervisor starts 8 workers that each keep 100 MB; with the fault it starts 24 in a cgroup limited to 1.5 GB (no swap) | kernel, logs | `oom_*` and `mark_victim` events naming a worker; SIGKILL from the kernel; memcg reclaim just before; the supervisor starts a new worker | Java workers reserve their heap at start, so the limit is reached with fewer workers; Go returns memory late |
| `v4_slow_network_fs` (I3) | the worker makes, stats and removes 50 small files a second on an NFS mount served from a second network namespace; with the fault a 10 ms delay is added on that link | kernel | `openat`, `newfstatat`, `unlinkat` each 20 ms or longer with the thread asleep inside them; one request and one answer on TCP port 2049 per call; little CPU | none in the system calls; Node issues them from its thread pool, not the main thread |
| `v4_signal_kill` (I4) | an outside script sends SIGKILL to the worker every 5 s; the supervisor starts a new one | kernel | `signal_generate` with signal 9, the worker as target and the outside script as sender; no `oom_*` event; exit without a fault | none (the signal comes from outside) |
| `v4_short_timeout` (I5) | the server needs 10 ms per request and the client waits 50 ms; with the fault the client waits 5 ms and gives up | traces, kernel | the client closes each connection at a constant 5 ms; the server finishes and writes to a closed connection (reset, EPIPE); calls per request stay 1 | Go and Java close with a reset more often than a clean close; the timer is a `poll` or `epoll_wait` timeout in all five |
| `v4_crash_signal` (I6) | with the fault the worker aborts (SIGABRT) or touches a bad address (SIGSEGV) 2 s after it starts; the supervisor restarts it | logs, kernel | `signal_generate` of signal 6 or 11 sent by the kernel or the thread to itself, a page fault at a bad address before SIGSEGV; exit by signal; exec of a new worker | C: SIGSEGV from a bad address; Python, Node and Go: abort (SIGABRT), since their runtimes turn a bad access into an exception or a panic with exit code 2; Java: the JVM writes an error file first |
| `v4_stale_lock` (I7) | each job takes a lock file with create-exclusive; with the fault an outside script leaves that file in place and no process holds it | kernel, logs | the worker's `openat` with O_EXCL returning -17 (EEXIST) at a fixed retry period; no process has the file open; served work 0 | none |
| `v4_orphan_procs` (I8) | a job runner starts a job with 4 busy children every 10 s and ends it after 5 s; with the fault only the parent is killed, so the children stay | kernel, metrics | exit of the parent while its children live; the children re-parented and still on CPU; the count of such processes grows by 4 every 10 s | none (the children are the same busy program in every language) |
| `v4_sem_leak` (I9) | each job makes one semaphore set and removes it; with the fault it never removes it; the limit of sets is lowered to 200 | kernel, logs | `semget` returning -28 (ENOSPC) once the limit is reached while disk and memory are free; no `semctl` remove calls before that | C and Python call `semget` directly; Go through a raw system call; Java and Node through a small C helper, so they may be left out |
| `v4_audit_overhead` (I10) | the worker does 400 file opens and stats a second; with the fault the audit daemon logs every file call of that user | kernel | each `openat` and `newfstatat` longer while ON the CPU in the kernel; the audit kernel thread busy; nothing sleeps longer | Java and Node open through more layers (the same `openat` underneath) |

Look-alikes to rule out when the blueprints are built (predictions): `v4_signal_kill`, `v4_crash_signal`,
`v4_oom_kill` and `crash_loop` all end in "a worker dies and is started again"; they differ only in who ended it
(another process, the kernel after a fault, the OOM killer, the worker itself). `v4_stuck_call`, `deadlock` and
`dependency_outage` all end in "a thread asleep for ever"; they differ in what it waits on.

Note added 2026-12-11, before any run: `v4_oom_kill` is registered as a new SETTING of the existing `svc_mem_cap`
mechanism (a process ended by the OOM killer) in the controlled programs, not as a new family. Its prediction in
the table above stands. The batch therefore adds nine families and one setting.

### 2026-12-12: v4 batch 5 as collected (amendment written after collection; the registered table above is unchanged)

The recipes were tuned in two pilot rounds (11-12-2026) and some differ from the registered text. The predictions
above are NOT edited; this list says where the collected recipe differs, so each prediction is scored against the
recipe that ran. Recipes: `dataset/preparation/v4/problems/<name>/problem.sh` at commits 272693e to 5ffcc13.

| family | registered | as collected | effect on the predictions |
|---|---|---|---|
| `v4_stuck_call` | settings `fifo`, `tty`, `child` | `fifo` and `child` only. `tty` was not built: a terminal that never answers needs a pseudo-terminal the collector does not give the program; decided at design time (11-12), not measured. Node runs (both settings) use `UV_USE_IO_URING=0`: measured on the VM, Ubuntu's libuv 1.48 opens a FIFO through io_uring and returns in 2 ms instead of waiting | prediction for `tty` (asleep in `read`) is not tested. Node: the wait is in a libuv thread-pool thread (`openat`), not the main thread |
| `v4_oom_kill` | a supervisor's 8 workers of 100 MB, 24 with the fault | 8 `stress-ng` memory workers of 100 MB beside the service in its memory group, 16 more with the fault; the service itself is protected from the OOM killer (oom_score_adj -1000); about 120 OOM kills a second | the killed processes are `stress-ng`, not the language program, so the registered language differences (Java heap, Go returning memory late) are not tested; the five languages differ only in the protected service |
| `v4_slow_network_fs` | 50 small files a second on NFS served from a second network namespace | about 40 temp files a second (every 10th request) on NFS over the loopback interface (`noac`); the 10 ms delay is on port 2049 of `lo` | same calls and waits; the server is on the same host, so its work (nfsd threads) is in the same kernel trace |
| `v4_signal_kill` | SIGKILL every 5 s | SIGKILL once a second, only to the supervisor's child that runs as the worker (`V4_ROLE=worker`) | more kills per window; the sender is the killer loop's bash |
| `v4_short_timeout` | healthy client timeout 50 ms | 3 s (the program's normal timeout); 5 ms with the fault. C waits with `poll` (measured: a 5 ms socket timeout ran 8-12 ms) | the timer is `poll` in C; the runtimes use their own timers |
| `v4_crash_signal` | Go aborts; Java writes an error file first | Go needs `debug.SetTraceback("crash")` before the signal (measured: otherwise exit code 2); Java runs with `-XX:ErrorFile=/dev/null -XX:-CreateCoredumpOnCrash`; core files off for all (core limit 0, `core_pattern=core`) | the Java prediction "error file first" is turned off and not tested |
| `v4_orphan_procs` | 4 busy children per job, count grows by 4 every 10 s | 2 busy children per job; grows by 2 every 10 s | prediction "grows by 4" is wrong by design; read it as 2 |
| `v4_audit_overhead` | 400 opens and stats a second; audit logs every file call of the user | about 40 temp files a second; the rule is `-S all` for the uid (every system call of every process of that user, including the collector's scripts and sampler) | kernel-only: in the pilot the service did not move (p99 0.319 -> 0.318 ms); the check is the host's busy CPU; factor 2 (changed from 3 after the first runs, all 20 runs scored at 2, factor-3 scores kept) |
| `v4_sem_leak` | Java and Node may be left out | left out: Java and Node have no direct System V semaphore call; not measured | C, Go, Python only |
| `v4_stale_lock` | each job takes a lock file | each of the 4 client workers takes its own lock file before every request, retry every 10 ms | none |

### 2026-12-12: v4 T0.8, 23 families registered BEFORE the first pilot

Plan task T0.8 (version 4): the 15 synthetic candidates (`Blueprint/latency/CANDIDATE-PROBLEMS.md` sections A-H, designs
in `research-docs/docs/t0_1-recipe-designs.md`) and nine kernel-level problems from a web search (section J, designs in
`research-docs/docs/t0_8-recipe-designs-j.md`). Nothing has been injected. Development and pilots run on a local VM
(`dataset/preparation/v4/local/`); the dataset runs on the GCP VMs with the full kernel profile. Before each recipe, its
kernel events are checked on both kernels; a family whose events are missing is recorded as blocked with that reason.
Languages: only those where the fault is easy to build (owner, 12-12-2026); skipped ones are listed with the reason when
collected. E2 is not registered again: `v4_short_timeout` (2026-12-11) is its no-retry design.

| family | mechanism | predicted best modality | predicted kernel signal | languages planned (and expected differences) |
|---|---|---|---|---|
| `v4_softirq_storm` (A5) | a second network namespace floods the server's CPU with small UDP packets | kernel | `irq_softirq_*` NET_RX time high on one CPU, `ksoftirqd` busy, the server's requests late | not program-specific (C first); a virtual link has no hardware interrupts, so only softirq is predicted |
| `v4_timer_slack` (A6) | a periodic task sets a 50 ms timer slack on itself (`prctl PR_SET_TIMERSLACK`) | kernel | wake-ups late by up to 50 ms while its CPU is idle; hrtimer expiry after its programmed time; no runnable wait | C, Go, Python (direct `prctl`) |
| `v4_cpu_freq_drop` (A7) | cap `scaling_max_freq` on the host | kernel, metrics | `power_cpu_frequency` falls; the same work takes longer on CPU | expected BLOCKED on cloud VMs (no frequency driver); checked first |
| `v4_slow_memory_leak` (B1) | the program leaks 1 MB/s over a 10-minute fault window | metrics, kernel | `brk`/`mmap` growth of about 1 MB/s, steady page faults; nothing slows | C, Go, Python |
| `v4_cold_start` (B6) | the supervisor restarts the worker once under load | kernel, traces | one exec, a burst of page faults and file reads, runtime start-up threads busy; the first requests slow | all with a large runtime start (Java, Node, Python), C as the small case |
| `v4_slab_growth` (B7) | the program, in its own cgroup (memory.high 200 MB), looks up 2 million file names that do not exist | kernel, metrics | memory-cgroup reclaim with slab shrinking while the program's own memory stays flat; `stat` calls at a high rate returning -2 (ENOENT) | C, Go, Python |
| `v4_slow_log_volume` (C6) | each request appends one log line with `O_SYNC` to a file on a volume with 20 ms dm-delay; data path on a fast volume | kernel, traces | request threads in D state inside `write` to the log file; no other I/O on the request path | C, Go, Python |
| `v4_disk_read_errors` (C8) | the program reads a file whose device returns errors for part of its blocks (dm-error/dm-flakey) | logs, kernel | `read` returning -5 (EIO); block completions with an error code | C, Go, Python |
| `v4_conntrack_full` (D7) | a new connection per request through a namespace with a tiny connection-tracking table | kernel, logs | new connections dropped (SYN sent again), a kernel "table full" message; open connections fine | C first (not program-specific) |
| `v4_cache_stampede` (E4) | the client keeps a 256-key cache in front of a 5 ms server; the cache is emptied every 10 s | traces, kernel | bursts of several hundred calls in under a second every 10 s, quiet between; answer times rise inside each burst | C, Go, Python |
| `v4_poison_message` (E9) | one queue item always fails and goes back to the head of the queue | logs, kernel | the consumer busy on CPU on the same item; the same error line written again and again; the queue grows | C, Go, Python |
| `v4_wrong_results` (E14) | the server answers wrong bytes at the same speed; the client counts checksum mismatches | logs, traces | NONE expected (negative control: a kernel-trace agent should answer "normal") | C |
| `v4_kernel_hot_path` (H1) | the program's traffic passes 20,000 netfilter rules added with the fault | kernel | the same socket calls take much longer ON CPU, no sleep inside them; softirq time up | C first (not program-specific) |
| `v4_clock_step` (H5) | the wall clock is stepped under the program | traces | timers early or late, span times inconsistent; not visible on the monotonic trace clock | expected BLOCKED (corrupts the run's own timestamps); checked first |
| `v4_mmap_lock` (J1) | one thread maps and unmaps memory in a tight loop while the workers take page faults | kernel | workers wait on the memory-map lock inside page faults; thousands of `mmap`/`munmap` a second from one thread; requests slower | C, Go, Python |
| `v4_trim_storm` (J2) | each request frees and re-allocates a 1 MB buffer with the allocator's trim threshold at 0 | kernel | about one `madvise(MADV_DONTNEED)` or heap shrink per request, then a burst of page faults; system CPU up | C, Python (glibc `malloc`) |
| `v4_mem_high` (J3) | `memory.high` at 80% of the program's 300 MB working set, no hard limit | kernel, metrics | the program's threads in memory-cgroup reclaim and throttled after allocations; page faults on pages it had; no OOM event | all five; the JVM and Node keep more memory of their own, so their working set is set by their heap |
| `v4_direct_reclaim` (J4) | a neighbour fills host memory to just above the low watermark while the program allocates 1 MB per request | kernel | `mm_vmscan_direct_reclaim_begin/end` inside the program's threads; `kswapd` busy; latency up | all five |
| `v4_accept_herd` (J5) | 32 pre-forked processes wait on one listening socket with `epoll` without `EPOLLEXCLUSIVE` | kernel | about 32 wake-ups per new connection, 31 followed by `accept` -11 (EAGAIN) and a return to `epoll_wait` | C, Python |
| `v4_inotify_limit` (J6) | the program adds an inotify watch per 10th request and never removes it; the watch limit is 2,000 | kernel, logs | `inotify_add_watch` returning -28 (ENOSPC) while disk and memory are free | C, Go, Python, Node (Java skipped: one folder per watch) |
| `v4_udp_drops` (J7) | the server's UDP receive buffer is set to 4 KB while the client sends bursts of 200 datagrams | kernel | datagrams dropped at the socket (receive-buffer drop event); gaps in the sequence numbers; no error, nothing slow | all five |
| `v4_ptrace_attached` (J8) | `strace -f` is attached to the program for the fault window | kernel | every system call followed by a stop (traced state) and a switch to `strace` and back; latency up many times | all five; Java and Node make many more system calls (GC, JIT threads), so they slow down more |
| `v4_flock_contention` (J9) | 4 workers take one `flock` around each request; with the fault the holder sleeps 5 ms inside it | kernel | workers asleep inside `flock`, one holder at a time; no futex waits; requests per second fall to about 200 | C, Go, Python |

Look-alikes to rule out when the blueprints are built (predictions): `v4_mem_high`, `v4_direct_reclaim`,
`svc_mem_cap`, `page_cache_stolen` and `swap_thrash` are all "memory pressure slows the program"; they differ in who
reclaims (the group, the program's own allocation, the OOM killer, other files, swap). `v4_ptrace_attached` and
`v4_audit_overhead` are both "an observer makes every call cost more"; one stops the program, the other does not.
`v4_flock_contention`, `lock_contention` and `v4_stale_lock` are all "waiting for a lock"; they differ in the call
(`flock`, futex, `openat` with O_EXCL) and whether a holder exists.

