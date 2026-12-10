# RUN: Root cause analysis in microservices with neural Granger causal discovery

## Citation

- **APA:** Lin, C.-M., Chang, C., Wang, W.-Y., Wang, K.-D., & Peng, W.-C. (2024). Root Cause Analysis in Microservice Using Neural Granger Causal Discovery. In *The Thirty-Eighth AAAI Conference on Artificial Intelligence (AAAI-24)* (pp. 206-213). AAAI Press.
- **In-text:** (Lin et al., 2024)
- **PDF:** `research-docs/papers/claude-recommendations/2024_Root-Cause-Analysis-in-Microservice-Using-Neural-Granger-Causal-Discov.pdf`
- **Version:** Published conference version. Running header "The Thirty-Eighth AAAI Conference on Artificial Intelligence (AAAI-24)" and printed page numbers 206-213 (PDF pages 1-8). Page numbers below are the printed ones (p. 206 = PDF page 1).
- **Cite key:** lin2024run

```bibtex
@inproceedings{lin2024run,
  author    = {Lin, Cheng-Ming and Chang, Ching and Wang, Wei-Yao and Wang, Kuang-Da and Peng, Wen-Chih},
  title     = {Root Cause Analysis in Microservice Using Neural Granger Causal Discovery},
  booktitle = {The Thirty-Eighth AAAI Conference on Artificial Intelligence (AAAI-24)},
  year      = {2024},
  pages     = {206--213},
  volume    = {},
  number    = {},
  doi       = {}
}
```

First author and year confirmed from the title page: Cheng-Ming Lin, 2024 (p. 206). Volume, issue and DOI are not printed in the PDF (to verify).

## Why it matters for our paper (2-4 lines)

RUN is a classic (non-LLM), metrics-only, causal-graph + PageRank RCA method, evaluated on **Sock Shop**, the same app we use. It belongs in related work as the "temporal causal discovery" line (after PC-based AutoMAP, RCD, CausalRCA). Its code is public (p. 206), so it is a realistic metrics-only baseline on our Sock Shop runs. It encodes no expert knowledge at all except two hand-set heuristics, which is a clear contrast with our blueprints.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (deep learning, causal discovery for RCA) |
| Data source | Synthetic data from random DAGs (PyAgrum CPTs), and Sock Shop metrics (pp. 210-211) |
| Scope (country, system, domain) | Microservice RCA; Sock Shop (13 microservices) (p. 210) |
| Period | Not stated |
| Sample size (N, unit) | Sock Shop: 10 root-cause categories x 5 instances = 50 cases; 38 time series, 600 timestamps each (p. 210, Table 1). Synthetic: 10-50 nodes, 2,000 timestamps (p. 210). Number of synthetic cases not stated |
| Main method | Contrastive pre-training (SimSiam-style, positive pairs only) of a DLinear encoder, then one forecaster per metric with a learnable attention matrix read as a Granger-causal graph, pruned to a DAG by Pearson correlation, then personalized PageRank from the trigger KPI (pp. 209-210) |
| Evaluation (metric, baseline) | HR@1/3/5 and MRR; baselines ε-Diagnosis, AutoMAP, Ψ-PC, RCD, CausalRCA (p. 210) |
| Main finding (one line, with number) | On Sock Shop CPU hog, RUN average HR@1 0.40 vs 0.28 for the best baseline ε-Diagnosis; on memory leak RUN HR@1 is 0.12, **below** ε-Diagnosis 0.20 (Table 2, p. 211) |

## Section-by-section notes

### Abstract (p. 206)
- Claim: PC-algorithm methods ignore time order. Example: a CPU spike happens before a latency rise, not at the same time, so PC "fails to capture such characteristics" (p. 206).
- RUN = neural Granger causal discovery + contrastive learning + PageRank with a personalization vector, outputs top-k root causes (p. 206).
- Says it "noticeably outperforms" state of the art on synthetic and Sock Shop data (p. 206). The tables only partly support this (see below).
- Code: https://github.com/zmlin1998/RUN (p. 206).

