# 0072 · decision · RQ8 (AI authoring) and RQ9 (self-evolving) added; answers Q-006, Q-009, Q-011, Q-012 applied

- **type:** decision
- **date:** 2026-12-10T16:19-05:00
- **by:** claude
- **stage:** 2 Scope
- **engine:** 0.7.0

Q-014: both new parts go in this paper. Build steps that change blueprints or the agent moved before the final freeze: T0.2 compact modular format (non-inferiority check, 5 points), T0.3 authoring agent (leave-one-out on existing families), T0.4 self-evolution loop with a dual non-regression gate (ground truth stands in for engineer feedback). Old T0.2-T0.4 renumbered to T0.5-T0.7. T0.5: authoring agent drafts each new blueprint first, committed unchanged, then the expert finishes it and logs time. T0.6 held-out sized so T9.1 can split evolve/test. Evaluation: T8.1 AI draft vs expert vs no blueprint plus effort; T9.1 frozen vs evolved on test runs, plus a no-gate ablation. Q-011: T4.2 competing methods (TAMO-style classifier, SOP agent, free harness) adapted to our data. Q-009/Q-012: Ciena may be named; case study is T10.1; no card names, ticket ids, internal names or data. Total 24 tasks.

**Why:** Partner feedback (Q-006) asks for maintainable, AI-authored and self-improving blueprints; the user chose to include both in this paper.

**Options rejected:** Authoring here and self-evolving in a follow-up; both in a follow-up (rejected by the user).

**Evidence:** research-docs/PLAN.md sections 2, 3, 6
