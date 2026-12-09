# Blueprint 72 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the suspect slice as the baseline): quiet on 20 of 20. Other new runs that fired: 0 of 164.

**Sweep of all 1079 runs:** own fault runs 12/15 there, healthy twins fired 0, **other runs fired 0 of 1059**.

**Limit.** In the sweep (which cuts no read events, for space) own runs 12/15: Python connects non-blocking, so only the collapse of its reads shows that nothing answers. The blueprint's event list includes reads.

| run | `conn_fail.py` |
|---|---|
| c fault__r1 | A CLIENT CONNECTS TO A WRONG ADDRESS: svc_c (pid 731425) tried 10.250.0.99:9100 44 times in 20 s (24 failed, 20 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 16020 to 116 |
| c fault__r2 | A CLIENT CONNECTS TO A WRONG ADDRESS: svc_c (pid 811353) tried 10.250.0.99:9100 52 times in 20 s (28 failed, 24 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 16020 to 132 |
| c fault__r3 | A CLIENT CONNECTS TO A WRONG ADDRESS: svc_c (pid 891117) tried 10.250.0.99:9100 48 times in 20 s (24 failed, 24 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 16020 to 123 |
| go fault__r1 | A CLIENT CONNECTS TO A WRONG ADDRESS: svc_go (pid 1087929) tried 10.250.0.99:9100 48 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 59226 to 76 |
| go fault__r2 | A CLIENT CONNECTS TO A WRONG ADDRESS: svc_go (pid 1102284) tried 10.250.0.99:9100 56 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 59171 to 82 |
| go fault__r3 | A CLIENT CONNECTS TO A WRONG ADDRESS: svc_go (pid 1116365) tried 10.250.0.99:9100 48 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 59244 to 70 |
| java fault__r1 | A CLIENT CONNECTS TO A WRONG ADDRESS: Thread-25075 (pid 1144500) tried 10.250.0.99:9100 56 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 64380 to 492 |
| java fault__r2 | A CLIENT CONNECTS TO A WRONG ADDRESS: Thread-24755 (pid 1226303) tried 10.250.0.99:9100 48 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 64380 to 476 |
| java fault__r3 | A CLIENT CONNECTS TO A WRONG ADDRESS: Service Thread (pid 1308602) tried 10.250.0.99:9100 56 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 64380 to 492 |
| node fault__r1 | A CLIENT CONNECTS TO A WRONG ADDRESS: node (pid 1903564) tried 10.250.0.99:9100 56 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 70834 to 197 |
| node fault__r2 | A CLIENT CONNECTS TO A WRONG ADDRESS: node (pid 1917026) tried 10.250.0.99:9100 56 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 68874 to 198 |
| node fault__r3 | A CLIENT CONNECTS TO A WRONG ADDRESS: node (pid 1930455) tried 10.250.0.99:9100 56 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 68750 to 190 |
| python fault__r1 | A CLIENT CONNECTS TO A WRONG ADDRESS: python3 (pid 1508958) tried 10.250.0.99:9100 56 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 16040 to 152 |
| python fault__r2 | A CLIENT CONNECTS TO A WRONG ADDRESS: python3 (pid 1601756) tried 10.250.0.99:9100 48 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 16038 to 136 |
| python fault__r3 | A CLIENT CONNECTS TO A WRONG ADDRESS: python3 (pid 1689361) tried 10.250.0.99:9100 56 times in 20 s (0 failed, 0 hung 1 s or more, none succeeded); before, it used another address on port 9100; its reads and writes fell from 16040 to 152 |
| c healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
| go healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
| java healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
| node healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
| python healthy__r1 | NO WRONG DESTINATION (the bars: 20+ refused at a destination not used before; or 5+ unanswered tries at a new address on a known port with the process's I/O down 5x) |
