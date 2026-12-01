# Blueprint 41 results (tool only, 27-11-2026)

Tested on the Trillium login node, 26/27-11-2026, on the 20 group-4 runs (`rt_hog`, `mtu_blackhole`, `login_bruteforce`, `unexpected_exec`, 5 each). Every tool was run on all 20 runs and reversed (baseline as suspect). Slices in `work/v3bp_g4/` on Trillium. NOT yet run on the earlier runs (needs a SLURM job). Logs: the per-container files in each run's `logs/`; 60 s from the injection against the 60 s before.

| run | `log_errors.py` on `login_bruteforce` (lines in 60 s, 0 before in every run) |
|---|---|
| r1 | user `err=Unauthorized` 1,160 (19.3/s); front-end `Error with log in` 1,160 |
| r2 | 851 (14.2/s) |
| r3 | 923 (15.4/s) |
| r4 | 797 (13.3/s) |
| r5 | 989 (16.5/s) |

Also a verdict on all 5 `mtu_blackhole` runs: the catalogue's `circuit breaker is open` and the
front-end's error answers (about 30 per second, 0 before) - real errors of that fault. Quiet on
the 10 `rt_hog` and `unexpected_exec` runs. Reversed (30 s before the injection against the 30 s
before that, inside the logged time) quiet in all 20.

History: the first version counted the Java agents' span-export lines (status codes in them); the
reversed check fired in all 4 families. They are left out since run 1. A window that starts
before the logs do is reported as NOT JUDGED.

## On all 895 runs

From the re-test after the sweep's fixes (01-12-2026): `log_errors.py` on 895 runs (v2, v3 and v4), with slices cut as the sweep job does (`Blueprint/latency/sweeps/`); every verdict is in `sweeps/results/`.

Own fault runs found: sockshop 5 of 5. Healthy twins and normal runs that fired: 0. Other problems' runs that fired: 111 (svc_mem_cap 16, error_storm 9, slow_db 8, anomaly_net 7, code_rate_limit 5, conn_pool_exhaustion 5, db_table_lock 5, dependency_outage 5, disk_full 5, dns_delay 5, dns_delay_jvm 5, fd_exhaustion 5, mtu_blackhole 5, net_bandwidth 5, pid_limit 5, port_exhaustion 5, slow_client 5, svc_cpu_cap 3, code_event_loop_block 1, cpu_starvation 1, lock_contention 1).

Why the 111 fire: real new error streams of other faults (gateway errors, circuit breakers, MySQL exceptions); none is about logins, and this blueprint confirms only failed-login messages, so 0 at the blueprint level.

Changes made to the tool after the sweep, and why, are in its header and in `sweeps/results/FIXES.md`.
