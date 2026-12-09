# swap_thrash - a program's memory limit is below its working set and swap is on: its own pages go to swap and
# come straight back (B2).
# Program: the gc_pause program WITHOUT its fault (64 MB/s of short-lived garbage; Java -Xmx256m, Go
# GOMEMLIMIT=200MiB, Node --max-old-space-size=256), in its own cgroup. Swap is a 4 GB file, on only for this
# problem. With the fault on, memory.high is set to 96 MB, below what the runtime keeps in use: the kernel pushes
# heap pages out to swap and the program faults them back in at once.
# Not mem_cap (page cache: FILE pages reclaimed and the file read again): here ANONYMOUS heap pages are written
# to swap and read back through page faults; the program reads no file at all.
CAND="B2 (swap thrash, v4 controlled tier)"
MECH="gc_pause program without its fault (64 MB/s of garbage) in its own cgroup, 4 GB swap on; with the fault memory.high 96M"
REMEDIATION="raise the memory limit above the working set, or shrink the heap; swap only hides a limit that is too small"
LANGS="java go node"
PROGRAM=gc_pause
SHORT=gcpause
export JAVA_OPTS="-Xms256m -Xmx256m" NODE_ARGS="--max-old-space-size=256" GOMEMLIMIT=200MiB GOGC=off
# CHANGED AFTER THE SMOKE TEST (09-12-2026): was pause_max_ms x3. In Go the fault WAS applied (memory held at 96 MB,
# memory.high hit 10,509 times, 187 MB swapped out, RSS 189 -> 93 MB, CPU 0.09 -> 0.22) but Go's collector runs
# beside the program, so its pause time did not move (1.11 -> 1.14 ms; the reason gc_pause checks Go on CPU).
# Pages read back from swap are the direct sign in every language: the program's disk reads (0 -> 0.96 MB/s).
KPI=m:read_mb_per_s; KPI_DIR=up; KPI_FACTOR=10
CG=/sys/fs/cgroup/v4prog
SWAP=/var/lib/v4swap.img
setup_run() {
    [[ -f $SWAP ]] || { echo "[v4] $SWAP missing: run setup_vm.sh"; exit 1; }
    swapon --show=NAME --noheadings | grep -qx $SWAP || sudo swapon $SWAP
    sudo mkdir -p $CG && echo max | sudo tee $CG/memory.high > /dev/null     # no limit left over from an earlier run
}
# The program STARTS inside its cgroup (PROG_CGROUP): memory touched before a move stays charged to the old group,
# so a program moved in afterwards is not held by memory.high (pilot 08-12-2026: RSS 196 MB under a 96 MB limit,
# no swap used, unconfirmed).
PROG_CGROUP=$CG
post_start() { echo max | sudo tee $CG/memory.high > /dev/null; }
inject_fault() { echo 96M | sudo tee $CG/memory.high > /dev/null; echo "[v4] memory.high 96M, swap $(swapon --show=SIZE,USED --noheadings)"; }
cleanup_fault() { echo max | sudo tee $CG/memory.high > /dev/null; return 0; }
teardown_run() { sudo swapoff $SWAP 2>/dev/null; return 0; }     # swap only during this problem's runs
