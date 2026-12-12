# cold_start - a service that restarts starts cold: its code and libraries are read from disk again, the runtime starts
# from nothing, and the first requests are slow (B6; fault_catalog amendment 2026-12-12, plan task T0.8).
# DESIGN AS BUILT (the registered design used the crash_loop supervisor, which serves no requests): the shared svc
# (C, Go, Python) replaces itself with a fresh copy every 15 s while the word reexec is on (exec, same pid), and the
# recipe drops the page cache every 5 s during the fault, so each new copy reads its binary and libraries from disk.
# Signal: an exec of the program, a burst of major page faults and file reads, runtime start-up threads busy, the
# first requests after each start slow.
# Not crash_loop (the worker fails at once and is restarted by a supervisor, no requests): here a serving program
# restarts on purpose and pays the cold start.
CAND="B6 (cold start, v4 controlled tier)"
MECH="svc re-executes itself every 15 s with the fault, and the page cache is dropped every 5 s, so each start is cold"
REMEDIATION="keep services warm (pre-start, readiness gates before traffic), avoid needless restarts, keep binaries and libraries in memory"
# Java and Node skipped: no exec of themselves (owner rule 12-12-2026)
LANGS="c go python"
SHORT=svc
PROGRAM=svc
FAULT_MODE=reexec
DROPPER=/dev/shm/v4_dropper.pid
# the mechanism, read from outside: the program's major page faults per second (its code read from disk again), p90
KPI=m:majflt_per_s; KPI_DIR=up; KPI_FACTOR=10; KPI_STAT=p90
inject_fault() {
    setsid bash -c 'while :; do sync; echo 3 | sudo tee /proc/sys/vm/drop_caches > /dev/null; sleep 5; done' > /dev/null 2>&1 &
    echo $! > $DROPPER
    echo reexec > "$V4_FLAG"
    echo "[v4] reexec every 15 s; page cache dropped every 5 s (dropper pid $(cat $DROPPER))"
}
stop_dropper() { [[ -s $DROPPER ]] && { kill -- -"$(cat $DROPPER)" 2> /dev/null; kill "$(cat $DROPPER)" 2> /dev/null; }; rm -f $DROPPER; return 0; }
cleanup_fault() { rm -f "$V4_FLAG"; stop_dropper; }
teardown_run() { stop_dropper; }
fault_state() { echo "program started at $(ps -o lstart= -p $1 2> /dev/null); its exe: $(readlink /proc/$1/exe 2> /dev/null); major faults so far: $(awk '{print $12}' /proc/$1/stat 2> /dev/null)"; }
