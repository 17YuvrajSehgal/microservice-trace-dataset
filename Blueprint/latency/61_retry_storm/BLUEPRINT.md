<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a client that gives up on its calls after a fixed time and calls again (retry storm)

| | |
|---|---|
| Problem class | Dependency (client timeouts) |
| Root cause this blueprint confirms or rejects | A client's timeout is shorter than the server's answer time, so every call is given up at the same moment and sent again: the server gets several times the work and nothing is answered in time. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A dependency gets more calls than its clients' requests explain, calls fail with timeouts, or connections are reset by clients.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 895 runs (v2, v3, v4). Not run by an agent yet.

## Part 1. Background

`gave_up.py` reads the TCP headers of the transmitted packets. For each call it finds the request and
whether the server answered before the client closed the connection. A timeout closes every unanswered
call at the same delay after its request.

| | this fault | normal |
|---|---|---|
| calls closed before any answer, per second | **173-179** | 0 |
| at one fixed time after the request | **100%, 20-21 ms** | - |

Problems that look similar:

- Connection churn (blueprint 45): a new connection per call, but every call is answered.
- Chatty calls (blueprint 50): more calls per request, all answered.
- A server that resets connections: the reset comes from the server, not the client.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `gave_up.py` | Per client and server port, calls, calls the client closed before any answer, and the time to that close; the verdict | `gave_up.py <fault_slice> <secs> [baseline_slice]` |

`EV='net_dev_queue'`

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
gave_up.py $WORK/f.txt 20 $WORK/b.txt
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME | `VERDICT: A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME ...` | go to `report` Root cause **confirmed** (`retry_storm`). |
| `no` | the tool reads NO CALLS GIVEN UP | `VERDICT: NO CALLS GIVEN UP ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: retry_storm. Copy the VERDICT line. Fix: Make the client's timeout longer than the server's normal answer time, cap retries with backoff and jitter, and fix the server's slowness.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 895 runs:** 0 false alarms on the other runs; healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
