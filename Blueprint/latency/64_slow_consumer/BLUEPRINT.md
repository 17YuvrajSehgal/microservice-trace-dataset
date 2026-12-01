<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a consumer that has fallen behind its producer (slow consumer)

| | |
|---|---|
| Problem class | Application (in-process queue) |
| Root cause this blueprint confirms or rejects | A consumer thread becomes slower than its producer, so its queue never empties: it never waits for work, the producer never needs to wake it, and the queue and every item's wait grow. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Work items wait longer and longer while the program's threads keep running, or memory grows with a queue inside the program.

**Status.** Calibrated on its own v4 runs (9 of 15 found, healthy twins quiet) and swept on all 895 runs (v2, v3, v4). Not run by an agent yet.

## Part 1. Background

`hand_off.py` reads who wakes whom. While a consumer keeps up, it empties its queue and sleeps, and the
producer wakes it for each item. When the consumer falls behind, the queue is never empty, so the
wake-ups stop while both threads keep running.

| | this fault | normal |
|---|---|---|
| producer -> consumer wake-ups per second | **0.0-3.1** | 500 |
| both threads still running | yes | yes |

Problems that look similar:

- A consumer that stopped (queue_backlog): the wake-ups stop, but the consumer does not run either.
- Less load: the producer slows down too.
- Go and Node are not covered: no thread-to-thread hand-off to see.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `hand_off.py` | Per pair of threads in one process, wake-ups per second before and now, and whether both still run; the verdict | `hand_off.py <baseline_slice> <fault_slice> <secs>` |

`EV='sched_waking|sched_switch'`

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
hand_off.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A CONSUMER HAS FALLEN BEHIND ITS PRODUCER | `VERDICT: A CONSUMER HAS FALLEN BEHIND ITS PRODUCER ...` | go to `report` Root cause **confirmed** (`slow_consumer`). |
| `no` | the tool reads NO STALLED HAND-OFF | `VERDICT: NO STALLED HAND-OFF ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: slow_consumer. Copy the VERDICT line. Fix: Make the consumer faster or add consumers; bound the queue so the producer slows down instead of piling up work.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 15**; healthy twins quiet; reversed quiet.
- **On all 895 runs:** 0 false alarms on the other runs (after the fix in its tool header); healthy twins quiet. Go and Node runs are not found (a known limit).
- The bars and every later change are in the tool's header, with the reason.
