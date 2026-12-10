# 0039 · lesson · Batch 1 in progress; known limits found in blueprints 21 and 14

- **type:** lesson
- **date:** 2026-12-10T13:50-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

Batch 1 notes written so far include Rezazadeh 2020, Yang 2020 DNS, timeout slides (P-026 is the slide deck of P-018, cite P-018), Franke 2002 futexes, Lu 2008 concurrency bugs, Bronson 2021, Dai 2018, Lozi 2016, Ugedal 2022. Known limits for the next blueprint version (blueprints frozen at v1.2, nothing changed): (1) blueprint 21 dns_retry.py only sees sendto + poll; resolvers using sendmsg/sendmmsg are missed (the tool comment already says so); (2) blueprint 14 deadlock verdict needs two or more distinct locks, so self-deadlock (7 of 31 real deadlocks in Lu 2008) is missed, and spin-wait hangs make no futex call. Rezazadeh reports 25% overhead with all kernel events: our VM overhead numbers are needed to answer it.

**Why:** Record what the reading reveals about our own tools; do not change frozen blueprints.

**Evidence:** Blueprint/latency/21_dns_delay/tools/dns_retry.py lines 22, 49; research-docs/notes/lu-2008-concurrency-bugs.md
