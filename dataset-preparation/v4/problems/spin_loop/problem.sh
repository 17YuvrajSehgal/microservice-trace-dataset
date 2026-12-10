# spin_loop - every request spins 2 ms more on the CPU with no system call. In Node this blocks the single thread,
# so the whole program stops for it.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="A4 (spin loop; v3 code_spin_loop)"
MECH="each request busy-waits 2 ms"
REMEDIATION="remove the busy-wait; wait on an event or a timer"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
FAULT_MODE=spin_loop
KPI=p99_ms; KPI_DIR=up; KPI_FACTOR=3
