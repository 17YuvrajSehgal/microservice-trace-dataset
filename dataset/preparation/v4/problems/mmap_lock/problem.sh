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
MECH="svc maps 256 KB per request; with the fault one extra thread maps and unmaps 64 KB in a tight loop, so the request threads wait for the memory-map lock"
REMEDIATION="find the thread that maps and unmaps in a loop (the syscall rate per thread) and make it reuse its memory (a pool, a larger mapping)"
# Java and Node skipped: no direct mmap/munmap (owner rule 12-12-2026)
LANGS="c go python"
SHORT=svc
PROGRAM=svc
export V4_TOUCH_KB=256
FAULT_MODE=mmap_churn
# first guess, before any pilot: lock waits are voluntary sleeps, so the program's voluntary context switches x2
KPI=m:vol_cs_per_s; KPI_DIR=up; KPI_FACTOR=2
