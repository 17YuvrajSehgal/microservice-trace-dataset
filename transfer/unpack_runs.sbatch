#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=unpack-runs
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=00:45:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/unpack-runs-%j.out
# Unpack the gzipped KERNEL trace of the listed runs in place, in the working copy (as v4 was on 30-11-2026;
# the archives keep the gzipped form). For the agent tests: the 32 sampled v3 runs of
# Blueprint/eval/test_lists/montreal-v1/unpack_v3.txt (paths under dataset/). About 1 TB.
# One node: all runs at once, pigz with THREADS each (32 x 6 = 192 cores). Resumable: pigz -d removes a .gz
# only after its plain file is complete, so a re-run finds only what is left.
#
#   sbatch transfer/unpack_runs.sbatch [list]
set -uo pipefail
S=/scratch/yuvraj17/stratatrace
LIST=${1:-$S/repo/Blueprint/eval/test_lists/montreal-v1/unpack_v3.txt}
THREADS=${THREADS:-6}
UNZ="pigz -d -p $THREADS"; command -v pigz >/dev/null 2>&1 || UNZ="gzip -d"
export S UNZ
echo "node $(hostname) start $(date -u +%H:%M:%S)  runs $(grep -c . $LIST)  unzip: $UNZ"
one() {
  local k=$S/dataset/$1/kernel
  [ -d $k ] || { echo "NO KERNEL DIR $1"; return; }
  local n; n=$(find $k -name '*.gz' -type f | wc -l)
  [ "$n" = 0 ] && { echo "already plain $(basename $1)"; return; }
  find $k -name '*.gz' -type f -print0 | xargs -0 -r -n 1 $UNZ
  echo "done $(basename $1) ($n files) $(date -u +%H:%M:%S)"
}
export -f one
grep -v '^[[:space:]]*$' $LIST | xargs -P 64 -I{} bash -c 'one "{}"'
left=0; while read -r p; do [ -n "$p" ] && left=$((left + $(find $S/dataset/$p/kernel -name '*.gz' -type f | wc -l))); done < $LIST
echo "gz left in the listed kernel traces: $left"
echo "UNPACK DONE $(date -u +%H:%M:%S)"
