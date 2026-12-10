# slow_device - the disk under a writer answers every request late (C5).
# Program: the io_stall writer (a 4 KB record + fsync every 5 ms on /mnt/v4io). /mnt/v4io is remounted on a
# device-mapper map of its loop device (lib/dm.sh). With the fault on, the map becomes a dm-delay target: every
# read and write waits 20 ms in the device. Nothing fails and nothing freezes; every write and fsync is slower.
# Not io_stall (the device stops 2 s in 6, then a burst) and not anomaly_disk (another process floods the disk):
# here the device itself is slow for everyone, all the time, with few requests in flight.
CAND="C5 (slow device, v4 controlled tier)"
MECH="a 4 KB write + fsync every 5 ms on /mnt/v4io; with the fault the device-mapper map under it delays every I/O by 20 ms (dm-delay)"
REMEDIATION="find the slow device (a failing disk, a throttled volume, a slow network block device) and move the data off it"
LANGS="c go java python node"
PROGRAM=io_stall
SHORT=iostall
KPI=op_avg_ms; KPI_DIR=up; KPI_FACTOR=5
. "$V4/lib/dm.sh"
setup_run() {
    v4_dm_up
    rm -f "$V4_DM_MNT"/*.dat
}
inject_fault() { v4_dm_table delay "$V4_DM_DEV" 0 20; echo "[v4] every I/O on $V4_DM_MNT delayed 20 ms"; }
cleanup_fault() { v4_dm_linear; return 0; }
teardown_run() { v4_dm_down; }
