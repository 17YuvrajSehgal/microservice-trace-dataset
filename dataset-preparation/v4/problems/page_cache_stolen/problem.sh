# page_cache_stolen - a neighbour's file reads push a service's cached data out (B5).
# Program: the shared svc (v4/programs/svc/README.md), each request also reading 64 KB at a random place in a
# 512 MB file (V4_READ_FILE). The program and a neighbour sit in one parent cgroup with a shared 800 MB limit
# (/sys/fs/cgroup/v4pod, like two containers in one pod). The program's file is read once at the start, so it is
# all in the page cache and its reads never touch the disk. With the fault on, the neighbour reads a 3 GB file
# again and again: the shared limit is reached, the kernel reclaims the program's cached pages too, and its
# random reads go back to the disk.
# Not mem_cap (the program's OWN limit is too small, its own reads cause the reclaim): here the program does
# nothing new; a second process in the same parent brings the pressure.
CAND="B5 (page cache stolen by a neighbour, v4 controlled tier)"
MECH="svc reads 64 KB at random in a cached 512 MB file per request; program and neighbour share a parent cgroup limit of 800 MB; with the fault the neighbour reads a 3 GB file in a loop"
REMEDIATION="give the service its own memory guarantee (memory.min or low), or move the bulk reader out of the shared limit"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
export V4_READ_FILE=/var/tmp/v4mem.bin
KPI=m:read_mb_per_s; KPI_DIR=up; KPI_FACTOR=10
# CHANGED IN BATCH 3 (09-12-2026): the shared limit is sized per language. With 800M for all, Java's own memory
# (rss ~428 MB) plus the 512 MB file did not fit: its cache was already being reclaimed BEFORE the fault (2 MB/s
# from disk, Go 0), so run 1 was unconfirmed (2.2 -> 18.9). Java gets room for its heap; the neighbour's 3 GB loop
# still overfills either limit.
PODMAX_java=1300M
POD=/sys/fs/cgroup/v4pod
BIG=/var/tmp/v4big.bin
NB=/dev/shm/v4_neighbour.pid
setup_run() {
    [[ -s $V4_READ_FILE && -s $BIG ]] || { echo "[v4] $V4_READ_FILE or $BIG missing: run setup_vm.sh"; exit 1; }
    sudo mkdir -p $POD && echo "+memory" | sudo tee $POD/cgroup.subtree_control > /dev/null
    sudo mkdir -p $POD/prog $POD/nb
    local mx; eval "mx=\${PODMAX_$LANG_:-800M}"; echo $mx | sudo tee $POD/memory.max > /dev/null
    sync; echo 1 | sudo tee /proc/sys/vm/drop_caches > /dev/null     # the same cold start in fault and healthy runs
}
post_start() {
    echo "$1" | sudo tee $POD/prog/cgroup.procs > /dev/null
    sudo sh -c "echo \$\$ > $POD/prog/cgroup.procs; cat $V4_READ_FILE > /dev/null"     # cache it, charged to the pod
}
inject_fault() {
    sudo setsid sh -c "echo \$\$ > $POD/nb/cgroup.procs; while :; do cat $BIG > /dev/null; done" > /dev/null 2>&1 &
    echo $! > "$NB"
    echo "[v4] neighbour reading $BIG in a loop inside $POD"
}
cleanup_fault() {
    for p in $(cat $POD/nb/cgroup.procs 2>/dev/null); do sudo kill -KILL "$p" 2>/dev/null; done
    rm -f "$NB"; return 0
}
teardown_run() {
    for p in $(cat $POD/nb/cgroup.procs $POD/prog/cgroup.procs 2>/dev/null); do sudo kill -KILL "$p" 2>/dev/null; done
    sleep 0.5; sudo rmdir $POD/nb $POD/prog $POD 2>/dev/null; return 0
}
