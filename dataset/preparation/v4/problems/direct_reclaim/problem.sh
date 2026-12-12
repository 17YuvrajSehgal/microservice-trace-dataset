# direct_reclaim - the host is almost out of free memory, so the program's own allocations must reclaim memory before
# they can go on (J4, from a web search: Red Hat "processes hung in direct reclaim", Mel Gorman's reclaim patches;
# fault_catalog amendment 2026-12-12, plan task T0.8).
# Program: the shared svc (C, Go, Python); every request maps, touches and unmaps 1 MB (V4_TOUCH_KB, healthy runs
# too). With the fault on, a neighbour (stress-ng) takes anonymous memory until only about 250 MB above the kernel's
# low watermark is free, and a reader keeps reading a 3 GB file so the page cache keeps refilling. The program's
# allocations then find too little free memory and reclaim page cache themselves (direct reclaim), while kswapd runs
# too. The program is protected from the OOM killer. The neighbour is sized at run time from /proc/meminfo, because
# the VMs differ in memory.
# Not mem_high (the program's own group limit), not page_cache_stolen (the program's file pages are pushed out and
# re-read), not swap_thrash (swap I/O): here the program's ALLOCATIONS stall in reclaim.
CAND="J4 (direct reclaim stalls, from a web search, v4 controlled tier)"
MECH="svc maps 4 MB per request; with the fault a neighbour leaves only about 250 MB above the low watermark free and a reader keeps refilling the page cache"
REMEDIATION="find who holds the memory (the neighbour), give the host headroom, or raise the watermarks (vm.watermark_scale_factor) so kswapd reclaims ahead of the allocations"
# Java and Node skipped: no direct per-request map (owner rule 12-12-2026)
LANGS="c go python"
SHORT=svc
PROGRAM=svc
# CHANGED AFTER THE LOCAL PILOT (12-12-2026): with 1 MB per request the direct-reclaim stalls came in bursts, mostly while
# the neighbour filled memory (host allocstall rose in all three fault runs, e.g. C 219 -> 3,848), and then kswapd kept
# up: the per-second median was 0 in C and Python (Go 43/s). Now 4 MB per request (about 1.6 GB/s of new memory) so
# the program's own allocations outrun kswapd, and the 90th percentile of the seconds is checked. If C, Go and Python
# still do not all confirm, the family is recorded as blocked (not repeatable), as registered.
export V4_TOUCH_KB=4096
# the mechanism, read from outside the program: host direct-reclaim stalls per second (allocstall_* in /proc/vmstat)
KPI=m:allocstall_per_s; KPI_DIR=up; KPI_FACTOR=10; KPI_STAT=p90
HOG=/dev/shm/v4_reclaim_hog.pid READER=/dev/shm/v4_reclaim_reader.pid BIG=/var/tmp/v4big.bin
low_kb() { awk '/^ +low /{s+=$2} END{print s * 4}' /proc/zoneinfo; }   # pages of all zones x 4 KB
post_start() { echo -1000 | sudo tee /proc/$1/oom_score_adj > /dev/null; }
inject_fault() {
    [[ -s $BIG ]] || { echo "[v4] no $BIG: run setup_vm.sh"; return 1; }
    setsid bash -c "while :; do cat $BIG > /dev/null; done" > /dev/null 2>&1 &
    echo $! > $READER
    local avail_kb low take_mb
    avail_kb=$(awk '/^MemAvailable/{print $2}' /proc/meminfo); low=$(low_kb)
    take_mb=$(( (avail_kb - low - 256000) / 1024 ))
    setsid stress-ng --vm 1 --vm-bytes ${take_mb}M --vm-keep --vm-hang 0 --quiet > /dev/null 2>&1 &
    sleep 1; pgrep -o -f "stress-ng --vm 1 --vm-bytes ${take_mb}M" > $HOG
    sleep 8
    echo "[v4] neighbour pid $(cat $HOG) took $take_mb MB (available was $((avail_kb / 1024)) MB, low watermark $((low / 1024)) MB); now free $(awk '/^MemFree/{print int($2/1024)}' /proc/meminfo) MB"
}
stop_all() {
    [[ -s $HOG ]] && kill -KILL -- -"$(cat $HOG)" 2> /dev/null; pkill -KILL -f "stress-ng --vm 1 --vm-bytes" 2> /dev/null
    [[ -s $READER ]] && kill -KILL -- -"$(cat $READER)" 2> /dev/null; rm -f $HOG $READER; return 0
}
cleanup_fault() { stop_all; }
teardown_run() { stop_all; }
fault_state() { echo "free $(awk '/^MemFree/{print int($2/1024)}' /proc/meminfo) MB, available $(awk '/^MemAvailable/{print int($2/1024)}' /proc/meminfo) MB; allocstall $(awk '/^allocstall_/{s+=$2} END{print s}' /proc/vmstat), pgscan_direct $(awk '/^pgscan_direct /{print $2}' /proc/vmstat), oom_kill $(awk '/^oom_kill /{print $2}' /proc/vmstat)"; }
