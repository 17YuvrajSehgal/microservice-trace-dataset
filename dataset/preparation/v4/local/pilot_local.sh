#!/bin/bash
# pilot_local.sh - runs INSIDE the local VM: pilot one problem (fault + healthy twin) in the given languages, into
# ~/local_pilot (never the dataset archive), and print verdict, values, profile and loss per run.
#   bash pilot_local.sh <problem> [lang ...]      (default lang: c)
set -uo pipefail
P=$1; shift; LANGS_=${*:-c}
cd ~/microservice-trace-dataset && git pull -q --ff-only origin master && git log --oneline -1 | cut -c1-60
V4=~/microservice-trace-dataset/dataset/preparation/v4
bash $V4/lib/setup_vm.sh > /dev/null 2>&1 || echo "setup_vm reported a problem"
# build the PROGRAM the recipe runs (e.g. the shared svc), not only the problem's own folder (fixed 12-12-2026: J6's
# first pilot ran an old svc because only problems/inotify_limit was "built")
PROG=$(sed -n 's/^PROGRAM=//p' $V4/problems/$P/problem.sh); PROG=${PROG:-$P}
bash $V4/lib/build_all.sh "$PROG" "$P" 2>&1 | grep -v "^built" | grep -iv "warning\|pread\|\^~" | tail -3
echo "built: $PROG ($(ls $V4/build/$PROG 2> /dev/null | tr '
' ' '))"
export V4_ARCHIVE=~/local_pilot V4_MANIFEST=~/local_pilot/manifest.csv; mkdir -p ~/local_pilot
for l in $LANGS_; do for mode in fault healthy; do
  R=~/local_pilot/v4_$P/v4_${P}_${l}_${mode}_r1
  # never delete a local run (owner, 12-12-2026): an earlier run of the same name moves aside with its time
  [[ -d "$R" ]] && mv "$R" "${R}_$(date -u -r "$R" +%Y%m%dT%H%M%S)"
  bash $V4/lib/collect_v4.sh "$P" "$l" "$mode" 1 > ~/local_pilot/log_${P}_${l}_${mode}.txt 2>&1
  v=$(python3 -c "import json; d=json.load(open('$R/verification.json')); print(d['verdict'], d.get('kpi'), d.get('before_median'), '->', d.get('during_median'))" 2>&1 | tail -1)
  prof=$(grep -E '^RESULT' "$R/meta/check_profile.txt" 2> /dev/null | head -1)
  echo "=== $(date -u +%H:%M) $P/$l $mode: $v | $prof | $(tail -1 ~/local_pilot/log_${P}_${l}_${mode}.txt | grep -o 'event_loss=[a-z0-9]*')"
done; done
echo "=== PILOT DONE"
