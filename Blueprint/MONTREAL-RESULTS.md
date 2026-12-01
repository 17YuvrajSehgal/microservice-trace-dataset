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

### 3.3 Blueprints 1-32

Their tools were swept on the v2 runs when they were built; per-blueprint numbers are in each folder's
`RESULTS.md`. They have not been run on the v3 and v4 runs yet (optional before Thursday; one CPU job).

### 3.4 Pre-registered predictions

`fault_catalog.md` holds, for every problem, the predicted signal, written before collection. For the v4-only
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
