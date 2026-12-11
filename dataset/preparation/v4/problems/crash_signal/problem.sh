# crash_signal - a worker crashes on a fault signal again and again (I6, from the partner's tickets: 15 records,
# segmentation faults, bus errors and aborts in tools and services; fault_catalog amendment 2026-12-11).
# Program: the crash_loop supervisor and worker. With the fault on (the word `abort` in the flag file), each worker
# runs normally for 2 s and then dies on a signal: C touches a bad address (SIGSEGV); Python, Node and Go abort
# (SIGABRT); the Java worker makes the JVM itself crash. The supervisor starts a new worker 100 ms later.
# Not crash_loop (the worker ends itself with exit code 1), not signal_kill (another process sends the signal):
# here the signal comes from the worker's own fault.
CAND="I6 (crash on a fault signal, from the partner's tickets, v4 controlled tier)"
MECH="a supervisor restarts its worker 100 ms after each exit; with the fault each worker dies on SIGSEGV or SIGABRT 2 s after it starts"
REMEDIATION="read the signal and the faulting thread from the trace, keep a core dump or the runtime's crash report, and fix the memory error or the failed assertion"
LANGS="c go java python node"
SHORT=crashloop
PROGRAM=crash_loop
FAULT_MODE=abort
# a restart about every 2.1 s: most seconds count 0, so the 90th percentile of the per-second count is compared
KPI=restarts; KPI_DIR=up; KPI_FACTOR=10; KPI_STAT=p90
ULIMIT_C=0                                                            # no core files
export JAVA_OPTS="-XX:ErrorFile=/dev/null -XX:-CreateCoredumpOnCrash"  # no hs_err file per crash
SAVED=/dev/shm/v4_core_pattern_saved
setup_run() {
    # the default core pattern pipes every crash to a helper program (apport), which would be one more process per
    # crash in the trace and is not part of the fault; a plain file name with a core limit of 0 writes nothing
    [[ -s $SAVED ]] || cat /proc/sys/kernel/core_pattern > $SAVED
    sudo sysctl -q -w kernel.core_pattern=core
    echo "[v4] core_pattern: $(cat /proc/sys/kernel/core_pattern) (was: $(cat $SAVED))"
}
teardown_run() { [[ -s $SAVED ]] && sudo sysctl -q -w kernel.core_pattern="$(cat $SAVED)" && rm -f $SAVED; return 0; }
fault_state() { echo "core_pattern: $(cat /proc/sys/kernel/core_pattern); worker pids: $(pgrep -P "$1" | tr '\n' ' ')"; }
