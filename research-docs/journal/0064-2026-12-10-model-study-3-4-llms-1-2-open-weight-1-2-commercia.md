# 0064 · decision · Model study: 3-4 LLMs (1-2 open-weight, 1-2 commercial); T5.3 added, RQ5 widened

- **type:** decision
- **date:** 2026-12-10T15:58-05:00
- **by:** claude
- **stage:** 2 Scope
- **engine:** 0.7.0

User asked to test the agent on at least 3-4 models to see whether it performs equally well. RQ5 now covers model dependence and whether blueprints narrow the gap between models. T5.3: models chosen and recorded before the runs (exact version, settings); same frozen agent, prompts, tools, budgets and run lists; T2.1 arms and T3.1 end to end on held-out runs, 3 repeats each; 'equally well' pre-defined as end-to-end accuracy within 5 points by a paired equivalence test. T5.2 now covers repeats on the primary model. This supersedes Q-005 (one API + one open model).

**Why:** A result that holds on one model only is weak; reviewers expect several models, and an open-weight model makes the work reproducible.

**Evidence:** research-docs/PLAN.md RQ5, T5.2, T5.3
