# slow_reader - 200 outside clients ask for a 1 MB answer each and read it 256 bytes a second through a small
# receive window: they advertise a window of zero and the service cannot send. The program itself is
# unchanged (faults/workloads/slow_reader.py is the fault).
# Program: the shared svc (v4/programs/svc/README.md).
CAND="D3 (slow reader; v3 slow_reader)"
MECH="200 slow readers on the service's port, each reading 256 bytes/s of a 1 MB answer"
REMEDIATION="close slow connections (a write timeout); limit connections per client"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
KPI=open_conns; KPI_DIR=up; KPI_FACTOR=10
SR=/dev/shm/v4_slowreader.pid
inject_fault() {
    setsid python3 "$V4/../microservice-lttng-data-collection-scripts/faults/workloads/slow_reader.py" 127.0.0.1 9100 /big 200 1.0 256 > "$2/logs/slow_reader.log" 2>&1 &
    echo $! > "$SR"
}
cleanup_fault() { [[ -f "$SR" ]] && kill -TERM -- "-$(cat "$SR")" 2>/dev/null; pkill -f "slow_reader.py 127.0.0.1 9100" 2>/dev/null; rm -f "$SR"; return 0; }
