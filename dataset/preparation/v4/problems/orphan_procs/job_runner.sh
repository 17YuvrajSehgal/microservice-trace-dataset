#!/bin/bash
# job_runner.sh <mode-file> - starts a job every 10 s and ends it after 5 s (orphan_procs).
# No mode file: the whole process group of the job is killed. Mode file present (the fault): only the
# parent is killed, as a timeout wrapper that knows one pid does, so the children are left behind.
D="$(cd "$(dirname "$0")" && pwd)"; MODEF="$1"
while :; do
    setsid bash "$D/job.sh" &
    job=$!; sleep 5
    if [[ -f "$MODEF" ]]; then kill -KILL "$job" 2> /dev/null; else kill -KILL -- "-$job" 2> /dev/null; fi
    sleep 5
done
