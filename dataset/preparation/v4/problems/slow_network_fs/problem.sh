# slow_network_fs - many small file operations on a network file system, each waiting one round trip (I3,
# from the partner's tickets: 7 records; fault_catalog amendment 2026-12-11).
# Program: the shared svc; every 10th request makes and removes a small temp file in V4_TMP_DIR (about 40 a second),
# in healthy runs too. Here that folder is on an NFS mount: this VM exports /srv/v4nfs and mounts it at /mnt/v4nfs
# over the loopback interface, with attribute caching off (noac), so every file call asks the server.
# With the fault on, a 10 ms delay is put on NFS packets only (TCP port 2049, both directions): each remote call
# now takes about 20 ms, and one temp file needs several of them. The service's own port (9100) is not delayed.
# Not slow_device (a block device; block events) and not net_latency (the application's own sockets): here the
# application makes FILE calls and the wait is inside them.
CAND="I3 (slow network file system, from the partner's tickets, v4 controlled tier)"
MECH="svc makes and removes a small temp file every 10th request on an NFS mount (noac); with the fault NFS packets are delayed 10 ms each way"
REMEDIATION="keep build and temp files on a local disk; batch the file operations; find what slows the file server or the path to it"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
EXP=/srv/v4nfs MNT=/mnt/v4nfs
export V4_TMP_DIR=$MNT/tmp
KPI=p99_ms; KPI_DIR=up; KPI_FACTOR=5
nfs_tc_off() { sudo tc qdisc del dev lo root 2> /dev/null; return 0; }
setup_run() {
    command -v exportfs > /dev/null || { echo "[v4] no NFS server: apt install nfs-kernel-server nfs-common"; exit 1; }
    nfs_tc_off
    # CHANGED AFTER THE PILOT (11-12-2026): /etc/exports.d does not exist on a fresh install, so the export file was
    # never written and the mount was refused ("access denied by server").
    sudo mkdir -p $EXP $MNT /etc/exports.d && sudo chown "$USER" $EXP
    echo "$EXP 127.0.0.1(rw,sync,no_subtree_check,no_root_squash,insecure)" | sudo tee /etc/exports.d/v4nfs.exports > /dev/null
    sudo systemctl start nfs-kernel-server && sudo exportfs -ra || { echo "[v4] the NFS server did not start"; exit 1; }
    mountpoint -q $MNT || sudo mount -t nfs -o vers=4.2,noac,hard,timeo=600 127.0.0.1:$EXP $MNT || { echo "[v4] NFS mount failed"; exit 1; }
    rm -rf $MNT/tmp; mkdir -p $MNT/tmp
    echo "[v4] $MNT: $(findmnt -no SOURCE,FSTYPE,OPTIONS $MNT | cut -c1-120)"
}
# a 4-band prio qdisc whose default map sends everything to band 1; only port 2049 goes to band 4, which has the delay
inject_fault() {
    sudo tc qdisc add dev lo root handle 1: prio bands 4 priomap 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
    sudo tc qdisc add dev lo parent 1:4 handle 40: netem delay 10ms
    sudo tc filter add dev lo protocol ip parent 1:0 prio 1 u32 match ip dport 2049 0xffff flowid 1:4
    sudo tc filter add dev lo protocol ip parent 1:0 prio 1 u32 match ip sport 2049 0xffff flowid 1:4
    echo "[v4] 10 ms delay on NFS packets (port 2049) on lo"; tc -s qdisc show dev lo | grep -E "netem|prio" | cut -c1-110
}
cleanup_fault() { nfs_tc_off; }
teardown_run() {
    nfs_tc_off
    sudo umount -f $MNT 2> /dev/null || sudo umount -l $MNT 2> /dev/null
    sudo rm -f /etc/exports.d/v4nfs.exports; sudo exportfs -ra 2> /dev/null; sudo systemctl stop nfs-kernel-server 2> /dev/null
    return 0
}
fault_state() {
    echo "nfs mount: $(findmnt -no FSTYPE $MNT 2> /dev/null || echo none); tc on lo: $(tc qdisc show dev lo | tr '\n' ';' | cut -c1-160)"
    echo "nfs client ops: $(awk '/^proc4 /{print "calls " $2}' /proc/net/rpc/nfs 2> /dev/null) $(grep -c . /proc/net/rpc/nfs 2> /dev/null) lines"
}
