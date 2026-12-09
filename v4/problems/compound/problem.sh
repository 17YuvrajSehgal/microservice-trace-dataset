# compound - two existing faults at the same moment, in one program (H6).
# Program: the shared svc. With the fault on, BOTH: the client opens a new connection for every request (the
# conn_churn word) AND the program's cgroup gets a CPU quota of 5 ms per 100 ms (as cpu_cap). Each alone is an
# existing v4 problem; the question is whether a diagnosis finds both, or only the louder one.
# The ground truth names both (MECH); a diagnosis that names one is half right.
CAND="H6 (compound fault: conn_churn + cpu_cap, v4 controlled tier)"
MECH="svc: two faults at once - a new connection per request (conn_churn) AND cgroup cpu.max 5000 100000 (cpu_cap)"
REMEDIATION="both: re-enable keep-alive in the client, and raise or remove the CPU quota"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
KPI=p99_ms; KPI_DIR=up; KPI_FACTOR=3
CG=/sys/fs/cgroup/v4prog
post_start() { sudo mkdir -p $CG && echo "max 100000" | sudo tee $CG/cpu.max > /dev/null && echo "$1" | sudo tee $CG/cgroup.procs > /dev/null; }
inject_fault() { echo conn_churn > "$V4_FLAG"; echo "5000 100000" | sudo tee $CG/cpu.max > /dev/null; echo "[v4] conn_churn + cpu.max 5 ms/100 ms"; }
cleanup_fault() { rm -f "$V4_FLAG"; echo "max 100000" | sudo tee $CG/cpu.max > /dev/null; return 0; }
