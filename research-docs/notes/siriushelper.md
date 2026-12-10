# SiriusHelper: LLM agent operations assistant for big data platforms (Tencent)

## Citation

- **APA:** Shen, Y., Liu, S., He, Q., Cheng, Y., Xie, H., He, Z., Fan, H., Tan, X., Ma, T., Zhang, S., Huang, D., Jiang, F., Li, Y., Zhao, C., Chen, P., Jiang, J., & Cui, B. (2026). SiriusHelper: An LLM agent-based operations assistant for big data platforms. *arXiv preprint* arXiv:2605.00043v1.
- **In-text:** (Shen et al., 2026)
- **PDF:** `research-docs/papers/blueprint-references/misc/SiriusHelper - An LLM Agent-Based Operations Assistant for Big Data Platforms.pdf`
- **Version:** Preprint (arXiv:2605.00043v1 [cs.DB], 29 Apr 2026, p. 1). It is typeset in the PVLDB template, but the PVLDB block is unfilled template text ("PVLDB, 16(1): XXX-XXX, 2023", "doi:XX.XX/XXX.XX", p. 1). So no real venue is known. Page numbers may differ in any published version.
- **Cite key:** shen2026siriushelper

```bibtex
@misc{shen2026siriushelper,
  author        = {Shen, Yu and Liu, Shiyang and He, Qihang and Cheng, Yihang and Xie, Haining and He, Zhiming and Fan, Huahua and Tan, Xianzhi and Ma, Teng and Zhang, Shaoquan and Huang, Danqing and Jiang, Fan and Li, Yang and Zhao, Chongqing and Chen, Peng and Jiang, Jie and Cui, Bin},
  title         = {SiriusHelper: An LLM Agent-Based Operations Assistant for Big Data Platforms},
  year          = {2026},
  eprint        = {2605.00043},
  archivePrefix = {arXiv},
  primaryClass  = {cs.DB}
}
```

## Why it matters for our paper (2–4 lines)

It is a deployed industry system that, like us, encodes expert diagnosis knowledge as structured procedures (SOPs with problem description, root cause, ordered investigation steps with expected observations, resolution) and puts them first in the agent's search. Its "without SOP" ablation (-10 accuracy points, p. 10) is close in spirit to our "no blueprint" condition. It differs from us in data (user text, SQL, error logs, no kernel traces), in how it uses SOPs (retrieved by text similarity, not run as tools with verdicts), and in evaluation (100 cases, one run, no held-out split, possible leakage). Use in: related work (SOP/runbook-driven agents), method (structure of a diagnosis procedure, auto-distillation), discussion (evaluation rigor contrast).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Industry system / method paper with deployment |
| Data source | Tencent Big Data platform: user requests, tickets, SQL, error logs, platform tools for job logs/metrics/config (pp. 3, 5, 9) |
| Scope (country, system, domain) | Tencent (China), big data platform (SQL engines, Spark/Flink jobs, storage) |
| Period | Ticket volume Mar 2024 to Jan 2026; deployed Sep 2025; benchmark cases from five months (p. 9) |
| Sample size (N, unit) | 100 hard ticket cases (offline benchmark); 7 days of online queries (count not given); KB: 679 SOPs + 538 domain entries (p. 9) |
| Main method | Intent routing + specialized agents with a DeepSearch loop (planner, retriever, filter) over a 4-level hierarchical knowledge base (SOP > internal docs > web > model knowledge); LLM pipeline that distills SOPs from tickets (pp. 4-7) |
| Evaluation (metric, baseline) | Accuracy vs engineer-labelled root cause, expert-judged usefulness, latency avg/P90, retrieval iterations; baselines CoT, single-turn RAG, vanilla DeepSearch; ablations on KB structure, KB layers, backbone size (pp. 9-11) |
| Main finding (one line, with number) | 73% accuracy / 81% usefulness vs 62% / 71% for vanilla DeepSearch; removing SOP layer drops accuracy to 63%; ticket volume down about 20.8% after deployment (pp. 10, 9-10) |

