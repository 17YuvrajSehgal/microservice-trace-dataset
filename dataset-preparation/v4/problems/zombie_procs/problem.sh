# zombie_procs - every 10th request starts a child that exits at once, and nobody waits for it: about 40 zombies a
# second. Not in Java and Node: their runtimes wait for every child themselves, so no zombie can form.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="H3 (zombie build-up; v3 code_zombie_procs)"
MECH="every 10th request starts a child process (fork, or /bin/true in Go) that is never waited for"
REMEDIATION="wait for every child you start"
LANGS="c go python"
SHORT=svc
PROGRAM=svc
FAULT_MODE=zombie_procs
KPI=m:zombies; KPI_DIR=up; KPI_FACTOR=10
