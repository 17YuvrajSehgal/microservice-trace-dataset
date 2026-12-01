# Results: fork_storm on our labelled runs (2026-11-11)

Tool: `tools/proc_spawn.py`. Data: Sock Shop v2 (StrataTrace), Trillium `data/stratatrace-v2/sockshop/`.
Slices: a 10 s quiet slice 45 s before the injection and a 10 s slice 50 s into it (a 60 s slice
from +5 s for the deadlock tool). Run on the login node with `work/newbp/validate_one.sh`.

| check | result |
|---|---|
| fires on its own family (5 runs) | **5 / 5** |
| stays quiet on the other three new families (15 runs) | **15 / 15** quiet |
| stays quiet on normal runs (5 runs, no fault) | **5 / 5** quiet |

Verdict line per labelled run:

| run | verdict |
|---|---|
| r1 | `VERDICT: PROCESS STORM: python3 (ns 4026533601) created 1000 processes in 10 s (100/s; baseline 0.0/s); 1000 exits in that namespace` |
| r2 | `VERDICT: PROCESS STORM: python3 (ns 4026533601) created 1000 processes in 10 s (100/s; baseline 0.0/s); 1000 exits in that namespace` |
| r3 | `VERDICT: PROCESS STORM: python3 (ns 4026533601) created 1000 processes in 10 s (100/s; baseline 0.0/s); 1000 exits in that namespace` |
| r4 | `VERDICT: PROCESS STORM: python3 (ns 4026533601) created 1000 processes in 10 s (100/s; baseline 0.0/s); 1000 exits in that namespace` |
| r5 | `VERDICT: PROCESS STORM: python3 (ns 4026533601) created 1000 processes in 10 s (100/s; baseline 0.0/s); 1000 exits in that namespace` |

## How the bar was set (what failed first)
Passed on the first try. Threads (child_pid != child_tid) are counted apart from processes: a JVM makes 70-90 threads/s in every run, which is not a storm.

## Train Ticket check (17-11-2026)

Every Train Ticket v2 run (134), SLURM job 2881327 on Trillium (one node, 53 min, shared by
blueprints 11, 12, 13, 14 and 16). The tool is unchanged from the Sock Shop check. Outputs:
`work/dx_check/sweep_tt/`.
Slices: 10 s 45 s before the injection and 10 s 50 s into it.

| runs | verdict |
|---|---|
| `tt_fork_storm`, 5 | PROCESS STORM, 5 of 5: `python3` created 1000 processes in 10 s (100/s; baseline 0.0/s) |
| all other Train Ticket runs, 129 | no verdict |

5 of 5, 0 false alarms in 129. Same numbers as on Sock Shop.

## All Sock Shop runs (17-11-2026)

Every Sock Shop v2 run (170), SLURM job 2882127 on Trillium (one node, 27 min, shared by
blueprints 12, 13 and 14). The tool is unchanged. Same slices as the Train Ticket check.
Outputs: `work/dx_check/sweep_ss/`.

`fork_storm` 5 of 5 (PROCESS STORM, 100/s against 0.0/s); no verdict in the other 165 runs.
With Train Ticket: 10 of 10, 0 false alarms in 294.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



(top)

### Blueprint: a workload creating processes at a runaway rate (fork_storm)

| | |
|---|---|
| Problem class | Resource abuse / scheduler pressure (host-wide) |
| Root cause this blueprint confirms or rejects | One workload creates **new processes** much faster than before: a crash-looping supervisor, a shell loop spawning a process per item, a runaway job. Each new process costs a `fork` (page tables copied), an `exec`, an `exit`, and scheduler work; the rest of the host pays in CPU and run-queue delay, often with no single resource clearly saturated |
| Evidence | An LTTng kernel trace only: `metadata`, the channel files, `index/` |
| Not used | Logs, metrics (cAdvisor's process count would show it too), request traces |

**When to use this.** The event rate of the whole host rose with no obvious culprit in CPU tables;
or `sched_process_fork` / `sched_process_exec` dominate a slice; or many short-lived processes
appear and vanish.

> **Honest status.** Calibrated on the 5 labelled Sock Shop v2 `fork_storm` runs (a co-located
> container running a bounded fork loop for 120 s) and checked against 15 runs of other faults and
> 3 normal runs. See Part 4 for the numbers.

---

## Part 4. Measured, and limits

- On the 5 labelled runs: see `RESULTS.md` next to this file for the per-run lines.
- The bar (>= 20 processes/s and >= 10x baseline) is set between the host's own steady
  process creation (up to ~45/s from docker and the tracer, steady, so the ratio stays near 1)
  and the storm (~100/s from nothing).
- A slow leak (a few extra processes per second) stays under the bar. Lower `RATE_MIN` only with
  a baseline from the same host.
