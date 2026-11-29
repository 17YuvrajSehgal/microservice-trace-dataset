# thread_leak - every 10th request starts a thread that waits forever: about 40 more threads a second. Not in Node:
# a Node worker thread is a whole JavaScript engine, and a leak of them runs out of memory first.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="F2 (thread leak; v3 code_thread_leak)"
MECH="every 10th request starts an OS thread that blocks forever"
REMEDIATION="use a bounded thread pool; never start a thread per request"
LANGS="c go java python"
SHORT=svc
PROGRAM=svc
FAULT_MODE=thread_leak
KPI=m:threads; KPI_DIR=up; KPI_FACTOR=2
