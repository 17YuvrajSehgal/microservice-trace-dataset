#!/usr/bin/env python3
# sampler.py - the v4 "metrics": one row per second for the program (and the host), from /proc.
#
#   sampler.py <pid>   > metrics.csv
#
# Columns: time, program CPU (cores), threads, threads running / sleeping / in D-state, open
# descriptors, resident memory (MB), voluntary and involuntary context switches per second, host
# CPU busy (cores), host load average, the program's zombie children, and the host's SYN cookies
# sent and TCP resets sent per second, and the MB per second the program read from the disk (not the
# page cache), and (09-12-2026) the program's MAJOR page faults per second - a page brought back from swap or
# re-read from a file is one; /proc/<pid>/io read_bytes does not count swap-ins. The program's numbers include
# all its threads.
import os
import sys
import time

pid = sys.argv[1]
HZ = os.sysconf("SC_CLK_TCK")


def proc_cpu():
    with open(f"/proc/{pid}/stat") as f:
        v = f.read().rsplit(")", 1)[1].split()
    return (int(v[11]) + int(v[12])) / HZ


def majflt():
    """the process's major faults since start (field 12 of /proc/<pid>/stat, all threads)"""
    with open(f"/proc/{pid}/stat") as f:
        return int(f.read().rsplit(")", 1)[1].split()[9])


def minflt():
    """the process's minor faults since start (field 10 of /proc/<pid>/stat, all threads; T0.8 J2)"""
    with open(f"/proc/{pid}/stat") as f:
        return int(f.read().rsplit(")", 1)[1].split()[7])


def flock_waiters():
    """how many of the program's lock requests are BLOCKED right now (lines with '->' in /proc/locks; T0.8 J9)"""
    n = 0
    try:
        with open("/proc/locks") as f:
            for line in f:
                p = line.split()
                if len(p) > 5 and p[1] == "->" and p[5] == str(pid):
                    n += 1
    except OSError:
        pass
    return n


def udp_rcvbuf_errs():
    """UDP datagrams dropped because a socket's receive buffer was full, host-wide (Udp RcvbufErrors in
    /proc/net/snmp; T0.8 J7)"""
    try:
        with open("/proc/net/snmp") as f:
            rows = [l.split() for l in f if l.startswith("Udp:")]
        return int(rows[1][rows[0].index("RcvbufErrors")])
    except (OSError, ValueError, IndexError):
        return 0


def allocstalls():
    """direct-reclaim stalls so far, host-wide: allocations that had to reclaim memory themselves (sum of the
    allocstall_* lines of /proc/vmstat; T0.8 J4)"""
    n = 0
    try:
        with open("/proc/vmstat") as f:
            for line in f:
                if line.startswith("allocstall_"):
                    n += int(line.split()[1])
    except (OSError, ValueError):
        pass
    return n


def tasks():
    states = {"R": 0, "S": 0, "D": 0}
    vol = inv = 0
    for t in os.listdir(f"/proc/{pid}/task"):
        try:
            with open(f"/proc/{pid}/task/{t}/stat") as f:
                s = f.read().rsplit(")", 1)[1].split()[0]
            states[s if s in states else "S"] += 1
            with open(f"/proc/{pid}/task/{t}/status") as f:
                for line in f:
                    if line.startswith("voluntary_ctxt_switches"):
                        vol += int(line.split()[1])
                    elif line.startswith("nonvoluntary_ctxt_switches"):
                        inv += int(line.split()[1])
        except OSError:
            pass
    return states, vol, inv


def rss_mb():
    with open(f"/proc/{pid}/status") as f:
        for line in f:
            if line.startswith("VmRSS"):
                return int(line.split()[1]) / 1024
    return 0.0


def zombies():
    n = 0
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                with open(f"/proc/{p}/stat") as f:
                    v = f.read().rsplit(")", 1)[1].split()
                n += v[0] == "Z" and v[1] == pid
            except OSError:
                pass
    return n


