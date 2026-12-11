# orphan_procs - children outlive their killed parent and keep using CPU (I8, from the partner's tickets: 5 records,
# jobs ended by a timeout whose children kept running; fault_catalog amendment 2026-12-11).
# Program: the shared svc (the service that suffers). Beside it, in healthy runs too, a job runner starts a job every
# 10 s: one parent with 2 busy children. After 5 s the job is ended. Healthy: the whole process group is killed.
# With the fault on, only the PARENT is killed, as a timeout wrapper that knows one pid does: the 2 children stay,
# are handed to pid 1, and keep spinning. Every 10 s two more are left behind, until the CPUs are full.
# Not noisy_neighbor (one fixed hog from the start), not code_zombie_procs (dead children nobody waited for):
# these are LIVE processes whose parent is gone, and their number grows in steps.
CAND="I8 (orphaned processes after a job is killed, from the partner's tickets, v4 controlled tier)"
MECH="a job runner starts a parent with 2 busy children every 10 s and ends the job after 5 s; with the fault it kills only the parent, so the children stay and keep using CPU"
REMEDIATION="end the whole process group or cgroup of a job, not one pid; run jobs under an init process that reaps and kills its children"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
KPI=m:host_busy_cores; KPI_DIR=up; KPI_FACTOR=2.5
RUNNER=/dev/shm/v4_jobrunner.pid MODEF=/dev/shm/v4_orphan_mode
post_start() {
    rm -f $MODEF
    setsid bash "$V4/problems/orphan_procs/job_runner.sh" $MODEF > /dev/null 2>&1 &
    echo $! > $RUNNER
    echo "[v4] job runner pid $(cat $RUNNER)"
}
inject_fault() { echo parent_only > $MODEF; echo "[v4] the runner now kills only the parent of each job"; }
kill_orphans() { pkill -KILL -f orphan_procs/child.sh 2> /dev/null; return 0; }
cleanup_fault() { rm -f $MODEF; kill_orphans; }
teardown_run() { [[ -s $RUNNER ]] && { kill -KILL -- -"$(cat $RUNNER)" 2> /dev/null; kill -KILL "$(cat $RUNNER)" 2> /dev/null; }; rm -f $RUNNER $MODEF; pkill -KILL -f orphan_procs/job.sh 2> /dev/null; kill_orphans; }
fault_state() { echo "mode: $([[ -f $MODEF ]] && echo parent_only || echo whole_group); busy children alive: $(pgrep -fc orphan_procs/child.sh); of them without their job parent: $(ps -eo ppid=,args= | grep 'orphan_procs/child.sh' | grep -v grep | while read pp rest; do ps -o args= -p $pp | grep -q 'orphan_procs/job.sh' || echo x; done | wc -l)"; }
