<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a service whose cached files a neighbour pushed out of memory

| | |
|---|---|
| Problem class | Memory (shared limit) |
| Root cause this blueprint confirms or rejects | A neighbour in the same memory group reads or allocates a lot; the group's limit is reached and the kernel reclaims the service's cached files too, so the service reads them from disk again. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A service that normally reads from memory starts reading from disk and slows down, while something else in its pod or group is busy.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 1079 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`cache_steal.py` looks for two processes. The victim was alive in the baseline; its disk reads rise sharply now, and it does little reclaiming itself. The thief is another process that does memory-group reclaim now (the kernel names who reclaims). When the victim does the reclaiming itself, its OWN limit is too small - that is blueprint 4.

Problems that look similar:

- Its own memory limit is too small (blueprint 4): the victim reclaims itself.
- Host disk saturation (blueprint 16): reads slow down, but nobody reclaims.
- Swap thrashing (blueprint 68): pages come back from swap, not from files.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `cache_steal.py` | Who reclaims in a memory group; whose disk reads rose; the verdict | `cache_steal.py <baseline_slice> <fault_slice> <secs>` |

`EV='mm_vmscan_memcg_reclaim_begin|block_rq_issue|sched_switch'`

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
cache_steal.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT | `VERDICT: A NEIGHBOUR PUSHED THIS PROCESS'S CACHE OUT ...` | go to `report` Root cause **confirmed** (`page_cache_stolen`). |
| `no` | the tool reads NO NEIGHBOUR | `VERDICT: NO NEIGHBOUR ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: page_cache_stolen. Copy the VERDICT line. Fix: Give the service its own memory guarantee (memory.min or memory.low), or move the bulk reader out of the shared limit.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 0 other runs fired; healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
