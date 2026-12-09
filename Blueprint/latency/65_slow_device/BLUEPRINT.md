<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a disk whose every I/O got slower (slow device)

| | |
|---|---|
| Problem class | Storage (device) |
| Root cause this blueprint confirms or rejects | The device under a writer (or a layer in its device stack) takes longer for every I/O, so the writer's syncs slow down by the same amount. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Writers that sync to disk slow down together, requests that write wait longer, and the disk does fewer operations a second.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 1079 runs (4 other runs fired). Not run by an agent yet.

## Part 1. Background

`blk_wait.py` takes each process that synced to disk in the baseline and compares its average sync time now and before. If the syncs are several times slower, it asks where the time went: it times every I/O through the device stack (queued on a stacked device until passed down, and issued to the device until done). A slow device shows up there, in the stack, for every I/O - not only this writer's.

Problems that look similar:

- Held back before the device (blueprint 66): the syncs are just as slow, but the device stack is as fast as before.
- A frozen file system (blueprint 58): single waits of seconds with no I/O meanwhile.
- Host disk saturation (blueprint 16): many busy writers share a busy disk; the device is busy, not slow per I/O.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `blk_wait.py` | Per writer, average sync time before and now; per device, each stage's median time; the verdict | `blk_wait.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(fsync|fdatasync)|block_(bio_queue|bio_remap|rq_issue|rq_complete)|sched_switch'`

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
blk_wait.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads THE DEVICE IS SLOW | `VERDICT: THE DEVICE IS SLOW ...` | go to `report` Root cause **confirmed** (`slow_device`). |
| `no` | the tool reads NO SLOW SYNCS | `VERDICT: NO SLOW SYNCS ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: slow_device. Copy the VERDICT line. Fix: Find what slowed the device or its stack (a failing disk, a degraded RAID, a slow network volume, a delay layer) and fix or replace it; move latency-critical writers to another device.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 4 other runs fired; healthy twins quiet. See the limit in RESULTS.md.
- The bars and every later change are in the tool's header, with the reason.
