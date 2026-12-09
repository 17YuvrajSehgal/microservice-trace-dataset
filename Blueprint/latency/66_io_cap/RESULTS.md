# Blueprint 66 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the suspect slice as the baseline): quiet on 20 of 20. Other new runs that fired: 0 of 164.

**Sweep of all 1079 runs:** own fault runs 15/15 there, healthy twins fired 0, **other runs fired 9 of 1059**.

Other runs that fired in the sweep, by problem:

- rt_hog: 5  e.g. rt_hog__sockshop__aggressive-steady__fault__r3: I/O IS HELD BACK BEFORE THE DEVICE: WTJourn.Flusher (pid 2146) syncs are blocked 79.6 ms on average (6.21 ms before, x13), while every device stage is as fast as before (largest change x1.0)
- error_storm: 1  e.g. error_storm__sockshop__aggressive-steady__fault__r2: I/O IS HELD BACK BEFORE THE DEVICE: WTJourn.Flusher (pid 17634) syncs are blocked 10.5 ms on average (2.02 ms before, x5), while every device stage is as fast as before (largest chang
- svc_mem_cap: 1  e.g. svc_mem_cap__trainticket__aggressive-steady__fault__r1: I/O IS HELD BACK BEFORE THE DEVICE: dockerd (pid 12408) syncs are blocked 7.1 ms on average (0.75 ms before, x9), while every device stage is as fast as before (largest change x1.6
- svc_cpu_cap: 1  e.g. svc_cpu_cap__sockshop__subtle-steady__fault__r3: I/O IS HELD BACK BEFORE THE DEVICE: mongod (pid 17634) syncs are blocked 25.7 ms on average (4.23 ms before, x6), while every device stage is as fast as before (largest change x1.0) - an
- slow_db: 1  e.g. slow_db__sockshop__subtle-steady__fault__r1: I/O IS HELD BACK BEFORE THE DEVICE: mongod (pid 17634) syncs are blocked 15.2 ms on average (3.01 ms before, x5), while every device stage is as fast as before (largest change x1.1) - an I/O

**Limit.** Fires on 9 other runs, 5 of them rt_hog: a database journal's syncs wait blocked because the threads that finish its I/O are starved of CPU - CPU starvation one step away, which the blocked-time count cannot see. Rule out CPU starvation (blueprints 8, 39) before calling an I/O limit. The others are CPU or memory caps and one slow database, near the bar.

| run | `blk_wait.py` |
|---|---|
| c fault__r1 | I/O IS HELD BACK BEFORE THE DEVICE: iostall_c (pid 456582) syncs are blocked 49.4 ms on average (4.09 ms before, x12), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| c fault__r2 | I/O IS HELD BACK BEFORE THE DEVICE: iostall_c (pid 470210) syncs are blocked 49.3 ms on average (4.19 ms before, x12), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| c fault__r3 | I/O IS HELD BACK BEFORE THE DEVICE: iostall_c (pid 483928) syncs are blocked 49.3 ms on average (3.95 ms before, x12), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| go fault__r1 | I/O IS HELD BACK BEFORE THE DEVICE: iostall_go (pid 511418) syncs are blocked 48.7 ms on average (3.66 ms before, x13), while every device stage is as fast as before (largest change x1.1) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| go fault__r2 | I/O IS HELD BACK BEFORE THE DEVICE: iostall_go (pid 525523) syncs are blocked 48.7 ms on average (3.29 ms before, x15), while every device stage is as fast as before (largest change x1.4) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| go fault__r3 | I/O IS HELD BACK BEFORE THE DEVICE: iostall_go (pid 539768) syncs are blocked 48.6 ms on average (3.34 ms before, x15), while every device stage is as fast as before (largest change x1.1) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| java fault__r1 | I/O IS HELD BACK BEFORE THE DEVICE: java (pid 568089) syncs are blocked 48.9 ms on average (3.27 ms before, x15), while every device stage is as fast as before (largest change x1.1) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| java fault__r2 | I/O IS HELD BACK BEFORE THE DEVICE: java (pid 581775) syncs are blocked 48.8 ms on average (3.19 ms before, x15), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| java fault__r3 | I/O IS HELD BACK BEFORE THE DEVICE: java (pid 595516) syncs are blocked 48.8 ms on average (3.15 ms before, x16), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| node fault__r1 | I/O IS HELD BACK BEFORE THE DEVICE: node (pid 677541) syncs are blocked 48.6 ms on average (3.17 ms before, x15), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| node fault__r2 | I/O IS HELD BACK BEFORE THE DEVICE: node (pid 691262) syncs are blocked 48.6 ms on average (3.20 ms before, x15), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| node fault__r3 | I/O IS HELD BACK BEFORE THE DEVICE: node (pid 704974) syncs are blocked 48.8 ms on average (3.11 ms before, x16), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| python fault__r1 | I/O IS HELD BACK BEFORE THE DEVICE: python3 (pid 622904) syncs are blocked 48.9 ms on average (3.36 ms before, x15), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| python fault__r2 | I/O IS HELD BACK BEFORE THE DEVICE: python3 (pid 636525) syncs are blocked 48.9 ms on average (3.21 ms before, x15), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| python fault__r3 | I/O IS HELD BACK BEFORE THE DEVICE: python3 (pid 650250) syncs are blocked 48.9 ms on average (3.24 ms before, x15), while every device stage is as fast as before (largest change x1.2) - an I/O limit on the writer (io.max) or a throttle above the block layer |
| c healthy__r1 | NO SLOW SYNCS (most: iostall_c (pid 497754) x1.0, mean 3.99 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
| go healthy__r1 | NO SLOW SYNCS (most: iostall_go (pid 553898) x1.1, mean 3.36 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
| java healthy__r1 | NO SLOW SYNCS (most: java (pid 609129) x1.0, mean 3.24 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
| node healthy__r1 | NO SLOW SYNCS (most: node (pid 718708) x0.9, mean 3.17 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
| python healthy__r1 | NO SLOW SYNCS (most: python3 (pid 663870) x1.0, mean 3.14 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
