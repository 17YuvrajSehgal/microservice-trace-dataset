# softirq_storm - a flood of small packets keeps one CPU busy in network softirq work, and the program on that CPU
# gets late (A5; fault_catalog amendment 2026-12-12, plan task T0.8; design in research-docs/docs/t0_1-recipe-designs.md).
# Program: the shared svc (C, Go, Python) pinned to CPU 1. With the fault on, hping3 in the second network namespace
# (v4ns, setup_vm.sh) floods 10.250.0.1 with small UDP packets, itself pinned to CPU 1: on a virtual link (veth) the
# receive work runs as NET_RX softirq on the sending CPU, so CPU 1 spends its time in softirq (and ksoftirqd) and the
# program waits. LIMIT (registered): no hardware interrupts on a virtual link; a true interrupt storm needs a second
# machine. This family shows the softirq half.
# Not syn_flood (half-open TCP connections, the listen queue), not cpu_starvation (user-space CPU hogs).
CAND="A5 (softirq storm from a packet flood, v4 controlled tier)"
MECH="svc pinned to CPU 1; with the fault hping3 in netns v4ns sends 10.250.0.1 about 50,000 small UDP packets a second from CPU 1"
REMEDIATION="find the flood source and rate-limit or block it; spread receive work over CPUs (RPS/RSS); keep latency-sensitive work off the busy CPU"
LANGS="c go python"
SHORT=svc
PROGRAM=svc
PIN_CPU=1
FLOOD=/dev/shm/v4_flood.pid
# the mechanism, read from outside: host softirq time in cores (sampler column softirq_cores)
# CHANGED AFTER THE LOCAL RERUN (12-12-2026): at the limited rate the softirq load is mild (faults x2.3-x3.5, twins
# x0.7-x1.0, no lost events), so the factor is 2. LIMIT: a stronger flood makes LTTng lose events (every packet makes
# several network events), so this family is a MILD softirq storm.
KPI=m:softirq_cores; KPI_DIR=up; KPI_FACTOR=2
inject_fault() {
    # CHANGED AFTER THE LOCAL PILOT (12-12-2026): --flood (as fast as possible) made softirq time x10 but LTTng LOST 21-61
    # million events per fault run (every packet makes several network events), which makes a run invalid. The rate is
    # now limited: one packet every 20 microseconds (about 50,000 a second).
    sudo ip netns exec v4ns taskset -c 1 setsid hping3 --udp -i u20 -d 0 -p 9999 10.250.0.1 > /dev/null 2>&1 &
    sleep 1; pgrep -o -f "hping3 --udp -i u20" > $FLOOD
    echo "[v4] flood pid $(cat $FLOOD) from v4ns on CPU 1"
}
stop_flood() { sudo pkill -KILL -f "hping3 --udp" 2> /dev/null; rm -f $FLOOD; return 0; }
cleanup_fault() { stop_flood; }
teardown_run() { stop_flood; }
fault_state() { echo "NET_RX softirqs per CPU: $(grep NET_RX /proc/softirqs | tr -s ' ' | cut -c1-80)"; }