### 1. Introduction (pp. 206-207)
- Usual flow (Figure 1, p. 206, seen as image): an anomalous KPI raises an alarm and becomes the "trigger point"; a causal graph between KPIs is built; the root cause is found in the graph.
- Granger causality: x "causes" y if past x helps forecast y. Prior neural versions read forecasting-model parameters as causal links (Nauta et al. 2019) but do not use "contextual information" (p. 207).
- TS2Vec-style contrastive learning uses different timestamps as negative pairs. With periodic data, two points from the same phase can wrongly be pushed apart (Figures 2 and 3, p. 207, seen as images). RUN uses only positive pairs.
- Three contributions: the framework, positive-only contrastive learning, results plus an ablation (p. 207).

### 2. Related Work (pp. 207-208)
- 2.1 RCA in microservices: ε-Diagnosis (similarity between normal and abnormal periods), AutoMAP (PC + random walk), RCD (failure as intervention, Ψ-PC on subsets, divide and conquer). All ignore temporal dependency, the authors say (pp. 207-208).
- 2.2 Neural Granger: MSNGC, Tank et al. component-wise MLPs with sparsity, CUTS (irregular data). None use contextual information (p. 208).
- 2.3 Contrastive learning: TS2Vec; BYOL and SimSiam work without negative pairs (p. 208).

### 3. Problem Formulation (p. 208)
- Input: N KPI time series of length T, X in R^(N x T). Output: graph whose edges mean "Xi Granger-causes Xj", and the root cause X_culprit that leads to the trigger point (p. 208).
- Important: the root cause is a **metric** (node), not a service or a mechanism.

### 4. Methodology (pp. 209-210)
- **4.1 Pre-training (p. 209).** Backbone encoder is DLinear. Two overlapping random crops y1, y2 (Eq. 1). Loss is the SimSiam symmetric negative cosine with stop-gradient (Eq. 2). No negative pairs.
- **4.2 Neural Granger stage (p. 209).** A causal attention matrix G with entries αij in [0,1], all trainable. N separate forecasters, one per series i. Each takes the last w steps of every series, each multiplied by αji, and predicts the next value of series i (Eq. 3, Figure 5 seen as image). Loss is MSE (Eq. 4). An edge i to j is kept if αij > H (Eq. 5). Cycles are then removed by repeatedly dropping the edge with the lowest Pearson correlation until the graph is a DAG.
- **4.3 Diagnosis (pp. 209-210).** PageRank with node-weight personalization, following GrootRank. Dangling nodes get personalization Pd, others Pn, because dangling nodes are "more likely to be the root cause" (Wang et al. 2021). Ties are broken by "access distance" from the trigger point. Unlike GrootRank, unreachable nodes get distance 0 and a **larger** distance ranks higher (Eq. 6, p. 210).
- Case study (p. 212) adds that edges are reversed before PageRank. This step is not in Section 4.

### 5. Experiments (pp. 210-212)
- **5.1 Settings (p. 210).**
  - "No publicly available real-world dataset for root cause analysis is accessible" (p. 210), so synthetic + Sock Shop.
  - Synthetic: follows RCD; random DAG, conditional probability tables, one node re-generated as the root cause; 10-50 nodes; 2,000 timestamps; an anomaly detector picks the trigger point (p. 210). Which detector is not said.
  - Sock Shop: 13 microservices; CPU and memory metrics; "ten distinct categories of root causes ... each comprising five instances" (p. 210). Table 2 shows these are 5 services (carts, catalogue, orders, payment, user) x 2 faults (CPU hog, memory leak) (p. 211). Table 1: 38 time series, 600 timestamps (p. 210). The sampling interval is not stated. This matches the RCD Sock Shop design (5 min normal + 5 min fault, 50 datasets, see ikram-2022-rcd.md); the paper does not say it reused RCD's data (to verify).
  - Baselines: ε-Diagnosis, AutoMAP, RCD, Ψ-PC, CausalRCA (p. 210).
  - Metrics: HR@k (probability the true root cause is in the top k) and MRR (p. 210).
  - Implementation: AMD EPYC 7302, RTX A5000; w = 32; Adam lr 0.001; batch 128; H = 0.5; 50 epochs for pre-training and fine-tuning; Pd = 1, Pn = 0.5; k = 1, 3, 5 (p. 210).
