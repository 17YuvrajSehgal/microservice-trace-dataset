#!/bin/bash
# job.sh - one job (orphan_procs): a parent with 2 busy children; it waits for them
D="$(cd "$(dirname "$0")" && pwd)"
for i in 1 2; do bash "$D/child.sh" & done
wait
