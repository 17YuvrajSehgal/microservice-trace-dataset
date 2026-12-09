#!/usr/bin/env python3
# conn_fail.py - find a process whose connections go to the WRONG place: a wrong port, or a wrong address.
#
# connect() records where it goes (address and port). Compared with the baseline, a process that suddenly
# connects somewhere it never went before, and fails there, has been pointed at the wrong place:
#   WRONG PORT     refused at once (-111) at an address:port it did not use before - nothing listens there
#                  (a wrong port or address in its configuration, blueprint 71)
#   WRONG ADDRESS  a NEW address on a port it did use before, and nothing answers: no connect there
#                  succeeds, some fail (-113 unreachable, -110 timeout) or hang, and the process's own reads
#                  and writes collapse (a name that now resolves to a dead address, blueprint 72)
#   USED BEFORE    refused where it connected before - the far side went away (a dependency outage,
#                  blueprint 15), not a wrong place
# A non-blocking connect (Go, Java, Python, Node) returns -115 "in progress" whether or not it will work, so
# for WRONG ADDRESS the collapse of the process's own reads and writes is the sign that nothing answered.
#
# CHANGED AFTER THE FIRST TEST (09-12-2026, own runs 3/15 and 12/15, no false alarm):
#  - Java connects through IPv6 sockets to IPv4-mapped addresses (::ffff:a.b.c.d); only the first number was
#    read, so every Java destination looked the same. Now the 8 numbers are read and a mapped one becomes a.b.c.d.
#  - Go, Java, Python and Node connect non-blocking: a refused connect also returns -115, so "refused" never
#    shows on connect itself. What does show is time: a refused connect returns at once and the client tries
#    again at once (hundreds a second here); one that nobody answers waits seconds for a timeout. So WRONG PORT
#    is now "a destination not used before, nothing ever succeeds there, and it is either refused or tried
#    MIN_RATE+ times a second". The bars of the first version are unchanged.
#  - Second test: that rule also fired on compound (conn_churn: a new connection per request, which DOES work;
#    a working non-blocking connect returns -115 too) - 12 false alarms, Go/Java/Node/Python. The process's
#    own I/O cannot tell them apart (compound's CPU cap cuts it 4-16x as well). What can: a connection that
#    works is accepted by someone. For a destination on this host (127.x, ::1) the fast-retry rule now also
#    needs the host's accepts in the slice to be under ACCEPT_FRAC of the tries; for a remote destination
#    only an outright refusal (-111) counts.
#  - After the sweep of all 1079 runs (10-12-2026; no false alarm; own wrong_dns 9/15 there, because the sweep
#    cuts no read events and C/Python's I/O count fell to nothing): WRONG ADDRESS no longer NEEDS the I/O collapse
#    when the connects themselves show that nothing answers - MIN_TRIES or more of them failed unreachable/timeout
#    or hung 1 s+. The I/O collapse stays as the other way in (non-blocking connects show neither).
#
# Usage:
#   python3 conn_fail.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 conn_fail.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_(entry|exit)_(connect|read|write|recvfrom|sendto)|sched_switch'
import re
import sys
from collections import Counter, defaultdict

MIN_REFUSED = 20     # refused connects to one new destination in the slice (one a second over 20 s)
MIN_TRIES = 5        # connects to one new address, none of them succeeding
IO_DROP = 5          # ... and the process's reads and writes fell to a fifth or less
MIN_RATE = 10        # tries a second at one new destination, none succeeding: refused at once (see above)
ACCEPT_FRAC = 0.1    # ... and, for a destination on this host, accepted fewer than this share of the tries
# Bars set 09-12-2026 from the mechanism, before any labelled run was tested. C run 1 of each was looked at only
# to see the calls: bad_port 8000 refused at 127.0.0.1 on the next port (no connects before: the client keeps
# its connections open); wrong_dns 8000 connects to 127.0.0.1 before, 44 to a new address on the same port during.
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
V4 = re.compile(r"v4addr = \[ \[0\] = (\d+), \[1\] = (\d+), \[2\] = (\d+), \[3\] = (\d+)")
V6 = re.compile(r"v6addr = \[ ((?:\[\d+\] = \d+(?:, )?)+) \]")
PORT = re.compile(r"dport = (\d+)")
FAM = re.compile(r"family = (\d+)")
RET = re.compile(r"ret = (-?\d+)")
IO = ("read", "write", "recvfrom", "sendto")


