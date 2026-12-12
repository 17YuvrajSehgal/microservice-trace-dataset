# mem_high - memory.high below what the program uses: the kernel throttles it on every new memory charge, with no OOM
# kill (J3, from a web search: memory.high throttling reports on LKML and Kubernetes KEP-2570; fault_catalog amendment
# 2026-12-12, plan task T0.8).
# Program: the shared svc (C, Go, Python) in its own memory group. It holds a 300 MB anonymous working set and maps,
# touches and unmaps 256 KB on every request (V4_WORKSET_MB, V4_TOUCH_KB; healthy runs too). Swap is off and the group
# has no hard limit. With the fault on, memory.high is set to 95% of the group's use: the working set cannot be
# reclaimed (no swap), so the kernel puts the program to sleep after each new charge (memory.high throttling). The
# program never dies.
# Not svc_mem_cap (memory.max: OOM kills), not mem_cap (file cache pushed out, reads go to disk), not swap_thrash
# (swap I/O): here nothing is killed, nothing is read from disk, the program just sleeps after allocating.
CAND="J3 (memory.high throttling, from a web search, v4 controlled tier)"
MECH="svc holds 300 MB and maps 256 KB per request in its own memory group, no swap, no hard limit; with the fault memory.high is set to 95% of the group's use"
REMEDIATION="raise memory.high to the program's real need (or remove it); the high counter in memory.events and memory pressure (PSI) show the throttling"
# Java and Node skipped: their heaps do not charge new memory per request (owner rule 12-12-2026)
LANGS="c go python"
SHORT=svc
PROGRAM=svc
PROG_CGROUP=/sys/fs/cgroup/v4prog
export V4_WORKSET_MB=300 V4_TOUCH_KB=256
# CHANGED AFTER THE SECOND LOCAL PILOT (12-12-2026): the first guess was p99 x5. At 95% it held in C (45 -> 1,825 ms)
# and Go (22 -> 2,385 ms), but Python FROZE (2 stats lines in the 90 s window; 10,906 high events, 0 OOM kills), so
# its own stats could not score it. Likely cause, not measured: the throttled thread holds the interpreter lock, so
# every Python thread waits. The check is now the mechanism, read from outside the program: memory.high events per
# second in the program's group (sampler column cg_high_per_s; 0 without the fault). The service's p99 stays in the
# record as the effect.
KPI=m:cg_high_per_s; KPI_DIR=up; KPI_FACTOR=10
post_start() {
    echo max | sudo tee $PROG_CGROUP/memory.high > /dev/null; echo max | sudo tee $PROG_CGROUP/memory.max > /dev/null
    echo 0 | sudo tee $PROG_CGROUP/memory.swap.max > /dev/null 2>&1
    sleep 3; echo "[v4] group in use $(( $(cat $PROG_CGROUP/memory.current) / 1048576 )) MB, swap on host: $(swapon --show --noheadings | wc -l) devices"
}
# CHANGED AFTER THE LOCAL PILOT (12-12-2026): at 80% the program FROZE (one stats line every 21 s, 0 requests, client
# timeouts; 6,223 high events, pressure 98%, 0 OOM kills): a stall, not the reported slowdown. A hand sweep on C (15 s
# each): 99% p99 about 14 ms, 97% about 90 ms, 95% 220-630 ms, 90% 0.9-1.8 s, all still serving. 95% keeps the program
# alive and clearly slow.
SHARE=95
inject_fault() {
    local cur; cur=$(cat $PROG_CGROUP/memory.current)
    echo $(( cur * SHARE / 100 )) | sudo tee $PROG_CGROUP/memory.high > /dev/null
    echo "[v4] memory.high $(( $(cat $PROG_CGROUP/memory.high) / 1048576 )) MB ($SHARE% of $(( cur / 1048576 )) MB in use); memory.max $(cat $PROG_CGROUP/memory.max)"
}
cleanup_fault() { echo max | sudo tee $PROG_CGROUP/memory.high > /dev/null; return 0; }
fault_state() { echo "memory.high $(cat $PROG_CGROUP/memory.high 2> /dev/null); in use $(( $(cat $PROG_CGROUP/memory.current 2> /dev/null || echo 0) / 1048576 )) MB; events: $(tr '\n' ' ' < $PROG_CGROUP/memory.events 2> /dev/null); pressure: $(head -1 $PROG_CGROUP/memory.pressure 2> /dev/null)"; }
