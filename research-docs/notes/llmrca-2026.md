# LLMRCA: multilevel RCA for LLM (RAG) applications from metrics, logs and traces

## Citation

- **APA:** Tan, G., He, Z., Li, M., Huang, H., Wang, Y., Chen, P., Casale, G., & Zhang, C. (2026). LLMRCA: Multilevel root cause analysis for LLM applications using multimodal observability data. *ACM Transactions on Software Engineering and Methodology*, 35(12), Article 388, 1–33. https://doi.org/10.1145/3806200
- **In-text:** (Tan et al., 2026)
- **PDF:** `research-docs/papers/round1/Anon_2026_LLMRCA.pdf`
- **Version:** Published journal version (ACM TOSEM, publication date December 2026; received 27 April 2025, revised 30 October 2025, accepted 3 February 2026, p. 33). Open access, CC BY 4.0 (p. 1). Page numbers below are the PDF pages 1-33, which match the article pages 388:1 to 388:33. The file name says "Anon" but the PDF prints all author names.
- **Cite key:** tan2026llmrca

```bibtex
@article{tan2026llmrca,
  author  = {Tan, Gou and He, Zilong and Li, Min and Huang, Haiyu and Wang, Yilun and Chen, Pengfei and Casale, Giuliano and Zhang, Chuanfu},
  title   = {{LLMRCA}: Multilevel Root Cause Analysis for {LLM} Applications Using Multimodal Observability Data},
  journal = {ACM Transactions on Software Engineering and Methodology},
  year    = {2026},
  volume  = {35},
  number  = {12},
  pages   = {388:1--388:33},
  doi     = {10.1145/3806200}
}
```

## Why it matters for our paper (2–4 lines)

A recent TOSEM paper on RCA with metrics + logs + app traces, from the Pengfei Chen group (same group as Nezha, MicroRank, FaaSRCA). It has **no kernel or system tracing**: "host level" means psutil/pynvml process metrics polled every 10 s (p. 12). It is a classic unsupervised GNN autoencoder method, not an agent, and it encodes no expert diagnosis procedure. Use it in related work (multimodal RCA, LLM-app RCA) and as a contrast: their "host level" faults (CPU/GPU contention) get the weakest scores (HR@1 51.52%, p. 24), exactly where kernel traces should help.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (plus a small benchmark) |
| Data source | Self-built RAG question-answering app (LlamaIndex + vLLM + Qdrant + Llama-3-8B), queries from the RGB benchmark (p. 19) |
| Scope (country, system, domain) | One LLM (RAG) application on one lab server (64-core Xeon, 6x A40, Ubuntu 24.04) (p. 19) |
| Period | Not stated |
| Sample size (N, unit) | 42 injected faults of 10 types (p. 20). After cleaning, per dataset: 1,000 normal training requests, 12,600 AP test requests, 4,200 RQ test requests; two datasets (single-type, multi-type) (p. 20, Table 5) |
| Main method | Per-request heterogeneous graph (instance, metric, log, context nodes) + XGBoost response-time binning as a one-hot feature + Residual GAT autoencoder; Z-scored reconstruction error; a rule-based "hierarchical verifier" (pp. 13-18) |
| Evaluation (metric, baseline) | HR@1/3/5, NDCG@3/5; 8 unsupervised microservice baselines (MonitorRank, MicroScope, TraceAnomaly, MicroRCA, MicroRank, FaaSRCA, PDiagnose, Nezha); ablations; hyperparameter sweeps; runtime/memory (pp. 20-27) |
| Main finding (one line, with number) | Inner-component AP HR@1 61.47% vs best baseline Nezha 19.05% on multi-type requests (Table 8, p. 24); RQ HR@1 92.86% single-type (Table 9, p. 24) |

## Section-by-section notes

### Abstract (p. 1)
- Problem: RCA for LLM applications. Two claimed new challenges: unstable response times, and "silent" response-quality faults.
- LLMRCA: "the first multilevel and unsupervised RCA framework" for LLM apps (p. 1). Builds a heterogeneous causal graph from metrics, logs, traces. ResGAT autoencoder gives reconstruction errors. Request classification handles unstable latency. A verifier cuts false positives.
- Headline: "up to 5.1×" more accurate than baselines for performance problems; 92.86% top-1 for quality problems (p. 1).

