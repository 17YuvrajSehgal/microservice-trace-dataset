<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a disk writer whose writes stop for seconds at a time (I/O stall)

| | |
|---|---|
| Problem class | Storage (write path) |
| Root cause this blueprint confirms or rejects | The file system or device under a writer stops taking writes for seconds (a frozen file system, a hanging device, a failing path); its writes and syncs wait that long and it sends nothing to the disk meanwhile. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A writer stops for seconds at a time and then goes on, or requests hang in bursts while the disk shows gaps with no I/O.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 895 runs (v2, v3, v4). Not run by an agent yet.

## Part 1. Background

`io_freeze.py` looks at every process that wrote to the disk in the baseline (5+ block requests per
second) and finds writes or syncs that waited 1 s or more. A frozen file system makes a writer that
normally waits milliseconds wait seconds, with nothing reaching the disk meanwhile.

| | this fault | normal |
|---|---|---|
| writes or syncs of 1 s or more in 20 s | **3** | 0 |
| the longest | **2.03-2.04 s** | 4-32 ms |

Problems that look similar:

- A slow reader (blueprint 44): socket writes also block for seconds, but that process sends nothing to the disk.
- An fsync storm (blueprint 57): many syncs, each short.
- Host disk saturation: writes slower, not frozen for seconds.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `io_freeze.py` | Per disk writer, writes and syncs of 1 s or more, the longest, and its block requests before; the verdict | `io_freeze.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(write|pwrite64|writev|pwritev|fsync|fdatasync)|block_rq_issue'`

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
io_freeze.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A DISK WRITER IS FROZEN | `VERDICT: A DISK WRITER IS FROZEN ...` | go to `report` Root cause **confirmed** (`io_stall`). |
| `no` | the tool reads NO FROZEN WRITER | `VERDICT: NO FROZEN WRITER ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: io_stall. Copy the VERDICT line. Fix: Find what froze the file system or device (a freeze, a snapshot, a failing path, a full thin pool) and remove it; move the writer off that device.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 895 runs:** 0 false alarms on the other runs; healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
