# trim_storm - the memory allocator hands memory back to the kernel after every free and faults it in again on the next
# request (J2, from a web search: glibc bug 17195, about 9,000 madvise calls a second, system CPU 58 s -> 0.6 s after
# the fix; fault_catalog amendment 2026-12-12, plan task T0.8).
# Program: the shared svc (C, Python). Every request allocates, touches and frees 1 MB with glibc malloc (V4_ALLOC_KB,
# healthy runs too); normally glibc keeps the block and reuses it. With the fault on (word trim_storm) the program sets
# the trim threshold to 0: every free gives the pages back (heap shrink or madvise(MADV_DONTNEED)) and the next request
# takes 256 page faults to get them again.
# Not mmap_lock (one thread mapping in a loop), not code_unbounded_cache (memory grows): here memory stays flat while
# the program's minor page faults and its system calls on memory jump.
CAND="J2 (allocator trim storm, from a web search, v4 controlled tier)"
MECH="svc allocates, touches and frees 1 MB per request with glibc malloc; with the fault the trim threshold is 0, so each free returns the memory and the next request faults it in again"
REMEDIATION="raise the allocator's trim threshold (mallopt or MALLOC_TRIM_THRESHOLD_), or keep the buffer for reuse; check the madvise and page-fault rates"
# Go, Java, Node skipped: their own allocators (owner rule 12-12-2026)
LANGS="c python"
SHORT=svc
PROGRAM=svc
export V4_ALLOC_KB=1024
FAULT_MODE=trim_storm
# the mechanism, read from outside the program (lesson of J8 and J3): minor page faults per second of the program
KPI=m:minflt_per_s; KPI_DIR=up; KPI_FACTOR=10
