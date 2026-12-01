#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=ctfindex-all
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=03:00:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/ctfindex-all-%j.out
# The agent's kernel count index (<run_id>.tsv.gz + .lines.gz) for EVERY catalog run that has none yet
# (01-12-2026: 84 of 895 had one). Same builder and flags as the existing indexes (--with-lines).
# One whole node: one single-threaded babeltrace decode per run, PAR plain runs + PAR_GZ v3 runs at once.
# v3 kernel channels are gzipped: each is unpacked to a temporary copy (25-35 GB) named after the run,
# so the index gets the run's id, and deleted right after.
# Resumable: the builder skips a run whose index exists, and writes to .partial until it is complete.
#
#   sbatch transfer/build_indexes_all.sbatch
set -u
S=/scratch/yuvraj17/stratatrace
REPO=$S/repo; OUT=$S/dataset/index; W=$S/work/index_all
PAR=${PAR:-150}; PAR_GZ=${PAR_GZ:-32}
PY=$HOME/q2venv/bin/python; B=$REPO/Blueprint/eval/build_ctf_index.py
mkdir -p $OUT $W/k
export S OUT W PY B
echo "node $(hostname) start $(date -u +%H:%M:%S)  $("$S/tools/bt21.sh" --version | head -1)"   # the builder calls bt21.sh itself
# bt21.sh must be babeltrace 2.1.2: 2.0.4 cannot read these traces, and the wrapper falls back silently
"$S/tools/bt21.sh" --version | head -1 | grep -q "2\.1\.2" || { echo "bt21.sh is not 2.1.2 - stop"; exit 1; }

$PY - "$REPO/dataset/catalog/runs.csv" "$OUT" "$W" <<'PY'
import csv, os, sys
rows = list(csv.DictReader(open(sys.argv[1])))
out, w = sys.argv[2], sys.argv[3]
root = "/scratch/yuvraj17/stratatrace/dataset/"
todo = [r for r in rows if not os.path.exists(os.path.join(out, r["run_id"] + ".tsv.gz"))]
with open(w + "/todo_plain.txt", "w") as p, open(w + "/todo_gz.txt", "w") as g:
    for r in todo:
        (g if r["campaign"].startswith("v3") else p).write(f'{r["run_id"]} {root}{r["path"]}\n')
print(f"to build: {len(todo)} of {len(rows)}")
PY
one() {
  set -- $1; local id=$1 R=$2 src=$2
  [ -f $OUT/$id.tsv.gz ] && return
  if ls $R/kernel/kernel/*.gz >/dev/null 2>&1; then
    src=$W/k/$id; rm -rf $src; mkdir -p $src
    cp -a $R/kernel $src/ && find $src/kernel -name '*.gz' | xargs -r -P 4 -n 1 gzip -d
  fi
  $PY -u $B $src --out-root $OUT --with-lines > $W/$id.log 2>&1 || echo "FAILED $id ($(tail -1 $W/$id.log))"
  [ "$src" != "$R" ] && rm -rf $src
  echo "done $id $(date -u +%H:%M:%S)"
}
export -f one
echo "plain $(wc -l < $W/todo_plain.txt) (par $PAR)   v3 $(wc -l < $W/todo_gz.txt) (par $PAR_GZ)"
( xargs -P $PAR_GZ -a $W/todo_gz.txt -I{} bash -c 'one "{}"'; echo "v3 part done $(date -u +%H:%M:%S)" ) &
xargs -P $PAR -a $W/todo_plain.txt -I{} bash -c 'one "{}"'
echo "plain part done $(date -u +%H:%M:%S)"
wait
echo "indexes now: $(ls $OUT/*.tsv.gz | wc -l) of $(($(wc -l < $REPO/dataset/catalog/runs.csv) - 1))   failed: $(grep -l FAILED $W/*.log 2>/dev/null | wc -l)"
rm -rf $W/k
echo "INDEX DONE $(date -u +%H:%M:%S)"
