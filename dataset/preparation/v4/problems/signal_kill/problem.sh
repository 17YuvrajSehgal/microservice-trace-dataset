# signal_kill - a process is killed by a signal that ANOTHER process sends (I4, from the partner's tickets:
# 8 records, in none of which the engineers found the sender; fault_catalog amendment 2026-12-11).
# Program: the crash_loop supervisor and its worker, with crash_loop's own fault OFF: the worker runs for good and
# the supervisor restarts it 100 ms after it exits. With the fault on, an outside script sends SIGKILL to the
# worker once a second. The worker never exits by itself and nothing is wrong inside it.
# Not crash_loop (the worker exits by itself with code 1), not an OOM kill (the kernel is the sender, with oom
# events): here signal_generate names another process as the sender.
CAND="I4 (killed by a signal from another process, from the partner's tickets, v4 controlled tier)"
MECH="a supervisor restarts its worker 100 ms after each exit; with the fault an outside script sends SIGKILL to the worker once a second"
REMEDIATION="find the sender in the kernel trace (signal_generate) and fix or stop it: a cleanup job, a watchdog, a timeout wrapper"
LANGS="c go java python node"
SHORT=crashloop
PROGRAM=crash_loop
KPI=restarts; KPI_DIR=up; KPI_FACTOR=10
KILLER=/dev/shm/v4_killer.pid
inject_fault() {
    # the sender is this loop's `pkill`; -P = children of the supervisor (the worker), never the supervisor itself
    setsid bash -c "exec -a v4_cleanup_job bash -c 'while :; do pkill -KILL -P $1; sleep 1; done'" > /dev/null 2>&1 &
    echo $! > $KILLER; sleep 2
    echo "[v4] killer loop pid $(cat $KILLER): SIGKILL to the children of $1 every second; worker now: $(pgrep -P "$1" | tr '\n' ' ')"
}
stop_killer() { [[ -s $KILLER ]] && { kill -- -"$(cat $KILLER)" 2> /dev/null; kill "$(cat $KILLER)" 2> /dev/null; }; rm -f $KILLER; return 0; }
cleanup_fault() { stop_killer; }
teardown_run() { stop_killer; }
fault_state() { echo "killer: $([[ -s $KILLER ]] && echo "on, pid $(cat $KILLER)" || echo off); worker pids: $(pgrep -P "$1" | tr '\n' ' ')"; }
