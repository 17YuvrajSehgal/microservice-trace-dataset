# Blueprint 62 results (tool only, 01-12-2026)

Tested on Trillium on its own v4 runs (the controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), and in the sweep of all 895 runs (v2, v3 and v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet.

**Own fault runs found: 9 of 9** (go 3/3, java 3/3, node 3/3). **Healthy twins quiet: 3 of 3.** Reversed (the fault slice as the baseline): quiet on every own run.

| run | `gc_work.py` |
|---|---|
| go fault__r1 | THE GARBAGE COLLECTOR IS BUSY: gcpause_go (pid 1374664) - it handed memory back 1067 times per second (4 before) while its CPU rose from 49 to 148 ms per second |
| go fault__r2 | THE GARBAGE COLLECTOR IS BUSY: gcpause_go (pid 1386522) - it handed memory back 1211 times per second (7 before) while its CPU rose from 54 to 158 ms per second |
| go fault__r3 | THE GARBAGE COLLECTOR IS BUSY: gcpause_go (pid 1398321) - it handed memory back 1102 times per second (5 before) while its CPU rose from 50 to 156 ms per second |
| go healthy__r1 | NO BUSY COLLECTOR (most: python3 (pid 1410071) collector 0.0 ms/s, hand-back 17/s (17 before), cpu 15 -> 15 ms/s; the bars are collector threads at 50 ms/s and 5x the baseline, or 50 madvise per second at 10x the baseline with 1.5 |
| java fault__r1 | THE GARBAGE COLLECTOR IS BUSY: ticker (pid 1327796) - its collector threads used 157 ms of CPU per second (0.1 before) |
| java fault__r2 | THE GARBAGE COLLECTOR IS BUSY: ticker (pid 1339498) - its collector threads used 151 ms of CPU per second (0.1 before) |
| java fault__r3 | THE GARBAGE COLLECTOR IS BUSY: java (pid 1351146) - its collector threads used 152 ms of CPU per second (0.1 before) |
| java healthy__r1 | NO BUSY COLLECTOR (most: python3 (pid 1362814) collector 0.0 ms/s, hand-back 17/s (17 before), cpu 16 -> 16 ms/s; the bars are collector threads at 50 ms/s and 5x the baseline, or 50 madvise per second at 10x the baseline with 1.5 |
| node fault__r1 | THE GARBAGE COLLECTOR IS BUSY: node (pid 1421957) - it handed memory back 107 times per second (2 before) while its CPU rose from 55 to 132 ms per second |
| node fault__r2 | THE GARBAGE COLLECTOR IS BUSY: node (pid 1433780) - it handed memory back 110 times per second (2 before) while its CPU rose from 56 to 137 ms per second |
| node fault__r3 | THE GARBAGE COLLECTOR IS BUSY: node (pid 1445578) - it handed memory back 90 times per second (2 before) while its CPU rose from 74 to 147 ms per second |
| node healthy__r1 | NO BUSY COLLECTOR (most: python3 (pid 1457255) collector 0.0 ms/s, hand-back 17/s (17 before), cpu 15 -> 16 ms/s; the bars are collector threads at 50 ms/s and 5x the baseline, or 50 madvise per second at 10x the baseline with 1.5 |

## On all 895 runs

11 alarms on the other runs, all real collector work: toxiproxy under chatty calls (5), a Train Ticket JVM or otelcol-contrib under the memory cap (3), Train Ticket JVMs under svc_net (3). Healthy twins quiet.

## Lookalikes

- Real collection under more load: toxiproxy (Go) under chatty calls' extra traffic.
- A JVM squeezed by a memory cap, or collecting after a restart (Train Ticket svc_mem_cap, svc_net).
- Thread churn: a thread-per-connection server releases each stack with madvise, but starts one thread per release.

The bars, and every change made to them after a test, are in the header of the tool (`tools/gc_work.py`); the reasons for each change are in `Blueprint/latency/sweeps/results/FIXES.md`.
