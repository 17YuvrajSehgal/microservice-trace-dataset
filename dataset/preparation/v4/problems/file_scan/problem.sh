# file_scan - a service starts reading files it never read before (G6, unusual file access).
# Program: the shared svc. With the fault on (the word file_scan), every request also opens and reads 4 KB of the
# next file in a fixed list it never touches otherwise (/usr/share/doc/*/copyright, in name order: several hundred
# different paths, about 400 opens a second). Nothing slows down and nothing fails.
# Not unexpected_exec (a new PROGRAM is started) and not fd_leak (the same file opened and never closed): here the
# same process opens many DIFFERENT paths, each closed again at once.
CAND="G6 (unusual file access, v4 controlled tier)"
MECH="svc: with the fault every request also opens and reads a different file under /usr/share/doc it never reads otherwise (about 400 opens/s)"
REMEDIATION="find why the service reads files outside its usual set (a path traversal, a compromised dependency, a debug feature) and stop it"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
FAULT_MODE=file_scan
KPI=opens; KPI_DIR=up; KPI_FACTOR=10
