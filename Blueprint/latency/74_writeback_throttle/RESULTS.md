# Blueprint 74 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the suspect slice as the baseline): quiet on 20 of 20. Other new runs that fired: 0 of 164.

**Sweep of all 1079 runs:** own fault runs 15/15 there, healthy twins fired 0, **other runs fired 0 of 1059**.

| run | `dirty_throttle.py` |
|---|---|
| c fault__r1 | A WRITER IS HELD AT THE DIRTY LIMIT: iostall_c (pid 2226591) was made to wait in balance_dirty_pages 9979 times in 20 s (0 before); its writes took 2.996 ms on average (0.169 ms before), 325 a second (1001 before) |
| c fault__r2 | A WRITER IS HELD AT THE DIRTY LIMIT: iostall_c (pid 2240809) was made to wait in balance_dirty_pages 7450 times in 20 s (0 before); its writes took 5.287 ms on average (0.186 ms before), 186 a second (1001 before) |
| c fault__r3 | A WRITER IS HELD AT THE DIRTY LIMIT: iostall_c (pid 2255057) was made to wait in balance_dirty_pages 7458 times in 20 s (0 before); its writes took 5.299 ms on average (0.181 ms before), 186 a second (1001 before) |
| go fault__r1 | A WRITER IS HELD AT THE DIRTY LIMIT: iostall_go (pid 2283456) was made to wait in balance_dirty_pages 8458 times in 20 s (0 before); its writes took 4.361 ms on average (0.175 ms before), 228 a second (975 before) |
| go fault__r2 | A WRITER IS HELD AT THE DIRTY LIMIT: iostall_go (pid 2299055) was made to wait in balance_dirty_pages 8115 times in 20 s (0 before); its writes took 4.092 ms on average (0.184 ms before), 236 a second (973 before) |
| go fault__r3 | A WRITER IS HELD AT THE DIRTY LIMIT: iostall_go (pid 2314549) was made to wait in balance_dirty_pages 5847 times in 20 s (0 before); its writes took 5.572 ms on average (0.182 ms before), 179 a second (976 before) |
| java fault__r1 | A WRITER IS HELD AT THE DIRTY LIMIT: java (pid 2345818) was made to wait in balance_dirty_pages 5853 times in 20 s (0 before); its writes took 5.251 ms on average (0.208 ms before), 186 a second (1007 before) |
| java fault__r2 | A WRITER IS HELD AT THE DIRTY LIMIT: VM Periodic Tas (pid 2360839) was made to wait in balance_dirty_pages 7956 times in 20 s (0 before); its writes took 4.897 ms on average (0.196 ms before), 200 a second (1007 before) |
| java fault__r3 | A WRITER IS HELD AT THE DIRTY LIMIT: java (pid 2374972) was made to wait in balance_dirty_pages 7576 times in 20 s (0 before); its writes took 4.986 ms on average (0.192 ms before), 195 a second (1007 before) |
| node fault__r1 | A WRITER IS HELD AT THE DIRTY LIMIT: node (pid 2460036) was made to wait in balance_dirty_pages 4964 times in 20 s (0 before); its writes took 4.397 ms on average (0.189 ms before), 178 a second (766 before) |
| node fault__r2 | A WRITER IS HELD AT THE DIRTY LIMIT: node (pid 2474031) was made to wait in balance_dirty_pages 5016 times in 20 s (0 before); its writes took 4.385 ms on average (0.188 ms before), 180 a second (764 before) |
| node fault__r3 | A WRITER IS HELD AT THE DIRTY LIMIT: node (pid 2488040) was made to wait in balance_dirty_pages 5016 times in 20 s (0 before); its writes took 4.383 ms on average (0.190 ms before), 179 a second (764 before) |
| python fault__r1 | A WRITER IS HELD AT THE DIRTY LIMIT: python3 (pid 2403475) was made to wait in balance_dirty_pages 7490 times in 20 s (0 before); its writes took 5.153 ms on average (0.187 ms before), 190 a second (1002 before) |
| python fault__r2 | A WRITER IS HELD AT THE DIRTY LIMIT: python3 (pid 2417566) was made to wait in balance_dirty_pages 7470 times in 20 s (0 before); its writes took 5.142 ms on average (0.224 ms before), 190 a second (1002 before) |
| python fault__r3 | A WRITER IS HELD AT THE DIRTY LIMIT: python3 (pid 2431565) was made to wait in balance_dirty_pages 7706 times in 20 s (0 before); its writes took 4.682 ms on average (0.189 ms before), 209 a second (1002 before) |
| c healthy__r1 | NO WRITER HELD AT THE DIRTY LIMIT (most: iostall_c (pid 2269171) 0 times, 0 before; the bars are 50 in the slice and at most 5 before, for a process with 100+ writes before) |
| go healthy__r1 | NO WRITER HELD AT THE DIRTY LIMIT (most: iostall_go (pid 2330355) 0 times, 0 before; the bars are 50 in the slice and at most 5 before, for a process with 100+ writes before) |
| java healthy__r1 | NO WRITER HELD AT THE DIRTY LIMIT (most: java (pid 2389135) 0 times, 0 before; the bars are 50 in the slice and at most 5 before, for a process with 100+ writes before) |
| node healthy__r1 | NO WRITER HELD AT THE DIRTY LIMIT (most: node (pid 2501976) 0 times, 0 before; the bars are 50 in the slice and at most 5 before, for a process with 100+ writes before) |
| python healthy__r1 | NO WRITER HELD AT THE DIRTY LIMIT (most: python3 (pid 2445738) 0 times, 0 before; the bars are 50 in the slice and at most 5 before, for a process with 100+ writes before) |
