#!/bin/bash
# One agent cell on the OpenAI API (gpt-6-luna), for the Montreal agent tests (02-12-2026). Runs on the Trillium
# LOGIN node: compute nodes have no internet. Same settings as the November cells (bp_eval/openai/one_cell.sh):
# the key from ~/.rca_openai.env (never printed), OpenAI directly, 20 worker steps, 150k tokens per thread.
# Kernel trace + the list's blueprint (empty = no blueprint, the control arm). No logs, no code.
#
#   run_cell_openai.sh <list.csv> <run_id> <out_root>
#   -> <out_root>/<test>/<run_id>/{result.json, t.json, log}
#
# Only runs of OUR catalog (dataset/runs or dataset/reference) can reach the API. Partner traces are under NDA.
set -u
list=$1 rid=$2 outroot=$3
S=/scratch/yuvraj17/stratatrace
row=$(grep -m1 ",$rid," "$list") || { echo "no $rid in $list" >&2; exit 2; }
IFS=, read -r test _rid path problem env mode bp _unpack <<< "$row"
run=$S/dataset/$path
case "$run" in *bservability*|*[Cc]iena*|*partner*) echo "REFUSED: NDA path $run" >&2; exit 3;; esac
case "$run" in $S/dataset/runs/*|$S/dataset/reference/*) ;; *) echo "REFUSED: not a catalog run: $run" >&2; exit 3;; esac
[ -d "$run" ] || { echo "no run folder $run" >&2; exit 2; }
out=$outroot/$test/$rid
[ -f "$out/result.json" ] && { echo "done already: $out"; exit 0; }
mkdir -p "$out"
cd $S/repo
set -a; . ~/.rca_openai.env; set +a          # the key only; the repo .env is set up for the local Qwen
export OPENAI_BASE_URL=https://api.openai.com/v1
export RCA_PROVIDER=openai RCA_MODEL=${RCA_MODEL_OVERRIDE:-gpt-6-luna}
export RCA_REASONING_EFFORT=none RCA_SEND_TEMPERATURE=0   # as the November cells ran (config.py's defaults)
export ABL_WORKER_STEPS=20 ABL_THREAD_BUDGET=150000 ABL_LOGS=0
export BT2=$S/tools/bt21.sh CTF_INDEX_ROOT=$S/dataset/index
export PATH=$S/tools/local-bt21/bin:$PATH LD_LIBRARY_PATH=$S/tools/local-bt21/lib:${LD_LIBRARY_PATH:-}
[ "$mode" = normal ] && problem=normal
bpmd=""; [ -n "$bp" ] && bpmd=$S/repo/Blueprint/latency/$bp/BLUEPRINT.md
cd "$out"                                   # bp_work/ (the blueprint slices) lands next to the result
echo "start $(date +%T) run=$rid problem=$problem mode=$mode blueprint=${bp:-none} model=$RCA_MODEL" > log
$HOME/agentv2venv/bin/python $S/repo/Blueprint/eval/eval_one.py --run-dir "$run" ${bpmd:+--blueprint "$bpmd"} \
  --problem "$problem" --index-root "$CTF_INDEX_ROOT" --out "$out" --transcript "$out/t.json" >> log 2>&1
echo "exit=$? $(date +%T)" >> log
rm -rf "$out/bp_work"                       # slices are large; the transcript keeps what the model saw