### 1. Introduction (pp. 2-4)
- Two fault dimensions: application performance (AP: latency, errors) and response quality (RQ: hallucination, wrong answer) (p. 2).
- Existing LLM observability tools (Phoenix, OpenLLMetry, DCGM exporter, Prometheus, OpenTelemetry Collector) only cover AP (p. 2).
- Three innovations: enrich observability with LLM context; classify requests by a regression-predicted "fitted response time"; ResGAT + verification (p. 3).
- Contributions (pp. 3-4): framework; regression+classification for unstable latency; a benchmark RAG app with added logs/traces; experiments vs 8 baselines at component and inner-component level.
- Code: https://github.com/IntelligentDDS/LLMRCA (p. 4). The benchmark data release is not clearly stated (see "To verify").

### 2. Related Work (pp. 4-5)
- Metric-based (CauseInfer, Microscope, MicroRCA, MicroDiag, MicroCause, GROOT): causal graphs + PageRank / random walk; give service-level, not code-level, causes (p. 4).
- Log-based (LogCluster, LogRCA): do not link logs to requests (p. 4).
- Trace-based (TraceAnomaly, MicroRank, TraceRank, MonitorRank) (p. 4).
- Multimodal (Nezha, TrinityRCL, DiagFusion, FaaSRCA): "not yet adapted for LLM applications" (p. 5).
- No mention of kernel tracing, LLM-agent RCA, runbook/SOP-based RCA, or any LLM-as-diagnoser work. Related work is purely classic AIOps.

### 3. Preliminaries (pp. 5-10)
- 3.1 Background (pp. 5-6): defines LLM apps (prompting, RAG, agents) and the three telemetry types. Metrics split into system-level (CPU, memory) and application-level (latency, error rate). "Host level" observability = DCGM for GPU and Prometheus for CPU/mem/disk/net (p. 6). No kernel-level source is considered anywhere.
- 3.2 Motivation (pp. 6-10), three challenges: two fault aspects (AP and RQ); unstable response time; no RCA methods/benchmarks for LLM apps (p. 6).
- Table 1 (p. 7): fault taxonomy by level: Application (low quality, latency), Component (unreachable, timeout), Code (format mismatch, bugs, context-limit), Host (resource exhaustion, network), Context (unclear prompt, bad retrieval, knowledge misalignment, bad embeddings). Taken from [40, 53].
- 3.2.1 (pp. 7-9): on 100 request types, normal and abnormal (CPU contention) latency distributions overlap (Fig. 2). Response time correlates with output tokens at Pearson 0.962 (Fig. 4, p. 8). Motivation 1: latency varies with output length. Motivation 2: prompt faults cause slow responses "while showing normal system metrics" (p. 9).
- 3.2.2 (pp. 9-10): 46.9% of 552 faults found by Shao et al. in 100 GitHub LLM apps relate to response quality (p. 9). Motivation 3 and 4: quality faults are invisible to standard metrics; no standard per-component quality measure.

### 4. LLMRCA Framework (pp. 10-18)
- Four phases (Fig. 7, p. 10): (1) data collection, (2) causal graph construction, (3) offline training, (4) online RCA. The authors say the main novelty is in phases 1 and 2 (p. 10).
- 4.1 Data collection (pp. 11-13):
  - Metrics: system metrics per process, plus GPU metrics, polled every 10 s; missing values filled by the average of neighbours (p. 11). Tools: psutil and pynvml (Table 2, p. 12). Attributes: cpu_usage_percent, mem_rss/vms, disk read/write bytes, GPU util/memory/power/clock/SM activity (p. 12).
  - Logs: hand-added log statements in rag.py plus vLLM/LlamaIndex logs, one unified format, parsed with Drain (pp. 11-12).
  - Traces: OpenTelemetry via Phoenix; they had to propagate trace IDs across components by hand (Fig. 9b), add spans for scheduler/decoder inside vLLM, and add LLM-specific span attributes (prompt.instruction, prompt.context, relevance scores, token counts) (pp. 12-13).