- **5.2 Overall performance (p. 211).** Sock Shop (Tables 2 and 3) and synthetic (Figure 6, p. 212). Details in the next section.
- **5.3 Ablation (p. 212).** Without pre-training, performance drops clearly. Adding negative pairs drops it only a little; authors guess Sock Shop series are too short to show multi-periodicity (p. 212).
- **5.4 Case study (p. 212).** Figure 8: a learned graph with trigger carts-cpu and root cause payment-cpu. Root cause is a dangling node that affects the trigger. One hand-picked example.

### 6. Conclusion (p. 212)
- Restates the claim. Future work: scalability to datasets of different sizes and "larger-scale and more representative datasets" (p. 212). This is an admission that Sock Shop with 50 cases is small.

### References (p. 213)
- Read. Key ones for us: RCD (Ikram et al. 2022), AutoMAP (Ma et al. 2020), ε-Diagnosis (Shan et al. 2019), CausalRCA (Xin et al. 2023, JSS), Groot (Wang et al. 2021, ASE).

## Tables and figures explained

- **Figure 1 (p. 206), image.** Concept: anomalous KPI, causal graph, root cause node. No result.
- **Figures 2-3 (p. 207), image.** Motivation for positive-only pairs: two peaks of a sine wave would be wrong negatives. Toy picture, not real data.
- **Figure 4 (p. 208) and Figure 5 (p. 209), images.** Architecture. Encoder weights are shared from pre-training into the forecasters. One encoder-decoder per target series.
- **Table 1 (p. 210).** Sock Shop has only 38 series x 600 timestamps per case. This is a very small training set for N deep forecasters (one per metric), each trained 50 epochs.
- **Table 2 (p. 211), image. HR@k per target service, Sock Shop.**
  - Each cell for RUN is a multiple of 0.2, so each cell is **5 cases**. One extra hit moves a cell by 0.20. Baselines like AutoMAP show values like 0.05 or 0.23, so they seem averaged over many reruns; RUN seems to be one run per case (not stated).
  - CPU hog averages: RUN 0.40 / 0.48 / 0.52 (HR@1/3/5) vs best baseline ε-Diagnosis 0.28 / 0.32 / 0.32 (AutoMAP ties 0.32 at HR@5).
  - Memory leak averages: RUN 0.12 / 0.32 / 0.36 vs ε-Diagnosis 0.20 / 0.20 / 0.20. RUN **loses at HR@1** and wins at HR@3 and HR@5.
  - The "at least 63% improvement in CPU hog, and 80% improvement in Memory leak" claim (p. 211) does not match the table. My arithmetic: CPU hog gains are +43% (HR@1, 0.40 vs 0.28), +50% (HR@3), +63% (HR@5). So 63% is the **largest**, not the smallest, gain. Memory leak gains are -40% at HR@1, +60% at HR@3, +80% at HR@5. So 80% is again the best case, and HR@1 is a loss.
  - **Internal inconsistency.** In the CPU hog / Orders / HR@1 row, CausalRCA is shown as 0.80 (bold) and RUN as 0.00. But CausalRCA's HR@3 and HR@5 for Orders are 0.00, which is impossible (HR@3 can never be lower than HR@1). Also, RUN's printed CPU hog HR@1 average 0.40 only works if Orders is 0.80 (0.2+0.4+0.8+0.4+0.2 = 2.0, /5 = 0.40), while the printed row gives 0.24. CausalRCA's average 0.04 only works if Orders is 0.00. RUN's MRR for Orders is 0.825 (Table 3). So the two Orders HR@1 values are almost certainly swapped. The averages are probably right, the cells are a typo. My own reading, to confirm with the code.
  - RCD in this table is far worse than in the RCD paper itself. Here RCD* CPU hog HR@1 carts = 0.00, user = 0.12; the RCD paper reports 0.69 and 0.46 on what seems the same setup (ikram-2022-rcd.md, Table 1 p. 9). The authors note they "directly reran the experiments from the official codes" (p. 211). They do not explain the gap. A reviewer would ask whether the baselines were run well.
