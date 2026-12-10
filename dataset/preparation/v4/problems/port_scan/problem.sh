# port_scan - a scanner on the host tries every TCP port of 127.0.0.1, 1,000 a second, and closes each
# connection. Almost all are refused (the kernel answers with a reset). The program is unchanged
# (faults/workloads/port_scan.py is the fault).
# Program: the shared svc (v4/programs/svc/README.md).
CAND="G1 (port scan; v3 port_scan)"
MECH="1,000 connect attempts a second over all ports of 127.0.0.1"
REMEDIATION="find and stop the scanning process"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
KPI=m:rsts_per_s; KPI_DIR=up; KPI_FACTOR=10
PS=/dev/shm/v4_portscan.pid
inject_fault() {
    setsid python3 "$V4/../microservice-lttng-data-collection-scripts/faults/workloads/port_scan.py" 127.0.0.1 1 65535 1000 > "$2/logs/port_scan.log" 2>&1 &
    echo $! > "$PS"
}
cleanup_fault() { [[ -f "$PS" ]] && kill -TERM -- "-$(cat "$PS")" 2>/dev/null; pkill -f "port_scan.py 127.0.0.1" 2>/dev/null; rm -f "$PS"; return 0; }