- 4.2 Causal graph (pp. 13-15):
  - One graph per request. Time alignment by request: the trace defines a window; metrics averaged over it; logs inside it attached (p. 13).
  - Four node types: instance (component), metric (host state), log (code state), context (LLM context) (p. 13).
  - Edges: invocation (from spans), monitoring (instance→metric), code (instance→log), trace attribute (instance→context), and metric→metric edges **decided by an LLM** reading the architecture (p. 14). Which LLM, which prompt, and how good these edges are, is not reported.
  - Node attributes (pp. 14-15): instance = span duration; metric = average of the 6 samples (60 s) **before** the request (Eq. 2, p. 14) (this conflicts with "averaged over the trace window" on p. 13); log = Drain template counts; context = token length (for AP) or cosine similarity query↔context and context↔answer, plus an LLM judging the prompt (for RQ) (p. 15).
- 4.3 Model training (pp. 15-17):
  - XGBoost regresses response time from input and output token counts, trained on normal requests. Its predictions are binned into equal-width classes (e.g., fast/medium/slow); the class is a one-hot node attribute (p. 15).
  - ResGAT autoencoder: GAT layers with residual links; GAT decoder + linear layer; MSE reconstruction loss (Eqs. 7-10, pp. 16-17). Algorithm 1 on p. 16.
- 4.4 RCA (pp. 17-18):
  - Per node type, mean and std of reconstruction error on normal training graphs; Z-score at test time (p. 17).
  - Hierarchical verifier (p. 18, Algorithm 2): inner-component causes must be leaf nodes (metric, log, context); a cause is kept only if there is a path to the root where every intermediate node has Z > 1; component-level causes are instance nodes that are ancestors of a kept inner cause, ranked by Z.

### 5. Experimental Evaluation (pp. 18-27)
- RQs (pp. 18-19): RQ1 effectiveness; RQ2 modality and module ablation; RQ3 configurations; RQ4 efficiency/scalability.
- 5.1 Setup (pp. 19-21):
  - Hardware: Xeon Gold 6326 64 cores, 128 GB, 6x NVIDIA A40 40 GB, CUDA 12.4 (p. 19). XGBoost with 4 classes; ResGAT 4 layers, hidden 32, latent 16; Adam lr 0.001; 100 epochs (p. 19).
  - App: retriever + reranker + generator; Table 3 (p. 20): bge-large-en-v1.5, Qdrant, chunk 1024, bge-reranker-large, Llama-3-8B-Instruct, vLLM, temperature 0.2, max tokens 256.
  - Collection overhead over 1,000 requests: 2.1 s → 2.19 s (+4.3%); metrics +0.9%, logs +1.6%, traces +1.8% (p. 19).
  - Fault injection (pp. 19-21): 42 faults, 10 types (22 resource, 6 code, 14 context) (p. 20). Table 6 (p. 21): CPU contention by cgroup CFS quota at 5-15%; GPU contention by `nvidia-smi -pl` at 200-800 W; "network congestion" by `asyncio.sleep(1-3 s)` in `_aretrieve()`; code defect = redundant loops / repeated printing; prompt fault = "answer with 300 words"; outdated DB = swap RGB for NQ corpus; LLM fault = swap Llama-3-8B for Qwen2.5-7B; embedding and reranker model swaps; API parameter changes. Ground truth location per fault is a node type (e.g., "CPU metrics", "Code logs", "Trace attributes").
  - Authors claim "The fault injection design avoids bias. We do not pre-select faults that would better support any single data modality" (pp. 19-20).
  - Data (p. 20): single-type = same query repeated; multi-type = 100 RGB queries. Raw: 1,364 / 16,751 (single) and 1,459 / 17,632 (multi) normal / anomalous. Training cleaning drops outliers outside the 5-95 percentile of latency. After cleaning: 1,000 train, 12,600 AP test, 4,200 RQ test per dataset.
  - Metrics: HR@k and NDCG@k (pp. 20).
