<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: database clients whose waits end at whole multiples of one timeout (database deadlock)

| | |
|---|---|
| Problem class | Dependency (database locks) |
| Root cause this blueprint confirms or rejects | Two kinds of transaction lock the same rows in opposite orders; the database's deadlock detector aborts one after a fixed time, so clients' waits end at 1, 2, 3 ... times that timeout. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Database calls that are normally fast now take about one second or several, throughput collapses, and the database is mostly idle.

**Status.** Calibrated on its own v4 runs (6 of 6 found, healthy twins quiet) and swept on all 895 runs (v2, v3, v4). Not run by an agent yet.

## Part 1. Background

`db_waits.py` keeps the calls that wait for data and return it after 0.5 s or more. A deadlock detector
ends each wait at its timeout; a retried transaction can be caught again, so the waits form a ladder:
1, 2, 3 ... times the timeout. A single timeout (a pool, a client) gives one length only.

| | this fault | normal |
|---|---|---|
| waits of 0.5 s or more in 20 s | **65-75** | 0 |
| on whole multiples of one length | **100%, unit 1.00 s** | - |

Problems that look similar:

- A connection pool's wait timeout or a client timeout: one fixed length (10 s, 5 s), no ladder.
- A table lock (blueprint 30): waits end when the lock is released, at no fixed length.
- Idle daemons waking on a timer: their waits return no data.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `db_waits.py` | Per process, waits of 0.5 s or more that returned data, the unit they cluster at, and the share on its multiples; the verdict | `db_waits.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(poll|ppoll|epoll_wait|epoll_pwait|select|pselect6|recvfrom|read):'`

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
db_waits.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads WAITS END AT A FIXED TIMEOUT | `VERDICT: WAITS END AT A FIXED TIMEOUT ...` | go to `report` Root cause **confirmed** (`db_deadlock`). |
| `no` | the tool reads NO TIMEOUT-BOUND WAITS | `VERDICT: NO TIMEOUT-BOUND WAITS ...` | **Stop.** No sign of this fault in the two slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: db_deadlock. Copy the VERDICT line. Fix: Take locks in one order in every transaction (or lock all rows at once); keep transactions short; retry the aborted one.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 6 of 6**; healthy twins quiet; reversed quiet.
- **On all 895 runs:** 0 false alarms on the other runs (after the fixes in its tool header); healthy twins quiet.
- The bars and every later change are in the tool's header, with the reason.
