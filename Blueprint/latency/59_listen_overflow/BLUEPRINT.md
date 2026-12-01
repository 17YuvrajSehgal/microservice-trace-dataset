<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a server that accepts connections slower than clients connect (accept backlog)

| | |
|---|---|
| Problem class | Network (server side) |
| Root cause this blueprint confirms or rejects | A server takes connections out of its listening queue slower than clients put them in: every accept finds a connection waiting, and requests wait in the queue before the server reads them. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A server answers slowly although its handler is fast, connections pile up before being served, or new connections are dropped at the listener.

**Status.** Calibrated on its own v4 runs (12 of 15 found, healthy twins quiet) and swept on all 895 runs (v2, v3, v4). Not run by an agent yet.

## Part 1. Background

`accept_backlog.py` reads the accept and accept4 calls. A server that keeps up empties its listening
queue, so many accepts find it empty (they block, or return EAGAIN). A server that falls behind finds a
connection waiting every time, and accepts fewer per second.

| | this fault | normal |
|---|---|---|
| connections accepted per second | **48-50** | 400 |
| accept calls that found the queue empty | **0%** | 20-22% |

Problems that look similar:

- A slow handler (blueprint 61's server, blueprint 53): answers are slow but the server still empties its queue.
- More load: the queue is never empty, but the accept rate rises instead of falling.
- Node is not covered: its accept loop met an empty queue in 0% of the calls before and after.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `accept_backlog.py` | Per process, connections accepted per second and the share of accept calls that found the queue empty; the verdict | `accept_backlog.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_accept'`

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
accept_backlog.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT | `VERDICT: A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT ...` | go to `report` Root cause **confirmed** (`listen_overflow`). |
| `no` | the tool reads NO ACCEPT BACKLOG | `VERDICT: NO ACCEPT BACKLOG ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: listen_overflow. Copy the VERDICT line. Fix: Accept faster: move the work out of the accept loop (more acceptor threads, or accept and hand off at once); raise the listen backlog only to absorb bursts.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 12 of 15**; healthy twins quiet; reversed quiet.
- **On all 895 runs:** 0 false alarms on the other runs; healthy twins quiet. Node runs are not found (a known limit).
- The bars and every later change are in the tool's header, with the reason.
