# Blueprint 68 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 3 of 3** (go 3/3). **Healthy twins quiet: 1 of 1.** Reversed (the suspect slice as the baseline): quiet on 4 of 4. Other new runs that fired: 0 of 180.

**Sweep of all 1079 runs:** own fault runs 3/3 there, healthy twins fired 0, **other runs fired 0 of 1075**.

**Limit.** Only Go was collected: the Java and Node programs never thrash without a live set (batch-3 pilot), so 3 fault runs and 1 healthy twin.

| run | `swap_rate.py` |
|---|---|
| go fault__r1 | A PROCESS IS THRASHING ON SWAP: gcpause_go (pid 957100) faulted 221202 pages back from swap in 20 s (11060 a second; 0 before) while the host wrote 218948 pages to swap (0 before) |
| go fault__r2 | A PROCESS IS THRASHING ON SWAP: gcpause_go (pid 970084) faulted 230248 pages back from swap in 20 s (11512 a second; 0 before) while the host wrote 228284 pages to swap (0 before) |
| go fault__r3 | A PROCESS IS THRASHING ON SWAP: gcpause_go (pid 982879) faulted 231137 pages back from swap in 20 s (11557 a second; 0 before) while the host wrote 228732 pages to swap (0 before) |
| go healthy__r1 | NO SWAP THRASHING (no swap-ins by a process seen in the baseline) |
