<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a program that is started again and again and fails each time (crash loop)

| | |
|---|---|
| Problem class | Process lifecycle |
| Root cause this blueprint confirms or rejects | A program exits with an error soon after it starts (bad configuration, missing dependency) and a supervisor starts it again, many times per second. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A service never stays up, keeps restarting, or its port is refused most of the time while its supervisor is alive.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 895 runs (v2, v3, v4). Not run by an agent yet.

## Part 1. Background

`crash_restarts.py` follows each exec of a program file to its exit_group, and counts the instances
that ended with a non-zero code and were reaped by their parent (sched_process_free). A crash loop is
the same program started, failing and reaped, again and again.

| | this fault | normal |
|---|---|---|
| failed starts per second (one program) | **4.6-9.7** | 0 |
| share of its starts that failed | **about 100%** | - |

Problems that look similar:

- Zombie children (blueprint 48): many failed exits, never reaped.
- A Docker restart loop: real, but it backs off to about 0.1 restarts per second, under this blueprint's bar.
- Host noise: sshd for failed SSH logins, grep exiting 1, modprobe during set-up - well under 0.5 per second.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `crash_restarts.py` | Per program file, starts, starts that ended with a non-zero exit code, and the median life; the verdict | `crash_restarts.py <baseline_slice> <fault_slice> <secs>` |

`EV='sched_process_exec|syscall_entry_exit_group|sched_process_exit|sched_process_free'`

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
crash_restarts.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A PROGRAM IS IN A CRASH LOOP | `VERDICT: A PROGRAM IS IN A CRASH LOOP ...` | go to `report` Root cause **confirmed** (`crash_loop`). |
| `no` | the tool reads NO CRASH LOOP | `VERDICT: NO CRASH LOOP ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: crash_loop. Copy the VERDICT line. Fix: Read the program's own error output for the failing check; fix the configuration or dependency; make the supervisor back off.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 895 runs:** 0 false alarms on the other runs (after the fixes in its tool header); healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
