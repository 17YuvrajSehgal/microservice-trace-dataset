# 0062 · decision · Order of work: T0.3 and T0.4 first, then one final freeze, then held-out and RQ tasks

- **type:** decision
- **date:** 2026-12-10T15:39-05:00
- **by:** claude
- **stage:** 2 Scope
- **engine:** 0.7.0

User decision: collect the 15 missing families (T0.3) and build their blueprints (T0.4) before any experiment, so the problem list and blueprint library are final. Then freeze the whole library once (final tagged version), then T0.1 held-out collection covering every problem in that library, T0.2 indexes, and T1-T8. No held-out run before the final freeze. This replaces two held-out campaigns (old blueprints now, new ones later) with one.

**Why:** One final library and one held-out set make the evaluation simpler and fairer.

**Options rejected:** Held-out for the existing v1.x blueprints first, new families in parallel (rejected: two held-out campaigns, two versions to report).

**Evidence:** research-docs/PLAN.md section 6 order note, T0.1, T0.3, T0.4
