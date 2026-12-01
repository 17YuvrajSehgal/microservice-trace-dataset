# Blueprint 61 results (tool only, 01-12-2026)

Tested on Trillium on its own v4 runs (the controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), and in the sweep of all 895 runs (v2, v3 and v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the fault slice as the baseline): quiet on every own run.

| run | `gave_up.py` |
|---|---|
| c fault__r1 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3561 of 3563 calls to 127.0.0.1:9100 (178 per second) before any answer, 100% of them 21 ms after the request (a timeout); 0 of 4 in the baseline |
| c fault__r2 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3454 of 3458 calls to 127.0.0.1:9100 (173 per second) before any answer, 100% of them 21 ms after the request (a timeout); 0 of 4 in the baseline |
| c fault__r3 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3413 of 3415 calls to 127.0.0.1:9100 (171 per second) before any answer, 100% of them 21 ms after the request (a timeout); 0 of 4 in the baseline |
| c healthy__r1 | NO CALLS GIVEN UP (most: 127.0.0.1 -> 127.0.0.1:9100 0 of 4, 0% at one time; the bars are 10 calls given up per second, 20% of the calls, 80% of them at one time (within 20%), at most 1% given up in the baseline) |
| go fault__r1 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3572 of 3576 calls to 127.0.0.1:9100 (179 per second) before any answer, 100% of them 21 ms after the request (a timeout); 0 of 4 in the baseline |
| go fault__r2 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3304 of 3307 calls to 127.0.0.1:9100 (165 per second) before any answer, 100% of them 21 ms after the request (a timeout); 0 of 4 in the baseline |
| go fault__r3 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3650 of 3654 calls to 127.0.0.1:9100 (182 per second) before any answer, 100% of them 21 ms after the request (a timeout); 0 of 4 in the baseline |
| go healthy__r1 | NO CALLS GIVEN UP (most: 127.0.0.1 -> 127.0.0.1:9100 0 of 4, 0% at one time; the bars are 10 calls given up per second, 20% of the calls, 80% of them at one time (within 20%), at most 1% given up in the baseline) |
| java fault__r1 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3455 of 3459 calls to 127.0.0.1:9100 (173 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| java fault__r2 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3644 of 3647 calls to 127.0.0.1:9100 (182 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| java fault__r3 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3712 of 3715 calls to 127.0.0.1:9100 (186 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| java healthy__r1 | NO CALLS GIVEN UP (most: 127.0.0.1 -> 127.0.0.1:9100 0 of 4, 0% at one time; the bars are 10 calls given up per second, 20% of the calls, 80% of them at one time (within 20%), at most 1% given up in the baseline) |
| node fault__r1 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3572 of 3577 calls to 127.0.0.1:9100 (179 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| node fault__r2 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3560 of 3562 calls to 127.0.0.1:9100 (178 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| node fault__r3 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3377 of 3383 calls to 127.0.0.1:9100 (169 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| node healthy__r1 | NO CALLS GIVEN UP (most: 127.0.0.1 -> 127.0.0.1:9100 0 of 4, 0% at one time; the bars are 10 calls given up per second, 20% of the calls, 80% of them at one time (within 20%), at most 1% given up in the baseline) |
| python fault__r1 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3576 of 3580 calls to 127.0.0.1:9100 (179 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| python fault__r2 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3738 of 3744 calls to 127.0.0.1:9100 (187 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| python fault__r3 | A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: 127.0.0.1 closed 3450 of 3453 calls to 127.0.0.1:9100 (172 per second) before any answer, 100% of them 20 ms after the request (a timeout); 0 of 4 in the baseline |
| python healthy__r1 | NO CALLS GIVEN UP (most: 127.0.0.1 -> 127.0.0.1:9100 0 of 4, 0% at one time; the bars are 10 calls given up per second, 20% of the calls, 80% of them at one time (within 20%), at most 1% given up in the baseline) |

## On all 895 runs

0 false alarms on the other runs; healthy twins quiet.

## Lookalikes

- Connection churn (blueprint 45): a new connection per call, but every call is answered.
- Chatty calls (blueprint 50): more calls per request, all answered.
- A server that resets connections: the reset comes from the server, not the client.

The bars, and every change made to them after a test, are in the header of the tool (`tools/gave_up.py`); the reasons for each change are in `Blueprint/latency/sweeps/results/FIXES.md`.
