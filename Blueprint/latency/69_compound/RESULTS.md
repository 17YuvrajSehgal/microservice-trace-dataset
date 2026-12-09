# Blueprint 69 results (tool only, 10-12-2026)

Tested on Trillium on its own v4 runs (controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), on the other 9 new problems' runs, and in the sweep of all 1079 runs (v2, v3, v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.

**Own fault runs found: 9 of 15** (c 3/3, go 3/3, java 0/3, node 3/3, python 0/3). **Healthy twins quiet: 5 of 5.** Reversed (the suspect slice as the baseline): quiet on 20 of 20. Other new runs that fired: 0 of 164.

**Sweep of all 1079 runs:** own fault runs 9/15 there, healthy twins fired 0, **other runs fired 0 of 1059**.

**Limit.** Java and Python: the CPU cap is found but the churn is not - the cap slows their connection rate below blueprint 45's bar (one cause hides the other). The two tools are blueprint 1's and 45's, unchanged.

| run | `compound_check.py` |
|---|---|
| c fault__r1 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| c fault__r2 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| c fault__r3 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| go fault__r1 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| go fault__r2 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| go fault__r3 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| java fault__r1 | NOT BOTH (only the CPU cap - blueprint 1) |
| java fault__r2 | NOT BOTH (only the CPU cap - blueprint 1) |
| java fault__r3 | NOT BOTH (only the CPU cap - blueprint 1) |
| node fault__r1 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| node fault__r2 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| node fault__r3 | TWO FAULTS AT ONCE: a CPU cap on a service AND a new connection for every call (both tools fire; see the two lines above) |
| python fault__r1 | NOT BOTH (only the CPU cap - blueprint 1) |
| python fault__r2 | NOT BOTH (only the CPU cap - blueprint 1) |
| python fault__r3 | NOT BOTH (only the CPU cap - blueprint 1) |
| c healthy__r1 | NOT BOTH (neither fires) |
| go healthy__r1 | NOT BOTH (neither fires) |
| java healthy__r1 | NOT BOTH (neither fires) |
| node healthy__r1 | NOT BOTH (neither fires) |
| python healthy__r1 | NOT BOTH (neither fires) |
