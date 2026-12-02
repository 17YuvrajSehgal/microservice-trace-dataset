#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=tools4-14-sweep
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=01:30:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/tools4-14-sweep-%j.out
# Re-run of blueprints 4 and 14 only, on all 895 runs, after the 01-12-2026 sweep of 1-32 found window problems:
#   4  (mem_pressure.py, pid_ns fix): the 10 s slice at +30 s AND its yaml's 30 s slice from the window start
#   14 (futex_hang.py): 60 s from injection-5 s; its tool counts threads born in the slice, and v4 deadlocks form
#      at the injection
# The same slices as tools1_32_sweep.sbatch now cuts. Outputs 04_mem_pressure and 14_futex_hang replace the
# ones of the 1-32 sweep. Tool only, no API. Resumable (.done per run).
#
#   PILOT=<run_id> bash tools4_14_sweep.sbatch     # one run, on the login node
set -uo pipefail
S=/scratch/yuvraj17/stratatrace
REPO=$S/repo; L=$REPO/Blueprint/latency
W=${W:-$S/work/sweep_tools4_14}
JOBS=${JOBS:-150}; JOBS_GZ=${JOBS_GZ:-40}
export BT2=$S/tools/bt21.sh
export TMPDIR="${SLURM_TMPDIR:-/tmp}/bt"; mkdir -p "$TMPDIR" "$W/out" "$W/k" "$W/tmp"
module load python/3.11 >/dev/null 2>&1 || true
X=$L/47_code_fd_leak/tools/extract_slice.sh
SCH='sched_switch|sched_waking|sched_wakeup'
EM="$SCH|mm_vmscan_|block_rq_|sched_process_|syscall_entry_mmap"
EH='syscall_entry_futex|syscall_exit_futex|sched_process_fork|sched_process_exit'

full_cut() {
  local ts=$1 len=$2 out=$3 ev=$4 end; end=$(date -u -d "$ts UTC + $len seconds" "+%Y-%m-%d %H:%M:%S")
  $BT2 --clock-gmt --begin "$ts" --end "$end" "$CTF" 2>/dev/null | { grep -E "$ev" || true; } > $out
}
one() {
  local id=$1 R=$2 A=$3
  local O=$W/out/$id; [ -f $O/.done ] && { echo "skip $id"; return; }
  rm -rf $O; mkdir -p $O
  local K=$R/kernel tmpk=""
  if ls $R/kernel/kernel/*.gz >/dev/null 2>&1; then
    tmpk=$W/k/$id; rm -rf $tmpk; cp -a $R/kernel $tmpk && find $tmpk -name '*.gz' | xargs -r -P 4 -n 1 gzip -d; K=$tmpk
  fi
  local CTF; CTF=$(dirname $(find $K -name metadata | head -1))
  if [ -z "$A" ]; then
    local o; o=$(python3 $L/47_code_fd_leak/tools/idx_summary.py "$CTF")
    A="$(echo "$o" | awk '/^date \(UTC\)/{print $4}')T$(echo "$o" | awk '/^trace start/{print substr($4,1,8)}')Z"
    A=$(date -u -d "$A + 100 seconds" +%Y-%m-%dT%H:%M:%SZ)
  fi
  local T=$W/tmp/$id; mkdir -p $T
  at() { local n=$1; if [ "${n#-}" != "$n" ]; then date -u -d "$A - ${n#-} seconds" "+%Y-%m-%d %H:%M:%S"; else date -u -d "$A + ${n#+} seconds" "+%Y-%m-%d %H:%M:%S"; fi; }
  local s sl lb ts ev
  for s in f10:10:+30:EM m30:30:+0:EM h60:60:-5:EH; do
    IFS=: read sl lb ts ev <<< "$s"
    bash $X "$CTF" $(at $ts) $lb $T/$sl "${!ev}" >> $T/x.log 2>&1
    [ -s $T/$sl ] || full_cut "$(at $ts)" $lb $T/$sl "${!ev}" >> $T/x.log 2>&1
  done
  [ -n "$tmpk" ] && rm -rf $tmpk
  run() { local name=$1; shift; python3 "$@" > $T/$name.out 2>&1; echo $? > $T/$name.rc; }
  pk() { local name=$1 raw=$2 re=$3 l; { cat $T/$raw.out
      if [ "$(cat $T/$raw.rc)" != 0 ]; then echo "(tool failed, exit $(cat $T/$raw.rc))"
      else l=$(grep -E "$re" $T/$raw.out | head -1)
        if [ -n "$l" ]; then echo "VERDICT: FIRED: ${l#VERDICT: }"; else echo "VERDICT: NO (no line matches: $re)"; fi; fi
    } > $O/$name; }
  run mem10 $L/4_svc_mem_cap/tools/mem_pressure.py $T/f10 10
  run mem30 $L/4_svc_mem_cap/tools/mem_pressure.py $T/m30 30
  cat $T/mem10.out $T/mem30.out > $T/mem.out; cat $T/mem10.rc $T/mem30.rc | sort -rn | head -1 > $T/mem.rc
  run hang  $L/14_deadlock/tools/futex_hang.py $T/h60 60
  pk 04_mem_pressure mem  'VICTIM CONTAINER'
  pk 14_futex_hang   hang 'VERDICT: DEADLOCK'
  rm -rf $T; touch $O/.done
  echo "done $id $(date +%H:%M:%S)"
}
export -f one full_cut; export W L X SCH EM EH BT2 TMPDIR

python3 - "$REPO/dataset/catalog/runs.csv" "$W" <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
root = "/scratch/yuvraj17/stratatrace/dataset/"
with open(sys.argv[2] + "/todo_plain.txt", "w") as p, open(sys.argv[2] + "/todo_gz.txt", "w") as g:
    for r in rows:
        line = f'{r["run_id"]} {root}{r["path"]} {r["injection_start_utc"] if r["mode"] != "normal" else ""}\n'
        (g if r["campaign"].startswith("v3") else p).write(line)
PY
run_line() { set -- $1; if [ $# -eq 3 ]; then one "$1" "$2" "$3"; else one "$1" "$2" ""; fi; }
export -f run_line
if [ -n "${PILOT:-}" ]; then run_line "$(grep -h "^$PILOT " $W/todo_plain.txt $W/todo_gz.txt)"; exit 0; fi
echo "node=$(hostname) plain=$(wc -l < $W/todo_plain.txt) (jobs $JOBS) v3=$(wc -l < $W/todo_gz.txt) (jobs $JOBS_GZ) start $(date +%H:%M:%S)"
( xargs -P "$JOBS_GZ" -a $W/todo_gz.txt -I{} bash -c 'run_line "{}"'; echo "v3 part done $(date +%H:%M:%S)" ) &
xargs -P "$JOBS" -a $W/todo_plain.txt -I{} bash -c 'run_line "{}"'
echo "plain part done $(date +%H:%M:%S)"
wait
echo "runs done=$(ls $W/out/*/.done | wc -l)"
rm -rf $W/tmp $W/k
echo "SWEEP DONE $(date +%H:%M:%S)"
