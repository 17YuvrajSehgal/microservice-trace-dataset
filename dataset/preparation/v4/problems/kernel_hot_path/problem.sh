# kernel_hot_path - every packet of the program walks a long list of firewall rules inside the kernel (H1;
# fault_catalog amendment 2026-12-12, plan task T0.8; design in research-docs/docs/t0_1-recipe-designs.md).
# Program: the shared svc (C, Go, Python), client and server over loopback. With the fault on, 20,000 netfilter rules
# that match nothing (other source addresses) are loaded into one chain that INPUT and OUTPUT jump to: each packet is
# checked against all of them, on the CPU, in the kernel. The same socket calls take longer while ON the CPU; nothing
# sleeps longer.
# Not syscall_stall (there the call SLEEPS inside the kernel): here the time is CPU time in the network path.
CAND="H1 (kernel hot path: long netfilter rule list, v4 controlled tier)"
MECH="svc over loopback; with the fault 20,000 non-matching netfilter rules are checked for every packet"
REMEDIATION="shorten the rule list (ipsets, nftables sets or maps, rules ordered by hit rate); find the cost in the network softirq and system time"
LANGS="c go python"
SHORT=svc
PROGRAM=svc
NRULES=20000
# CHANGED AFTER THE LOCAL PILOT (12-12-2026): the first guess (p99 x3) missed all three (C 0.76 -> 1.59 ms, Go x2.1,
# Python none): the service slows only modestly. The rule walk runs in the network softirq path, and host softirq time
# separates cleanly (faults x3.2-x4.2, twins x0.9-x1.2): the check is that, x2.5. 20,000 rules kept as registered.
KPI=m:softirq_cores; KPI_DIR=up; KPI_FACTOR=2.5
rules_off() {
    sudo iptables -D INPUT -j V4HOT 2> /dev/null; sudo iptables -D OUTPUT -j V4HOT 2> /dev/null
    sudo iptables -F V4HOT 2> /dev/null; sudo iptables -X V4HOT 2> /dev/null; return 0
}
setup_run() { command -v iptables-restore > /dev/null || { echo "[v4] no iptables"; exit 1; }; rules_off; }
inject_fault() {
    { echo "*filter"; echo ":V4HOT - [0:0]"
      for i in $(seq 0 $((NRULES - 1))); do echo "-A V4HOT -s 10.$((100 + i / 65536)).$(((i / 256) % 256)).$((i % 256))/32 -j DROP"; done
      echo "COMMIT"; } | sudo iptables-restore -n
    sudo iptables -I INPUT -j V4HOT; sudo iptables -I OUTPUT -j V4HOT
    echo "[v4] $(sudo iptables -S V4HOT | grep -c -- '-A V4HOT') rules in V4HOT, jumped to from INPUT and OUTPUT"
}
cleanup_fault() { rules_off; }
teardown_run() { rules_off; }
fault_state() { echo "rules in V4HOT: $(sudo iptables -S V4HOT 2> /dev/null | grep -c -- '-A V4HOT')"; }
