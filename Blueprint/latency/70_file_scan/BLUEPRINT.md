<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a service that starts reading many files it never read before (unusual file access)

| | |
|---|---|
| Problem class | Security (file access) |
| Root cause this blueprint confirms or rejects | A known process opens hundreds of different files for reading that it never opened before: a path traversal, a compromised dependency walking the disk, or a debug feature dumping files. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A security question, or a service doing more file I/O than usual without a reason.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 1079 runs (43 other runs fired). Not run by an agent yet.

## Part 1. Background

`new_paths.py` counts, per process alive in the baseline, the DISTINCT files it opened for reading now that it did not open before, against its own normal churn (new paths in the second half of the baseline vs the first). Counting opens is not enough: a busy host opens thousands a second. Files it creates (temp files, logs) and kernel pseudo-files (/proc, /sys, /dev) are not counted.

Problems that look similar:

- A new program started (blueprint 42): a new process, not a known one reading new files.
- Data sent out over the network (blueprint 19).
- Monitoring agents that walk the system now and then: mostly pseudo-files, or files they read every time.
- A monitoring agent's scheduled walk: it reads a large set of files once, on a schedule. Cut the same-length window earlier (a minute or two before) and run the tool again: a monitor walks the same set again, a scan of new files does not.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `new_paths.py` | Per process, distinct files read now that were not read before, and its own churn; the verdict | `new_paths.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(openat|open)|sched_switch'`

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
new_paths.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A PROCESS READS FILES IT NEVER READ BEFORE | `VERDICT: A PROCESS READS FILES IT NEVER READ BEFORE ...` | go to `report` Root cause **confirmed** (`file_scan`). |
| `no` | the tool reads NO UNUSUAL FILE READING | `VERDICT: NO UNUSUAL FILE READING ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: file_scan. Copy the VERDICT line. Fix: Find why the service reads files outside its usual set (a path traversal in a request, a compromised dependency, a debug feature) and stop it; restrict what it can read (a read-only, minimal file system).

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 43 other runs fired; healthy twins quiet. See the limit in RESULTS.md.
- The bars and every later change are in the tool's header, with the reason.