- **Table 3 (p. 211), image. MRR.** Only RUN vs ε-Diagnosis. CPU hog 0.484 vs 0.304. Memory leak 0.248 vs 0.227, a very small gap on 25 cases. AutoMAP and CausalRCA also produce rankings but are left out of MRR without a reason. An MRR of 0.248 means the true root cause is, on average, around rank 4 among 38 metrics.
- **Figure 6 (p. 212), image. Synthetic HR@k vs number of series (10-50).** RUN, RCD and Ψ-PC are close (about 0.45-0.65 HR@1). RCD beats RUN at 30 nodes on HR@1 (about 0.67 vs 0.57, read from the plot). RUN is highest at HR@5 for most sizes (about 0.86 at 10 nodes). ε-Diagnosis is near 0 at HR@1. AutoMAP and CausalRCA are not plotted at all. The authors say RUN is "less suitable" for this synthetic data (p. 211). So on synthetic data the honest reading is "about equal to RCD".
- **Figure 7 (p. 212), image. Ablation, average HR@k.** Read from the bars: CPU hog: no pre-training about 0.30, with negative pairs about 0.44, full RUN about 0.46. Memory leak: about 0.20, 0.27, 0.29. So pre-training adds about 0.1-0.16. The negative-pair difference is about 0.02, which is below one case on 25-case sets: it is noise. The paper's key novelty (positive-only pairs) is therefore **not shown** to matter on Sock Shop.
- **Figure 8 (p. 212), image. Case study graph.** 6 nodes: carts-db_mem, queue-master_mem, order-db_mem, catalogue_mem, carts-cpu (trigger, yellow), payment-cpu (root, red). Edges point into payment-cpu. Note that the figure shows a trigger and root in **different** services; in a CPU-hog-on-payment run, it is not clear why carts-cpu would be the trigger. One example, picked by the authors.

## Key findings to cite (with page numbers)

- On Sock Shop CPU hog, RUN average HR@1 = 0.40 vs 0.28 for ε-Diagnosis, the best baseline (Table 2, p. 211).
- On Sock Shop memory leak, RUN HR@1 = 0.12, below ε-Diagnosis at 0.20; RUN wins only at HR@3 (0.32 vs 0.20) and HR@5 (0.36 vs 0.20) (Table 2, p. 211).
- MRR: CPU hog 0.484 vs 0.304; memory leak 0.248 vs 0.227 (Table 3, p. 211).
- ε-Diagnosis, a simple normal-vs-abnormal similarity method, beats all the causal-graph baselines on Sock Shop "because the root cause in the sock-shop data exhibits distinct behaviors during normal and anomaly periods" (p. 211).
- PC-based Ψ-PC and RCD "yield varying root causes in each run" on Sock Shop (p. 211).
- Removing pre-training clearly lowers average HR@k; removing the positive-only design does not (Figure 7, p. 212).
- Sock Shop setup: 38 series, 600 timestamps, 10 categories x 5 instances (p. 210).

## Quotable sentences

> "As no publicly available real-world dataset for root cause analysis is accessible due to data confidentiality, we test on a synthetic dataset and a test bed utilizing an actual microservice-based application." (p. 210)

> "ϵ-diagnosis outperforms other baselines because the root cause in the sock-shop data exhibits distinct behaviors during normal and anomaly periods." (p. 211)

> "Although we adhere to the settings used in RCD, Ψ-PC and RCD yield varying root causes in each run and perform worse on the sock-shop dataset." (p. 211)

> "Nevertheless, excluding the incorporation of negative pairs in contrastive learning does not lead to a substantial decrease in performance." (p. 212)

## Methodology weaknesses and things glossed over

