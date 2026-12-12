# timer_slack - a periodic task's timers fire late although its CPU is free: the thread's timer slack is large (A6;
# fault_catalog amendment 2026-12-12, plan task T0.8; design in research-docs/docs/t0_1-recipe-designs.md).
# Program: cpu_starvation's periodic task (C, Python): every 10 ms it wakes up and does 1 ms of work, and reports how
# late each wake-up was. With the fault on (word timer_slack) the task sets a 50 ms timer slack on itself
# (prctl PR_SET_TIMERSLACK): the kernel may now fire its timer up to 50 ms after the deadline, to batch wake-ups.
# Nothing else runs on its CPU; it is not waiting for a CPU, its timer simply fires late.
# Not cpu_starvation (there the task wakes on time and then waits RUNNABLE for a busy CPU).
CAND="A6 (timer slack, v4 controlled tier)"
MECH="a 10 ms periodic task; with the fault it sets a 50 ms timer slack on itself, so its timer may fire up to 50 ms late"
REMEDIATION="reset the timer slack (prctl PR_SET_TIMERSLACK, or the cgroup/launcher that set it); use a real-time timer for strict periods"
# Go skipped: its runtime sleeps on internal threads, so a per-thread slack needs a workaround; Java, Node not built
LANGS="c python"
SHORT=cpustarve
PROGRAM=cpu_starvation
FAULT_MODE=timer_slack
# the mechanism, measured by the task itself: how late its wake-ups are (99th percentile per second)
KPI=late_p99_ms; KPI_DIR=up; KPI_FACTOR=4
fault_state() { echo "timer slack of the program's threads (ns): $(for t in /proc/$1/task/*; do cat $t/timerslack_ns 2> /dev/null; done | sort | uniq -c | tr '\n' ' ')"; }
