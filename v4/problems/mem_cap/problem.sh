# mem_cap - every request also reads 64 KB at a random place in a 512 MB file, so the file sits in the page
# cache, charged to the program's cgroup (/sys/fs/cgroup/v4mem). With the fault on, the cgroup's
# memory.high is set to 64 MB: the kernel keeps reclaiming the cache and the reads go to the disk.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="(v2 svc_mem_cap, v4 controlled tier)"
MECH="cgroup memory.high = the program's own memory + 32 MB, on a program that reads a 512 MB file at random"
REMEDIATION="raise the memory limit, or shrink the working set"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
# CHANGED AFTER THE SECOND SMOKE TEST (29-11-2026): a fixed 64 MB limit choked the JVM (330-430 MB of its
# own memory) and barely moved Python's slower answers. The limit is now the program's own memory
# plus 32 MB of room for the cache, and the check is what the program reads from the disk.
KPI=m:read_mb_per_s; KPI_DIR=up; KPI_FACTOR=10
export V4_READ_FILE=/var/tmp/v4mem.bin
KERNEL_EXTRA="mm_vmscan_* writeback_*"      # reclaim is what this fault is about
CG=/sys/fs/cgroup/v4mem
post_start() {
    sudo mkdir -p $CG && echo max | sudo tee $CG/memory.high > /dev/null && echo "$1" | sudo tee $CG/cgroup.procs > /dev/null
    # A page already in the cache stays charged to the cgroup that first read it, so the cache is dropped
    # first (host-wide, before tracing starts). Without this the smoke test (29-11-2026) showed 0 file
    # pages in the program's cgroup and the limit had nothing to reclaim.
    echo 1 | sudo tee /proc/sys/vm/drop_caches > /dev/null
    sudo sh -c "echo \$\$ > $CG/cgroup.procs; cat $V4_READ_FILE > /dev/null"     # charge the whole file to the cgroup
    echo "[v4] file pages charged to $CG: $(awk '/^file /{print int($2/1048576)}' $CG/memory.stat) MB"
}
inject_fault() {
    local anon; anon=$(awk '/^anon /{print $2}' $CG/memory.stat)
    echo $(( anon + 32 * 1048576 )) | sudo tee $CG/memory.high > /dev/null
    echo "[v4] memory.high = program memory $((anon / 1048576)) MB + 32 MB"
}
cleanup_fault() { echo max | sudo tee $CG/memory.high > /dev/null; return 0; }
