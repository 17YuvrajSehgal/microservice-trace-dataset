# audit_overhead - an audit rule makes every file system call of the program slower (I10, from the partner's
# tickets: 3 records; fault_catalog amendment 2026-12-11).
# Program: the shared svc; every 10th request makes and removes a small temp file on the local test disk
# (/mnt/v4io/tmp, about 40 a second), in healthy runs too.
# With the fault on, the audit daemon runs and a rule records EVERY system call made by this user. Each call then
# builds an audit record inside the kernel and hands it to the daemon. Nothing sleeps longer; calls cost more CPU.
# Not fsync_storm or file_scan (more calls): here the same calls are each slower, on the CPU, in the kernel.
CAND="I10 (audit overhead on every system call, from the partner's tickets, v4 controlled tier)"
MECH="svc with a temp file every 10th request; with the fault auditd runs with a rule that records every system call of the program's user"
REMEDIATION="narrow the audit rules to the paths and calls that must be recorded; exclude build and service users"
LANGS="c go java python node"
SHORT=svc
PROGRAM=svc
export V4_TMP_DIR=/mnt/v4io/tmp
# CHANGED AFTER THE PILOT (11-12-2026): the first check was the program's own CPU. The fault worked (rule loaded,
# 35 MB of audit log in 90 s, 0 records lost) but the service did not notice: p99 0.319 -> 0.318 ms, its CPU 0.08
# -> 0.08 cores, 400 requests a second before and during. At a few thousand system calls a second the extra cost
# per call is too small to see from the service. What moved is the HOST: 0.18 -> 1.04 busy cores (the audit
# daemon and the kernel's audit thread). So this is a kernel-only family: the check is the host's busy CPU, and
# the per-call cost has to be read from the trace (system call entry to exit, on CPU).
# factor 2, not 3 (11-12-2026): the fault adds about 1.15 busy cores every time, but the quiet level of the host moves
# between 0.23 and 0.58 cores, so the ratio was 2.97 to 6.0 in the first three real runs and one fell just under 3
KPI=m:host_busy_cores; KPI_DIR=up; KPI_FACTOR=2
audit_off() { sudo auditctl -D > /dev/null 2>&1; sudo systemctl stop auditd 2> /dev/null; sudo auditctl -e 0 > /dev/null 2>&1; return 0; }
setup_run() {
    command -v auditctl > /dev/null || { echo "[v4] no audit tools: apt install auditd"; exit 1; }
    mountpoint -q /mnt/v4io || { echo "[v4] /mnt/v4io is not mounted: run setup_vm.sh"; exit 1; }
    audit_off; rm -rf /mnt/v4io/tmp; mkdir -p /mnt/v4io/tmp
}
inject_fault() {
    sudo systemctl start auditd
    sudo auditctl -e 1 > /dev/null; sudo auditctl -b 65536 > /dev/null; sudo auditctl -f 1 > /dev/null      # big backlog; on overflow print, never block or panic
    sudo auditctl -a always,exit -F arch=b64 -S all -F uid="$(id -u)" -k v4audit
    echo "[v4] audit on: $(sudo auditctl -l | head -2 | tr '\n' ';')"; sudo auditctl -s | grep -E "enabled|backlog |lost" | tr '\n' ' '
}
cleanup_fault() { audit_off; }
teardown_run() { audit_off; sudo sh -c 'rm -f /var/log/audit/audit.log.*; : > /var/log/audit/audit.log' 2> /dev/null; rm -rf /mnt/v4io/tmp; return 0; }
fault_state() { echo "audit: $(sudo auditctl -s 2> /dev/null | grep -E '^(enabled|lost|backlog) ' | tr '\n' ' ') rules=$(sudo auditctl -l 2> /dev/null | grep -c v4audit) log=$(sudo du -sh /var/log/audit 2> /dev/null | cut -f1)"; }
