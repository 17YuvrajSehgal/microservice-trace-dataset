# ptrace_attached - a tracer attached to a live program makes it many times slower (J8, from a web search: Brendan
# Gregg "strace wow much syscall", up to 100x; fault_catalog amendment 2026-12-12, plan task T0.8).
# Program: the shared svc, unchanged. With the fault on, `strace -f` attaches to every thread of the program for the
# fault window and writes nothing (-o /dev/null): each system call now stops the thread twice (entry and exit) and
# wakes the strace process, which reads the registers and lets it go on. At cleanup strace is ended; it detaches.
# Not audit_overhead (the kernel adds cost to each call, nothing stops): here every call STOPS the thread, and another
# process runs in between. Not cpu_starvation: the thread is not waiting for a CPU, it is waiting for its tracer.
CAND="J8 (tracer attached through ptrace, from a web search, v4 controlled tier)"
MECH="svc as it is; with the fault strace -f is attached to the program (output to /dev/null), so each system call stops the thread at entry and exit"
REMEDIATION="find the tracer (the process that owns the ptrace stops) and detach it; trace with eBPF or perf instead of ptrace in production"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
# first guess, before any pilot: p99 at least 3 times higher
KPI=p99_ms; KPI_DIR=up; KPI_FACTOR=3
TRACER=/dev/shm/v4_strace.pid
setup_run() { command -v strace > /dev/null || { echo "[v4] no strace: apt install strace"; exit 1; }; rm -f $TRACER; }
inject_fault() {
    # root, because Ubuntu's ptrace_scope 1 lets a user trace only its own children
    sudo setsid strace -f -qq -o /dev/null -p "$1" > /dev/null 2>&1 &
    sleep 1; pgrep -n -f "strace -f -qq -o /dev/null -p $1" > $TRACER
    echo "[v4] strace pid $(cat $TRACER) attached to $1; traced threads: $(grep -l 'TracerPid:[[:space:]]*[1-9]' /proc/$1/task/*/status 2> /dev/null | wc -l) of $(ls /proc/$1/task | wc -l)"
}
stop_tracer() { [[ -s $TRACER ]] && sudo kill "$(cat $TRACER)" 2> /dev/null; sleep 1; sudo pkill -f "strace -f -qq -o /dev/null" 2> /dev/null; rm -f $TRACER; return 0; }
cleanup_fault() { stop_tracer; }
teardown_run() { stop_tracer; }
fault_state() { echo "tracer: $([[ -s $TRACER ]] && echo "pid $(cat $TRACER)" || echo none); threads with a tracer: $(grep -l 'TracerPid:[[:space:]]*[1-9]' /proc/$1/task/*/status 2> /dev/null | wc -l) of $(ls /proc/$1/task 2> /dev/null | wc -l)"; }
