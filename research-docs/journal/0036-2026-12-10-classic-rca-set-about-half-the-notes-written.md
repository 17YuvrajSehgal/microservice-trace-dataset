# 0036 · note · Classic RCA set: about half the notes written

- **type:** note
- **date:** 2026-12-10T13:22-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

Notes so far: MicroRCA, Ahmed 2023, epsilon-Diagnosis, CIRCA, LEMMA-RCA, Nezha, RCD, LTTng 2006, DiagFusion, Dapper (others in progress; Pivot Tracing, ReAct, TRAIL, Which-Agent-Fails started). Baseline fit: epsilon-Diagnosis and RCD run on our Prometheus metrics with known windows (RCD on Sock Shop: top-1 about 0.36-0.41); CIRCA needs a call graph and metric mapping; MicroRCA and Nezha need traces or mesh latencies we only partly have; DiagFusion needs labelled training data. None reads kernel data, names the mechanism, or runs on v4 programs. LTTng 2006 overhead (about 2%) excludes a 9.5% syscall-heavy case: use our own VM numbers. Dapper p. 13 says app tracing shows where, not why, and kernel events would help.

**Why:** Track progress; baseline choice for the plan.

**Evidence:** research-docs/notes/ (new files)