## Section-by-section notes

### Abstract
- Assistant for big data platforms. Routes queries to the right path, including expert workflows such as SQL execution diagnosis (p. 1).
- Three ideas: DeepSearch loop with a priority-based hierarchical knowledge base; automated ticket understanding (why the assistant failed: missing knowledge, wrong routing); SOP distillation from tickets (p. 1).
- Claims: beats alternatives, cuts online ticket volume by 20.8% (p. 1).

### 1. Introduction
- Old AIOps tools use handcrafted rules, static FAQs, expert docs. They do not handle open-ended user questions (p. 1).
- Three problems named:
  - D1 limited scenario coverage: systems do either general Q&A or one specialized pipeline, not both (p. 1).
  - D2 inefficient knowledge access: one-shot retrieval is not enough, naive multi-round retrieval overloads context; knowledge is stored flat, so SOPs are not prioritized (pp. 1-2).
  - D3 high maintenance cost: turning escalated tickets into fixes and reusable SOPs is manual (p. 2).
- Four contributions: the deployed assistant; DeepSearch "Plan-Retrieve-Filter" loop plus hierarchical KB; automated ticket diagnosis and SOP distillation; evaluation on real data with 20.8% ticket reduction (p. 2).

### 2. Preliminary
- 2.1: request u, optional rewrite to query q, knowledge sources K = {SOPs, FAQs, docs, tickets} that differ in coverage and reliability; retrieval under latency and context budget (p. 2).
- 2.2: standard two-stage RAG (coarse retrieve, rerank, top-k, dedupe; Algorithm 1). Weakness: single-turn (p. 2).
- 2.3: DeepSearch = multi-turn, multi-source search loop until evidence is enough (WebDancer, OpenAI and Gemini DeepResearch) (pp. 2-3).

### 3. System Overview
- Client-server. Two entries: platform console (auto-collects task ID, SQL text, error logs) and internal chatbot (free text) (p. 3).
- Three knowledge stores on the server: curated KB, historical Q&A repository, raw ticket repository (p. 3, Figure 1).
- General workflow, 5 stages (p. 3):
  1. Intent classification (actionable vs chit-chat).
  2. Intent clarification and routing; asks follow-up questions for missing fields.
  3. Quick answer: look up very similar solved tickets first.
  4. Plan-and-act execution with RAG and tool calls.
  5. Summarization with conclusions and next steps.
- Console requests skip stages 1-2 (p. 3).

### 4. Specialized Agent Design
- 4.1: the specialized agent gets a structured problem. Loop: (1) task planning picks a tool call or a retrieval with a KB level and query; (2) retrieval; (3) result reflection checks completeness and consistency. Then summarization (p. 4, Algorithm 2). Max iterations T is a parameter; its value is not reported.
- 4.2 SOP: "first-priority knowledge source" (p. 4). Record fields (p. 4):
  - Problem description: symptom signatures (error codes, log patterns) plus short text.
  - Root cause.
  - Investigation steps, ordered; each has target, action, and expected observations that decide "continue to next step" or "root cause confirmed".
  - Resolution steps.
  - Provenance: manual or distilled from a named ticket, shown in answers for traceability.
  - One SOP can hold several root-cause branches for one symptom (template on p. 4).
- Indexing: the problem description is the retrieval key, the whole record is the value (p. 4).
- 4.3 Hierarchical KB, manually designed pyramid, searched top-down (pp. 4-5):
  - Level 1 SOPs: (error code/description, root cause and resolution); from experts and auto-distilled.
  - Level 2 internal knowledge: component docs, FAQs, architecture notes, as (question title, passage).
  - Level 3 open web via commercial search and crawling APIs.
  - Level 4 the LLM's own knowledge, last fallback.
  - Continual self-enrichment: new SOPs from tickets move more queries to the top level (p. 5). This claim is not measured.
- 4.4 DeepSearch engine: planner (decides stop, tool call, or retrieval at a chosen layer), retriever, filter (drops irrelevant results before they enter context). Authors say the filter is their difference from normal DeepSearch and reduces wrong root-cause attribution (pp. 5-6).

