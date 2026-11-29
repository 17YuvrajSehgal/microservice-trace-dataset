# retry_storm - the client gives each call 20 ms and retries up to 3 times (V4_RETRY=1, in healthy runs too). With
# the fault on, the server needs 30 ms per request: every call times out, is sent again, and the
# server gets up to four times the calls for the same work.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="E1 (retry storm; parked in v3)"
MECH="client timeout 20 ms with 3 retries; with the fault the server takes 30 ms per request"
REMEDIATION="back off between retries, use a timeout above the server's answer time, and limit retries"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
export V4_RETRY=1
FAULT_MODE=slow_server
KPI=calls_per_req; KPI_DIR=up; KPI_FACTOR=2
