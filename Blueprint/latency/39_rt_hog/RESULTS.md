# Blueprint 39 results (tool only, 27-11-2026)

Tested on the Trillium login node, 26/27-11-2026, on the 20 group-4 runs (`rt_hog`, `mtu_blackhole`, `login_bruteforce`, `unexpected_exec`, 5 each). Every tool was run on all 20 runs and reversed (baseline as suspect). Slices in `work/v3bp_g4/` on Trillium. NOT yet run on the earlier runs (needs a SLURM job).

| run | `rt_cpu.py` on `rt_hog` |
|---|---|
| r1 | `python3` (priority -51) on CPU 11 for 90% of the slice, 0% before |
| r2 | 97% |
| r3 | 98% |
| r4 | 88% |
| r5 | 93% |

Quiet on the other 15 group-4 runs; reversed quiet in all 20. Bars (50% of the slice, at most 5%
before) set before the first run. Metric verification: the idle share of CPU 11 fell from
0.35-0.40 to 0.026-0.029.

## On all 895 runs

From the sweep of tools 33-64 (30-11-2026): `rt_cpu.py` on 895 runs (v2, v3 and v4), with slices cut as the sweep job does (`Blueprint/latency/sweeps/`); every verdict is in `sweeps/results/`. The v4 programs (the same problem in C, Go, Java, Python and Node) are the controlled runs above.

Own fault runs found: controlled 15 of 15, sockshop 5 of 5. Healthy twins and normal runs that fired: 0. Other problems' runs that fired: 9 (priority_inversion 9).

Why the 9 fire: priority_inversion's mid threads are real-time spinners (blueprint 11's problem).

Changes made to the tool after the sweep, and why, are in its header and in `sweeps/results/FIXES.md`.
