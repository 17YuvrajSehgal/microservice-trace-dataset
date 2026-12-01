# Results: dependency_outage on our labelled runs (2026-11-11)

Tool: `tools/ns_silence.py`. Data: Sock Shop v2 (StrataTrace), Trillium `data/stratatrace-v2/sockshop/`.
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
| r1 | `VERDICT: SERVICE FROZEN: ns 4026532822 (app) went from 406/s to 0.0 events/s with no process exit: its processes still exist but are never scheduled - paused or stopped, not crashed; affected (rate fell by half or more): 4026533815 (java) x0.38, 4026533389 (java) x0.40, 4026533886 (mysqld) x0.41` |
| r2 | `VERDICT: SERVICE FROZEN: ns 4026532822 (app) went from 383/s to 0.0 events/s with no process exit: its processes still exist but are never scheduled - paused or stopped, not crashed; affected (rate fell by half or more): 4026533815 (java) x0.40, 4026533389 (java) x0.41, 4026533886 (mysqld) x0.42` |
| r3 | `VERDICT: SERVICE FROZEN: ns 4026532822 (app) went from 392/s to 0.0 events/s with no process exit: its processes still exist but are never scheduled - paused or stopped, not crashed; affected (rate fell by half or more): 4026533815 (java) x0.43, 4026533886 (mysqld) x0.44, 4026533389 (java) x0.44` |
| r4 | `VERDICT: SERVICE FROZEN: ns 4026532822 (app) went from 324/s to 0.0 events/s with no process exit: its processes still exist but are never scheduled - paused or stopped, not crashed; affected (rate fell by half or more): 4026533886 (mysqld) x0.42, 4026533815 (java) x0.43, 4026533389 (java) x0.46` |
| r5 | `VERDICT: SERVICE FROZEN: ns 4026532822 (app) went from 347/s to 0.0 events/s with no process exit: its processes still exist but are never scheduled - paused or stopped, not crashed; affected (rate fell by half or more): 4026533886 (mysqld) x0.42, 4026533815 (java) x0.46, 4026533389 (java) x0.48` |

## How the bar was set (what failed first)
Passed on the first try. The paused service drops to exactly 0 events; the callers keep 37-87% of their rate, so the 1% bar has wide margins on both sides.

## Full check on all v2 runs (tool only, 17-11-2026)

`ns_silence.py` on all 304 runs (10 s baseline 40 s before the injection, 10 s fault slice
30 s after it; SLURM job 2877661, one node, 52 min). Then `freeze_moment.py` on the 95 runs
where it fired (one 80 s scheduling slice; job 2878303, 25 min). Outputs:
`work/dx_check/sweep_dq/*.sil.out`, `work/dx_check/sweep_frz/`.

| runs | `ns_silence.py` | `freeze_moment.py` on the named namespace |
|---|---|---|
| `dependency_outage`, Sock Shop, 5 | 5 SERVICE FROZEN (`app`, 631-824 events/s to 0) | 5 FROZEN: 19-25 threads within 0.1-1.5 ms, 13-21 woken from sleep |
| `dependency_outage`, Train Ticket, 5 | 5 SERVICE FROZEN (JVM, 281-320/s to 0) | 5 FROZEN: 90-105 of 97-118 threads within 0.4-0.5 ms, 63-71 woken from sleep |
| `queue_backlog`, Sock Shop, 5 | 5 SERVICE FROZEN (`java`, 271-361/s to 0) | 5 FROZEN: 141-143 threads within 0.7-1.7 ms, 121-133 woken from sleep |
| other Sock Shop runs, 159 | 12 false alarms: `error_storm` 5, `fd_exhaustion` 4, `svc_mem_cap` 3 | 9 NO FREEZE MOMENT, 3 EXITED (`java` killed by the memory limit, 67 thread exits) |
| other Train Ticket runs, 129 | 68 false alarms (idle `openresty` 85/s, `toxiproxy`, helpers that ended; 3 are normal runs) | 66 NO FREEZE MOMENT, 2 EXITED |
| 1 run | no result (`anomaly_mem_subtle_steady_r3`) | |

