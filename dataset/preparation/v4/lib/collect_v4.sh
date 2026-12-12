#!/bin/bash
# collect_v4.sh - one v4 run: a small program that has (or does not have) one problem, traced with
# the same LTTng kernel profile as v2 and v3.
#
#   collect_v4.sh <problem> <language> <fault|healthy> <repeat>
#
# Timeline (seconds): start noise and the program, settle SETTLE_S, start the kernel trace,
# BASELINE_S healthy, then FAULT_S with the fault switched on (or, in a healthy run, nothing
# switched on - the same times are written to the ground truth so the same windows can be cut),
# then RECOVERY_S, stop. The program prints one stats line per second; those lines are the run's
# logs, and verify_v4.py compares them before and during the fault.
#
# Output: ~/archive/runs/v4_<problem>/v4_<problem>_<lang>_<mode>_r<repeat>/ with kernel/ (CTF,
# gzipped), logs/, metrics.csv, meta/, ground_truth.json, verification.json, SHA256SUMS. The folder
# name fits transfer/export_recipe.sh, so pull_from_vm.sh moves v4 like v3.
set -uo pipefail
PROBLEM="${1:?problem}"; LANG_="${2:?language}"; MODE="${3:?fault|healthy}"; REP="${4:?repeat}"
V4="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SETTLE_S="${SETTLE_S:-20}"; BASELINE_S="${BASELINE_S:-60}"; FAULT_S="${FAULT_S:-90}"; RECOVERY_S="${RECOVERY_S:-45}"
FAM="v4_${PROBLEM}"; RUN="${FAM}_${LANG_}_${MODE}_r${REP}"
OUT="$HOME/traces/$FAM/$RUN"; ARCH="${V4_ARCHIVE:-$HOME/archive/runs}/$FAM"
export V4_FLAG=/dev/shm/v4_fault V4_TIDS=/dev/shm/v4_tids V4_LANG="$LANG_"
utc() { date -u +%Y-%m-%dT%H:%M:%SZ; }
log() { echo "[$RUN] $*"; }

[[ "$MODE" == fault || "$MODE" == healthy ]] || { echo "mode must be fault or healthy"; exit 1; }
# shellcheck source=/dev/null
source "$V4/lib/common.sh"
# shellcheck source=/dev/null
source "$V4/problems/$PROBLEM/problem.sh" || { echo "no problem $PROBLEM"; exit 1; }
[[ " $LANGS " == *" $LANG_ "* ]] || { echo "$PROBLEM has no $LANG_ program (languages: $LANGS)"; exit 1; }
# A problem may check a different number in one language (KPI_python=done ...): see lock_contention.
eval "KPI=\${KPI_${LANG_}:-\$KPI}; KPI_DIR=\${KPI_DIR_${LANG_}:-\$KPI_DIR}; KPI_FACTOR=\${KPI_FACTOR_${LANG_}:-\$KPI_FACTOR}"
[[ -d "$ARCH/$RUN" ]] && { log "already collected - skipped"; exit 0; }

rm -rf "$OUT"; mkdir -p "$OUT/logs" "$OUT/meta" "$ARCH"
rm -f "$V4_FLAG" "$V4_TIDS"
sudo lttng destroy -a > /dev/null 2>&1 || true
declare -F setup_run > /dev/null && setup_run

# --- background noise and the program ---------------------------------------------------------
bash "$V4/lib/noise.sh" start "$OUT/logs"
CMD="$(program_cmd "$LANG_")"
PIN="${PIN_CPU:-}"
log "program: ${PIN:+taskset -c $PIN }$CMD"
BUILD="$V4/build/${PROGRAM:-$PROBLEM}/$LANG_"     # several problems can share one program (PROGRAM=svc)
export V4_CMD="${PIN:+taskset -c $PIN }$CMD"     # crash_loop restarts the program with this command
cd "$BUILD" || { echo "not built: $BUILD"; exit 1; }
# PROG_CGROUP (08-12-2026): start the program INSIDE that cgroup. cgroup v2 charges memory to the group a process
# is in when it first touches it, and does not move the charge when the process moves later: a JVM moved into a
# 96 MB group by post_start kept its 196 MB charged elsewhere and the limit did nothing (swap_thrash pilot).
# a FRESH program cgroup per run (09-12-2026): its counters (memory.events, io.stat, cpu.stat) add up over every
# run that used it, so meta/injection.txt showed one run's reclaim count in the next. rmdir only removes it
# when it is empty, which it is between runs.
sudo rmdir /sys/fs/cgroup/v4prog 2>/dev/null || true
ENTER_CG=""
if [[ -n "${PROG_CGROUP:-}" ]]; then
    sudo mkdir -p "$PROG_CGROUP"
    ENTER_CG="echo \$\$ | sudo tee $PROG_CGROUP/cgroup.procs > /dev/null; "
