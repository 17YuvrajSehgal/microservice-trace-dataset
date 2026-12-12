# slow_log_volume - synchronous logging to a slow volume makes every request wait for the disk (C6; fault_catalog
# amendment 2026-12-12, plan task T0.8; design in research-docs/docs/t0_1-recipe-designs.md).
# Program: the shared svc (C, Go, Python). The server appends one log line per request to /mnt/v4io/svc.log, opened
# O_SYNC (V4_LOG_FILE, healthy runs too); nothing else on the request path touches a disk. With the fault on, the
# device-mapper map under /mnt/v4io delays every I/O by 20 ms (dm-delay, lib/dm.sh): each log write now waits 20 ms
# or more, and the request threads sit in D state inside write().
# Not slow_device (a writer that only writes data), not fsync_storm (many syncs on a fast disk): here the slow part is
# a LOG write on the request path.
CAND="C6 (blocking log writes to a slow volume, v4 controlled tier)"
MECH="svc appends one O_SYNC log line per request to /mnt/v4io; with the fault the device under it delays every I/O by 20 ms"
REMEDIATION="log asynchronously (a buffer and a writer thread), drop O_SYNC, or put the log on a fast volume"
LANGS="c go python"
SHORT=svc
PROGRAM=svc
export V4_LOG_FILE=/mnt/v4io/svc.log
# CHANGED AFTER THE LOCAL PILOT (12-12-2026): the first guess (threads in D state) was already at its top without the
# fault (C and Python 4, Go 1: an O_SYNC write to the loop-backed test disk is slow by itself), so it could not rise.
# The request time IS the log write time here, so the check is p99 (pilot: fault x7.2-x8.6, twins x0.8-x1.0; requests
# per second fell x0.1). Note: even healthy, this program served about 120 requests/s on the laptop (p99 about 50 ms).
KPI=p99_ms; KPI_DIR=up; KPI_FACTOR=3
. "$V4/lib/dm.sh"
setup_run() { v4_dm_up; rm -f /mnt/v4io/svc.log; }
inject_fault() { v4_dm_table delay "$V4_DM_DEV" 0 20; echo "[v4] every I/O on /mnt/v4io delayed 20 ms"; }
cleanup_fault() { v4_dm_linear; return 0; }
teardown_run() { rm -f /mnt/v4io/svc.log; v4_dm_down; }
fault_state() { echo "dm table: $(sudo dmsetup table v4io 2> /dev/null | cut -c1-80); log size $(du -h /mnt/v4io/svc.log 2> /dev/null | cut -f1); threads in D: $(for t in /proc/$1/task/*; do awk '{print $3}' $t/stat 2> /dev/null; done | grep -c D)"; }
