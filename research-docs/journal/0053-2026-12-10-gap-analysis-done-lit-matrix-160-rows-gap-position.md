# 0053 · note · Gap analysis done: lit-matrix (160 rows), gap, position, novelty risk medium

- **type:** note
- **date:** 2026-12-10T14:43-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

Matrix: research-docs/literature/lit-matrix.csv (160 rows, 14 columns incl. kernel_data, expert_procedure, held_out, selection). Analysis: research-docs/literature/gap-analysis.md; PLAN.md section 4 drafted. Counts: 0 of 45 agent papers use kernel data; 0 papers combine written procedures with kernel data; 4 measure procedure selection, none forces a wrong procedure; 11 of 45 agent papers use held-out data. Gap: no work gives an RCA agent per-problem procedures with tested decision tools on kernel traces and measures selection and missing/wrong procedures on held-out data. Closest: OScope (medium risk), PPD/DynamicSpotter (origin of the rule-hierarchy idea, medium), Self-Defining Operator (low-medium), TraceAssist (same lab, low). Contested: Free-to-Look and Cloud-OpsBench (procedures may not help): answered by free-agent, tools-only and optional-blueprint arms. Coverage limits: Semantic Scholar 429, DBLP blocked, systems venues via web search only.

**Why:** Stage 1 requires a stated gap before PLAN.md sections 1-3.

**Evidence:** research-docs/literature/gap-analysis.md; research-docs/literature/lit-matrix.csv