- **Tiny test set, no variance.** 5 cases per cell, 25 per fault type (pp. 210-211). No seeds, repeats, confidence intervals or significance tests. A 0.2 change is one case.
- **Improvement claim overstated.** "At least 63%" and "80%" are the best-case k, not the worst; at memory-leak HR@1 RUN loses (Table 2, p. 211).
- **Table 2 has an internal error** (Orders HR@1 swap; impossible CausalRCA HR@3 < HR@1). Shows weak checking of the results.
- **Baselines look under-tuned.** RCD numbers far below RCD's own paper on what appears to be the same Sock Shop design, with no explanation (p. 211). MRR omits AutoMAP and CausalRCA; Figure 6 omits them too.
- **No hyperparameter sensitivity.** H = 0.5, w = 32, Pd = 1, Pn = 0.5 are fixed (p. 210). With 50 cases there is no held-out split, so tuning on the test cases cannot be ruled out (not discussed).
- **Trigger point source unclear.** "An anomaly detection system" picks it on synthetic data (p. 210). For Sock Shop it is not said how the trigger KPI was chosen. The result depends strongly on it.
- **Ground-truth grain unclear.** Is a hit the exact metric (e.g. payment-cpu) or any metric of the right service? Not stated.
- **Granger is not causation.** Hidden common causes (load, shared host) create Granger links. The DAG step forces acyclicity by dropping low-Pearson edges, which is an ad hoc rule; real systems have feedback loops.
- **Diagnosis heuristics are ad hoc and partly undocumented.** "Dangling nodes are more likely root causes" and "bigger access distance ranks higher" (p. 210) are hand-set. Edge reversal appears only in the case study (p. 212).
- **Equation slips.** Eq. 4 has a leading minus sign on MSE and normalizes by N - w instead of T - w (p. 209). Eq. 2 notation is swapped compared with SimSiam (p. 209). Minor, but they hurt reproducibility from the text alone.
- **No runtime or cost.** N separate deep forecasters, 50 + 50 epochs, on a GPU (p. 210). Training time per case is not reported, although an RCA tool must run at incident time.
- **Only two fault types,** both resource hogs that are visible in the faulty service's own CPU or memory metric. These are the easiest faults for metrics. Nothing on latency, network, code or lock faults.
- **No logs, traces or kernel data.** Only metrics.
- **The main novelty is not supported by its own ablation** (Figure 7, p. 212).

## Open questions the paper leaves

- Does RUN beat simple baselines (ε-Diagnosis, NSigma, BARO) on more and harder fault types? **We can answer this**: our Sock Shop and Train Ticket runs cover many more families.
- How sensitive is RUN to the trigger KPI choice and to H? We could test by running it with several triggers per run.
- Does positive-only contrastive learning help on longer series with real periodicity (e.g. the sinusoidal Locust load)? Our runs are longer than 600 points if sampled at 1 s; partly answerable.
- What is RUN's runtime per incident? We would measure it if we run it.
- Can Granger-style links be learned from kernel-derived series (run-queue latency, syscall rates, futex waits per container)? Open; our kernel traces could feed it, but it is not our method.

## How we can use it

- **Related-work sentence (draft):** "Metric-based causal RCA methods build a dependency graph between KPIs and rank candidates with a random walk, using the PC algorithm (Ma et al., 2020; Ikram et al., 2022) or neural Granger causality (Lin et al., 2024). They return a ranked metric, not an explanation, and they are evaluated mostly on CPU and memory hogs in Sock Shop."
- **Method to borrow:** Not the method. The evaluation shape (HR@k and MRR over a ranked list) is the standard one; if we run RUN as a baseline we must report it the same way, mapping our ground truth to a metric or service.
- **Compare with our results:**
  - **Can it run on our data as a baseline? Yes, with work.** Code is public at github.com/zmlin1998/RUN (p. 206; repo state, licence and dependencies not checked, to verify). It needs per-run multivariate metrics (our Prometheus exports per container: CPU, memory, latency), a trigger KPI (e.g. front-end latency), and a ground-truth metric or service. It runs on one GPU (RTX A5000 in the paper, p. 210); 38 series x 600 points is small, so our 8 GB laptop GPU should be enough (my estimate, not tested).
  - Fair scope: only on families with a **service-level** root cause visible in metrics (CPU caps, memory, noisy neighbour, some network faults). For mechanism-level problems (futex contention, fd exhaustion, event-loop block, scheduling) RUN can at best name a service; it cannot name the mechanism. Our scoring would need a "service hit" level to be fair to it.
  - It is also likely implemented in the RCAEval benchmark suite, which would give a maintained version (to verify).
  - Expectation from this paper: on CPU/memory hogs RUN gets HR@1 of 0.12-0.40 on Sock Shop (Table 2, p. 211). Simple ε-Diagnosis is close. So a simple statistical baseline must sit next to RUN in our tables.
