#!/bin/bash
# add_v4_batch.sh - add one pulled v4 batch to dataset/runs on Trillium (since the 30-11 re-organisation).
#   bash add_v4_batch.sh <campaign> <provenance archive> <family archive>...
#   e.g. bash add_v4_batch.sh v4-batch3 $A/v4_provenance_batch3.tar.gz $A/v4_slow_device.tar.gz ...
# Order matters: checksums are checked and catalog rows (sizes) measured BEFORE the kernel channels are
# un-gzipped, as for batches 1-2; then the runs move to runs/<category>/<problem>/controlled/<run_id>/.
# Writes <campaign>_rows.csv (runs.csv columns, with path) next to the staging folder; append it to the
# git catalog by hand (dataset/catalog/runs.csv is the authoritative copy). Refuses to overwrite a run.
set -uo pipefail
CAMP=$1; PROV=$2; shift 2
DS=/scratch/yuvraj17/stratatrace/dataset; REPO=/scratch/yuvraj17/stratatrace/repo
ST=$DS/_staging/$CAMP; TREE=$ST/stratatrace-v4/controlled
nice() { command nice -n 19 ionice -c3 "$@"; }
if [[ "${RESUME:-}" == 1 && -d $TREE ]]; then
  # RESUME=1: continue on an existing staging folder (e.g. after fixing a checksum list there), no re-extract
  echo "== resume on $ST $(date -u +%H:%M)"
else
  [[ -e $ST ]] && { echo "staging $ST exists: remove it first, or RESUME=1"; exit 1; }
  mkdir -p $TREE $DS/provenance/$CAMP
  echo "== extract $(date -u +%H:%M)"
  for a in "$@"; do nice tar -xzf "$a" -C $TREE & done; wait
  nice tar -xzf "$PROV" -C $DS/provenance/$CAMP --strip-components=1
fi
echo "runs staged: $(ls -d $TREE/v4_*/v4_*_r[0-9] | wc -l); provenance: $(ls $DS/provenance/$CAMP | tr '\n' ' ')"

echo "== checksums $(date -u +%H:%M)"
bad=0
for R in $TREE/v4_*/v4_*_r[0-9]; do
  sed -i '/SHA256SUMS/d' $R/SHA256SUMS      # a list never checks itself (the batch-2 .tmp line)
  (cd $R && nice sha256sum -c --quiet SHA256SUMS > /dev/null 2>&1) || { echo "CHECKSUM FAIL $(basename $R)"; bad=$((bad+1)); }
done
echo "checksum failures: $bad"; [[ $bad -eq 0 ]] || { echo "stopping: fix the failures first"; exit 1; }

echo "== catalog rows $(date -u +%H:%M)"
python3 $REPO/dataset/build_catalog.py $ST $REPO/dataset/catalog/problems.csv $ST/rows_nopath.csv || exit 1

echo "== unpack kernel channels $(date -u +%H:%M)"
find $TREE -path '*/kernel/*' -name 'channel*.gz' -print0 | nice xargs -0 -P 16 -n 20 gzip -d
echo "gz left: $(find $TREE -path '*/kernel/*' -name '*.gz' | wc -l)"

echo "== move $(date -u +%H:%M)"
python3 - "$DS" "$ST" "$REPO/dataset/catalog/runs.csv" "$DS/_staging/${CAMP}_rows.csv" <<'PY'
import csv, os, sys
ds, st, catalog, out = sys.argv[1:]
cols = next(csv.reader(open(catalog)))
rows = list(csv.DictReader(open(os.path.join(st, "rows_nopath.csv"))))
known = {r["run_id"] for r in csv.DictReader(open(catalog))}
for r in rows:
    assert r["run_id"] not in known, f"already in the catalog: {r['run_id']}"
    r["path"] = f"runs/{r['category']}/{r['problem']}/controlled/{r['run_id']}"
    src, dst = os.path.join(ds, "_staging", os.path.basename(st), r["old_path"]), os.path.join(ds, r["path"])
    assert not os.path.exists(dst), f"exists: {dst}"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.rename(src, dst)
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n"); w.writerows(rows)
print(f"moved {len(rows)} runs; rows in {out}")
PY
left=$(find $TREE -mindepth 2 -maxdepth 2 -type d | wc -l)
echo "left in staging: $left dirs"; [[ $left -eq 0 ]] && rm -rf $ST
echo "DONE $(date -u +%H:%M)"