### 5. Knowledge Maintenance
- 5.1 Ticket categorization: an LLM labels each ticket with system, module, request type, summary, keywords, final action (p. 6).
- 5.2 Probabilistic assignment: nine common failure causes (only "missing knowledge" named). Naive Bayes over final-action features. Worked example: prior 0.3, likelihoods 0.8, 0.3, 0.25 (p. 6). If top posterior > 0.8, auto-assign to an owner, else human (p. 6). No accuracy of this step is reported anywhere.
- 5.3 SOP extraction, multi-agent (pp. 6-7, Algorithm 3, Figure 3):
  - Stage 1 Data Screener: drops tickets that are unresolved, only a workaround for a known bug, or intermittent.
  - Stage 2: SOP Author drafts, SOP Editor trims to the most defensible root cause; repeated N times; SOP Reviewer gives a stability score (agreement of root causes across drafts) and picks the final SOP; below threshold goes to an expert.
  - Stage 3 SOP Curator: retrieves near-duplicates by problem description; merges symptoms, merges root causes if similar, else adds a new root-cause branch.

### 6. System Implementation
- 6.1: two product interfaces, in-console one-click diagnosis and chatbot (p. 7, Figures 4-5).
- 6.2 (pp. 7-8):
  - Clarification checks a minimal field set (task ID, error logs), asks the user to paste logs, trims duplicate stack traces.
  - Routing: keywords matched to a predefined keyword set by cosine similarity; falls back to the general pipeline if no confident match. Routing accuracy is not evaluated.
  - Retrieval: hybrid lexical + embedding, joint rerank. Web via Google Search API and Jina API.
  - Summarization: root cause, evidence with citations, steps; separates confirmed findings from hypotheses; "missing information" tags.
  - Session memory, search budget, safe-response templates for high-risk actions, logs of intermediate states for debugging.
- 6.3: planner prompt shown (pp. 8-9): "Start in Level 1", stay or move to next level, call a tool or retrieve. Models: Qwen3-30B-A3B for planning/reflection (latency), DeepSeek V3.2 for clarification and summarization; on NVIDIA H20 GPUs; no closed-source APIs because of privacy (p. 9).

### 7. Experiments
- 7.1 Setup (p. 9):
  - 100 "challenging" ticket cases picked by on-call engineers from five months; each labelled with one canonical root cause by engineers.
  - Issues include dependency incompatibility, OOM, SQL syntax errors. 55% of cases lack error logs or SQL.
  - Baselines: CoT (no external knowledge), single-turn RAG on a flat KB (top-10), vanilla DeepSearch over flat KBs without reflection (top-5 per iteration).
  - Metrics: online ticket escalation rate and ticket volume; offline accuracy, usefulness (expert says output is actionable even if not fully correct), latency, retrieval iterations.
  - KB: 679 SOP entries; five domain KBs with 538 entries; Qwen3-Embedding-8B for keys.
  - Temperature 0.1, top_p 0.95. "Each sample is inferred only once" (p. 9).
- 7.2 In production (pp. 9-10): over 7 days, 33.5% of queries resolved without a ticket; mean latency 15.05 s. Tickets grew 24.1% in 2025 vs 2024; after Sept 2025 deployment a downward trend; "after accounting for the overall ticket growth" about 20.8% fewer tickets.
- 7.3 Baselines (p. 10, Table 1): see tables below. Authors call it the best quality-latency trade-off.
- 7.4 KB ablation (p. 10, Tables 2-3).
- 7.5 System ablation (pp. 10-11): reflection filter adds +8 points accuracy and usefulness over vanilla DeepSearch on the same hierarchical KB; costs ~5 s. Users expect < 30 s. Bigger model (Qwen-235B-A22B for planner and filter) gives +1 point for +41.42 s.
- 7.6 SOP case study (pp. 11-12): a NumberFormatException ticket turned into a structured SOP (root cause: column type in metadata does not match stored data). Three generations agree, stability score 3. The Curator merges it with an older SOP whose root cause is unparsable characters (line breaks), giving one SOP with two root-cause branches.

