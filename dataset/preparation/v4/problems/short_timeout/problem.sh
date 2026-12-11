# short_timeout - a client timeout shorter than the server's normal answer time, with no retry (I5, from the
# partner's tickets: 13 records, fixed limits of 1 s to 1 min that cut operations which normally take longer;
# fault_catalog amendment 2026-12-11).
# Program: the shared svc. The server sleeps 10 ms in every request (V4_SERVER_SLEEP_MS, healthy runs too) and the
# client waits up to 3 s, so every call is answered. With the fault on, the client waits only 5 ms: every call is
# given up, its connection is closed, and the next call dials again. Nothing is slow and nothing is down.
# Not retry_storm (the client sends each call again, so the server gets up to four times the calls): here each call
# is sent once and dropped.
CAND="I5 (timeout too short, from the partner's tickets, v4 controlled tier)"
MECH="the server needs 10 ms per request and the client waits 3 s; with the fault the client's timeout is 5 ms, with no retry"
REMEDIATION="set the timeout from the measured answer times of the server (a high percentile plus room), not from a guess"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
export V4_SERVER_SLEEP_MS=10
FAULT_MODE=short_timeout
KPI=errs; KPI_DIR=up; KPI_FACTOR=10
