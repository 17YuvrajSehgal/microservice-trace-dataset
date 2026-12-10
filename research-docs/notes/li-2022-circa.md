# CIRCA: Causal Inference-Based Root Cause Analysis with Intervention Recognition

## Citation

- **APA:** Li, M., Li, Z., Yin, K., Nie, X., Zhang, W., Sui, K., & Pei, D. (2022). Causal inference-based root cause analysis for online service systems with intervention recognition. In *Proceedings of the 28th ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD '22)*. ACM. https://doi.org/10.1145/3534678.3539041
- **In-text:** (Li et al., 2022)
- **PDF:** `research-docs/papers/claude-recommendations/2022_CIRCA-Causal-Inference-Based-Root-Cause-Analysis-for-Online-Service-Sy.pdf`
- **Version:** arXiv preprint arXiv:2206.05871v1 [cs.SE], 13 Jun 2022 (stamp on p. 1). It carries the KDD '22 reference block and DOI (p. 1). Page numbers here are the PDF's 1-11. The ACM page range in the proceedings is not printed and may differ.
- **Cite key:** li2022circa

```bibtex
@inproceedings{li2022circa,
  author    = {Li, Mingjie and Li, Zeyan and Yin, Kanglin and Nie, Xiaohui and Zhang, Wenchi and Sui, Kaixin and Pei, Dan},
  title     = {Causal Inference-Based Root Cause Analysis for Online Service Systems with Intervention Recognition},
  booktitle = {Proceedings of the 28th ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD '22)},
  year      = {2022},
  address   = {Washington, DC, USA},
  publisher = {ACM},
  pages     = {},
  doi       = {10.1145/3534678.3539041}
}
```

## Why it matters for our paper (2-4 lines)

CIRCA is a classic, non-LLM, metric-based RCA method with public code. It is a standard baseline in later RCA benchmarks and LLM-RCA papers. It encodes expert knowledge as a hand-built causal graph (call graph + a "four golden signals" template), which is a useful contrast to our blueprints (written diagnosis procedures + tools). Use it in related work and as a candidate metrics-only baseline in our results.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (plus theory: two theorems with proofs) |
| Data source | Synthetic VAR time series; real Oracle database metrics from a large banking system (p. 6) |
| Scope (country, system, domain) | "Online service systems"; real data is Oracle DB instances (monolith, not microservices) (p. 6) |
| Period | Not stated |
| Sample size (N, unit) | Simulation: 3 datasets x 10 graphs x 100 cases (p. 5). Real: 99 cases (faults), 197 metrics mapped, 2,641 graph edges (p. 6) |
| Main method | Structural graph from architecture + regression-based hypothesis testing (RHT) + descendant adjustment (p. 3-4) |
| Evaluation (metric, baseline) | AC@k (k<=5), Avg@5, run time T; baselines NSigma, SPOT, DFS, DFS-MS, DFS-MH, RW-Par, RW-2, ENMF, CRD with PC/PCTS/structural graphs (p. 5) |
| Main finding (one line, with number) | On real data, AC@1 0.404 vs 0.323 for the best baseline (NSigma), the "25%" relative gain; AC@5 0.763 vs 0.662 (p. 7, Table 3) |

## Section-by-section notes

### Abstract

- RCA is framed as a new causal inference task, "intervention recognition" (IR) (p. 1).
- Core idea: a metric is a root cause if its distribution, given its parents in the causal graph, has changed (p. 1).
- The graph is built from system architecture knowledge plus causal assumptions (p. 1).
- Headline: +25% recall at top-1 over the best baseline on real data (p. 1).

### 1. Introduction

- Terms: failure = deviation in service delivery; fault = its cause (p. 1).
- Data in OSS: metrics, logs, traces. They use metrics only, "the most widely available data", sampled e.g. once per minute (p. 1).
- An SLI violation (vs. the SLO) triggers RCA. Faults propagate, many metrics become abnormal ("anomaly storm") (p. 1).
- Three challenges (p. 1-2):
  1. No solution exists for IR. Sage uses counterfactuals and implicitly assumes no intervention.
  2. Getting the causal graph (CBN). MicroHECL and Sage use the call graph but only a few metrics.
  3. Observational data are incomplete. Figure 1 (p. 2): before the failure, "log file sync" counts are about 10 and AAS about 10. After the failure, points sit at log file sync over 1,000. There is no normal data in that region, so you cannot know how AAS "normally" behaves there.
