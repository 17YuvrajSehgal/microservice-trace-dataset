# 0106 · major-change · Plan v3: T0.1 narrowed to ticket problems, 15 synthetic families parked as T0.8, T0.2 removed, T0.3 next

- **type:** major-change
- **date:** 2026-12-11T20:54-05:00
- **by:** claude
- **stage:** 2 Scope · task T0.1
- **engine:** 0.7.0

T0.1 now covers only the 10 problems from the partner's tickets (9 families + oom_kill setting), with its method written as collected (v4 controlled tier, 3 fault + 1 healthy per language, per-run checks, transfer + archive count). The 15 synthetic candidate families moved to a new parked task T0.8 (not dropped). T0.2 (new format, knowledge graph, shared tool library) removed. T0.3 (authoring agent) starts right after T0.1 and writes today's format; it drafts the new blueprints first, kept unchanged as the AI arm of RQ8. T0.4 adds the one optional lessons field it needs. RQ8 loses its format sub-question; T8.1 reports size only.

**Why:** Owner wanted blueprint work to start while collection runs (12-12-2026); the engine allows one task at a time and T0.1 also held 15 uncollected synthetic families, so T0.1 could not close for days. Supervisors asked to keep today's blueprint structure (Q-015), which removes the reason for T0.2. Owner decisions: Q-018 (park), Q-025 (agent drafts first), Q-026 (drop T0.2).

**Options rejected:** Drop the 15 families (rejected by owner: park instead). Hand-build the new blueprints now (rejected: no clean AI arm for RQ8). Keep T0.2 light, knowledge graph only (rejected by owner: drop).

**Evidence:** answers to Q-015, Q-018, Q-025, Q-026; RUNLOG batch 5 entries
