# flock_contention - workers queue on one file lock (flock) whose holder stays inside it (J9, from a web search: the
# man7 fcntl_locking and flock pages; fault_catalog amendment 2026-12-12, plan task T0.8).
# Program: the shared svc (C, Go, Python). Each of the 4 client workers takes flock(LOCK_EX) on /dev/shm/v4_flock
# around every request (V4_FLOCK_FILE, healthy runs too; held for microseconds). With the fault on (word flock_hold)
# the holder sleeps 5 ms inside the lock, so the other three wait in the flock system call: one holder at a time.
# Not lock_contention (a futex inside the process), not stale_lock (no holder; openat returns EEXIST): here the wait
# is a kernel file lock with a live holder.
CAND="J9 (file lock contention, from a web search, v4 controlled tier)"
MECH="4 client workers take flock on one file around each request; with the fault the holder sleeps 5 ms inside the lock"
REMEDIATION="find the holder of the lock (/proc/locks, lslocks) and shorten what it does while holding it, or use finer locks"
# Java (FileLock is per process) and Node (no flock) skipped (owner rule 12-12-2026)
LANGS="c go python"
SHORT=svc
PROGRAM=svc
export V4_FLOCK_FILE=/dev/shm/v4_flock
FAULT_MODE=flock_hold
# the mechanism, read from outside the program: the program's blocked lock requests in /proc/locks (sampled each second)
KPI=m:flock_waiters; KPI_DIR=up; KPI_FACTOR=10
setup_run() { rm -f /dev/shm/v4_flock; return 0; }
teardown_run() { rm -f /dev/shm/v4_flock; return 0; }
fault_state() { echo "lock requests of the program in /proc/locks: held $(grep -v -- '->' /proc/locks | awk -v p=$1 '$5==p' | wc -l), blocked $(grep -- '->' /proc/locks | awk -v p=$1 '$6==p' | wc -l)"; }
