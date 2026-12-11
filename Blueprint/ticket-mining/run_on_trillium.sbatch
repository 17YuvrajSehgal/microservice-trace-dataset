#!/bin/bash
# Ticket mining on Trillium (GPU side): one job starts the Qwen3.8-27B vLLM server on its own node,
# runs mine_tickets.py against localhost, then stops. The GPU is never held idle. Resumable:
# submit the same script again and it continues.
#
# NDA: the ticket file and everything under $W stay on Trillium /scratch (directory mode 700).
# Only out_v2/records_shareable.jsonl and summary_shareable.json may be copied out, after the
# owner has read them.
#
# Lane: debug = 1 hour per job, one job at a time, starts within minutes (compute waited about 6 h on
# 10-12-2026). Submit again after each job until the miner reports nothing left.
#   sbatch --export=ALL,SUM=<md5 of combined.json> run_on_trillium.sbatch
# Options: WORKERS=48 (tickets at the same time), MINER_ARGS="--no-reasoning" (thinking off; measured
# 10-12-2026 on one invented ticket: 744 answer tokens instead of 4,408, same facts in the record).
# Measured with thinking on and 16 workers: about 10 s per ticket, 650 tokens/s, cache half used.
#
# Trillium rules: account def-naser2, --nodes=1 --gpus-per-node=1, NO --mem, output under /scratch,
# submit from trig-login01. GPU nodes do not mount /home.
#
#SBATCH --account=def-naser2
#SBATCH --partition=debug
#SBATCH --nodes=1
#SBATCH --gpus-per-node=1
#SBATCH --cpus-per-task=24
#SBATCH --time=01:00:00
#SBATCH --job-name=ticket-mine
#SBATCH --output=/scratch/yuvraj17/ticket-mining/logs/%x-%j.out
set -uo pipefail
S=/scratch/yuvraj17
W=${W:-$S/ticket-mining}
export MODEL_DIR=$S/models/Qwen3.8-27B NAME=qwen3.8-27b TP=1 MAXLEN=131072 MAXSEQS=64
# same server arguments as c7-llm/submit-final.sh (the configuration that served earlier runs)
export EXTRA_ARGS="--enable-auto-tool-choice --tool-call-parser qwen3_xml --reasoning-parser qwen3 --enable-prefix-caching"
unset EVAL_PROMPTS
PORT=8000

echo "node $(hostname), job $SLURM_JOB_ID, start $(date -Is)"
# no ticket file -> stop before the model is loaded, so nothing is charged for an empty run
[ -s $W/combined.json ] || { echo "$W/combined.json is missing or empty: copy it, then submit again"; exit 2; }
# a half-copied file must not be mined: compare with the checksum given at submit time
if [ -n "${SUM:-}" ]; then
  [ "$(md5sum $W/combined.json | cut -d" " -f1)" = "$SUM" ] || { echo "combined.json does not match the expected checksum (copy not finished?)"; exit 3; }
fi

bash $S/c7-llm/serve-llm.sbatch > $W/logs/serve-$SLURM_JOB_ID.out 2>&1 &   # vLLM log: c7-llm/logs/vllm-<job>.log
SERVE=$!
up=0
for i in $(seq 1 160); do              # up to 40 min for the model to load
  if curl -s -m 2 "http://localhost:$PORT/v1/models" | grep -q "$NAME"; then up=1; echo "server up after about $((i*15)) s"; break; fi
  kill -0 $SERVE 2>/dev/null || { echo "the server script ended early; see $W/logs/serve-$SLURM_JOB_ID.out"; exit 1; }
  sleep 15
done
[ $up = 1 ] || { echo "server not up after 40 min"; pkill -u $USER -f vllm-venv/bin/vllm; exit 1; }

module load python/3.12.4
python3 $W/mine_tickets.py $W/combined.json --out $W/out_v2 \
  --base-url http://localhost:$PORT/v1 --model $NAME \
  --max-chars 250000 --max-tokens 8000 --timeout 1200 --workers ${WORKERS:-48} --sample-dropped 300 ${MINER_ARGS:-}
rc=$?
# second step: ask the model to fix the records the leak check blocked (names, versions, paths, copied text)
python3 $W/mine_tickets.py $W/combined.json --out $W/out_v2 --base-url http://localhost:$PORT/v1 --model $NAME --max-chars 250000 --max-tokens 8000 --timeout 1200 --workers ${WORKERS:-48} --repair
echo "repair step ended with code $?"
echo "miner ended with code $rc at $(date -Is); time left in the job: $(squeue -h -j $SLURM_JOB_ID -o %L)"
pkill -u $USER -f vllm-venv/bin/vllm
exit $rc
