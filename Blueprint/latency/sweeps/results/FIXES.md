# Fixes after the tools 33-64 sweep (30-11-2026)

The sweep (`tools33_64_summary_*`) ran every tool on all 895 runs with one fixed window per run
(baseline from injection - 40 s, suspect from injection + 30 s; 60 s slices from - 70 s and + 20 s).
Each fix below is checked first on the saved verdict lines (a strong sign, not proof: only each
run's last VERDICT line was kept), then by a re-test on fresh slices of the runs it touches.

| tool | false alarms before | cause | fix | simulated after | re-tested |
|---|---|---|---|---|---|
| 50 `call_fanout` | 160 (24 problems) | the 1.35x rule (fitted on 6 v2 N+1 runs) passes the natural 1.4x drift of Java -> MongoDB calls per request, and fractions of a call (0.2 -> 0.3 to the span collector, 0.0 -> 0.1 to the v4 noise server) | blueprint 50's copy only: base rule 2.0x, both rules need 0.5 more calls per request | 0 false alarms, own 5/5 | no |
| 36 `cpu_runs` (and 38's identical copy) | 113 (12 problems) | mostly REAL CPU stretches of a program that started at injection in its own container (stress-ng in anomaly_cpu/noisy_neighbor, the Python loops of priority_inversion/resource_abuse): a CPU hog, not a loop in a service. Also: host-namespace processes were one group, so v4 stretches were named after the noise generator (`curl`) | report only a program that already ran in the baseline (a new one is a NOTE); host processes grouped one by one | to be re-tested (presence in the baseline is not in the saved verdicts) | no |
LIMIT 36: misses all 15 v4 spin_loop runs - the v4 program busy-waits 2 ms per request, under the 5 ms stretch bar; lowering it would catch ordinary 2 ms computation everywhere. Not changed.
| 42 `new_programs` | 105 (25 problems) | a container that starts or restarts gets a NEW pid namespace, so all its programs look new (Train Ticket's front-end: docker-entrypoint.sh, npm, node; Sock Shop java.sh/java killed by a memory cap) | optional 3rd input: a baseline slice with any events; a namespace absent from it is a NOTE (container started), not a verdict. The sweep passes the 10 s baseline slice | to be re-tested | no |
| 63 `db_waits` | 87 (31 problems) | 65 were background daemons with 5-6 long waits in 20 s (containerd-shim, rsyslog); 22 were ONE fixed timeout (connection pool 10 s, a load generator's 5 s timeout during an outage, rt_hog 0.8 s) | MIN_LONG 5 -> 20, ON_GRID 0.8 -> 0.9, and a LADDER: waits at 1x, 2x and 3x the unit (a retried transaction caught again by the deadlock detector) | 0 false alarms, own 6/6 | no |
