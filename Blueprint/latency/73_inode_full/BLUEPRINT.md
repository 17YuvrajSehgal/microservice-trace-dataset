<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a file system out of inodes while space is still free (inode exhaustion)

| | |
|---|---|
| Problem class | Storage (file system) |
| Root cause this blueprint confirms or rejects | A file system has used all its inodes (one per file) while space is still free: every new file or directory fails with no space left (-28), while writes to existing files go on. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Creating files fails with 'no space left' although the disk shows free space.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 1079 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`create_fail.py` counts, per process, file creations (open with O_CREAT, mkdir) that fail with -28, and any write that fails with -28. Running out of space makes writes fail too; running out of inodes makes only NEW files fail.

Problems that look similar:

- A full disk (blueprint 27): writes that grow a file fail with -28 too.
- A file-descriptor limit (blueprint 12): opens fail with -24, not -28.
- A read-only file system: writes fail with -30.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `create_fail.py` | Per process, creates failing -28 now and before; writes failing -28; the verdict | `create_fail.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(openat|open|creat|mkdir|mkdirat)|syscall_exit_(write|pwrite64|writev|pwritev)|sched_switch'`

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
create_fail.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads NEW FILES FAIL, WRITES DO NOT | `VERDICT: NEW FILES FAIL, WRITES DO NOT ...` | go to `report` Root cause **confirmed** (`inode_full`). |
| `no` | the tool reads NO CREATE FAILURES | `VERDICT: NO CREATE FAILURES ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: inode_full. Copy the VERDICT line. Fix: Find what fills the file system with small files (a cache, a spool, temp files never removed) and remove them; give the file system more inodes (a smaller bytes-per-inode at mkfs).

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 0 other runs fired; healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
