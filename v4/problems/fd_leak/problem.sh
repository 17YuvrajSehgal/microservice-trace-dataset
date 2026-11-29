# fd_leak - every 10th request opens a file and never closes it: about 40 new descriptors a second, nothing
# else changes.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="F3 (descriptor leak; v3 code_fd_leak)"
MECH="every 10th request opens /etc/passwd and keeps it"
REMEDIATION="close every file you open"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
FAULT_MODE=fd_leak
KPI=m:fds; KPI_DIR=up; KPI_FACTOR=2
# The default limit of 1,024 open files is reached after about 25 s of the leak (smoke test
# 29-11-2026: 13 -> 1,023), and then every open fails - descriptor exhaustion, another fault. The limit
# is raised so the run stays a slow leak (90 s at about 40 per second is about 3,600).
ULIMIT_N=65536
