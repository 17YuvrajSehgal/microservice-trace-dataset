#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=bp65-74-sweep
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=01:30:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/bp65-74-sweep-%j.out
# False-alarm sweep for the tools of blueprints 65-74 on EVERY run of the dataset (1079: v2, v3, v4 incl. the
# healthy twins and the v2 normal runs), found through dataset/catalog/runs.csv. A tool's own problem is scored
# by its RESULTS.md (the calibration on the cut slices); every other run here is a false-alarm test.
# Per run: two 20 s slices cut once (baseline from injection-40 s, suspect from injection+30 s; a run with no
# injection time - v2 normal - uses trace start + 100 s), the ten tools, then the slices are deleted.
# read/pread64 are NOT cut: on a busy app they are ~96% of a slice (sweep 33-64, 30-11-2026) and only
# conn_fail's I/O count uses them - it then counts writes only, the same in both slices.
# Pilot 09-12 on the login node: the largest v3 Sock Shop run 6 min 39 s, the largest Train Ticket run similar.
# Tool only, no LLM. Resumable: a run whose .done marker exists is skipped.
#   PILOT=<run_id> bash bp65_74_sweep.sbatch     # one run, on the login node, as a test
set -uo pipefail
S=/scratch/yuvraj17/stratatrace; REPO=$S/repo; L=$REPO/Blueprint/latency
W=${W:-$S/work/sweep_bp65_74}; JOBS=${JOBS:-96}
export BT2=$S/tools/bt21.sh
export TMPDIR="${SLURM_TMPDIR:-/tmp}/bt"; mkdir -p "$TMPDIR" "$W/out" "$W/tmp"
module load python/3.11 >/dev/null 2>&1 || true
X=$L/47_code_fd_leak/tools/extract_slice.sh
EV='block_(bio_queue|bio_remap|getrq|rq_insert|rq_issue|rq_complete)|writeback_balance_dirty_pages|kp_|mm_vmscan_(memcg|direct)_reclaim_(begin|end)|syscall_(entry|exit)_(connect|accept|accept4|openat|open|creat|mkdir|mkdirat|unlink|unlinkat|write|pwrite64|writev|pwritev|fsync|fdatasync)|sched_switch|sched_waking|sched_wakeup|sched_process_(fork|exit|exec)|sched_stat_runtime|net_dev_queue'
full_cut() {
  local ts=$1 len=$2 out=$3 end; end=$(date -u -d "$ts UTC + $len seconds" "+%Y-%m-%d %H:%M:%S")
  $BT2 --clock-gmt --begin "$ts" --end "$end" "$CTF" 2>/dev/null | { grep -E "$EV" || true; } > $out
}
one() {
  local id=$1 R=$2 A=$3
  local O=$W/out/$id; [ -f $O/.done ] && return
  rm -rf $O; mkdir -p $O
  local CTF; CTF=$(dirname $(find $R/kernel -name metadata | head -1))
  if [ -z "$A" ]; then
    local o; o=$(python3 $L/47_code_fd_leak/tools/idx_summary.py "$CTF")
    A="$(echo "$o" | awk '/^date \(UTC\)/{print $4}')T$(echo "$o" | awk '/^trace start/{print substr($4,1,8)}')Z"
    A=$(date -u -d "$A + 100 seconds" +%Y-%m-%dT%H:%M:%SZ)
  fi
  local T=$W/tmp/$id; mkdir -p $T
  at() { local n=$1; if [ "${n#-}" != "$n" ]; then date -u -d "$A - ${n#-} seconds" "+%Y-%m-%d %H:%M:%S"; else date -u -d "$A + ${n#+} seconds" "+%Y-%m-%d %H:%M:%S"; fi; }
  bash $X "$CTF" $(at -40) 20 $T/b "$EV" >> $T/x.log 2>&1
  bash $X "$CTF" $(at +30) 20 $T/f "$EV" >> $T/x.log 2>&1
  [ -s $T/b ] || full_cut "$(at -40)" 20 $T/b >> $T/x.log 2>&1      # no index (the 184 v4 batch-3/4 runs), or the
  [ -s $T/f ] || full_cut "$(at +30)" 20 $T/f >> $T/x.log 2>&1      # packet-copy shortcut failed: the full trace
  for s in b f; do [ -s $T/$s ] || { echo "SLICE FAILED $s ($(tail -1 $T/x.log))" > $O/FAILED; rm -rf $T; touch $O/.done; return; }; done
  py() { local name=$1; shift; python3 "$@" > $O/$name 2>&1; }
  py 65_blk_wait        $L/65_slow_device/tools/blk_wait.py $T/b $T/f 20
  py 67_cache_steal     $L/67_page_cache_stolen/tools/cache_steal.py $T/b $T/f 20
  py 68_swap_rate       $L/68_swap_thrash/tools/swap_rate.py $T/b $T/f 20
  py 69_compound_check  $L/69_compound/tools/compound_check.py $T/b $T/f 20
  py 70_new_paths       $L/70_file_scan/tools/new_paths.py $T/b $T/f 20
  py 71_conn_fail       $L/71_bad_port/tools/conn_fail.py $T/b $T/f 20
  py 73_create_fail     $L/73_inode_full/tools/create_fail.py $T/b $T/f 20
  py 74_dirty_throttle  $L/74_writeback_throttle/tools/dirty_throttle.py $T/b $T/f 20
  echo "$A" > $O/injection_utc; rm -rf $T; touch $O/.done
}
export -f one full_cut; export W L X EV BT2
python3 - "$REPO/dataset/catalog/runs.csv" "$S/dataset" > $W/runs.tsv <<'PY'
import csv, sys, os
for r in csv.DictReader(open(sys.argv[1])):
    print(r["run_id"], os.path.join(sys.argv[2], r["path"]), r["injection_start_utc"], sep="\t")
PY
if [ -n "${PILOT:-}" ]; then grep -P "^$PILOT\t" $W/runs.tsv | while IFS=$'\t' read -r id R A; do time one "$id" "$R" "$A"; done; exit; fi
echo "runs: $(wc -l < $W/runs.tsv), $JOBS at once, start $(date -u +%H:%M)"
xargs -a $W/runs.tsv -P $JOBS -d '\n' -I{} bash -c 'IFS=$'"'"'\t'"'"' read -r id R A <<< "{}"; one "$id" "$R" "$A"'
echo "SWEEP DONE $(date -u +%H:%M): $(ls $W/out/*/.done | wc -l) of $(wc -l < $W/runs.tsv); failed slices: $(ls $W/out/*/FAILED 2>/dev/null | wc -l)"
