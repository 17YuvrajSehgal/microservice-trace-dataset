# Plan: RCAStudio: Agentic Blueprints for Root Cause Analysis from observability data

Version 0 (draft). This file is locked after G2. To change it later, the user types `unlock plan`; the change then goes back to the supervisor.

## 1. Problem and motivation

When a service slows down, engineers must find the root cause. Today they use metrics, logs and request traces. Many performance problems leave these quiet: a CPU cap on one container, lock waits, scheduler starvation, memory reclaim, a full file-descriptor table. The cause is visible only at the operating-system level, in kernel events such as scheduler switches, futex waits and block I/O (`notes/giraldeau-2016.md`, `notes/sigelman-2010-dapper.md`). In practice, engineers read such traces by hand with visual tools and their own expertise (`notes/li-2022-enjoy-observability.md`).

LLM agents are now used for root-cause analysis, but they do worst exactly on these problems. On held-out faults below the service level they are right 2-4% of the time (`notes/beyond-fault-localization-2026.md`); they fail on OS-level and silent resource-cap problems (`notes/clark-2026-sregym.md`). A kernel trace of a few minutes holds millions of events, far more than an agent can read. Experts know which events to look at for each problem, but that knowledge is not written in a form an agent can use and test.

Written procedures help agents (`notes/flow-of-action-2025.md`, `notes/zhao-2026-oscope.md`), but it is disputed whether they beat a free agent (`notes/bi-2026-free-to-look.md`), and no work tests them on kernel data, on held-out runs, or when the procedure is wrong (section 4).

This matters now because kernel tracing is cheap enough to record (LTTng about 92 ns per event, `notes/gebai-2018-tracer-survey.md`), and industry already wants RCA tools that work on such traces: our industry partner's line-card traces are such a case.

## 2. Objective

Show that kernel-trace expertise can be written as per-problem blueprints (a procedure plus decision tools with a verdict), that an LLM agent guided by a blueprint, and by a selector that picks the blueprint, diagnoses performance problems more accurately than free agents and metric methods, and measure this honestly on held-out runs.

## 3. Research questions

- **RQ1 (tools):** How well do the blueprints' decision tools find their own problem in kernel traces, and how often do they fire on other problems and healthy runs? Measured per application and language, on development runs and on a held-out test set collected after the freeze. Includes transfer: do blueprints built on one application work unchanged on other applications and languages?
- **RQ2 (agent with blueprint):** Does giving the agent the correct blueprint improve diagnosis (problem type, culprit, time window, mechanism) compared with a free agent, a tools-only agent and an agent with blueprints as optional reading? Does the agent reject a wrong blueprint, and answer "normal" on healthy runs?
- **RQ3 (selector and end to end):** Can the selector pick the right blueprint, or "normal", when the problem is unknown? How much of the end-to-end error comes from selection versus from the agent? Does selector accuracy hold as the library grows (65 blueprints today, about 100 planned)?
- **RQ4 (where kernel traces matter):** On which problem types do kernel-trace blueprints succeed where metric baselines (BARO, NSigma, a fixed-threshold rule, a random floor) fail, and the other way round?
- **RQ5 (cost and stability):** What does a diagnosis cost (tokens, time, tool calls), and how stable are answers across repeated runs and two models (one API model, one open model)?
- **RQ6 (other data):** Does adding logs, metrics and source code to the kernel trace improve the diagnosis, and for which problem types does it help, not matter, or mislead?
- **RQ7 (other agents):** Do the blueprints work unchanged when a different agent uses them (for example GitHub Copilot through the RCA Studio MCP server), or are they tied to our agent?

Each RQ is answered on Sock Shop, Train Ticket and the controlled programs (C, Go, Java, Python, Node.js), reported per environment, with development and held-out numbers in separate columns (`Blueprint/EVALUATION-PROTOCOL.md`). The anonymised industry line-card traces serve as a case study for RQ1-RQ3 (Q-012).

**Data validity, reported with the dataset (not an RQ):** 677 injected faults were checked to take effect in the trace, and 893 of 895 development runs have no lost kernel events (Montreal presentation, 03-12-2026, p. 9). Held-out runs get the same two checks.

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