def dest(line):
    fam = FAM.search(line)
    if not fam or fam.group(1) not in ("2", "10"):
        return None                                   # a local (unix) socket: not a network destination
    p = PORT.search(line)
    port = p.group(1) if p else "?"
    if fam.group(1) == "2":
        a = V4.search(line)
        return (".".join(a.groups()) if a else "?", port)
    a = V6.search(line)
    if not a:
        return ("?", port)
    w = [int(x) for x in re.findall(r"= (\d+)", a.group(1))]
    if len(w) == 8 and w[:5] == [0] * 5 and w[5] == 65535:          # ::ffff:a.b.c.d - an IPv4 address
        return (f"{w[6] >> 8}.{w[6] & 255}.{w[7] >> 8}.{w[7] & 255}", port)
    return (":".join(f"{x:x}" for x in w), port)


def read(lines):
    res = defaultdict(Counter)            # (pid, (addr, port)) -> Counter(ret)
    slow = Counter()                      # (pid, dest) -> connects that took 1 s or more
    io, names, alive, pend = Counter(), {}, set(), {}
    accepts = 0
    last, day = 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        ev, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7)
        names[pid] = name; alive.add(pid)
        if ev == "syscall_entry_connect":
            d = dest(line)
            if d:
                pend[tid] = (t, d)
        elif ev == "syscall_exit_connect" and tid in pend:
            t0, d = pend.pop(tid)
            r = RET.search(line)
            res[(pid, d)][r.group(1) if r else "?"] += 1
            if t - t0 >= 1.0:
                slow[(pid, d)] += 1
        elif ev.startswith("syscall_exit_") and ev[13:] in IO:
            io[pid] += 1
        elif ev in ("syscall_exit_accept", "syscall_exit_accept4"):
            r = RET.search(line)
            accepts += bool(r and int(r.group(1)) >= 0)
    return {"res": res, "slow": slow, "io": io, "names": names, "alive": alive, "accepts": accepts}