- Fixes: point-wise hypothesis testing via regression; "descendant adjustment" to correct bias (p. 2).

### 2. Problem formulation

- 2.1: Uses Pearl's Ladder of Causation. Layer 1 = observation, Layer 2 = intervention (do-operator), Layer 3 = counterfactual (p. 2).
- Structural causal model: each metric = f(parents, hidden noise) (Eq. 1, p. 2).
- Assumptions: DAG (no cycles), Markovian (hidden noises independent), Faithfulness (every intervention causes an observable change) (p. 2).
- 2.2: Mapping: fault = unexpected intervention; fault-free data = observational; faulty data = interventional (p. 2-3).
- Definition 2.1: IR = find the intervened set m from L1 and P_m. Definition 2.2: root cause = intervened variables (p. 3).

### 3. Intervention Recognition Criterion

- Theorem 3.1: knowledge of IR equals Layer-2 knowledge under Faithfulness (p. 3).
- Corollary 3.2: you need Layer 2 to do IR. Corollary 3.3: Layer 3 (counterfactual) is not needed (p. 3). They use this to justify not comparing with Sage (p. 8).
- Theorem 3.4: V_i is a root cause iff P_m(V_i | pa(V_i)) differs from L1(V_i | pa(V_i)) (p. 3). In plain words: a root cause is a metric that no longer follows its normal relation with its direct causes. A symptom changes only because its parents changed.

### 4. CIRCA

#### 4.1 Structural graph construction (p. 3-4)

- Four "meta metrics" per service, after the SRE four golden signals: Traffic, Saturation (resources), Latency, Errors (p. 3).
- Fixed directions within a service (Figure 2a, p. 3): T -> S, T -> L, T -> E, S -> L, S -> E, L -> E. Saturation -> Latency is a stated "preference", since resources commonly explain latency (p. 3).
- Architecture extension (Figure 2b, p. 3): a dependency (e.g. a DB) is treated as part of the caller's Saturation and expanded into its own T/S/L/E. Three rules: caller Traffic -> callee Traffic; callee Latency -> caller Latency; callee output -> caller output (p. 3-4).
- Plug-in (Algorithm 1, p. 4): each real metric is mapped by hand to a meta metric. Empty meta metrics pass their parents' metrics down. Metrics derived from several meta metrics are placed as a common effect to avoid self-loops. Errors accumulate to descendants.

#### 4.2 Regression-based hypothesis testing (RHT) (p. 4)

- For each metric, train a regression from its parents on data before detection. The regression stands in for the structural equation.
- Score per time point: |(residual - mean residual)| / residual std (Eq. 3). Assumes i.i.d. normal residuals.
- Metric score = max over the abnormal window (Eq. 4).

#### 4.3 Descendant adjustment (p. 4-5)

- Idea: if a metric and its parent are both abnormal, prefer the parent (e.g. resource over latency, because adding resources is actionable) (p. 4).
- Metrics with score < 3 (three-sigma rule) are not candidates, but they pass their children's scores up to ancestors (p. 4).
- A candidate's score is increased by the max score of its (direct or passed-through) descendants (Algorithm 2, p. 5).

### 5. Experiments

#### 5.1 Setup (p. 5)

- Hardware: Xeon E5-2620, 22 cores, 57 GB RAM. Code: https://github.com/NetManAIOps/CIRCA (p. 5).
- 1-minute sampling interval. Window: t_delay = 5 min after detection, t_ref = 120 min reference, t_test = 10 min treated as faulty (p. 5).
- Metric: AC@k = average share of true root causes in the top k (Eq. 5), k <= 5, because 73% of developers only look at the top 5 (citing a survey) (p. 5). Avg@5 = mean of AC@1..AC@5. T = seconds per fault.
- Baselines (p. 5): graph step = PC-gauss, PC-gsq, PCTS, Structural; scoring = DFS, DFS-MS, DFS-MH, RW-Par (MicroCause-style), RW-2 (CloudRanger-style), ENMF, CRD; plus anomaly detectors NSigma (z-score) and SPOT. Only SPOT and ENMF use author code; the others were re-implemented "by our understanding" (p. 11).

#### 5.2 Simulation study (p. 5-6)