- 5.2 Baselines (p. 22): 8 unsupervised methods from microservices; "transform our observability data into each method's input format"; same train/test data. Supervised methods excluded.
- 5.3 RQ1 (pp. 22-24): see Tables 7-9 below. Per-category (Fig. 10, p. 24-25): inner-component multi-type HR@1 Application 100%, Context 99.56%, Code 75.08%, Host 51.52%, Component 40%.
- 5.4 RQ2 ablation (p. 25): metrics matter most, then trace context, then logs. Authors explain this by the fault mix ("more system resource faults", p. 25). Removing the verifier drops HR@1 by up to 30.77%; removing residual by up to 16.73%; removing the classifier by 19.81% (p. 25). These are relative drops (e.g., RQ single 92.86 → 64.29 is a 30.77% relative drop).
- 5.5 RQ3 configurations (pp. 25-26): 3-4 layers best; hidden 32 or 128; latent 16 or 64; 3-5 classes. GAT beats GCN (HR@1 −6.93% AP, −29.79% RQ) and GraphSAGE (−2.04%) (p. 26).
- 5.6 RQ4 efficiency (pp. 26-27): on 100 train / 300 test requests. LLMRCA 14.76 s, 411.19 MB, 1.72 MB disk; Nezha 8.48 s, 156.07 MB; FaaSRCA 15.18 s, 492.71 MB (p. 27). Inference is 11.19% of runtime at 40 nodes, 23.63% at 240 nodes. Training 14 s → 18.4 s from 40 to 240 nodes; inference 1.76 s → 7.02 s (p. 27).

### 6. Case Study (pp. 28-29)
- 6.1 (p. 28, Fig. 15): a graph with Z-scores; gpu1_graph_clock has the highest Z (3.4) but is filtered out because its path to the root (via Encoder 0.3, Retriever 0.2) is not anomalous. Top inner causes: cpu_usage 3.3, gpu3_graph_clock 3.1, max_tokens 2.7, llm_engine.py:564 2.2, mem_usage 2.1.
- 6.2 End-to-end (pp. 28-29, Fig. 16): wrong prompt template ("300 words"). Response 4.2 s vs 0.8 s normal; output 298 tokens vs 50-80; CPU 85% vs 45%; "prompt instruction mismatch" 0.77. XGBoost predicts 0.9 s, so the request goes to the 0-1.5 s bin; "prompt mismatch" node Z = 8.7, token count 6.2. Here they say one ResGAT model is trained **per bin** (p. 29), which differs from Section 4.3 (one model with a one-hot class feature, p. 15).

### 7. Discussion (pp. 29-30)
- Limitations (p. 29): converting everything to time series loses information; quality metrics cannot judge factual accuracy or reasoning; compute cost limits real-time use.
- Future work (p. 29): better fusion; LLM-as-a-judge for quality; faster graph processing; extend to RAG variants, then agents (planning, memory, tool nodes), then multimodal LLM apps.
- Practitioner advice: collect LLM context (prompts, retrieved docs) (p. 30).
- 7.2 Threats (p. 30): fault set may miss complex scenarios; parameter sensitivity; **only one RAG application** (they argue it is representative); lab differs from production; fast LLM evolution (MoE routing, reasoning "overthinking").

### 8. Conclusion (p. 30)
- Restates: up to 5.1× better for performance faults, over 90% for quality faults; claims the method is "comprehensive, interpretable, and scalable" (p. 30).

### References (pp. 30-33)
- 55 references. Heavy self-citation of the SYSU group (Nezha [51], MicroRank [50], TraceRank [52], FaaSRCA [16], ENOVA [17], Microscope [21], CauseInfer [5]). No appendix.

## Tables and figures explained

All figures and tables were viewed as page images (pp. 3, 8-11, 16, 18, 25-28), the tables also from the text layer.

