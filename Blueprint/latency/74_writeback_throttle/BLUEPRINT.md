<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a writer held back because the host's dirty-page limit is too low (writeback throttle)

| | |
|---|---|
| Problem class | Storage (page cache) |
| Root cause this blueprint confirms or rejects | The host's dirty-page limits (vm.dirty_bytes or dirty_ratio) are too low for the write rate: once that much is dirty, the kernel makes the writer itself wait inside write() until writeback catches up. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A process that writes a lot without syncing slows down, its writes take far longer, and the device is not the bottleneck.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 1079 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`dirty_throttle.py` counts, per process that wrote in the baseline, how often the kernel made it wait at the dirty limit (the kernel names that writer each time), and its write calls' average time, now and before. A writer always at the limit is not a change; one that never was and now often is, is.

Problems that look similar:

- An I/O limit on the writer (blueprint 66): it waits in fsync, not in write().
- A slow device (blueprint 65): every I/O in the device stack is slower.
- A frozen file system (blueprint 58): waits of seconds, nothing reaching the disk.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `dirty_throttle.py` | Per writer, waits at the dirty limit now and before, and its writes' average time; the verdict | `dirty_throttle.py <baseline_slice> <fault_slice> <secs>` |

`EV='writeback_balance_dirty_pages|syscall_(entry|exit)_(write|pwrite64|writev|pwritev)'`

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
dirty_throttle.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A WRITER IS HELD AT THE DIRTY LIMIT | `VERDICT: A WRITER IS HELD AT THE DIRTY LIMIT ...` | go to `report` Root cause **confirmed** (`writeback_throttle`). |
| `no` | the tool reads NO WRITER HELD AT THE DIRTY LIMIT | `VERDICT: NO WRITER HELD AT THE DIRTY LIMIT ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: writeback_throttle. Copy the VERDICT line. Fix: Restore sensible dirty limits (vm.dirty_ratio / dirty_bytes and their background values); pace or batch the writer, or give it its own device.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 0 other runs fired; healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