- Data: VAR model x(t) = A x(t) + beta x(t-1) + noise (Eq. 6). Node 1 is the SLI with no children. Edge weights uniform in (-2,-0.5) U (0.5,2), beta = 0.1 (p. 11).
- Fault: |M|-1 ~ Poisson; root-cause noise shifted by a_i * sigma_i for 2 time steps, sized so the SLI breaks three-sigma (p. 6).
- Graph given to all scorers = the true graph. RHT uses linear regression. RHT-PG adds the metric's own previous value as a parent ("perfect graph"). No descendant adjustment in simulation (p. 6).
- Baseline parameters tuned for best AC@5 on the first graph of D50 (p. 5).
- Robustness (Table 2, p. 7): faults split into Weak / Mixed / Strong by how much the root cause moves the SLI.

#### 5.3 Oracle database study (p. 6-7)

- 99 cases, high-AAS faults in Oracle DBs of a large bank (p. 6). Root causes labelled by DBAs (p. 6).
- Call graph extracted by hand from Oracle documentation (Figure 6, p. 11). 197 metrics mapped; 2,641 edges; graph built per instance (p. 6).
- RHT uses SVR (sigmoid kernel), chosen in Table 5 (p. 6, 11). CIRCA = RHT + descendant adjustment (p. 6).
- Case study (Figure 4, p. 8): root cause "log file sync" (LFS). DFS goes past LFS to "executions per second" (EPS, s = 3.3) and misses it. CIRCA boosts LFS from 1638.8 to 7028.6 using its child LFPW avg time (5389.8) (p. 7-8).
- Lessons: L1 knowledge is incomplete; "the effectiveness of the descendant adjustment has to be verified on more real-world datasets" (p. 8).

#### 5.4 Discussion (p. 8)

- Hyperparameters: stable across t_delay 0-300 and t_ref 60-300 (Figure 5).
- RW-Par / RW-2 underperform their original papers. Reasons given: MicroCause used operator metric priorities; CloudRanger used 5 s sampling vs 1 min here (p. 8).
- Invariant-network methods use only Layer-1 knowledge, so they do poorly (p. 8).
- Feasibility: the graph needs architecture docs + a manual metric-to-meta-metric mapping, done once per metric type and reusable across similar instances (p. 8).
- Scalability: RHT time grows about linearly; each metric scored separately, so it parallelises (p. 8).

### 6. Related works (p. 8-9)

- DFS methods are sensitive to anomaly detection; random walk / PageRank lack explainability; invariant networks are pairwise and limited by the causal hierarchy (p. 8).
- Sage is counterfactual, not used as baseline (p. 8).
- They link their criterion to contextual anomaly detection (parents = context) (p. 8).
- Data-driven causal discovery (NOTEARS etc.) gives graphs that operators cannot explain; MicroHECL and Sage use domain knowledge and are compatible with their structural graph (p. 8-9).

### 7. Conclusion and future work (p. 9)

- Future: use faulty data in regression; model hidden meta metrics (empty meta metrics break the Markovian assumption); learn from analysis mistakes to find missing monitoring (p. 9).

### Appendix A-B: Proofs (p. 10)

- A: IR is equivalent to Layer-2 knowledge (via "identifiable IR" and lemmas). B: proof of Theorem 3.4 via Lemma A.5. Both lean on the Faithfulness assumption.

### Appendix C: Implementation (p. 11)

- Python; R pcalg for PC (p. 11).
- Algorithm 3: random connected DAG generation (p. 11).
- Metrics not in the structural graph are dropped; baselines only use labelled metrics "for a fair comparison" (p. 11).
- Table 5: regression choice on D_O.

## Tables and figures explained

All viewed as page images (pages 2, 3, 7, 8, 11).

