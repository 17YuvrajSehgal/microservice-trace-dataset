# 0099 · deviation · Deadlock blueprint (14) evidence line: user edits a frozen v1.2 file

- **type:** deviation
- **date:** 2026-12-11T13:37-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.1
- **engine:** 0.7.0

Walked the user through the blueprint method (METHOD.md steps 1-3) using 14_deadlock. Found that the evidence: field names only the futex events, while FEV and futex_hang.py also need sched_process_fork/exit (thread birth times). User chose to edit blueprint.yaml by hand; I re-rendered BLUEPRINT.md (bp_render.py) and bp_check.py printed ok. Outside T0.1 scope, and the files are frozen in blueprints-v1.2: the change is text only (tool, bars, agent steps unchanged) and belongs to the next version, to be noted in EVALUATION-PROTOCOL.md section 9. The 10 changed files under dataset/preparation/v4/ were not made in this session.

**Why:** The evidence line should list every event the tool reads, or the blueprint fails silently on a trace without fork/exit.

**Evidence:** git diff Blueprint/latency/14_deadlock/; bp_check.py: ok 14_deadlock
