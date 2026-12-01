# Blueprint 59 results (tool only, 01-12-2026)

Tested on Trillium on its own v4 runs (the controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), and in the sweep of all 895 runs (v2, v3 and v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet.

**Own fault runs found: 12 of 15** (c 3/3, go 3/3, java 3/3, node 0/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the fault slice as the baseline): quiet on every own run.

| run | `accept_backlog.py` |
|---|---|
| c fault__r1 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: svc_c (pid 3988431) accepted 50 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the q |
| c fault__r2 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: svc_c (pid 4056098) accepted 49 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the q |
| c fault__r3 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: svc_c (pid 4123731) accepted 49 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the q |
| c healthy__r1 | NO ACCEPT BACKLOG (most: svc_c (pid 4191437) 400.0 accepted per second, queue empty in 20% of the calls, 20% before; the bars are 20 connections accepted per second, the queue found empty in at most 5% of the calls, in 10% or more |
| go fault__r1 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: svc_go (pid 96812) accepted 48 connections per second and found its listening queue empty in 0% of its accept calls (22% in the baseline, at 400 per second): connections wait in the qu |
| go fault__r2 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: svc_go (pid 108641) accepted 48 connections per second and found its listening queue empty in 0% of its accept calls (22% in the baseline, at 400 per second): connections wait in the q |
| go fault__r3 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: svc_go (pid 120439) accepted 48 connections per second and found its listening queue empty in 0% of its accept calls (22% in the baseline, at 400 per second): connections wait in the q |
| go healthy__r1 | NO ACCEPT BACKLOG (most: svc_go (pid 132274) 400.0 accepted per second, queue empty in 22% of the calls, 24% before; the bars are 20 connections accepted per second, the queue found empty in at most 5% of the calls, in 10% or more |
| java fault__r1 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: acceptor (pid 144520) accepted 49 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the |
| java fault__r2 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: acceptor (pid 212163) accepted 49 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the |
| java fault__r3 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: acceptor (pid 279831) accepted 49 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the |
| java healthy__r1 | NO ACCEPT BACKLOG (most: acceptor (pid 347541) 400.0 accepted per second, queue empty in 20% of the calls, 20% before; the bars are 20 connections accepted per second, the queue found empty in at most 5% of the calls, in 10% or mo |
| node fault__r1 | NO ACCEPT BACKLOG (most: node (pid 749013) 47.7 accepted per second, queue empty in 0% of the calls, 0% before; the bars are 20 connections accepted per second, the queue found empty in at most 5% of the calls, in 10% or more in t |
| node fault__r2 | NO ACCEPT BACKLOG (most: node (pid 760888) 47.8 accepted per second, queue empty in 0% of the calls, 0% before; the bars are 20 connections accepted per second, the queue found empty in at most 5% of the calls, in 10% or more in t |
| node fault__r3 | NO ACCEPT BACKLOG (most: node (pid 772752) 47.5 accepted per second, queue empty in 0% of the calls, 0% before; the bars are 20 connections accepted per second, the queue found empty in at most 5% of the calls, in 10% or more in t |
| node healthy__r1 | NO ACCEPT BACKLOG (most: node (pid 784527) 400.0 accepted per second, queue empty in 0% of the calls, 0% before; the bars are 20 connections accepted per second, the queue found empty in at most 5% of the calls, in 10% or more in  |
| python fault__r1 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: python3 (pid 446883) accepted 49 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the  |
| python fault__r2 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: python3 (pid 514491) accepted 49 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the  |
| python fault__r3 | A SERVER ACCEPTS SLOWER THAN CLIENTS CONNECT: python3 (pid 582140) accepted 49 connections per second and found its listening queue empty in 0% of its accept calls (20% in the baseline, at 400 per second): connections wait in the  |
| python healthy__r1 | NO ACCEPT BACKLOG (most: python3 (pid 649685) 400.0 accepted per second, queue empty in 20% of the calls, 20% before; the bars are 20 connections accepted per second, the queue found empty in at most 5% of the calls, in 10% or mor |

## On all 895 runs

0 false alarms on the other runs; healthy twins quiet. Node runs are not found (a known limit).

## Lookalikes

- A slow handler (blueprint 61's server, blueprint 53): answers are slow but the server still empties its queue.
- More load: the queue is never empty, but the accept rate rises instead of falling.
- Node is not covered: its accept loop met an empty queue in 0% of the calls before and after.

The bars, and every change made to them after a test, are in the header of the tool (`tools/accept_backlog.py`); the reasons for each change are in `Blueprint/latency/sweeps/results/FIXES.md`.
