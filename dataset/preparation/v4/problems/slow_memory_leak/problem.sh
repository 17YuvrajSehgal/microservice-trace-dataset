# slow_memory_leak - the program keeps a little more memory every second and never frees it (B1; fault_catalog
# amendment 2026-12-12, plan task T0.8; design in research-docs/docs/t0_1-recipe-designs.md).
# Program: the shared svc (C, Go, Python). With the fault on (word slow_leak) it allocates, touches and keeps 1 MB a
# second. The fault window is 10 minutes (FAULT_S=600), so about 600 MB build up; nothing slows down.
# Not code_unbounded_cache (about 14 MB/s and visible within a minute): this leak is slow and only shows over minutes.
CAND="B1 (slow memory leak, v4 controlled tier)"
MECH="svc keeps 1 MB more every second with the fault, for a 10-minute fault window"
REMEDIATION="find the allocation that is never freed (the growth rate of the process, heap profiles) and free or bound it"
LANGS="c go python"
SHORT=svc
PROGRAM=svc
FAULT_MODE=slow_leak
FAULT_S=600
# the program's resident memory, from the sampler: median of the window at least 3 times the quiet level
KPI=m:rss_mb; KPI_DIR=up; KPI_FACTOR=3
