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
