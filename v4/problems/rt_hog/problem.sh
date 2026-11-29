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
# Second smoke test: the starved program printed only 5-6 stats lines in 40 s, so its own per-line
# counts say little. The check is the program's CPU, read from outside by the sampler.
KPI=m:cpu_cores; KPI_DIR=down; KPI_FACTOR=3
# CHANGED AFTER THE SMOKE TEST (29-11-2026): this kernel (7.0) has the "fair server": normal tasks get
# 50 ms in every second even beside a real-time task that never sleeps. The service needed about 5%
# of a CPU, fitted in that budget, and nothing changed (C, Go, Java and Python; only Node, all on one
# thread, slowed). This is also why v3's rt_hog moved no service. Here the service does 0.5 ms of
# work per request (about 20% of a CPU), in healthy runs too, so it no longer fits in the budget.
# The check is the request rate: the client is starved together with the server, so the latency of
# the few requests it still sends says little.
export V4_WORK_US=500
PIN_CPU=9
inject_fault() { sudo setsid chrt -f 50 taskset -c 9 sh -c 'while :; do :; done' > /dev/null 2>&1 & sleep 1; }
cleanup_fault() { sudo pkill -f "while :; do :; done" 2>/dev/null; return 0; }
