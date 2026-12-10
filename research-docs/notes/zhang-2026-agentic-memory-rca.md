# AMER-RCL: agentic memory and recursive reasoning for root cause localization in microservices

## Citation

- **APA:** Zhang, L., Jia, T., Zhai, Y., Pan, L., Duan, C., He, M., Jia, M., & Li, Y. (2026). Agentic memory enhanced recursive reasoning for root cause localization in microservices. In *2026 IEEE/ACM 48th International Conference on Software Engineering (ICSE-SEIP '26)*, April 12-18, 2026, Rio de Janeiro, Brazil. ACM. https://doi.org/10.1145/3786583.3786853
- **In-text:** (Zhang et al., 2026)
- **PDF:** `research-docs/papers/round1/Anon_2026_AgenticMemoryRCA.pdf`
- **Version:** arXiv preprint 2601.02732v1 (6 Jan 2026, p. 1 margin), typeset in the ICSE-SEIP '26 camera-ready format with the DOI printed (p. 1). The page numbers here are 1-12 of the arXiv PDF. Pages in the ACM/IEEE proceedings will differ.
- **Cite key:** zhang2026amerrcl

```bibtex
@inproceedings{zhang2026amerrcl,
  author    = {Zhang, Lingzhe and Jia, Tong and Zhai, Yunpeng and Pan, Leyi and Duan, Chiming and He, Minghua and Jia, Mengxi and Li, Ying},
  title     = {Agentic Memory Enhanced Recursive Reasoning for Root Cause Localization in Microservices},
  booktitle = {2026 IEEE/ACM 48th International Conference on Software Engineering (ICSE-SEIP '26)},
  year      = {2026},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3786583.3786853}
}
```

The first author is Lingzhe Zhang (Peking University), confirmed on p. 1. Corresponding authors are Tong Jia and Ying Li (p. 1). The DOI 10.1145/3786583.3786853 and the venue ICSE-SEIP '26 are printed on p. 1, so the OpenAlex record matches. ACM ISBN 979-8-4007-2426-8 (p. 1). Proceedings page range is not printed: to verify.

## Why it matters for our paper (2-4 lines)

A recent ICSE-SEIP LLM-agent RCA paper that encodes SRE expert practice as a fixed reasoning algorithm (recursive trace walk, then metric/log check), not as written per-problem procedures like our blueprints. Use it in related work (LLM multi-agent RCA, expert knowledge in agents) and as a contrast: it localizes the faulty component (pod/service/node) from app traces, metrics and logs; we diagnose the root-cause mechanism from kernel traces. Its evaluation style (single run, no variance, no cost in dollars, re-implemented baselines) is a useful "what not to do" for our frozen protocol.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (plus a small qualitative interview study) |
| Data source | AIOPS 2022 challenge dataset (Online Boutique / "hipstershop"), Train-Ticket on own 6-VM Kubernetes cluster with ChaosMesh faults, FAMOS-Mall (Alibaba Cloud ARMS demo system) (p. 8) |
| Scope (country, system, domain) | Microservice systems; China (PKU, Tsinghua, Alibaba, China Telecom) |
| Period | Not stated for data collection |
| Sample size (N, unit) | Number of alerts or fault cases per dataset is NOT given. 22 interviewees for the empirical study (p. 3). Train-Ticket: 90 service instances, 10 fault types (p. 8) |
| Main method | Multi-agent LLM system: MetaAgent runs a recursive walk down the trace tree, calls Trace/Log/Metric agents, a Consolidator ranks causes; a 3-stage "depth-assured" loop (Initial Reasoning, Critical Reflection, Final Review); an "Agentic Memory" keyed by per-alert causal graphs reuses reasoning across similar alerts in one time window (pp. 5-8) |
| Evaluation (metric, baseline) | Recall@1/3/5/10 and MRR; 6 non-LLM baselines (CRISP, TraceContrast, TraceRCA, MicroRank, RUN, MicroScope) and 3 LLM baselines (CoT, RCAgent, mABC); latency in seconds/query; 5 LLM backbones; ablation (pp. 8-10) |
| Main finding (one line, with number) | MRR 76.30 / 81.93 / 75.39 on AIOPS / Train-Ticket / FAMOS vs best baseline 58.05 / 67.26 / 61.05; 53.86-111.45 s per query vs 305.84-378.23 s for RCAgent (p. 9) |

## Section-by-section notes

### Abstract

- Problem: LLM RCA methods have (1) shallow, symptom-centric reasoning and (2) no reuse across alerts, which causes redundant work and high latency (p. 1).
- They study how SREs localize root causes and find three traits: recursiveness, multi-dimensional expansion, cross-modal reasoning (p. 1).
- AMER-RCL = Recursive Reasoning RCL engine (multi-agent, per alert) + Agentic Memory (reuse reasoning from earlier alerts in the same time window) (p. 1).
- Claim: beats SOTA in accuracy and speed (p. 1). No numbers in the abstract.

### 1. Introduction

- Graph-based methods are interpretable but rigid; deep-learning methods are black boxes and do not transfer across deployments (pp. 1-2).
- LLM RCA work grouped in three lines: early feasibility, multi-agent systems, knowledge-enhanced (RAG) (p. 2). Flow-of-Action (SOP-based) is cited as [32] in the multi-agent group.
- Challenge 1: ReAct/CoT agents confuse symptoms with causes in cascading faults (p. 2).
- Challenge 2: methods like mABC run full multi-agent reasoning per alert; with hundreds or thousands of alerts in a window this is redundant and slow (p. 2).
- Headline numbers: about 16% better than the second-best method, and more than 3.5x speedup over existing LLM methods (p. 2). The "16%" is MRR percentage points, not relative percent (see Section 5.2).

### 2. Background

- 2.1: Failure diagnosis = failure-type classification (e.g., CPU vs memory) or root cause localization (which node/service/pod). This paper does only localization (p. 2). It does NOT say what kind of fault it is. That is a key difference from our work, where the blueprint names the mechanism.
- Formal problem: pick the component C* with the highest score over a component graph built from anomalous requests (Eq. 1, p. 3). Eq. 1 has a typo ("C* = C* = ...").
- 2.2: Distributed tracing primer. Figure 1 shows raw AIOPS 2022 span rows (timestamp, cmdb_id, span_id, trace_id, duration, type, status_code, operation_name, parent_span) and a span tree (p. 3).

### 3. Empirical Study

- Method: one researcher from each of PKU, Tsinghua and Alibaba drafted a characterization from "representative cases"; then semi-structured interviews with 22 developers/SREs from PKU, Tsinghua, Alibaba and China Telecom AI Institute corrected it (p. 3).
- RQ1 narrow search, RQ2 expand scope, RQ3 tell real cause from non-causal anomalies (p. 3).
- 3.1 Recursiveness: start at the alert's entry span, go down to children that time out. Figure 2 example from AIOPS 2022: frontend2-0 request times out (duration 60000438, status 13); only RecommendationService/List times out among its three children; down to recommendationservice2-0 and its ListProducts call; productcatalogservice-0's own span is fast (12). Candidates narrowed to frontend2-0 and recommendationservice2-0 (pp. 3-4).
- 3.2 Multi-dimensional expansion: vertical (service -> instance -> pod -> host) and horizontal (correlate other alerts in the same window). Figure 3: checkout -> EmailService/SendOrderConfirmation times out. Both bad pods sit on node-5, so the node is a candidate. Figure 4: several traces point to EmailService through different pods, others to currencyservice-1 (p. 4).
- 3.3 Cross-modal reasoning: metrics (and logs) pick the final cause. Figure 5: frontend2-0, productcatalogservice and node-5 flat; recommendationservice shows the biggest bump; logs show DNS errors ("Name or service not known", "Temporary failure in name resolution"). Final answer recommendationservice; ground truth was network packet corruption in the container (pp. 4-5).
- Rule they extract: the component with "the most significant or earliest fluctuation" is the root cause (p. 5).
- Note: the worked examples are written "As SREs, we..." (p. 3), so the authors played the SRE. No interview guide, no coding method, no counts of who said what. The 22 interviews mainly "validated" a framework the authors had already drafted.

### 4. AMER-RCL

- Input: all alerts in a time window. Each alert -> causal graph -> memory lookup -> Recursive Reasoning RCL -> ranked causes (p. 5, Figure 6 on p. 6).
- 4.1 Agentic Memory: key = per-alert causal graph, value = the reasoning transcript (p. 5).
  - 4.1.1 Causal graph built deterministically. Node attributes: service_id, pod_id, op_name, metric summary (mean, std of each metric over the window), log summary (counts per log type). Edge attributes: call latency, status code (Eq. 2, p. 5).
  - 4.1.2 Memory entry = (graph hash fingerprint, Graph2Vec embedding, full graph, metadata, transcript) (Eq. 3, p. 5). Retrieval: nearest neighbour on embeddings, then a score S = alpha * structural similarity + (1 - alpha) * attribute similarity (Eq. 4, p. 5).
  - Three cases: S >= tau_skip reuse the old answer; tau_partial <= S < tau_skip resume reasoning only at "divergence nodes" whose attributes differ by more than delta (Eq. 5); S < tau_partial start from scratch (pp. 5-6).
  - The values of alpha, tau_skip, tau_partial, delta are never given. The similarity functions are described with "e.g." (WL kernel or cosine; Mahalanobis or z-score), so we do not know which one was used (p. 5).
- 4.2 Specialized agents (p. 6):
  - Trace Agent: given a span id, returns its child spans with timestamp, service, op, duration, status (Eq. 6).
  - Log Agent: logs for a component in [t0 - delta, t0 + delta] that pass a relevance filter phi(l). phi is described only as "message type, error codes, and correlations" (Eq. 7).
  - Metric Agent: n-sigma test against historical mean/std; returns only metrics that break the threshold (Eqs. 8-9, pp. 6-7). n = 3 (p. 8).
  - Consolidator: outputs {root_cause, reason} per candidate; does no new analysis (p. 7).
- 4.3 MetaAgent (p. 7):
  - 4.3.1 Recursion reasoning, Algorithm 1: from the entry span, ask the Trace Agent; if suspicious, check logs and metrics; if confirmed, return this span as a cause; else recurse into suspicious children; backtrack when a path dies. Trace is the primary modality; logs and metrics only confirm.
  - 4.3.2 Depth-assured reasoning, because "LLMs often terminate the recursion prematurely" (p. 7). Stage 1 Initial Reasoning: trace agent only (Eq. 10). Stage 2 Critical Reflection: force recursion on every still-suspicious span with all agents (Eq. 11). Stage 3 Final Review: Consolidator over both stages, to fight recency bias (Eq. 12, p. 8).
- Note: "recursive reasoning" here is a fixed control-flow algorithm that the LLM fills in. The "expert knowledge" is one generic procedure (walk the call tree, confirm with metrics) for all fault types. There is no fault-specific knowledge at all.

### 5. Evaluation

- 5.1.1 Datasets: AIOPS 2022 (real e-commerce platform; actually the Online Boutique "hipstershop" app per Figures 1-3), Train-Ticket (6 VMs, 8-core Xeon 2.60 GHz, 24 GB RAM, CentOS 8, 90 service instances, ChaosMesh, 10 fault types), FAMOS-Mall (Alibaba ARMS demo system "in a real production environment") (p. 8). Fault types and number of cases are not listed for any dataset.
- 5.1.2 Baselines: LLM ones are mABC (per-alert multi-agent, voting), RCAgent (ReAct, all alerts in one batch), CoT (per alert). Non-LLM: CRISP, TraceContrast, TraceRCA, MicroRank (trace); RUN, MicroScope (metrics) (p. 8).
- 5.1.3 Metrics: Recall@k and MRR. Backbone Claude-3.5 Sonnet, n = 3, window 60 s (p. 8). No temperature, no number of runs, no token counts.
- 5.2 Accuracy: see Table 1 below (pp. 8-9). They explain mABC vs RCAgent order by alert homogeneity: FAMOS alerts are homogeneous so batch analysis (RCAgent) works; AIOPS and Train-Ticket are heterogeneous so batching overflows context and per-alert voting (mABC) works better (p. 8). This is a plausible story but not tested.
- 5.3 Efficiency: Table 2 (p. 9). Speed comes from memory skipping similar alerts, especially on homogeneous FAMOS.
- 5.4 LLM backbone: AIOPS 2022 split into six subsets A, B, Gamma, Delta, E, Z by cloudbed and date (p. 9). Table 3.
- 5.5 Ablation: Table 4 (pp. 9-10).
- 5.6 Threats to validity: only two. (1) Only CRISP, MicroRank and mABC had public code; the other baselines were re-implemented from papers and "fine-tuned" (p. 10). (2) SRE subjectivity may bias the empirical study (p. 10).

### 6. Related Work

- 6.1: metric-based (Microscope, CIRCA, RUN) and trace-based (MicroRank, TraceRank, CRISP, TraceContrast) localization (p. 10).
- 6.2: LLM failure management: foundation models (Lag-Llama, Timer, TimesFM), fine-tuned (AnomalyLLM, UniTime, OWL, LogLM), prompt-based (RCACopilot, Xpert, LM-PACE), RAG for logs (RAGLog, LogRAG) (p. 10). No kernel-trace or OS-level work is cited.

### 7. Conclusion

- Restates the design. Future work: smaller models, and extending to the full failure management process (p. 10).

### Acknowledgments and references

- Funded by a Guangdong key R&D project (p. 10). 82 references. Heavy self-citation (refs 61-74 are by the first author's group). [69] "Adaptive Root Cause Localization ... Multi-Agent Recursion-of-Thought" (arXiv 2508.20370) by the same authors looks like a close earlier version of the recursive engine; the paper does not explain the difference (p. 12).

## Tables and figures explained

All figures and tables were viewed as page images (pp. 3, 4, 6, 9).

- **Figure 1 (p. 3):** raw AIOPS 2022 span CSV and the span tree. Just shows the input format.
- **Figure 2 (p. 3):** the recursion example. Red boxes are timed-out spans (durations near 60,000,000, i.e. about 60 s if the unit is microseconds; the unit is not stated). Green boxes are healthy. The path stops at productcatalogservice-0 which is fast (12).
- **Figure 3 (p. 4):** checkout -> EmailService path with a 59,967,600 duration on SendOrderConfirmation; Payment and EmptyCart are fine.
- **Figure 4 (p. 4):** several traces mapped to suspected components (EmailService, currencyservice-1, CurrencyService). Shows "horizontal" correlation as a diagram only.
- **Figure 5 (p. 4):** tiny sparkline plots per pod/service/node with no axes or units, plus two DNS error log lines. Only recommendationservice shows a visible bump. It is illustrative; one cannot read values from it.
- **Figure 6 (p. 6):** architecture: alerts in a window -> causal graph extraction -> agentic memory <-> recursive reasoning RCL -> ranked causes; right side shows the MetaAgent coordinating Trace/Log/Metric agents and Consolidator, the recursion tree with backtrace, and the three-stage depth-assured framework.
- **Table 1 (p. 9), accuracy, values are percent:**
  - AMER-RCL MRR 76.30 (AIOPS), 81.93 (Train-Ticket), 75.39 (FAMOS). R@1 68.67 / 72.97 / 66.55.
  - Best baseline MRR: mABC 58.05 (AIOPS), mABC 67.26 (Train-Ticket), RCAgent 61.05 (FAMOS). So the gain is +18.25, +14.67, +14.34 percentage points. Relative gain is about 31%, 22%, 23%.
  - Meaning: in R@1 terms, AMER-RCL puts the right component first in about two thirds of cases; mABC about half on AIOPS and Train-Ticket. A clear gap if the numbers hold, but there is only one run and no confidence interval.
  - Non-LLM trace methods are strong on FAMOS (TraceContrast MRR 58.71, R@10 89.34) and weak on AIOPS (best TraceRCA 42.19). RUN, a metric method, gets only 10.44 MRR on AIOPS. Plain CoT is worse than most non-LLM methods (17.56 on AIOPS). So "LLM" alone is not the gain; the structure is.
  - Text slip: on FAMOS the text says AMER-RCL beats "mABC by 14.34%" (p. 8), but mABC is 59.96, so the gap is 15.43; 14.34 is the gap to RCAgent. The "15.75% average over mABC" (p. 8) mixes the two (18.25, 14.67, 14.34 averaged). The baseline name "TraceConstract" is a typo of TraceContrast.
- **Table 2 (p. 9), seconds per query:** AMER-RCL 111.45 / 53.86 / 56.59; RCAgent 322.16 / 305.84 / 378.23; mABC 2731.89 / 1490.15 / 2890.12; CoT 1517.34 / 543.58 / 1401.51.
  - Meaning: AMER-RCL still needs about 1-2 minutes per query. mABC needs 25-48 minutes.
  - The claimed "3.53x, 31.05x, 14.61x faster" (p. 9) do not match the plain ratio of times. My computation: ratio of summed times is 4.53x (RCAgent), 32.05x (mABC), 15.60x (CoT); mean of per-dataset ratios is 5.08x, 34.42x, 16.16x. Their numbers equal the summed ratio minus 1, i.e. they report "(old - new) / new". So the true speedups are a bit larger than stated, but the wording is wrong.
  - "Query" is not defined (one alert? one window?). Hardware, API latency and token counts are not given. Wall-clock time through a commercial API depends on load, so these numbers are hard to reproduce.
- **Table 3 (p. 9), MRR per AIOPS subset, by backbone:**
  - Claude-3.5-Sonnet: 73.89, 81.23, 92.87, 66.81, 68.05, 74.92 (mean 76.30, the same as AIOPS MRR in Table 1).
  - DeepSeek-R1-Qwen-32B mean about 58.2; Qwen-2.5-Plus about 52.2; Qwen-2.5-Max about 20.3; Llama-3.1-70B about 12.5.
  - Meaning: the method depends heavily on the model. With Llama-3.1-70B it is worse than every non-LLM baseline in Table 1. The 18.14-point gap of Claude over the second model (p. 9) checks out against DeepSeek.
  - Text says Claude "consistently achieved the best results" (p. 9), but on subset Delta DeepSeek (71.63) beats Claude (66.81), and the table still bolds Claude. Qwen-2.5-Max (the bigger, stronger Qwen) is far below Qwen-2.5-Plus and repeats values (12.21 twice, 32.14 twice), which suggests tool-call or format failures, not reasoning ability. Not discussed.
- **Table 4 (p. 9), ablation MRR on AIOPS subsets:**
  - Rows are cumulative, despite the labels. "w/o CR & FR" = Initial Reasoning only, mean 57.52. "w/o FR" = IR + CR (also no memory), mean 70.73. "w/o Mem" = IR + CR + FR, mean 73.69. Full = 76.30. I recomputed these means; they match the text's gains of +13.21, +2.96, +2.61 points (p. 10).
  - Meaning: almost all of the accuracy gain is from Critical Reflection (forcing the agent to keep recursing). Memory adds 2.61 points of accuracy. The memory's main claimed benefit is speed, but there is no "w/o Mem" latency number, so the speed claim is never isolated from the rest of the design.
  - IR alone (57.52) is about equal to mABC (58.05). So the recursive trace walk without forced reflection is no better than the strongest baseline.

## Key findings to cite (with page numbers)

- SRE practice characterized as recursiveness, multi-dimensional expansion and cross-modal reasoning, from a 3-researcher draft validated by 22 practitioner interviews (p. 3).
- AMER-RCL MRR 76.30 / 81.93 / 75.39 on AIOPS 2022 / Train-Ticket / FAMOS-Mall, vs best baseline 58.05 / 67.26 / 61.05 (p. 9).
- Latency 111.45 / 53.86 / 56.59 s per query vs 322.16 / 305.84 / 378.23 s for RCAgent (p. 9).
- Forcing deeper recursion (Critical Reflection) adds 13.21 MRR points; Final Review 2.96; memory 2.61 (p. 10).
- Backbone matters most: same pipeline with Llama-3.1-70B scores 5.86-21.32 MRR vs 66.81-92.87 with Claude-3.5-Sonnet (p. 9).
- LLMs "often terminate the recursion prematurely, overlooking deeper anomalies" (p. 7).

## Quotable sentences

> "Existing LLM-based approaches often adopt generic reasoning frameworks such as ReAct or Chain-of-Thought (CoT) ... their reasoning processes often remain shallow and symptom-centric, failing to systematically differentiate between primary and secondary anomalies." (p. 2)

> "we observe that LLMs often terminate the recursion prematurely, overlooking deeper anomalies." (p. 7)

> "SREs differentiate the actual root cause from other potential anomalies by analyzing other modalities of data, particularly metrics data, and identifying the component with the most significant or earliest fluctuation as the true root cause." (p. 5)

> "the performance of AMER-RCL is closely tied to the reasoning capabilities of the underlying LLM backbone." (p. 9)

## Methodology weaknesses and things glossed over

- No dataset sizes. The number of alerts, fault cases and windows per dataset is never given. Recall@k numbers cannot be judged without N.
- Single run, no variance. No seeds, temperature, repeats or confidence intervals. LLM agents are noisy; 2-3 point differences (memory, final review) may be inside run-to-run noise.
- Memory thresholds missing. alpha, tau_skip, tau_partial, delta, the window for "historical" metric mean, and the log filter phi are not specified. Similarity functions are given as "e.g." The method is not reproducible from the paper. No code link is given.
- Speed claim not isolated. There is no latency for "w/o Mem", and no count of how many alerts were skipped or resumed. We cannot tell how much of the speedup is memory vs simply fewer LLM calls by design.
- Memory error propagation not studied. If an early alert is diagnosed wrong and later alerts reuse it (S >= tau_skip), the error spreads. No analysis.
- Speedup arithmetic is off: reported numbers are (ratio - 1). Text also names the wrong baseline on FAMOS (mABC vs RCAgent) and claims Claude is best on all subsets when it is not on Delta.
- Ablation labels are misleading: rows are cumulative, not "remove one part".
- Ablation and backbone study only on AIOPS 2022, not on Train-Ticket or FAMOS.
- Baselines: most re-implemented from paper descriptions and then "fine-tuned" by the authors (p. 10). LLM baselines may not have been run with the same backbone; the paper does not say which LLM mABC, RCAgent and CoT used. Unclear whether non-LLM metric methods (RUN) got comparable inputs.
- Data leakage risk: AIOPS 2022 is public since 2022 and Claude-3.5-Sonnet may have seen it or write-ups of it. Not discussed. The empirical study also used AIOPS 2022 cases to design the method that is then tested on AIOPS 2022, with no held-out split.
- Empirical study is thin: no interview protocol, no analysis method, no participant roles or experience, and authors acting as the SREs in examples. It "validates" a pre-drafted framework, which invites confirmation bias. The method then hard-codes this one framework.
- Task is only localization (which component). It never says what the fault is (e.g., DNS failure vs CPU). The Figure 5 case shows the real cause was packet corruption, which the method would only report as "recommendationservice".
- No cost in tokens or dollars, only seconds. A 3-stage multi-agent loop on Claude may be expensive per alert.
- Only two threats to validity listed; LLM non-determinism, model version, leakage and dataset size are missing.

## Open questions the paper leaves

- How many alerts per window were reused, resumed or re-run, and how often reused reasoning was wrong? Our work cannot answer this directly; we diagnose one run at a time without cross-alert memory.
- Does the recursive trace walk find causes that leave no mark on the call tree (noisy neighbour, CPU throttling, lock contention, disk I/O on a shared host)? The method relies on trace latency to steer and metrics to confirm. Our kernel-trace blueprints target exactly these OS-level causes, so our results could show where a span-tree walk cannot reach.
- Would fault-specific procedures (like our blueprints) beat one generic recursion procedure? Our correct / wrong / no blueprint experiment speaks to this.
- Run-to-run variance of the agent. Our protocol with repeats could report it; they do not.
- How does accuracy change with smaller open models beyond the five tried? Our Qwen runs on Nibi give one data point.

## How we can use it

- **Related-work sentence (draft):** "Zhang et al. (2026) encode SRE practice as a single recursive procedure: a multi-agent LLM walks the distributed-trace call tree, confirms suspects with metric and log anomalies, and reuses reasoning across similar alerts through a graph-keyed memory. Their knowledge is generic and fault-agnostic, and their output is a ranked list of components; our blueprints instead encode fault-specific diagnosis procedures with their own kernel-trace tools and name the root-cause mechanism."
- **Method to borrow:**
  - The "force deeper exploration" idea (Critical Reflection) is their biggest gain (+13.21 MRR, p. 10). Our blueprints already force a procedure; we can cite this as independent evidence that LLMs stop too early without structure.
  - Cumulative ablation (each stage added in turn) is a clear way to show our agent stages, but we should label rows correctly.
  - Report Recall@k and MRR when the selector ranks blueprints, so numbers are comparable with this line of work.
- **Compare with our results:** Their backbone study (Claude vs Llama gap of about 64 MRR points) is a point of comparison for our model sensitivity. Their per-query latency (54-111 s) is a reference for our end-to-end time, but they give no dollar cost; we should report both.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not a generic recursive / ReAct agent instead of 74 hand-written blueprints?". This paper is the strongest version of a generic procedure; our no-blueprint and wrong-blueprint conditions answer it. A reviewer may also ask about memory or reuse across runs; we can say it is out of scope and cite this. Our frozen dev/test split, repeats and cost reporting directly address the weaknesses listed above, so we should state them explicitly as differences. (No PLAN.md ids checked.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. Multi-agent LLM RCA on microservices, including Train-Ticket, which is also one of our apps.
- Observability data: uses app-level distributed traces as the main signal, plus metrics (n-sigma filtered) and logs. No kernel traces, no OS-level events. The "host" layer is reached only through node metrics in the vertical expansion (p. 4).
- Expert knowledge: encoded as one fixed algorithm derived from interviews, not as per-fault runbooks or skills. Good contrast for our blueprint design.
- Performance problems: faults are latency/timeouts at the request level; the mechanism (e.g., packet corruption, DNS failure) is not part of the output.

## To verify

- Proceedings page range for the ICSE-SEIP '26 version.
- Whether the published version differs from arXiv 2601.02732v1 (tables, speedup numbers).
- Which LLM backbone the LLM baselines (mABC, RCAgent, CoT) used.
- Whether code or data were released (no link in the paper).
- Relation to the authors' earlier arXiv 2508.20370 (Recursion-of-Thought RCA) [69].

## Terms

- Root cause localization (RCL): finding which component (pod, service, node) caused a failure, without saying what kind of fault it is.
- MRR (mean reciprocal rank): average of 1/rank of the correct answer in the ranked list; 1.0 means always ranked first.
- Recall@k: share of cases where the correct root cause is in the top k of the ranked list.
- Span: one timed operation in a distributed trace, with a parent link that forms the request's call tree.
- cmdb_id: the ID of a component (here, a pod) in the configuration management database, used to label spans and metrics.
- Agentic memory: a store of past agent reasoning that the agent can look up and reuse for a new, similar case.
- Graph2Vec: a method that turns a whole graph into one numeric vector so similar graphs can be found by nearest-neighbour search.
- Weisfeiler-Lehman kernel: a standard way to measure how similar two graphs are by comparing repeated neighbourhood labels.
- n-sigma test: flagging a value as anomalous when it is more than n standard deviations away from its historical mean.
- MetaAgent: the controlling LLM agent that plans steps and calls the other specialized agents.
- Critical Reflection: a stage that forces the agent to keep exploring every still-suspicious span instead of stopping at the first plausible cause.
- ChaosMesh: a Kubernetes tool for injecting faults (network, CPU, pod kill, etc.) into running services.
- AIOPS 2022: a public Chinese AIOps challenge dataset with traces, metrics and logs from an Online Boutique-style e-commerce system under injected faults.
- mABC: an LLM RCA baseline where several agents analyse each alert and vote on the root cause.
- RCAgent: an LLM RCA baseline using a ReAct (think, act, observe) loop with tools over all alerts at once.
