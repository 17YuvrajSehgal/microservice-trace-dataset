#!/bin/bash
# Ticket mining on Nibi: one job starts the Qwen3.8-27B vLLM server on its own node, runs
# mine_tickets.py against localhost, then stops. The GPU is never held idle: the job ends when
# the tickets are done. Resumable: submit the same script again and it continues.
#
# NDA: the ticket file and everything under $W stay on Nibi /scratch (directory mode 700).
# Only out_v2/records_shareable.jsonl and summary_shareable.json may be copied out, after the
# owner has read them.
#
# Before the first submit (login node):
#   mkdir -p -m 700 /scratch/yuvraj17/ticket-mining/logs
#   put combined.json, mine_tickets.py and this file in /scratch/yuvraj17/ticket-mining/
#   sed -i 's/\r$//' /scratch/yuvraj17/ticket-mining/*.sbatch /scratch/yuvraj17/ticket-mining/*.py
#   sbatch --test-only run_on_nibi.sbatch
#
#SBATCH --account=def-naser2_gpu
#SBATCH --nodes=1
#SBATCH --gpus-per-node=h100:1
#SBATCH --cpus-per-task=12
#SBATCH --mem=120G
#SBATCH --time=03:00:00
#SBATCH --job-name=ticket-mine
#SBATCH --output=/scratch/yuvraj17/ticket-mining/logs/%x-%j.out
set -uo pipefail
W=${W:-/scratch/yuvraj17/ticket-mining}
export BASE=/scratch/yuvraj17/c7-llm
export MODEL_DIR=$BASE/models/Qwen3.8-27B NAME=qwen3.8-27b TP=1 MAXLEN=131072 MAXSEQS=32 PORT=8000
# same server arguments as submit-qwen.sh (the configuration that was verified on 03-11-2026)
export EXTRA_ARGS="--enable-auto-tool-choice --tool-call-parser qwen3_xml --reasoning-parser qwen3 --enable-prefix-caching"

echo "node $(hostname), job $SLURM_JOB_ID, start $(date -Is)"
# no ticket file -> stop before the model is loaded, so nothing is charged for an empty run
[ -s $W/combined.json ] || { echo "$W/combined.json is missing or empty: copy it, then submit again"; exit 2; }
bash $BASE/serve-llm.sbatch &          # its log: $BASE/logs/serve-$SLURM_JOB_ID.out
SERVE=$!
up=0
for i in $(seq 1 160); do              # up to 40 min for the model to load
  if curl -s -m 2 "http://localhost:$PORT/v1/models" | grep -q "$NAME"; then up=1; echo "server up after about $((i*15)) s"; break; fi
  kill -0 $SERVE 2>/dev/null || { echo "the server script ended early; see $BASE/logs/serve-$SLURM_JOB_ID.out"; exit 1; }
  sleep 15
done
[ $up = 1 ] || { echo "server not up after 40 min"; pkill -u $USER -f vllm-venv/bin/vllm; exit 1; }

python3 $W/mine_tickets.py $W/combined.json --out $W/out_v2 \
  --base-url http://localhost:$PORT/v1 --model $NAME \
  --max-chars 120000 --max-tokens 8000 --timeout 900 --workers 16 --sample-dropped 300
rc=$?
echo "miner ended with code $rc at $(date -Is); time left in the job: $(squeue -h -j $SLURM_JOB_ID -o %L)"
pkill -u $USER -f vllm-venv/bin/vllm
exit $rc
