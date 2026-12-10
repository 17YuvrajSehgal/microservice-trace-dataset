# 0073 · decision · Blueprint structure explainer for the supervisor; T0.2 widened to compartments and a knowledge graph

- **type:** decision
- **date:** 2026-12-10T16:27-05:00
- **by:** claude
- **stage:** 2 Scope
- **engine:** 0.7.0

Checked the code: all 75 blueprint.yaml files share 10 sections in six groups (identity, background, dependencies, procedure, report, limits); BLUEPRINT.md is generated from the yaml. Gaps against the supervisor's idea: problem_class is free text (64 values / 75); tools are copied per folder (585 files, 92 unique); links between blueprints are text, with handoffs in 13 only; no graph. Wrote research-docs/docs/blueprint-structure.md (what, how built, how organized, how the agent uses it, gaps, proposal, questions). Q-015 (supervisor) records her input; T0.2 starts only after it and now covers fixed categories, a shared tool library with declared event dependencies, structured links, and a generated knowledge graph.

**Why:** The supervisor suggested compartments without having seen the current structure; the format is locked once in T0.2, so her input must come first.

**Evidence:** research-docs/docs/blueprint-structure.md; Blueprint/latency/*/blueprint.yaml
