# wrong_dns - a name resolves to an address where nothing answers (D10, wrong DNS answer).
# Program: the shared svc, its client dialing the NAME v4svc (V4_HOST) with a new connection for every request
# (V4_CHURN=1), so the name is looked up every time - in healthy runs too. /etc/hosts maps v4svc to 127.0.0.1. With
# the fault on, the entry points to 10.250.0.99: an unused address on the v4a link (setup_vm.sh), so ARP gets no
# answer and every connect waits until it fails (about 3 s).
# Parked on Sock Shop only because its front-end crash-looped (CANDIDATE-PROBLEMS.md D10); v4 has no front-end.
# Not bad_port (a refused connect, at once, to the right host): here the connect goes to the wrong HOST and hangs.
CAND="D10 (wrong DNS answer, v4 controlled tier)"
MECH="svc client dials the name v4svc, a new connection per request; with the fault /etc/hosts maps v4svc to 10.250.0.99, where nothing answers"
REMEDIATION="correct the name's record (DNS or hosts file) and make clients re-resolve; check what changed it"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
export V4_HOST=v4svc V4_CHURN=1
export JAVA_OPTS="-Dsun.net.inetaddr.ttl=0 -Dsun.net.inetaddr.negative.ttl=0"     # the JVM caches lookups 30 s by default
# CHANGED AFTER THE PILOT (09-12-2026): was errs up x10. The fault worked (requests 400 -> 0/s, accepted 0, ARP for
# 10.250.0.99 FAILED, recovery at +95 s), but each connect hangs ~3.4 s before failing, so errors come in bursts
# of 8 and most seconds have none: the median of errs stays 0. The served requests are the steady sign.
KPI=reqs; KPI_DIR=down; KPI_FACTOR=10
DEAD=10.250.0.99
sethost() { sudo sed -i '/[[:space:]]v4svc$/d' /etc/hosts; [[ -n "$1" ]] && echo "$1 v4svc" | sudo tee -a /etc/hosts > /dev/null; }
setup_run() { ip -br addr show v4a > /dev/null 2>&1 || { echo "[v4] link v4a missing: run setup_vm.sh"; exit 1; }; sethost 127.0.0.1; }
inject_fault() { sethost $DEAD; echo "[v4] /etc/hosts: $(grep -w v4svc /etc/hosts)"; }
cleanup_fault() { sethost 127.0.0.1; return 0; }
teardown_run() { sethost ""; return 0; }
fault_state() { echo "hosts: $(grep -w v4svc /etc/hosts || echo none)"; }
