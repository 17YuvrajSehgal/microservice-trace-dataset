# inotify_limit - leaked inotify watches use up the user's watch limit (J6, from a web search: file watchers that fail
# with "No space left on device" while the disk is free; fault_catalog amendment 2026-12-12, plan task T0.8).
# Program: the shared svc (C, Go, Python, Node). On every 10th request the server watches a new empty file in
# /dev/shm/v4_watch and removes the watch and the file (V4_WATCH_DIR, healthy runs too). With the fault on (word
# inotify_leak) it keeps them. The user's watch limit is lowered to 1,000 for the run, so after about 25 s every new
# watch fails with ENOSPC. The same error-return pattern as sem_leak and fd_exhaustion; another limit, another call.
CAND="J6 (inotify watch limit, from a web search, v4 controlled tier)"
MECH="the server adds and removes one inotify watch every 10th request; with the fault it never removes them, and the user's watch limit (1,000 for the run) is reached"
REMEDIATION="find the process that holds the watches (/proc/<pid>/fdinfo of its inotify descriptors) and fix the leak; raise fs.inotify.max_user_watches only if the need is real"
# Java skipped: WatchService watches folders, not files (owner rule 12-12-2026: skip a language that needs a workaround)
LANGS="c go python node"
SHORT=svc
PROGRAM=svc
WDIR=/dev/shm/v4_watch
export V4_WATCH_DIR=$WDIR
FAULT_MODE=inotify_leak
# first guess, before any pilot: refused watches per second above 0
KPI=watch_errs; KPI_DIR=up; KPI_FACTOR=10
SAVED=/dev/shm/v4_inotify_saved
setup_run() {
    [[ -s $SAVED ]] || cat /proc/sys/fs/inotify/max_user_watches > $SAVED
    rm -rf $WDIR; mkdir -p $WDIR
    sudo sysctl -q -w fs.inotify.max_user_watches=1000
    echo "[v4] max_user_watches: $(cat /proc/sys/fs/inotify/max_user_watches) (was $(cat $SAVED))"
}
teardown_run() { rm -rf $WDIR; [[ -s $SAVED ]] && sudo sysctl -q -w fs.inotify.max_user_watches="$(cat $SAVED)" && rm -f $SAVED; return 0; }
fault_state() {
    local n=0 f
    for f in /proc/$1/fdinfo/*; do n=$((n + $(grep -c '^inotify wd:' "$f" 2> /dev/null))); done
    echo "watches held by the program: $n of limit $(cat /proc/sys/fs/inotify/max_user_watches); files in $WDIR: $(ls $WDIR 2> /dev/null | wc -l)"
}
