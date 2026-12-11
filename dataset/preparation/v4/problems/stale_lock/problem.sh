# stale_lock - a lock file left by a dead process blocks every later job (I7, from the partner's tickets: 7 records,
# a version-control lock file left behind after a reboot or a killed job; fault_catalog amendment 2026-12-11).
# Program: the shared svc. Each client worker takes its own lock file before every request (create-exclusive on
# /dev/shm/v4_job.lock.<0..3>) and removes it afterwards, in healthy runs too. With the fault on, an outside script
# creates those four files at a moment when they are free and nothing ever removes them: as if their owner had died.
# Every worker now tries again every 10 ms and gets "file exists" for ever. No process holds the files.
# Not deadlock or lock_contention (a futex, and a live holder): here the "holder" does not exist.
CAND="I7 (stale lock file, from the partner's tickets, v4 controlled tier)"
MECH="each client worker takes a lock file (create-exclusive) before every request and removes it after; with the fault an outside script creates the lock files and nothing removes them"
REMEDIATION="find the lock file from the failing create calls; check that no process holds it, remove it, and make the locker record its pid and clean up locks of dead pids"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
LOCK=/dev/shm/v4_job.lock
export V4_LOCK_FILE=$LOCK
KPI=reqs; KPI_DIR=down; KPI_FACTOR=10
setup_run() { rm -f $LOCK.*; return 0; }
inject_fault() {
    # an atomic create (noclobber = O_EXCL) wins as soon as the worker has removed its own lock; give each 5 s
    for i in 0 1 2 3; do
        timeout 5 bash -c "set -o noclobber; until : > $LOCK.$i; do :; done" 2> /dev/null || echo "[v4] could not take $LOCK.$i"
    done
    echo "[v4] lock files left behind: $(ls $LOCK.* 2> /dev/null | wc -l) of 4"
}
cleanup_fault() { rm -f $LOCK.*; return 0; }
teardown_run() { rm -f $LOCK.*; return 0; }
fault_state() { echo "lock files: $(ls $LOCK.* 2> /dev/null | tr '\n' ' '); processes holding one open: $(sudo lsof $LOCK.* 2> /dev/null | tail -n +2 | wc -l)"; }
