# bad_port - a client is set to the wrong address of its dependency (E12, bad configuration).
# Program: the shared svc. With the fault on (the word bad_port), the client behaves as if restarted with a wrong
# setting: it drops its connection and, for every request, dials the port above the real one, where nothing listens.
# Every connect is refused at once; no request reaches the server.
# Not dependency_outage or crash_loop (the server stops or restarts: it is gone for everyone): here the server is
# healthy and listening; only this client asks the wrong place.
CAND="E12 (bad configuration, v4 controlled tier)"
MECH="svc: with the fault the client dials port+1 (nothing listens there) for every request, dropping its open connection"
REMEDIATION="fix the client's configuration (the dependency's address or port) and restart it"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
FAULT_MODE=bad_port
KPI=errs; KPI_DIR=up; KPI_FACTOR=10