- **Weakness or reviewer comment of ours it helps fix:** Reviewers may ask "why not compare with classic causal RCA?" RUN (plus RCD, CIRCA, BARO) on our Sock Shop metrics answers that. It also supports our point that existing RCA work on Sock Shop uses only 2 fault types and 50 cases, which motivates our 79 problems and 1079 runs. No PLAN.md ids checked (to verify).
- **Threats a reviewer could raise against us, based on this paper:**
  - "Your agent uses kernel traces; did you check that a metrics-only causal method does not already solve these faults?" We need the baseline run.
  - Small per-cell samples: RUN's 5-per-cell weakness applies to us if some of our problems have few runs. Report per-problem n and confidence intervals.
  - Hand-set heuristics tuned on the test set: our blueprints were also written while looking at data; our frozen dev/test protocol is the answer and should be stated clearly.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: yes, metrics only (CPU, memory per service) on Sock Shop (p. 210). No logs, distributed traces or kernel traces.
- Agentic RCA: no LLM and no agent. Expert knowledge is limited to two hard-coded ranking rules (dangling nodes first; larger access distance first, p. 210). Our blueprints instead write down the mechanism, the signal and a decision rule per problem, and output an explanation, not just a ranked metric.
- Kernel tracing: no direct link. Indirect idea only: kernel-derived per-container time series could be extra nodes in such a causal graph.

## To verify

- Proceedings volume, issue and DOI (not printed in the PDF).
- Whether the Sock Shop data is RCD's released dataset or newly collected; the sampling interval behind 600 timestamps.
- Whether Table 2 Orders HR@1 values (RUN 0.00, CausalRCA 0.80) are swapped (my arithmetic says yes).
- State, licence and dependencies of github.com/zmlin1998/RUN; whether RCAEval includes RUN.
- How the Sock Shop trigger KPI was chosen and what counts as a hit (metric vs service).

## Terms

- Granger causality: series X "Granger-causes" Y if past values of X help predict Y better than Y's own past alone; it is about prediction, not true cause.
- Neural Granger causal discovery: using neural forecasting models and reading their learned input weights as Granger links between series.
- Trigger point: the KPI whose anomaly raised the alarm and from which the root-cause search starts.
- PC algorithm: a classic causal discovery method that builds a graph using conditional independence tests, ignoring time order.
- Ψ-PC: a variant of PC used in RCD that treats the failure as an intervention to find which variables changed.
- Personalized PageRank: a random walk on a graph that restarts more often at chosen nodes, used to rank likely root causes.
- Dangling node: a graph node with no outgoing edges.
- Contrastive learning: training an encoder so that two views of the same thing get similar representations.
- Positive / negative pair: in contrastive learning, a pair that should be close (positive) or pushed apart (negative).
- SimSiam: a contrastive method that learns from positive pairs only, using a stop-gradient to avoid collapse.
- DLinear: a simple linear time-series forecasting model that splits a series into trend and remainder.
- HR@k (hit ratio at k): share of cases where the true root cause is in the top k ranked answers.
- MRR (mean reciprocal rank): average of 1/rank of the true root cause; 1.0 means always ranked first.
- ε-Diagnosis: a simple RCA method that flags metrics whose distribution differs between normal and abnormal periods.
- CPT (conditional probability table): table giving a node's value probabilities given its parents, used to generate synthetic data.