### 8. Related Work
- Big data AIOps: rule-based (BigRoots, AutoDiagn), ML-based (LADRA, Rootpath, AUTOMATE), LLM-based (AetherLog, D-Bot log-driven; LLMDB, Panda, GaussMaster conversational) (p. 12).
- Claim: most systems use a flat corpus and do offline or weakly controlled knowledge maintenance (p. 12).
- Cloud/microservice LLM RCA (RCACopilot-style in-context, RCAgent, mABC, Flow-of-Action, MCTS fault localization) are "incident-driven" with fixed input schemas; only Flow-of-Action prioritizes SOPs over historical incidents (p. 12).

### 9. Conclusion
- Restates the design. No limitations section, no threats to validity, no future work section (p. 12).

### References
- 35 references (p. 13). Relevant to us: Flow-of-Action [17], RCAgent [25], Roy et al. LLM agents for RCA [20], Zhang et al. GPT-4 in-context RCA [31], D-Bot [34], Panda [24].

## Tables and figures explained

- **Figure 1 (p. 3), system overview.** Two clients feed a core workflow (classification, clarification, specialized agents or quick answer, plan-and-act, summarization). Knowledge side: raw tickets go through validity screening, SOP generation, knowledge integration into the KB. Viewed as image.
- **Figure 2 (p. 5), specialized agent.** Pyramid KB (SOPs top, then domain, external, model knowledge) with top-down search, and the DeepSearch loop: task planning, function call to platform tools, information retrieval, result reflection, then summarization. Viewed as image.
- **Figure 3 (p. 7), SOP extraction.** Ticket, Data Screener (valid?), three parallel SOP generations (Author then Editor), SOP Reviewer (reliable? else terminate or escalate to expert), Curator merges with retrieved similar SOP, stored back. Viewed as image.
- **Figures 4-5 (p. 8), product screenshots.** Console diagnostic report with "Root Cause Analysis" for a Spark class-loading error; chatbot answering an OpenAPI usage question and saying the KB lacks details. Only illustrative, no data. Viewed as image.
- **Figure 6 (p. 9), monthly ticket volume.** Two lines: Year 1 (2024.3-2025.1) and Year 2 (2025.2-2026.1). Read from the image (approximate): Year 2 peaks ~7,300 in July; at deployment (Sep) ~5,800; Oct ~4,400, Nov ~4,950, Dec ~5,100, Jan ~4,300. Year 1 for the same months: Oct ~4,480, Nov ~5,230, Dec ~5,670, Jan ~3,920. Meaning: after deployment Year 2 drops from being well above Year 1 to roughly equal or a bit below (Oct-Dec), and Jan 2026 is still above Jan 2025. So the raw post-deployment months are close to last year, not 20% lower. The 20.8% only appears after an unstated growth adjustment (24.1% growth expected, p. 9). Four post-deployment months is a short window; seasonal shape (summer peak, autumn drop) is visible in both years, so part of the "downward trend" is seasonal.
- **Table 1 (p. 10), baselines on 100 cases.** Accuracy / usefulness / avg latency / P90:
  - CoT 54 / 62 / 25.91 s / 42 s
  - RAG 57 / 68 / 19.96 / 30
  - Vanilla DeepSearch 62 / 71 / 19.93 / 31
  - SiriusHelper 73 / 81 / 24.16 / 42
  - Meaning: with 100 cases, each point is one case. SiriusHelper solves 11 more cases than vanilla DeepSearch and 19 more than plain CoT. Even CoT with no knowledge gets 54%, so about half the benchmark is solvable from model knowledge plus the input text. The gain from the whole system over no-knowledge is +19 points. With one run per case and no confidence intervals, a 3-5 point gap (CoT vs RAG) is within noise for n=100 (a 95% binomial interval at ~60% is about ±10 points). The 11-point gap over vanilla DeepSearch is borderline without a paired test.