- **Figure 1 (p. 2):** log-log scatter. Normal points cluster at log file sync ~3-15, AAS ~3-10. Failure points jump to AAS ~15-1000 and LFS up to ~3,000. Meaning: the regression is asked to predict far outside its training range. This is the motivation for descendant adjustment.
- **Figure 2 (p. 3):** the T/S/L/E template and the WEB+DB skeleton. This is the whole "expert knowledge" of CIRCA: a fixed, generic causal template plus a call graph.
- **Table 1 (p. 7), simulation:** On D50, RHT-PG AC@5 0.952 vs Ideal 0.999; plain RHT 0.880; best baseline SPOT 0.761. On D500, RHT AC@5 drops to 0.644 vs RHT-PG 0.823; DFS is close at 0.611 and NSigma 0.579. So on the big graph, plain RHT is only a few points over simple methods. Random walk collapses on D500 (AC@5 0.017). The Ideal AC@1 is ~0.62 because faults often have several root causes, so top-1 cannot cover all. Std in brackets is across 10 graphs. Note the simulation matches CIRCA's own assumptions (linear, true DAG given), so this shows "works when assumptions hold", not real-world value.
- **Table 2 (p. 7), robustness on D50:** Strong faults (n=20 only): NSigma and SPOT AC@1 = 0.000, RHT 0.800, RHT-PG 1.000. Meaning: when a small root-cause change causes a big SLI change, the symptom looks more abnormal than the cause, and plain anomaly ranking fails. RHT handles it because it compares against parents. With n=20, one fault = 5 points, so these numbers are noisy. Weak faults (n=916) dominate the averages.
- **Table 3 (p. 7), real Oracle data:** CIRCA AC@1 0.404, AC@5 0.763, Avg@5 0.603, 0.578 s. Best baseline is plain NSigma (z-score, no graph): AC@1 0.323, AC@5 0.662. 0.404/0.323 = 1.25, the "25%" claim; in absolute terms +8 points at top-1, i.e. about 8 more correct of 99 cases. All graph-based baselines (DFS, RW, CRD) are worse than NSigma. Ideal AC@1 0.929 shows some cases have more than one labelled root cause.
- **Table 4 (p. 7), ablation:** NSigma 0.323 -> RHT 0.328 -> CIRCA 0.404 AC@1. So regression alone adds almost nothing on real data (+0.5 points AC@1, +1.5 AC@5). Nearly the whole gain comes from descendant adjustment, the heuristic part, not the causal-inference part. The authors' phrase "each of the 3 proposed techniques has a positive effect" (p. 8) hides how small the RHT step is.
- **Figure 3 (p. 7):** AC@5 box plots per scoring method x graph method across parameter settings. With PC graphs, DFS methods are near 0; with the structural graph they reach ~0.2-0.4. CIRCA sits around 0.64-0.76 for all graphs, highest with Structural (~0.76). Random walks do best with PCTS (~0.5).
- **Figure 4 (p. 8):** chain EPS (3.3) -> LFS (1638.8) -> LFS avg time (4431.7) / LFPW avg time (5389.8) -> AAS (480.2). All failure metrics spike at the end of the ~120-min window. Shows how adjustment lifts LFS above its children.
- **Figure 5 (p. 8):** AC@5 vs t_delay (0-300, t_ref=120) and vs t_ref (60-300, t_delay=300). CIRCA stays ~0.76-0.77; NSigma ~0.65-0.72; others 0.27-0.49. Odd: t_delay = 300 here, while default in 5.1 is 5 min; the axis seems to be in minutes in (a) but the text uses minutes for the default too. Unit is unclear (see To verify).
- **Figure 6 (p. 11):** hand-made Oracle call graph: SQL stages (Parse, Hard Parse, Execute, Scan, Sort) and memory structures (SGA caches, PGA, MEM).
- **Table 5 (p. 11):** RHT AC@1: Linear 0.197, SVR 0.328, RF 0.202, MDN 0.111 (694 s). Note Linear RHT (0.197) is worse than plain NSigma (0.323). The regression must be chosen well, and it was chosen on the same 99 test cases.

## Key findings to cite (with page numbers)

- CIRCA improves top-1 recall by 25% over the best baseline on real data (p. 1, p. 2).
- Real data: CIRCA AC@1 0.404, AC@5 0.763 vs NSigma 0.323 / 0.662; runtime 0.578 s per fault (p. 7, Table 3).
- Ablation: NSigma 0.323 -> RHT 0.328 -> CIRCA 0.404 AC@1 (p. 7, Table 4).
- Simulation D50: RHT-PG AC@5 0.952 vs Ideal 0.999 and SPOT 0.761 (p. 7, Table 1); p < 0.001 in t-test for AC@k (p. 6).
- Strong faults: anomaly detectors AC@1 0.000, RHT 0.800 (p. 7, Table 2).
- 99 real cases, 197 metrics, 2,641 edges, graph from Oracle docs (p. 6).
- Graph-based baselines on real data are all below plain z-score (p. 7, Table 3).
- Random-walk methods lose performance at 1-min sampling vs 5 s in CloudRanger (p. 8).

## Quotable sentences

> "we formulate the root cause analysis problem as a new causal inference task named intervention recognition" (p. 1)

> "the probability distribution of an intervened variable changes conditioned on parents in the Causal Bayesian Network (CBN)" (p. 1)

> "We argue that a metric is neither insightful nor actionable unless operators understand its underlying meaning." (p. 8)

> "Meanwhile, the effectiveness of the descendant adjustment has to be verified on more real-world datasets." (p. 8)

