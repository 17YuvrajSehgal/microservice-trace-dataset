<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a writer whose I/O is held back by a limit before the device (I/O cap)

| | |
|---|---|
| Problem class | Storage (cgroup I/O limit) |
| Root cause this blueprint confirms or rejects | An I/O limit on the writer's cgroup (io.max) lets only a few of its I/Os through per time slice; the rest wait above the block layer, so its syncs slow down while the device stays fast. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** One writer's syncs slow down while other users of the same disk do not, and the disk itself is no slower.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 1079 runs (9 other runs fired). Not run by an agent yet.

## Part 1. Background

`blk_wait.py` (the same tool as blueprint 65) compares each writer's average sync time now and before, then times every I/O through the device stack. A limit on the writer's cgroup holds its I/O back before the block layer sees it: the device stack is as fast as before, and only fewer of the writer's I/Os arrive. Many syncs still pass at once and the others wait out the limit's time slice, so look at the average, not the median.

Problems that look similar:

- A slow device (blueprint 65): every I/O in the device stack is slower too.
- A frozen file system (blueprint 58): waits of seconds, nothing reaching the disk.
- A writer held at the dirty-page limit (blueprint 74): it waits in write(), not in fsync.
- CPU starvation one step away (blueprints 8, 39): the threads that complete the writer's I/O cannot get a CPU, so its syncs also wait blocked while the device stays fast. Rule out CPU starvation on the host before calling an I/O limit.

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
| `yes` | the tool reads I/O IS HELD BACK BEFORE THE DEVICE | `VERDICT: I/O IS HELD BACK BEFORE THE DEVICE ...` | go to `report` Root cause **confirmed** (`io_cap`). |
| `no` | the tool reads NO SLOW SYNCS | `VERDICT: NO SLOW SYNCS ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: io_cap. Copy the VERDICT line. Fix: Check the writer's cgroup I/O limit (io.max, or the container's blkio settings) and raise or remove it; if the limit is wanted, batch the syncs.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 9 other runs fired; healthy twins quiet. See the limit in RESULTS.md.
- The bars and every later change are in the tool's header, with the reason.
