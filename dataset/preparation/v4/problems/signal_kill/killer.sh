#!/bin/bash
# killer.sh <supervisor pid> - the outside sender of signal_kill: once a second, SIGKILL to the supervisor's child
# that runs as a worker (V4_ROLE=worker in its start environment). It stands for a cleanup job or a watchdog that
# kills a process it should not. In the trace the sender of each signal is this script's bash.
sup="$1"
while :; do
    for p in $(pgrep -P "$sup"); do
        if tr '\0' '\n' < "/proc/$p/environ" 2> /dev/null | grep -qx 'V4_ROLE=worker'; then kill -KILL "$p" 2> /dev/null; fi
    done
    sleep 1
done