> "This work rests on a set of assumptions that a real application may not satisfy." (p. 9)

> "The other baseline methods are not publicly available. We implement them by our understanding." (p. 11)

## Methodology weaknesses and things glossed over

- **Only one real dataset, one fault type.** 99 cases, all "high AAS" faults on Oracle DB in one bank (p. 6). Not microservices, despite the framing. Generalisation is not shown. The authors admit this for descendant adjustment (p. 8).
- **Tuning on the test set.** Baseline parameters are chosen "for better AC@5" on D_O (p. 6). The SVR regression is chosen with Table 5 on the same D_O (p. 11). No held-out split. This inflates all numbers, CIRCA's included.
- **Gain comes from a heuristic.** Table 4 shows RHT (the causal part) gives +0.005 AC@1 over z-score. The descendant adjustment, which is a rule of thumb, gives most of the gain (p. 7). The theory section does not explain the real-data result.
- **Simulation matches the method's assumptions.** Linear VAR data, true DAG given, Gaussian noise (p. 5-6, 11). Linear RHT is then near-ideal by construction.
- **Re-implemented baselines.** Most baselines are the authors' own versions (p. 11), and RW methods underperform their papers (p. 8). Risk of weak baselines.
- **Manual graph cost not measured.** The 0.578 s runtime excludes the human work to map 197 metrics and draw the call graph (p. 6, p. 8). Metrics the authors could not map were dropped, and baselines were also limited to these (p. 11), so the metric set is pre-filtered by expert knowledge.
- **Small subgroups.** Strong faults n=20 (p. 7). Results on D100/D500 omitted because there are only 4 and 5 strong faults (p. 6).
- **No variance on real data.** Only one number per method on D_O; no confidence intervals or significance test there.
- **Output is a metric list, not a diagnosis.** It says "log file sync is anomalous given its parents", not why. No mechanism, no fix.
- **Possible typo:** Algorithm 2 line 11 tests s_Vj >= 3 but adjusts V_i (p. 5). Probably meant s_Vi. Check the code.
- **Assumes a long fault-free window.** t_ref = 120 min of normal data before detection (p. 5).
- **Real dataset availability not stated** in the paper.

## Open questions the paper leaves

- Does the structural-graph template (T/S/L/E) hold for microservices and for kernel-level resources? Our 79 problems could test this, if we can map kernel-derived metrics to Saturation.
- How much of CIRCA's gain survives with a proper dev/test split? Our frozen dev/test protocol could answer this for a baseline run.
- Can a metric-only method tell apart faults that look the same in metrics but differ in kernel behaviour (e.g. CPU throttling vs. noisy neighbour vs. lock contention)? This is a core claim we can test.
- How costly is the manual graph for a new system? Comparable question for our blueprint authoring cost.
- Does finer sampling (seconds, or event-level traces) help? They suggest coarse 1-min data hurts RW methods (p. 8). Our kernel traces are event-level.

## How we can use it

- **Related-work sentence (draft):** "Classic metric-based RCA methods such as CIRCA (Li et al., 2022) encode operator knowledge as a causal graph built from the call graph and the four golden signals, and rank metrics whose behaviour no longer matches their causal parents. They output a ranked list of anomalous metrics, not a diagnosis, and need a hand-mapped metric graph and a long fault-free reference window."
- **Method to borrow:**
  - The "compare a metric to what its parents predict" idea can be a check inside a blueprint tool (e.g. latency predicted from CPU and request rate; a large residual points to a hidden cause).
  - The AC@k / Avg@5 metrics if we report ranked outputs for a baseline.
- **Run it as a baseline on our data (classic RCA round):**
  - Public code: https://github.com/NetManAIOps/CIRCA (p. 5). Python.
  - Inputs it needs: (1) metric time series on a common grid (paper uses 1 min; our Prometheus exports are finer, which is fine); (2) a call graph (Sock Shop / Train Ticket service graph, which we have from traces or docs); (3) a manual mapping of each metric to a service and to T/S/L/E; (4) fault detection time t_d; (5) a fault-free reference window before t_d (default 120 min, p. 5). Our runs may be much shorter than 2 h; we would need a separate normal run as reference, or shorter t_ref (Figure 5 suggests 60 min is still fine for CIRCA, p. 8).
  - Output: ranked metrics. To score against our labels we need a mapping from metric to root-cause service and, for problem type, from metric to fault family. This mapping is extra work and a possible source of bias. Be explicit about it.
  - Kernel traces: CIRCA cannot read them. We could derive per-window kernel metrics (sched_switch counts, runqueue wait, syscall latency, page faults) and plug them under Saturation. This gives a fairer "kernel-aware CIRCA" baseline.
  - Cost: cheap, CPU only, under a second per case plus SVR training (p. 7). Laptop is enough.
