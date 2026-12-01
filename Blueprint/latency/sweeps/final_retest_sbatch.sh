#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=final-retest
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=00:30:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/final-retest-%j.out
# Final re-test of the second fixes (results/FIXES.md, "After the re-test"): tools 36 cpu_runs, 42 new_programs,
# 62 gc_work. All three changes only ADD exclusions, so they cannot fire anywhere new: they are run on the runs
# where any of them fired in the re-test, plus their own families (code_spin_loop, code_regex_backtrack,
# unexpected_exec, gc_pause incl. healthy twins). All runs at once (about 80, one per core group), resumable.
# Windows as in the sweep: 10/20 s from injection -40 s and +30 s; 60 s exec slices from -70 s and +20 s.
set -uo pipefail
S=/scratch/yuvraj17/stratatrace; REPO=$S/repo; L=$REPO/Blueprint/latency
W=${W:-$S/work/final_retest}; RT=$S/work/sweep_retest/out
export BT2=$S/tools/bt21.sh
mkdir -p $W/out $W/tmp
X=$L/47_code_fd_leak/tools/extract_slice.sh
EGC='sched_switch|syscall_entry_madvise|syscall_entry_munmap|sched_process_fork'

one() {
  local id=$1 R A K CTF T O
  O=$W/out/$id; [ -f $O/.done ] && { echo "skip $id"; return; }
  rm -rf $O; mkdir -p $O
  R=$(python3 $REPO/dataset/runs.py path $id)
  A=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['fault']['injection_start_utc'])" $R/ground_truth.json)
  T=$W/tmp/$id; rm -rf $T; mkdir -p $T; K=$R/kernel
  if ls $R/kernel/kernel/*.gz >/dev/null 2>&1; then cp -a $R/kernel $T/k && find $T/k -name '*.gz' | xargs -r -P 4 -n 1 gzip -d; K=$T/k; fi
  CTF=$(dirname $(find $K -name metadata | head -1))
  at() { date -u -d "$A $1 seconds" "+%Y-%m-%d %H:%M:%S"; }
  bash $X $CTF $(at "- 40") 10 $T/b10 'sched_switch|syscall_entry_' >/dev/null 2>&1
  bash $X $CTF $(at "+ 30") 10 $T/f10 'sched_switch|syscall_entry_' >/dev/null 2>&1
  bash $X $CTF $(at "- 40") 20 $T/b20 "$EGC" >/dev/null 2>&1
  bash $X $CTF $(at "+ 30") 20 $T/f20 "$EGC" >/dev/null 2>&1
  bash $X $CTF $(at "- 70") 60 $T/b60 'sched_process_exec' >/dev/null 2>&1
  bash $X $CTF $(at "+ 20") 60 $T/f60 'sched_process_exec' >/dev/null 2>&1
  rm -rf $T/k
  for s in b10 f10 b20 f20; do [ -s $T/$s ] || { echo "SLICE FAILED $s" > $O/FAILED; rm -rf $T; touch $O/.done; return; }; done
  python3 $L/36_code_spin_loop/tools/cpu_runs.py $T/b10 $T/f10 10 > $O/36_cpu_runs 2>&1
  python3 $L/42_unexpected_exec/tools/new_programs.py $T/b60 $T/f60 $T/b10 > $O/42_new_programs 2>&1
  python3 $L/62_gc_pause/tools/gc_work.py $T/b20 $T/f20 20 > $O/62_gc_work 2>&1
  rm -rf $T; touch $O/.done
  echo "done $id $(date +%H:%M:%S)"
}
export -f one; export W L X EGC BT2 REPO

{
  for d in $RT/*/; do id=$(basename $d)
    grep -qE "^VERDICT: (LONG CPU STRETCHES|NEW PROGRAMS|THE GARBAGE)" $d/36_cpu_runs $d/42_new_programs $d/62_gc_work 2>/dev/null && echo $id
  done
  ls $RT | grep -E "^(code_spin_loop|spin_loop|code_regex_backtrack|unexpected_exec|gc_pause)__"
} | sort -u > $W/todo.txt
echo "node=$(hostname) runs=$(wc -l < $W/todo.txt) start $(date +%H:%M:%S)"
for t in $L/36_code_spin_loop/tools/cpu_runs.py $L/42_unexpected_exec/tools/new_programs.py $L/62_gc_pause/tools/gc_work.py; do
  echo "$(basename $t): $(python3 $t --selftest 2>&1 | tail -1), sha256 $(sha256sum $t | cut -c1-16)"; done
xargs -P 96 -a $W/todo.txt -I{} bash -c 'one {}'
echo "runs done=$(ls $W/out/*/.done | wc -l) failed=$(ls $W/out/*/FAILED 2>/dev/null | wc -l)"
rm -rf $W/tmp
echo "FINAL DONE $(date +%H:%M:%S)"
