# dm.sh - put a device-mapper layer under /mnt/v4io, so a fault can make the device slow (or, later, fail)
# while the writer program keeps writing /mnt/v4io/<lang>.dat as always. Sourced by problem.sh files.
#
#   v4_dm_up            /mnt/v4io remounted from /dev/mapper/v4io, a pass-through (linear) map of its loop device
#   v4_dm_table ARGS    swap the live map, e.g. "delay $V4_DM_DEV 0 20" (suspend, load, resume: no unmount)
#   v4_dm_linear        back to the pass-through map
#   v4_dm_down          unmount, remove the map, mount the loop device again (the state setup_vm.sh leaves)
#
# Always undo with v4_dm_down (teardown_run), even after a healthy run: io_stall and fsync_storm use the same
# mount and expect the plain loop device.
V4_DM_MNT=/mnt/v4io
V4_DM_IMG=/var/lib/v4io.img
V4_DM_NAME=v4io

v4_dm_up() {
    sudo dmsetup info "$V4_DM_NAME" > /dev/null 2>&1 && v4_dm_down
    local src; src=$(findmnt -no SOURCE "$V4_DM_MNT")
    [[ "$src" == /dev/loop* ]] || { echo "[v4] $V4_DM_MNT is not on a loop device ($src): run setup_vm.sh"; exit 1; }
    sudo umount "$V4_DM_MNT" || exit 1
    V4_DM_DEV=$(sudo losetup -j "$V4_DM_IMG" | head -1 | cut -d: -f1)
    [[ -n "$V4_DM_DEV" ]] || V4_DM_DEV=$(sudo losetup -f --show "$V4_DM_IMG")
    V4_DM_SECTORS=$(sudo blockdev --getsz "$V4_DM_DEV")
    echo "0 $V4_DM_SECTORS linear $V4_DM_DEV 0" | sudo dmsetup create "$V4_DM_NAME" || exit 1
    sudo mount "/dev/mapper/$V4_DM_NAME" "$V4_DM_MNT" && sudo chown "$USER" "$V4_DM_MNT"
    export V4_DM_DEV V4_DM_SECTORS
    echo "[v4] $V4_DM_MNT on /dev/mapper/$V4_DM_NAME (linear over $V4_DM_DEV, $V4_DM_SECTORS sectors)"
}

v4_dm_table() {
    sudo dmsetup suspend "$V4_DM_NAME" && \
    echo "0 $V4_DM_SECTORS $*" | sudo dmsetup load "$V4_DM_NAME" && \
    sudo dmsetup resume "$V4_DM_NAME"
}

v4_dm_linear() { v4_dm_table linear "$V4_DM_DEV" 0; }

# v4_dm_raw: load a whole multi-line table from stdin (T0.8 C8: linear segments with an error segment between them)
v4_dm_raw() {
    local t; t=$(cat)
    sudo dmsetup suspend "$V4_DM_NAME" && echo "$t" | sudo dmsetup load "$V4_DM_NAME" && sudo dmsetup resume "$V4_DM_NAME"
}

v4_dm_down() {
    sudo dmsetup info "$V4_DM_NAME" > /dev/null 2>&1 || return 0
    sudo dmsetup resume "$V4_DM_NAME" 2>/dev/null        # a suspended map would hang the unmount
    sudo umount "$V4_DM_MNT" 2>/dev/null
    sudo dmsetup remove "$V4_DM_NAME"
    sudo mount -o loop "$V4_DM_IMG" "$V4_DM_MNT" && sudo chown "$USER" "$V4_DM_MNT"
    echo "[v4] $V4_DM_MNT back on $(findmnt -no SOURCE "$V4_DM_MNT")"
}
