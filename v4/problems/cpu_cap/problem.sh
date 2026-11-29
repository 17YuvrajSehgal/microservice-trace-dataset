# cpu_cap - the program runs in its own cgroup (/sys/fs/cgroup/v4prog). With the fault on, the cgroup's CPU
# quota is set to 5 ms per 100 ms: when the program has used its share it waits for the next period.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="(v2 svc_cpu_cap, v4 controlled tier)"
MECH="cgroup cpu.max 5000 100000 on the program's cgroup"
REMEDIATION="raise or remove the CPU quota"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
KPI=p99_ms; KPI_DIR=up; KPI_FACTOR=3
CG=/sys/fs/cgroup/v4prog
post_start() { sudo mkdir -p $CG && echo "max 100000" | sudo tee $CG/cpu.max > /dev/null && echo "$1" | sudo tee $CG/cgroup.procs > /dev/null; }
inject_fault() { echo "5000 100000" | sudo tee $CG/cpu.max > /dev/null; }
cleanup_fault() { echo "max 100000" | sudo tee $CG/cpu.max > /dev/null; return 0; }