fi
# shellcheck disable=SC2086
setsid bash -c "${ENTER_CG}${ULIMIT_N:+ulimit -n $ULIMIT_N; }${ULIMIT_C:+ulimit -c $ULIMIT_C; }exec ${PIN:+taskset -c $PIN }$CMD" > >(python3 -u "$V4/lib/stamp.py" > "$OUT/logs/program.log") 2>&1 &
PID=$!
cd - > /dev/null
sleep 2
kill -0 "$PID" 2>/dev/null || { log "the program died at start:"; tail -5 "$OUT/logs/program.log"; bash "$V4/lib/noise.sh" stop; exit 1; }
declare -F post_start > /dev/null && post_start "$PID"
python3 -u "$V4/lib/sampler.py" "$PID" > "$OUT/metrics.csv" 2> "$OUT/logs/sampler.err" &
SAMPLER=$!
sleep "$SETTLE_S"

# --- kernel trace (the shared profile, kernel_profile.sh; 8M x 32 per CPU) ----
sudo lttng create "$RUN" --output="$OUT/kernel" > /dev/null
sudo lttng enable-channel -k channel0 --subbuf-size="${KERNEL_SUBBUF_SIZE:-8M}" --num-subbuf="${KERNEL_NUM_SUBBUF:-32}" > /dev/null
# the shared profile (all syscalls + every group, written to meta/kernel_profile.txt); KERNEL_EXTRA adds more
. "$V4/../microservice-lttng-data-collection-scripts/kernel_profile.sh"
mkdir -p "$OUT/meta"
strata_enable_kernel_profile channel0 "$OUT/meta"
sudo lttng add-context --kernel --channel channel0 --type=pid --type=tid --type=procname > /dev/null 2>&1 || true
for ctx in cgroup_ns pid_ns net_ns mnt_ns ipc_ns user_ns; do
    sudo lttng add-context --kernel --channel channel0 --type="$ctx" > /dev/null 2>&1 || true
done
sudo lttng list "$RUN" > "$OUT/meta/lttng_enabled_kernel.txt" 2>&1
clocks() { python3 -c "import time; print('realtime', time.clock_gettime(time.CLOCK_REALTIME), 'monotonic', time.clock_gettime(time.CLOCK_MONOTONIC), 'boottime', time.clock_gettime(time.CLOCK_BOOTTIME))"; }
sudo lttng start > /dev/null
TRACE_START=$(utc); clocks > "$OUT/meta/clocks_start.txt"
log "tracing from $TRACE_START ($MODE)"

# INJECTION EVIDENCE (08-12-2026): meta/injection.txt holds what the injector printed and the injector's own state
# before the fault, 30 s into it and after cleanup - the flag word, the program cgroup's limits and counters, the
# shared memory group, swap, the device-mapper table - so a run whose limit never applied shows it. Healthy runs get
# the same snapshots (nothing applied). A problem may add fault_state() for anything special.
INJ="$OUT/meta/injection.txt"
v4_state() {
    echo "== $1 at $(utc)"
    echo "flag: $(cat "$V4_FLAG" 2>/dev/null || echo none)"
    for cg in /sys/fs/cgroup/v4prog /sys/fs/cgroup/v4pod /sys/fs/cgroup/v4pod/prog /sys/fs/cgroup/v4pod/nb; do
        [[ -d $cg ]] || continue
        echo "-- $cg procs=$(wc -l < $cg/cgroup.procs 2>/dev/null)"
        for f in cpu.max cpu.stat memory.max memory.high memory.current memory.events memory.swap.current io.max io.stat; do
            [[ -r $cg/$f ]] && echo "$f: $(tr '\n' ' ' < $cg/$f)"
        done
    done
    echo "swap: $(swapon --show=NAME,SIZE,USED --noheadings 2>/dev/null | tr '\n' ' ')"
    sudo dmsetup table 2>/dev/null | sed 's/^/dm: /'
    declare -F fault_state > /dev/null && fault_state "$PID"
}
sleep "$BASELINE_S"
v4_state "before the fault" >> "$INJ" 2>&1
FAULT_START=$(utc)
if [[ "$MODE" == fault ]]; then
    echo "== inject at $FAULT_START" >> "$INJ"
    if declare -F inject_fault > /dev/null; then inject_fault "$PID" "$OUT" >> "$INJ" 2>&1; else echo "${FAULT_MODE:-on}" > "$V4_FLAG"; fi
    log "fault ON at $FAULT_START"
