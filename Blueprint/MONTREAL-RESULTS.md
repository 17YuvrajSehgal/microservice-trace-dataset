# Montreal presentation: how we test the blueprints, and the results

In-house presentation, Thursday 03-12-2026. Written 01-12-2026. **Development results on our own data**: the
blueprints were built and tuned on these same runs, so the numbers show what the method can do, not a
held-out rate (that test is planned in `Blueprint/EVALUATION-PROTOCOL.md`).

## 1. What we test

| | |
|---|---|
| Data | **895 runs, 69 problems** (`dataset/catalog/runs.csv`): Sock Shop (v2, v3), Train Ticket (v2), and the v4 programs in C, Go, Java, Python, Node |
| Blueprints | **65** (`Blueprint/latency/`, frozen as `blueprints-v1.0`), each a step-by-step procedure with its own trace tools |
| Selector | **1** (`Blueprint/selector/`, formerly select_d): picks the blueprint when the problem is unknown |
| Agent | an LLM that follows a blueprint, runs its tools on the kernel trace, and fills a fixed diagnosis form |

## 2. The tests and their metrics

| # | Question | How | Metrics | Status |
|---|---|---|---|---|
| 1 | Do the tools see the problem? | every tool on every run, no LLM | **detection rate** on its own problem's runs; **false-alarm rate** on all other runs | **done** (section 3) |
| 2 | Given the **correct** blueprint, does the agent get it right? | the agent gets the blueprint of the run's real problem (e.g. a slow_db run with blueprint 3) | confirmed (accuracy); right culprit service; right time window | to run |
| 3 | Given a **wrong** blueprint, does it say "not this"? | a blueprint for another problem | correct-rejection rate (without it, a blueprint that always confirms would score 100% on test 2) | to run |
| 4 | Does the **selector** pick the right blueprint? | the selector alone, no hint | routing accuracy, top-1 and top-3; a confusion table (what it picked instead); on healthy and normal runs, "no fault" | to run |
| 5 | **End to end**: selector, then its blueprint | the realistic use | final diagnosis accuracy: problem type, culprit, window | to run |
| 6 | Do blueprints help? | the same agent with **no** blueprint | the metrics of test 2 and 5, side by side | to run |
| 7 | What does it cost? | all agent tests | tokens, minutes and tool calls per diagnosis | to run |
| + | How stable is the agent? | about 30 runs done twice | share of runs with the same answer both times | to run |

Every result is broken down by environment (Sock Shop, Train Ticket, v4 per language) and by problem category.

## 3. Results we have now

### 3.1 The tools (test 1): blueprints 33-64 on all 895 runs

From the sweep of 30-11 and the two re-tests of 01-12 (`Blueprint/latency/sweeps/results/`). "Own runs found"
counts fault runs of the blueprint's own problem; the last column counts runs of all other problems.

