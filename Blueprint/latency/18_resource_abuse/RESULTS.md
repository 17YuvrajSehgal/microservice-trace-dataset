# Blueprint 18 results (tool only, 17-11-2026)

`beacon.py` on every v2 run of both applications: one 60 s connect slice and one 10 s
scheduling slice, 20 s / 30 s after the injection (normal runs: 90 s / 100 s after the trace
start). SLURM job 2875043 on Trillium, one node, 28 minutes. Outputs: `work/ra_check/sweep/`.

| runs | verdict |
|---|---|
| `resource_abuse`, Sock Shop, 5 | 5/5 RESOURCE ABUSE SHAPE: `python3`, 0.93-0.95 cores, every 5.2-5.3 s, 12 connects, jitter 1-2% |
| `resource_abuse`, Train Ticket, 5 | 5/5 RESOURCE ABUSE SHAPE: `python3`, 1.01 cores, every 5.2-5.5 s, 11 connects, jitter 2-5% |
| all other families + normal, 292 runs | 292/292 NO BEACON FROM A CPU-HEAVY PROCESS |
| 2 runs | no result: the slice cut failed (`anomaly_mem_subtle_steady_r3`, `svc_mem_cap_aggressive_steady_r5`) |

Periodic connectors seen outside the labelled runs, and their CPU use:

| process | destination | period | cores |
|---|---|---|---|
| `HikariPool-1` (Train Ticket database pool) | MySQL | 10 s | 0.02-0.05 |
| `prometheus` | three scrape targets, port 80 | 5 s | under 0.01 |
| `python3` (load generator / recipe helpers) | unix socket | 9-12 s | 0.05-0.15 |
| `stress-ng-vm`, `containerd` | unix socket | 8-12 s | under 0.01 |

The highest is 0.15 cores (`dns_delay` r5); the bar is 0.5 and the smallest hog is 0.93.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



## Part 1. Background

A CPU-hungry intruder looks like any CPU-hungry job. Measured on the labelled runs:

- Blueprint 2's tools see the extra CPU (machine busy 64% -> 77% on one application, 10% -> 20%
  on the other), but the hog is named `python3`, the same name as an existing process, so
  `cpu_hogs.py` shows an old group growing, not a new arrival.
- Nobody suffers much: the worst waiter goes from 0.70 to 1.32 s of waiting per 10 s, and on
  the 80%-idle host nothing waits at all. Blueprint 2 stops there with "no CPU competition".

What a batch job does not have is the **heartbeat**: a `connect()` to the same destination
every few seconds, with almost no jitter. Monitoring and connection pools are periodic too
(measured: `prometheus` every 5 s, a database pool every 10 s), but they use almost no CPU.
So the verdict needs **both in one process**:

| | resource abuse | noisy neighbour | scraper / pool keep-alive |
|---|---|---|---|
| uses half a core or more | **yes** (0.93-1.01) | yes | no (at most 0.15) |
| periodic `connect()` to one destination | **yes** (every 5.2-5.5 s, jitter 1-5%) | no | yes |

---

### Step 3. The decisive check

```bash
python3 $TOOLS/beacon.py $WORK/conn.txt 60 --sched $WORK/sched.txt
```

| Verdict line | Meaning |
|---|---|
| `VERDICT: RESOURCE ABUSE SHAPE: <comm> (pid P, pid_ns N) uses X cores and connects to A:port every T s (n connects, jitter J%)` | **This fault.** That process is both CPU-heavy and a periodic connector |
| `VERDICT: NO BEACON FROM A CPU-HEAVY PROCESS (K periodic connectors, none uses 0.5 cores or more)` | Not this fault. The table above the verdict lists the periodic connectors (scrapers, pools) |
| `NOTE: no --sched slice given ...` | Run it again with `--sched`; periodic alone is not a verdict |

If the heartbeat could be slower than 12 s, cut 120 s or more: 60 s holds fewer than 5 beats.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file. 10 of 10 labelled runs, 0 false alarms in 292
  other runs. Largest CPU use of any periodic connector outside the labelled runs: 0.15 cores,
  against 0.93 for the smallest hog.
- **The trace cannot say the workload is unauthorised.** A legitimate worker that polls a queue
  every 5 s and computes in between has the same shape. The verdict names the shape; a person
  decides.
- A heartbeat over an already-open connection (no new `connect()`) is invisible to this tool.
- A hog that hides its heartbeat in another process (a helper that connects, a worker that
  computes) passes: the two halves must be in one pid.
- Only the aggressive setting was collected (one core, 5 s). A slower, lighter variant
  (15 s heartbeat, less CPU) is untested.