- **Table 2 (p. 10), flat vs hierarchical KB.** Vanilla DeepSearch F 62/71, H 65/73; SiriusHelper F 67/76 (27.78 s, 1.63 iterations), H 73/81 (24.16 s, 1.30 iterations). Meaning: the hierarchy gives +3 (vanilla) and +6 (SiriusHelper) points, and makes SiriusHelper faster by 3.62 s with 0.33 fewer retrieval rounds. The reflection filter gives +5 (flat) to +8 (hierarchical). Both effects are a few cases each. Average iterations are only 1.2-1.6, so most cases stop after one or two retrievals; the "multi-hop" loop is short in practice.
- **Table 3 (p. 10), remove one KB layer.** w/o SOP 63/69, 29.66 s, 2.10 iterations; w/o domain 66/75, 22.89 s, 1.17; w/o external 71/77, 24.11 s, 1.34; full 73/81, 24.16 s, 1.30. Meaning: SOPs matter most (-10 accuracy, -12 usefulness, +5.5 s, +0.80 iterations). Without SOPs the agent searches longer and is less right, which is the same story as our "no blueprint" condition. Web search adds only 2 points. Note a number mismatch: text says removing the domain layer lowers latency by 0.73 s (p. 10), but the table gives 24.16 - 22.89 = 1.27 s.
- **Table 4 (p. 11), backbone.** 30B: 73/81, 24.16 s, P90 42 s, 1.30 iterations; 235B: 74/82, 65.58 s, P90 102 s, 3.00 iterations. Meaning: a model ~8x larger (active 3B vs 22B) gives one more correct case and costs 2.7x latency. The knowledge structure, not model size, carries the gain. Only the planner and filter were swapped.

## Key findings to cite (with page numbers)

- SOPs are treated as "the first-priority knowledge source" for specialized troubleshooting (p. 4).
- SiriusHelper reaches 73% accuracy and 81% usefulness on 100 engineer-labelled cases, vs 62% / 71% for vanilla DeepSearch, 57% / 68% for RAG, 54% / 62% for CoT (p. 10, Table 1).
- Removing the SOP layer lowers accuracy by 10 points (73 to 63) and raises retrieval iterations by 0.80 (1.30 to 2.10) (p. 10, Table 3).
- Hierarchical vs flat KB: +6 accuracy and +5 usefulness points, 0.33 fewer retrieval rounds, 3.62 s faster (p. 10, Table 2).
- Reflection-based filtering adds +8 points accuracy and usefulness over naive DeepSearch at ~5 s more latency (p. 11).
- 235B backbone gives +1 point for +41.42 s mean latency (p. 11, Table 4).
- In production over 7 days, 33.5% of queries resolved without escalation; mean latency 15.05 s (p. 9).
- After adjusting for 24.1% ticket growth, ticket volume fell about 20.8% after deployment (pp. 9-10).
- 55% of benchmark cases lack error logs or SQL statements (p. 9).
- KB size: 679 SOP entries and 538 domain entries in five KBs (p. 9).
- Each sample inferred once, temperature 0.1 (p. 9).

## Quotable sentences

> "In this paper, we treat SOPs as the first-priority knowledge source for automated troubleshooting in specialized agents." (p. 4)

> "Compared with generic troubleshooting documents, SOPs are more actionable and structured. They specify the expected investigation path and the concrete operations at each stage, which reduces the search space and helps LLMs behave more stably in domain-specific troubleshooting scenarios." (p. 4)

> "Each step specifies (i) the target to inspect, (ii) the action to perform, and (iii) the expected observations that decide whether to continue to the next step or terminate when the root cause is confirmed." (p. 4)

> "This is because SOPs typically provide high-precision, workflow-oriented guidance that quickly narrows down the search space and reduces unnecessary retrieval iterations." (p. 10)

> "Each sample is inferred only once (i.e., we do not perform multiple runs or majority voting)." (p. 9)

> "Finally, only Flow-of-Action [17] explicitly emphasizes prioritizing SOPs over historical incident records." (p. 12)

