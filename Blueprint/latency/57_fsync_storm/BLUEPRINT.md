<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a process that forces every small write to disk (fsync storm)

| | |
|---|---|
| Problem class | Storage (write path) |
| Root cause this blueprint confirms or rejects | One process calls fsync/fdatasync after every small record instead of once per batch; it waits for the disk on every record and the disk gets many tiny writes. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A writer (a database, a log writer, a queue) got slow while the disk is busy with many small writes, or a process spends most of its time in fsync or fdatasync.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 895 runs (v2, v3, v4). Not run by an agent yet.

## Part 1. Background

`sync_rate.py` counts, per process, the calls that force data to the disk (fsync, fdatasync,
sync_file_range, msync, syncfs, sync) and the time spent waiting in them, in a baseline and a
suspect slice. A writer that syncs once a second makes 1 call per second; a sync storm makes
hundreds, and the writer spends most of its time waiting for the disk.

| | this fault | normal |
|---|---|---|
| sync calls per second (one process) | **261-418** | 1.0 |
| time spent waiting in them | **69-99%** | about 0 |

Problems that look similar:

- Host disk saturation (anomaly_disk): stress-ng --hdd really syncs too (69-98 per second) - a new program, not the service's own writer.
- An I/O stall (blueprint 58): few syncs, each one lasting seconds.
- A writer that always syncs this often: no rise from the baseline.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `sync_rate.py` | Sync calls per process per second, before and now, and the share of time spent waiting in them; the verdict | `sync_rate.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(fsync|fdatasync|sync_file_range|msync|syncfs|sync)'`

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
sync_rate.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A PROCESS FORCES EVERY WRITE TO DISK | `VERDICT: A PROCESS FORCES EVERY WRITE TO DISK ...` | go to `report` Root cause **confirmed** (`fsync_storm`). |
| `no` | the tool reads NO SYNC STORM | `VERDICT: NO SYNC STORM ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: fsync_storm. Copy the VERDICT line. Fix: Batch the writes: sync once per batch or per second (group commit), or give the writer a device that acknowledges writes fast.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 895 runs:** 0 healthy twins fired. Other problems: 7 alarms, all anomaly_disk (stress-ng-hdd, 69-98 sync calls per second) - a real sync storm by the fault's own program, not a tool error.
- The bars and every later change are in the tool's header, with the reason.
