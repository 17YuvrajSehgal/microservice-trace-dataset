# Plan: RCAStudio: Agentic Blueprints for Root Cause Analysis from observability data

Version 0 (draft). This file is locked after G2. To change it later, the user types `unlock plan`; the change then goes back to the supervisor.

## 1. Problem and motivation

(Plain words: what is the problem, who has it, why it matters now.)

## 2. Objective

(One or two sentences.)

## 3. Research questions

- **RQ1:** ...
- **RQ2:** ...

## 4. Position against prior work (gap)

Full analysis: `literature/gap-analysis.md`; one row per paper in `literature/lit-matrix.csv` (160 papers).

**What exists.** Written expert procedures help LLM agents do RCA: SOPs in Flow-of-Action (`notes/flow-of-action-2025.md`), workflows in RCAFlow (`notes/gao-2026-rcaflow.md`), troubleshooting guides in Nissist and StepFly (`notes/nissist-2024.md`, `notes/stepfly-2026.md`), SOP-guided OS failure diagnosis in OScope (`notes/zhao-2026-oscope.md`). Kernel traces explain waits that app telemetry cannot (`notes/giraldeau-2016.md`, `notes/depgraph-2020.md`, `notes/wperf-2018.md`). Expert rule hierarchies for performance problems go back to PPD (`notes/wert-2013-ppd.md`).

**What is missing.**
- None of the 45 agent papers in the corpus uses kernel event traces, and no paper combines written procedures with kernel data. Yet agents fail most on exactly the faults below the service tier: 4.1% on node and 2.1% on disk faults (`notes/beyond-fault-localization-2026.md`), host faults weakest (`notes/llmrca-2026.md`), OS and silent cgroup-cap problems (`notes/clark-2026-sregym.md`).
- Procedures are text the LLM reads; none comes with a tested decision tool that returns a verdict.
- Only 4 papers measure whether the right procedure was chosen, and none forces a wrong one (`notes/pan-2026-tsg-suggester.md`, `notes/dong-2026-skills-harmful.md`).
- Only 11 of the 45 agent papers evaluate on held-out data.
- Kernel-trace analysis work stops at a human reading a view (`notes/ekhlasi-2025-hybridrca.md`, `notes/resource-lifecycle-noise-detection.md`) or answers named-symptom questions on small programs (`notes/patel-2026-traceassist.md`, `notes/ezaz-2026-taaf.md`).

**Contested, and how we answer it.** "Free to Look" finds free agents beat SOP agents (`notes/bi-2026-free-to-look.md`), and Cloud-OpsBench finds SOPs help little (`notes/wang-2026-cloud-opsbench.md`). We test this directly: free agent on the raw trace, free agent with tools only, free agent with blueprints as optional reading, and the full system with correct, wrong and no blueprint, all with the same model and budget on held-out runs. Simple metric methods are strong on resource faults in our two apps (`notes/pham-2024-baro.md`, `notes/pham-2024-causal-rca-how-far.md`), so they are baselines, and we report where they fail.

**Gap.** No published work gives an RCA agent per-problem written procedures that come with tested decision tools on OS kernel traces, and measures on held-out data both whether the right procedure is chosen and what happens when it is missing or wrong.

**Our position.** Blueprints turn kernel-trace expertise into per-problem procedures with verdict tools. A selector picks the blueprint. A frozen dev/test protocol measures tools alone, the agent with correct, wrong and no blueprint, the selector, and end-to-end diagnosis against free-agent and metric baselines.

**Novelty risk.** Medium. The combination is new; each part is not. A reviewer could point to OScope (same problem area, SOP-guided), PPD/DynamicSpotter (same hierarchy of rules) and TraceAssist (same lab, LLM on LTTng traces). The paper must cite them as the closest work and claim the combination and the evaluation, not "procedures help". Search coverage limits: Semantic Scholar and DBLP were unavailable; systems venues were checked through web search only.

## 5. If this is a revision: reviewer comments to answer

| id | reviewer comment (short) | severity | our response | task |
|---|---|---|---|---|
| R1.1 | | | | T1.1 |

## 6. Sub-objectives (tasks)

Each RQ is broken into tasks. One task = one contract. Work happens one task at a time in stage 3.

### T1.1: (name)

- **Goal:** (the question this task answers)
- **Method:** (exactly how; data, tools, metric, baseline)
- **Evidence:** (what output proves it: table, figure, test, number)
- **Done when:** (a check anyone can run)
- **Files it may change (scope):** (e.g. `experiments/t1_1/*`, `paper/sections/method.tex`)

## 7. Venue and timeline

- **Target venue(s):** (from `/venue-check`)
- **Deadline:**
- **Supervisor check-ins:**
