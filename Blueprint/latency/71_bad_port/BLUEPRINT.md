<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a client pointed at a port where nothing listens (bad configuration)

| | |
|---|---|
| Problem class | Dependency (configuration) |
| Root cause this blueprint confirms or rejects | A client's configuration names the wrong port (or address) of its dependency: every connection it opens goes to a place where nothing listens and is refused, while the real dependency is fine. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Calls fail from the first request after a restart or a configuration change, with connection errors, while the dependency itself looks healthy.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 1079 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`conn_fail.py` groups each process's connects by destination and compares with the baseline. Refused connects at a destination the process did not use before mean it is pointed at the wrong place. A non-blocking connect hides the refusal (it returns 'in progress' either way), so the tool also counts a destination tried many times a second with none succeeding and, on this host, almost none accepted. Refused where it connected before is a different fault: the far side went away.

Problems that look similar:

- A dependency outage (blueprint 15): refused where the client connected before.
- A wrong address (blueprint 72): a new address on a known port, and nothing answers (slow failures, not refusals).
- Connection churn (blueprint 45): many new connections, but they are accepted and work.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `conn_fail.py` | Per process and destination: tries, successes, refusals, unanswered, before and now; the verdict | `conn_fail.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(connect|accept|accept4|read|write|recvfrom|sendto)|sched_switch'`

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
conn_fail.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A CLIENT CONNECTS TO A WRONG PORT | `VERDICT: A CLIENT CONNECTS TO A WRONG PORT ...` | go to `report` Root cause **confirmed** (`bad_port`). |
| `no` | the tool reads NO WRONG DESTINATION | `VERDICT: NO WRONG DESTINATION ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: bad_port. Copy the VERDICT line. Fix: Fix the client's configuration (the dependency's address and port) and restart it; check what changed it.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 0 other runs fired; healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