| # | blueprint | own runs found: Sock Shop | own runs found: v4 (5 languages) | healthy/normal runs that fired | other problems' runs that fired |
|---|---|---|---|---|---|
| 33 | cpu_weight | 8/8 | - | 0 | 6 of 762 (0.8%) |
| 34 | port_scan | 5/5 | 15/15 | 0 | 0 of 750 (0.0%) |
| 35 | code_thread_leak | 5/5 | 12/12 | 0 | 12 of 753 (1.6%) |
| 36 | code_spin_loop | 5/5 | 0/15 | 0 | 35 of 745 (4.7%) |
| 37 | code_large_payload | 5/5 | - | 0 | 0 of 765 (0.0%) |
| 38 | code_regex_backtrack | 5/5 | - | 0 | 35 of 745 (4.7%) |
| 39 | rt_hog | 5/5 | 15/15 | 0 | 9 of 750 (1.2%) |
| 40 | mtu_blackhole | 5/5 | - | 0 | 12 of 765 (1.6%) |
| 41 | login_bruteforce | 5/5 | - | 0 | 111 of 765 (14.5%) (0 at the blueprint level (none is about logins)) |
| 42 | unexpected_exec | 5/5 | - | 0 | 0 of 765 (0.0%) |
| 43 | code_ctxswitch_storm | 5/5 | - | 0 | 5 of 765 (0.7%) |
| 44 | slow_reader | 5/5 | 15/15 | 0 | 0 of 750 (0.0%) |
| 45 | code_conn_churn | 5/5 | 15/15 | 0 | 11 of 750 (1.5%) |
| 46 | net_reorder | 5/5 | - | 0 | 16 of 765 (2.1%) |
| 47 | code_fd_leak | 5/5 | 15/15 | 0 | 0 of 750 (0.0%) |
| 48 | code_zombie_procs | 5/5 | 9/9 | 0 | 0 of 756 (0.0%) |
| 49 | code_blocking_wait | 5/5 | - | 0 | 1 of 765 (0.1%) |
| 50 | code_chatty_calls | 5/5 | - | 0 | 0 of 765 (0.0%) |
| 51 | net_latency | 5/5 | - | 0 | 26 of 765 (3.4%) |
| 52 | dns_delay_jvm | 5/5 | - | 0 | 10 of 765 (1.3%) |
| 53 | slow_query | 5/5 | - | 0 | 44 of 765 (5.8%) (0 at the blueprint level (all say the server waits)) |
| 54 | code_rate_limit | 5/5 | - | 0 | 23 of 765 (3.0%) |
| 55 | code_unbounded_queue | 5/5 | - | 1 | 11 of 765 (1.4%) |
| 56 | syn_flood | 5/5 | 15/15 | 0 | 8 of 750 (1.1%) |
| 57 | fsync_storm | - | 15/15 | 0 | 7 of 755 (0.9%) |
| 58 | io_stall | - | 15/15 | 0 | 0 of 755 (0.0%) |
| 59 | listen_overflow | - | 12/15 | 0 | 0 of 755 (0.0%) |
| 60 | crash_loop | - | 15/15 | 0 | 0 of 755 (0.0%) |
| 61 | retry_storm | - | 15/15 | 0 | 0 of 755 (0.0%) |
| 62 | gc_pause | - | 9/9 | 0 | 11 of 761 (1.4%) |
| 63 | db_deadlock | - | 6/6 | 0 | 0 of 764 (0.0%) |
| 64 | slow_consumer | - | 9/15 | 0 | 0 of 755 (0.0%) |

**All 32 tools:** 330 of 354 own fault runs found (93%); 393 of 24261 runs of other problems fired (1.6%).

Reading the false alarms: after the fixes, **none is a tool error**. They are real effects of other faults
(netem jitter really reorders packets, stress-ng really syncs to disk, a JVM under a memory cap really
collects garbage), written into each blueprint as lookalikes, or the v4 test client's own timer (55). For 41 and
53 the blueprint's next step rejects them. Before the fixes the same tools fired 793 times; every alarm was
classified and the causes are in `sweeps/results/FIXES.md`.

Known limits: 36 cannot see the v4 spin loop (2 ms busy-wait, under its 5 ms bar); 59 does not cover Node; 64
does not cover Go or Node.

### 3.2 Transfer to new programs (the closest to a held-out result)

Blueprints 33-56 were built on Sock Shop and frozen **before the v4 programs existed**. Unchanged, they found the
same problem in the five v4 languages for **8 of 9** shared problems (port scan, thread leak, rt_hog, slow reader,
connection churn, fd leak, zombies, SYN flood); the spin loop (36) is the miss. Blueprint 4 (memory cap) also
found v4's memory-cap runs unchanged.

### 3.3 The tools (test 1): blueprints 1-32 on all 895 runs

