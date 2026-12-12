# 0114 · major-change · Plan v4: T0.8 un-parked and widened with 9 kernel-level problems; runs as a side task next to T0.3; target about 100 blueprints

- **type:** major-change
- **date:** 2026-12-11T21:22-05:00
- **by:** claude
- **stage:** 2 Scope · task T0.1
- **engine:** 0.7.0

T0.8 now collects the 15 synthetic candidate families plus nine kernel-level problems from a web search (candidate list section J: mmap lock contention, allocator trim storm, memory.high throttling, direct reclaim stalls, accept thundering herd, inotify watch limit, UDP receive buffer drops, tracer attached, file lock contention). Target about 100 blueprints before the T0.5 freeze; expected losses written before collecting (A7, H5 likely blocked; E2 covered by short_timeout; E14 no kernel signal; about 1 in 6 may fail the evidence step); no family kept just to reach the number. Method adds a kernel-event check per family before collecting. T0.8 runs as the side task next to T0.3, using a new engine option (side task, engine commit 9d18f30).

**Why:** Owner, 12-12-2026: 'let's unpark the synthetic families as well, i want to make it 100 before i freeze everything; you can also do a websearch to find other kernel related problems'. Q-027: all 9 added. Q-028: side by side.

**Options rejected:** Add 5-6 only (rejected: no margin for failures). Collection first, then authoring (rejected: days of waiting). Authoring first with idle VMs (rejected).

**Evidence:** answers to Q-027, Q-028; Blueprint/latency/CANDIDATE-PROBLEMS.md section J
