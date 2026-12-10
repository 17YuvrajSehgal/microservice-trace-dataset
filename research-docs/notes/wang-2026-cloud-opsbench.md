# Cloud-OpsBench: a reproducible benchmark for agentic RCA in cloud systems

## Citation

- **APA:** Wang, Y., Yu, G., Huang, H., Huang, Y., Wang, Z., Chen, P., & Lyu, M. R. (2026). Cloud-OpsBench: A Reproducible Benchmark for Agentic Root Cause Analysis in Cloud Systems. arXiv preprint arXiv:2603.00468v3. (Venue not printed; see "To verify".)
- **In-text:** (Wang et al., 2026)
- **PDF:** `research-docs/papers/round1/Wang_2026_CloudOpsBench.pdf`
- **Version:** preprint. arXiv:2603.00468v3 [cs.SE], dated 6 Nov 2026 (p. 1). The PDF uses an ACM journal template with placeholders ("Vol. 1, No. 1", DOI "10.1145/nnnnnnn.nnnnnnn", p. 1), so it is a submitted or accepted version without a final venue. Page numbers may change in the published version.
- **Cite key:** wang2026cloudopsbench

```bibtex
@misc{wang2026cloudopsbench,
  author  = {Yilun Wang and Guangba Yu and Haiyu Huang and Yujie Huang and Zirui Wang and Pengfei Chen and Michael R. Lyu},
  title   = {Cloud-OpsBench: A Reproducible Benchmark for Agentic Root Cause Analysis in Cloud Systems},
  year    = {2026},
  eprint  = {2603.00468},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {Version v3, 6 Nov 2026. Venue and DOI not final (to verify)}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest benchmark to our evaluation design: interactive tool-using RCA agents on microservices (TrainTicket is one of our two apps), with a frozen per-case evidence store so all agents see the same incident. Its main new idea is scoring the agent's *evidence process* (milestones, AND/OR completion, order, efficiency), not only the final label. We can use it in related work, borrow its process metrics for our blueprint "evidence" sections, and expect reviewers to ask why we do not report evidence closure. It uses no kernel traces and no distributed traces, which is our gap.

## At a glance

| Item | Detail |
| --- | --- |
| Type | benchmark / tool + empirical evaluation of LLM agents |
| Data source | Faults injected into a 4-node Kubernetes v1.31 testbed on Huawei Cloud (8 vCPU, 16 GiB per node), Prometheus + Istio metrics, Kubernetes API objects and logs, source code (p. 8) |
| Scope (country, system, domain) | Kubernetes cloud-native systems; OnlineBoutique (11 services) and TrainTicket (41 services) (p. 8) |
| Period | Not stated |
| Sample size (N, unit) | 754 fault cases, 57 fault types, 8 categories (p. 2, p. 8); 800 candidate plans, 46 rejected (p. 9) |
| Main method | Live fault realization + runtime verification, then "state snapshot": pre-run all 12 tools on all valid arguments, store responses in JSON, replay them to agents (p. 9-10). Process ground truth = milestone evidence graph per case (p. 10-13) |
| Evaluation (metric, baseline) | Outcome: CA, FA, JRA. Process: MC, EOC, ECR, EE, RAR, Steps, Tokens (p. 13-14). 11 LLMs under one ReAct scaffold; ICL vs SOP experience reuse; ReAct / Plan-and-Execute / Reflection / Codex / OpenCode (p. 13, 18-20) |
| Main finding (one line, with number) | Correct answer often without complete evidence: GPT-5 is right with incomplete evidence in 33.1% (OB) and 29.4% (TT) of cases (p. 1, p. 17) |

## Section-by-section notes

### Abstract

- 754 runtime-verified cases, 57 fault types, two workloads, application and Kubernetes platform layers (p. 1).
- Each fault is captured as a state snapshot and replayed through "standard diagnostic interfaces" (p. 1).
- Eleven LLMs. Best JRA 0.78 on OnlineBoutique (OB) and 0.68 on TrainTicket (TT) (p. 1).
- Headline: final-answer accuracy alone cannot show whether the agent "has traced the failure and collected the evidence needed to confirm its root cause" (p. 1).

### 1. Introduction

- Two existing benchmark styles. Static telemetry benchmarks are repeatable but give no system-facing interaction. Live testbeds give interaction, but the same injected fault "may differ in severity, duration, or affected scope across runs" (p. 2). So two agents in two live runs face different incidents.
- Both styles score only the final answer (p. 2).
- Mean JRA across 11 models: 0.59 (OB), 0.49 (TT) (p. 2).
- With GLM-5.1 fixed, different harnesses give similar accuracy but very different evidence closure and token cost (p. 2).
- Four contributions: runtime-verified benchmark; decoupling fault realization from evaluation; process evaluation with milestone graphs; experiments (p. 3).
- Table 1 (p. 3) positions it against LogHub, RCAEval, TimeSeriesBench, Nezha, OpenRCA (static) and AIOpsArena, AIOpsLab, ITBench, SREGym, ORCA-bench (live). Only Cloud-OpsBench gets a check on all three gaps. Footnote 3 already limits the "interaction" check to "supported tool queries" (p. 3).

### 2. Motivation

- 2.1: RCA in Kubernetes spans code, deployment specs, runtime config, dependencies, infra state (p. 3). Two agents can give the same label with very different evidence support (p. 4). Knowledge (API semantics, troubleshooting guides) can be given as a controlled input, but the diagnosis "must still be grounded in case-specific observations returned by tools" (p. 4).
- Gap 1 (static, p. 4-5): example TrainTicket DBReadOnly. In a static corpus the model searches logs offline. It is never tested on whether, from a "payment failure" query, it knows to look up dependencies of ts-payment-service, pick ts-order-service, and read its logs.
- Gap 2 (live variability, p. 5): realized impact depends on workload, scheduling, retries. Repeated trials estimate variance but "do not guarantee identical tool observations across agents" (p. 5). Live evaluation lifecycle cost grows multiplicatively with cases x agents x configs (p. 5).
- Gap 3 (outcome-only, p. 5): a "construct validity" gap. Process measures should be over "the observable tool-mediated investigation rather than the agent's self-reported reasoning" (p. 5).
- Requirements R1 system-facing evidence acquisition, R2 matched and reusable incident evidence, R3 process evaluation beyond one reference trajectory (p. 5-6). Scope is read-only investigation, not remediation (p. 6).

### 3. Cloud-OpsBench

#### 3.1 Design philosophy and task formulation

- Snapshot = resource, config, topology and component state after verification, plus timestamped events, logs and metrics from the window between pre-injection baseline and manifestation verification (p. 6).
- They say this keeps the real noise of the incident but removes "evaluation-time environmental nondeterminism" (p. 6).
- Episode: agent gets user query U, tool specs, and the allowed component and fault-type labels (a closed label set). It returns only (component, fault type). Trajectory of (tool call, observation) pairs is recorded (p. 7). The snapshot repository is not directly exposed to the agent (p. 7).

#### 3.2 Phase 1: fault knowledge base

- Sources: Kubernetes docs, developer communities (Stack Overflow, KodeKloud), academic papers (p. 7).
- Gemini 3 Pro extracts each fault into metadata (name, causal mechanism, expected local failure state, upper-layer manifestations) plus a parameterized reproduction template with typed variables (p. 7).
- Checks: LLM consistency check, then human reviewers with cloud-ops experience; a fault type is kept only if at least one instance passes runtime validation (p. 7).
- Difficulty label Easy/Medium/Hard assigned per category at construction time, not from agent scores (p. 7, p. 13).
- Table 2 (p. 8): 8 categories. Admission Control 58 cases (Medium), Scheduling 164 (Easy), Startup 86 (Easy), Runtime 141 (Easy), Service Routing 91 (Medium), Performance 76 (Hard), Infrastructure 40 (Medium), Application Code Defect 98 (Hard). So 391 of 754 cases (52%) are "Easy" and only 174 (23%) are "Hard". Performance has only 4 types (PodCPUOverload, PodNetworkDelay, NodeNetworkDelay, NodeNetworkPacketLoss).

#### 3.3 Phase 2: automated fault case generation

- Testbed details above (p. 8). Locust load; ChaosBlade for CPU, delay, packet loss; kubectl for config faults; code defects by mutating services following ChangeRCA [58] and repackaging images (p. 8).
- 3.3.1 Three-agent loop (p. 8-9): Generator (Gemini 3 Pro) writes a fault plan with prerequisites, selectors, ordered injection operations, and validation assertions (mechanism active, local failure state, upper-layer symptom). Executor restores clean deployment and confirms a healthy baseline including an end-to-end request. Verifier checks assertions with object states, events, logs, metrics, connectivity. On failure it sends structured feedback (missing prerequisite, too-weak intensity, unexpected recovery path). Max three correction attempts, then the case is rejected (p. 9).
- Useful point: Kubernetes self-healing can mask a fault (tainting one node just moves the pod) (p. 9). Same idea as our "verify injection" step.
- The user query U is written from the verified manifestation and excludes the faulty component, mechanism and construction info. The fault plan is never shown to the agent (p. 9). This is their leakage control.
- 800 plans generated, 46 rejected for not giving "stable or diagnosable symptoms" (p. 9).
- 3.3.2 State snapshots (p. 9-10): they pre-execute T1-T12 against the verified incident and store the responses in a JSON repository. Requests are schema-validated and key arguments are canonicalized so equivalent requests hit the same entry. Queries outside coverage get a tool-specific error or empty result (p. 10).
- Table 3 (p. 9), 12 tools: GetResources, DescribeResource, GetAppYAML, GetServiceDependencies, GetRecentLogs, CheckServiceConnectivity, GetClusterConfiguration, GetAlerts (threshold metric alerts), GetErrorLogs, CheckNodeServiceStatus, ListCodeFiles, GetSourceCode. Note: no raw metric query, no trace query.
- Size: mean 599 (OB) and 1,708 (TT) precomputed responses per case; 3.46 MiB and 8.75 MiB per case (p. 10). This is small. A case is kept only if all required diagnostic facts are observable via the replay interface (p. 10).

#### 3.4 Phase 3: ground-truth annotation

- Outcome label R* = (component, fault type), taken from the verified fault plan (p. 10).
- Process label D* = (milestones M, completion formula phi with AND/OR, prerequisite DAG, admissible evidence bundles Q per milestone) (p. 10-11).
- Evidence clause = a tool + allowed argument configurations + optional predicate on the normalized response. A bundle is satisfied when all its clauses are seen; a milestone is established when any one bundle is satisfied (p. 11).
- Table 4 (p. 11): relevant objects/states per category (e.g., Performance = resource alerts, pod/node health and placement, dependencies).
- Construction steps (p. 11-12): (1) the known mechanism limits the candidate evidence space in the snapshot; (2) annotators write milestones and AND/OR + order; (3) because the snapshot is finite, they scan every captured response across T1-T12 to list every tool output that shows each fact.
- Fig. 3 example (p. 12), OB case service/50, selector mismatch on currencyservice: M1 routing symptom (empty endpoints), M2 Service selector (app + env=production), M3 backend pod labels (no env label), M4 app YAML showing both at once. Completion M1 AND [M4 OR (M2 AND M3)]. M1 must come before config checks; M2 and M3 unordered.
- Validation (p. 12-13): automatic replay check of formula and bundles; two independent auditors with Kubernetes experience; third senior practitioner adjudicates. 9.4% of annotations revised. Mean 3.0 milestones per case and 3.1 admissible bundles per milestone (p. 13). No inter-rater agreement number is given.

### 4. Evaluation

#### 4.1 Experimental setup

- ReAct agent with Pydantic tool validation; max 20 steps; temperature 0 (p. 13). RQ4 uses a separate 50 tool-call budget (p. 20).
- 11 models: GPT-5, Claude-Sonnet-4, Gemini-2.5-Pro, Gemini-2.5-Flash, Qwen3.5-Plus (proprietary); GLM-5.1, DeepSeek-V4-Flash, Qwen3-235B-A22B, Qwen3.5-27B, Qwen3-14B, Qwen3-8B (open) (p. 13).
- Metrics (p. 13-14):
  - JRA = component AND fault type both right. CA and FA separately. Missing field = wrong.
  - MC (Milestone Coverage): score the formula tree bottom-up. AND = mean of children, OR = max of branches. Extra calls never reduce it.
  - EOC (Evidence-Order Consistency): same scoring, but a milestone only counts if its bundle was completed (or refreshed) after, or in the same call as, all its prerequisites. Early evidence can be "rescued" by a later refresh.
  - ECR (Evidence Closure Rate): 1 if the formula is fully satisfied (MC = 1), else 0. Order not required.
  - EE (Evidence Efficiency): share of tool calls that establish or refresh milestone evidence; each call counted once.
  - RAR (Redundant Action Rate): share of calls that repeat an earlier exact tool+arguments pair.
  - Steps (in main runs includes the final submit call; in RQ4 only diagnostic calls) and Tokens (K, input+output per case).
- Fig. 4 worked example (p. 14-15): three correct trajectories. A (M1, M2, M3) and C (M1, M4) both get MC = 1, ECR = 1. B (M1, M2, no M3) gets MC = [1 + max(0, (1+0)/2)]/2 = 0.75, ECR = 0.

#### 4.2 RQ1: outcome effectiveness

- Best JRA: GLM-5.1 0.78 on OB; GPT-5 0.68 on TT (and also 0.68 on OB) (p. 14-15).
- Open-weight is competitive: DeepSeek-V4-Flash 0.73 / 0.63; Qwen3.5-27B 0.72 on OB (above GPT-5's 0.68) (p. 15).
- CA > FA on OB for every model: GPT-5 0.86 CA vs 0.69 FA, so about 18% of cases have the right component but wrong mechanism; GLM-5.1 about 10% (p. 15). Meaning: finding *where* is easier than finding *what*.
- TT shows the reverse for some: Qwen3.5-Plus FA 0.79, CA 0.67; about 15% right fault type, wrong component, because shared DB and gateway errors show up in caller services (p. 15).
- Difficulty: TT Hard JRA is 0.00 for GPT-5, GLM-5.1, Claude-Sonnet-4, Gemini-2.5-Pro, Gemini-2.5-Flash, Qwen3-14B; best is Qwen3.5-Plus 0.29 (p. 15-16, Fig. 5a). TT Hard = ChaosBlade performance faults where pods look healthy and only threshold alerts exist (p. 16).

#### 4.3 RQ2: process alignment

- GPT-5: JRA 0.68 but ECR 0.39 on OB; JRA 0.68, ECR 0.40 on TT (p. 17).
- Fig. 6 (p. 17): right-but-incomplete vs complete-but-wrong. GPT-5 33.1% / 3.9% (OB), 29.4% / 1.5% (TT). Qwen3-14B the other way: 9.2% / 21.7% (OB), 3.9% / 18.1% (TT).
- MC vs EOC drop shows ordering problems: GPT-5 OB 0.70 to 0.62; Qwen3-14B TT 0.66 to 0.61 (p. 17).
- Audit: 100 random right-but-unclosed trajectories from GPT-5, DeepSeek-V4-Flash, Qwen3.5-27B (p. 17-18). 73% "symptom-log termination without source tracing", 22% "inconclusive evidence and heuristic guessing", 5% valid alternative paths missing from the annotation. Crediting the 5% would move ECR by less than 0.02 (p. 18). This is their check that the annotations are not too strict.
- Longer is not better: Qwen3-8B 15.78 steps, EE 0.34, RAR 0.45, ECR 0.19 on OB. GPT-5 is short and efficient (5.56 steps, EE 0.64, RAR 0.00) but stops early (ECR 0.39) (p. 18). Two different failure styles.

#### 4.4 RQ3: experience reuse

- Per root cause, cases split about 1:1 into train and test. The experience pool is only successful GPT-5 train trajectories (p. 18).
- ICL = retrieve three successful trajectories by symptom similarity. SOP = category-level runbook distilled from recurring actions and branches (p. 19). Neither uses the test label to pick experience (p. 19).
- Models: Gemini-2.5-Flash, Qwen3.5-27B, DeepSeek-V4-Flash (p. 19).
- OB averages: JRA 0.70 base to 0.79 ICL to 0.71 SOP; ECR 0.62 to 0.75 to 0.64 (p. 19). SOP hurts Qwen3.5-27B: JRA 0.70 to 0.63, ECR 0.61 to 0.57 (p. 19, Table 6 p. 18).
- TT averages: JRA 0.58 base, 0.56 ICL, 0.60 SOP; ECR 0.40, 0.46, 0.42 (p. 19). Basically no gain on TT.
- Gemini-2.5-Flash TT: SOP gives higher JRA than ICL (0.61 vs 0.58) but lower ECR (0.39 vs 0.48) (p. 19).
- Also: SOP lowers EE in almost every row of Table 6 (e.g., DeepSeek OB 0.63 to 0.46; Qwen3.5-27B TT 0.55 to 0.30) (p. 18). The paper does not discuss this.
- Their explanation: hard to pick the right experience before the root cause is known; SOP covers a category but the agent still has to choose the branch (p. 19).

#### 4.5 RQ4: architectures and harnesses

- GLM-5.1 fixed. ReAct, Plan-and-Execute, Reflection, Codex CLI v0.139.0, OpenCode v1.18.31 (connected via MCP). Budget raised to 50 diagnostic tool calls; planning/control calls not counted (p. 20).
- Table 7 (p. 19): OB JRA/ECR: ReAct 0.81/0.68, P&E 0.76/0.64, Reflection 0.84/0.68, Codex 0.86/0.83, OpenCode 0.84/0.81. TT: ReAct 0.55/0.38, P&E 0.62/0.50, Reflection 0.57/0.36, Codex 0.67/0.81, OpenCode 0.63/0.71.
- Codex OB tokens 126.29K vs ReAct 55.13K (2.29x) for +0.05 JRA and +0.15 ECR (p. 20). On TT, OpenCode uses 361.27K tokens and 21.95 steps but is worse than Codex (205.17K, 16.91 steps) (p. 20).
- So harness choice moves ECR a lot more than JRA (TT ECR 0.38 to 0.81, JRA 0.55 to 0.67).
- Note: ReAct GLM-5.1 OB JRA is 0.81 here vs 0.78 in Table 5; the budget is different (50 vs 20), so the tables are not directly comparable.

#### 4.6 Analysis of diagnostic processes

- Failure modes in wrong answers (purposive sample, not prevalence, p. 20-21): (1) evidence-grounding failures (misread or ignore clear events like "manifest unknown", anchor on loud downstream 503s or CPU alert, treat missing objects/logs as "no evidence"); (2) search-control failures (commit too early, do not redirect, or keep querying after decisive evidence); (3) target-resolution failures (blame the service that logs the DB error rather than tsdb-mysql; confuse close mechanisms like busy loop vs CPU saturation); (4) tool-grounding failures (wrong port in a connectivity check creates a real failure that the agent then trusts) (p. 21).
- Case studies of right-but-unclosed (p. 21-22): service/38 never checks backend labels (MC 0.75); runtime/58 never checks the DB Service's real port 3306 (MC 0.75); codedefect/69 sees p90 latency jump from 2.13 ms to 4003.98 ms but never opens the source with the 3-second sleep (MC 1/3) (p. 22).

### 5. Discussion

- 5.1: controlled comparisons (vary one agent component with fixed evidence); process-level analysis aligns different trajectories by facts established; trajectories reusable for experience retrieval, skill distillation, process-aware training (p. 22-23).
- 5.2 future: state-adaptive evidence acquisition with uncertainty-aware stopping; transferable diagnostic skills invariant to component names; RCA under incomplete, concurrent, interacting faults (p. 23).
- 5.3 threats (p. 23-24): External: Kubernetes only, two workloads, Kubernetes-version dependent; they propose re-executing affected cases on upgrade as a versioned release. Internal: same scaffold, prompt, schemas, budget, temperature; "prior domain knowledge alone cannot obtain a complete process score" (p. 23). Construct: only evidence in the incident window; faults needing long history or post-verification evidence are out of scope. ECR requires *positive* verification of the faulty artifact; elimination or symptom inference gets partial MC only, on purpose (p. 24).

### 6. Related work

- Evolution: discriminative RCA (graphs, causal models) to LLM generative RCA to agentic tool-using RCA (p. 24).
- Benchmarks: static vs live, both outcome-oriented (p. 24).
- Process evaluation: process supervision (Let's Verify Step by Step), AgentBoard, WebCanvas, CocoaBench, OSWorld-Pro (LLM judge). They claim RCA is different because it is read-only probing where one fact can come from many tools and orders (p. 24-25). OpenRCA 2.0 (PAVE) reconstructs fault-propagation paths; Cloud-OpsBench instead does deterministic scoring over tool observations (p. 25).

### 7. Conclusion

- Restates contributions (p. 25). No new numbers.

### References and appendices

- References p. 25-28. There is no appendix in this version (28 pages total, last pages are references).

## Tables and figures explained

- **Table 1 (p. 3):** feature checklist vs 10 benchmarks. Self-assessed; ORCA-bench also gets "consistent" because it queries fixed six-day history. Our work would sit as "static artifact + tools over the artifact"; by their footnote 1 our tools over offline traces would *not* count as system-facing interaction. A reviewer could use this framing against us.
- **Fig. 1 (p. 4):** three paradigms: static (no tools, label only), live (tools, label only, slow), snapshot (tools over frozen evidence, process + label, fast). Conceptual only.
- **Fig. 2 (p. 6):** pipeline: knowledge base, Generator/Executor/Verifier loop, snapshot, annotation, then benchmarking with four score families. Conceptual.
- **Table 2 (p. 8):** taxonomy and case counts. Category imbalance: Scheduling 164 vs Infrastructure 40. Difficulty is per category, so all 164 scheduling cases are "Easy" by fiat.
- **Table 3 (p. 9):** 12 tools. All are Kubernetes-level or app-level views. Only T8 touches metrics, and only as threshold alerts.
- **Fig. 3 (p. 12), viewed as image:** shows the tool_cache.json keys (e.g. GetResources(Endpoints) -> currencyservice <none>) mapped to milestones, the AND/OR graph, and the list of admissible tool calls per milestone (e.g. M1 can come from five different calls). This is the concrete form of their "evidence graph".
- **Fig. 4 (p. 15), viewed as image:** the scoring rules on three trajectories. Shows that gray "extra" steps do not hurt MC/ECR, only EE and Steps.
- **Table 5 (p. 16), viewed as image:** main results. What the numbers mean: JRA is a share of cases (0.78 = 78% fully correct). ECR is a share of cases with a complete evidence path. The gap JRA - ECR is the main story: GPT-5 OB 0.68 vs 0.39 means many correct answers rest on partial evidence. Claude-Sonnet-4 TT is extreme: JRA 0.62 but ECR 0.15, while MC 0.76 is the best on TT. So Claude collects lots of relevant facts but almost never closes a full path on TT. The paper does not comment on this. RAR is near 0 for big models and 0.22-0.45 for Qwen3-8B/14B, so small models loop.
- **Fig. 5 (p. 16), viewed as image:** heat maps of JRA (a) and ECR (b) by difficulty. JRA drops Easy to Hard on both systems; TT Hard is 0.00 for six models. ECR does not follow difficulty cleanly: e.g. on OB many models have Hard ECR above Medium ECR (GPT-5 0.18 Medium vs 0.29 Hard; GLM-5.1 0.36 vs 0.58), and on TT some Hard ECR values exceed JRA (Qwen3-235B-A22B TT Hard ECR 0.43 vs JRA 0.06; Gemini-2.5-Pro TT Hard ECR 0.08 vs JRA 0.00). So on hard cases agents sometimes collect the full evidence and still answer wrong. The paper does not discuss why Medium ECR is so low (0.04 to 0.51); it may mean Medium annotations (multi-component routing, admission) need more milestones.
- **Fig. 6 (p. 17), viewed as image:** two-sided bar chart of disagreement per model. Big proprietary models lean to "right but incomplete" (GPT-5 33.1%, Qwen3.5-Plus 20.8%/29.8%). Small models lean to "complete but wrong" (Qwen3-14B 21.7%/18.1%; Qwen3-235B-A22B 15.2% on TT). Meaning: strong models guess well from salient clues; weak models gather the facts but cannot interpret them.
- **Table 6 (p. 18):** experience reuse on the held-out half. Base numbers differ from Table 5 because only test cases are used. Gains are mostly on OB; TT is flat. With about 377 test cases split over two systems, a 0.02-0.05 change is likely within noise, and no intervals are given.
- **Table 7 (p. 19), viewed as image:** harness comparison with GLM-5.1, budget 50. Codex best on JRA and ECR on both systems. EE is low for Codex/OpenCode (0.38-0.42) because they make many calls.

## Key findings to cite (with page numbers)

- 754 runtime-verified cases, 57 fault types, 8 categories, two workloads (p. 1, p. 8).
- 800 candidate fault plans, 46 rejected for unstable or undiagnosable symptoms (p. 9).
- Snapshot size: mean 599 / 1,708 precomputed responses and 3.46 / 8.75 MiB per case for OB / TT (p. 10).
- 9.4% of annotations revised after two-auditor review; 3.0 milestones per case, 3.1 evidence bundles per milestone (p. 13).
- Best JRA 0.78 (GLM-5.1, OB) and 0.68 (GPT-5, TT); mean JRA 0.59 (OB) and 0.49 (TT) over 11 models (p. 2, p. 14).
- GPT-5 correct with incomplete evidence: 33.1% (OB), 29.4% (TT) of cases (p. 17).
- In a 100-trajectory audit, 95% of right-but-unclosed cases were real incomplete investigations (73% stopped at a symptom log), 5% were valid unannotated paths, ECR shift < 0.02 (p. 18).
- TT Hard (performance) faults: JRA 0.00 for GPT-5 and GLM-5.1; best 0.29 (p. 15).
- ICL on OB raises average JRA 0.70 to 0.79 and ECR 0.62 to 0.75; on TT JRA does not improve (0.58 to 0.56) (p. 19).
- SOP lowers Qwen3.5-27B on OB: JRA 0.70 to 0.63 (p. 19).
- Codex vs ReAct (GLM-5.1, OB): 2.29x tokens, ECR 0.68 to 0.83, JRA 0.81 to 0.86 (p. 20).

## Quotable sentences

> "final-answer accuracy alone cannot establish whether an agent has traced the failure and collected the evidence needed to confirm its root cause." (p. 1)

> "Repeated trials can estimate average performance and run-to-run variance, but do not guarantee identical tool observations across agents." (p. 5)

> "This design does not eliminate noise from the original incident evidence. Rather, it eliminates evaluation-time environmental nondeterminism" (p. 6)

> "Because process credit requires case-specific observations acquired through interaction, prior domain knowledge alone cannot obtain a complete process score." (p. 23)

> "actionable production RCA requires directly verifying the root-cause artifact before remediation, rather than relying on unverified symptom correlations or elimination alone." (p. 24)

## Methodology weaknesses and things glossed over

- **One run per configuration, no intervals.** Temperature 0 is used "to reduce sampling variability" (p. 13), but no repeats, confidence intervals, or significance tests are reported anywhere. Many claimed differences (e.g., SOP vs ICL, 0.02-0.05 JRA) may be noise. A reviewer would ask us for the same, so we should report repeats.
- **One snapshot per case = one realization.** They fix the evidence to compare agents fairly, but this also removes the run-to-run variation that real incidents have. An agent tuned on this benchmark is never tested on a second realization of the same fault. Our 1079 runs with several runs per problem test this better.
- **Replay coverage leaks a signal.** Out-of-coverage queries get an error or empty result (p. 10). Coverage is built from "case-valid arguments" (p. 10). An agent could learn which objects exist from what is answerable. Not discussed.
- **Closed label set in the prompt.** The agent gets the allowed component and fault-type labels (p. 7). This turns RCA into classification over 57 known types and helps guessing. Same issue as our blueprint list given to the selector.
- **Static snapshot hurts time-based faults.** Metrics are only available as threshold alerts (T8, p. 9). No raw time series, no distributed traces, no host or kernel data. The 0.00 Hard JRA on TT (p. 15) may partly reflect the tool set, not the agent. They admit GetAlerts "alone do[es] not identify the root cause" (p. 16) but do not test a richer tool.
- **Performance category is thin.** Only 4 performance fault types and 76 cases (p. 8), all ChaosBlade CPU/network. No disk I/O, memory pressure, lock contention, scheduling noise. This is the area we cover.
- **LLM in the construction loop.** Gemini 3 Pro writes fault knowledge and fault plans (p. 7-8); outcome labels come from those plans (p. 10). Human review exists, but the effect of LLM-generated faults on realism is not measured.
- **Annotators know the answer.** Step 1 restricts the evidence space using the known mechanism (p. 11). This can make milestones mirror the injection, and favours agents that think like the annotator. The 5% audit (p. 18) checks only right-but-unclosed trajectories from three models, not wrong ones.
- **No inter-rater agreement.** Two auditors plus adjudication, 9.4% revised (p. 13), but no kappa or agreement rate.
- **Difficulty is assigned by category, by the authors.** Not validated against agent performance or any independent measure (p. 7). Category imbalance (52% Easy) inflates overall JRA.
- **Train/test split by root cause 1:1 (p. 18), but the same fault templates and the same workloads appear on both sides.** ICL retrieves trajectories of near-identical cases. This is close to leakage for "experience reuse"; it does not test transfer to new fault types or new apps.
- **Experience pool only from GPT-5** (p. 18). SOP selection at test time (category-level) is not fully explained: how does the agent get the right category's SOP without the label? (p. 19).
- **Budgets differ across RQs** (20 vs 50, Steps definition changes) (p. 13-14, p. 20). Cross-table comparisons are not valid, and RQ4 runs only GLM-5.1.
- **EE and RAR are weakly defined for exploration.** A useful negative check (ruling out a hypothesis) gets no EE credit. Their ECR also refuses credit for elimination by design (p. 24); for performance faults, elimination is often the real method.
- **Odd numbers not explained:** Claude-Sonnet-4 TT ECR 0.15 vs MC 0.76 (p. 16); Medium ECR much lower than Hard ECR for many models (Fig. 5b, p. 16).
- **Per-system case split not stated.** 754 total, but how many are OB vs TT is not given in the text I read.
- **No cost in dollars or wall time** for the main 11-model runs; tokens only in RQ4 (p. 19-20).

## Open questions the paper leaves

- Does the JRA/ECR gap also appear when evidence is kernel-level (scheduler, syscalls, I/O)? Our blueprints with a decision rule and evidence section could measure this directly. Yes, our work can answer it.
- Would performance faults (TT Hard = 0.00) be solvable with richer evidence (traces, time series, kernel events)? Our tools-only sweep and agent results on CPU/network/disk problems give a direct comparison.
- How much does the replay coverage boundary help or hurt agents (empty-result signal)? Not answerable by us directly.
- Does an SOP/runbook help if it is chosen correctly? Their SOP results mix "how good is the guidance" with "was the right guidance chosen". Our correct / wrong / no-blueprint conditions separate these two. Yes, our work answers it.
- How stable are their rankings across repeats or across a second realization of each fault? Our multiple runs per problem allow this.
- Would process scoring be possible without hand annotation (e.g., derived from the blueprint's own evidence list)? Our blueprints already list required evidence; we could test this.

## How we can use it

- **Related-work sentence (draft):** "Cloud-OpsBench (Wang et al., 2026) replays frozen Kubernetes snapshots to compare RCA agents on the same incident and scores whether the agent collected the evidence for its answer; it finds that correct diagnoses often lack complete evidence. Its tools cover Kubernetes objects, logs, threshold alerts and source code, but not traces or kernel events, and its performance faults are where agents fail most (JRA 0.00 on TrainTicket Hard for several models)."
- **Method to borrow:**
  - *Frozen evidence for fair comparison.* We already do this: each run's LTTng trace is fixed, so every agent condition sees the same evidence. We should say so in their words ("matched observations", R2) and cite them.
  - *Process metrics.* Each blueprint already has "Evidence" and a decision rule. We can turn the evidence list into milestones with AND/OR, then compute MC and ECR from the agent's tool calls and tool outputs. EOC fits blueprints with a procedure order (e.g., "find the slow window first, then the thread, then the wait reason"). EE and RAR are cheap to compute from our agent logs. This gives a "right for the right reason" number per condition (correct / wrong / no blueprint), which is exactly where blueprints should help.
  - *Admissible evidence bundles.* Several tools can establish the same fact; credit any of them. We need this because our agent can get the same fact from a blueprint tool or from a raw babeltrace query.
  - *Audit of disagreements.* Sample right-but-unclosed trajectories and classify them (symptom-stop / guess / valid alternative path), and report how much ECR would move. Cheap and convincing.
  - *JRA-style joint correctness:* report component + mechanism jointly, plus CA and FA separately.
  - *Verify-then-keep:* their Verifier with structured feedback and max three retries, and the 46/800 rejection count, is the same idea as our injection verification; report our rejected/re-collected run counts the same way.
- **Compare with our results:**
  - Their SOP condition is closest to our blueprint condition. Their SOP gains are small and sometimes negative (Qwen3.5-27B OB JRA 0.70 to 0.63, p. 19). If our blueprints give large gains, we should explain why (decision rule as an executable tool with a verdict line, per-problem not per-category, plus our selector). If they do not, this paper is a prior for that.
  - Their TT Hard performance faults show near-zero accuracy; our performance problems on TrainTicket from kernel traces are a direct contrast point, with the caveat that apps, faults and models differ.
  - Codex vs ReAct cost/benefit (2.29x tokens) is a reference for our cost section.
- **Weakness or reviewer comment of ours it helps fix:** IDs not available in this brief (PLAN.md not given). Likely threats: (a) "Your agent may be right for the wrong reason" -> add MC/ECR from blueprint evidence lists. (b) "No repeated runs / no intervals" -> they have none either, but we should do better. (c) "Your tools run over offline traces, so it is not interactive" (their Table 1 footnote 1, p. 3) -> argue our agent chooses tools and arguments step by step over a fixed trace, which is the same control their snapshot gives. (d) "Closed label set in the prompt" -> both papers have it; say so in threats.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to agentic RCA: same task (tool-using LLM agent, microservices, TrainTicket), same evaluation concern (fair comparison on fixed evidence, cost, harness effects).
- Expert knowledge: they test SOPs distilled from GPT-5 trajectories at category level and ICL trajectories (p. 19). Our blueprints are hand-written per problem with a mechanism, signal and a decision-rule tool, and are chosen by a selector. This is a clear difference to state.
- Modality: Kubernetes objects, logs, threshold alerts, YAML, source code. No distributed traces and no kernel traces. Their hardest category (performance: CPU overload, network delay, packet loss) is where kernel traces should help most. This is the main gap our paper fills.
- No link to LTTng, perf, eBPF or any host-level tracing in this paper.

## To verify

- Final venue, volume, issue, pages and DOI: the PDF shows an ACM template with placeholder DOI 10.1145/nnnnnnn.nnnnnnn and "Vol. 1, No. 1" (p. 1). Check arXiv 2603.00468 and the GitHub repo (https://github.com/LLM4Ops/Cloud-OpsBench, p. 2) for the published version.
- Number of cases per workload (OB vs TT) is not stated in the text; check the repo.
- How the SOP for a test case is selected without the label (p. 19): one SOP per category, all given, or retrieved by symptom?
- Whether the released snapshots include raw metric time series or only the derived alerts.

## Terms

- Agentic RCA: root-cause analysis done by an LLM agent that chooses diagnostic tools step by step and reads their outputs.
- State snapshot: a frozen copy of everything the diagnostic tools could return for one verified incident, replayed to agents instead of a live system.
- Snapshot-backed replay: answering an agent's tool call by looking up the precomputed response stored for that call.
- Runtime verification: checking in the live cluster that an injected fault is really active and producing its expected symptom before keeping the case.
- Diagnostic milestone: one fact the agent must establish (for example "the Service has no endpoints") to support the diagnosis.
- Evidence bundle: a set of tool calls and expected outputs that together prove one milestone; any one admissible bundle is enough.
- Completion formula: an AND/OR rule over milestones that says which combinations count as a complete investigation.
- JRA (Joint RCA Accuracy): share of cases where both the faulty component and the fault type are correct.
- CA / FA: Component Accuracy and Fault-type Accuracy, the two halves of JRA scored separately.
- MC (Milestone Coverage): partial credit for how much of the completion formula the agent's evidence satisfies (AND = mean, OR = max).
- EOC (Evidence-Order Consistency): milestone coverage that only counts evidence gathered after its prerequisite facts.
- ECR (Evidence Closure Rate): share of cases where the agent fully completed at least one admissible evidence path.
- EE (Evidence Efficiency): share of tool calls that produced or refreshed milestone evidence.
- RAR (Redundant Action Rate): share of tool calls that repeat an earlier identical call.
- ReAct: an agent loop that alternates reasoning text and tool actions until it answers.
- Plan-and-Execute: an agent design where a planner sets subgoals and an executor carries them out, with replanning.
- Reflection (Reflexion): an agent design that reviews its own candidate answer against the evidence and may investigate more.
- Agent harness: the surrounding software (e.g. Codex CLI, OpenCode) that manages tools, context and the loop around a model.
- MCP (Model Context Protocol): a standard way to expose tools to an LLM agent.
- ChaosBlade: an open-source chaos engineering tool used to inject CPU load, network delay and packet loss.
- ICL (in-context learning): putting example solved cases into the prompt so the model copies their approach.
- SOP (Standard Operating Procedure): a written runbook of diagnostic steps and decision branches for a class of faults.
- OnlineBoutique: Google's 11-service microservice demo app used as a benchmark workload.
- TrainTicket: a 41-service Java microservice benchmark app with database-backed services.
