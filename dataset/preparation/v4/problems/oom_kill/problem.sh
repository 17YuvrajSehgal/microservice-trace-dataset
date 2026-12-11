# oom_kill - the kernel's OOM killer ends a worker because too many run in parallel (I2, from the partner's
# tickets: 11 records, builds with too many parallel compile and link jobs; fault_catalog amendment 2026-12-11).
# By rule 1 this is the svc_mem_cap mechanism (a process ended by the OOM killer) in a new setting, not a new
# family: there the limit is too low for ONE service; here the limit is fine and the PARALLELISM is too high.
# Program: the shared svc, started inside the memory group /sys/fs/cgroup/v4prog (limit 1.5 GB, no swap) and
# protected from the OOM killer, so it keeps reporting. In the same group, in healthy runs too, 8 workers each hold
# 100 MB. With the fault on, 16 more start: 2.4 GB is wanted, 1.5 GB is allowed, and the kernel kills workers;
# their parent starts new ones, which are killed again.
CAND="I2 (OOM kill by too many parallel workers, from the partner's tickets; a setting of svc_mem_cap, v4 controlled tier)"
MECH="svc and 8 workers of 100 MB each in one memory group limited to 1.5 GB (no swap); with the fault 16 more workers start, so the kernel's OOM killer ends workers and their parent restarts them"
REMEDIATION="limit the number of parallel jobs to what the memory allows, or give the group more memory"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
PROG_CGROUP=/sys/fs/cgroup/v4prog
KPI=m:cg_oom_kills_per_s; KPI_DIR=up; KPI_FACTOR=10
HOGS=/dev/shm/v4_oom_hogs.pid
hogs() {   # hogs <count> <pidfile>: stress-ng memory workers that allocate, touch and then sleep, inside the group
    sudo bash -c "echo \$\$ > $PROG_CGROUP/cgroup.procs; exec setsid stress-ng --vm $1 --vm-bytes 100M --vm-keep --vm-hang 0 --quiet" > /dev/null 2>&1 &
    echo $! > "$2"
}
stop_hogs() { for f in $HOGS $HOGS.base; do [[ -s $f ]] && sudo pkill -KILL -g "$(ps -o pgid= -p "$(cat $f)" 2> /dev/null | tr -d ' ')" 2> /dev/null; rm -f $f; done; sudo pkill -KILL -f "stress-ng --vm" 2> /dev/null; return 0; }
post_start() {
    echo 1610612736 | sudo tee $PROG_CGROUP/memory.max > /dev/null; echo 0 | sudo tee $PROG_CGROUP/memory.swap.max > /dev/null
    for p in $(cat $PROG_CGROUP/cgroup.procs); do echo -1000 | sudo tee /proc/$p/oom_score_adj > /dev/null 2>&1; done   # the service itself is never the victim
    hogs 8 $HOGS.base; sleep 3
    echo "[v4] group limit $(cat $PROG_CGROUP/memory.max), in use $(( $(cat $PROG_CGROUP/memory.current) / 1048576 )) MB with 8 workers"
}
inject_fault() { hogs 16 $HOGS; sleep 3; echo "[v4] 16 more workers: $(grep -E '^oom_kill ' $PROG_CGROUP/memory.events) so far, in use $(( $(cat $PROG_CGROUP/memory.current) / 1048576 )) MB"; }
cleanup_fault() { [[ -s $HOGS ]] && sudo pkill -KILL -g "$(ps -o pgid= -p "$(cat $HOGS)" 2> /dev/null | tr -d ' ')" 2> /dev/null; rm -f $HOGS; return 0; }
teardown_run() { stop_hogs; }
fault_state() { echo "memory.events: $(tr '\n' ' ' < $PROG_CGROUP/memory.events 2> /dev/null); stress-ng processes: $(pgrep -c stress-ng)"; }
