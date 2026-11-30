#!/usr/bin/env python3
# gave_up.py - find a client that gives up on its calls after a fixed time and calls again.
#
# A client with a timeout waits that long for an answer, then closes the connection and (with
# retries) sends the same call again on a new one. If the server has become slower than the
# timeout, every call is given up at the same moment and repeated: the server gets several
# times the work for the same requests, and nothing is ever answered in time.
#
# For each (client -> server address and port), from the TCP headers (net_dev_queue):
#   calls     connections on which the client sent a request
#   gave up   of those, how many the client closed (FIN or RST) after its request and before any
#             answer from the server
#   at        the time from that request to the close: a timeout gives one value for all of them
#
# Usage:
#   python3 gave_up.py <fault_slice.txt> <secs> [baseline_slice.txt]
#   python3 gave_up.py --selftest
#
#   slices: 20 s, cut with
#     extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'net_dev_queue'
import re
import sys
from collections import defaultdict

MIN_RATE = 10          # calls given up per second, one client -> one server port
MIN_SHARE = 0.2        # ... at least this share of that pair's calls
FIXED = 0.8            # ... and this share of them closed within 20% of their median time (a timeout)
MAX_BASE = 0.01        # ... with at most this share given up in the baseline
# Bars set before the first labelled run was read in full (30-11-2026), from what a timeout and
# retry is. Run 1 of the C program was looked at only to see the segments (1,875 calls closed
# 21-22 ms after their request, none before).
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\]')
RE_IP = re.compile(r'tot_len = (\d+),.*?saddr = \[ \[0\] = (\d+), \[1\] = (\d+), \[2\] = (\d+), \[3\] = (\d+) \], '
                   r'daddr = \[ \[0\] = (\d+), \[1\] = (\d+), \[2\] = (\d+), \[3\] = (\d+) \]')
RE_IHL = re.compile(r'ihl = (\d+)')
RE_TCP = re.compile(r'source_port = (\d+), dest_port = (\d+), seq = (\d+), ack_seq = \d+, data_offset = (\d+), '
                    r'.*?flags = 0x([0-9A-Fa-f]+)')


def read(lines):
    """(client, server, port) -> list of (request->close seconds or None if answered)"""
    conns = {}                                     # (client, cport, server, sport) -> state
    servers = set()                                # (addr, port) that answered a SYN
    seen = set()
    last, day = 0.0, 0.0
    for line in lines:
        if " net_dev_queue:" not in line:
            continue
        ip, tcp, ihl = RE_IP.search(line), RE_TCP.search(line), RE_IHL.search(line)
        if not ip or not tcp or not ihl:
            continue
        m = LINE.match(line)
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        tot = int(ip.group(1))
        s, d = ".".join(ip.groups()[1:5]), ".".join(ip.groups()[5:9])
        sp, dp, seq, off, fl = tcp.group(1), tcp.group(2), tcp.group(3), int(tcp.group(4)), int(tcp.group(5), 16)
        key = (s, sp, d, dp, seq, fl, tot)
        if key in seen:                            # the same segment on a second interface
            continue
        seen.add(key)
        pay = tot - int(ihl.group(1)) * 4 - off * 4
        if fl & 0x12 == 0x12:                      # SYN-ACK: s:sp is a server
            servers.add((s, sp))
            continue
        if (d, dp) in servers or ((s, sp) not in servers and int(dp) < int(sp)):
            c = conns.setdefault((s, sp, d, dp), {"req": None, "ans": False, "end": None})
            if pay > 0 and c["req"] is None:
                c["req"] = t
            if fl & 0x05 and c["end"] is None:     # FIN or RST from the client
                c["end"] = t
        else:
            c = conns.setdefault((d, dp, s, sp), {"req": None, "ans": False, "end": None})
            if pay > 0 and c["req"] is not None and c["end"] is None:
                c["ans"] = True
    out = defaultdict(list)
    for (cl, cp, sv, sp), c in conns.items():
        if c["req"] is None:
            continue
        gave = (not c["ans"]) and c["end"] is not None and c["end"] >= c["req"]
        out[(cl, sv, sp)].append(c["end"] - c["req"] if gave else None)
    return out


