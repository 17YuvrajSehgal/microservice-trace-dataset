# Blueprint 57 results (tool only, 01-12-2026)

Tested on Trillium on its own v4 runs (the controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), and in the sweep of all 895 runs (v2, v3 and v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the fault slice as the baseline): quiet on every own run.

| run | `sync_rate.py` |
|---|---|
| c fault__r1 | A PROCESS FORCES EVERY WRITE TO DISK: fsync_c (pid 796348) made 382 sync calls per second, 1.0 in the baseline, and spent 99% of the slice waiting in them |
| c fault__r2 | A PROCESS FORCES EVERY WRITE TO DISK: fsync_c (pid 808145) made 416 sync calls per second, 1.0 in the baseline, and spent 99% of the slice waiting in them |
| c fault__r3 | A PROCESS FORCES EVERY WRITE TO DISK: fsync_c (pid 819908) made 407 sync calls per second, 1.0 in the baseline, and spent 99% of the slice waiting in them |
| c healthy__r1 | NO SYNC STORM (most: lttng-consumerd (pid 9521) 71.0 per second, 70.5 before, 0% inside; the bars are 50 syncs per second, 10 times the baseline and 20% of the time inside them) |
| go fault__r1 | A PROCESS FORCES EVERY WRITE TO DISK: fsync_go (pid 843503) made 380 sync calls per second, 1.0 in the baseline, and spent 99% of the slice waiting in them |
| go fault__r2 | A PROCESS FORCES EVERY WRITE TO DISK: fsync_go (pid 855319) made 397 sync calls per second, 1.0 in the baseline, and spent 98% of the slice waiting in them |
| go fault__r3 | A PROCESS FORCES EVERY WRITE TO DISK: fsync_go (pid 867110) made 413 sync calls per second, 1.0 in the baseline, and spent 98% of the slice waiting in them |
| go healthy__r1 | NO SYNC STORM (most: lttng-consumerd (pid 9521) 83.8 per second, 77.2 before, 0% inside; the bars are 50 syncs per second, 10 times the baseline and 20% of the time inside them) |
| java fault__r1 | A PROCESS FORCES EVERY WRITE TO DISK: java (pid 890696) made 397 sync calls per second, 1.0 in the baseline, and spent 99% of the slice waiting in them |
| java fault__r2 | A PROCESS FORCES EVERY WRITE TO DISK: java (pid 902476) made 400 sync calls per second, 1.0 in the baseline, and spent 98% of the slice waiting in them |
| java fault__r3 | A PROCESS FORCES EVERY WRITE TO DISK: java (pid 914220) made 406 sync calls per second, 1.0 in the baseline, and spent 98% of the slice waiting in them |
| java healthy__r1 | NO SYNC STORM (most: lttng-consumerd (pid 9521) 71.0 per second, 57.8 before, 0% inside; the bars are 50 syncs per second, 10 times the baseline and 20% of the time inside them) |
| node fault__r1 | A PROCESS FORCES EVERY WRITE TO DISK: node (pid 985081) made 261 sync calls per second, 1.0 in the baseline, and spent 70% of the slice waiting in them |
| node fault__r2 | A PROCESS FORCES EVERY WRITE TO DISK: node (pid 996924) made 270 sync calls per second, 1.0 in the baseline, and spent 69% of the slice waiting in them |
| node fault__r3 | A PROCESS FORCES EVERY WRITE TO DISK: node (pid 1008789) made 262 sync calls per second, 1.0 in the baseline, and spent 70% of the slice waiting in them |
| node healthy__r1 | NO SYNC STORM (most: lttng-consumerd (pid 9521) 64.5 per second, 64.1 before, 0% inside; the bars are 50 syncs per second, 10 times the baseline and 20% of the time inside them) |
| python fault__r1 | A PROCESS FORCES EVERY WRITE TO DISK: python3 (pid 937690) made 418 sync calls per second, 1.0 in the baseline, and spent 95% of the slice waiting in them |
| python fault__r2 | A PROCESS FORCES EVERY WRITE TO DISK: python3 (pid 949491) made 367 sync calls per second, 1.0 in the baseline, and spent 96% of the slice waiting in them |
| python fault__r3 | A PROCESS FORCES EVERY WRITE TO DISK: python3 (pid 961394) made 375 sync calls per second, 1.0 in the baseline, and spent 96% of the slice waiting in them |
| python healthy__r1 | NO SYNC STORM (most: lttng-consumerd (pid 9521) 70.9 per second, 53.7 before, 0% inside; the bars are 50 syncs per second, 10 times the baseline and 20% of the time inside them) |

## On all 895 runs

0 healthy twins fired. Other problems: 7 alarms, all anomaly_disk (stress-ng-hdd, 69-98 sync calls per second) - a real sync storm by the fault's own program, not a tool error.

## Lookalikes

- Host disk saturation (anomaly_disk): stress-ng --hdd really syncs too (69-98 per second) - a new program, not the service's own writer.
- An I/O stall (blueprint 58): few syncs, each one lasting seconds.
- A writer that always syncs this often: no rise from the baseline.

The bars, and every change made to them after a test, are in the header of the tool (`tools/sync_rate.py`); the reasons for each change are in `Blueprint/latency/sweeps/results/FIXES.md`.
