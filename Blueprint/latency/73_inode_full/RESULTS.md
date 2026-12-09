# Blueprint 73 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the suspect slice as the baseline): quiet on 20 of 20. Other new runs that fired: 0 of 164.

**Sweep of all 1079 runs:** own fault runs 15/15 there, healthy twins fired 0, **other runs fired 0 of 1059**.

| run | `create_fail.py` |
|---|---|
| c fault__r1 | NEW FILES FAIL, WRITES DO NOT: svc_c (pid 1957336) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_1957336_53050.tmp; no write failed -28, so space is left and the file system is out of inodes |
| c fault__r2 | NEW FILES FAIL, WRITES DO NOT: svc_c (pid 1970982) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_1970982_53170.tmp; no write failed -28, so space is left and the file system is out of inodes |
| c fault__r3 | NEW FILES FAIL, WRITES DO NOT: svc_c (pid 1984383) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_1984383_53100.tmp; no write failed -28, so space is left and the file system is out of inodes |
| go fault__r1 | NEW FILES FAIL, WRITES DO NOT: svc_go (pid 2010768) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2010768_53200.tmp; no write failed -28, so space is left and the file system is out of inodes |
| go fault__r2 | NEW FILES FAIL, WRITES DO NOT: svc_go (pid 2024214) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2024214_52970.tmp; no write failed -28, so space is left and the file system is out of inodes |
| go fault__r3 | NEW FILES FAIL, WRITES DO NOT: svc_go (pid 2037754) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2037754_53070.tmp; no write failed -28, so space is left and the file system is out of inodes |
| java fault__r1 | NEW FILES FAIL, WRITES DO NOT: client (pid 2064575) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2064575_52980.tmp; no write failed -28, so space is left and the file system is out of inodes |
| java fault__r2 | NEW FILES FAIL, WRITES DO NOT: client (pid 2078293) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2078293_52990.tmp; no write failed -28, so space is left and the file system is out of inodes |
| java fault__r3 | NEW FILES FAIL, WRITES DO NOT: client (pid 2092063) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2092063_52890.tmp; no write failed -28, so space is left and the file system is out of inodes |
| node fault__r1 | NEW FILES FAIL, WRITES DO NOT: node (pid 2173691) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2173691_53120.tmp; no write failed -28, so space is left and the file system is out of inodes |
| node fault__r2 | NEW FILES FAIL, WRITES DO NOT: node (pid 2186999) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2186999_52930.tmp; no write failed -28, so space is left and the file system is out of inodes |
| node fault__r3 | NEW FILES FAIL, WRITES DO NOT: node (pid 2911) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2911_52880.tmp; no write failed -28, so space is left and the file system is out of inodes |
| python fault__r1 | NEW FILES FAIL, WRITES DO NOT: python3 (pid 2119031) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2119031_52840.tmp; no write failed -28, so space is left and the file system is out of inodes |
| python fault__r2 | NEW FILES FAIL, WRITES DO NOT: python3 (pid 2132951) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2132951_53170.tmp; no write failed -28, so space is left and the file system is out of inodes |
| python fault__r3 | NEW FILES FAIL, WRITES DO NOT: python3 (pid 2146533) failed to create 800 of 800 files with -28 in 20 s (none before), e.g. /mnt/v4ino/tmp/svc_2146533_52820.tmp; no write failed -28, so space is left and the file system is out of inodes |
| c healthy__r1 | NO CREATE FAILURES (no create failed -28 for a process seen in the baseline) |
| go healthy__r1 | NO CREATE FAILURES (no create failed -28 for a process seen in the baseline) |
| java healthy__r1 | NO CREATE FAILURES (no create failed -28 for a process seen in the baseline) |
| node healthy__r1 | NO CREATE FAILURES (no create failed -28 for a process seen in the baseline) |
| python healthy__r1 | NO CREATE FAILURES (no create failed -28 for a process seen in the baseline) |
