# 0040 · note · Remaining papers, batch 1 of 4 done (19 mechanism references)

- **type:** note
- **date:** 2026-12-10T13:52-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

19 notes written; numbers spot-checked where a PDF text layer exists (all match; the patent is a scan, Franke had no saved text). Known limits for the next blueprint version (blueprints stay frozen): 21 dns_retry sees only sendto+poll; 14 deadlock misses self-deadlock and spin hangs and cannot see goroutines; 15/61 do not test persistence after the trigger (metastability); 1 svc_cpu_cap needs a throttling tolerance (background throttling in healthy runs); 2 noisy_neighbor cannot see cache/DRAM interference; 4 svc_mem_cap should allow file-refault IO stalls (Java); 19 data_exfiltration could add a 'new names'/read-then-send branch. Kernel profile v5 enables all syscalls and sock_/tcp_/skb_ groups (exact event names still to confirm in a trace). Coverage gap for the paper: no upgrade-type problem (largest outage cause in Gunawi 2016).

**Why:** User asked for notes on all remaining papers, in batches.

**Evidence:** research-docs/notes/INDEX.md (batch 1 section)
