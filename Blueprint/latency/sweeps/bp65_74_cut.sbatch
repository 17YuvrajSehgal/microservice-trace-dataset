#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=bp65-74-cut
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=00:20:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/bp65-74-cut-%j.out
# Blueprints 65-74 (v4 batches 3-4): cut the two calibration slices of every run of the 10 new problems ONCE,
# with every event the new tools read, so each tool can then be tested in minutes.
#   baseline: 20 s from injection-40 s      suspect: 20 s from injection+30 s      (as for blueprints 57-64)
# The new runs have no index/ yet, so babeltrace reads each trace from its start (pilot 09-12: 30 s per run for both slices, ~330 MB; 184 runs at 64 at once ~5 min).
# Out: $W/<run_id>/{base,fault}.txt + .done. Resumable.  PILOT=<run_id> bash bp65_74_cut.sbatch  (login node)
set -uo pipefail
S=/scratch/yuvraj17/stratatrace; REPO=$S/repo; W=${W:-$S/work/bp65_74_slices}; JOBS=${JOBS:-64}
export BT2=$S/tools/bt21.sh; mkdir -p $W
module load python/3.11 >/dev/null 2>&1 || true
# block path (65/66), writeback (74), swap kprobes and memcg reclaim (67/68), connects (71/72), file opens and
# creates (70/73), write/sync calls (the writers waits), process life and scheduling (69: cap_check), net_dev_queue (69: conn_rate)
export EV='block_(bio_queue|bio_remap|getrq|rq_insert|rq_issue|rq_complete)|writeback_balance_dirty_pages|kp_|mm_vmscan_(memcg|direct)_reclaim_(begin|end)|syscall_(entry|exit)_(connect|accept|accept4|openat|open|creat|mkdir|mkdirat|unlink|unlinkat|write|pwrite64|writev|pwritev|fsync|fdatasync|read|pread64)|sched_switch|sched_waking|sched_wakeup|sched_process_(fork|exit|exec)|sched_stat_runtime|net_dev_queue'
cut1() {
  local id=$1 R=$2 inj=$3 O=$W/$1
  [ -f $O/.done ] && return 0
  rm -rf $O; mkdir -p $O
  local CTF; CTF=$(dirname $(find $R/kernel -name metadata | head -1))
  for w in base:-40 fault:30; do
    local n=${w%%:*} off=${w##*:} b e
    b=$(date -u -d "$inj $off seconds" "+%Y-%m-%d %H:%M:%S"); e=$(date -u -d "$inj $((off + 20)) seconds" "+%Y-%m-%d %H:%M:%S")
    $BT2 --clock-gmt --begin "$b" --end "$e" "$CTF" 2>/dev/null | { grep -E "$EV" || true; } > $O/$n.txt
  done
  echo "$inj" > $O/injection_utc; touch $O/.done; echo "done $id $(wc -l < $O/fault.txt)"
}
export -f cut1; export W
python3 - "$REPO/dataset/catalog/runs.csv" "$S/dataset" > $W/runs.tsv <<'PY'
import csv, sys, os
for r in csv.DictReader(open(sys.argv[1])):
    if r["campaign"] in ("v4-batch3", "v4-batch4"):
        print(r["run_id"], os.path.join(sys.argv[2], r["path"]), r["injection_start_utc"], sep="\t")
PY
if [ -n "${PILOT:-}" ]; then grep -P "^$PILOT\t" $W/runs.tsv | while IFS=$'\t' read -r id R inj; do time cut1 $id $R $inj; done; exit; fi
echo "runs: $(wc -l < $W/runs.tsv), $JOBS at once, start $(date -u +%H:%M)"
xargs -a $W/runs.tsv -P $JOBS -L 1 bash -c 'cut1 "$0" "$1" "$2"'
echo "CUT DONE $(date -u +%H:%M): $(ls $W/*/.done | wc -l) of $(wc -l < $W/runs.tsv)"