def report(b, f, secs):
    used = defaultdict(set)                                 # pid -> destinations tried in the baseline
    for (pid, d) in b["res"]:
        used[pid].add(d)
    found = []
    print(f"{'pid':>8} {'process':14} {'destination':>22} {'tries':>6} {'ok':>5} {'refused':>7} {'unreach/timeout':>15} "
          f"{'1 s+':>5}  before")
    for (pid, d), c in sorted(f["res"].items(), key=lambda x: -sum(x[1].values())):
        if pid not in b["alive"]:
            continue
        n, ok, ref, dead = sum(c.values()), c["0"], c["-111"], c["-113"] + c["-110"] + c["-101"]
        was = "used" if d in used[pid] else ("same port, other address" if d[1] in {x[1] for x in used[pid]} else "new")
        if len(found) < 10:
            print(f"{pid:>8} {f['names'][pid][:14]:14} {d[0] + ':' + d[1]:>22} {n:>6} {ok:>5} {ref:>7} {dead:>15} "
                  f"{f['slow'][(pid, d)]:>5}  {was}")
        found.append((pid, d, n, ok, ref, dead, was))
    verdict = None
    for pid, d, n, ok, ref, dead, was in found:          # WRONG PORT: refused at a destination not used before
        local = d[0].startswith("127.") or d[0] == "0:0:0:0:0:0:0:1"
        unaccepted = local and f["accepts"] < ACCEPT_FRAC * n
        if was == "new" and ok == 0 and b["res"][(pid, d)]["-111"] == 0 and                 (ref >= MIN_REFUSED or (n >= MIN_RATE * secs and unaccepted)):
            verdict = (f"A CLIENT CONNECTS TO A WRONG PORT: {b['names'].get(pid, pid)} (pid {pid}) tried {d[0]}:{d[1]} "
                       f"{n} times in {secs:g} s ({ref} refused at once, none succeeded, {f['accepts']} connections "
                       f"accepted on this host), a destination it did not use before: nothing listens there")
            break
    if not verdict:
        for pid, d, n, ok, ref, dead, was in found:      # WRONG ADDRESS: new address, known port, nothing answers
            io_b, io_f = b["io"][pid], f["io"][pid]
            if was == "same port, other address" and n >= MIN_TRIES and ok == 0 and ref == 0 \
                    and (io_f * IO_DROP <= io_b or dead + f["slow"][(pid, d)] >= MIN_TRIES):
                verdict = (f"A CLIENT CONNECTS TO A WRONG ADDRESS: {b['names'].get(pid, pid)} (pid {pid}) tried {d[0]}:{d[1]} "
                           f"{n} times in {secs:g} s ({dead} failed, {f['slow'][(pid, d)]} hung 1 s or more, none "
                           f"succeeded); before, it used another address on port {d[1]}; its reads and writes fell from "
                           f"{io_b} to {io_f}")
                break
    if not verdict:
        out = [x for x in found if x[6] == "used" and x[4] >= MIN_REFUSED and b["res"][(x[0], x[1])]["-111"] == 0]
        if out:
            pid, d, n, ok, ref, *_ = out[0]
            verdict = (f"NO WRONG DESTINATION (but {b['names'].get(pid, pid)} (pid {pid}) is refused {ref} times at "
                       f"{d[0]}:{d[1]}, where it connected before: the far side went away - a dependency outage, "
                       f"blueprint 15)")
        else:
            verdict = (f"NO WRONG DESTINATION (the bars: {MIN_REFUSED}+ refused at a destination not used before; or "
                       f"{MIN_TRIES}+ unanswered tries at a new address on a known port with the process's I/O down "
                       f"{IO_DROP}x)")
    print("VERDICT: " + verdict)


def selftest():
    def ev(e, extra, pid="3", tid="3"):
        return (f'[00:00:01.000000] (+0.0) h {e}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {tid}, procname = "c" }}, '
                f'{{ {extra} }}')
    con = lambda a, p, r: [ev("syscall_entry_connect", f"fd = 4, family = 2, dport = {p}, _v4addr_length = 4, v4addr = "
                              f"[ [0] = {a[0]}, [1] = {a[1]}, [2] = {a[2]}, [3] = {a[3]} ]"), ev("syscall_exit_connect", f"ret = {r}")]
    rd = [ev("syscall_exit_read", "ret = 10")]
    base = con((127, 0, 0, 1), 9100, 0) * 40 + rd * 400
    import io, contextlib
    v6 = lambda p, r: [ev("syscall_entry_connect", f"fd = 6, family = 10, dport = {p}, _v4addr_length = 0, v4addr = [ ], "
                          "_v6addr_length = 8, v6addr = [ [0] = 0, [1] = 0, [2] = 0, [3] = 0, [4] = 0, [5] = 65535, "
                          "[6] = 32512, [7] = 1 ]"), ev("syscall_exit_connect", f"ret = {r}")]
    assert dest(v6(9101, 0)[0]) == ("127.0.0.1", "9101")
    for fault, want in ((con((127, 0, 0, 1), 9101, -111) * 30, "WRONG PORT"), (v6(9101, -115) * 300, "WRONG PORT"),
                        (con((10, 250, 0, 99), 9100, -115) * 10 + rd * 5, "WRONG ADDRESS"),
                        (con((127, 0, 0, 1), 9100, -111) * 30, "dependency outage"),
                        ([x for _ in range(300) for x in v6(9101, -115) + [ev("syscall_exit_accept", "ret = 9")]], "NO WRONG"),
                        (con((10, 250, 0, 99), 9100, -115) * 10 + rd * 400, "NO WRONG")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(fault), 20)
        assert want in buf.getvalue(), (want, buf.getvalue())
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: conn_fail.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