Sweep job 2994313 (01-12-2026, 2 h 15 min, all 895 runs, no failures), plus a re-run of blueprint 4 (job 2995686)
and re-scoring of 1, 3 and 15 from the saved tool lines (`latency/sweeps/final_1_32.py`). Blueprints v1.1.
Not here: 7 (packet drops on switch traces; no such problem in our data) and 0, 8-10 (bare-metal hosts).

| # | blueprint | own runs found: Sock Shop / Train Ticket / v4 | other problems' runs that fired | note |
|---|---|---|---|---|
| 1 | svc_cpu_cap | 5/8 / 5/8 / 15/15 | 14 of 859 (1.6%) | in-sample bars. Misses: 3 Sock Shop 'subtle' caps (CPUs busy) and 3 Train Ticket 'subtle' caps (above one core). Alarms: rt_hog (a real-time hog leaves other CPUs idle) |
| 2 | noisy_neighbor | 0/8 / 0/8 / - | 10 of 879 (1.1%) | **limit**: the tool's strict path only. Its 'new CPU user, machine not full' path finds all 16 but also fires on 111 other runs; needs the agent |
| 3 | slow_db | 11/11 / 2/11 / - | 24 of 873 (2.7%) | in-sample bars. Train Ticket misses: the slow DB cuts answers by 95%+, or the baseline is a 5 s long-poll |
| 4 | svc_mem_cap | 8/8 / 0/8 / 15/15 | 0 of 859 (0.0%) | Train Ticket 0/8 is a **data limit**: its traces have no reclaim events |
| 5 | svc_net | 5/5 / 5/5 / - | 0 of 885 (0.0%) | one path drops (svc_net) |
| 5 | svc_net (host-wide) | 8/8 / 8/8 / - | 0 of 879 (0.0%) | host-wide drops (anomaly_net) |
| 6 | conn_pool_exhaustion | 5/5 / 5/5 / - | 6 of 885 (0.7%) |  |
| 11 | priority_inversion | 10/10 / 10/10 / 11/24 | 27 of 843 (3.2%) | v4 11/24: not looked into yet |
| 12 | fd_exhaustion | 5/5 / 5/5 / - | 14 of 885 (1.6%) |  |
| 13 | fork_storm | 5/5 / 5/5 / - | 9 of 885 (1.0%) |  |
| 14 | deadlock | 5/5 / 5/5 / 0/15 | 5 of 865 (0.6%) | v4 0/15 is a **limit**: the v4 deadlock locks existing pool threads, which idle Go/Java runtimes also do (a NOTE, not a verdict) |
| 15 | dependency_outage | 10/10 / 5/5 / - | 42 of 880 (4.8%) | in-sample bar. Alarms: processes that really go silent in other faults (toxiproxy, the load generator, crashing mongod) |
| 16 | anomaly_disk | 5/5 / 5/5 / - | 0 of 885 (0.0%) |  |
| 17 | event_loop_block | 10/10 / - / - | 0 of 885 (0.0%) |  |
| 18 | resource_abuse | 5/5 / 5/5 / - | 0 of 885 (0.0%) |  |
| 19 | data_exfiltration | 5/5 / 5/5 / - | 0 of 885 (0.0%) |  |
| 20 | nagle_delayed_ack | 5/5 / 5/5 / - | 0 of 885 (0.0%) |  |
| 21 | dns_delay | 8/10 / - / - | 0 of 885 (0.0%) | dns_delay 5/5 + dns_delay_jvm 3/5 |
| 22 | error_storm | 8/8 / 8/8 / - | 0 of 879 (0.0%) |  |
| 23 | code_n_plus_one | 0/6 / - / - | 0 of 889 (0.0%) | **limit**: own runs rise 1.49-1.64x calls per request; 229 other runs rise 1.5x or more |
| 24 | code_unbounded_cache | 5/5 / - / - | 0 of 890 (0.0%) |  |
| 25 | code_lock_contended | 13/13 / - / - | 25 of 882 (2.8%) | same tool as 30; counts code_lock_contended and db_table_lock both as own |
| 26 | svc_cpuset | 5/5 / - / - | 1 of 890 (0.1%) |  |
| 27 | disk_full | 5/5 / - / - | 0 of 890 (0.0%) |  |
| 28 | port_exhaustion | 5/5 / - / - | 0 of 890 (0.0%) |  |
| 29 | pid_limit | 5/5 / - / - | 0 of 890 (0.0%) |  |
| 30 | db_table_lock | 13/13 / - / - | 25 of 882 (2.8%) | same tool as 25 |
| 31 | slow_client | 5/5 / - / - | 0 of 890 (0.0%) |  |
| 32 | net_bandwidth | 5/8 / - / - | 3 of 887 (0.3%) |  |

