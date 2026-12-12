# 0119 · major-change · Plan v5: new task T0.9, tools that hold on machines they were not built on

- **type:** major-change
- **date:** 2026-12-11T21:48-05:00
- **by:** claude
- **stage:** 2 Scope · task T0.1
- **engine:** 0.7.0

New task T0.9 before T0.5's freeze: classify all tool thresholds; tools read machine facts from the trace and state hardware-tied bars per core or relative to the run's baseline; INCONCLUSIVE when an event is missing; METHOD.md rule that an absolute bar needs a reason; a portability set on 2 other VM shapes (development data) and only bars that break there are changed, with sweeps rerun. T0.5 new tools follow the rule and its freeze waits for T0.9. T0.6 held-out includes a machine shape never used in development. RQ1 asks about machines; T1.1 reports per machine shape.

**Why:** Owner, 12-12-2026: 'our RCA tools, agent should not get affected by the machine configuration ... our work will look very poor in real world scenarios'. Measured: about 129 of about 174 thresholds are absolute; all development runs on one VM shape. Q-029: full fix.

**Options rejected:** Evaluate only on other machines (rejected: weak field results likely). New tools only (rejected: the 75 existing tools stay tied to one shape).

**Evidence:** answer to Q-029; grep of named constants in Blueprint/latency/*/tools/*.py
