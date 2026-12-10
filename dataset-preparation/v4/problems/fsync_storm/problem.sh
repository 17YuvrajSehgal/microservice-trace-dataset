# fsync_storm - a writer that forces every small record to disk.
# The program appends a 256-byte record every 2 ms (500 per second) on /mnt/v4io and normally
# calls fsync once a second. With the fault on, it calls fsync after every record: 500 forced
# flushes per second instead of 1, each one waiting for the device. Nothing fails; every write
# gets slower and the disk is busy with tiny writes.
CAND="C3 (fsync storm, v4 controlled tier)"
MECH="500 records/s of 256 bytes on /mnt/v4io; fsync once a second normally, after every record with the fault"
REMEDIATION="batch the records and fsync once per batch (group commit), or use a write-ahead log with periodic sync"
LANGS="c go java python node"
SHORT=fsync
KPI=fsyncs; KPI_DIR=up; KPI_FACTOR=20
setup_run() {
    mountpoint -q /mnt/v4io || { echo "[v4] /mnt/v4io is not mounted: run v4/lib/setup_vm.sh"; exit 1; }
    sudo fsfreeze -u /mnt/v4io 2>/dev/null
    rm -f /mnt/v4io/*.dat /mnt/v4io/*.log
}
