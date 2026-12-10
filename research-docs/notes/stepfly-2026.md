# StepFly: agentic troubleshooting guide (TSG) automation

## Citation

- **APA:** Mao, J., Li, L., Gao, Y., Peng, Z., He, S., Zhang, C., Qin, S., Khalid, S., Lin, Q., Rajmohan, S., Lanka, S., & Zhang, D. (2026). StepFly: Agentic troubleshooting guide automation for incident diagnosis. *Proceedings of the ACM on Software Engineering*, 3(FSE), Article FSE136. https://doi.org/10.1145/3808143
- **In-text:** (Mao et al., 2026)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/stepfly-2026/paper.pdf`
- **Version:** The PDF is arXiv:2510.10074v2 (21 Apr 2026), but it carries the final PACMSE/FSE 2026 layout (article FSE136, 23 pages, "Received 2026-01-23; accepted 2026-03-24", p. 1, p. 23). Page numbers FSE136:1 to FSE136:23 should match the published version. To verify against the ACM DL copy.
- **Cite key:** mao2026stepfly

```bibtex
@article{mao2026stepfly,
  author  = {Mao, Jiayi and Li, Liqun and Gao, Yanjie and Peng, Zegang and He, Shilin and Zhang, Chaoyun and Qin, Si and Khalid, Samia and Lin, Qingwei and Rajmohan, Saravan and Lanka, Sitaram and Zhang, Dongmei},
  title   = {StepFly: Agentic Troubleshooting Guide Automation for Incident Diagnosis},
  journal = {Proceedings of the ACM on Software Engineering},
  year    = {2026},
  volume  = {3},
  number  = {FSE},
  pages   = {FSE136:1--FSE136:23},
  doi     = {10.1145/3808143}
}
```

## Why it matters for our paper (2-4 lines)

This is the closest prior work on "expert procedure turned into an agent's plan". Microsoft SREs' troubleshooting guides (TSGs) are turned into an execution DAG plus query plugins, and a scheduler forces the LLM to follow the DAG. Our blueprints are the same idea (encoded expert diagnosis), but ours are written per problem type, carry their own trace-analysis tools with a verdict line, work on kernel traces, and need a selector because the problem is unknown. StepFly assumes the right TSG is already known. Use in: literature (expert-knowledge encoding), method (why a decision rule as a tool, why structure), and discussion (threats).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study + method/tool (FSE 2026 research paper) |
| Data source | Microsoft internal TSGs and past incidents; telemetry is service logs (Kusto/KQL), metrics, DevOps data (deployments, PRs) |
| Scope (country, system, domain) | Large online services at Microsoft; cloud incident management |
| Period | Not stated ("recent months", p. 4) |
| Sample size (N, unit) | Empirical study: 92 TSGs from 9 teams (p. 4). Evaluation: 15 TSGs, 80 real incidents (p. 14); 7 TSGs for parallelism (p. 17) |
| Main method | Offline: LLM extracts an execution DAG (JSON) and Query Preparation Plugins (QPPs) from each TSG. Online: scheduler walks the DAG, assigns each ready step to an executor (ReAct + CoT agent restricted to that step), shared key-value memory (MongoDB) holds tool data |
| Evaluation (metric, baseline) | Success rate (path AND conclusion match human label), latency, tokens; baselines ReAct and TaskWeaver; ablation without QPP; 4 LLMs; 3 runs each |
| Main finding (one line, with number) | 94.38% success on GPT-4.1 vs 80.0% TaskWeaver and 71.25% ReAct (Table 3, p. 16); parallel steps cut time 32.9% to 70.4% (p. 17) |

## Section-by-section notes

### Abstract

- Problem: manual TSG execution is slow and error-prone; LLM tools ignore TSG quality issues, complex control flow, data-heavy queries and parallelism (p. 1).
- Study of 92 real TSGs, then StepFly with three stages: (1) writing guide + TSG Mentor tool, (2) offline LLM extraction of execution DAGs and QPPs, (3) online DAG-guided scheduler-executor with memory (p. 1).
- Claims ~94% success on GPT-4.1 and 32.9% to 70.4% time cut on parallelizable TSGs. Code and sample data at github.com/microsoft/StepFly (p. 1).

### 1. Introduction

- TSG = unstructured document with procedures, decision points and best practices for one class of incidents (p. 2).
- Prior TSG agents (Nissist, LLexus, Flash) "treat TSGs as well-structured documentation with consistently high-quality" and use generic agent designs (p. 2).
- TSG Mentor issue detection: recall 0.78, precision 0.85, F1 0.81 (p. 2).
- Four execution challenges: complex control flow (branches, early stop), long templated queries, many data sources, slow sequential execution (p. 2).
- GPT-4.1-mini still reaches ~84% (p. 3).

### 2. Background

- 2.1: most incidents are raised by automated monitors; SREs follow a predefined TSG (p. 3).
- 2.2: each TSG step has (1) title, (2) description with commands/queries, (3) expected outcome, (4) flow-control logic. A TSG can end at several termination points; reaching one does not mean the issue is solved, it may mean "outside the TSG's scope" (p. 3).
- Fig. 1 (p. 4): a real availability-drop TSG. Step 1 queries top trending exception. Step 2 checks known issues. Step 3 (3.1 to 3.4) checks deployments, PRs, exception stack, correlation with changes, then suggests rollback. Step 4 (4.1, 4.2) gets availability of an upstream service and computes Pearson correlation; high correlation means transfer the ticket. Step 5 engages an SRE. Four termination points.
- Step 1 alone is a 51-line query with 11 parameters taken from the incident report (p. 4).

### 3. Empirical Study on TSGs

- 92 TSGs from 9 teams, chosen for: high incident frequency, high-traffic services, range of complexity (3 to 30 steps) (p. 4-5). Only TSGs that use common data (logs, metrics, DevOps) were kept, because special plugins are hard to authenticate and manage (p. 5). This is a selection toward easy-to-automate guides.
- **3.1 Characteristics.** Most TSGs ~3K tokens (GPT-4o tokenizer), outliers above 10K; most have 5-15 steps, up to 30 (p. 5). Finding 1: long, branchy documents are hard for LLMs to follow (p. 5).
- Parallelism: ~46% of TSGs have steps that could run at the same time. Categories (Fig. 2): Independent Paths 40.5%, Multiple Data Sources 28.6%, Multiple Analysis Types 26.2%, Loop Iterations 4.8% (p. 5). Finding 2 (p. 5).
- **3.2 Tool usage.** Log retrieval is the most used tool (Fig. 3c). Logs sit in a Kusto database queried with KQL (p. 6). Query templates are ~35.85% of a TSG's tokens; 405 templates total, 4.4 per TSG, mean 26.6 lines, max 109 lines (p. 6). The code interpreter is an "unstated but necessary" tool (p. 6).
- On-the-fly query generation errors: instruction drift (LLM rewrites the template), structural omissions, syntax errors (regex escapes) (p. 6). Finding 3 (p. 6).
- **3.3 Quality issues.** Four annotators (2 researchers, 2 SREs), calibrated on 10 pilot TSGs; each of 92 TSGs labelled by two people line by line; Cohen's kappa 0.78 overall, 0.85 on DI, 0.72 on CP; ~12% needed a third annotator (p. 7). Five categories (Table 1): Clarity and Precision 37.4%, Database Instruction 27.2%, Data Flow 20.4%, Presentation and Structure 9.9%, Control Flow 5.1% (p. 7). The detailed sub-taxonomy is "omitted due to space constraints" (p. 7). Finding 4: most TSGs are not ready for automation (p. 8).

### 4. The Proposed Approach

- Three stages: quality improvement (4.1), preprocessing (4.2-4.3), execution (4.4-4.5). First two offline, last online (p. 8, Fig. 5).
- **4.1 Quality improvement.** Writing guidelines with a per-step template (title, instructions, explicit next steps with conditions) and an issue checklist (p. 9). TSG Mentor = LLM prompt with guidelines, issue examples, sample TSGs; labels issues by Table 1 category, reformats the TSG, adds inline suggestions (p. 9). Evaluated leave-one-out on the 92 TSGs, with the 3 most similar TSGs (vector distance) as few-shot examples; a match = same category within ±5 lines; R 0.78, P 0.85, F1 0.81 (p. 9). TSGs must stay human-readable; they reject a pure DSL for this reason (p. 9).
- **4.2 Execution DAG (the TSG representation).** G = (V, E). Node = TSG step or sub-step, keeping the original numbering. Edge = transition named "edge_stepX_stepY", either conditional (Y/N on a key question) or unconditional. Added Start and End nodes (p. 9, Fig. 6 p. 10). Extracted by an LLM prompt into a "standardized JSON format"; per node: step number, one-sentence description, output edges with conditions (p. 9-10). TSG authors review the result (p. 10). Key design choice: the DAG is "lightweight", "supplementary metadata to the original documentation rather than a complete replacement" (p. 10). The executor still reads the full natural-language TSG. Contrast: Nissist builds a full knowledge graph; LLexus builds a self-contained executable workflow (p. 10).
- Note: the representation is NOT code. The decision logic stays in natural language; only control flow is formalised. The only code-like artefacts are the QPPs (query templates with parameters).
- **4.3 QPP extraction.** LLM extracts each KQL template and its placeholders (explicit like `{ring}` or implicit like "replace StartTime with the incident start") into a plugin. The agent calls `QPP1(..., ring='test', ...)` and gets a finished query, then passes it to the DB client plugin (p. 10-11, Fig. 7). So the LLM fills parameters, it does not write queries.
- **4.4 DAG-guided execution.** Four parts: Scheduler, Executors, Memory, Plugins (p. 11).
  - 4.4.1 Scheduler: event-driven, like MapReduce/Dryad/SEDA (p. 11). Each node and edge is unknown / enabled / disabled. After a node succeeds, outgoing edges are enabled if unconditional or the condition holds, else disabled. A node is enabled when all incoming edges are non-unknown and at least one is enabled. Stop at End or when nothing is enabled. Retries with a configurable limit; a failed node disables all outgoing edges (p. 11).
  - 4.4.2 Executor: an agent given the incident report, the full TSG text, the plugins, its own DAG node and edges, and the execution history. It is "explicitly restricted to a single, specified TSG step" and runs ReAct with CoT until success or failure; it then summarises and sets its outgoing edges enabled/disabled (p. 11). So the LLM decides each branch condition; the scheduler only enforces order. Executors are homogeneous, not specialised roles (p. 11).
  - 4.4.3 Plugins: KQL log retrieval, DevOps (deployments, code changes), metric retrieval by name and time window, Python code interpreter, plus the TSG's own QPPs (p. 12).
  - 4.4.4 Memory: key-value store in MongoDB; tools write data (DataFrames, arrays) to memory and return only a sample plus the key; the code interpreter reads by key (p. 12, Fig. 8).
- **4.5 Parallelized execution.** The scheduler can run independent enabled nodes on several executors. But TSGs do not state independence, so SREs rewrite a few sentences, e.g. "Now, proceed to Step 2" becomes "Now, start Step 2, Step 3.1, and Step 4.1, simultaneously", then the DAG is re-extracted (p. 13, Fig. 9). Fallback paths now go to Step 5; first conclusion ends the run (p. 13). Finding parallel opportunities was done by hand with SREs; automating it is future work (p. 13).

### 5. Experimentation

- 6,698 lines of Python excluding prompts; executors are separate processes (p. 13).
- **5.1 Datasets.** 15 TSGs from the 92, and 80 real incidents from one large production system; types: availability drops, latency, pipeline failures, request-volume anomalies; 3 to 28 steps, mean 9 (p. 14). All 15 TSGs were "comprehensively revised by experienced SREs following our quality guidelines" (p. 14). How the 80 incidents split across the 15 TSGs is not given.
- **5.2 RQs.** RQ1 preprocessing accuracy, RQ2 system performance vs baselines, RQ3 parallelism (p. 14).
- **5.3 RQ1.** DAG ground truth was "initially generated by an LLM and then corrected by experienced SREs" (p. 14). Node/edge P/R/F1; condition match judged by an LLM. 3 runs over 15 TSGs. Table 2: overall F1 94.89%, node F1 99.42%, edge F1 93.47% (precision 91.19%), condition accuracy 91.78% (p. 14). Edge errors = spurious added edges; condition errors = oversimplified conditions, which they say do not matter much because the TSG text is still given (p. 15). QPP: 86 templates x 3 runs = 258 extractions, 251 correct (97.3%); all 7 failures were escape-character mistakes. Success = manual review of a diff showing functional equivalence (p. 15).
- **5.4 RQ2.** Baselines ReAct and TaskWeaver (Planner + Code Interpreter), same system prompt and plugins as StepFly minus QPPs, on the same revised TSGs (p. 15). Variant StepFly w/o QPP. Four LLMs: GPT-4.1, GPT-4.1-mini, GPT-4o, Grok-3 (p. 15-16). Success = execution path AND diagnostic conclusion match the human label from the past incident (p. 16). Latency and tokens counted only on successful runs (p. 16).
  - Results in Table 3 (p. 16). ReAct fails by stopping mid-way (says it will proceed but calls no tool) and by wrong queries; TaskWeaver fails by executing wrong steps (p. 16).
  - Fig. 10: median time of StepFly = 88% of ReAct and 38% of TaskWeaver; median tokens = ~71% of ReAct and ~61% of TaskWeaver; ReAct token outliers come from raw data in the prompt (p. 17). Other models "yield similar results" but are not shown (p. 16).
- **5.5 RQ3.** 7 of 15 TSGs parallelizable; 2 to 5 executors; 3 runs per incident (p. 17). TSG6 243.36 s to 71.57 s (70.6%); TSG3 207.93 s to 61.59 s (70.4%); TSG7 32.9%; mean reduction with 5 executors 51.31% (p. 17). Time saturates at the DAG's maximum parallel width (3 for the example) (p. 17).
- **5.6 Case studies.** Case 1: in the example TSG ~72.7% of incidents end at Step 4.2 (dependent service), so running Step 4 in parallel finds it early and stops Steps 2-3 (p. 18). Case 2 (TSG6): one incident needs 9 queries, 127 KQL lines (11 to 27 per query); with QPPs each call needs 5-10 parameters. Returned data > 50KB but context < 2KB, a 96% cut; a 394-row (~25KB) result becomes schema + 3-row sample, under 200 tokens (p. 18).

### 6. Threats to Validity

- Heuristics come from a limited TSG corpus; other organisations write TSGs differently (p. 19).
- LLM non-determinism; mitigated by fixed model versions and temperature, and the DAG (p. 19). The actual temperature and model versions are not reported.
- External validity: frequently used TSGs in a controlled scope; may not hold for specialised procedures or human-judgement steps (p. 19).

### 7. Discussion

- Deployed prototype, auto-triggered by incidents; full action log posted to the incident channel (p. 19). Weekly use: hundreds of triggers, >170 monitors, >70 teams; "reduced the median incident mitigation time by ~34%" (p. 19). No method, baseline period or confound control given for this number.
- Extensibility: new domains only need new actions/plugins (p. 19).
- Safety: read-only diagnosis; SREs review before mitigation (p. 19).
- Parallel runs can waste tokens when an early branch would have stopped a sequential run; net token effect depends on the outcome distribution (p. 19-20).

### 8. Related Work

- LLM incident management: triage, RCA, Flow-of-Action (SOP-enhanced multi-agent RCA) is cited [24] (p. 20).
- TSG work: DeepRmd recommends TSGs; Nissist turns TSGs into knowledge graphs; AutoTSG (early query/command extraction and execution); Flash (ReAct agent with dynamic context injection); LLexus (TSG to self-contained executable workflow). Claim: none handle TSG quality and efficiency (p. 20).
- Agent frameworks: ReAct, AutoGPT, Toolformer; TaskWeaver and CodeAct keep data in the Python process (p. 20).

### 9. Conclusion and Future Work

- Future: create TSGs for new issues, maintain them, automate parallelization rewriting (p. 20).

### 10. Data Availability

- Code and "synthesized incident data" are public (p. 20). The real 80 incidents and the 92 TSGs are not public.

## Tables and figures explained

All figures and tables below were viewed as rendered page images (pages 5, 6, 7, 17, 18), except Figs. 1, 5, 6, 7, 8, 9, which are diagrams read from the text layer.

- **Fig. 2 (p. 5), parallelism categories.** Percentages are over the parallelizable TSGs, not all 92. My inference: 46% of 92 is ~42 TSGs, and 17/42 = 40.5%, 12/42 = 28.6%, 11/42 = 26.2%, 2/42 = 4.8% match exactly, so each TSG seems to get one category. The paper does not say this.
- **Fig. 3 (p. 6).** (a) Token counts peak near 2-3K tokens, long right tail to ~15K. (b) Steps peak at 5-10. (c) Tool usage: logs in nearly all TSGs (~95%), DevOps ~35%, code interpreter ~33%, metrics only ~12% (read from bars). So these TSGs are mostly log-query procedures; metrics are rare. (d) Share of tokens that are query templates, spread 0-90%, mean 35.85%.
- **Fig. 4 (p. 7), issue distribution.** The pie labels the database category "DB" while Table 1 says "DI". CP 37.4% is the biggest; CF only 5.1%. So most TSG problems are vague wording, not wrong flow.
- **Table 2 (p. 14), DAG extraction.** Nodes are almost perfect (F1 99.42%). Edges are weaker: precision 91.19% means about 1 in 11 extracted edges is wrong, mostly spurious. Std is under 1.3 points over 3 runs, so extraction is stable. Caveat: the ground truth started from LLM output, which favours agreement.
- **Table 3 (p. 16), success rates (%).** Units are percent of 80 incidents, mean ± std over 3 runs.

  | Model | ReAct | TaskWeaver | StepFly w/o QPP | StepFly |
  | --- | --- | --- | --- | --- |
  | GPT-4.1 | 71.25 | 80.0 | 91.88 | 94.38 |
  | GPT-4.1-mini | 61.25 | 68.12 | 73.75 | 84.38 |
  | GPT-4o | 66.88 | 72.5 | 81.88 | 92.5 |
  | Grok-3 | 72.5 | 80.62 | 85.62 | 88.75 |

  What it means: the paper's "~20%" and "~8%" gains are percentage points, not relative gains (GPT-4o: 92.5 vs 72.5 TaskWeaver; Grok-3: 88.75 vs 80.62) (p. 16). Most of the gain comes from the DAG scheduler, not QPPs: on GPT-4.1, TaskWeaver to StepFly w/o QPP is +11.9 points, QPP adds +2.5. QPP matters more for the weak model (+10.63 on GPT-4.1-mini). 94.38% of 80 is about 75.5 incidents, so ~4-5 failures per run. A std of 0.88 is less than one incident. With n = 80 and 3 runs, the Grok-3 gap of StepFly over w/o QPP (3.1 points, std 4.42) is within noise. No significance tests are reported.
- **Fig. 10 (p. 17), time and tokens.** Scatter of baseline vs StepFly per incident, GPT-4.1. Axes are "scaled for comparison only", so no absolute seconds or tokens are given. ReAct points sit close to the diagonal for time (median ratio 0.88); TaskWeaver points sit well above it. A few ReAct token outliers are 3-5x StepFly. Only successful runs are included, so each method is compared on a different subset of incidents.
- **Fig. 11 (p. 18), parallelism.** Bars per TSG for 1 to 5 executors. Gains are large only for TSG3 and TSG6 (bars fall from ~200 s to ~60-70 s). TSG1, TSG4, TSG5 drop from ~45-50 s to ~30 s and flatten at 2 executors. TSG7 is non-monotonic: lowest at 3 executors (~45 s) and back up to ~50 s at 5. So "32.9%" for TSG7 looks like the best level, not 5 executors. Also the TSG6 Para 1 bar reads about 225 s while the text says 243.36 s; I am not sure which is right.

## Key findings to cite (with page numbers)

- 92 TSGs from 9 Microsoft teams; mostly 5-15 steps, up to 30; ~3K tokens typical (p. 4-5).
- ~46% of TSGs have parallelizable steps (p. 5).
- Query templates: 405 in total, 4.4 per TSG, mean 26.6 lines, max 109; ~35.85% of TSG tokens (p. 6).
- TSG quality issues: CP 37.4%, DI 27.2%, DF 20.4%, PS 9.9%, CF 5.1%; kappa 0.78 (p. 7).
- TSG Mentor: P 0.85, R 0.78, F1 0.81 (p. 9).
- DAG extraction F1 94.89% overall; edges 93.47%; condition accuracy 91.78% (p. 14).
- QPP extraction 97.3% (251/258) (p. 15).
- StepFly success 94.38% (GPT-4.1) vs 80.0% TaskWeaver and 71.25% ReAct; 84.38% on GPT-4.1-mini (p. 16).
- StepFly median time 88% of ReAct, 38% of TaskWeaver; median tokens ~71% and ~61% (p. 17).
- Parallel execution: 32.9% to 70.6% time cut, mean 51.31% with 5 executors (p. 17).
- Memory: >50KB of query results represented in <2KB of context, 96% cut (p. 18).
- Deployment: median mitigation time down ~34% (p. 19).

## Quotable sentences

> "these efforts largely treat TSGs as well-structured documentation with consistently high-quality, and rely on generic agent designs" (p. 2)

> "This DAG focuses solely on the essential dependencies and conditional logic, serving as supplementary metadata to the original documentation rather than a complete replacement." (p. 10)

> "The Executor is explicitly restricted to a single, specified TSG step." (p. 11)

> "A TSG execution is classified as successful when both the agent's execution path and the diagnostic conclusion align with the ground truth human label." (p. 16)

> "reaching a termination point does not necessarily indicate issue resolution; it may also indicate that the problem lies outside the TSG's defined scope." (p. 3)

## Methodology weaknesses and things glossed over

- **TSG selection is assumed.** The scheduler "first locates the corresponding TSG" from the incident (p. 11). There is no evaluation of picking the right TSG, and no test with a wrong TSG. The hardest step (which procedure applies?) is outside the study.
- **All evaluated TSGs were revised by SREs first** (p. 14). Results are on cleaned documents. How much the revision itself contributes, or how StepFly does on raw TSGs, is never measured.
- **Baselines lack the structure by design.** ReAct and TaskWeaver get the same TSG text but no DAG, no QPP and no memory (p. 15). There is no ablation of memory alone or DAG alone; only QPP is ablated. TaskWeaver already has a planner, but no "TaskWeaver + DAG" control.
- **Small evaluation set.** 15 TSGs, 80 incidents, 3 runs (p. 14-15). The split of incidents per TSG is not given, so a few TSGs may dominate. No confidence intervals or tests.
- **No held-out split.** The guidelines and Mentor were built from the same 92 TSGs that contain the 15 evaluation TSGs (p. 4, p. 14). Prompts may have been tuned on the evaluation incidents; the paper does not say.
- **Ground truth for DAGs started from LLM output** (p. 14), then corrected. This anchors the label to the method's own style. Condition accuracy is judged by an LLM (p. 14), without a reported human check.
- **Success needs path + conclusion, but labels come from one past outcome.** For parallel runs, which path counts as correct is not explained.
- **Latency and tokens only on successful runs** (p. 16). Each method is measured on a different subset; failed runs, which can be the most expensive, are excluded. Fig. 10 axes are rescaled, so no absolute cost or dollar figure.
- **Parallel speedups lack a token cost measurement**; only discussed in words (p. 19-20).
- **Deployment number (~34% faster mitigation, p. 19)** has no method, period, baseline or control for other changes.
- **Reproducibility.** Temperature and exact model versions are not stated (p. 19). Real TSGs and incidents are private; only synthesized data is public (p. 20).
- **Data modality is narrow.** Logs dominate; metrics appear in ~12% of TSGs (Fig. 3c, p. 6). No traces of any kind. TSGs using "specialized plugins" were excluded (p. 5).
- **Minor inconsistencies.** "DB" vs "DI" label (Fig. 4 vs Table 1, p. 7); Fig. 11 TSG6 bar vs 243.36 s in text (p. 17-18); TSG7's 32.9% is not at 5 executors.

## Open questions the paper leaves

- How well does an agent pick the right TSG, and how bad is it when the TSG is wrong? Our selector and wrong-blueprint conditions answer this directly for our domain.
- How does StepFly do on unrevised TSGs? Partly answerable by us: we could test agent on rough vs polished blueprints.
- Does a DAG help when the decision at each node needs numeric analysis of raw, high-volume data (kernel traces) rather than a single KQL result? Our tools-with-verdict design is one answer.
- Can parallelization opportunities be found automatically? (p. 13, p. 20). Not our focus.
- How should procedures be created for new issue types? (p. 20). Our blueprint-writing process (evidence-first, calibrated on runs) is a partial answer.
- What is the token cost of parallel runs across a real outcome distribution? Not our focus.

## How we can use it

- **Related-work sentence (draft):** "StepFly (Mao et al., 2026) turns Microsoft troubleshooting guides into an execution DAG and query plugins and forces an LLM to follow the DAG step by step, reaching 94% success on 80 incidents. It assumes the right guide is known and works on log queries. Our blueprints instead encode a per-problem diagnosis with its own kernel-trace tools and a decision rule that returns a verdict, and a selector chooses the blueprint when the problem is unknown."
- **Representation contrast (precise):** StepFly = natural-language TSG + JSON DAG of steps (nodes, Y/N conditional edges) + parameterised KQL templates (QPPs). Decision conditions are judged by the LLM executor from text. Ours = structured blueprint (root cause, mechanism, signal, decision rule) where the decision rule is code that prints a verdict. So our decision is deterministic given the trace; theirs is LLM-judged per edge. This is a clear, defensible difference to state.
- **Method to borrow:**
  - Their two-part success metric (path and conclusion both correct, p. 16). We could score whether the agent ran the blueprint's procedure, not only the final label.
  - QPP idea = parameterised tools instead of free query writing. Our blueprint tools already do this; cite StepFly's QPP ablation (+2.5 to +10.63 points, larger for weak models) as outside evidence that fixed tools help small models.
  - Memory pattern: tool returns schema + small sample + key, not raw data (p. 12, p. 18). Relevant for large trace outputs; check our tools stay compact.
  - Report results across several LLMs including a small one (they used 4).
- **Compare with our results:** Their DAG-vs-no-DAG gap (TaskWeaver 80.0 to 91.88 on GPT-4.1) is like our "correct blueprint vs no blueprint" gap. We can say whether our gap is bigger or smaller, with the caveat that tasks differ.
- **Weakness or reviewer comment of ours it helps fix:** (no PLAN.md ids given to me; to map later)
  - Reviewers may say "blueprints are just TSGs/SOPs; StepFly already did this." Answer: we add the selector (they assume the TSG), wrong-blueprint tests (they have none), executable decision rules, kernel-trace modality, and a held-out test set (they have none).
  - Reviewers may also ask, based on StepFly, why we have no structured control flow (DAG) or parallel steps. We should say why a blueprint's procedure is short enough not to need a DAG, or show the agent follows it.
  - StepFly's weaknesses we must avoid: report cost on all runs not just successes, state temperature/model versions, give significance or CIs, and report per-problem counts.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to agentic RCA: encoding expert diagnostic procedures for an LLM agent, and enforcing their order. This is the same problem space as our blueprints.
- Observability data: logs (KQL), metrics, DevOps change data. No distributed traces and no kernel traces. Performance incidents are present (latency issues, availability drops) but diagnosis stays at service level (which exception, which deployment, which upstream service), not resource or OS level.
- No link to kernel tracing itself.

## To verify

- Final page range and article details in the ACM Digital Library (PACMSE Vol. 3, FSE, Article FSE136, DOI 10.1145/3808143) since the PDF is the arXiv v2 copy.
- Whether "32.9%" for TSG7 is at 3 executors (Fig. 11 suggests so) and whether TSG6 sequential is 243.36 s or ~225 s as the bar shows.
- Whether Fig. 2 percentages are over ~42 parallelizable TSGs (my inference).
- What the public repo's "synthesized incident data" contains.

## Terms

- Troubleshooting guide (TSG): a written, step-by-step document that tells on-call engineers how to diagnose one class of incident.
- SRE (site reliability engineer): an engineer who keeps online services running and handles incidents.
- Incident management (IcM): the process of detecting, diagnosing and fixing live service problems.
- Execution DAG: a directed acyclic graph where each node is a TSG step and each edge is a possibly conditional move to the next step.
- Conditional edge: a DAG edge that is followed only if a yes/no question about the step's result is answered a certain way.
- Query Preparation Plugin (QPP): a tool built from a query template in the TSG that fills in parameters and returns a ready-to-run query.
- KQL (Kusto Query Language): Microsoft's query language for its log and telemetry database (Kusto / Azure Data Explorer).
- Scheduler-executor architecture: one controller decides which steps are ready and hands each to a worker agent that does only that step.
- ReAct: an agent loop that alternates reasoning ("thought"), a tool call ("action") and reading the result ("observation").
- TaskWeaver: a Microsoft agent framework with a planner agent and a code-interpreter agent that keeps data inside a Python process.
- Chain-of-thought (CoT): prompting the model to write out reasoning steps before answering.
- Cohen's kappa: a score of how much two annotators agree beyond chance; 0.6-0.8 is "substantial", above 0.8 "almost perfect".
- Leave-one-out evaluation: test on each item in turn while using all other items as examples or training data.
- Few-shot examples: a small number of worked examples placed in the prompt to guide the model.
- Termination point: a step where the TSG ends, either with a conclusion or with "outside this guide's scope".
