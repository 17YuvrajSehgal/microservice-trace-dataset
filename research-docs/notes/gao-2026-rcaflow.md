# RCAFlow: troubleshooting documents turned into behavior-tree workflows that guide a multi-agent RCA system

## Citation

- **APA:** Gao, Y., Cai, Z., & Yang, B. (2026). RCAFlow: A Workflow-Informed Hierarchical Planning Multi-Agent System for Root Cause Analysis. In *The Fortieth AAAI Conference on Artificial Intelligence (AAAI-26)* (pp. 300–308). Association for the Advancement of Artificial Intelligence. (volume, issue and DOI to verify)
- **In-text:** (Gao et al., 2026)
- **PDF:** `research-docs/papers/round1/Gao_2026_RCAFlow.pdf`
- **Version:** Published proceedings version (AAAI-26 footer and copyright line on p. 300). Page numbers below are the printed proceedings pages 300–308. PDF page 1 = printed p. 300, PDF page 9 = printed p. 308.
- **Cite key:** gao2026rcaflow

```bibtex
@inproceedings{gao2026rcaflow,
  author    = {Gao, Yufei and Cai, Zhengong and Yang, Bowei},
  title     = {RCAFlow: A Workflow-Informed Hierarchical Planning Multi-Agent System for Root Cause Analysis},
  booktitle = {The Fortieth AAAI Conference on Artificial Intelligence (AAAI-26)},
  year      = {2026},
  pages     = {300--308},
  publisher = {Association for the Advancement of Artificial Intelligence},
  volume    = {},
  number    = {},
  doi       = {}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest "knowledge-guided RCA agent" to our blueprints in a top AI venue. It turns TSGs/SOPs into behavior-tree workflows (process + rules + tools), retrieves one by embedding similarity, and lets the agent generate missing tools as code. Use it in related work (knowledge-encoding line, next to Flow-of-Action) and in the discussion of why our blueprints are hand-written and tested, our tools fixed, and our selection measured. Its ablation "w/o K" is the same idea as our "no blueprint" condition.

## At a glance

| Item | Detail |
| --- | --- |
| Type | method (multi-agent LLM system) |
| Data source | OpenRCA benchmark (Xu et al. 2025): Bank, Market, Telecom datasets (p. 304) |
| Scope (country, system, domain) | Microservice / enterprise systems: banking, online retail, telecom database (p. 304). Metrics, logs, traces only. |
| Period | Not stated (OpenRCA data). Example task date March 25, 2021 (Fig. 1, p. 302) |
| Sample size (N, unit) | Not stated in the paper. The percentages fit 136 Bank, 148 Market, 51 Telecom queries (my back-calculation, e.g. 41.91% = 57/136), 335 total. To verify against OpenRCA. |
| Main method | LLM converts TSG/SOP fault rules into JSON behavior-tree workflows (Sequence/Selector/Parallel nodes, rules, tools); Planner retrieves a workflow by embedding similarity; Git-like branches isolate subtasks; Coordinator replans when confidence c ≤ θ; Executor runs given or LLM-generated Python tools; Analyzer summarizes outputs; Reflection stores lessons (pp. 302–305) |
| Evaluation (metric, baseline) | OpenRCA "Correct" (component + timestamp + reason all exact) and "Partial" (at least one element right). Baselines CoT, ReAct, RCA-agent, mABC, Flow-of-Action; backbones GPT-4o and DeepSeek-V3 (pp. 304–305) |
| Main finding (one line, with number) | Bank Correct 41.91% (GPT-4o) vs 27.94% for Flow-of-Action; removing the workflow knowledge base drops DeepSeek-V3 Bank Correct from 40.44% to 12.50% (pp. 305) |

## Section-by-section notes

### Abstract
- RCA in microservices is hard. Deep learning methods lack flexibility and interpretability. LLM agents help but face "expansive search spaces, intricate workflows, and entangled constraints" (p. 300).
- RCAFlow: (1) turns semi-structured documents into behavior-tree-style workflows, (2) Git-inspired branching for hierarchical subtasks with "path isolation", (3) state-aware execution with semantic analysis of tool results (p. 300).
- Evaluated on three OpenRCA datasets; claims it beats existing methods on all, and ablations support each module (p. 300).

### Introduction (pp. 300–301)
- Learning-based RCA (causal discovery, GNNs, fault localization) relies on fixed workflows or learned associations, so it adapts poorly to new failures (p. 300).
- LLM agents give traceable reasoning. Some use multi-agent designs; others retrieve historical incidents, TSGs or SOPs as knowledge (p. 300). The authors' critique: these follow "static flows" and do not adapt to intermediate feedback (p. 300).
- Second critique: ReAct-style agents put raw tool outputs into the reasoning chain. In multi-stage diagnosis this adds "low-level noise" and makes it hard to track which subtasks are done (pp. 300–301).
- Claim of novelty: "the first to integrate workflow structures and hierarchical planning into LLM-based RCA systems" (p. 301).
- Agents: Planner, Workflow Knowledge Base (WKB), Brancher, Coordinator, Executor (plus Analyzer). Each branch keeps its own workspace with its reasoning trajectory and results (p. 301).
- Four contributions: the framework; a workflow KB built by converting troubleshooting documents into behavior-tree processes "enriched with control logic and tool metadata"; Git-like branching; state of the art on OpenRCA (p. 301).

### Related Works (p. 301)
- LLM RCA agents: mABC (blockchain-style multi-agent voting), AgentFM (meta-agent over sub-agents). Problem left: big search space, poor tool choice (p. 301).
- Knowledge-guided line: Flow-of-Action (SOPs constrain the agent), ICL RCA and eARCO (KBs from TSGs and past incidents), Atlas (causal graphs from documentation). Authors say "RCA tasks are highly procedural and enriched with expert knowledge", so agents need not explore fully on their own, but existing methods use "static workflows" (p. 301).
- Hierarchical planning with LLMs: two-level planning/execution (AdaPlanner, ADaPT, RaDA, HRP). RCAFlow's twist: RCA subtasks have no clear completion boundary, so each subtask checks its own state and adjusts (p. 301).

### Method: Problem formulation (p. 302)
- System is a tuple (A, K, O, M, W): agents, structured knowledge base, input/output interface to logs/metrics/traces, memory, workspace. Task T is split into subtasks T1..Tn and a reasoning trajectory R is built (p. 302).

### Overview (p. 302)
- Three modules: Workflow-Informed Task Planning, Branch-Enhanced Hierarchical Coordinator, State-Aware Task Execution (p. 302).

### Workflow-Informed Task Planning (pp. 302–303)
- **Structured workflow definition.** K = (Kp, Kr, Kt), following FlowBench (Xiao et al. 2024) (pp. 302–303):
  - Kp, process: steps and order, as a Behavior Tree. Sequence (all children must succeed), Selector (first child that succeeds wins; "multi-strategy exploration"), Parallel (run together, combine by an aggregation condition; "multi-source data fusion") (p. 303).
  - Kr, conditions/rules: preconditions and exception handling per node. Fig. 1 example rules: "Global thresholds must be computed using the full KPI series before any time-based filtering" and "Available KPIs must be identified before querying specific KPI" (p. 302).
  - Kt, tools/data: atomic callable tools with standard APIs (p. 303).
- **Automated workflow generation.** An LLM reads TSG/SOP fault-diagnosis rules and writes JSON workflow graphs to a fixed schema. Nodes are tools or nested sub-workflows. It extracts preconditions, rules, dependencies, and runs "semantic validation" for consistency. It can invent names and descriptions for undocumented tools, which feeds dynamic code generation (p. 303). How the validation works is not described.
- **Reasoning plan generation.** For subtask Ti, the Planner searches the template library on module name and tag, ranks by embedding similarity, takes the best process template, and adapts each step to the task (Eq. 2). If all scores fall below threshold τ, it falls back to a curated set of "high-quality templates" plus the top-k matches as prompt context, and the LLM writes a new plan (p. 303). τ value and k are not reported.

### Branch-Enhanced Hierarchical Coordinator (pp. 303–304)
- **Git-inspired branch manager.** Each subtask gets its own branch with its own workspace files, plan, and metadata (timestamps, parent id). A global stack holds branches; the active one is on top. New branch = push + context switch; merge = pop, Coordinator summarizes the branch results into the parent workspace so the main path's memory "remains bounded" (p. 303). This is the context-isolation idea: child details stay out of the parent context.
- **Adaptive hierarchical coordinator.** Reads the plan step by step. If a step matches an existing process template, it opens a child branch. If not, it judges difficulty and may still open a branch. Simple steps get a tool directly (pp. 303–304).
- When a branch finishes, or a Selector step finishes, the system assigns a confidence score c. If c ≤ θ, the Planner adds steps or replans (p. 304). How c is computed is not stated (it appears to be an LLM self-rating; not confirmed in the text).
- **Reflection.** After the whole task, "In the case of failure", the system reviews result and trajectory and stores insights in memory Mr for later RCA runs (p. 304). The paper does not say how it knows a run failed (ground truth?) or whether Mr carries over between test queries.

### State-Aware Task Execution (p. 304)
- OpenRCA's combined logs, metrics and traces can "exceed 68GB" so raw data cannot go into the LLM context (p. 304). Same reason we use trace-analysis tools.
- Coordinator retrieves tools from Kt. If no tool fits, the LLM writes Python code, run by the Executor in an isolated Python environment (p. 304).
- **State-aware analyzer.** Data-processing results are written to the branch workspace as files. Analytical results are tied to metadata (service, container, failure type) and returned as structured summaries with key fields highlighted. It also computes counts like number of abnormal entries and percent anomalies to judge "task completeness" (p. 304). This is close to our verdict lines, but computed per call, not as a pass/fail rule.

### Experiments: setup (pp. 304–305)
- Datasets: OpenRCA Bank, Market, Telecom; "real-world enterprise systems" (p. 304). No query counts given.
- Metrics: Correct = all predicted root-cause elements (component, timestamp, reason) match exactly; Partial = at least one element right (p. 304).
- Baselines: mABC, Flow-of-Action, RCA-agent (OpenRCA's own agent), plus CoT and ReAct. Re-implemented by the authors; "results may exhibit slight deviations from the original implementations" (p. 305). "We provide each method with a fault rule knowledge base based on the RCA-agent to ensure fairness" (p. 305).
- Backbones: GPT-4o and DeepSeek-V3 (p. 305). Fig. 1 shows a Claude logo in the workflow-generation step (p. 302), but no Claude result is reported. Which LLM generated the workflows is not stated.
- Not reported: number of runs per query, temperature, seeds, cost, tokens, wall time, code release.

### Main results (p. 305)
- See Table 1 below. RCAFlow is best in all 12 cells. Bank Correct: 41.91% (GPT-4o) and 40.44% (DeepSeek-V3) vs Flow-of-Action 27.94% and 27.21% (p. 305).
- Market with DeepSeek-V3: 34.46% Correct / 49.32% Partial vs Flow-of-Action 24.32% / 34.46% (p. 305).

### Ablation study (pp. 305–306)
- Five variants on DeepSeek-V3 (p. 305): w/o K (no knowledge, LLM plans alone), w/o Planner (no retrieval and structured planning; raw task context to LLM), w/o Coordinator (no branches; linear chain-of-thought), w/o Analyzer (no summaries of tool output), w/o Reflection.
- Authors: removing K and the Coordinator gives the largest drops; Planner matters more than Reflection and Analyzer (p. 305). Note the text says "Removing Wi" where it seems to mean K (p. 305); a notation slip.

### Impact of threshold θ (p. 306)
- Bank dataset only. New metric APL = average diagnostic path length over samples that finish within a max path length (p. 306). Max length not given.
- Text says Correct "remains relatively stable" across θ, and in the same paragraph that it "exhibits a rise-then-fall pattern" (p. 306). Default θ = 0.90 (p. 306).

### Sensitivity analysis of workflow (p. 306)
- Initial workflow: they used "the original RCA-agent's fault-handling rules without introducing complex task templates or prior knowledge" (p. 306). Adding "additional SOPs and rules" improves Correct (Table 3).
- Workflow generation: authors admit the LLM "may struggle to produce accurate and effective workflows when handling complex TSGs" and that their experiments used "fault rules with relatively simple structures" (p. 306). They generated workflows three times per rule; Table 4 (p. 306).

### Conclusion (p. 306)
- Restates the design and "superior performance on the OpenRCA benchmark". No limitations or future-work section beyond the one line in workflow generation (p. 306).

### Acknowledgments and references (pp. 307–308)
- Funded by China's National Key R&D Program (No. 2024YFB4505900) and Meituan (p. 307). Reference list only; no appendix.

## Tables and figures explained

- **Figure 1 (p. 302), seen as image.** Top band: TSG and SOP documents go to an LLM that writes three boxes: Rules, Tools (e.g. `calculate_global_thresholds`, `filter_time_series`), and a Process in YAML-like form (`name: preprocess`, `type: sequence`, `tag`, `steps`). Middle: a run on the task "On March 25, 2021, between 09:00 and 09:30, there was a single failure observed in the system." Branches L1-1 (preprocess), L1-2 (anomaly detection, a Selector that stops early: "Goal completion. No need to fetch more p90 abnormal data. Merge!"), L1-3 (cpu_analyze, goal unfinished below θ, so it opens L2-1 and L2-2, generating new tools `calculate_threshold_exceedance` and `first_occurrence_timestamps`). Right: Memory (process, reflection "I/O waits cause CPU load to rise") and a workspace file tree per step. The figure is a single worked example; it shows the mechanism, not a result.
- **Table 1 (p. 305), seen as image.** Correct / Partial accuracy in percent.
  - GPT-4o, RCAFlow: Bank 41.91/57.35, Market 32.43/44.59, Telecom 45.10/56.86. Best baseline per Correct: Flow-of-Action 27.94 on Bank, mABC 26.35 on Market, Flow-of-Action 33.33 on Telecom.
  - DeepSeek-V3, RCAFlow: Bank 40.44/55.88, Market 34.46/49.32, Telecom 47.06/60.78. Best baselines: Flow-of-Action 27.21, 24.32; mABC 31.37 on Telecom.
  - Meaning: the gain over the best knowledge-guided baseline is about +9 to +14 points Correct. On Bank that is about 19 more correct queries out of ~136. On Telecom, +11.8 points is only 6 queries out of ~51, so the Telecom result rests on few cases. Plain CoT/ReAct/RCA-agent stay at 3–10% Correct, so the big jump is from "agent with knowledge" (mABC, FoA, RCAFlow at 21–47%) vs "agent without", which supports the general claim that encoded expert knowledge matters.
  - Even the best system is wrong on more than half the queries under the strict metric.
  - One cell cannot be a real fraction: DeepSeek-V3 CoT Telecom 4.92% (4.92% of 51 = 2.5 queries). Likely a typo for 3.92.
- **Table 2 (p. 305), seen as image.** Ablation, DeepSeek-V3, Correct %. Full: 40.44 / 34.36 / 47.06. w/o K: 12.50 / 10.14 / 15.69. w/o Planner: 29.41 / 25.68 / 39.22. w/o Coordinator: 25.00 / 27.45 / 27.45. w/o Analyzer: 34.56 / 30.41 / 43.14. w/o Reflection: 33.82 / 31.08 / 41.18.
  - Meaning: removing the knowledge base cuts Correct by about two thirds (40.44 to 12.50 on Bank), down to the level of RCA-agent with the same backbone (7.35, Table 1). That is the cleanest number in the paper for "knowledge in the prompt is most of the gain".
  - Problems: full Market is 34.36 here but 34.46 in Table 1, and 34.36% is not a whole number of ~148 queries. The w/o Coordinator Market value 27.45 is identical to the Telecom value and also not a whole fraction of ~148 (40.6 queries); it looks copied. On Market, w/o Coordinator (27.45) is better than w/o Planner (25.68), which contradicts the text that the Coordinator is among the largest drops.
  - Analyzer and Reflection removals cost 3–7 points, which on Telecom is 2–3 queries. With no repeats, these may be inside run-to-run noise (see Table 4).
- **Figure 2 (p. 306), seen as image.** Bank only, backbone not stated. Top: Correct vs θ, read from the plot: about 34.5 at θ=0.80, 40.4 at 0.85, 42.6 at 0.90, 37.5 at 0.95; the "no θ" dashed line is about 34.5. Bottom: APL about 6 at 0.80, 8 at 0.85, 11.8 at 0.90, 17.2 at 0.95; "no θ" about 6.
  - Meaning: replanning roughly doubles path length (6 to ~12 steps) for about +8 points Correct; θ=0.95 triples the length and loses 5 points. The 8-point swing contradicts "relatively stable". The best point (~42.6) does not match the default-θ Bank values in Table 1 (41.91 GPT-4o, 40.44 DeepSeek-V3). θ was tuned on Bank, the same data reported as test. Values read from a plot, so approximate.
- **Table 3 (p. 306), seen as image.** Correct, DeepSeek-V3. RCAFlow 40.44 / 34.36 / 47.06 vs "with few SOPs" 43.38 / 36.49 / 49.02. Gain +2.9, +2.1, +2.0 points, i.e. about 4, 3 and 1 queries. Smaller than the Test-1 to Test-2 spread in Table 4, so this is not shown to be a real effect. "Few SOPs" are not described.
- **Table 4 (p. 306), seen as image.** Bank Correct over three workflow-generation trials. GPT-4o 41.91 / 37.50 / 43.38; DeepSeek-V3 40.44 / 36.76 / 41.18. Spread is about 6 points (about 8 queries) for GPT-4o and 4.4 points for DeepSeek-V3. Authors call this "low variance". It is about half the gap to Flow-of-Action, so the main ranking likely holds, but the smaller ablation and SOP effects do not clearly beat this noise. Table 1 reports Test-1, not the mean.

## Key findings to cite (with page numbers)

- RCAFlow Bank Correct 41.91% (GPT-4o) and 40.44% (DeepSeek-V3) vs Flow-of-Action 27.94% and 27.21% (p. 305).
- Best Telecom Correct 47.06% and Partial 60.78% with DeepSeek-V3 (p. 305).
- Plain CoT/ReAct reach only 2.70–7.84% Correct across datasets and backbones (p. 305).
- Without the workflow knowledge base, DeepSeek-V3 Correct falls to 12.50 / 10.14 / 15.69 on Bank / Market / Telecom (p. 305).
- OpenRCA observability data can exceed 68 GB per anomaly-detection task set, beyond LLM context (p. 304).
- Default replanning threshold θ = 0.90 (p. 306); APL grows from ~6 to ~17 steps as θ goes from 0.80 to 0.95 (Fig. 2, p. 306, read from plot).
- Three workflow generations give Bank Correct 37.50–43.38% with GPT-4o (p. 306).
- Workflows were built from the RCA-agent fault-handling rules; complex TSGs are an admitted limitation (p. 306).

## Quotable sentences

> "RCAFlow transforms semi-structured documents into behavior tree-style workflows to support interpretable plan generation" (p. 300)

> "However, these methods rely on static flows, where agents follow predefined action sequences without adapting to intermediate feedback." (p. 300)

> "RCA tasks are highly procedural and enriched with expert knowledge, allowing agents to adapt efficiently under knowledge guidance without requiring full autonomous exploration." (p. 301)

> "the combined volume of logs, metrics, and traces can exceed 68GB, far beyond the context limits of current mainstream LLMs." (p. 304)

> "We provide each method with a fault rule knowledge base based on the RCA-agent to ensure fairness." (p. 305)

> "the system may struggle to produce accurate and effective workflows when handling complex TSGs—a limitation for future work. However, our experiments are conducted on fault rules with relatively simple structures." (p. 306)

## Methodology weaknesses and things glossed over

- **No held-out split; tuning on test data.** θ was tuned on Bank (p. 306) and Bank is then reported as a test result (p. 305). Workflows come from RCA-agent rules written for these same OpenRCA systems (p. 306). This is the leakage our frozen dev/test protocol is designed to avoid; we can say so.
- **Reflection memory may learn from test labels.** Reflection runs "in the case of failure" and stores insights for "subsequent RCA processes" (p. 304). Knowing a failure needs ground truth. If memory persists across test queries, later queries benefit from earlier labels. Not addressed.
- **Single run, no variance on the main table.** Table 4 shows ~6-point swings from workflow generation alone (p. 306). Agent sampling noise is not measured. Ablation gaps of 3–7 points (p. 305) and SOP gains of 2–3 points (p. 306) are inside that noise.
- **Number inconsistencies.** Market full score 34.46 (Table 1) vs 34.36 (Tables 2, 3); w/o Coordinator Market = Telecom = 27.45; CoT Telecom 4.92% is not a possible fraction of ~51 queries (pp. 305–306). Fig. 2 best point (~42.6) does not match Table 1 Bank values at the same θ (p. 306). Text says Correct is "stable" and "rise-then-fall" at once (p. 306).
- **Unspecified core mechanisms.** How confidence c is computed, values of τ and k, the max path length for APL, the "semantic validation" of workflows, and which LLM writes the workflows are not given (pp. 303–306).
- **Baselines re-implemented by the authors** with possible "slight deviations" (p. 305). Baselines got the RCA-agent rules, but probably not the behavior-tree form; so "knowledge format" and "architecture" are mixed in the comparison.
- **No cost.** No tokens, dollars, LLM calls or time, though branching and replanning (APL up to ~17 steps) likely costs much more than ReAct. A reviewer can fairly ask for cost; we report it.
- **Knowledge quality never stressed.** There is no wrong-workflow or misleading-workflow test. Only "no K" and "more SOPs". What happens when the retrieved workflow is wrong is unknown. Retrieval accuracy (did it pick the right template?) is not measured.
- **Dataset size and per-failure-type results not reported.** No breakdown by fault type, so we cannot see which faults the workflows help.
- **No code or workflow release** is mentioned, so results cannot be reproduced.
- **"First" claim** (p. 301) is strong given Flow-of-Action already uses SOP-guided multi-agent RCA; the new part is the behavior-tree form plus dynamic replanning.

## Open questions the paper leaves

- How often does the Planner retrieve the right workflow, and what happens when it retrieves a wrong one? — Yes, our selector accuracy and wrong-blueprint condition answer this directly for our domain.
- Do LLM-generated workflows from complex TSGs work at all? — Partly. Our blueprints are hand-written and validated on data; we could test LLM-drafted blueprints against hand-written ones as a side experiment.
- How much does the result depend on the knowledge being written for the same systems as the test data? — Yes, our held-out test set and cross-environment (Sock Shop, Train Ticket, controlled, industry line-card) runs can show transfer.
- What does it cost per query? — Yes, we report cost.
- Does reflection memory leak labels across test queries? — Not for us unless we add memory; we should state that our agent keeps no memory across runs.
- Does this work for kernel-level signals (scheduling, locks, I/O waits) that metrics/logs/traces hide? — Yes, that is our setting.

## How we can use it

- **Related-work sentence (draft):** "Knowledge-guided RCA agents encode troubleshooting guides and SOPs as structured procedures: Flow-of-Action constrains agents with SOPs (Pei et al., 2025), and RCAFlow converts fault rules into behavior-tree workflows that a planner retrieves and adapts, improving OpenRCA accuracy from 27.21% to 40.44% on the Bank system (Gao et al., 2026). These systems work on metrics, logs and application traces, generate their procedures with an LLM, and are evaluated on the data their rules were written for; our blueprints are written and validated against kernel traces, carry fixed tools with explicit verdict rules, and are evaluated on a frozen held-out test set."
- **Method to borrow:**
  - Their three-part knowledge split (process, rules, tools; p. 303) is a clean way to describe a blueprint's parts in our method section and to map our fields (mechanism, decision rule, procedure, tools) onto prior work.
  - The "w/o K" ablation design matches our no-blueprint condition; report ours in the same style so readers can compare.
  - APL (average path length, p. 306) is a cheap efficiency metric we could add next to cost (steps or tool calls per run).
  - Branch-style context isolation (child results summarized into the parent, p. 303) is a possible answer if our agent context grows too large on big traces.
- **Compare with our results:**
  - Their knowledge-on vs knowledge-off gap: 40.44 vs 12.50 Correct on Bank (about 3.2x) (p. 305). Compare with our correct-blueprint vs no-blueprint gap.
  - They have no wrong-knowledge condition; we do. This is a point of difference to stress.
  - Their variance across workflow generations (~4–6 points, p. 306) is a reference for how much run-to-run noise to expect; we should report our repeats.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer: "Blueprints are just SOPs/TSGs, already done by Flow-of-Action and RCAFlow." Answer: those use metrics/logs/traces, LLM-generated procedures, no wrong-knowledge test, no held-out split, no cost; ours are kernel-trace procedures with tested tools and verdict lines, a selector measured on its own, and a frozen test set.
  - Reviewer: "Why not generate blueprints automatically from documents like RCAFlow?" Answer: RCAFlow itself admits LLM generation struggles with complex TSGs (p. 306), and Table 4 shows generation adds ~6 points of noise. For kernel signals there are no TSGs to convert; the knowledge must be built and checked against traces.
  - Reviewer: "Your agent generates code, so the blueprint tools are not needed." RCAFlow lets the LLM write missing tools (p. 304) but never measures how often those tools are wrong. Our tools-only sweep gives that number for our tools.
  - IDs from PLAN.md: to verify (PLAN.md not read for this task).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link to the agentic RCA part. RCAFlow is a knowledge-guided RCA agent: expert documents become structured procedures plus tools, a planner retrieves one by similarity (like our selector), and tool outputs are summarized before reaching the LLM (like our verdict lines). It uses only metrics, logs and application traces from OpenRCA; there are no kernel traces. The Fig. 1 example reflection "I/O waits cause CPU load to rise" (p. 302) is exactly the kind of cause that kernel traces show directly and metrics only hint at. No other direct link to kernel tracing.

## To verify

- Proceedings volume, issue number and DOI (not printed in the PDF).
- Query counts per dataset (136 / 148 / 51) are my back-calculation from the percentages; check against OpenRCA (Xu et al. 2025).
- Whether code or workflows were released (not mentioned in the paper).
- Which backbone produced Figure 2, and why its best value differs from Table 1.
- Whether the Market 34.36 vs 34.46 and the duplicated 27.45 are typos (check any errata or arXiv version).

## Terms

- Behavior tree: a tree of control nodes (Sequence, Selector, Parallel) and action nodes that decides which steps run and in what order, first used in robotics and games.
- Sequence node: a behavior-tree node that runs its children in order and succeeds only if all succeed.
- Selector node: a behavior-tree node that tries its children in order and stops at the first one that succeeds.
- Parallel node: a behavior-tree node that runs its children at the same time and decides success by a combining rule.
- TSG (troubleshooting guide): a written document that tells on-call engineers how to diagnose a known kind of incident.
- SOP (standard operating procedure): a fixed, written list of steps that operators follow for a routine task or incident.
- OpenRCA: a public benchmark (ICLR 2025) of 335 failure queries from bank, retail and telecom systems with metrics, logs and traces, where an LLM must name the root-cause component, time and reason.
- Correct accuracy (OpenRCA): a query counts as solved only if all predicted root-cause elements (component, time, reason) match the label.
- Partial accuracy (OpenRCA): a query counts if at least one root-cause element is right.
- ReAct: an agent style where the LLM alternates between a reasoning step and a tool call, with tool outputs placed directly in its context.
- Hierarchical planning: splitting a task into sub-tasks, planned at a high level and then executed at a lower level, possibly several levels deep.
- Average Path Length (APL): the mean number of diagnostic steps per query, over queries that finish within a step limit.
- Embedding similarity retrieval: finding the most relevant stored item by comparing vector representations of the query and the stored texts.
- Ablation study: removing one part of a system at a time to see how much each part contributes.