- **Fig. 1 (p. 3):** the idea of levels: host (CPU/mem/GPU metric curves), application, component (a trace tree with span durations), code (log lines). The "host level" is only metric time series.
- **Fig. 2 (p. 8):** normal latency spreads from about 1 to 3.5 s; CPU-contention latency from about 2.5 to 5.5 s. They overlap around 2.5-3.5 s. Meaning: a single latency threshold cannot separate them. This is the motivation for the token-based classifier.
- **Fig. 3 (p. 8):** retrieve and rerank times stay flat (under about 0.5 s) while the LLM time grows with total time. The LLM generate step is almost all of the variance.
- **Fig. 4 (p. 8):** response time vs output tokens r = 0.962; vs input tokens 0.099. Output length alone explains most latency.
- **Fig. 5 (p. 8):** from Shao et al.: 552 faults; 259 (46.9%) quality-related; top non-quality item "Exceeding LLM context limit" 85 (15.4%). This is borrowed data, not theirs.
- **Fig. 6 (p. 9):** the prompt-fault example, short answer vs 300-word answer.
- **Fig. 7 / Fig. 8 / Fig. 9 (pp. 10-11):** framework diagram; Venn of "traditional RCA" inside "LLMRCA" (adds text content, relevance, token stats, LLM call parameters); log-format and trace-ID propagation code snippets.
- **Table 2 (p. 12):** full list of collection points. No kernel, no syscall, no scheduler data.
- **Table 5 (p. 20):** 1,000 train vs 12,600 + 4,200 test per dataset. The test set is 17× the training set.
- **Table 6 (p. 21):** fault recipes (described above). Note "network congestion" is a sleep in Python, not a network fault.
- **Table 7 (p. 23), AP component level.** Multi-type HR@1: LLMRCA 65.9 vs Nezha 33.33, TraceAnomaly 28.57, FaaSRCA 28.16, MicroRCA 19.05. So LLMRCA about doubles the best baseline at top-1. At HR@5 the gap almost vanishes: LLMRCA 89.21 vs MonitorRank 88.1, FaaSRCA 83.33. Meaning: the baselines usually find the right component in the top 5 (there are only a handful of components), and LLMRCA mainly wins at ranking it first. Note "w/o L" beats the full model on multi-type NDCG@3 (72.82 vs 72.65), so the full model is not best in every cell. The "1.26% to 245.93%" improvement range (p. 23) is relative, e.g., 65.9/19.05 = 3.46×.
- **Table 8 (p. 24), AP inner-component level (only PDiagnose and Nezha can answer this).** Multi-type HR@1: LLMRCA 61.47 vs Nezha 19.05 vs PDiagnose 11.9. 61.47/11.9 ≈ 5.2×: this is where the headline "5.1×" comes from, the comparison against the weakest of the two baselines. Against the best baseline (Nezha) it is about 3.2×.
- **Table 9 (p. 24), RQ.** Only LLMRCA and two of its own variants; **no external baseline**. HR@1 92.86 (single), 91.19 (multi). HR@3 = 100. Meaning: with mostly model-swap and prompt faults whose ground truth is "trace attributes", the right context node is almost always top 3.
- **Hidden denominator.** Most baseline numbers are exact multiples of 1/42: 28.57 = 12/42, 33.33 = 14/42, 42.86 = 18/42, 11.9 = 5/42, 16.67 = 7/42 (Tables 7-8). RQ variant numbers are multiples of 1/14: 92.86 = 13/14, 64.29 = 9/14, 78.57 = 11/14 (Table 9). So in at least these cells the unit of evaluation is the **injected fault** (42 AP faults, 14 context faults), not the 12,600 test requests. LLMRCA's own numbers (73.33, 65.16, 61.47) are not multiples of 1/42, so they may be averaged per request or across runs. The paper does not say. Effective N is therefore 42 (or 14), and one fault changes HR@1 by 2.4 (or 7.1) points.
- **Fig. 10 (p. 25):** radar charts of LLMRCA vs Nezha vs PDiagnose by fault level. LLMRCA is near 1.0 on Application and Context, about 0.5 on Host, about 0.4 on Component. Nezha and PDiagnose are small everywhere. The text calls Host 51.52% and Component 40% "strong" and Code 75.08% "moderate" (p. 24), which reads backwards.
- **Fig. 11 (p. 26):** sweeps of layers, hidden dim, latent dim, class count. Curves are noisy: e.g., inner-component AP HR@1 moves between about 53% and 63% with layers, and drops at 3 layers then rises at 4. With N = 42 faults, many of these swings are 2-4 faults. The chosen settings (4 layers, 32, 16, 4 classes) look tuned on the same test set.
- **Fig. 12 (p. 26):** GAT vs GCN vs GraphSAGE. Biggest effect on RQ: GCN HR@1 about 64 vs GAT about 91.
- **Fig. 13 (p. 27):** runtime 8-15 s for all methods; LLMRCA near the top with FaaSRCA. Memory 411 MB vs Nezha 156 MB. PDiagnose uses the most disk (about 170 MB). LLMRCA's error bars exist, so some repeats were done here, but the number of repeats is not stated.
- **Fig. 14 (p. 27):** training time 13 → 18.4 s and inference 1.76 → 7.02 s across 40 → 240 nodes. How larger graphs were produced is not explained.
- **Fig. 15 / Fig. 16 (p. 28):** the verifier example and the end-to-end prompt case (described in §6 above).

