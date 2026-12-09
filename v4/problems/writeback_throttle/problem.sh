# writeback_throttle - a writer is held back because the host's dirty-page limit is too low (C7).
# Program: the io_stall writer in buffered mode (V4_BUFFERED=1): 1 MB written every 1 ms, no fsync, up to ~1 GB/s
# of dirty pages (faster than the device can write back), cycling over a 256 MB file on /mnt/v4io. With the fault on, the host's dirty limits are set very
# low (vm.dirty_bytes 4 MB, vm.dirty_background_bytes 1 MB): once that much is dirty the kernel makes the writer
# wait inside write (balance_dirty_pages) until writeback catches up. The setting is host-wide, as such a
# misconfiguration would be; the old values are saved and restored.
# Not io_cap (a cgroup I/O limit: the wait is at the block layer) and not slow_device: here the device is fast; the
# writer is paced by the dirty-page limit before any I/O is issued.
CAND="C7 (writeback throttle, v4 controlled tier)"
MECH="io_stall writer buffered: 1 MB every 1 ms, no fsync (up to ~1 GB/s dirty); with the fault vm.dirty_bytes 4 MB and vm.dirty_background_bytes 1 MB host-wide"
REMEDIATION="restore sensible dirty limits (vm.dirty_ratio / dirty_bytes); pace or batch the writer, or give it its own device"
LANGS="c go java python node"
PROGRAM=io_stall
SHORT=iostall
export V4_BUFFERED=1
# CHANGED AFTER THE PILOT (09-12-2026): writes were 64 KB (~64 MB/s). The limits applied (dirty_bytes 4 MB) but the
# device kept up: only 1.5 MB was ever dirty, the writer never waited (op 0.020 -> 0.024 ms, unconfirmed). It must
# dirty pages faster than writeback cleans them; healthy runs stay unthrottled (256 MB file, far under the default limits).
KPI=op_avg_ms; KPI_DIR=up; KPI_FACTOR=5
SAVED=/dev/shm/v4_dirty_saved
setup_run() {
    mountpoint -q /mnt/v4io || { echo "[v4] /mnt/v4io is not mounted: run v4/lib/setup_vm.sh"; exit 1; }
    rm -f /mnt/v4io/*.dat
    [[ -s $SAVED ]] || for k in dirty_ratio dirty_background_ratio dirty_bytes dirty_background_bytes; do echo "$k $(cat /proc/sys/vm/$k)"; done > $SAVED
}
restore() {     # a *_ratio and its *_bytes exclude each other: write whichever was set (non-zero)
    while read -r k v; do [[ "$v" != 0 ]] && echo "$v" | sudo tee /proc/sys/vm/$k > /dev/null; done < $SAVED
}
inject_fault() {
    echo 1048576 | sudo tee /proc/sys/vm/dirty_background_bytes > /dev/null
    echo 4194304 | sudo tee /proc/sys/vm/dirty_bytes > /dev/null
    echo "[v4] vm.dirty_bytes $(cat /proc/sys/vm/dirty_bytes), vm.dirty_background_bytes $(cat /proc/sys/vm/dirty_background_bytes)"
}
cleanup_fault() { restore; return 0; }
teardown_run() { restore; rm -f $SAVED; return 0; }
fault_state() { echo "vm: $(for k in dirty_ratio dirty_background_ratio dirty_bytes dirty_background_bytes; do echo -n "$k=$(cat /proc/sys/vm/$k) "; done)dirty_kb=$(awk '/^Dirty:/ {print $2}' /proc/meminfo) writeback_kb=$(awk '/^Writeback:/ {print $2}' /proc/meminfo)"; }
