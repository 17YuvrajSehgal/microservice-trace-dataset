# 01-12-2026 decisions

## Sweep of tools 33-64 on all 895 runs, then fixes (details: Blueprint/latency/sweeps/results/FIXES.md)
- Sweep (3 jobs, all 895 runs): 793 false alarms. Each was sorted into a tool that is too loose, an artifact of the
  sweep or the test harness, or a REAL effect of another fault (a lookalike). Only the first kind was fixed.
- Two re-tests on fresh slices (job 2987408: 13 tools x 895 runs; job 2990124: 3 tools x 111 runs). Final:
  50, 60, 63, 64, 47, 42 have 0 false alarms; 41 and 53 have 0 at the blueprint level; 40, 41, 54 find all their own
  runs (my sweep window was wrong for them, not the tools); everything else that fires is a real lookalike, or the v4
  test client's own timer (55).
- Why classify instead of loosening/tightening until 0: an alarm that is a real effect (stress-ng syncing to disk,
  netem jitter reordering packets, a JVM really collecting) is a finding for the blueprint's lookalike list; tuning
  it away would make the tool blind to the mechanism it is built to see.
- Bars changed after the sweep are marked so in each tool header (64's 300/s was set from the sweep itself).
- Known limits kept, not hidden: 36 cannot see the v4 spin loop (2 ms < 5 ms bar); 59 cannot cover Node; 64 cannot
  cover Go or Node; tried and dropped for 40: "same segment resent 3+ times" (every resent segment is seen exactly
  twice in 10 s, blackhole or not).

## Blueprints 57-64 (the v4-only problems)
- Written from the real per-run verdict lines (generator), not by hand: RESULTS.md numbers and yaml prose come from
  one source, so bp_check passes with 0 warnings. Own runs: 57, 58, 60, 61 15/15; 59 12/15; 62 9/9; 63 6/6; 64 9/15.
- fault_catalog §7: outcomes recorded against the pre-registered predictions; listen_overflow's prediction was wrong
  (no SYN drops: connections wait in the accept queue instead).

## Process lessons
- A sweep job must cut each tool's slice the way its blueprint does (window and events), or it tests the job, not
  the tool. Three own-family misses (40, 41, 54) were the sweep's window.
- Something wrote 4 stray bytes ("clau") at the start of a job script on disk between two commits; it broke
  sbatch. Check a job script's first line (`head -c 12 | od -c`) before submitting.

## Blueprints frozen as v1.0; evaluation protocol (dev/test split)
- Why: the tools and blueprints were built, calibrated and fixed on the same 895 runs; numbers on them are
  in-sample. A reviewer would call reporting them as results "testing on the training data".
- `Blueprint/EVALUATION-PROTOCOL.md`: all 895 catalog runs = development set (reported as in-sample, each kind
  named); only runs collected AFTER tag `blueprints-v1.0` = test set; collection list written before collecting;
  ground truth sealed until outputs are committed; one pass, no changes; a fix = a new version with a new test set.
- Frozen: 65 blueprints (yaml, BLUEPRINT.md, RESULTS.md, tools), selectors, agent and eval code, dataset catalog -
  802 files, sha256 in `Blueprint/FROZEN-v1.0.sha256`.
- Already fair today: blueprints 33-56 on v4 (built before v4 existed, unchanged): 8 of 9 carried over.

## Verdict tools for blueprints 1, 3, 5 (blueprints v1.1 work)
- Why: 1, 3, 5, 7 were the first blueprints; their rule lived only in the yaml text and the agent read
  tables, so no tool-only score was possible. From 12 on the rule lives in the tool as a VERDICT line.
- 1: `cap_check.py` runs sched_budget/cpu_hogs/cpu_ceiling and applies the yaml rule (one victim with 20+
  waits >=50 ms, baseline <= 1/5; CPUs idle >= 40% of its waits; ceiling >= 30% below the period).
  3: `dep_lag.py` on sock_lag tables (p50 gap >= 3x and +10 ms, answers >= 20% of baseline, < 20 long CPU
  waits). 5: `net_loss.py` gets a VERDICT line for its existing ONE-PATH rule (bars measured 17-11).
- Bars for 1 and 3 are set from the yaml's words BEFORE the sweep; tools print METRICS so they can be
  re-set from the 895-run sweep without re-running. Any bar set that way is in-sample (say so).
- 7 skipped: packet drops on switch traces, no such problem in our catalog.
- Separate bare-metal blueprints (0, 8-11) are history, not design: to merge into one blueprint per
  problem after the Montreal talk (needs a "scan every thread" mode and a check of event coverage).

## Blueprints 27-29: fault slice from the start of the fault (pilot finding)
- The 1-32 sweep pilot: blueprint 27 missed its own disk_full run. Cause: the yaml told the agent (and so
  the sweep) to slice 30-50 s after the injection; RESULTS.md had measured the first 20 s (mongod aborts at
  about 8 s and 70 s) and already recorded 30-50 s as quiet. The yaml contradicted its own evidence.
- Fix: yaml of 27, 28, 29 says start AT the suspect time; the sweep cuts an extra 20 s slice from the
  injection (error-return exits only) for new_errors. Tool and bars unchanged. Not re-piloted yet (user: run
  nothing until asked).
- Pilot also showed 15 (ns_silence) firing on all three v2 runs (quiet or short-lived processes going to
  0 events/s): expect false alarms there in the sweep.

## Blueprints 1-32 tool sweep: results and fixes (jobs 2994313, 2995686)
- Final (Blueprint/MONTREAL-RESULTS.md 3.3, latency/sweeps/final_1_32.py): own fault runs 308/386 (80%),
  other runs fired 205/25,546 (0.8%). First pass: 297/386 and 286.
- In-sample bar changes (set after seeing the 895 runs, history in each tool header): 1 cap_check
  (MIN_LONG 20->3, MIN_HEADROOM 0.3->0.5), 3 dep_lag (3x/10 ms -> 10x/50 ms), 15 ns_silence (RATE_MIN 20->100;
  45 of 87 false alarms were Train Ticket's openresty idling at 50/s).
- Mistake fixes: 4 mem_pressure let a pid_ns 0 overwrite a known namespace (Sock Shop 0/8 -> 8/8, 0 false
  alarms); 27-29 window (earlier today).
- Tried and rejected: a "lockup of existing threads" verdict for 14 (v4 deadlocks): it matched 14/15 v4
  deadlocks AND 375 other runs (Go/Java runtimes park idle threads the same way); kept as a NOTE for the
  agent. Its earlier window (-5 s) gave 17 false alarms vs 5, same hits: reverted to +20 s.
- Limits, reported not fixed: 2 (strict path 0/16; the modest-share path fires on 111 other runs), 4 on Train
  Ticket (no mm_vmscan events recorded), 14 on v4, 23 (own 1.49-1.64x, 229 other runs >= 1.5x).

## Agent tests, step 1: the agent's labels and the scorer (before any agent run)
- Found: the agent's fault_type list (agent/utils.py FAULT_TYPES) had 28 labels; 54 of the 69 catalog problems
  had NO label the agent could say (even blueprint 1 reports svc_cpu_cap; the list had cpu_throttling). Every such
  answer would have scored wrong. Now 86 labels: every blueprint's fault_type, every outcome-level fault_type,
  every catalog problem name; old labels kept. Each has a one-line definition (from the blueprint title).
- Scorer (eval/score.py): a catalog run is judged from the catalog (problem, fault/healthy/normal, window). Right
  fault type = exact label in accept(problem) = the problem name + its blueprint's fault_type + LEGACY older
  labels; was a substring word list covering 18 problems. v4 healthy twins used to score as faults; v4 "where" is
  the target process or its pid. code_* problems without a known source location no longer crash it.
- Checked on all 895 real ground truths: a perfect answer is detected on every fault run, "normal" is right on
  exactly the 105 healthy twins and 20 normal runs. 0 failures.
- Blueprints 1 and 3: removed the outcome `line:` added today, so the agent can still confirm by the blueprint's
  judgement steps where the verdict tool misses (6 subtle caps); also restores bp_graph's self-test.
