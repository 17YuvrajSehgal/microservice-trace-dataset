# sem_leak - leaked System V semaphores use up the kernel's limit (I9, from the partner's tickets: 1 record, a
# simulator whose killed processes left semaphore sets behind until semget failed with "No space left on device";
# fault_catalog amendment 2026-12-11).
# Program: the shared svc (C, Go and Python: the three with a direct system call). On every 10th request the server
# makes one semaphore set and removes it (V4_SEM=1, healthy runs too). With the fault on, it stops removing them.
# The kernel's limit of sets is lowered to 200 for the run, so after a few seconds every semget fails with ENOSPC,
# although the disk and the memory are free.
# The same error-return pattern as fd_exhaustion, pid_limit and inode_full; another resource and another call.
CAND="I9 (leaked System V semaphores, from the partner's tickets, v4 controlled tier)"
MECH="the server makes and removes one System V semaphore set every 10th request; with the fault it never removes them, and the kernel limit of sets (200 for the run) is reached"
REMEDIATION="remove the leaked sets (ipcs -s, ipcrm); make the program remove its sets on exit, or use POSIX semaphores, which the kernel frees with the process"
LANGS="c go python"
SHORT=svc
PROGRAM=svc
export V4_SEM=1
FAULT_MODE=sem_leak
KPI=sem_errs; KPI_DIR=up; KPI_FACTOR=10
SAVED=/dev/shm/v4_sem_saved
setup_run() {
    [[ -s $SAVED ]] || cat /proc/sys/kernel/sem > $SAVED
    ipcrm --all=sem 2> /dev/null
    sudo sysctl -q -w kernel.sem="32000 1024000000 500 200"
    echo "[v4] kernel.sem: $(cat /proc/sys/kernel/sem) (was $(cat $SAVED)); sets now: $(ipcs -s | grep -c '^0x')"
}
cleanup_fault() { rm -f "$V4_FLAG"; sleep 0.3; ipcrm --all=sem 2> /dev/null; return 0; }
teardown_run() { ipcrm --all=sem 2> /dev/null; [[ -s $SAVED ]] && sudo sysctl -q -w kernel.sem="$(cat $SAVED)" && rm -f $SAVED; return 0; }
fault_state() { echo "semaphore sets: $(ipcs -s | grep -c '^0x') of limit $(awk '{print $4}' /proc/sys/kernel/sem)"; }
