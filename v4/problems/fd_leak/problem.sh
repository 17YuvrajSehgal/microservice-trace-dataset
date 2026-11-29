# fd_leak - every 10th request opens a file and never closes it: about 40 new descriptors a second, nothing
# else changes.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="F3 (descriptor leak; v3 code_fd_leak)"
MECH="every 10th request opens /etc/hostname and keeps it"
REMEDIATION="close every file you open"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
FAULT_MODE=fd_leak
KPI=m:fds; KPI_DIR=up; KPI_FACTOR=2
