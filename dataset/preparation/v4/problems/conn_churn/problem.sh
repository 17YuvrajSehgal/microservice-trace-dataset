# conn_churn - the client opens a new connection for every request instead of keeping one per worker: about 400
# new connections a second where there were none.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="D6 (connection churn; v3 code_conn_churn)"
MECH="the client stops reusing connections: one connect and close per request"
REMEDIATION="keep connections alive and reuse them"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
FAULT_MODE=conn_churn
KPI=accepted; KPI_DIR=up; KPI_FACTOR=10
