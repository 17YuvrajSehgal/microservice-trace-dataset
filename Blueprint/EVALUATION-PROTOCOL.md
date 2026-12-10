# Evaluation protocol for the blueprints and the agent (version 1.0)

Written and frozen on **01-12-2026**, together with the blueprints it evaluates. The blueprints, their tools
and the agent code are frozen at git tag **`blueprints-v1.0`**; every frozen file and its sha256 is listed in
`Blueprint/FROZEN-v1.0.sha256`. This file says which numbers are fair to report, how the held-out test is
built and run, and what may change afterwards. It replaces sections 3 and 5 of `latency/EVALUATION-PLAN.md`
(24-11-2026); that plan's arms (section 4) and scoring scripts (section 6) still apply to agent runs.

## 1. The problem this protocol solves

The tools and blueprints were designed, calibrated and fixed while looking at the same runs we would report
them on. Numbers measured on those runs are **in-sample**: they show that a blueprint can work, not how well it
works on data it has not seen. A fair rate needs runs that played no part in building it.

## 2. What is frozen at `blueprints-v1.0`

| frozen | why |
|---|---|
| `Blueprint/latency/*/` - `blueprint.yaml`, `BLUEPRINT.md`, `RESULTS.md`, `tools/` (65 blueprints) | the rules and the tools under test |
| `Blueprint/select*/` - the selectors (`BLUEPRINT.md`, `tools/`) | they choose the blueprint |
| `Blueprint/agent/*.py` | the agent, its prompts and its leak guard |
| `Blueprint/eval/*.py` | the scorer and the evaluation harness |
| `dataset/catalog/problems.csv`, `runs.csv` | which runs and problems exist, by name |

`git diff blueprints-v1.0 -- Blueprint dataset/catalog` shows any change since the freeze, on any machine.
`sha256sum -c Blueprint/FROZEN-v1.0.sha256` checks the files on disk on a Linux checkout (the hashes are of the
text as git stores it, with Unix line endings; a Windows checkout converts them).

## 3. The development set: everything collected so far

**All 895 runs in `dataset/catalog/runs.csv`** (v2 Sock Shop and Train Ticket, v3 Sock Shop, v4 batches 1 and
2) are the development set. Every number measured on them is reported as **development (in-sample)**, with its
kind named:

| evidence on the development set | kind | why |
|---|---|---|
| a tool finding its own family's runs | in-sample | the tool and its bars were made with those runs in view |
| false alarms after the sweep's fixes (`latency/sweeps/results/FIXES.md`) | in-sample | the fixes were made after seeing those alarms; tool 64's bar was set from the sweep itself |
| false alarms in the first sweep, before any fix | out-of-family | the tools had not seen those families; it is the "before" state |
| blueprints 33-56 on the v4 runs (built and frozen before v4 existed, not changed for it) | out-of-sample | the closest thing to a held-out result we have today |
| blueprints 1-24 on Train Ticket where the rule history shows Sock Shop only | out-of-application | as `EVALUATION-PLAN.md` section 5 level 1 |
| `dataset/preparation/fault_catalog.md` predictions against outcomes | pre-registered | written before collection; wrong ones are kept and reported |
| blueprints 65-74 on the v4 batch-3/4 runs | in-sample | the tools were built and fixed on these runs (section 9, v1.2) |

Each bar's history (set before data / changed after a test / set from the sweep) is in its tool's header.

## 4. The held-out test set

**A run is in the test set only if it is collected after the tag `blueprints-v1.0`.** No other run qualifies.

1. **Decide the collection before collecting.** The list - which problems, which environments, how many runs,
   which settings - is written into section 8 of this file and committed before the first run. Minimum per
   problem and environment: **3 fault runs and 1 healthy twin** (v4), or **3 fault runs plus the normal runs
   of that collection** (applications). The recipes are the frozen ones; only the repeat numbers are new.
2. **Prefer a new setting** where possible (another application, another machine, another load): that tests
   transfer, not only repetition.
