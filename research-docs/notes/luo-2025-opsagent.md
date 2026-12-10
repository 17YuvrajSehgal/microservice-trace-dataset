# OpsAgent: an evolving multi-agent system for incident management in microservices

## Citation

- **APA:** Luo, Y., Jiang, J., Feng, J., Tao, L., Zhang, Q., Wen, X., Sun, Y., Zhang, S., Liu, T., Zhang, W., & Pei, D. (2025). OpsAgent: An evolving multi-agent system for incident management in microservices. *arXiv preprint* arXiv:2510.24145v3 [cs.AI]. (Page header says ASE '26, October 12-16, 2026, Munich, Germany.)
- **In-text:** (Luo et al., 2025)
- **PDF:** `research-docs/papers/round1/Luo_2025_OpsAgent.pdf`
- **Version:** arXiv preprint, v3 dated 12 May 2026 (p. 1, side stamp). The pages carry an "ASE '26" running header (p. 2-12), so it is probably the ASE 2026 accepted or submitted version. The proceedings DOI and page range are not printed. Page numbers below are the PDF pages (1-12) and may differ from the published version. The code link is still an anonymous 4open.science link (p. 2, p. 10), which looks like a review-time artifact.
- **Cite key:** luo2025opsagent

```bibtex
@article{luo2025opsagent,
  author  = {Luo, Yu and Jiang, Jiamin and Feng, Jingfei and Tao, Lei and Zhang, Qingliang and Wen, Xidao and Sun, Yongqian and Zhang, Shenglin and Liu, Tong and Zhang, Wenjie and Pei, Dan},
  title   = {OpsAgent: An Evolving Multi-agent System for Incident Management in Microservices},
  journal = {arXiv preprint arXiv:2510.24145},
  year    = {2025},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

OpsAgent is a recent (ASE '26) LLM multi-agent RCA system on metrics, logs and app traces, with a small local model (14B) and a production deployment (Lenovo, 10,492 incidents). It explicitly argues **against static SOPs** (it names Flow-of-Action and D-Bot) and replaces them with auto-learned knowledge (PPO fine-tuning + a reflection knowledge base). That is the opposite design choice to our hand-written, evidence-checked blueprints, so it belongs in related work and in our discussion of "why not learn the knowledge automatically". Its "data processor turns raw data into text" ablation also supports our tool-first design.

## At a glance

| Item | Detail |
| --- | --- |
| Type | method (plus industrial deployment report) |
| Data source | OpenRCA benchmark (Telecom, Bank, Market systems); Lenovo production (VictoriaMetrics metrics, OpenTelemetry logs and traces) (p. 6, p. 8) |
| Scope (country, system, domain) | Microservice incident management: anomaly detection (AD), failure triage (FT), root cause localization (RCL) |
| Period | Deployment: 53 days (p. 8); exact dates not given |
| Sample size (N, unit) | OpenRCA: 335 incident cases, 68 GB telemetry; 60/40 random split, so the test set is about 133 cases (my computation, see Table 1 notes). Deployment: 10,492 incidents; 150 rated by OCEs (p. 6, p. 8-9) |
| Main method | Training-free data processor (3-sigma + CNN shape label for metrics, keyword + Drain3 + TF-IDF for logs, p95 per call type for traces) turns data into text; 3 task agents (AD, FT, RCL) with CoT and cross-review; self-evolution by PPO fine-tuning + reflection knowledge base (RAG) |
| Evaluation (metric, baseline) | Correct (all requested subtasks right) and Partial (at least one right), % of queries; time per case. Baselines: CoT, ReAct, Reflexion (same small LLMs), RCA-Agent (Claude 3.5 Sonnet), ART (deep learning) (p. 6-7) |
| Main finding (one line, with number) | Avg Correct 16.54% vs 11.28% for RCA-Agent with Claude 3.5 Sonnet (a relative +46.63%, absolute +5.26 points, about 7 more test cases out of 133) (p. 7) |

## Section-by-section notes

### Abstract
- OpsAgent is a "lightweight, self-evolving multi-agent system" for incident management (IM). Three parts: a training-free data processor that turns metrics, logs and traces into text; a multi-agent collaboration that makes reasoning "transparent and auditable"; and a "dual self-evolution mechanism" (internal model updates plus external experience) (p. 1).
- Claims state-of-the-art on OpenRCA and a Lenovo production deployment (p. 1).

### 1. Introduction
- Motivation: the 12 June 2025 Google Cloud outage, about eight hours, more than 80 GCP services hit (p. 1).
- IM = AD + FT + RCL (p. 1).
- Critique of deep-learning IM: black box, poor generalization, needs retraining per system (p. 1).
- Critique of LLM IM: depends on large closed models (cost, privacy) and does "shallow similarity matching" without step-wise reasoning over raw data (p. 2).
- Three challenges (p. 2):
  - C1: generalize across heterogeneous systems. Agents that each read a different modality form "divergent understandings" of the same incident.
  - C2: interpretable reasoning. Roles must be neither too coarse nor too fine.
  - C3: continual capability growth. They say D-Bot and Flow-of-Action "are built on closed-source LLMs with fixed capabilities (e.g., GPT-4) and static SOPs" with no mechanism to learn (p. 2). They also say relying only on external knowledge "(e.g., SOPs and knowledge base) limits the improvement of the agent's intrinsic reasoning capability" (p. 2).
- Uses a 14B open model as the reasoning core (p. 2).
- Contributions: the system, the dual self-evolution, OpenRCA evaluation + Lenovo deployment, released code/prompts/data (p. 2).

### 2. Background
- 2.1 Metrics, logs, traces defined (p. 3). No kernel data anywhere.
- 2.2 RL and PPO: clipped objective limits policy updates (p. 3).
- 2.3 RAG (p. 3).
- 2.4 Problem: input is a natural-language query q and data X = (metrics, logs, traces). Output (t, c, r): root-cause time, failure type from a fixed category set, root-cause component from a fixed set (p. 3). So FT and RCL are closed-set classification, not open diagnosis.

### 3. Methodology
- 3.1 Overview: each module maps to one challenge (C1 data processor, C2 multi-agent, C3 self-evolution) (p. 3).
- 3.2 Training-free data processor (p. 3-4, Fig. 2, Fig. 3):
  - Metrics: 3-sigma in a sliding window, |x - mu| / sigma > 3; a pre-trained CNN (20 steps before, 10 after) gives a shape label like "spike"; output text `<instance, metric, pattern: time, deviation = k sigma>`; keep top-5 pods and top-5 metrics by deviation (p. 4). Note the CNN is trained ("We trained this CNN", footnote 2, p. 4), so "training-free" is not fully true.
  - Logs: keyword filter (fatal, error, crash, fail); Drain3 templates; rank by TF-IDF; keep templates above the 80th percentile; dedupe same template within one minute (p. 4).
  - Traces: span is high latency if above the p95 of its call type; group by 60 s window and callee (count, max latency, callers); count three-hop call paths (grandparent, caller, callee) (p. 4).
- 3.3 Multi-agent collaboration (p. 4-5, Fig. 4):
  - Each agent is defined by an "agent profile" prompt: name, task, instructions, examples (p. 4).
  - Intent Interpreter pulls the time window and tasks from the query; Orchestrator fetches data and runs the processor; three expert agents (Anomaly Sentinel = AD, Failure Diagnoser = FT, Root Detective = RCL) reason with CoT in parallel over the same text (p. 4).
  - Roles follow tasks, not modalities, to avoid "early information asymmetry" (p. 4).
  - Cross-review: each agent's answer goes to the other two; they return "review advice"; then each refines. All messages go into the Root Cause Report (p. 5). The number of review rounds and the stop rule are not stated ("When refinement terminates", p. 4).
  - Online: engineers try a mitigation; if it fails, the query is re-run with "The answer is wrong" feedback until mitigation works (p. 5, Fig. 4). Offline: reports feed self-evolution (p. 5).
- 3.4 Self-evolution (p. 5-6, Fig. 5):
  - PPO on each of the three expert agents. Reward = alpha x accuracy + (1 - alpha) x reasoning. Accuracy is 5 if correct, 0 if wrong. Reasoning is the mean of four 0-5 scores (consistency, clarity, relevance, rationality) given by a judge model, Qwen3-235B-A22B (p. 5-6). The value of alpha used is not reported.
  - Reflection: after a correct diagnosis, the agent writes a `<symptoms, experience>` entry, embedded with Sentence-Transformer, stored in faiss; one knowledge base per agent (p. 6). New case: agent writes a symptom key, retrieves, injects into prompt. Same key: conflict means the newer replaces the older; complementary means merge. Empty retrieval falls back to plain CoT (p. 6).
  - They frame this as like OCEs who "distill repeated operational experience into shared troubleshooting guides" (p. 6). So the knowledge base is an automatic, unreviewed version of a troubleshooting guide.

### 4. Experiments
- 4.1.1 Datasets: OpenRCA, 335 cases, 3 systems, over 68 GB. Telecom: 5 failure types, 43 candidate components. Bank: 8 types, 14 components. Market: 15 types, 56 components (p. 6). Labels checked by 3 engineers (from OpenRCA) (p. 6).
- 4.1.2 Baselines: ART (deep learning), RCA-Agent (OpenRCA's own agent) with Claude 3.5 Sonnet because it "becomes ineffective when instantiated with ≤20B-scale models" (p. 7); CoT, ReAct, Reflexion with three small models: Qwen2.5-14B-Instruct-1M, gpt-oss-20b, Phi-3-medium-128k-instruct (p. 7). Excluded: DeepHunt, DiagFusion, mABC, ICL_RCA, COMET (do not cover all tasks), RCACopilot (not open source) (p. 7). Flow-of-Action and TrioXpert (same group, ref [34]) are not compared.
- 4.1.3 Metrics: AD right if within ±60 s; FT and RCL right only on exact Top-1 match. Correct = share of queries where every requested subtask is right; Partial = at least one right (p. 7).
- 4.1.4 Implementation: random 60/40 split of the data into train and test; server with 16-core Xeon Gold 5416S, 376 GB RAM, 8 GPUs of 48 GB; each experiment repeated five times and averaged (p. 7). No standard deviation is reported anywhere.
- 4.2 Performance: OpsAgent best average under every seed LLM; "surpassing the SOTA by 46.63% in Correct and 27.90% in Partial" (p. 7). Time per case about 1 minute; CoT about 20 s; RCA-Agent close to 5 minutes because it regenerates code on errors; ART fastest (p. 8).
- 4.3 Ablation (Table 2, p. 8): removing the data processor is worst (2.26 Correct); raw (but filtered) numeric input makes LLM reasoning "unstable" (p. 8). Removing cross-review drops to 6.77. PPO only 10.53, reflection only 12.78, both 16.54.
- 4.4 Self-evolution (Table 3, p. 8): Correct rises 8.27 → 12.03 → 14.29 → 16.54 as training share goes 0 → 20 → 40 → 60%; test set is held out (p. 8).

### 5. Discussion
- 5.1 Deployment at Lenovo with Qwen2.5-14B: about 2.5 x 10^4 infrastructure instances; 53 days; 10,492 incidents (p. 8).
  - Accuracy 84.09%, defined as the final validated report naming the right reason and component, "as verified through OCE-confirmed mitigation" (p. 8-9).
  - Higher than OpenRCA because production queries include alert information (p. 9).
  - Manual: 3 OCEs about 2.5 hours per incident; OpsAgent 126 seconds (p. 9).
  - About 70% of incidents are routine (e.g., disk space exhaustion, proxy misconfiguration): 97% accuracy, 30 s. The rest (cross-component, ambiguous, incomplete evidence): 54% even with up to three re-analysis rounds (p. 9). Check: 0.7 x 97 + 0.3 x 54 = 84.1, matches 84.09%.
  - Self-evolution benefit is described only in words ("some complex incidents ... could later be diagnosed correctly in a single attempt") (p. 9). No numbers over time.
- 5.2 Case study (Fig. 6, p. 9): order service failures; db-03 disk utilization spike at 09:12 (7.5 sigma), "No space left on device" logs, slow calls order-service → db-03; agents agree on disk exhaustion at db-03; OCE frees disk; case fed back to self-evolution.
- 5.3 Interpretability (Fig. 7, p. 9): 150 random incidents, three frontline OCEs, 1-5 scale. Means: consistency 4.6, clarity 4.3, relevance 4.7, rationality 4.0.
- 5.4 Lessons: a diagnosis alone is not enough, OCEs need evidence and a traceable reasoning process; even wrong reports help (p. 10). Static IM degrades as new incident types appear, so feedback is needed (p. 10).

### 6. Related work
- 6.1 Deep learning IM: unimodal then multimodal (ART, DeepHunt, DiagFusion); limits: overfit, black box, static (p. 10).
- 6.2 LLM IM: Ahmed et al. fine-tuned GPT-3.x; RCACopilot and Zhang et al. use retrieved similar incidents; limits: surface similarity, no transparent reasoning, closed models (p. 10). MAS: mABC (blockchain-style voting), TrioXpert (modality-specific preprocessing), D-Bot (database diagnosis, roles like CPU and network) (p. 10). OpenRCA: even top closed models "only achieve 11.34% accuracy" (p. 10).
- Table 4 (p. 10): a self-scored check-box table; only OpsAgent gets full marks on all four (generalizable, interpretable, cost-efficient, self-evolving).

### 7. Conclusion
- Restates the three modules and claims the pattern can generalize to other "massive, heterogeneous data" problems (p. 10).

### 8. Data availability
- Code, prompts and data at an anonymous 4open.science link (p. 10). I did not check whether it is still live.

### References (p. 11-12)
- Useful leads: Flow-of-Action [24] (SOP-enhanced MAS), D-Bot [57], OpenRCA [44], TrioXpert [34], RCACopilot [5], Roy et al. ReAct for RCA [27], ART [35].
- Small inconsistency: ReAct is cited as [46] in 4.1.2 but as [27] (Roy et al.) in Table 1 and 4.2 (p. 7).

## Tables and figures explained

All figures and tables were viewed as page images (pages 2-10).

- **Fig. 1 (p. 2):** concept: a lightweight LLM alone gives an "unreliable report"; with the three modules it gives a root cause report (time, reason, component, each with evidence). No data.
- **Fig. 2 (p. 3):** the data processor pipeline per modality. Matches the text in 3.2.
- **Fig. 3 (p. 4):** example text the agents see. Metrics from OpenRCA (e.g., "Mysql02 | ... sdb_DSKBps | Single spike: 14:15:00, deviation_score ≈ 7.7σ"), a GC log line, high-latency span records, and three-hop path counts. Useful: shows the exact granularity of evidence. Note the trace example is self-calls ("IG01 → IG01 → IG01", 1804 times), which shows the summary can be dominated by uninformative patterns.
- **Fig. 4 (p. 5):** workflow, agent profile template, cross-review, online re-analysis loop ("The answer is wrong. You need to find out the true answer.").
- **Fig. 5 (p. 6):** reward formula and an example reasoning score of 3.75 (mean of 3.4, 3.9, 2.9, 4.8); reflection knowledge base with faiss per agent. The bar values in the figure image (3.4, 3.9, 2.9, 4.8) are in a different order from the text extract, but the mean is 3.75 either way.
- **Table 1 (p. 7):** main comparison. Values are % of test queries.
  - From the numbers, the test set sizes are Telecom 20, Bank 54, Market 59, total 133 (my inference: every Telecom value is a multiple of 5, Bank 18.52 = 10/54, Market 10.17 = 6/59, Avg 0.75 = 1/133). So "Avg" is pooled over cases, and Telecom has only 20 cases, so one case = 5 points.
  - OpsAgent (Qwen 14B): Correct 16.54 (22 of 133 cases), Partial 41.35 (55 of 133). RCA-Agent (Claude 3.5): 11.28 (15 cases) / 32.33 (43 cases). The headline "+46.63%" is a relative gain (16.54 / 11.28). In absolute terms it is +5.26 points, about 7 more fully correct cases.
  - Bank: OpsAgent 18.52 vs RCA-Agent 16.67, a gap of one case out of 54.
  - gpt-oss-20b OpsAgent: Telecom 40.00 (8 of 20) but Bank 5.56 and Market 6.78, avg 11.28, the same as RCA-Agent. So with this model OpsAgent only ties the Claude baseline. With Phi-3 it is far below (3.01). The method depends strongly on the base model, as the authors admit (p. 8).
  - CoT, ReAct, Reflexion are near zero (0 to 2.26 Correct). ART: 0.75 Correct (1 case), 17.29 Partial, 2.27 s per case.
  - Time: OpsAgent 71.18 s (Qwen), RCA-Agent 287.71 s. ReAct and Reflexion are slower than OpsAgent.
  - Overall meaning: even the best system fully solves only about 1 in 6 test queries. The task is still mostly unsolved.
- **Table 2 (p. 8):** ablation, Qwen 14B, avg Correct/Partial. No data processor 2.26/6.02 (3 cases); no cross-review 6.77/21.80; no reflection (PPO only) 10.53/26.32; no PPO (reflection only) 12.78/33.08; OpsAgent 0% (no self-evolution) 8.27/27.07; full 16.54/41.35. In cases: base 11, PPO-only 14, reflection-only 17, both 22. Removing cross-review (9 cases) is below the no-training base (11 cases), which suggests the A2 variant is the trained system minus cross-review, but the paper does not say whether A1/A2 include self-evolution. The main lesson for us: the textual summary step matters most (8.27 → large drop without it, though the exact A1 setup is vague).
- **Table 3 (p. 8):** Correct 8.27, 12.03, 14.29, 16.54 for 0, 20, 40, 60% training data. In cases: 11, 16, 19, 22. Monotone but small steps (3 to 5 cases each), no error bars, one ordering of training data. Partial at 0% is 27.06 here and 27.07 in Table 2 (rounding mismatch).
- **Fig. 6 (p. 9):** case study (disk full on db-03). An easy, single-cause, log-explicit case ("No space left on device"). It shows the pipeline but not the hard 30% of cases.
- **Fig. 7 (p. 9):** OCE ratings 4.6, 4.3, 4.7, 4.0 out of 5. These are the same four dimensions the PPO judge rewards, so the model was trained toward the rubric used to rate it.
- **Table 4 (p. 10):** self-assessed capability table (full / partial / none bars). Not evidence; no criteria are given for the bars.

## Key findings to cite (with page numbers)

- OpsAgent with Qwen2.5-14B gets 16.54% Correct and 41.35% Partial on the OpenRCA test split, vs 11.28% / 32.33% for RCA-Agent with Claude 3.5 Sonnet (p. 7, Table 1).
- Claimed relative gain: 46.63% Correct, 27.90% Partial (p. 7).
- Average time per case about 71 s for OpsAgent vs about 288 s for RCA-Agent (p. 7, Table 1; "close to 5 minutes", p. 8).
- Without the data processor, Correct falls to 2.26% (p. 8, Table 2).
- Self-evolution: Correct 8.27% with 0% training data, 16.54% with 60% (p. 8, Table 3).
- Production: 10,492 incidents over 53 days; 84.09% accuracy; routine incidents (about 70%) 97% at 30 s; hard incidents 54% with up to three re-analysis rounds (p. 8-9).
- Manual baseline cited: 3 OCEs about 2.5 hours per incident vs 126 s for OpsAgent (p. 9).
- OCE ratings of 150 reports: 4.6 / 4.3 / 4.7 / 4.0 on consistency, clarity, relevance, rationality (p. 9).
- OpenRCA top closed-model methods reach only 11.34% (p. 10, citing OpenRCA).

## Quotable sentences

> "Existing MAS-based approaches, such as D-Bot [57] and Flow-of-Action [24], are built on closed-source LLMs with fixed capabilities (e.g., GPT-4) and static SOPs, neither of which provides mechanisms for autonomous learning or capability evolution, making them ill-suited to adapt to novel incidents." (p. 2)

> "relying solely on external knowledge (e.g., SOPs and knowledge base) limits the improvement of the agent's intrinsic reasoning capability." (p. 2)

> "We observed that LLMs struggle to deal with massive numerical inputs, leading to unstable reasoning, while structured textual descriptions expose salient cues and enable more reliable inference." (p. 8)

> "In practice, OCEs need clear evidence and a traceable reasoning process to understand why a conclusion is reached." (p. 10)

> "much like OCEs who distill repeated operational experience into shared troubleshooting guides." (p. 6)

## Methodology weaknesses and things glossed over

- **Small test set, no variance.** About 133 test cases, 20 of them Telecom (my inference from the numbers). Five repeats are claimed (p. 7) but no standard deviation, confidence interval or significance test is given. The headline gain over RCA-Agent is about 7 cases. All reported values fall exactly on single-run fractions (k/20, k/54, k/59, k/133), which is odd if five runs were averaged; I am not sure what it means, but it should be asked.
- **Relative vs absolute gain.** "+46.63%" (p. 7) is a ratio of two small numbers; the absolute gap is 5.26 points.
- **No cross-system test of "generalizable".** The 60/40 split is random over all 335 cases (p. 7), so train and test share the same three systems and failure types. PPO and the knowledge base learn from the same systems they are tested on. A leave-one-system-out test is missing. The generalization claim rests on the training-free processor, which is not tested on an unseen system either.
- **Unclear baseline inputs.** The paper does not say whether CoT, ReAct and Reflexion received the same textual descriptions or raw data. If raw, most of the gap is the data processor (A1 ablation hints at this), not the multi-agent design.
- **Closed label sets.** FT and RCL pick from fixed category and component lists (p. 3). This is classification with hints, not open diagnosis.
- **Reward rubric = evaluation rubric.** The PPO judge scores consistency, clarity, relevance, rationality (p. 6). The OCE study rates the same four dimensions (p. 9). The system is trained toward the rubric it is later rated on. Alpha is not reported.
- **"Training-free" is partly not.** The metric shape CNN is trained by the authors (footnote 2, p. 4); thresholds (3 sigma, 80th percentile, p95, top-5, 60 s) are fixed by hand with no sensitivity study.
- **Deployment accuracy is generous.** It counts the final validated report after up to three re-analysis rounds with "wrong" feedback (p. 5, p. 9). It is not first-attempt accuracy. Queries include alerts (p. 9). No baseline system was run in production. The 2.5 hours manual time is not measured the same way as 126 s.
- **Self-evolution in production has no numbers.** Only anecdotes (p. 9). Knowledge base growth, conflicts replaced, and drift are not reported.
- **Interpretability study is weak.** Three OCEs who are system users, no inter-rater agreement, no comparison condition, no blinding (p. 9).
- **Cost is only latency.** No GPU hours for PPO, no token counts, no hardware per inference; training uses 8 x 48 GB GPUs (p. 7).
- **Missing baselines.** Flow-of-Action (the SOP system they criticize) and TrioXpert (same group) are not compared. RCA-Agent is run with Claude 3.5 only; OpsAgent is not run with Claude, so model size and method are mixed.
- **Ablation design is unclear.** Whether A1 and A2 include self-evolution is not stated; cross-review rounds and stop rule are not given (p. 4-5).
- **Knowledge base risk.** Entries come only from correct cases (p. 6), but "correct" in production means mitigation worked, which can happen for the wrong reason. Newer entries silently replace older ones on conflict. No human review step.

## Open questions the paper leaves

- Does OpsAgent work on a system it never saw (no PPO, no knowledge base from that system)? Our held-out problems and two applications could test the analogous question for blueprints.
- How much of the gain is the data processor alone vs the agents? A "CoT + same textual descriptions" baseline is missing. Our tools-only sweep is exactly this kind of control.
- Does the auto-built knowledge base converge to something like a written SOP? Could a human read and audit it? Our blueprints are the human-written end of this axis.
- How does accuracy change on the hard 30% (cross-component, ambiguous) cases? These are where our kernel-level signals (scheduling, locks, I/O waits) might add evidence that metrics/logs/spans do not show.
- What is the variance across the five repeats?
- Would OS-level causes (CPU throttling, noisy neighbor, memory pressure) be found from metrics/logs/traces alone? The paper does not break results down by failure type.

## How we can use it

- **Related-work sentence (draft):** "OpsAgent (Luo et al., 2025) replaces static SOPs with knowledge that the system learns on its own, through PPO fine-tuning and a reflection knowledge base, and reaches 16.54% full accuracy on OpenRCA with a 14B model. Its knowledge is learned from labelled cases of the same systems it is tested on, and it uses metrics, logs and application traces only. Our blueprints are written by hand, checked against data, and paired with kernel-trace tools."
- **Method to borrow:**
  - The Correct / Partial split across subtasks (p. 7) is a clean way to report multi-part diagnoses (we could report root cause vs mechanism vs component).
  - The A1 ablation idea (raw data vs summarized text) maps to our "agent without tools" or "raw trace" condition.
  - The training-budget curve (Table 3) is a model for a "number of blueprints available" curve.
  - Report production outcome by routine vs hard incidents (70/30 split, p. 9) for our industry case.
- **Compare with our results:** Their absolute accuracy (16.54% on OpenRCA) is low because OpenRCA queries are hard and open; our per-problem accuracy with the right blueprint will look much higher, so we must explain the task difference (labelled controlled faults, one problem per run) to avoid an unfair comparison. Their latency (71 s per case, local 14B) is a reference point for our cost section.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me. Threats a reviewer could raise against us from this paper:
  - "Blueprints are static SOPs; OpsAgent shows SOPs cannot evolve" (p. 2). We need a clear answer: blueprints are audited and evidence-checked; learned knowledge can absorb wrong lessons; and we could show how a new blueprint is added.
  - "Why not learn the knowledge automatically from the 1079 labelled runs?" A reflection or retrieval baseline over our runs would answer this.
  - "Random split leaks system knowledge." Our frozen dev/test protocol with a held-out test set is stricter than their random 60/40 split; we should say so.
  - "Report variance." They do not, but a reviewer will ask us. We should report repeats and spread.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. Same task family (LLM agents doing RCA on microservices), same kind of evaluation (benchmark + industry deployment).
- Observability data: uses metrics, logs and distributed traces; no kernel traces at all. Their deployed failure types (disk exhaustion, proxy misconfiguration, p. 9) are ones a kernel trace could also show, but they never use OS-level events.
- Expert knowledge: their knowledge is learned (PPO weights + auto-written `<symptoms, experience>` entries). Ours is hand-written blueprints with decision-rule tools. This is the main design contrast for our related-work section.
- Data reduction: their processor (fixed statistics turning data into text) is the same idea as our trace-analysis tools that emit verdict lines; their A1 ablation (p. 8) is outside evidence that reducing raw data before the LLM is needed.

## To verify

- Whether the paper is published in ASE 2026 proceedings, and its DOI and page range (only the "ASE '26" running header is printed).
- Whether arXiv v1 was posted in 2025 (the ID 2510 suggests October 2025, but the PDF only shows v3, 12 May 2026). Year 2025 in the citation is based on the arXiv ID; confirm.
- Whether the anonymous repo link is still live.
- My inferred test-set sizes (20 / 54 / 59 = 133) come from the percentages, not from the paper; confirm against OpenRCA's per-system case counts.
- Whether the "five repeats" averaging is real (values match single-run fractions).

## Terms

- Incident management (IM): the full job of noticing, classifying and finding the cause of a production failure.
- Anomaly detection (AD): here, finding the earliest time when abnormal behavior starts.
- Failure triage (FT): picking the failure type from a fixed list of types.
- Root cause localization (RCL): picking the faulty component (node, pod, service) from a fixed list.
- OCE (on-call engineer): the engineer on duty who handles incidents.
- OpenRCA: a public benchmark of 335 incident cases from three systems, where an LLM must find root-cause time, reason and component from telemetry.
- Multi-agent system (MAS): several LLM agents with different roles that work together on one task.
- Cross-review: each agent reads and criticizes the other agents' answers, then refines its own.
- Chain-of-Thought (CoT): prompting the model to write its reasoning step by step before the answer.
- ReAct: an agent pattern that alternates reasoning steps and tool calls.
- Reflexion: an agent pattern that reflects on past attempts in words and tries again.
- PPO (proximal policy optimization): a reinforcement learning method that updates a model in small, limited steps to raise a reward.
- Reward model / LLM judge: a (usually larger) model that scores outputs so the scores can be used as a training reward.
- RAG (retrieval-augmented generation): fetching related stored text and adding it to the prompt before the model answers.
- Faiss: a library for fast search over vector embeddings.
- Sentence-Transformer: a model that turns a sentence into a vector so similar sentences can be found.
- Drain3: a log parser that groups log lines into templates by replacing variable parts.
- TF-IDF: a score that ranks a term high when it is common in one place but rare overall.
- 3-sigma rule: flag a value as abnormal if it is more than three standard deviations from the mean.
- Three-hop call path: a chain grandparent → caller → callee taken from distributed-trace spans.
- Correct / Partial (OpenRCA style): share of queries where all requested subtasks are right / at least one is right.
- Seed LLM: the base model used inside an agent framework.
