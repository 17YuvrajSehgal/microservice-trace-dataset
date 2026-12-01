# Blueprint 24 results (tool only, 17-11-2026)

`mem_growth.py` on every v2 run of both applications (304): one 30 s slice of memory system
calls, 30 s after the injection (normal runs: 130 s after the trace start). SLURM jobs
2879871 (first rule, 21 min) and 2880078 (with the kept-share rule and the thread count,
22 min), one Trillium node each, shared with blueprint 23. Outputs:
`work/dx_check/sweep_cd/*.mem`, `work/dx_check/sweep_cd2/*.mem`.

| runs | verdict (final rule) | numbers |
|---|---|---|
| `code_unbounded_cache`, 5 | MEMORY ONLY GROWS | `node` took 413-431 MB in 30 s (13.8-14.4 MB/s), 100% of the seconds, keeps 21-22%, 0 threads started |
| `dependency_outage` Sock Shop, 5 | MEMORY GROWS WITH NEW THREADS | one `java` took 312-344 MB, keeps 21%, started 1,470-1,616 threads |
| all other runs, 292 | NO STEADY MEMORY GROWTH | largest steady growth that keeps under 10%: one `java`, 17-29 MB of about 2 GB asked (1%) |
| 2 runs | no result: the slice cut failed (`anomaly_mem_subtle_steady_r3`, `svc_mem_cap_aggressive_steady_r5`) | |

Leak verdict: 5 of 5, 0 false alarms in 297.

Rule history:

| rule | fault runs | false alarms |
|---|---|---|
| first: 0.5 MB/s, 80% of the seconds, at most 50% in one second | 5 of 5 | 97 other Sock Shop runs (one `java`, almost every family, also 9 of 10 `normal`), 0 on Train Ticket |
| + keeps 10% of what it asked for | 5 of 5 | 5 (`dependency_outage`) |
| + growth above 2 MB per thread started (applied to the saved outputs) | 5 of 5 | 0 |

Large one-off requests are rejected by the one-second rule: `stress-ng-vm` (22.5 and 35.3 GB,
100% in one second), restarted JVMs in `svc_mem_cap` (246-410 MB, 33-57% in one second,
growing in 33-50% of the seconds).

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



(top)

### Blueprint: the memory of one process only grows (a leak, or a cache with no limit)

| | |
|---|---|
| Problem class | Resource leak (a code defect) |
| Root cause this blueprint confirms or rejects | One process keeps taking memory from the kernel in every second and gives little back, while it does its normal work |
| Evidence | An LTTng kernel trace only, with the `brk`, `mmap`, `munmap` system calls and `sched_process_fork` |
| Not used | Logs, metrics, source code |

**When to use this.** Nothing is slow or failing yet. A container's memory use climbs for as
long as traffic arrives, or a service was killed for memory and nobody knows what filled it.

> **Honest status.** Calibrated on the 5 labelled `code_unbounded_cache` runs (Sock Shop
> front-end: 64 kB kept per request, never freed) and checked on all other v2 runs. Two
> rules were added after sweeps (Part 4). Tool only; the agent has not been run on it.

---

## Part 1. Background

A process gets memory with `mmap` (a new region) or `brk` (a longer heap) and returns it
with `munmap`. The tool adds these up per process and per second.

| | this fault | a healthy JVM | a JVM whose dependency is frozen |
|---|---|---|---|
| net growth in 30 s | **413-431 MB** | 17-29 MB | 312-344 MB |
| share of the seconds with growth | 100% | 90-100% | 100% |
| kept, of what it asked for | **21-22%** | 1% | 21% |
| threads started in the 30 s | **0** | few | 1,470-1,616 |

So growth alone is not enough. A garbage-collected runtime asks for and returns gigabytes
and keeps almost nothing. And a service whose requests pile up starts a thread per request,
and each thread maps a stack: its memory grows, but nothing leaks.

---

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **5 of 5 fault runs, 0 false alarms in 297 other runs** (final rule). The 5
  `dependency_outage` runs get the "new threads" verdict.
- **Two rules were added after sweeps.** (1) The process must keep 10% of what it asked for;
  without it one JVM fired in 97 other Sock Shop runs (17-29 MB kept of about 2 GB asked).
  (2) Growth of up to 2 MB per thread started is a pile-up; without it the 5
  `dependency_outage` runs fired. Rule (2) was applied to the saved outputs of job 2880078,
  not run again on the slices.
- **It sees what is asked from the kernel, not what is used.** Memory a runtime takes once
  and reuses inside (a JVM heap at its full size) shows no growth here even if the program
  leaks objects inside it. A JVM also returns memory by remapping it without access, which
  this tool does not count.
- **A slow leak is below the bar.** The bar is 0.5 MB/s; this defect is 14 MB/s.
- **One defect in one runtime** (Node). Not tested on a leaking Go or Java service.
