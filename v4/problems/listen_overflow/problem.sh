# listen_overflow - the server listens with a backlog of 8 and the client opens a new connection per request (in
# healthy runs too). With the fault on, the server waits 20 ms after each accept: the accept queue
# fills, new connection attempts are dropped, and the client waits for its SYN to be resent (1 s).
# Program: the shared svc (v4/programs/svc/README.md).
CAND="D2 (listen queue overflow)"
MECH="listen backlog 8, a new connection per request; with the fault the server waits 20 ms after each accept"
REMEDIATION="accept connections promptly (a dedicated acceptor) and raise the backlog"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
export V4_BACKLOG=8 V4_CHURN=1
FAULT_MODE=slow_accept
KPI=p99_ms; KPI_DIR=up; KPI_FACTOR=5
