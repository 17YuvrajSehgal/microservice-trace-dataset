# Blueprint 34 results (tool only, 25-11-2026, login node)

Fault runs: the 5 v3 `port_scan` runs (200 connection attempts per second from the front-end's
network namespace to ports 1-1024 of the 15 other containers).

| runs | result |
|---|---|
| `port_scan`, 5 | 5 of 5: 172.18.0.3 (the front-end's address) tried 3,904-3,910 different address-and-port pairs in 20 s (262 ports on 15 addresses, 195-196 per second), 100% refused, 4 pairs in the baseline; the packets were sent by `python3` in the host's pid namespace |
| reversed, 5 | quiet in 5 |
| other v3 slices, 15 (`db_table_lock`, `slow_client`, `net_bandwidth`) | quiet; the most any other address tried was 4 pairs on 1 port |

Not yet run on the 347 sweep runs (the sweep kept no slices; needs a SLURM job). The bars
(200 pairs, 50 ports, 10 times) were set before the first run and not changed.

## On all 895 runs

From the sweep of tools 33-64 (30-11-2026): `scan_fanout.py` on 895 runs (v2, v3 and v4), with slices cut as the sweep job does (`Blueprint/latency/sweeps/`); every verdict is in `sweeps/results/`. The v4 programs (the same problem in C, Go, Java, Python and Node) are the controlled runs above.

Own fault runs found: controlled 15 of 15, sockshop 5 of 5. Healthy twins and normal runs that fired: 0. Other problems' runs that fired: 0 (none).

Changes made to the tool after the sweep, and why, are in its header and in `sweeps/results/FIXES.md`.
