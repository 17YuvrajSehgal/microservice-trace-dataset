# stuck_call - a thread stuck for ever in one system call on a local object (I1, from the partner's tickets:
# 9 records: a tool that reads a named pipe nobody writes, a pager waiting for a key, a parent waiting for a child
# that never exits; fault_catalog amendment 2026-12-11).
# Program: the shared svc. With the fault on, each of the 4 client workers makes one blocking call before its next
# request and stays in it for the whole fault window. Setting `fifo` (this folder): it opens the named pipe
# /dev/shm/v4_fifo for reading, and no writer ever opens it. Setting `child` (folder stuck_call_child): it starts
# `sleep 1000000` and waits for it. No CPU is used, no lock is held, no network is involved: requests just stop.
# At the end of the window the collector releases the workers (opens the pipe for writing / ends the children).
# Not dependency_outage (the thread waits on a network peer), not deadlock (a futex, two holders).
STUCK_KIND="${STUCK_KIND:-fifo}"
CAND="I1 (stuck in one system call, setting $STUCK_KIND, from the partner's tickets, v4 controlled tier)"
MECH="with the fault each client worker makes one blocking call and stays in it: setting fifo = open of a named pipe that has no writer; setting child = wait for a child that sleeps for ever (this run: $STUCK_KIND)"
REMEDIATION="find the call and the object from the trace; give the call a timeout, or make sure the other side exists (a writer for the pipe, an exit for the child)"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
export V4_STUCK="$STUCK_KIND" V4_FIFO=/dev/shm/v4_fifo
# Node: Ubuntu's nodejs uses the system libuv 1.48, which opens files through io_uring, and an io_uring open of a FIFO
# with no writer returns at once (measured on the VM 12-12-2026: 2 ms; with io_uring off it waits). Off for this
# family only, in fault and healthy runs alike. The other languages ignore the variable.
export UV_USE_IO_URING=0
FAULT_MODE=stuck_call
KPI=reqs; KPI_DIR=down; KPI_FACTOR=10
setup_run() { rm -f $V4_FIFO; mkfifo $V4_FIFO; pkill -f "sleep 1000000" 2> /dev/null; return 0; }
release() {
    # opening the pipe for writing lets every blocked reader go; with no reader waiting the open itself would block
    timeout 2 bash -c ": > $V4_FIFO" 2> /dev/null
    pkill -f "sleep 1000000" 2> /dev/null
    return 0
}
cleanup_fault() { rm -f "$V4_FLAG"; sleep 0.3; release; }
teardown_run() { release; rm -f $V4_FIFO; return 0; }
fault_state() {
    echo "kind: $STUCK_KIND; children 'sleep 1000000': $(pgrep -fc 'sleep 1000000')"
    echo "program threads by state: $(for t in /proc/$1/task/*; do awk '{print $3}' "$t/stat" 2> /dev/null; done | sort | uniq -c | tr '\n' ' ')"
}
