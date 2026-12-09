# Blueprint 65 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the suspect slice as the baseline): quiet on 20 of 20. Other new runs that fired: 0 of 164.

**Sweep of all 1079 runs:** own fault runs 15/15 there, healthy twins fired 0, **other runs fired 4 of 1059**.

Other runs that fired in the sweep, by problem:

- nagle_delayed_ack: 3  e.g. nagle_delayed_ack__trainticket__aggressive-steady__fault__r2: THE DEVICE IS SLOW: dockerd (pid 12408) syncs are blocked 15.4 ms on average (0.80 ms before, x19); on device 8:0 each I/O's device stage takes 9.26 ms (0.745 ms before
- svc_mem_cap: 1  e.g. svc_mem_cap__trainticket__subtle-steady__fault__r1: THE DEVICE IS SLOW: containerd (pid 11820) syncs are blocked 7.8 ms on average (0.96 ms before, x8); on device 8:0 each I/O's device stage takes 4.72 ms (0.707 ms before, x7)

**Limit.** Fires on 4 Train Ticket runs whose shared cloud disk really was slower in that window (the device stage several times slower): a true slow device, not the injected one.

| run | `blk_wait.py` |
|---|---|
| c fault__r1 | THE DEVICE IS SLOW: iostall_c (pid 179432) syncs are blocked 86.1 ms on average (3.83 ms before, x22); on device 252:0 each I/O's remap stage takes 20.46 ms (0.001 ms before, x21005) |
| c fault__r2 | THE DEVICE IS SLOW: iostall_c (pid 193325) syncs are blocked 86.5 ms on average (3.65 ms before, x24); on device 252:0 each I/O's remap stage takes 20.55 ms (0.001 ms before, x21094) |
| c fault__r3 | THE DEVICE IS SLOW: iostall_c (pid 207230) syncs are blocked 86.5 ms on average (3.80 ms before, x23); on device 252:0 each I/O's remap stage takes 20.55 ms (0.001 ms before, x20947) |
| go fault__r1 | THE DEVICE IS SLOW: iostall_go (pid 234683) syncs are blocked 86.5 ms on average (3.98 ms before, x22); on device 252:0 each I/O's remap stage takes 20.56 ms (0.001 ms before, x20121) |
| go fault__r2 | THE DEVICE IS SLOW: iostall_go (pid 248853) syncs are blocked 86.7 ms on average (3.81 ms before, x23); on device 252:0 each I/O's remap stage takes 20.58 ms (0.001 ms before, x20497) |
| go fault__r3 | THE DEVICE IS SLOW: iostall_go (pid 263085) syncs are blocked 86.3 ms on average (3.82 ms before, x23); on device 252:0 each I/O's remap stage takes 20.55 ms (0.001 ms before, x20207) |
| java fault__r1 | THE DEVICE IS SLOW: java (pid 291437) syncs are blocked 86.5 ms on average (3.87 ms before, x22); on device 252:0 each I/O's remap stage takes 20.55 ms (0.001 ms before, x23755) |
| java fault__r2 | THE DEVICE IS SLOW: java (pid 305322) syncs are blocked 86.5 ms on average (3.89 ms before, x22); on device 252:0 each I/O's remap stage takes 20.55 ms (0.001 ms before, x23652) |
| java fault__r3 | THE DEVICE IS SLOW: java (pid 319188) syncs are blocked 86.7 ms on average (3.80 ms before, x23); on device 252:0 each I/O's remap stage takes 20.58 ms (0.001 ms before, x23935) |
| node fault__r1 | THE DEVICE IS SLOW: node (pid 401871) syncs are blocked 86.6 ms on average (4.21 ms before, x21); on device 252:0 each I/O's remap stage takes 20.54 ms (0.001 ms before, x19886) |
| node fault__r2 | THE DEVICE IS SLOW: node (pid 415504) syncs are blocked 86.6 ms on average (4.00 ms before, x22); on device 252:0 each I/O's remap stage takes 20.53 ms (0.001 ms before, x20185) |
| node fault__r3 | THE DEVICE IS SLOW: node (pid 429250) syncs are blocked 86.6 ms on average (3.92 ms before, x22); on device 252:0 each I/O's remap stage takes 20.55 ms (0.001 ms before, x20927) |
| python fault__r1 | THE DEVICE IS SLOW: python3 (pid 346660) syncs are blocked 86.3 ms on average (3.70 ms before, x23); on device 252:0 each I/O's remap stage takes 20.53 ms (0.001 ms before, x21861) |
| python fault__r2 | THE DEVICE IS SLOW: python3 (pid 360505) syncs are blocked 86.2 ms on average (3.75 ms before, x23); on device 252:0 each I/O's remap stage takes 20.55 ms (0.001 ms before, x21564) |
| python fault__r3 | THE DEVICE IS SLOW: python3 (pid 374309) syncs are blocked 85.9 ms on average (3.76 ms before, x23); on device 252:0 each I/O's remap stage takes 20.48 ms (0.001 ms before, x20875) |
| c healthy__r1 | NO SLOW SYNCS (most: iostall_c (pid 220965) x1.0, mean 4.06 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
| go healthy__r1 | NO SLOW SYNCS (most: iostall_go (pid 277303) x1.0, mean 3.79 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
| java healthy__r1 | NO SLOW SYNCS (most: java (pid 332941) x1.0, mean 3.71 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
| node healthy__r1 | NO SLOW SYNCS (most: node (pid 442956) x1.0, mean 4.02 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
| python healthy__r1 | NO SLOW SYNCS (most: python3 (pid 388096) x1.0, mean 3.68 ms; the bar is 5x and 5 ms for a process with 20+ syncs before) |