## Key findings to cite (with page numbers)

- Response time correlates with output tokens at Pearson 0.962 in their RAG app (p. 8).
- 46.9% of 552 LLM-app faults (from Shao et al.) relate to response quality (p. 9).
- Collection overhead +4.3% (2.1 s → 2.19 s) over 1,000 requests (p. 19).
- 42 injected faults, 10 types: 22 resource, 6 code, 14 context (p. 20).
- AP component-level multi-type HR@1: 65.9% vs best baseline 33.33% (Nezha) (p. 23).
- AP inner-component multi-type HR@1: 61.47% vs 19.05% (Nezha) and 11.9% (PDiagnose) (p. 24).
- RQ HR@1: 92.86% single-type, 91.19% multi-type; no external baseline (p. 24).
- By fault level (multi-type, inner-component HR@1): Host 51.52%, Component 40%, Code 75.08%, Context 99.56%, Application 100% (p. 24).
- Verifier removal: up to −30.77% HR@1 (relative); classifier removal: −19.81% (p. 25).
- Metrics are the most useful modality in their ablation, logs the least (p. 25).
- Runtime 14.76 s, memory 411.19 MB vs Nezha 8.48 s, 156.07 MB (p. 27).

## Quotable sentences

> "we propose LLMRCA, the first multilevel and unsupervised RCA framework that leverages multimodal observability data to identify root causes in LLM applications." (p. 1)

> "This instability presents a critical challenge: how to distinguish between “normal slowness” and “abnormal slowness.”" (p. 7)

> "We use LLMs to analyze the system architecture and component dependencies to identify metric relationships" (p. 14)

> "The fault injection design avoids bias. We do not pre-select faults that would better support any single data modality." (pp. 19-20)

> "Our evaluation uses only one RAG-enhanced LLM application." (p. 30)

## Methodology weaknesses and things glossed over

