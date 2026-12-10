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
# CHANGED AFTER BATCH 4 (10-12-2026): the filler was one pass. In node r3 it stopped at 511/512 because the program's
# temp file held the last inode at that instant; the program then kept reusing that one inode and never failed.
# The filler now stays on during the fault and takes any inode that comes free (every 10 ms).
inject_fault() {
    setsid bash -c "i=0; while :; do touch $MNT/fill_\$i 2> /dev/null && i=\$((i + 1)) || sleep 0.01; done" > /dev/null 2>&1 &
    echo $! > $FILLER; sleep 2
    echo "[v4] filler on: $(df -i $MNT | awk 'NR==2 {print $3 " of " $2 " inodes used"}'), $(df -h $MNT | awk 'NR==2 {print $4 " space free"}')"
}
stop_filler() { [[ -s $FILLER ]] && kill -- -$(cat $FILLER) 2>/dev/null; kill $(cat $FILLER 2>/dev/null) 2>/dev/null; rm -f $FILLER; }
cleanup_fault() { stop_filler; find $MNT -maxdepth 1 -name 'fill_*' -delete 2>/dev/null; return 0; }
teardown_run() { stop_filler; find $MNT -maxdepth 1 -name 'fill_*' -delete 2>/dev/null; rm -rf $MNT/tmp; return 0; }
fault_state() { echo "inodes: $(df -i $MNT | awk 'NR==2 {print $3 "/" $2 " used, " $4 " free"}'); space: $(df -h $MNT | awk 'NR==2 {print $4 " free"}')"; }
