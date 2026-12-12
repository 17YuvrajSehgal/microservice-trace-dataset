# accept_herd - many processes wait on one listening socket; every new connection wakes all of them and all but one
# find nothing to accept (J5, from a web search: Cloudflare "the sad state of Linux socket balancing", the
# EPOLLEXCLUSIVE patches; fault_catalog amendment 2026-12-12, plan task T0.8).
# Program: the shared svc (C, Python) in pre-fork mode: 32 children wait on the listening socket with epoll
# (V4_PREFORK=32); the clients open a new connection per request (V4_CHURN=1), about 400 a second. Healthy: each child
# registers with EPOLLEXCLUSIVE, so about one wakes per connection. With the fault on (word herd) they register without
# it: each connection wakes all 32, and 31 get EAGAIN from accept and go back to epoll_wait.
# Not listen_overflow (the queue is full), not code_conn_churn (the connection rate itself): here the connections are
# few enough, but each one wakes a crowd.
CAND="J5 (accept thundering herd, from a web search, v4 controlled tier)"
MECH="svc pre-forks 32 children that wait on one listening socket with epoll, a new connection per request; with the fault the children register without EPOLLEXCLUSIVE"
REMEDIATION="register the listening socket with EPOLLEXCLUSIVE, or give each worker its own socket (SO_REUSEPORT), or accept in one place"
# Go, Java and Node skipped: their runtimes own the epoll loop (owner rule 12-12-2026)
LANGS="c python"
SHORT=svc
PROGRAM=svc
export V4_PREFORK=32 V4_CHURN=1
FAULT_MODE=herd
# the mechanism: accepts that found nothing (EAGAIN), counted by the children in shared memory
# CHANGED AFTER THE LOCAL PILOT (12-12-2026): EPOLLEXCLUSIVE wakes "one or more", so healthy runs have a few misses
# (C 4-13/s, Python 0-1/s); a Python twin going 0 -> 1 counted as "moved" because a quiet 0 makes the factor mean "> 0".
# A floor of 50/s is added (faults: C 268, Python 352).
KPI=herd_misses; KPI_DIR=up; KPI_FACTOR=10; KPI_MIN=50
fault_state() { echo "children of the program: $(pgrep -c -P $1); in epoll_wait now: $(for c in $(pgrep -P $1); do cat /proc/$c/wchan 2> /dev/null; echo; done | grep -c ep_poll)"; }