So the two steps together: 15 of 15, 0 false alarms in 288 other runs.

`freeze_moment.py` rule history: the first rule (80% of at least 3 threads in a 50 ms sweep)
called an idle `toxiproxy` frozen in 3 of the 80 runs. The rule now also needs 3 threads
woken from 1 s or more of sleep. Run on every namespace instead of the named one, it still
calls `toxiproxy` frozen in 3 Train Ticket runs (7 threads, 3-4 woken); real freezes wake 13-133.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



(top)

### Blueprint: a service that stopped running (dependency_outage)

| | |
|---|---|
| Problem class | Availability (a dependency is down or frozen) |
| Root cause this blueprint confirms or rejects | One container's processes **stop being scheduled at all**: paused (`docker pause`, a cgroup freezer, `SIGSTOP`), or dead. Its callers then wait on connections that never answer, time out and retry, so they slow down too |
| Evidence | An LTTng kernel trace with the container context (`pid_ns`) |
| Not used | Logs (they would show the timeouts), request traces (they would point at the callee) |

**When to use this.** Requests fail or time out; several services slow at once; nothing burns
CPU, disk or network. The question is: **who went quiet?**

> **Honest status (updated 17-11-2026).** Calibrated on the 5 labelled Sock Shop v2
> `dependency_outage` runs (`payment` paused with `docker pause` for 120 s). It also covers
> `queue_backlog` (the queue consumer paused the same way). Checked on all 304 v2 runs of both
> applications: the two steps together find 15 of 15 frozen containers with 0 false alarms.
> **Step 3 alone is not enough**: silence alone fires on 80 other runs (Part 4), so Step 3b
> is required.

---

## Part 1. Background

Every running thread produces kernel events (it is scheduled in and out, it makes system calls).
A **paused** container's threads are never scheduled, so **no event at all carries its
namespace**. That silence is the signature: measured on run r1, the paused `payment` service
went from 3,441 events in 10 s to **exactly 0**, while its callers fell to about half.

The tool also tells "paused" from "died": a dead container shows `sched_process_exit` events
first (and, if it restarts, new `exec`s).

| Lookalike | What the trace shows | How it differs |
|---|---|---|
| **frozen / paused service (this)** | one namespace drops to 0 events, no exits | — |
| a crash | the namespace's processes exit (`sched_process_exit`), maybe restart | exits present - the tool says SERVICE GONE |
| fd_exhaustion (`12`) | EMFILE, then a restart loop | errors and restarts, not silence |
| deadlock (`14`) | the process still produces events; some threads stuck in futex | not silent |
| slow dependency (`3`) | the callee is busy and answers late | the callee is active, not silent |
| a service with no traffic | low rate before and after | the bar needs >= 20 events/s before |

---

## Part 4. Measured, and limits

- Per-run lines on the labelled runs and the controls: `RESULTS.md` next to this file.
- **Full check, 17-11-2026 (all 304 runs).** `ns_silence.py` finds the frozen container in
  15 of 15 runs (`dependency_outage` on both applications, `queue_backlog`). It also reports a
  frozen service on 80 other runs: 12 on Sock Shop and 68 on Train Ticket (idle `openresty`
  and `toxiproxy`, helper processes that ended between the two slices, traffic that
  collapsed). `freeze_moment.py` on the named namespace keeps the 15 (19-143 threads within
  0.1-1.7 ms, 13-133 of them woken from sleep), calls 5 "exited" and rejects 75.
- **`freeze_moment.py` must be given the namespace from Step 3.** Run on every namespace it
  still calls an idle `toxiproxy` frozen in 3 Train Ticket runs (7 threads, 3-4 woken from
  sleep): a small Go program wakes all its threads now and then by itself.
- **The trace cannot tell `queue_backlog` from `dependency_outage`.** Accepted connections do
  not help (0-1 in 10 s for both; connections are kept open).
- Needs the container context (`pid_ns`). On a bare-metal box, run it per process name instead
  (not built yet).
- A service that idles legitimately (no traffic at all) can look silent; the bar (>= 20
  events/s before) keeps quiet services out.
