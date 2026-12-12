# wrong_results - the service answers wrong data at the same speed (E14; fault_catalog amendment 2026-12-12, plan
# task T0.8). A NEGATIVE CONTROL: nothing changes in the kernel by design, so a kernel-trace agent should answer
# "normal"; only the client's checksum (bad_answers) sees it.
# Program: the shared svc (C). With the fault on (word wrong_results) the server sends 'y' bytes instead of 'x'.
CAND="E14 (wrong results, negative control, v4 controlled tier)"
MECH="svc; with the fault the server answers wrong bytes at the same speed"
REMEDIATION="(not visible in a kernel trace) check answers end to end: checksums, assertions, a canary request"
LANGS="c"
SHORT=svc
PROGRAM=svc
FAULT_MODE=wrong_results
# the injection check is the client's own count of wrong answers (the kernel shows nothing)
KPI=bad_answers; KPI_DIR=up; KPI_FACTOR=10
