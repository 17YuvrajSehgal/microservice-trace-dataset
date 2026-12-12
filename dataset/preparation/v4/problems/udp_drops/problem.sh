# udp_drops - a UDP receive buffer too small for the traffic: the kernel drops datagrams at the socket and nobody
# reports an error (J7, from a web search: Red Hat UDP tuning, the rsyslog packet-loss FAQ; fault_catalog amendment
# 2026-12-12, plan task T0.8).
# Program: the shared svc (all five). A sender thread sends 100 numbered datagrams of 512 bytes every 50 ms to a
# receiver in the same program (V4_UDP=1, healthy runs too). With the fault on (word small_rcvbuf) the receiver sets
# its socket buffer to 4 KB: each burst overflows it, the kernel drops the rest (udp_fail_queue_rcv_skb), and the
# receiver only sees gaps in the numbers.
# Not packet_drop (drops at a network device, TCP resends): here the drop is at one socket, for one reason.
CAND="J7 (UDP receive buffer drops, from a web search, v4 controlled tier)"
MECH="a numbered UDP stream inside svc, 100 datagrams of 512 bytes every 50 ms; with the fault the receiver's socket buffer is 4 KB"
REMEDIATION="raise the socket's receive buffer (SO_RCVBUF, net.core.rmem_max) to hold a burst, or read faster; Udp RcvbufErrors in /proc/net/snmp counts the drops"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
export V4_UDP=1
FAULT_MODE=small_rcvbuf
# the mechanism, read from outside the program: the kernel's count of datagrams dropped for a full receive buffer
KPI=m:udp_rcvbuf_errs_per_s; KPI_DIR=up; KPI_FACTOR=10
fault_state() { echo "Udp RcvbufErrors so far: $(awk '/^Udp:/{n++; if(n==1){for(i=1;i<=NF;i++) if($i=="RcvbufErrors") c=i} else print $c}' /proc/net/snmp); receive queue of the program's UDP socket: $(ss -u -a -n -p 2> /dev/null | grep "pid=$1," | awk '{print $2}' | head -1)"; }
