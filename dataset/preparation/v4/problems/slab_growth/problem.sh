# slab_growth - kernel memory (slab) grows inside a memory group while the program's own memory stays flat; the
# group's limit then makes the kernel reclaim and throttle (B7; fault_catalog amendment 2026-12-12, plan task T0.8;
# design in research-docs/docs/t0_1-recipe-designs.md).
# Program: the shared svc (C, Go, Python) in its own memory group with memory.high 200 MB. With the fault on (word
# neg_dentries) one thread looks up names that do not exist, a new one each time: every lookup leaves a negative
# dentry in the kernel's cache, charged to the group. The group goes over memory.high with slab memory, so the
# kernel reclaims (shrinks the dentry cache) and throttles the program; the program's own memory (RSS) stays flat.
# Not mem_high (the program's OWN memory over the limit) and not mem_cap (file cache): here the memory is kernel slab.
CAND="B7 (kernel slab growth, v4 controlled tier)"
MECH="svc in a memory group with memory.high 32 MB above its use; with the fault a thread looks up new non-existent names without end (negative dentries)"
REMEDIATION="find what creates the dentries (the lookup rate per process), fix the lookups; the slab in memory.stat and /proc/slabinfo show it"
LANGS="c go python"
SHORT=svc
PROGRAM=svc
PROG_CGROUP=/sys/fs/cgroup/v4prog
FAULT_MODE=neg_dentries
# the mechanism, read from outside: memory.high events per second in the program's group (0 without the fault)
# CHANGED AFTER THE LOCAL PILOT (12-12-2026): with memory.high at 200 MB the slab grew (C 0 -> 40 MB, Python -> 102 MB,
# the program's own memory flat) but the kernel kept reclaiming dentries on the way, so high events came at about 1/s
# (0 -> 87) and the per-second median stayed 0. memory.high is now 32 MB above the group's use at start (the slab
# crosses it within seconds and stays against it), and the 90th percentile of the seconds is checked.
KPI=m:cg_high_per_s; KPI_DIR=up; KPI_FACTOR=10; KPI_STAT=p90
setup_run() { mkdir -p /tmp/v4neg; return 0; }
post_start() {
    sleep 3
    local cur; cur=$(cat $PROG_CGROUP/memory.current)
    echo $((cur + 32 * 1048576)) | sudo tee $PROG_CGROUP/memory.high > /dev/null; echo max | sudo tee $PROG_CGROUP/memory.max > /dev/null
    echo "[v4] group memory.high $(( $(cat $PROG_CGROUP/memory.high) / 1048576 )) MB (use at start $((cur / 1048576)) MB + 32 MB)"
}
# the negative dentries outlive the program; drop them so the next run starts from the same state
teardown_run() { sync; echo 2 | sudo tee /proc/sys/vm/drop_caches > /dev/null; return 0; }
fault_state() { echo "group in use $(( $(cat $PROG_CGROUP/memory.current 2> /dev/null || echo 0) / 1048576 )) MB; slab $(awk '/^slab /{print int($2/1048576)}' $PROG_CGROUP/memory.stat 2> /dev/null) MB, anon $(awk '/^anon /{print int($2/1048576)}' $PROG_CGROUP/memory.stat 2> /dev/null) MB; events: $(tr '\n' ' ' < $PROG_CGROUP/memory.events 2> /dev/null); dentries: $(cut -f1-2 /proc/sys/fs/dentry-state | tr '\t' ' ')"; }
