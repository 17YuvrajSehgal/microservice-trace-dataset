# crash_loop - a worker that exits at start, restarted again and again by its supervisor.
# The program is a supervisor: it starts a worker (the same program, V4_ROLE=worker) and restarts
# it 100 ms after it exits. A healthy worker runs for good, re-reading its configuration every 100 ms. With the fault on, the worker reads a
# "bad configuration" (the flag file), prints a fatal error and exits with code 1 at once - so the
# supervisor starts a new process about ten times a second (fewer for Java: each start is a JVM).
CAND="E10 (crash loop, v4 controlled tier)"
MECH="a supervisor restarts its worker 100 ms after each exit; with the fault the worker exits at start with an error"
REMEDIATION="fix the configuration the worker reads at start; give the supervisor a growing back-off"
LANGS="c go java python node"
SHORT=crashloop
KPI=restarts; KPI_DIR=up; KPI_FACTOR=10
# CHANGED AFTER THE SMOKE TEST (29-11-2026): the first worker read its configuration only at start, so
# the running worker never noticed the fault and nothing restarted. It now re-reads it every 100 ms.
