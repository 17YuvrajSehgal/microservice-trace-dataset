# inode_full - a file system runs out of inodes while it still has free space (C2, inode exhaustion).
# Program: the shared svc; every 10th request makes and removes a small temp file in /mnt/v4ino/tmp (V4_TMP_DIR),
# in healthy runs too (about 40 a second). /mnt/v4ino is a small ext4 file system with few inodes (setup_vm.sh).
# With the fault on, a filler takes every free inode with empty files: space stays free, but every new file fails.
# Removed on Sock Shop (25-11-2026: no service created files); this program does.
# Not disk_full (the space is used up; writes fail with -28 too): here the SPACE is free and only new files fail.
CAND="C2 (inode exhaustion, v4 controlled tier)"
MECH="svc makes and removes a small temp file every 10th request on a small ext4 file system; with the fault a filler takes every free inode (space stays free)"
REMEDIATION="find what fills the file system with small files and remove them; give it more inodes (mkfs -N or a larger inode ratio)"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
MNT=/mnt/v4ino
export V4_TMP_DIR=$MNT/tmp
KPI=file_errs; KPI_DIR=up; KPI_FACTOR=10
FILLER=/dev/shm/v4_inode_filler.pid
setup_run() {
    mountpoint -q $MNT || { echo "[v4] $MNT is not mounted: run setup_vm.sh"; exit 1; }
    find $MNT -maxdepth 1 -name 'fill_*' -delete 2>/dev/null; rm -rf $MNT/tmp; mkdir -p $MNT/tmp
}
inject_fault() {
    local i=0
    while touch $MNT/fill_$i 2> /dev/null; do i=$((i + 1)); done      # until no inode is left
    echo "[v4] $i filler files: $(df -i $MNT | awk 'NR==2 {print $3 " of " $2 " inodes used"}'), $(df -h $MNT | awk 'NR==2 {print $4 " space free"}')"
}
cleanup_fault() { find $MNT -maxdepth 1 -name 'fill_*' -delete 2>/dev/null; return 0; }
teardown_run() { find $MNT -maxdepth 1 -name 'fill_*' -delete 2>/dev/null; rm -rf $MNT/tmp; return 0; }
fault_state() { echo "inodes: $(df -i $MNT | awk 'NR==2 {print $3 "/" $2 " used, " $4 " free"}'); space: $(df -h $MNT | awk 'NR==2 {print $4 " free"}')"; }
