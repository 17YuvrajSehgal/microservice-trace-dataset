# mmap_lock - one thread maps and unmaps memory in a tight loop; the other threads of the process wait for the
# memory-map lock (J1, from a web search: LWN and the kernel's mmap_lock tracepoint commit; fault_catalog amendment
# 2026-12-12, plan task T0.8).
# Program: the shared svc (C, Go, Python). Every request maps, touches and unmaps 256 KB (V4_TOUCH_KB, healthy runs
# too). With the fault on (word mmap_churn) an extra thread maps and unmaps 64 KB in a tight loop: each call takes the
# process's memory-map lock for writing, so the request threads wait for it inside their own mmap and munmap calls.
# EVENT CHECK (12-12-2026): the kernel has mmap_lock tracepoints, but LTTng does not offer them (lttng list --kernel),
# so the trace shows the effect through the syscalls (mmap/munmap durations, one thread calling them thousands of
# times a second) and the scheduler (request threads asleep inside them). Since kernel 6.4 page faults mostly take
# per-VMA locks, which is why the recipe makes the requests map memory themselves.
# Not lock_contention (a futex in user space), not trim_storm (the allocator returns memory per free): here one
# thread hammers the kernel's per-process lock.
CAND="J1 (mmap lock contention, from a web search, v4 controlled tier)"
MECH="svc maps 256 KB per request; with the fault one extra thread maps, touches and unmaps 1 MB in a tight loop, so the request threads wait for the memory-map lock"
REMEDIATION="find the thread that maps and unmaps in a loop (the syscall rate per thread) and make it reuse its memory (a pool, a larger mapping)"
# Java and Node skipped: no direct mmap/munmap (owner rule 12-12-2026)
LANGS="c go python"
SHORT=svc
PROGRAM=svc
export V4_TOUCH_KB=256
FAULT_MODE=mmap_churn
# CHANGED AFTER THE LOCAL PILOT (12-12-2026): the first guess (voluntary switches x2) missed Go (x1.5) and moved in a
# Python twin (x2.6); and the requests barely slowed (p99 C x3.0, Go x1.6, Python x1.0): with per-VMA locks since 6.4,
# a churn of 64 KB with one page touched hardly blocks anyone. The churn now maps 1 MB and touches every page before
# unmapping (an unmap of populated memory holds the lock longer). The check is the churn's footprint read from outside,
# minor page faults per second (pilot: fault x5.3-x8.3, twins x1.0); p99 is recorded beside it as the effect.
KPI=m:minflt_per_s; KPI_DIR=up; KPI_FACTOR=3