def summary(calls):
    gave = sorted(x for x in calls if x is not None)
    med = gave[len(gave) // 2] if gave else 0.0
    fixed = sum(abs(x - med) <= 0.2 * med for x in gave) / len(gave) if gave else 0.0
    return len(calls), len(gave), med, fixed


def report(fault, secs, base=None):
    rows = []
    for k, calls in fault.items():
        n, g, med, fixed = summary(calls)
        bn, bg = (summary(base[k])[:2] if base and k in base else (0, 0))
        rows.append((g / secs, k, n, g, med, fixed, bn, bg))
    rows.sort(reverse=True)
    print(f"{'client -> server':40s} {'calls':>6} {'gave up':>8} {'at (ms)':>8} {'fixed':>6} {'before':>9}")
    for rate, (cl, sv, sp), n, g, med, fixed, bn, bg in rows[:8]:
        print(f"{cl + ' -> ' + sv + ':' + sp:40s} {n:6d} {g:8d} {med * 1000:8.1f} {fixed:6.0%} {bg:4d}/{bn:<4d}")
    hit = [r for r in rows if r[0] >= MIN_RATE and r[3] >= MIN_SHARE * r[2] and r[5] >= FIXED
           and (r[6] == 0 or r[7] <= MAX_BASE * r[6])]
    bars = (f"the bars are {MIN_RATE} calls given up per second, {MIN_SHARE:.0%} of the calls, {FIXED:.0%} of them "
            f"at one time (within 20%), at most {MAX_BASE:.0%} given up in the baseline")
    if hit:
        rate, (cl, sv, sp), n, g, med, fixed, bn, bg = hit[0]
        print(f"VERDICT: A CLIENT GIVES UP ON ITS CALLS AT A FIXED TIME: {cl} closed {g} of {n} calls to {sv}:{sp} "
              f"({rate:.0f} per second) before any answer, {fixed:.0%} of them {med * 1000:.0f} ms after the request "
              f"(a timeout); {bg} of {bn} in the baseline")
    elif rows:
        rate, (cl, sv, sp), n, g, med, fixed, bn, bg = rows[0]
        print(f"VERDICT: NO CALLS GIVEN UP (most: {cl} -> {sv}:{sp} {g} of {n}, {fixed:.0%} at one time; {bars})")
    else:
        print(f"VERDICT: NO CALLS GIVEN UP (no TCP call in the slice; {bars})")
    return bool(hit)


def selftest():
    def seg(t, src, sp, dst, dp, flags, seq, pay):
        return (f'[10:00:{t:012.9f}] (+0.000000001) host net_dev_queue: {{ cpu_id = 1 }}, {{ pid = 1, tid = 1, '
                f'procname = "c" }}, {{ skbaddr = 0x1, len = 99, name = "lo", network_header_type = ( "ipv4" : container = 1 ), '
                f'network_header = {{ ipv4 = {{ version = 4, ihl = 5, tos = 0, tot_len = {40 + pay}, id = 1, frag_off = 0, '
                f'ttl = 64, protocol = 6, checksum = 1, saddr = [ [0] = {src[0]}, [1] = 0, [2] = 0, [3] = {src[1]} ], '
                f'daddr = [ [0] = {dst[0]}, [1] = 0, [2] = 0, [3] = {dst[1]} ], transport_header_type = '
                f'( "tcp" : container = 1 ), transport_header = {{ tcp = {{ source_port = {sp}, dest_port = {dp}, '
                f'seq = {seq}, ack_seq = 0, data_offset = 5, res1 = 0, flags = {flags}, window_size = 500 }} }} }} }} }}')
    C, S = (127, 1), (127, 1)
    def call(t, port, answer_after, close_after, kind="0x11"):
        out = [seg(t, C, port, S, 9100, "0x2", port, 0), seg(t + 0.0001, S, 9100, C, port, "0x12", 7, 0),
               seg(t + 0.0002, C, port, S, 9100, "0x18", port + 1, 50)]
        if answer_after is not None:
            out.append(seg(t + 0.0002 + answer_after, S, 9100, C, port, "0x18", 8, 60))
        out.append(seg(t + 0.0002 + close_after, C, port, S, 9100, kind, port + 51, 0))
        return out
    def run(n, answer_after, close_after, kind="0x14"):
        out = []
        for i in range(n):
            out += call(i * 0.03, 40000 + i * 2, answer_after, close_after, kind)
        return read(out)
    healthy = run(300, 0.0002, 0.001, "0x11")
    assert report(run(300, None, 0.021), 10, healthy)                          # timeout at 21 ms
    assert not report(run(300, 0.0002, 0.001, "0x11"), 10, healthy)           # answered, then closed
    assert not report(run(300, 0.030, 0.031, "0x11"), 10, healthy)            # slow but answered
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit(0)
    if len(sys.argv) not in (3, 4):
        sys.exit("usage: gave_up.py <fault_slice.txt> <secs> [baseline_slice.txt]")
    f, s = sys.argv[1], float(sys.argv[2])
    report(read(open(f, errors="replace")), s, read(open(sys.argv[3], errors="replace")) if len(sys.argv) == 4 else None)