def net_counters():
    """(SYN cookies sent, TCP resets sent) since boot, for the host's own network namespace."""
    with open("/proc/net/netstat") as f:
        t = f.read().splitlines()
    h, v = t[0].split(), t[1].split()
    cookies = int(v[h.index("SyncookiesSent")])
    with open("/proc/net/snmp") as f:
        s = [line.split() for line in f if line.startswith("Tcp:")]
    rsts = int(s[1][s[0].index("OutRsts")])
    return cookies, rsts


def disk_read():
    with open(f"/proc/{pid}/io") as f:
        for line in f:
            if line.startswith("read_bytes"):
                return int(line.split()[1])
    return 0


def cg_oom_kills():
    """OOM kills so far in the program's memory group (batch 5, oom_kill); 0 when the run has no such group."""
    try:
        with open("/sys/fs/cgroup/v4prog/memory.events") as f:
            for line in f:
                if line.startswith("oom_kill "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def cg_high():
    """memory.high events so far in the program's memory group (T0.8 J3, mem_high: each time the group went over
    memory.high and was throttled); 0 when the run has no such group."""
    try:
        with open("/sys/fs/cgroup/v4prog/memory.events") as f:
            for line in f:
                if line.startswith("high "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def host_softirq():
    """host softirq time and total time so far (the 7th field of the cpu line of /proc/stat; T0.8 A5)"""
    with open("/proc/stat") as f:
        v = [int(x) for x in f.readline().split()[1:]]
    return v[6], sum(v)


def host_busy():
    with open("/proc/stat") as f:
        v = [int(x) for x in f.readline().split()[1:]]
    return sum(v) - v[3] - v[4], sum(v)


print("utc,cpu_cores,threads,running,sleeping,dstate,fds,rss_mb,vol_cs_per_s,invol_cs_per_s,host_busy_cores,load1,zombies,syncookies_per_s,rsts_per_s,read_mb_per_s,majflt_per_s,cg_oom_kills_per_s,cg_high_per_s,minflt_per_s,flock_waiters,udp_rcvbuf_errs_per_s,allocstall_per_s,softirq_cores", flush=True)
ncpu = os.cpu_count()
last = None
while True:
    try:
        t = time.time()
        c = proc_cpu()
        st, vol, inv = tasks()
        fds = len(os.listdir(f"/proc/{pid}/fd"))
        hb, ht = host_busy()
        with open("/proc/loadavg") as f:
            load1 = f.read().split()[0]
        ck, rs = net_counters()
        rd = disk_read()
        mf = majflt()
        ok = cg_oom_kills()
        hi = cg_high()
        mn = minflt()
        ub = udp_rcvbuf_errs()
        al = allocstalls()
        sq, st_ = host_softirq()
        if last:
            dt = t - last[0]
            print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))},{(c - last[1]) / dt:.3f},{sum(st.values())},{st['R']},{st['S']},"
                  f"{st['D']},{fds},{rss_mb():.1f},{(vol - last[2]) / dt:.0f},{(inv - last[3]) / dt:.0f},"
                  f"{(hb - last[4]) / max(1, ht - last[5]) * ncpu:.2f},{load1},{zombies()},{(ck - last[6]) / dt:.0f},{(rs - last[7]) / dt:.0f},{(rd - last[8]) / dt / 1048576:.2f},{(mf - last[9]) / dt:.0f},{max(0, ok - last[10]) / dt:.1f},{max(0, hi - last[11]) / dt:.1f},{(mn - last[12]) / dt:.0f},{flock_waiters()},{(ub - last[13]) / dt:.0f},{(al - last[14]) / dt:.0f},{(sq - last[15]) / max(1, st_ - last[16]) * ncpu:.2f}", flush=True)
        last = (t, c, vol, inv, hb, ht, ck, rs, rd, mf, ok, hi, mn, ub, al, sq, st_)
    except (OSError, ValueError):
        break
    time.sleep(1)