## Methodology weaknesses and things glossed over

- **Possible test leakage, not discussed.** The 679 SOPs are partly distilled automatically from historical tickets (pp. 5-6), and the 100 test cases are also historical tickets from five months (p. 9). The paper never says whether the test tickets (or near duplicates) were excluded from SOP distillation. If an SOP was made from a test ticket, the SOP layer ablation (-10 points) measures lookup of the answer, not diagnosis skill.
- **No held-out or dev/test split.** Prompts, KB design and thresholds appear tuned on the same data that is reported. No frozen protocol.
- **Small n, one run, no statistics.** 100 cases, single inference, no confidence intervals or significance tests (p. 9). Most ablation gaps are 1-8 cases.
- **How accuracy is judged is not stated.** Ground truth is a canonical root cause (p. 9), but who decides a free-text answer matches it (human, LLM judge, rubric) is not said. Usefulness is judged by "human experts" (p. 9); number of judges and agreement are not reported. Judges likely knew which system produced which answer.
- **Benchmark selection.** "Challenging" cases chosen by on-call engineers (p. 9), criteria unstated. No per-category breakdown (OOM vs SQL syntax vs dependency).
- **Baselines are re-implementations of "core techniques"**, not the actual published systems (p. 9). RAG gets top-10, others top-5, so budget differs.
- **20.8% ticket reduction is weakly supported.** Observational before/after, four post-deployment months, growth-adjustment method not given, seasonality visible in Figure 6, no control group, no other changes ruled out (pp. 9-10). The defined "ticket escalation rate" is only given as one 7-day number (33.5% resolved) with no before value.
- **Untested components.** Routing accuracy, intent clarification, the Naive Bayes failure-cause assignment (threshold 0.8, nine causes not listed), Data Screener precision, SOP stability threshold value, and SOP quality (are distilled SOPs correct?) are never measured. The "continual self-enrichment shifts queries to higher layers" claim has no data.
- **Number mismatch:** domain-layer latency change is 0.73 s in text vs 1.27 s from Table 3 (p. 10).
- **Max iterations T, stability threshold, and number of generations N** (case study uses 3, p. 11) are not given as fixed settings.
- **No cost reporting** beyond latency: no tokens, no GPU-hours per query.
- **No limitations or threats-to-validity section** (p. 12).
- **SOPs are retrieved text, not executed checks.** The "expected observations" are read by the LLM; there is no tool that computes a verdict, so a correct SOP can still be applied wrongly. The paper does not test what happens when the wrong SOP is retrieved.

## Open questions the paper leaves

- How much of the SOP gain comes from SOPs distilled from the same tickets as the test set? Our work can answer the general question: we keep a held-out test set and freeze blueprints before testing.
- What happens when the agent follows a wrong SOP (misleading procedure)? Not tested. Our "wrong blueprint" condition answers this directly.
- How good is SOP retrieval/routing by text similarity when the symptom is not an error string (e.g., slow job, no logs)? 55% of cases lack logs (p. 9), but no split by that. Our selector evaluation on unknown problems addresses a similar question with kernel-trace evidence.
- Are auto-distilled SOPs correct? No expert audit rate is given. We could report blueprint validation per problem (tools-only sweep), which they lack.
- Does the approach work for performance problems (latency, contention) rather than error-message failures? Their cases are mostly crash/error types (OOM, syntax, dependency). Our work covers performance problems without error messages.
- Run-to-run variance of the agent at temperature 0.1? Not measured; we can report repeats.

## How we can use it

