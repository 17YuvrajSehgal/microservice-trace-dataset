# io_cap - the writer's cgroup has a write limit (C4).
# Program: the io_stall writer (a 4 KB record + fsync every 5 ms on /mnt/v4io, about 200 operations a second),
# in its own cgroup (/sys/fs/cgroup/v4prog). With the fault on, io.max limits the cgroup to 20 write operations
# a second on the /mnt/v4io loop device: each write and fsync waits for the next slot.
# Collected on Sock Shop as io_cap and removed (25-11-2026): the databases acknowledge a write before it reaches
# the disk, so no service noticed. This writer calls fsync on every record, so it must notice.
# Not slow_device (the device is slow for everyone): here only this cgroup is held back; the device is idle.
CAND="C4 (I/O cap on one cgroup, v4 controlled tier)"
MECH="a 4 KB write + fsync every 5 ms on /mnt/v4io; with the fault io.max wiops=20 on the writer's cgroup"
REMEDIATION="raise or remove the cgroup's I/O limit (io.max), or move the heavy writer to its own device"
LANGS="c go java python node"
PROGRAM=io_stall
SHORT=iostall
KPI=op_avg_ms; KPI_DIR=up; KPI_FACTOR=5
CG=/sys/fs/cgroup/v4prog
devnum() { lsblk -no MAJ:MIN "$(findmnt -no SOURCE /mnt/v4io)" | tr -d ' '; }
setup_run() {
    mountpoint -q /mnt/v4io || { echo "[v4] /mnt/v4io is not mounted: run v4/lib/setup_vm.sh"; exit 1; }
    grep -qw io /sys/fs/cgroup/cgroup.subtree_control || { echo "[v4] the io cgroup controller is off: run setup_vm.sh"; exit 1; }
    rm -f /mnt/v4io/*.dat
}
post_start() {
    sudo mkdir -p $CG && echo "$(devnum) wiops=max" | sudo tee $CG/io.max > /dev/null
    echo "$1" | sudo tee $CG/cgroup.procs > /dev/null
}
inject_fault() { echo "$(devnum) wiops=20" | sudo tee $CG/io.max > /dev/null; echo "[v4] io.max $(cat $CG/io.max)"; }
cleanup_fault() { echo "$(devnum) wiops=max" | sudo tee $CG/io.max > /dev/null; return 0; }