3. **Seal the answers.** Ground truth and verification files of test runs are not read by anyone building or
   tuning anything until the tools' and the agent's outputs are recorded and committed.
4. **One pass.** Every frozen tool runs once on every test run (the sweep job, unchanged), and the agent runs
   once per run per model. Nothing in the frozen files changes between the first and the last test run.
5. **Score with the frozen scorer** (`Blueprint/eval/score.py` for the agent; `latency/sweeps/sweep_summary.py`
   for the tools), the same way as on the development set.

## 5. What is scored

- **Tool hit rate:** fault runs of a tool's own problem on which it fires, per environment.
- **Tool false alarms:** runs of other problems, healthy twins and normal runs on which it fires, each one
  classified as on the development set (a real effect of another fault, or a tool error) - by a person who
  records the reason, before any change is made.
- **Blueprint outcome:** confirmed / rejected as the blueprint's own steps decide (e.g. blueprint 41 only
  confirms failed-login messages, blueprint 53 only "the server works longer").
- **Agent diagnosis:** fault type, root-cause service and window, scored by `score.py`; the selector's choice
  of blueprint reported on its own.

## 6. Reporting

Every table has two columns: **development (in-sample)** and **test (held-out)**. A drop from one to the other
is expected and is reported, not explained away. Test numbers are never mixed into development numbers.

## 7. Rules after the freeze

- **During a test nothing frozen changes.** A tool that fails on the test set is reported as failing.
- **A fix makes a new version** (`blueprints-v1.1` and so on, tagged), with its own new held-out set; v1.0's
  test numbers stay as they are.
- **Blueprint text quotes only development numbers.** Numbers from a test set go into `RESULTS.md` after the
  test is reported, never into what the agent reads before it is tested on those runs.
- **The agent never reads ground truth.** `leakguard.py` masks tool output; nothing in the agent opens
  `ground_truth.json` or `verification.json`.
- Every change is listed below with its date and reason.

## 8. Test collections (filled before each collection starts)

(none yet)

## 9. Changes after the freeze

- **01-12-2026, selectors.** Selector D (`select_d`) is renamed `Blueprint/selector/` and is the only selector;
  selectors A, B, C and the first router (`select/`) are removed (git history keeps them; `selector/FINDINGS.md`
  records how they compared). The selector's text and tools are unchanged; only its folder name differs from
  `blueprints-v1.0`.
- **01-12-2026, blueprints v1.1** (tag `blueprints-v1.1`, manifest `Blueprint/FROZEN-v1.1.sha256`).
  - Verdict tools for the blueprints that had none: 1 `cap_check.py`, 3 `dep_lag.py`, 5 a VERDICT line in
    `net_loss.py` (its existing rule). Their yaml calls them in the decisive step. Bars of 1 and 3 come from the
    yaml's words and are checked on the 895-run sweep; a bar re-set from it is in-sample and is said so.
  - One version of every shared tool in every folder: `cpu_hogs.py`, `runq_wait.py`, `net_loss.py` (help text
    and comments only), and `call_fanout.py`, where blueprint 23 now uses the rule blueprint 50 got from the sweep
    (ratio 2.0 and at least 0.5 extra calls, was 1.35).
  - Why: so every container blueprint can be scored without an LLM, and no blueprint runs an older tool.
- **01-12-2026, after the v1.1 tag: blueprints 27-29 slice from the start of the fault.** Their yaml said "a slice
  that starts 30 s after" the suspect time, but their RESULTS.md measured the first 20 s and records the +30 s
  slice as quiet (between two crashes). The 1-32 sweep pilot missed disk_full for this reason. The yaml now says
  to start AT the suspect time; the sweep cuts that slice for them. The tool and its bars are unchanged.
