# Blueprint 60 results (tool only, 01-12-2026)

Tested on Trillium on its own v4 runs (the controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), and in the sweep of all 895 runs (v2, v3 and v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the fault slice as the baseline): quiet on every own run.

| run | `crash_restarts.py` |
|---|---|
| c fault__r1 | A PROGRAM IS IN A CRASH LOOP: crashloop_c was started 494 times in 55 s (9.0 per second) and 494 of those ended with a non-zero exit code after a median 0 ms; 0 failed starts in the baseline |
| c fault__r2 | A PROGRAM IS IN A CRASH LOOP: crashloop_c was started 493 times in 55 s (9.0 per second) and 493 of those ended with a non-zero exit code after a median 0 ms; 0 failed starts in the baseline |
| c fault__r3 | A PROGRAM IS IN A CRASH LOOP: crashloop_c was started 494 times in 55 s (9.0 per second) and 494 of those ended with a non-zero exit code after a median 0 ms; 0 failed starts in the baseline |
| c healthy__r1 | NO CRASH LOOP (most: sleep 0 failed of 972 starts; the bars are 3 failed starts of one program and 0.5 per second, 50% of its starts, 50% of them reaped by the parent, at most 1 in the baseline) |
| go fault__r1 | A PROGRAM IS IN A CRASH LOOP: crashloop_go was started 535 times in 55 s (9.7 per second) and 535 of those ended with a non-zero exit code after a median 1 ms; 0 failed starts in the baseline |
| go fault__r2 | A PROGRAM IS IN A CRASH LOOP: crashloop_go was started 536 times in 55 s (9.7 per second) and 536 of those ended with a non-zero exit code after a median 1 ms; 0 failed starts in the baseline |
| go fault__r3 | A PROGRAM IS IN A CRASH LOOP: crashloop_go was started 536 times in 55 s (9.7 per second) and 536 of those ended with a non-zero exit code after a median 1 ms; 0 failed starts in the baseline |
| go healthy__r1 | NO CRASH LOOP (most: sshd 1 failed of 1 starts; the bars are 3 failed starts of one program and 0.5 per second, 50% of its starts, 50% of them reaped by the parent, at most 1 in the baseline) |
| java fault__r1 | A PROGRAM IS IN A CRASH LOOP: java was started 336 times in 55 s (6.1 per second) and 335 of those ended with a non-zero exit code after a median 53 ms; 0 failed starts in the baseline |
| java fault__r2 | A PROGRAM IS IN A CRASH LOOP: java was started 335 times in 55 s (6.1 per second) and 334 of those ended with a non-zero exit code after a median 54 ms; 0 failed starts in the baseline |
| java fault__r3 | A PROGRAM IS IN A CRASH LOOP: java was started 335 times in 55 s (6.1 per second) and 335 of those ended with a non-zero exit code after a median 54 ms; 0 failed starts in the baseline |
| java healthy__r1 | NO CRASH LOOP (most: sleep 0 failed of 969 starts; the bars are 3 failed starts of one program and 0.5 per second, 50% of its starts, 50% of them reaped by the parent, at most 1 in the baseline) |
| node fault__r1 | A PROGRAM IS IN A CRASH LOOP: node was started 254 times in 55 s (4.6 per second) and 254 of those ended with a non-zero exit code after a median 111 ms; 0 failed starts in the baseline |
| node fault__r2 | A PROGRAM IS IN A CRASH LOOP: node was started 252 times in 55 s (4.6 per second) and 251 of those ended with a non-zero exit code after a median 112 ms; 0 failed starts in the baseline |
| node fault__r3 | A PROGRAM IS IN A CRASH LOOP: node was started 252 times in 55 s (4.6 per second) and 251 of those ended with a non-zero exit code after a median 113 ms; 0 failed starts in the baseline |
| node healthy__r1 | NO CRASH LOOP (most: sleep 0 failed of 964 starts; the bars are 3 failed starts of one program and 0.5 per second, 50% of its starts, 50% of them reaped by the parent, at most 1 in the baseline) |
| python fault__r1 | A PROGRAM IS IN A CRASH LOOP: python3 was started 407 times in 55 s (7.4 per second) and 407 of those ended with a non-zero exit code after a median 28 ms; 0 failed starts in the baseline |
| python fault__r2 | A PROGRAM IS IN A CRASH LOOP: python3 was started 411 times in 55 s (7.5 per second) and 411 of those ended with a non-zero exit code after a median 28 ms; 0 failed starts in the baseline |
| python fault__r3 | A PROGRAM IS IN A CRASH LOOP: python3 was started 409 times in 55 s (7.4 per second) and 409 of those ended with a non-zero exit code after a median 28 ms; 0 failed starts in the baseline |
| python healthy__r1 | NO CRASH LOOP (most: sshd 1 failed of 1 starts; the bars are 3 failed starts of one program and 0.5 per second, 50% of its starts, 50% of them reaped by the parent, at most 1 in the baseline) |

## On all 895 runs

0 false alarms on the other runs (after the fixes in its tool header); healthy twins quiet.

## Lookalikes

- Zombie children (blueprint 48): many failed exits, never reaped.
- A Docker restart loop: real, but it backs off to about 0.1 restarts per second, under this blueprint's bar.
- Host noise: sshd for failed SSH logins, grep exiting 1, modprobe during set-up - well under 0.5 per second.

The bars, and every change made to them after a test, are in the header of the tool (`tools/crash_restarts.py`); the reasons for each change are in `Blueprint/latency/sweeps/results/FIXES.md`.