- **Related-work sentence (draft):** "Industry assistants such as SiriusHelper (Shen et al., 2026) store expert troubleshooting knowledge as structured SOPs and search them before other sources; removing the SOP layer cost 10 accuracy points on 100 production tickets. Their SOPs are retrieved as text by symptom similarity from error logs and user descriptions. Our blueprints instead pair the written procedure with trace-analysis tools that return a verdict, and they work on kernel traces of performance problems that carry no error message."
- **Method to borrow:**
  - The SOP field list (symptom signature, root cause, ordered steps with target / action / expected observation, resolution, provenance) is a near match to our blueprint sections. We can cite it as independent evidence that this structure is used in practice, and add a "provenance" field (hand-written vs derived from which runs) to our blueprints.
  - Multiple root-cause branches under one symptom (pp. 11-12): useful for our selector when two problems share a kernel symptom (e.g., run-queue growth from CPU cap vs noisy neighbour).
  - Stability check by generating N drafts and measuring agreement (p. 11): a cheap way to check our agent's run-to-run consistency.
  - Report retrieval/tool iterations alongside accuracy and latency, as they do; it shows the procedure narrows search.
- **Compare with our results:** Their SOP-removed drop (73 to 63, p. 10) is a reference point for our correct-blueprint vs no-blueprint gap. Their CoT-only baseline (54%) shows how much the LLM gets from input text alone; for us the analogous "no blueprint" baseline on kernel traces should be much weaker, since kernel traces carry no error string. Their 235B vs 30B result (+1 point, p. 11) supports a claim that procedure structure matters more than model size; we can test the same with our models.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me; to map later. Threats it raises against us, which we should pre-empt:
  - "Your blueprints were written from the same runs you test on" (the same leakage risk this paper has). Answer: frozen dev/test protocol with held-out test runs.
  - "Blueprints are just SOPs; what is new?" Answer: executable decision rule with a verdict line, per-problem trace tools, kernel-trace modality, wrong-blueprint test, selector.
  - "One run per case, n=100" style criticism: report repeats and intervals.
  - "Who wrote the blueprints, and can they be made automatically?" They auto-distill SOPs from tickets; we should say how blueprints are authored and whether derivation could be automated.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. It is a deployed LLM agent that diagnoses root causes using expert procedures (SOPs) plus platform tools that fetch job logs, metrics and configuration (p. 5). The SOP-first, top-down knowledge order is the same idea as our blueprint-first agent.
- Observability data: weak link. Inputs are user text, SQL, error logs and stack traces (pp. 3, 8-9). Metrics/logs from platform tools are mentioned but not evaluated separately.
- Kernel tracing: no link. No kernel or system traces are used, and the problems are mostly error-message failures, not performance problems.

## To verify

- Final venue: the PDF uses a PVLDB template with placeholder volume/pages/DOI (p. 1). Check whether it appears in PVLDB or another venue; until then cite as arXiv preprint.
- arXiv identifier 2605.00043v1 taken from the PDF margin (p. 1); confirm on arXiv.
- Values read from Figure 6 are approximate, read off the image.

## Terms

- SOP (Standard Operating Procedure): a written, step-by-step procedure that an operator follows to diagnose or fix a known kind of problem.
- RAG (Retrieval-Augmented Generation): the LLM first searches a document store and then writes its answer using the found passages.
- DeepSearch: an agent loop that searches, reads, and searches again with new queries until it has enough evidence to answer.
- Hierarchical knowledge base: knowledge stored in ranked levels so the agent searches the most trusted level first and moves down only if needed.
- Reflection / filter step: an extra LLM check that throws away retrieved passages that do not fit the current question before they reach the agent's context.
- Ticket escalation: a user question the assistant could not resolve that becomes a ticket for a human engineer.
- On-call engineer (OCE): the engineer on duty who handles user problems and incidents.
- P90 latency: the response time that 90% of requests are faster than.
- Naive Bayes assignment: a simple probability model that picks the most likely cause by multiplying how often each observed feature appears with that cause.
- Stability score: in this paper, how many of several independently generated SOP drafts agree on the same root cause.
- Hybrid retrieval: search that combines exact word matching with embedding (meaning-based) similarity.
- Mixture-of-experts model (e.g., Qwen3-30B-A3B): a large model where only a small part of the weights (here 3B of 30B) is used per token, which makes it faster.
- Test leakage: when information from the test cases is present in what the system was built or tuned on, which makes scores look better than they are.
