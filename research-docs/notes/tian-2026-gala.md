# GALA+: graph-guided LLM agents for microservice RCA and incident response

## Citation

- **APA:** Tian, Y., Liu, Y., Chong, Z., Huang, Z., Li, Y., & Jacobsen, H.-A. (2026). GALA: Graph-Augmented LLM Agents for Root Cause Analysis and Incident Response in Microservices. In *Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (ASE '26)*, Munich, Germany (pp. 55–67). ACM. https://doi.org/10.1145/3832783.3834335
- **In-text:** (Tian et al., 2026)
- **PDF:** `research-docs/papers/round1/Tian_2026_GALA.pdf`
- **Version:** Published (ACM camera-ready, CC-BY 4.0, "Received 2026-03-26; accepted 2026-06-18", p. 13). First author Yifang Tian, year 2026: confirmed on p. 1. Page refs below are PDF pages 1–13. The printed proceedings pages are 55–67 (printed = PDF page + 54).
- **Cite key:** tian2026gala

```bibtex
@inproceedings{tian2026gala,
  author    = {Tian, Yifang and Liu, Yaming and Chong, Zichun and Huang, Zihang and Li, Yiran and Jacobsen, Hans-Arno},
  title     = {GALA: Graph-Augmented LLM Agents for Root Cause Analysis and Incident Response in Microservices},
  booktitle = {Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (ASE '26)},
  year      = {2026},
  pages     = {55--67},
  publisher = {ACM},
  address   = {Munich, Germany},
  doi       = {10.1145/3832783.3834335}
}
```

Note: the title says "GALA", but the system in the paper is called "GALA+". "GALA" is their earlier arXiv version (arXiv:2508.12472, ref [55], p. 12), which they use as a baseline.

## Why it matters for our paper (2–4 lines)

This is a very close neighbour of ours, published at ASE 2026, in the same lab city (U of Toronto). It is an LLM agent for microservice RCA, it runs on Train Ticket, and it beats an SOP-based agent (Flow-of-Action) by about 26 points AC@1. It uses no written expert procedure at all; the "knowledge" is the service graph plus fixed scoring formulas. We need it in related work, and we must answer the reviewer question it raises: "a graph-guided generic agent beats SOP agents; why are your per-problem blueprints better?" It also shows the kind of evaluation an ASE reviewer now expects (many baselines, McNemar test, LLM sweep with cost, human SRE study).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (multi-agent LLM pipeline) + an evaluation framework (SURE-Score) |
| Data source | RCAEval benchmark cases for Online Boutique (OB) and Train Ticket (TT) [43]; plus 100 sampled cases of AegisLab [16] (details only in a separate tech report) (p. 6) |
| Scope (country, system, domain) | Microservice apps on Kubernetes-style pods; industry partner "Company A" for the evaluation checklist (p. 6) |
| Period | Not stated |
| Sample size (N, unit) | 90 fault cases on OB (5 services x 6 fault types x 3 reps), 90 on TT; 100 on AegisLab (p. 6) |
| Main method | 4 phases: (I) BARO metric ranking + STRIX trace/graph ranking, fused by an LLM "Consolidation Agent"; (II) per-pod "diagnostic bundle" (metrics JSON, 1-hop subgraph, distilled error logs); (III) parallel Investigator agents that expand to graph neighbours when confidence < threshold; (IV) Evidence Synthesis Agent + Remediation Agent (pp. 2–5) |
| Evaluation (metric, baseline) | AC@1, AC@3, MRR at pod level (fault type not required); 13 non-LLM and 6 LLM baselines; time and tokens; McNemar test; SURE-Score (LLM-judge checklist); 3 human SREs; 7 LLMs with cost (pp. 6–10) |
| Main finding (one line, with number) | GALA+ reaches 74.44% AC@1 on OB and 73.33% on TT, vs 48.35% / 47.78% for Flow-of-Action, the best LLM baseline (p. 7, Table 1 p. 8) |

## Section-by-section notes

### Abstract

- Three problems they target: single-modality methods; LLM agents that explore without limits and hallucinate; systems that stop at a ranking and give no incident response (p. 1).
- GALA+ = graph-guided investigation + STRIX (a trace and graph scoring module) + SURE-Score (an evaluation framework built with industry SREs) (p. 1).
- Claim: more than 25 percentage points AC@1 above the best LLM baseline; highest SURE-Score and human SRE ratings (p. 1).

### 1. Introduction

- Motivating example (Figure 1, p. 2): alert on S4, real cause is a CPU slowdown in its callee S5. Three challenges: the alerted service is not the cause; modalities disagree; engineers also need an explanation and actions (p. 1).
- Statistical methods are single-modality or static heuristics; multi-modal fusion methods "collapse" data into one representation and lose modality-specific signals (p. 1).
- Their own empirical claim: unconstrained multi-agent reasoning searches the whole service space and causes "excessive search overhead, hallucination, and hypothesis drift" (p. 2).
- NLG metrics (BLEU, ROUGE, BERTScore) cannot judge causal grounding of RCA text (p. 2).
- Three contributions: dual-signal hypothesis generation; graph-guided agentic investigation; incident response generation + SURE-Score (p. 2).

### 2. Problem Statement

- Three modalities only: metrics, logs, distributed traces. The service dependency graph is built from span parent links and treated as a DAG (p. 2).
- A root cause = "the specific pod and failure mode (e.g., CPU hog in order-service) that, when addressed, resolves the incident" (p. 2).
- Required outputs: a ranked pod list, an incident summary across all three modalities, and three remediation steps (immediate, permanent, preventative) (p. 2).
- Note: the definition includes failure mode, but the ranking metric later ignores it (p. 7). See weaknesses.

### 3. The GALA+ Design

**3.1 Initial hypothesis generation (pp. 3–4).**
- Logs are left out of Phase I because many faults produce no error logs (p. 3).
- 3.1.1 Metrics: BARO (Bayesian online change-point detection + causal DAG) gives ranking R_M, with a fault type per service (p. 3). They cite [42] that such methods get edge direction wrong and cannot tell real anomalies from normal noise (p. 3).
- 3.1.2 STRIX (traces): build a weighted call graph from spans, with latency stats (mean, P50, P95, P99, max, std, total) and call volume per node and edge (p. 3). Three scores per service:
  - Instability phi1 = p99 / p50 of incoming calls (tail vs median) (p. 3).
  - Centrality phi2 = PageRank x (1 + in-degree) / (1 + out-degree). It favours services that many others call (p. 3).
  - Impact phi3 = TotalLatency x max(0, 1 − max callee AvgLatency / own AvgLatency): how much of the latency is the service's own work, scaled by traffic (pp. 3–4).
  - Combined with Reciprocal Rank Fusion, RRF(v) = sum of 1/(60 + rank) over the 3 scores (p. 4). RRF works on ranks, so no scale tuning is needed.
- 3.1.3 Consolidation Agent (an LLM) merges R_M and R_T: services in both get the highest confidence, trace-only ones get a guessed fault type and medium confidence, metrics-only ones the lowest (p. 4). Output: R_C with confidence c in [0,1] per candidate.

**3.2 Pod-centric context synthesis (p. 4).**
- Per pod: per-second metric values in a window [tau − dtau, tau + dtau] around the alert time, as JSON. They replaced an earlier design that sent Base64 line-chart images; JSON "reduces token consumption while improving diagnostic accuracy" (p. 4). No numbers given for this.
- 1-hop subgraph with call volume and latency stats.
- LogDistiller: keep error and exception lines, sorted and de-duplicated; sample if over budget; add a few normal lines so the agent can tell "silent failure" from "no logs" (p. 4).
- Bundle D_i = {metrics JSON, adjacency list, log list} in one text template (p. 4).
- The alert onset time tau comes "from the incident alert" (p. 4). In benchmark cases this is presumably the known injection time; see weaknesses.

**3.3 Graph-guided agentic investigation (pp. 4–5, Algorithm 1 p. 5).**
- Top-k candidates from R_C are investigated in parallel. Each Investigator returns confidence, evidence summary, causal explanation, and supporting / contradicting factors, all written to a shared memory M (p. 4).
- If confidence >= theta, stop. Otherwise look at graph neighbours (callers and callees) in random batches of size b, stopping when one neighbour reaches theta (p. 4–5).
- Worst-case work O(k * Delta), Delta = max degree (p. 5). Only one hop is expanded; there is no recursion past the neighbours in Algorithm 1.

**3.4 Diagnostic synthesis and incident response (p. 5).**
- Evidence Synthesis Agent produces the final ranking under two written rules: "signal anchoring" (Phase I confidences are priors, so a locally persuasive story cannot override strong system evidence) and "chain coherence" (rank 1 must explain the symptoms seen in the other branches) (p. 5).
- Remediation Agent writes an incident summary and three actions: immediate mitigation, permanent fix, preventative measure (p. 5).

### 4. Human-Guided Evaluation of RCA Reports (SURE-Score)

- Step A, checklist (p. 6): four dimensions co-designed with Company A: Evidence Groundedness, Operational Feasibility, Diagnostic Precision, Triage Logic. Eight SREs (4–10 years experience) and four LLMs (GPT-4.1-mini, Gemini-2.5-Pro, Claude-Sonnet-4.5, Llama-4-Maverick) list attributes ("Think-Aloud" from InteracEval [10]); Qwen3 merges them into Yes/No checklists (p. 6).
- Step B, grading (p. 6): a reference report per case is written by an LLM given the ground-truth pod, fault type and onset time, then checked by SREs. Qwen3 and Llama-4-Maverick grade each report against the checklist and the reference; Yes answers are rescaled to 1–5 (p. 6).
- Graders differ from the report-writing LLM to reduce self-preference bias (p. 6).

### 5. Evaluation

**5.1 Setup (pp. 6–7).**
- OB: 90 cases, 17-service app, faults on 5 services, 6 fault types (CPU hog, memory leak, disk I/O stress, network delay, socket errors, packet loss), 3 reps each. TT: 69 services, 90 cases, same 6 fault types (p. 6). Both from RCAEval [43].
- AegisLab: 25 fault types, 100 sampled cases, only a subset of baselines; details in the tech report (p. 6).
- 7 LLMs; default backbone GPT-4.1-mini, picked for cost because Company A analyses "thousands of incidents" daily. All at temperature 1.0 (p. 6).
- Defaults: k = 6, theta = 0.6, b = 2 (p. 7).
- Baselines: non-LLM (BARO, CausalRCA, PC, LiNGAM, Granger with -PR/-RW, TraceRCA, Nezha, CIRCA, HeMiRCA, RCD) and LLM (GraphRAG, ReAct, mABC, RCA-Agent from OpenRCA, GALA, Flow-of-Action). Nezha was re-implemented "on a best-effort basis" (p. 7). GraphRAG and ReAct are their own implementations (p. 7).
- Hardware: Ubuntu 22.04 VM, 8 cores, 16 GB, no GPU (p. 7).

**5.2 Metrics (p. 7).**
- AC@1, AC@3, MRR at pod level. "no fault-type match is required" (p. 7).
- Text: BERTScore, cosine, ROUGE-L, METEOR, and SURE-Score as primary (p. 7).

**5.3.1 RQ1 ranking (pp. 7–8).**
- GALA+: 74.44 / 98.89 AC@1/AC@3 on OB; 73.33 / 85.56 on TT (p. 7).
- Best non-LLM: CIRCA on OB (66.67 AC@1), BARO on TT (66.67). GALA+ margin +7.77 and +6.66 points (p. 7).
- BARO gets only 14.44% on OB because Redis disk I/O spikes in many cases and dominates its ranking (p. 7). CausalRCA times out on TT (> 1 hour per case) (p. 7).
- Flow-of-Action (SOP-based) is the best LLM baseline: 48.35 (OB), 47.78 (TT); GALA+ +26.09 and +25.55 points (p. 7). mABC hallucinates non-existent service names (p. 7). GraphRAG uses the most tokens (78.2K / 149.3K) for 21.35% / 7.78% AC@1 (p. 7). ReAct "drifts" on TT's larger graph (p. 7).
- Runtime: about one minute per incident (52.87 s OB, 63.16 s TT); tokens 32.7K (OB) and 90.4K (TT) (p. 7, Table 1 p. 8).
- McNemar on per-incident majority vote over three runs vs Flow-of-Action: OB 27 vs 4, TT 35 vs 12, both p < 0.001 (p. 7).
- AegisLab: MRR 0.48 vs 0.38 for Flow-of-Action; AC@3 0.62 vs 0.52 (p. 7). AC@1 not given in the paper.

**5.3.2 RQ2 text quality (pp. 8–9).**
- BARO+LLM = BARO ranking + GPT-4.1-mini writing the report, to make a text baseline (p. 8).
- NLG metrics hardly separate methods: TT cosine 0.37 (BARO+LLM) vs 0.38 (GALA+) while SURE-Score is 2.1 vs 4.4 (p. 8).
- SURE-Score final: 3.3 (OB) / 3.0 (TT) under Qwen3; 4.5 / 4.4 under Llama-4 (p. 8).
- Evidence Groundedness differs most between graders: near 1.0 for all methods under Qwen3 (GALA+ 1.8 on OB), 5.0 for GALA+ under Llama (p. 8). They explain: Qwen3 wants verbatim citations, Llama accepts paraphrase.
- Human study: 3 SREs graded 540 reports (90 incidents x 3 methods x 2 datasets) (p. 9). GALA+ 4.4 / 4.2 overall vs Flow-of-Action 2.6 / 2.6 (Table 3, p. 9). Largest gap on Operational Feasibility (+3.0), because Flow-of-Action gives no remediation at all (p. 9). Humans also found Evidence Groundedness weak for every method: "LLMs paraphrase rather than cite telemetry" (p. 9).
- Length check: mABC reports are longer (339 vs 322 tokens) but score lower (p. 9).
- Agreement: Qwen3 vs Llama Kendall tau 0.68, Spearman 0.84 (n = 50); SURE-Score vs human Spearman 0.92 (n = 20) (p. 9).

**5.3.3 RQ3 ablation (p. 9).**
- STRIX alone: 51.14% (OB), 50.00% (TT) AC@1 (p. 9).
- Without STRIX: OB drops 74.44 → 35.56; TT only 73.33 → 68.89 (p. 9).
- Without Phase III (no investigation agents): lower on both. Text gives no number; from Figure 4 it is about 66% (OB) and 70% (TT) AC@1 (my reading of the bars, p. 9).
- Agent vs fixed rule (OB only): replacing the Consolidation Agent by plain RRF gives 63.33% AC@1 (from 74.44); replacing the Evidence Synthesis Agent by threshold counting also gives 63.33% (p. 9).
- STRIX dimensions (Table 4): removing Instability is the worst: 51.14 → 18.18 (OB), 50.00 → 9.09 (TT) (p. 9).

**5.3.4 RQ4 LLM choice (p. 10, Table 5).**
- On OB, AC@1 from 55.6% (gemini-2.5-flash) to 78.9% (gpt-4.1). llama-4-maverick 77.8% at $0.003 per incident. GPT-4.1-mini 74.4% at $0.022. Claude-sonnet-4.5 71.1% at $0.255 and 101.3 s (p. 10).
- Wall time 18.5–101.3 s, "driven primarily by API response latency rather than token volume" (p. 10).

**5.3.5 RQ5 parameters (p. 10, Figure 5).**
- Run on TT. Middle k, theta = 0.6, and b = 2 are best (p. 10).
- Random neighbour sampling vs STRIX-ordered expansion on a 30-case OB subset, five seeds: 0.76 ± 0.03 vs 0.72 ± 0.04 AC@1 (p. 10). Their reason: STRIX is already used in Phase I, so reusing it adds the same bias.

### 6. Case Study (pp. 10–11, Figure 6)

- TT, CPU hog in order-service, no error logs. BARO ranks it 5th, STRIX 7th, the fused R_C 2nd. The Investigator finds a 3–4x CPU spike with no errors (confidence 0.9); station-service (0.85, high only from centrality), auth-service (0.75), config-service (0.3) are rejected. Final rank 1 (p. 10–11).
- Note: station-service got 0.85, above theta = 0.6, so the threshold alone did not separate it; the final synthesis did.

### 7. Related Work (p. 11)

- LLM RCA in three groups: fine-tuning, embedding, prompt-based (ICL, CoT, RAG) (p. 11).
- Flow-of-Action "encodes standard operating procedures into structured workflows that improve reproducibility on anticipated fault patterns, while naturally emphasizing consistency over flexible exploration in less expected scenarios" (p. 11). This is the closest critique to our blueprint approach.
- Non-LLM: Granger, SEM-based (PC, LiNGAM, CausalRCA), graph centrality (MicroRCA, BARO); multi-modal (Nezha, MSoFSAnomaly, MULAN) (p. 11).

### 8. Threats to Validity (p. 11)

- Temperature 1.0 non-determinism; "averaged over three runs" (p. 11).
- Checklist built with one company (p. 11).
- GALA+ "requires access to all three telemetry modalities to achieve expected performance" (p. 11).
- Benchmarks are controlled fault injection with predefined fault types; prompts are made for these datasets' schema and need re-engineering for new deployments; token cost grows with graph size (p. 11).

### 9. Conclusions (p. 11)

- Future work: concurrent multi-fault cases and better context engineering for evidence grounding (p. 11).

### Data Availability (p. 11)

- Source code is NOT released because of the industry agreement. Only algorithm specs, parameters, and a tech report; aggregate data "on reasonable request, subject to the partner's approval" (p. 11). Repo: github.com/EvanTian233/GALA-for-RCA.
- Funding: Bell Canada, NSERC, Canada Research Chairs, ORF (p. 11).

## Tables and figures explained

All figures and tables below were viewed as rendered page images (pages 2, 3, 5, 8, 9, 10).

- **Figure 1 (p. 2):** six-service graph; alert on S4, red edge S4 → S5, root cause S5. Just the motivation.
- **Figure 2 (p. 3):** the 4-phase pipeline. Agents: Consolidation, Investigator (several), Evidence Synthesis, Remediation. Inputs: metrics, traces, logs.
- **Algorithm 1 (p. 5):** one-hop, batch-wise neighbour expansion with a confidence stop rule.
- **Figure 3 (p. 5):** SURE-Score: (A) checklist from SREs + LLMs, merged by an LLM; (B) grader LLM answers Yes/No per item, aggregated to 1–5.
- **Table 1 (p. 8), main result.** Percent of 90 incidents where the right pod is first (AC@1) or in top 3 (AC@3).
  - GALA+ 74.44% on OB means about 67 of 90 cases right at rank 1. 98.89% AC@3 means only 1 case missed in top 3.
  - The big win is over LLM baselines (about +26 points, about 23 more cases right). Over the best classic method the win is small: +7.77 points on OB (about 7 cases) and +6.66 on TT (about 6 cases). Against BARO on TT (66.67%), a 0.27 s, zero-token method, GALA+ gains 6 cases for about 63 s and 90K tokens per case.
  - The "Improvement" row is relative (e.g. +12% on OB AC@1 = 74.44 / 66.67), not percentage points.
  - Classic methods swing a lot between apps: BARO 14.44% (OB) vs 66.67% (TT); RCD 64.44% vs 10.00%; TraceRCA 13.19% vs 64.44%. So "best baseline" depends on the dataset, and single-app results are fragile.
  - Some baseline values are not multiples of 1/90. Example: Flow-of-Action OB 48.35% = 44/91; GraphRAG OB 21.35% = 19/89; GALA TT 41.94% = 39/93. Either case counts differ by method or these are averages. Not explained.
  - The ReAct baseline (their own implementation) reaches 44.44% on OB with only 12.6K tokens, close to Flow-of-Action. Generic agents are not far behind the SOP agent.
- **Table 2 (p. 8), text quality.** 1–5 scale per dimension. NLG columns: BERTScore is negative for most methods (worse than the rescaling baseline), and GALA+ is not even best on ROUGE-L (BARO+LLM is, bold .13 and .17). This supports their claim that NLG metrics do not separate methods. Under Qwen3, Flow-of-Action and RCA-Agent get 1.0 in Operational Feasibility because they give no actions. The Evidence column is near the floor for all methods under Qwen3 (GALA+ 1.8 / 1.4). So under the strict grader, GALA+ reports are mostly not grounded in quoted evidence.
- **Table 3 (p. 9), human SREs.** GALA+ 4.4 (OB) and 4.2 (TT) vs Flow-of-Action 2.6 and BARO+LLM 2.4. The Feasibility gap is partly by design: GALA+ is built to write three actions, Flow-of-Action is not. So part of the "text quality" win measures "has the output section or not".
- **Figure 4 (p. 9), ablation bars.** My reading of the bars: AC@1 OB: STRIX ~51, w/o STRIX ~35, w/o Phase III ~66, full ~74. TT: STRIX ~50, w/o STRIX ~69, w/o Phase III ~70, full ~73. So on TT the whole LLM investigation (Phase III) adds only about 3 points (about 3 cases of 90), and removing STRIX costs only about 4 points. Most of the TT performance is already in Phase I. On OB, STRIX is the main contributor (~39 points).
- **Table 4 (p. 9), STRIX dimensions.** Instability (p99/p50) carries most of the signal. STRIX percentages here are multiples of 1/88 (51.14 = 45/88; 9.09 = 8/88), so this table seems to use 88 cases, not 90. Not explained.
- **Table 5 (p. 10), LLM choice on OB.** Spread is 23 points (55.6 to 78.9). Cost per incident $0.003 to $0.255. A cheap open model (llama-4-maverick) is within about 1 point of the best. Claude-sonnet-4.5 is the most expensive and slowest, and only middle in accuracy. Single dataset, apparently single setting, no variance given.
- **Figure 5 (p. 10), parameters on TT.** My reading: k = 2/5/8 gives about 72/79/73% AC@1; time flat near 73 s. theta = 0.3/0.6/0.9 gives about 72/79/77%, time rises from about 50 s to about 90 s. b = 1/2/3/4 gives about 74/79/75/78%. Differences are 4–7 points, from 3 runs at temperature 1.0, no error bars. b = 4 is nearly as good as b = 2, so "small batch works best" is weak. The peak here (~79% on TT) is above the 73.33% TT number in Table 1 with the "default" config, and the x-axis has k = 5, not the stated default k = 6. Unexplained.
- **Figure 6 (p. 10), case study.** Shows the mechanism: fusion moves the true cause from 5th to 2nd; investigation moves it to 1st. One hand-picked success case; no failure case shown.

## Key findings to cite (with page numbers)

- GALA+ AC@1 74.44% (OB) and 73.33% (TT); AC@3 98.89% and 85.56% (p. 7; Table 1 p. 8).
- Best LLM baseline Flow-of-Action (SOP-based): 48.35% (OB), 47.78% (TT) AC@1; GALA+ +26.09 and +25.55 points (p. 7).
- McNemar: 27 vs 4 (OB) and 35 vs 12 (TT) discordant incidents vs Flow-of-Action, p < 0.001 (p. 7).
- About one minute and 32.7K–90.4K tokens per incident (p. 7; Table 1 p. 8).
- Removing STRIX: OB 74.44 → 35.56, TT 73.33 → 68.89 (p. 9).
- Replacing either LLM aggregation agent by a fixed rule: AC@1 74.44 → 63.33 on OB (p. 9).
- Instability (p99/p50) is the strongest STRIX signal: without it AC@1 drops to 18.18% (OB) and 9.09% (TT) (p. 9).
- LLM choice: 55.6% to 78.9% AC@1 on OB; $0.003 to $0.255 per incident (Table 5, p. 10).
- Human SREs: GALA+ 4.4/4.2 vs Flow-of-Action 2.6/2.6 out of 5 (Table 3, p. 9). SURE-Score vs human Spearman 0.92 (n = 20) (p. 9).
- Evidence groundedness is weak for all LLM methods; "LLMs paraphrase rather than cite telemetry" (p. 9).
- Ranking metrics are pod-level only; fault type not checked (p. 7).

## Quotable sentences

> "unconstrained multi-agent reasoning may search across the entire service space without topological grounding, incurring excessive search overhead, hallucination, and hypothesis drift that ultimately degrades precision." (p. 2)

> "All three metrics are computed at the pod level: a ranked candidate counts as correct when it matches the ground-truth faulty pod, and no fault-type match is required." (p. 7)

> "Flow-of-Action [39] encodes standard operating procedures into structured workflows that improve reproducibility on anticipated fault patterns, while naturally emphasizing consistency over flexible exploration in less expected scenarios." (p. 11)

> "The evaluators independently identified Evidence Groundedness as a weak dimension for all methods, confirming that LLMs paraphrase rather than cite telemetry" (p. 9)

> "Prompt templates are designed for the evaluated datasets' telemetry schema; adapting to different deployments requires additional prompt engineering." (p. 11)

## Methodology weaknesses and things glossed over

- **Mechanism not scored.** They define a root cause as pod + failure mode (p. 2) but score only the pod (p. 7). With 6 coarse fault types, getting the type right is not tested. This is the main gap our blueprints fill (we diagnose the mechanism).
- **No held-out data.** theta, k, b were tuned on TT (Figure 5, p. 10), the same 90 cases used for the headline result. Prompts were written for these datasets' schema (p. 11). The earlier JSON-vs-image design choice was also made "empirically", on unstated data (p. 4). No dev/test split is mentioned. All numbers are in-sample.
- **Possible onset leakage.** The metrics window is centred on tau, "the anomaly onset timestamp derived from the incident alert" (p. 4). In RCAEval cases this is likely the known injection time. Not stated how tau is obtained per case. (To verify in the tech report.)
- **Small and coarse benchmark.** 6 fault types, faults on only 5 OB services, 3 reps (p. 6). AC@3 of 98.89% on OB means the benchmark is near saturation. AegisLab (25 types) results are only in a tech report, with no AC@1 in the paper (p. 7).
- **Variance not reported.** Temperature 1.0, three runs, but Table 1 has no std or CI (p. 6, p. 11). Only the 30-case neighbour test reports ± (p. 10). McNemar uses majority vote, which hides run-to-run spread.
- **Inconsistent numbers.** Default k = 6 (p. 7) vs k = 5 on the Figure 5 axis and in the case study (p. 10). Figure 5 shows ~79% TT AC@1 at the best setting vs 73.33% in Table 1. Some percentages imply 88, 89, 91 or 93 cases instead of 90 (Tables 1 and 4). None explained.
- **LLM gain on TT is small.** From Figure 4, Phase III adds about 3 points on TT. Most of the work is BARO + STRIX + fusion. The "agentic" part matters more on OB. The paper's framing hides this.
- **Baselines.** Nezha re-implemented best-effort; GraphRAG and ReAct are their own builds (p. 7). Unclear if LLM baselines used the same backbone (only BARO+LLM is said to use GPT-4.1-mini, p. 8). GALA (their old version) is compared, but not GALA+ with Flow-of-Action's SOPs added.
- **SURE-Score validity.** The reference report is LLM-written from the ground truth (p. 6), so graders compare against an LLM text. Llama-4-Maverick both helped build the checklist and grades (p. 6), and was also a GALA+ backbone in Table 5. The two graders disagree a lot on Evidence (1.8 vs 5.0, p. 8). Human-vs-SURE Spearman 0.92 is on n = 20 aggregated means (p. 9), which inflates correlation. No human inter-rater agreement is reported. Not said whether SREs were blind to the method. Company A experts helped design the metric that their method then wins.
- **Feasibility win partly by construction.** Baselines that output no actions score at the floor on Operational Feasibility (p. 9).
- **No code.** Source not released (p. 11). Results cannot be reproduced.
- **Single fault, known fault types.** Admitted (p. 11). No "no fault" or "unknown fault" cases, so false alarm behaviour is not measured.
- **Cost reporting is per incident only.** No total cost of the campaign; wall time depends on API latency (p. 10).

## Open questions the paper leaves

- Does GALA+ get the failure mechanism right, not just the pod? Our work can answer a version of this: our scoring checks the mechanism via the blueprint verdict.
- How much does an SOP or written procedure help when combined with graph guidance, rather than used alone (Flow-of-Action)? Our correct / wrong / no-blueprint experiment directly measures the value of encoded procedure.
- Do the results hold on held-out cases not used for tuning? Our frozen dev/test protocol answers this for our method.
- What happens with faults that metrics and traces cannot see (lock contention, scheduler delay, fd exhaustion, cgroup throttling)? STRIX needs latency at service level; kernel-level causes inside one pod are invisible. Our kernel-trace blueprints target exactly these.
- How to make LLM reports cite evidence rather than paraphrase (p. 9, p. 11)? Our blueprint tools print a verdict line with numbers, which forces cited evidence. We could measure this.
- Does it work on bare-metal or non-microservice systems with no call graph? The graph guidance needs a span graph. Our industry line-card case has no such graph.

## How we can use it

- **Related-work sentence (draft):** "GALA+ (Tian et al., 2026) bounds an LLM agent's search with the service dependency graph and fuses metric and trace rankings, reaching 73% AC@1 on Train Ticket, but it localises only the faulty pod and uses no written diagnosis procedure. Our blueprints instead encode a per-problem procedure and decision rule over kernel traces, so the agent must name the mechanism, not just the service."
- **Method to borrow:**
  - McNemar test on per-incident discordant pairs vs the strongest baseline (p. 7). Cheap and convincing for our agent-vs-tools-only and blueprint-vs-no-blueprint comparisons.
  - The "agent vs fixed rule" ablation (p. 9): replace the LLM step with a deterministic rule on the same inputs. For us: tools-only verdict vs agent with blueprint. We already have the tools-only sweep; frame it like this.
  - LLM sweep table with accuracy, tokens, time and $ per incident (Table 5). Good template for our cost section.
  - Report AC@1 / AC@3 / MRR if we ever rank candidates (the selector produces a ranking of blueprints; selector AC@1/AC@3 is a natural metric).
  - The Instability score p99/p50 is a simple, strong signal. We could test the same ratio on kernel-level latencies (e.g. syscall or scheduling latency per thread) as a selector feature.
- **Compare with our results:**
  - Expert knowledge: GALA+ encodes it as fixed formulas (STRIX) + two written arbitration rules + graph structure; no per-fault procedure. Flow-of-Action encodes SOPs. Ours encodes per-problem blueprints with their own tools. GALA+ shows SOP-only agents can lose to graph-guided ones, so we must show our blueprint value with the wrong/no-blueprint arms.
  - Modality: GALA+ uses metrics, logs, app traces; no kernel data. Ours is kernel traces (LTTng) first.
  - Evaluation: GALA+ has 90+90 cases, 6 fault types, 3 runs, in-sample tuning. Ours: 79 problems, 1079 runs, frozen held-out test set. We can claim stricter evaluation, but we need equally clear stats (McNemar or similar, variance over repeats).
  - Cost: GALA+ about 1 min and $0.022 per incident with GPT-4.1-mini (p. 10). A useful reference point for our cost numbers.
  - Both use Train Ticket, but different data (RCAEval vs our own collection), so numbers are not directly comparable.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md IDs given in my brief. Likely reviewer threats based on this paper:
  - "Why not compare with a graph-guided agent like GALA+?" Our answer: their code is not released (p. 11), and their method needs a span graph; many of our problems are inside one process or on bare metal. We could compare to a ReAct-style no-blueprint agent, which they also use as a baseline.
  - "SOP-style methods favour consistency over exploration on unexpected faults" (p. 11). Answer with the selector + wrong-blueprint + no-blueprint results and the held-out test set.
  - "Is your text output graded fairly?" They show NLG metrics are useless here and LLM judges disagree. If we grade explanations, use checklists with human check, or prefer verdict-line matching.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. Same task family (LLM agents for microservice RCA, Train Ticket), same top venue tier (ASE 2026). A must-cite neighbour.
- Observability data: uses metrics, logs, distributed traces; builds the service graph from spans. No kernel tracing at all.
- Kernel tracing: no direct use. But the gap is useful for us: GALA+ needs all three app-level modalities (p. 11) and only sees service-level latency. Faults whose mechanism is in the kernel (scheduling, locks, I/O wait, cgroup limits) can only be named, not just located, with kernel data. Their fault set (CPU hog, memory leak, disk I/O, network delay, socket errors, packet loss) overlaps with our families, so a reviewer may ask why kernel traces are needed for these. Our answer: we name the mechanism; they only name the pod.

## To verify

- Whether "Company A" is Bell Canada (funding acknowledged on p. 11). Do not state this.
- Exact RCAEval subset used (RE1/RE2/RE3) for OB and TT. The paper only cites [43].
- How the onset time tau is obtained per case (p. 4). Check the tech report.
- Why some percentages imply 88, 89, 91 or 93 cases (Tables 1 and 4), and why Figure 5 peaks above Table 1's TT value.
- Which LLM backbone the LLM baselines used.
- AegisLab AC@1 and full table (tech report [56]).

## Terms

- AC@k: the share of incidents where the true root cause is among the top k ranked candidates.
- MRR (mean reciprocal rank): average of 1 / (rank of the true cause); 1.0 means always first.
- BARO: a metrics-based RCA method that finds change points with Bayesian online detection and ranks services by causal influence.
- STRIX: GALA+'s trace scoring module that ranks services by tail-latency instability, graph centrality and own-latency impact.
- Reciprocal Rank Fusion (RRF): a way to merge several rankings by summing 1 / (constant + rank), so raw score scales do not matter.
- PageRank: a graph score that is high for nodes that many other (important) nodes point to.
- Fan-in / fan-out: number of services calling a service / number of services it calls.
- Service dependency graph: a graph of which service calls which, built from distributed trace spans.
- Span: one timed operation in a distributed trace, linked to its parent operation.
- Diagnostic bundle: GALA+'s compact per-pod text package of metrics JSON, 1-hop graph and filtered error logs.
- McNemar's test: a test for paired yes/no outcomes that looks only at cases where two methods disagree.
- SURE-Score: the paper's LLM-graded checklist score (1–5) for RCA reports on four dimensions.
- Think-Aloud elaboration: people or LLMs say what makes a good output, and these statements become checklist items.
- Self-preference bias: an LLM judge rating text written by itself (or its family) higher.
- Kendall's tau / Spearman's rho: rank correlation measures; 1 means the two rankings agree fully.
- SOP (standard operating procedure): a written step-by-step procedure engineers follow for a known kind of incident.
- ReAct: an agent loop that alternates reasoning and tool actions.
- GraphRAG: retrieval-augmented generation that retrieves from a knowledge graph instead of plain text chunks.
- RCAEval: a public benchmark of microservice fault-injection cases with metrics, logs and traces.
