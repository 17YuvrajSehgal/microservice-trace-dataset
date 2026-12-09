<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a process whose own memory is swapped out and read back again and again (swap thrash)

| | |
|---|---|
| Problem class | Memory (swap) |
| Root cause this blueprint confirms or rejects | The process's memory limit (or the host) is too small for the memory it keeps using; its pages go to swap and come straight back when it touches them, in a steady stream. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A process slows down sharply, the swap device is busy in both directions, and the process spends its time faulting.

**Status.** Calibrated on its own v4 runs (3 of 3 found, healthy twins quiet) and swept on all 1079 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`swap_rate.py` counts, per process, faults on pages that were in swap (each names the process) and the pages the host writes to swap, now and before. Thrashing is a steady stream of both, not a few. A process that only appeared now is not counted.

Problems that look similar:

- Its own memory limit pushes out file cache (blueprint 4): reads from files, not from swap.
- A neighbour pushes the cache out (blueprint 67): file reads, another process reclaims.
- A garbage-collection pause (blueprint 62): the program stops to collect, no swap.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `swap_rate.py` | Per process, faults back from swap now and before; pages written to swap; the verdict | `swap_rate.py <baseline_slice> <fault_slice> <secs>` |

`EV='kp_|mm_vmscan_memcg_reclaim_begin|sched_switch'`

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
swap_rate.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A PROCESS IS THRASHING ON SWAP | `VERDICT: A PROCESS IS THRASHING ON SWAP ...` | go to `report` Root cause **confirmed** (`swap_thrash`). |
| `no` | the tool reads NO SWAP THRASHING | `VERDICT: NO SWAP THRASHING ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: swap_thrash. Copy the VERDICT line. Fix: Raise the process's memory limit (memory.high/max) to fit what it really uses, or shrink what it keeps live (heap size, caches); swap hides the problem, it does not fix it.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 3 of 3**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 0 other runs fired; healthy twins quiet. See the limit in RESULTS.md.
- The bars and every later change are in the tool's header, with the reason.
