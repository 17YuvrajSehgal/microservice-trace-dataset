<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a name that now resolves to an address where nothing answers (wrong DNS answer)

| | |
|---|---|
| Problem class | Network (name resolution) |
| Root cause this blueprint confirms or rejects | A dependency's name resolves to a wrong address (a stale or wrong DNS record, a hosts file): the client connects to the same port at a new address where nothing answers, and its calls hang and fail. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Calls to one dependency hang for seconds and then fail, though the dependency is up.

**Status.** Calibrated on its own v4 runs (15 of 15 found, healthy twins quiet) and swept on all 1079 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`conn_fail.py` (the same tool as blueprint 71) groups each process's connects by destination. A wrong name shows up as the same port at a NEW address: none of those connects succeed, some fail as unreachable or time out after seconds, and the process's own reads and writes collapse because nothing comes back.

Problems that look similar:

- A wrong port (blueprint 71): the right address, a port where nothing listens; refused at once.
- A dependency outage (blueprint 15): the same address as before, refused or silent.
- Slow DNS (blueprints 21, 52): lookups retry and wait, but the answer is right.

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
| `yes` | the tool reads A CLIENT CONNECTS TO A WRONG ADDRESS | `VERDICT: A CLIENT CONNECTS TO A WRONG ADDRESS ...` | go to `report` Root cause **confirmed** (`wrong_dns`). |
| `no` | the tool reads NO WRONG DESTINATION | `VERDICT: NO WRONG DESTINATION ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: wrong_dns. Copy the VERDICT line. Fix: Correct the name's record (DNS or hosts file), make the clients resolve again, and find what changed the record.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15**; healthy twins quiet; reversed quiet.
- **On all 1079 runs:** 0 other runs fired; healthy twins quiet. See the limit in RESULTS.md.
- The bars and every later change are in the tool's header, with the reason.
