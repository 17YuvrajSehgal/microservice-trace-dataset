<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: two faults at once: a CPU cap and a new connection for every call

| | |
|---|---|
| Problem class | Compound (CPU + connections) |
| Root cause this blueprint confirms or rejects | Two known problems are present together: a CPU quota holds a service back AND its client opens a new connection for every call. Each needs its own fix. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** One cause has been found, but the symptom looks bigger or odder than that cause alone explains.

**Status.** Calibrated on its own v4 runs (9 of 15 found, healthy twins quiet) and swept on all 1079 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`compound_check.py` runs two tools unchanged, each with its own bars: `cap_check.py` (blueprint 1, a CPU cap on one service) and `conn_rate.py` (blueprint 45, a new connection for every call). It names this fault only when both fire. One alone is that blueprint's fault. The lesson for the procedure: after the first cause is found, keep looking. One cause can also hide the other: a CPU cap slows the very connection churn that blueprint 45 measures, so read the second tool's numbers, not only its verdict.

Problems that look similar:

- Only a CPU cap (blueprint 1).
- Only connection churn (blueprint 45).
- A busy CPU from a noisy neighbour (blueprint 2): waits, but the CPUs are not idle.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `compound_check.py` | Runs cap_check.py and conn_rate.py on the same slices; both verdicts and the combined one | `compound_check.py <baseline_slice> <fault_slice> <secs>` |

`EV='sched_switch|sched_waking|sched_wakeup|net_dev_queue'`

## Part 3. Procedure

The commands are suggestions that worked on the labelled runs. Change them when the trace needs it.

### Step 1. Know the date, when the trace starts and ends, and whether it is healthy. (`check_trace`)

```
idx_summary.py $TRACE
```

Read from the output: `day`, `trace_start`, `trace_end`, `duration_s`, `lost_events`. Next: `orient`.

### Step 2. Pick a suspect time and a baseline time, 20 s each. (`orient`)

```
idx_summary.py $TRACE --rate 10
```

The last table is the trace data written per 10 s. If you were given a suspect time, take a slice that starts 30 s after it.
The baseline slice is the same length, 40 s before the suspect time, with the same traffic. Both must lie inside the trace.

Write down: `fault_time` (start of the suspect slice, HH:MM:SS), `base_time` (start of the baseline slice, HH:MM:SS).

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `times_chosen` | both times are chosen |  | go to `measure` |

### Step 3. Run the tool on the two slices. (`measure`)

```
extract_slice.sh $TRACE <day> <base_time> 20 $WORK/b.txt $EV
extract_slice.sh $TRACE <day> <fault_time> 20 $WORK/f.txt $EV
compound_check.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads TWO FAULTS AT ONCE | `VERDICT: TWO FAULTS AT ONCE ...` | go to `report` Root cause **confirmed** (`compound`). |
| `no` | the tool reads NOT BOTH | `VERDICT: NOT BOTH ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: compound. Copy the VERDICT line. Fix: Fix both: raise or remove the CPU quota on the service, and make the client reuse its connections (keep-alive, a pool).

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 0 other runs fired; healthy twins quiet. See the limit in RESULTS.md.
- The bars and every later change are in the tool's header, with the reason.
