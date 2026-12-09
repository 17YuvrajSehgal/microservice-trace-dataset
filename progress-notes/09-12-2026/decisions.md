# 09-12-2026 decisions

## v4 batch 4 on a second VM (stratatrace-v4-b4)
- Same shape and zone as stratatrace-ss-v3, so the two batches run side by side (project quota now 24/24 CPUs).
- 5 problems registered in fault_catalog 7 before any run: file_scan (G6), bad_port (E12), wrong_dns (D10),
  inode_full (C2), writeback_throttle (C7). C6 left out by rule 1 (it is slow_device seen from the request path).
- Pilot (C, one fault run each) found two calibration faults; fixed before the batch, noted in each problem.sh:
  - wrong_dns: errors come in bursts every ~3.4 s (connect timeout), so their median is 0. Check served requests
    falling instead (400 -> 0/s). The fault itself worked (hosts entry, ARP FAILED).
  - writeback_throttle: 64 KB writes never reached the 4 MB dirty limit (the disk kept up). 1 MB writes: fault
    0.19 -> 5.5 ms (C and Python), healthy 0.17 ms flat. Traces are ~2.5x bigger (~400 MB per run, no loss).
- Batch 4 started 07:07 UTC, 100 runs.

## Batch 3: page_cache_stolen/java rejected and re-collected
- Run 1 unconfirmed (2.2 -> 18.9 MB/s). Not a weak fault: the JVM's own ~428 MB plus the 512 MB file exceeded the
  shared 800M limit, so the cache was already reclaimed in the healthy part (Go: 0 MB/s, rss 6 MB).
- Fix: per-language limit, Java 1300M. Rejected run kept in ~/rejected/ on the VM. The pair is redone right after
  batch 3 ends (follow-up script), before the VM shuts down.
- Why not lower the bar: a baseline that already shows the fault would teach a blueprint the wrong "normal".

## Per-run quality gate (both VMs, every 10 min)
- verdict (confirmed / quiet), check_profile RESULT OK and no lost events, injection.txt with 3 snapshots,
  verification.png, a kernel trace. Only runs passing all of these are used for blueprints.
