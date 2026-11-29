# rt_hog - the program runs on CPU 9 only. With the fault on, a real-time (SCHED_FIFO 50) loop starts on the
# same CPU and never sleeps: the program gets only what the kernel's real-time throttling leaves
# (about 5%).
# Program: the shared svc (v4/programs/svc/README.md).
CAND="A8 (real-time hog; v3 rt_hog)"
MECH="the program pinned to CPU 9; a SCHED_FIFO 50 busy loop on CPU 9"
REMEDIATION="stop the real-time task or give it its own CPU"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
KPI=p99_ms; KPI_DIR=up; KPI_FACTOR=3
PIN_CPU=9
inject_fault() { sudo setsid chrt -f 50 taskset -c 9 sh -c 'while :; do :; done' > /dev/null 2>&1 & sleep 1; }
cleanup_fault() { sudo pkill -f "while :; do :; done" 2>/dev/null; return 0; }
