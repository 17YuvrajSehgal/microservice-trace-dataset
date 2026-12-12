# disk_read_errors - part of a file sits on blocks the device can no longer read: reads there fail with EIO (C8;
# fault_catalog amendment 2026-12-12, plan task T0.8; design in research-docs/docs/t0_1-recipe-designs.md).
# Program: the shared svc (C, Go, Python). The server reads 64 KB at a random place of a 64 MB file on /mnt/v4io and
# drops those pages from the cache afterwards, so every read goes to the device (V4_READ_FILE, V4_READ_DROP; healthy
# runs too). With the fault on, the device-mapper map under /mnt/v4io maps the blocks of the SECOND HALF of that file
# to the error target: reads there return EIO (about half the requests); everything else, file-system metadata
# included, is untouched.
# Not disk_full or inode_full (other errors, on writes): here READS fail with EIO, and block completions carry errors.
CAND="C8 (disk read errors, v4 controlled tier)"
MECH="svc reads 64 KB at random from a 64 MB file with the cache dropped; with the fault the blocks of the second half of the file return I/O errors (dm error target)"
REMEDIATION="replace the failing disk; restore the file from a copy; check the kernel log and the device's error counters"
LANGS="c go python"
SHORT=svc
PROGRAM=svc
DATA=/mnt/v4io/v4read.bin
export V4_READ_FILE=$DATA V4_READ_DROP=1
# the mechanism: reads that failed per second (the server's own count; 0 without the fault)
KPI=read_errs; KPI_DIR=up; KPI_FACTOR=10
. "$V4/lib/dm.sh"
setup_run() {
    v4_dm_up
    [[ -s $DATA ]] || head -c 64M /dev/urandom > $DATA
    sync
}
inject_fault() {
    # the file's extents in 4 KB file-system blocks -> 512-byte sectors of the device; error on the second half
    local ext=() total=0 half
    while read -r start len; do ext+=("$start $len"); total=$((total + len)); done < <(sudo filefrag -v -b4096 "$DATA" | awk '$1 ~ /^[0-9]+:$/ {gsub(/\.\./," "); split($4,p," "); n=$6+0; print p[1], n}' | awk '{print $1, $2}')
    half=$((total / 2))
    local tbl="" pos=0 seen=0 e s l
    # CHANGED AFTER THE LOCAL PILOT (12-12-2026): an extent that crosses the half was marked as error WHOLE, so almost
    # every read failed (400/s); it is now split at the half, so only blocks from the half on return errors
    for e in "${ext[@]}"; do
        read -r s l <<< "$e"
        if (( seen + l <= half )); then seen=$((seen + l)); continue; fi
        local skip=0
        (( seen < half )) && skip=$((half - seen))          # the first part of this extent is still in the first half
        local sec=$(((s + skip) * 8)) nsec=$(((l - skip) * 8))
        (( sec > pos )) && tbl+="$pos $((sec - pos)) linear $V4_DM_DEV $pos"$'\n'
        tbl+="$sec $nsec error"$'\n'; pos=$((sec + nsec)); seen=$((seen + l))
    done
    (( pos < V4_DM_SECTORS )) && tbl+="$pos $((V4_DM_SECTORS - pos)) linear $V4_DM_DEV $pos"
    printf '%s' "$tbl" | v4_dm_raw && echo "[v4] error target on $(printf '%s' "$tbl" | grep -c error) extents (second half of $DATA, $total blocks)"
    sudo dmsetup table v4io | head -5
}
cleanup_fault() { v4_dm_linear; return 0; }
teardown_run() { v4_dm_down; }
fault_state() { echo "dm table lines: $(sudo dmsetup table v4io 2> /dev/null | wc -l), error lines: $(sudo dmsetup table v4io 2> /dev/null | grep -c error)"; }
