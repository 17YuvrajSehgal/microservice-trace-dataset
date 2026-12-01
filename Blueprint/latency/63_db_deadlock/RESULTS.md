# Blueprint 63 results (tool only, 01-12-2026)

Tested on Trillium on its own v4 runs (the controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), and in the sweep of all 895 runs (v2, v3 and v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet.

**Own fault runs found: 6 of 6** (c 3/3, python 3/3). **Healthy twins quiet: 2 of 2.** Reversed (the fault slice as the baseline): quiet on every own run.

| run | `db_waits.py` |
|---|---|
| c fault__r1 | WAITS END AT A FIXED TIMEOUT (A DEADLOCK DETECTOR?): dbdeadlock_c (pid 1469145) waited for an answer 71 times for 0.5 s or more, 100% of them ending at 1, 2, 3, 4, 7 times 1.00 s; 0 such waits in the baseline |
| c fault__r2 | WAITS END AT A FIXED TIMEOUT (A DEADLOCK DETECTOR?): dbdeadlock_c (pid 1480997) waited for an answer 71 times for 0.5 s or more, 100% of them ending at 1, 2, 3, 4, 5, 6 times 1.00 s; 0 such waits in the baseline |
| c fault__r3 | WAITS END AT A FIXED TIMEOUT (A DEADLOCK DETECTOR?): dbdeadlock_c (pid 1492745) waited for an answer 65 times for 0.5 s or more, 100% of them ending at 1, 2, 3, 4, 5, 7 times 1.00 s; 0 such waits in the baseline |
| c healthy__r1 | NO TIMEOUT-BOUND WAITS (most: Timer task exec (pid 9521) 34 long waits, 26% on a 0.62 s grid, 30 before; the bars are 20 waits of 0.5 s+ that returned data, 90% of them at whole multiples of one length including 1, 2, 3 times it,  |
| python fault__r1 | WAITS END AT A FIXED TIMEOUT (A DEADLOCK DETECTOR?): python3 (pid 1516188) waited for an answer 69 times for 0.5 s or more, 100% of them ending at 1, 2, 3, 4, 5, 6 times 1.00 s; 0 such waits in the baseline |
| python fault__r2 | WAITS END AT A FIXED TIMEOUT (A DEADLOCK DETECTOR?): python3 (pid 1527876) waited for an answer 75 times for 0.5 s or more, 100% of them ending at 1, 2, 3, 4, 5, 6 times 1.00 s; 0 such waits in the baseline |
| python fault__r3 | WAITS END AT A FIXED TIMEOUT (A DEADLOCK DETECTOR?): python3 (pid 1539608) waited for an answer 72 times for 0.5 s or more, 100% of them ending at 1, 2, 3, 4, 5, 6 times 1.00 s; 0 such waits in the baseline |
| python healthy__r1 | NO TIMEOUT-BOUND WAITS (most: Timer task exec (pid 9521) 31 long waits, 26% on a 0.62 s grid, 33 before; the bars are 20 waits of 0.5 s+ that returned data, 90% of them at whole multiples of one length including 1, 2, 3 times it,  |

## On all 895 runs

0 false alarms on the other runs (after the fixes in its tool header); healthy twins quiet.

## Lookalikes

- A connection pool's wait timeout or a client timeout: one fixed length (10 s, 5 s), no ladder.
- A table lock (blueprint 30): waits end when the lock is released, at no fixed length.
- Idle daemons waking on a timer: their waits return no data.

The bars, and every change made to them after a test, are in the header of the tool (`tools/db_waits.py`); the reasons for each change are in `Blueprint/latency/sweeps/results/FIXES.md`.