- **Tiny effective sample.** Baseline scores are multiples of 1/42 and RQ scores of 1/14. The 12,600 "test entries" hide an N of 42 faults (14 for RQ). One fault = 2.4 or 7.1 points. No confidence intervals, no significance tests, no repeats reported for accuracy.
- **Unit may differ between LLMRCA and baselines.** LLMRCA's values are not multiples of 1/42 while most baselines' are. If LLMRCA is scored per request and baselines per fault, the comparison is not like for like. Not explained.
- **No held-out split.** No dev/test separation. Hyperparameters (Fig. 11, Fig. 12) are swept and chosen on the same test faults. Fault types in test are all ones the authors designed the context nodes for.
- **Ground truth is the node type the method creates.** Most quality faults have ground truth "Trace attributes" (Table 6, p. 21), and those attributes (model name, API parameters, relevance scores) are exactly the context nodes LLMRCA adds. Baselines never see these nodes. So high RQ and Context scores are partly by construction. A model swap shows up as a changed `llm.model_name` string; finding that is easy for any diff.
- **No external baseline for RQ** (Table 9). The 92.86% is only compared with ablations of itself.
- **The classifier uses the real output token count.** XGBoost predicts "normal" latency from input and output tokens (p. 15). A fault that makes the LLM write more tokens (the prompt fault) then gets a "slow is normal" prediction. The end-to-end case says 298 output tokens predict 0.9 s (p. 29), which contradicts the r = 0.962 token-latency link (p. 8). Also 298 completion tokens exceeds the configured max_tokens of 256 (Table 3, p. 20). The case looks illustrative, not measured.
- **Internal inconsistencies.** Metric window: "averaged over the trace window" (p. 13) vs "60 s preceding the request" (p. 14). Model: one ResGAT with one-hot class (p. 15) vs one model per bin (p. 29). Motivation 2 says prompt faults show normal system metrics (p. 9), but the case shows CPU 85% vs 45% (p. 29).
- **Fault realism.** "Network congestion" is `asyncio.sleep` in Python code, so it is a code delay, not a network fault (p. 21). GPU contention via `nvidia-smi -pl 200-800 W` on A40 cards: I believe the A40 board limit is about 300 W, so the 400/600/800 W levels may do nothing (to verify). Code defect = repeated printing. Contention faults are not stressor processes, they are cgroup caps.
- **LLM-built metric edges.** Metric→metric edges come from an LLM reading the architecture (p. 14). Which model, which prompt, and whether the edges are right is never shown, and this step is not ablated.
- **Training data cleaning** removes latency outliers outside 5-95 percentile (p. 20). This makes the normal model tighter and the tests easier.
- **Bias in fault mix.** 22 of 42 faults are resource faults (p. 20), and the ablation finds metrics most useful (p. 25). The authors themselves admit the ranking follows the mix.
- **Efficiency is measured on 100 train / 300 test requests** (p. 26), not on the main dataset. The scale-up to 240 nodes is not explained.
- **One app, one machine, one LLM.** External validity threat accepted by the authors (p. 30).
- **"First" claim.** They say no RCA method exists for LLM applications (p. 22). This is plausible for the submission date (April 2025) but should be checked against later work.

## Open questions the paper leaves

- Would kernel-level signals (scheduler run-queue latency, cgroup throttling events, GPU driver waits) lift the weak Host (51.52%) and Component (40%) categories? Our work can answer this in kind: we diagnose CPU caps and contention from LTTng kernel traces, where they only have 10 s psutil averages.
- Does the method transfer to a second app or to agent-based LLM apps? Not tested. Our two-app setup (Sock Shop, Train Ticket) plus controlled programs is a stronger design on this point.
- How good are the LLM-made metric edges? Not answered; outside our scope.
- What is the result per request vs per fault, with confidence intervals? Not answered.
- Can an LLM agent with written diagnosis procedures do better than a GNN autoencoder on the same faults? Not tested; this is our question.

## How we can use it

- **Related-work sentence (draft):** "LLMRCA (Tan et al., 2026) extends multimodal RCA to LLM applications by building a per-request graph of metric, log and trace-context nodes and ranking nodes by GNN reconstruction error. Like other multimodal methods, it observes the host only through periodic resource metrics and encodes no expert diagnosis procedure; its weakest category is host-level resource faults (HR@1 51.52%)."
- **Method to borrow:**
  - The per-request alignment idea (the trace defines the time window, other data are attached to it) is close to what we do when we cut kernel events by request span.
  - Report results per fault category (their Fig. 10) and per level (component vs inner-component). Our blueprint results can be shown the same way.
  - Report collection overhead per modality (+0.9/+1.6/+1.8%, p. 19). We should give the same breakdown for LTTng kernel + UST.