fi
sleep 30
v4_state "30 s into the fault window" >> "$INJ" 2>&1
sleep $((FAULT_S - 30))
FAULT_END=$(utc)
if [[ "$MODE" == fault ]]; then
    echo "== cleanup at $FAULT_END" >> "$INJ"
    if declare -F cleanup_fault > /dev/null; then cleanup_fault "$PID" "$OUT" >> "$INJ" 2>&1; else rm -f "$V4_FLAG"; fi
    log "fault OFF at $FAULT_END"
fi
v4_state "after cleanup" >> "$INJ" 2>&1
sleep "$RECOVERY_S"

STOP=$(sudo lttng stop 2>&1); clocks > "$OUT/meta/clocks_end.txt"
sudo lttng destroy > /dev/null 2>&1 || true
TRACE_END=$(utc)
LOSS=$(echo "$STOP" | grep -oiE '[0-9]+ events? (were|was) discarded|[0-9]+ packets? (were|was) lost' | tr '\n' ';')
echo "$STOP" > "$OUT/meta/lttng_stop.txt"
# what the trace RECORDED per group of the shared profile, and any loss (08-12-2026); after tracing, so no noise.
# sudo: the trace folder still belongs to root here (lttng runs as root; it is handed over at packaging)
sudo python3 "$V4/../microservice-lttng-data-collection-scripts/check_profile.py" "$(dirname "$(sudo find "$OUT/kernel" -name metadata | head -1)")" --seconds 30 > "$OUT/meta/check_profile.txt" 2>&1 || true

kill "$SAMPLER" 2>/dev/null
kill -TERM -- "-$PID" 2>/dev/null; kill -TERM "$PID" 2>/dev/null; sleep 2
kill -KILL -- "-$PID" 2>/dev/null; kill -KILL "$PID" 2>/dev/null   # a deadlocked program does not exit on TERM
declare -F cleanup_fault > /dev/null && [[ "$MODE" == fault ]] && cleanup_fault "$PID" "$OUT" > /dev/null 2>&1
rm -f "$V4_FLAG"
# teardown_run (batch 3, 08-12-2026): undo what setup_run built, in fault AND healthy runs, so the next
# problem finds the VM as setup_vm.sh left it (/mnt/v4io on its loop device, no swap, no extra cgroups)
declare -F teardown_run > /dev/null && teardown_run > "$OUT/meta/teardown.txt" 2>&1
bash "$V4/lib/noise.sh" stop
[[ -f "$V4_TIDS" ]] && cp "$V4_TIDS" "$OUT/meta/tids.txt"

# --- ground truth, check, package ---------------------------------------------------------------
python3 - "$OUT/ground_truth.json" <<PY
import json, sys
json.dump({"fault": {"family": "$FAM", "name": "$PROBLEM", "language": "$LANG_", "mode": "$MODE",
                     "candidate": "$CAND", "mechanism": """$MECH""", "target_process": "$(program_comm "$LANG_")",
                     "fault_mode": "${FAULT_MODE:-external}", "pid": $PID, "pinned_cpu": "${PIN:-${ROLE_CPU:-none}}",
                     "injection_start_utc": "$FAULT_START", "injection_end_utc": "$FAULT_END",
                     "note": "in a healthy run nothing was switched on; the times mark the same windows"},
           "remediation": {"action": """$REMEDIATION"""}, "trace": {"start_utc": "$TRACE_START", "end_utc": "$TRACE_END"},
           "event_loss": "${LOSS:-none}"}, open(sys.argv[1], "w"), indent=2)
PY
python3 "$V4/lib/verify_v4.py" "$OUT" "$KPI" "$KPI_DIR" "$KPI_FACTOR" "${KPI_STAT:-median}" ${KPI_MIN:+--min $KPI_MIN} --plot "$OUT/verification.png" > "$OUT/verification.json"
VERDICT=$(python3 -c "import json; print(json.load(open('$OUT/verification.json'))['verdict'])")
sudo chown -R "$USER" "$OUT"
find "$OUT/kernel" -type f ! -name metadata ! -path '*/index/*' -size +1M -print0 | xargs -0 -r pigz -p 6
echo "$RUN end $(utc)" > "$OUT/meta/runinfo_end.txt"   # pull_from_vm.sh --verify counts runs by this file
(cd "$OUT" && find . -type f ! -path './kernel/*' ! -name 'SHA256SUMS*' -size -8M -print0 | sort -z | xargs -0 sha256sum > ../SHA256SUMS.$$ && mv ../SHA256SUMS.$$ SHA256SUMS)   # the list must not name itself
mv "$OUT" "$ARCH/$RUN"
echo "$RUN,$FAM,$LANG_,$MODE,$REP,$VERDICT,${LOSS:-clean},$(utc)" >> "${V4_MANIFEST:-$HOME/v4_manifest.csv}"
log "DONE verification=$VERDICT event_loss=${LOSS:-clean} size=$(du -sh "$ARCH/$RUN" | cut -f1)"
