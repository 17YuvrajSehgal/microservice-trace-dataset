# syn_flood - hping3 sends about 10,000 connection attempts a second to the service's port from 10.250.0.77, an
# unused address on a private veth link (network namespace v4ns, made by setup_vm.sh). The answers go
# to an address nobody holds, so no attempt is ever completed. The program is unchanged.
# Program: the shared svc (v4/programs/svc/README.md).
CAND="G5 (SYN flood; v3 syn_flood)"
MECH="10,000 SYN/s to port 9100 from an unused address on the v4ns link"
REMEDIATION="block the source; keep SYN cookies on"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
KPI=m:syncookies_per_s; KPI_DIR=up; KPI_FACTOR=10
export KERNEL_NUM_SUBBUF=96      # the flood adds tens of thousands of packet events a second
inject_fault() { sudo setsid ip netns exec v4ns hping3 -q -S -p 9100 -a 10.250.0.77 -i u100 10.250.0.1 > "$2/logs/hping3.log" 2>&1 & sleep 1; }
cleanup_fault() { sudo pkill -f "hping3 -q -S -p 9100" 2>/dev/null; return 0; }
