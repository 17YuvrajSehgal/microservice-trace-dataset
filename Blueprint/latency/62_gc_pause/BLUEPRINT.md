<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a garbage-collected program that spends much more time collecting (GC pressure)

| | |
|---|---|
| Problem class | Memory (managed runtime) |
| Root cause this blueprint confirms or rejects | A Java, Go or Node program's live data comes close to its heap limit, so the collector runs again and again; in Java and Node it stops the program's threads while it works. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A Java, Go or Node service pauses, gets slower while its CPU rises, or runs close to its heap limit.

**Status.** Calibrated on its own v4 runs (9 of 9 found, healthy twins quiet) and swept on all 895 runs (v2, v3, v4). Not run by an agent yet.

## Part 1. Background

`gc_work.py` has two routes. Java names its collector threads (GC Thread, G1 Conc, VM Thread), so their
CPU is measured directly. Go and Node hand memory back to the kernel after a collection with madvise,
while their CPU rises. A program that starts a thread per release is thread churn, not a collector.

| | this fault | normal |
|---|---|---|
| Java: collector threads' CPU | **157 ms per second** (run 1) | 0.1 |
| Go: madvise per second | **1067** (run 1) | 4 |
| Node: madvise per second | **90-110** | 2 |

Problems that look similar:

- Real collection under more load: toxiproxy (Go) under chatty calls' extra traffic.
- A JVM squeezed by a memory cap, or collecting after a restart (Train Ticket svc_mem_cap, svc_net).
- Thread churn: a thread-per-connection server releases each stack with madvise, but starts one thread per release.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `gc_work.py` | Per process, CPU of collector-named threads, madvise calls, thread starts and total CPU, before and now; the verdict | `gc_work.py <baseline_slice> <fault_slice> <secs>` |

`EV='sched_switch|syscall_entry_madvise|syscall_entry_munmap|sched_process_fork'`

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
gc_work.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads THE GARBAGE COLLECTOR IS BUSY | `VERDICT: THE GARBAGE COLLECTOR IS BUSY ...` | go to `report` Root cause **confirmed** (`gc_pause`). |
| `no` | the tool reads NO BUSY COLLECTOR | `VERDICT: NO BUSY COLLECTOR ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: gc_pause. Copy the VERDICT line. Fix: Give the heap room above the live set, or shrink the live set; tune the collector for pause time.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9**; healthy twins quiet; reversed quiet.
- **On all 895 runs:** 11 alarms on the other runs, all real collector work: toxiproxy under chatty calls (5), a Train Ticket JVM or otelcol-contrib under the memory cap (3), Train Ticket JVMs under svc_net (3). Healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
