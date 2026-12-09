# Blueprint 71 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the suspect slice as the baseline): quiet on 20 of 20. Other new runs that fired: 0 of 164.

**Sweep of all 1079 runs:** own fault runs 15/15 there, healthy twins fired 0, **other runs fired 0 of 1059**.

| run | `conn_fail.py` |
|---|---|
| c fault__r1 | A CLIENT CONNECTS TO A WRONG PORT: svc_c (pid 469047) tried 127.0.0.1:9101 8000 times in 20 s (8000 refused at once, none succeeded, 346 connections accepted on this host), a destination it did not use before: nothing listens there |
| c fault__r2 | A CLIENT CONNECTS TO A WRONG PORT: svc_c (pid 482103) tried 127.0.0.1:9101 8000 times in 20 s (8000 refused at once, none succeeded, 346 connections accepted on this host), a destination it did not use before: nothing listens there |
| c fault__r3 | A CLIENT CONNECTS TO A WRONG PORT: svc_c (pid 495154) tried 127.0.0.1:9101 8000 times in 20 s (8000 refused at once, none succeeded, 347 connections accepted on this host), a destination it did not use before: nothing listens there |
| go fault__r1 | A CLIENT CONNECTS TO A WRONG PORT: svc_go (pid 521348) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 344 connections accepted on this host), a destination it did not use before: nothing listens there |
| go fault__r2 | A CLIENT CONNECTS TO A WRONG PORT: svc_go (pid 534568) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 345 connections accepted on this host), a destination it did not use before: nothing listens there |
| go fault__r3 | A CLIENT CONNECTS TO A WRONG PORT: svc_go (pid 547616) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 344 connections accepted on this host), a destination it did not use before: nothing listens there |
| java fault__r1 | A CLIENT CONNECTS TO A WRONG PORT: VM Periodic Tas (pid 573942) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 345 connections accepted on this host), a destination it did not use before: nothing listens there |
| java fault__r2 | A CLIENT CONNECTS TO A WRONG PORT: VM Periodic Tas (pid 587066) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 345 connections accepted on this host), a destination it did not use before: nothing listens there |
| java fault__r3 | A CLIENT CONNECTS TO A WRONG PORT: client (pid 600393) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 347 connections accepted on this host), a destination it did not use before: nothing listens there |
| node fault__r1 | A CLIENT CONNECTS TO A WRONG PORT: node (pid 680060) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 342 connections accepted on this host), a destination it did not use before: nothing listens there |
| node fault__r2 | A CLIENT CONNECTS TO A WRONG PORT: node (pid 692815) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 341 connections accepted on this host), a destination it did not use before: nothing listens there |
| node fault__r3 | A CLIENT CONNECTS TO A WRONG PORT: node (pid 705720) tried 127.0.0.1:9101 7999 times in 20 s (0 refused at once, none succeeded, 343 connections accepted on this host), a destination it did not use before: nothing listens there |
| python fault__r1 | A CLIENT CONNECTS TO A WRONG PORT: python3 (pid 626653) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 345 connections accepted on this host), a destination it did not use before: nothing listens there |
| python fault__r2 | A CLIENT CONNECTS TO A WRONG PORT: python3 (pid 640061) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 347 connections accepted on this host), a destination it did not use before: nothing listens there |
| python fault__r3 | A CLIENT CONNECTS TO A WRONG PORT: python3 (pid 653394) tried 127.0.0.1:9101 8000 times in 20 s (0 refused at once, none succeeded, 345 connections accepted on this host), a destination it did not use before: nothing listens there |
| c healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
| go healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
| java healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
| node healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
| python healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