- **Compare with our results:** Report CIRCA's root-cause-service or metric hit rate per problem family next to the agent with/without blueprint. Expect it to do well on resource faults visible in container metrics and poorly where metrics are silent (e.g. faults the fault catalog predicts are only visible in kernel traces).
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "Why not just use a classic causal RCA method on metrics?" Running CIRCA answers this directly. Also, reviewers can hold us to the standard CIRCA misses: tuning only on dev data and reporting on held-out test. We do this; CIRCA did not (p. 6, p. 11). PLAN.md ids: none known (to verify).
- **Expert knowledge contrast:** CIRCA's knowledge is a generic causal template (4 meta metrics, 3 dependency rules) plus a per-system metric mapping. It is reused across instances of one system type (p. 8). Our blueprints are per-problem: they carry the mechanism, the signal, a decision rule and tools. CIRCA says "where"; a blueprint says "what and why".

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data and RCA: direct link. It is a metrics-only causal RCA baseline. It uses no logs, no traces, no kernel data (p. 1).
- Kernel tracing: no direct use. But the Oracle wait events (log file sync, log file parallel write) are similar in spirit to kernel-level waits; their case study is a resource-wait root cause (p. 8). Kernel-derived metrics could fill the "Saturation" meta metric.
- Agentic RCA: no LLM. It is a classic baseline that LLM-RCA papers compare against.

## To verify

- ACM proceedings page range (not printed in the arXiv PDF).
- Whether the Oracle dataset D_O is publicly released (not stated in the paper). The CIRCA GitHub repo may hold only simulation data. I'm not sure.
- Whether CIRCA is already packaged in a benchmark suite (e.g. RCAEval) that would make running it on our data easier. Not stated in this paper.
- Algorithm 2 line 11 condition (s_Vj vs s_Vi) against the code (p. 5).
- Unit of t_delay / t_ref in Figure 5 (axis goes to 300, default t_delay is 5 min) (p. 5, p. 8).
- PLAN.md reviewer ids to link.

## Terms

- Intervention recognition (IR): the task of finding which variables were "forced" to change (the fault), given normal data and faulty data.
- Causal Bayesian Network (CBN): a directed acyclic graph where each arrow means "directly causes", used to reason about interventions.
- Structural causal model (SCM): a set of equations, one per variable, that compute it from its direct causes plus hidden noise.
- Ladder of Causation: Pearl's three levels of causal knowledge: seeing (observation), doing (intervention), imagining (counterfactual).
- do-operator: notation do(X=x) for setting X to x from outside, cutting its normal causes.
- Faithfulness assumption: every real intervention leaves a visible change in the data.
- Markovian assumption: the hidden noise terms of different variables are independent (no hidden common cause).
- Meta metric: one of four abstract signals per service (Traffic, Saturation, Latency, Errors) that real metrics are mapped to.
- Four golden signals: the SRE monitoring set of latency, traffic, errors and saturation.
- Structural graph: CIRCA's causal graph built from the call graph and the meta-metric template, not learned from data.
- Regression-based hypothesis testing (RHT): predict each metric from its parents using normal data, then flag it if the actual value is far from the prediction.
- Descendant adjustment: a rule that raises a suspect metric's score by the highest score among its abnormal descendants, to prefer causes over symptoms.
- AC@k: the average share of true root causes that appear in a method's top-k list.
- Avg@5: the mean of AC@1 to AC@5, one summary number for the top 5.
- PC algorithm: a classic method that learns a causal graph from data using conditional independence tests.
- PCMCI / PCTS: time-series versions of PC; PCTS turns the time-lagged graph into a graph among metrics.
- SPOT: a streaming anomaly detector based on extreme value theory.
- NSigma: a simple z-score anomaly score: how many standard deviations a value is from its normal mean.
- Invariant network: a graph of stable pairwise relations between metrics; a broken relation signals a fault (ENMF, CRD).
- SLI / SLO: service level indicator (a health metric such as response time) and service level objective (its allowed limit).
- Average Active Session (AAS): an Oracle database health metric, the average number of sessions actively working or waiting.
- Support Vector Regression (SVR): a non-linear regression method based on support vector machines.