**All 30 results:** 308 of 386 own fault runs found (80%); 205 of 25,546 runs of other problems fired (0.8%).
The first pass, before the fixes below, was 297 of 386 and 286.

What changed after the first pass, and how to read it:
- **In-sample** (bars set after seeing these runs): 1 (`cap_check.py`), 3 (`dep_lag.py`), 15 (`ns_silence.py`,
  20 -> 100 events/s). Each tool's header holds the old and new bar and why.
- **Fixes of mistakes, not of bars:** 4 (`mem_pressure.py` let a 0 overwrite a known container; Sock Shop 0/8 ->
  8/8) and 27-29 (their yaml said to slice 30 s after the fault, but their own evidence was the first 20 s).
- **Limits, reported as they are:** 2 (needs the agent's judgement), 4 on Train Ticket (no reclaim events in
  those traces), 14 on v4 (looks like idle runtimes), 23 (no bar separates it).
- 1 and 3 numbers come from re-scoring the saved METRICS lines; 15 from its saved verdict lines. A re-run of the new
  tools can differ by a few runs (3 picks its victim with the old bar; 15 only sees the namespace it named).
- Blueprint 23 now uses blueprint 50's `call_fanout.py` (one version of each tool everywhere, v1.1); that is why
  it fell from its earlier sweep.

### 3.4 Pre-registered predictions

`dataset-preparation/fault_catalog.md` holds, for every problem, the predicted signal, written before collection. For the v4-only
problems: as predicted for fsync storm, crash loop, retry storm, I/O stall, GC pressure (Java, Go) and memory cap;
**wrong for listen overflow** (no packet drops; connections wait in the accept queue instead); database deadlock
and slow consumer turned out kernel-visible where the prediction was cautious.

## 4. Agent tests (2-7): plan for this week

**Size** (one fault run per problem and environment, about 195, plus healthy and normal runs):

| test | agent runs |
|---|---|
| 2 correct blueprint | about 195 |
| 3 wrong blueprint (one per problem) | about 70 |
| 4 + 5 selector, end to end | about 195 + 40 healthy/normal |
| 6 no blueprint | about 195 (can be dropped if time is short) |
| total | **about 700**, about 10-15 GPU-hours on 2-3 GPUs |

**Before any agent run:**
- build the per-run trace index for the v3 and v4 runs (the agent reads traces through it; only v2 has one):
  one CPU job;
- check that Trillium's GPU side can read `/scratch` (the 9 TB of traces cannot move to Nibi);
- decide the model (a local Qwen is free and fits 700 runs; an API model costs credits).

**Scripts:** `Blueprint/eval/eval_one.py` (one agent run, with or without a blueprint), `Blueprint/selector/run_selector.sh`,
the scorers `Blueprint/eval/score.py` and `Blueprint/selector/select_score.py`.

## 5. What to say about these numbers

- They are **development** numbers: the tools were built and fixed on these runs. Good for showing the method;
  the held-out rate comes from the next collection (`EVALUATION-PROTOCOL.md`).
- The strongest single result is the **transfer** in 3.2: rules built on one application worked unchanged on new
  programs in five languages.
- Blueprints 0 and 8-11 were built on a partner's traces (under NDA) and are not tested on our data here.