- **Compare with our results:** Their CPU contention = cgroup CFS quota 5-15% (p. 21), close to our CPU-cap problems. Their metric-only "host" diagnosis gets about 50% top-1; we can say our kernel-trace blueprints target exactly this class. Do not claim a direct number comparison: different system, different metric, N = 42.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not a GNN/autoencoder baseline like Nezha/FaaSRCA/LLMRCA?" We should be ready to say why our setting (kernel traces, agent, per-problem procedures) is not directly comparable, or run one such baseline. It also gives us evaluation lessons to avoid: report effective N (runs, problems), use a held-out set (we have the frozen dev/test protocol), and give confidence intervals. Their ground-truth-by-construction issue is a warning for our blueprint verdict lines: reviewers will ask whether a blueprint's signal is the same thing the fault recipe sets.
- **Expert knowledge encoding:** none. Their only "knowledge" is the three hand-written verifier rules (leaf node, all-anomalous path, ancestor ranking) (p. 18) and the LLM-made metric edges. No SOPs, runbooks, or per-fault procedures. Our blueprints are a different kind of contribution.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Kernel tracing:** none. "Host level" = psutil and pynvml per-process metrics every 10 s (pp. 11-12). This is a clear gap we can point to.
- **Observability data:** strong link. Metrics + logs + OpenTelemetry traces with LLM-specific span attributes; per-request alignment (p. 13); overhead numbers (p. 19).
- **Agentic RCA:** none. LLMs appear only as (a) the system under test, (b) a helper to draw metric edges (p. 14), and (c) a judge of prompt quality (p. 15). Future work mentions agent-based apps as a target system, not as the diagnoser (p. 29).
- **Fault injection:** CPU limits via cgroup CFS quota (p. 21) overlap with our cgroup-limit problems; their "network congestion" via sleep is a weaker recipe than our toxiproxy/netem ones.

## To verify

- Whether the benchmark dataset (not only code) is released at the GitHub repo (p. 4 gives only the code link).
- Whether LLMRCA and the baselines are scored on the same unit (per fault vs per request); check the repository.
- NVIDIA A40 board power limit (I believe about 300 W); if so, the 400-800 W GPU-contention levels in Table 6 (p. 21) are no-ops.
- Which LLM builds the metric-dependency edges and which LLM judges prompts (pp. 14-15); not stated.
- Number of repeats behind the error bars in Fig. 13 (p. 27).

## Terms

- RCA (root cause analysis): finding which component, resource, or code part caused a failure or slowdown.
- RAG (retrieval-augmented generation): an LLM app that first fetches relevant documents from a store and then gives them to the LLM with the question.
- Application performance (AP) fault: a fault that makes the app slow or fail (latency, errors).
- Response quality (RQ) fault: a fault that makes the app's answers worse (wrong, irrelevant, too long) without a crash or obvious slowdown.
- Multilevel RCA: naming the cause at more than one level, e.g., the component and then the exact metric, log line, or context item inside it.
- Heterogeneous causal graph: one graph with different kinds of nodes (components, metrics, logs, context) and edges that say what can affect what.
- Graph attention network (GAT): a neural network on graphs where each node learns how much to listen to each neighbour.
- ResGAT: a GAT with residual (skip) connections, so each layer also keeps the node's own earlier features.
- Autoencoder reconstruction error: a model trained to copy normal data; when it copies a new data point badly, that point is likely abnormal.
- Z-score: how many standard deviations a value is from the normal mean.
- XGBoost: a fast, widely used gradient-boosted decision tree library for regression and classification.
- One-hot encoding: turning a category into a vector with a single 1, e.g., "slow" = [0, 0, 1].
- HR@k (hit ratio at k): the share of cases where the true root cause is in the top k of the ranked list.
- NDCG@k: a ranking score that gives more credit when the true cause is ranked higher in the top k.
- Drain: a common algorithm that turns raw log lines into templates (the fixed text) plus parameters.
- Context node: in LLMRCA, a graph node built from LLM-specific span data such as token counts, model name, or query-context similarity.
- Cosine similarity: a 0-to-1-style score of how close two embedding vectors point; used here as "relevance".
- Span attribute: a key-value field attached to one step (span) of a distributed trace.
- cgroup CFS quota: a Linux control that caps how much CPU time a group of processes may use per period.
- vLLM: a popular open-source server for running LLM inference efficiently.
- Single-type vs multi-type requests: the same query repeated vs 100 different queries, used to test stable vs unstable response times.