- **10-12-2026, blueprints v1.2** (tag `blueprints-v1.2`, manifest `Blueprint/FROZEN-v1.2.sha256`, 827 files,
  sha256 of the committed content so it is the same on every checkout). Everything that differs from v1.1:
  - **Ten new blueprints, 65-74** (v4 batches 3-4): 65 slow_device and 66 io_cap (`blk_wait.py`), 67
    page_cache_stolen (`cache_steal.py`), 68 swap_thrash (`swap_rate.py`), 69 compound (`compound_check.py`:
    blueprint 1's `cap_check.py` and 45's `conn_rate.py`, unchanged, both must fire), 70 file_scan (`new_paths.py`),
    71 bad_port and 72 wrong_dns (`conn_fail.py`), 73 inode_full (`create_fail.py`), 74 writeback_throttle
    (`dirty_throttle.py`). **All their numbers are in-sample**: the tools were built on the batch-3/4 runs, bars
    set from the mechanism before the first test, then changed after the first test and after the 1079-run sweep
    (each change and its reason in the tool's header). Results: own runs 15/15 for eight, 3/3 swap_thrash (Go only),
    9/15 compound; other runs firing in the 1079-run sweep: 0 for six, 4 (65), 9 (66), 43 (70) - see each
    RESULTS.md. Not run by an agent yet.
  - **Agent:** 96 fault types (the ten new ones, with definitions); `leakguard.py` also masks the v4 injectors'
    helper paths (`/dev/shm/v4_*`, `/mnt/v4*`, `/var/tmp/v4*`) - their names state the fault and reached the agent
    through `openat`; this also closes it for the batch-1/2 problems. Since v1.1 (02-12): the judgement prompt
    (`_JUDGEMENT`, weigh explanations instead of "the blueprint's fault or normal") and the run/trace/work/tools
    folders hidden in tool output.
  - **Since v1.1 from the 1-32 sweep (01-12, in-sample, in the headers):** bars of 1 (`cap_check.py`) and 3
    (`dep_lag.py`) set from the sweep; 4 `mem_pressure.py` no longer overwrites a known pid_ns with 0; 14's lockup
    rule is a NOTE, not a verdict; 15 `ns_silence.py` minimum rate 20 -> 100 events/s. The scorer judges catalog runs
    from the catalog and code_* problems without a source location score n/a. Catalog: 1079 runs, 79 problems.
  - **What the batch-3/4 runs are:** development data for 65-74. For blueprints 1-64 they are new runs collected
    after `blueprints-v1.0`, but they were not registered in section 8 before collection, so they are NOT the
    held-out test set; a result of 1-64 on them may be reported only as out-of-sample, not as the test.
- **10-12-2026, after the v1.2 tag: repo clean-up.** `agentic-rca/` (the retired v1 harness) moved to
  `archive/old-tracks/`. Its leak audit `audit_leakage.py`, which `Blueprint/eval/smoke_pilot.py` runs before agent
  runs, is now `Blueprint/eval/audit_leakage.py` - the same file, only its import path changed - and smoke_pilot's
  import path no longer lists agentic-rca. No tool, bar, blueprint text or agent code changed.
- **10-12-2026, after the v1.2 tag: dataset/preparation/.** The collection tooling, the app submodules, `v4/`
  and `transfer/` moved under `dataset/preparation/`. In `dataset/catalog/runs.csv` only the `recipe_path` column changed
  (the new prefix, 1059 rows; every path checked to exist). No run, verdict, tool, bar or blueprint text changed.
- **10-12-2026, after the v1.2 tag: the old `blueprints/` track archived.** Its `lib/build_ctf_index.py` is byte-identical
  to `Blueprint/eval/build_ctf_index.py`; `eval/build_indexes.sbatch` and two `transfer/` jobs now call that one, and
  `agent/ctf_tool.py` names that path in a comment and two error messages (text only). No tool, bar or blueprint changed.
- **10-12-2026: `dataset-preparation/` merged into `dataset/` as `dataset/preparation/`.** `dataset/catalog/` and
  `dataset/runs.py` did not move; in `runs.csv` only the `recipe_path` prefix changed again (1059 rows, all checked to exist).
