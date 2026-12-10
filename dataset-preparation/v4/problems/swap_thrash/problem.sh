# swap_thrash - a program's memory limit is below its working set and swap is on: its own pages go to swap and
# come straight back (B2).
# Program: the gc_pause program WITHOUT its fault (64 MB/s of short-lived garbage; Java -Xmx256m, Go
# GOMEMLIMIT=200MiB, Node --max-old-space-size=256), in its own cgroup. Swap is a 4 GB file, on only for this
# problem. With the fault on, memory.high is set to 96 MB, below what the runtime keeps in use: the kernel pushes
# heap pages out to swap and the program faults them back in at once.
# Not mem_cap (page cache: FILE pages reclaimed and the file read again): here ANONYMOUS heap pages are written
# to swap and read back through page faults; the program reads no file at all.
CAND="B2 (swap thrash, v4 controlled tier)"
MECH="gc_pause program without its fault (64 MB/s of garbage), started in its own cgroup, 4 GB swap on; with the fault memory.high below its active memory (Java 16M, Go 96M, Node 32M)"
REMEDIATION="raise the memory limit above the working set, or shrink the heap; swap only hides a limit that is too small"
# Go only (09-12-2026, after the pilot): without a live data set, the Java and Node programs actively use about 12
# and 30 MB. Java at 96M/32M/16M settled UNDER each limit (62, 31, 12 MB in use), swapped 169-182 MB of unused heap
# out and brought nothing back (0 major faults); Node at 48M/32M never reached its limit. Making them thrash would
# need a live set (a program change, and a gc_pause fault in the baseline). Go at 96M: held at the limit, about
# 1,500 major faults/s and ~1M swap-ins per 90 s in the kernel trace (kp_do_swap_page).
LANGS="go"
PROGRAM=gc_pause
SHORT=gcpause
export JAVA_OPTS="-Xms256m -Xmx256m" NODE_ARGS="--max-old-space-size=256" GOMEMLIMIT=200MiB GOGC=off
# CHANGED AFTER THE SMOKE TEST (09-12-2026): was pause_max_ms x3. In Go the fault WAS applied (memory held at 96 MB,
# memory.high hit 10,509 times, 187 MB swapped out, RSS 189 -> 93 MB, CPU 0.09 -> 0.22) but Go's collector runs
# beside the program, so its pause time did not move (1.11 -> 1.14 ms; the reason gc_pause checks Go on CPU).
# Pages read back from swap are the direct sign in every language: the program's disk reads (0 -> 0.96 MB/s).
# CHANGED AGAIN (09-12-2026): read_mb_per_s is /proc/<pid>/io read_bytes, which does not count swap-ins (Java swapped
# 176 MB out with reads at 0); Go's 0.93 MB/s was most likely its own program file read back. A page brought back
# from swap is a MAJOR page fault: the sampler now records them (majflt_per_s).
KPI=m:majflt_per_s; KPI_DIR=up; KPI_FACTOR=10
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
# The limit must sit BELOW the memory the program actively uses, or the kernel only pushes out pages nobody needs
# (swap-out, no thrash). CALIBRATED IN THE PILOT (09-12-2026), before collection: Java at 96M swapped 169 MB out and
# settled at 62 MB in use, reading nothing back (unconfirmed) -> 32M; Go at 96M was held at the limit and read back
# 0.93 MB/s, about 1M swap-ins in 90 s (confirmed) -> 96M; Node first tried at 48M.
# Second try (09-12-2026): Java at 32M was held at 31 MB, 176 MB swapped out, CPU and pauses unchanged - its active
# memory without a live set is under ~30 MB; Node at 48M also showed nothing. Now Java 16M (below the JVM's own
# native memory) and Node 32M. If they still do not thrash, they leave this problem, with the reason here.
MEMHIGH_java=16M; MEMHIGH_go=96M; MEMHIGH_node=32M
inject_fault() {
    local mh; eval "mh=\${MEMHIGH_$LANG_:-96M}"
    echo "$mh" | sudo tee $CG/memory.high > /dev/null
    echo "[v4] memory.high $mh, swap $(swapon --show=SIZE,USED --noheadings)"
}
cleanup_fault() { echo max | sudo tee $CG/memory.high > /dev/null; return 0; }
teardown_run() { sudo swapoff $SWAP 2>/dev/null; return 0; }     # swap only during this problem's runs
