# BARO: robust metric-based RCA with multivariate Bayesian change-point detection

## Citation

- **APA:** Pham, L., Ha, H., & Zhang, H. (2024). BARO: Robust Root Cause Analysis for Microservices via Multivariate Bayesian Online Change Point Detection. *Proceedings of the ACM on Software Engineering*, 1(FSE), Article 98, 24 pages. https://doi.org/10.1145/3660805
- **In-text:** (Pham et al., 2024)
- **PDF:** `research-docs/papers/claude-recommendations/2024_BARO-Robust-Root-Cause-Analysis-for-Microservices-via-Multivariate-Bay.pdf`
- **Version:** The PDF is the arXiv copy (arXiv:2405.09330v1, 15 May 2024, p. 1), but it carries the final ACM layout and page labels (98:1 to 98:24). Page numbers below are PDF pages 1-24; PDF page N = article page 98:N. Published at FSE 2024 (PACMSE vol. 1, FSE issue, July 2024).
- **Cite key:** pham2024baro

```bibtex
@article{pham2024baro,
  author  = {Pham, Luan and Ha, Huong and Zhang, Hongyu},
  title   = {BARO: Robust Root Cause Analysis for Microservices via Multivariate Bayesian Online Change Point Detection},
  journal = {Proceedings of the ACM on Software Engineering},
  year    = {2024},
  volume  = {1},
  number  = {FSE},
  pages   = {98:1--98:24},
  doi     = {10.1145/3660805}
}
```

## Why it matters for our paper (2–4 lines)

BARO is the strongest simple, non-LLM metric baseline on our two apps (Sock Shop, Train Ticket) in later benchmarks (RCAEval, TORAI). It needs only metric time series, no labels, no call graph, and its code is public. A reviewer will ask "would BARO already find these root causes?". Use it in related work (metric-based RCA), as a baseline in evaluation, and in threats (it is very strong on loud stress-ng / tc faults, so our faults must go beyond those).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (unsupervised anomaly detection + RCA), empirical evaluation |
| Data source | Own fault-injection runs on Kubernetes; metrics from Istio + Prometheus + cAdvisor (p. 12) |
| Scope (country, system, domain) | Microservice benchmarks: Online Boutique (12 svc), Sock Shop (11 svc), Train Ticket (64 svc) (p. 11-12) |
| Period | Not stated (paper received 2023-09-28, p. 24) |
| Sample size (N, unit) | 300 failure cases: 100 per system = 5 target services x 4 fault types x 5 repeats (p. 12) |
| Main method | Multivariate BOCPD on latency and error metrics finds the first change point; RobustScorer ranks every metric by max |x - median| / IQR after that point (p. 8-10) |
| Evaluation (metric, baseline) | AD: Precision/Recall/F1 vs N-Sigma, SPOT, BIRCH, UniBCP. RCA: AC@k, Avg@5 (k=1,3,5) vs Dummy, CausalRCA, epsilon-Diagnosis, RCD, CIRCA, N-Sigma, each paired with every detector (p. 13-14) |
| Main finding (one line, with number) | Coarse-grained (service) Avg@5 of 0.86 / 0.95 / 0.81 on OB / SS / TT, about the same as the best baselines given the true injection time, and much better than causal-graph methods on Train Ticket (CausalRCA 0.28, RCD 0.05) (Table 3, p. 16) |

## Section-by-section notes

### Abstract (p. 1)
- Problem: many RCA methods assume a perfect anomaly detector that gives the exact failure start time. Real detectors are not perfect.
- BARO joins detection and RCA. Multivariate BOCPD detects the anomaly. RobustScorer, a "nonparametric statistical hypothesis testing technique", ranks root causes and is "less sensitive to the accuracy of anomaly detection" (p. 1).
- Claim: beats state of the art in both AD and RCA on three benchmark systems (p. 1).

### 1. Introduction (p. 1-3)
- RCA answers two questions: which service, and which issue (CPU, memory, network) (p. 2).
- Three RCA families: hypothesis testing/statistics, topology graphs, causal discovery + graph centrality (PageRank, random walk, DFS) (p. 2).
- Gap: RCA papers either ignore AD or use simple AD (BIRCH in MicroRCA/MicroDiag, N-Sigma in MicroScope/MS-Rank). CIRCA and RCD need the failure time but assume it is known exactly (p. 2).
- Selling points: unsupervised (no labels), no operational knowledge (no call graph or causal graph), nonparametric, scale-equivalent, rotation-invariant (p. 2).
- Contributions: the method, experiments on three systems, a sensitivity study (p. 2-3).

### 2. Problem statement and background (p. 3-5)
- 2.1.1 Terms: failure = service cannot do its job; fault = root cause (CPU hog, memory leak, network disconnection); anomaly = observable symptom; root cause metric = metric that indicates the root cause (p. 3).
- 2.1.2 Formulation: n services, m metrics each, window of length T. Output 1: binary anomaly flag y. Output 2: if y=1, ranked root cause services and metrics (p. 3).
- 2.2 Only metrics are used. Logs could be turned into template-count time series but are out of scope (p. 3).
- 2.3 AD methods reviewed: N-Sigma (3-sigma rule), SPOT/dSPOT (extreme value theory), BIRCH (clustering), univariate offline Bayesian change point detection (CauseInfer). Commercial tools (Datadog, Dynatrace) use simple threshold-style univariate detection (p. 4).
- 2.4 RCA methods reviewed: statistical (epsilon-Diagnosis, N-Sigma), topology graph (MicroRCA, Sieve, Brandon, DLA, CIRCA; Datadog/Dynatrace DFS on trace graph), causal graph (PC, FCI, LiNGAM, GES + PageRank/random walk; RCD; CausalRCA with DAG-GNN) (p. 5).

### 3. BARO approach (p. 5-11)
- 3.1.1 Assumption on metrics: four golden signals (traffic, saturation, latency, errors). A fault counts as an anomaly only if it shows up in **latency and/or errors**. A traffic or saturation spike without latency/error change is treated as normal. For RCA, all metrics are scored (p. 6).
- 3.1.2 Assumption on propagation: the **first** detected change point is taken as the failure start time t̂_A. This does not mean the first anomaly is the root cause; it just splits normal from abnormal data (p. 6).
- 3.2 Overview (Fig. 1, p. 6): metrics -> Multivariate BOCPD -> RobustScorer -> ranked list of metrics (e.g., carts_cpu, carts_memory, orders_memory).
- 3.3 Multivariate BOCPD (p. 7-8): BOCPD (Adams & MacKay) tracks the "run length", the number of points since the last change. Posterior over run length is updated recursively (Eq. 1). A change point is where the most likely run length drops. The univariate likelihood is replaced with a multivariate Gaussian with inverse-Wishart prior (Xuan & Murphy), so changes in the correlation between metrics also count (Eq. 2). Prior settings: N0 = mn (number of series), V0 = pooled variance x identity (p. 8). Only latency and error series go into the detector; only the first change point is output (p. 8).
- 3.4 RobustScorer (p. 8-10): per metric, learn median and IQR from t0 to t̂_A. For each point after t̂_A, score a = |x - med| / IQR (Eq. 3). The metric score ρ is the max over the abnormal window (Eq. 4). Rank metrics by ρ; service ranking comes from the metric ranking. No p-value is used; the "test" is only a ranking (p. 10).
- Algorithm 1 (p. 9) gives the full pseudocode. It is very short. RobustScorer is essentially a robust z-score (modified z-score) with max aggregation.
- 3.4.2 Why robust (p. 10-11, Fig. 3): mean/std shift when t̂_A is late (abnormal points leak into the "normal" window) or early (fewer normal points). Median/IQR shift less. Fig. 3 example: delayed detection moves mean 0.23 -> 0.27 and std 0.20 -> 0.24, while median moves only 0.17 -> 0.19 and IQR 0.17 -> 0.19 (p. 10).
- 3.4.3 Correlated failures (p. 11): if one hidden cause (e.g., firewall misconfiguration) hits services A and B, BARO ranks A and B on top. It cannot name the real cause, only its nearest visible effects. This is stated, not evaluated.

### 4. Evaluation (p. 11-20)
- RQ1 AD effectiveness, RQ2 RCA effectiveness, RQ3 component value, RQ4 sensitivity (p. 11).
- 4.1 Setup (p. 11-12): Kubernetes, 1 master + 5 workers, each 16 CPU / 32 GB. One replica per service. Load 100-200 concurrent users, 40-50 requests per second (p. 11-12). Metrics via Istio + Prometheus + cAdvisor. Faults: CPU hog and memory leak with stress-ng via `kubectl exec`; network delay and packet loss with tc. Five target services each; Sock Shop targets: carts, catalogue, orders, payment, user (p. 12). Five repeats per (fault, service) -> 100 cases per system. The system is restarted after every case (no cooldown). Symptom onset is "usually around 1-3 seconds" after injection, judged by **visual inspection** (p. 12).
- Table 1 (p. 12): metrics per system: OB 49, SS 46, TT 212.
- 4.2 Metrics (p. 12-13): AD as binary classification; data before injection = normal, during = abnormal. RCA: AC@k = share of cases whose true root cause is in the top k; Avg@k = mean of AC@1..AC@k; k = 1, 3, 5 (Eq. 6, p. 13).
- 4.3 Each case is run 5 times "to avoid any randomness" and averaged. Servers with 8 CPU / 16 GB. Python 3.10 (p. 13).
- 4.4 Baselines (p. 13-14): AD: N-Sigma, BIRCH, SPOT, UniBCP. RCA: Dummy (random), CausalRCA, epsilon-Diagnosis (re-implementation from PyRCA, no original code), RCD, CIRCA (with a PC-built graph instead of the real call graph), N-Sigma. Hyperparameters from original papers.
- 4.5 RQ1 (p. 14, Table 2): BARO has the best F1 on all three. Baselines (except BIRCH) have recall 1 and precision around 0.5. BIRCH recall is very low (SS recall 0.05).
- 4.6 RQ2 (p. 15-17): each RCA method is combined with each detector, plus an "oracle" version with t_inject. Coarse (service) results in Table 3, fine (metric) results in Table 4. Claims: BARO best in 10 of 15 coarse cells; 7.5%, 58%, 189% better than CausalRCA on OB/SS/TT (p. 15). RCD and CausalRCA collapse on Train Ticket. N-Sigma beats CIRCA and RCD, possibly because CIRCA had to use a PC graph (p. 16). Fine-grained: BARO 0.61/0.81/0.67, "among the top" but not best (best 0.65/0.84/0.68) (p. 16).
- 4.7 RQ3 (p. 17-18): Multivariate BOCPD is the best detector to pair with RobustScorer. Given t_inject, CIRCA, N-Sigma and RobustScorer are close (0.77/0.95/0.70; 0.86/0.96/0.77; 0.86/0.95/0.79). With imperfect detectors, variation on OB is 62% for CIRCA, 33% for N-Sigma, 25% for RobustScorer (p. 18). BARO with its own detector reaches about the oracle accuracy.
- 4.8 RQ4 (p. 18-19): t̂_A = t_inject + t_bias, t_bias from -40 to +40 (unit not stated), on OB (Fig. 5) and SS (supplement Fig. S1, not in this PDF). Hyperparameter sensitivity of CIRCA alpha, RCD gamma, epsilon-Diagnosis alpha (Fig. 6): all small.
- 4.9 Run time (p. 19, Tables 5-6): BARO detection 44.83 / 30 / 173.37 s average; worst case 7 min on TT. RobustScorer 0.01 s. UniBCP 638-3292 s. CIRCA 7564.88 s on TT. Instrumentation: Istio, cAdvisor, Prometheus; Python, pandas, numpy (p. 20).

### 5. Threats to validity (p. 20)
- Construct: hyperparameters and metrics; handled by the sensitivity study.
- Internal: bugs; handled by established packages, testing, repeats.
- Conclusion: only four fault types.
- External: one deployment setting and one collection strategy per system. They argue the real 5-node cluster and popular benchmarks reduce this.

### 6. Conclusion (p. 20)
- Future work: add multimodal data (logs, traces) (p. 20).

### 7. Data availability (p. 20)
- Code: https://github.com/phamquiluan/baro [12]. Zenodo software artifact doi 10.5281/zenodo.11094092 [13]. Datasets on Zenodo record 11046533 [11] (p. 21).

### References (p. 21-24)
- Read. Key ones for us: Adams & MacKay BOCPD [22]; Xuan & Murphy multivariate CPD [75]; CIRCA [44]; RCD [40]; CausalRCA [74]; PyRCA [47]; Soldani & Brogi survey [60].

## Tables and figures explained

- **Fig. 1 (p. 6):** pipeline sketch only. No numbers.
- **Fig. 2 (p. 8):** latency series from one OB and one SS case with change points. The first change point lines up with a clear jump in latency. Later change points also appear (propagation). It is two hand-picked examples, not an evaluation.
- **Fig. 3 (p. 10):** one synthetic-looking series showing early vs late t̂_A. Numbers given above. Shows the idea, not proof.
- **Table 1 / Fig. 4 (p. 12):** dataset size and setup diagram. 46 metrics for 11 Sock Shop services is very few (about 4 per service), which makes ranking easier than on our data.
- **Table 2 (p. 14), AD:** BARO F1 0.82 / 0.75 / 0.81 vs N-Sigma 0.70 / 0.72 / 0.67. All main baselines have recall 1 and precision about 0.5. Precision 0.5 with recall 1 is exactly what you get if a detector flags *everything* when there is one normal and one abnormal sample per case. So the baselines likely fire on nearly every normal segment. BARO's precision 0.60-0.69 means it still fires on about half to two thirds as many normal segments as abnormal ones. So the AD gain is real but BARO is far from a clean detector. The paper does not say how many normal samples exist or how long they are.
- **Table 3 (p. 16), coarse RCA Avg@5:** Sock Shop: BARO 0.95; RobustScorer[t_inject] 0.95; N-Sigma[t_inject] 0.96; CIRCA[t_inject] 0.95; CausalRCA 0.60; RCD 0.48; Dummy 0.38. Train Ticket: BARO 0.81; RobustScorer[t_inject] 0.79; N-Sigma[t_inject] 0.77; CIRCA[t_inject] 0.70 (on 15/100 cases only); CausalRCA 0.28; RCD 0.08; Dummy 0.07. Meaning: on Sock Shop, given the right time, a plain z-score is as good as BARO. BARO's real edge is (a) it makes its own good time estimate, and (b) on Train Ticket it beats causal methods by a lot. Per fault on TT, BARO is weaker on network faults (DELAY 0.64, LOSS 0.70) than on CPU 0.90 / MEM 0.98. Odd point: BARO (0.81) beats its own oracle RobustScorer[t_inject] (0.79) on TT, so the detected time is sometimes "better" than the injection time. Not discussed.
- **Table 4 (p. 17), fine RCA Avg@5:** BARO 0.61 / 0.81 / 0.67. Best: CausalRCA 0.65 on OB; RobustScorer[SPOT] 0.84 on SS; N-Sigma[t_inject] 0.68 on TT. Meaning: naming the exact metric is harder; BARO is near the top but not the winner. Weak spots: OB CPU 0.51, MEM 0.51, LOSS 0.47.
- **Fig. 5 (p. 19), t_bias sweep on OB (viewed as image):** BARO's AC@1 stays about 0.55-0.6 across -40..+40. N-Sigma and CIRCA hold about 0.55 until roughly +10..+15, then fall to about 0.15-0.2 at +40 AC@1. epsilon-Diagnosis is flat but near zero (AC@1 about 0.02), so "resistant" only because it never works. RCD climbs from about 0.1 at -40 to about 0.5 near +15, so its curve depends on bias in a different way. Avg@5 tells the same story: BARO about 0.85 flat. Units of t_bias are not given (seconds or samples).
- **Fig. 6 (p. 19), hyperparameters on OB (viewed as image):** CIRCA about 0.58 AC@1 / 0.82 AC@3 across alpha. RCD about 0.4 AC@1 / 0.5 AC@3 with small wiggles. epsilon-Diagnosis completely flat (AC@1 about 0.01, Avg@5 about 0.12). BARO itself has no hyperparameter sweep (BOCPD hazard rate, prior) shown.
- **Tables 5-6 (p. 19), run time:** BARO detection 30-173 s per case on average, RCA 0.01 s. Meaning: the expensive part is BOCPD; the scorer is basically free. When later papers report "BARO 0.01 s" (e.g., TORAI), they are likely timing only the scorer with a given injection time.

## Key findings to cite (with page numbers)

- BARO coarse-grained Avg@5: 0.86 (OB), 0.95 (SS), 0.81 (TT) (Table 3, p. 16).
- BARO beats CausalRCA by 7.5%, 58%, 189% in overall coarse Avg@5 on OB/SS/TT (p. 15).
- RCD Avg@5 on Train Ticket is 0.05-0.08, close to random 0.07 (p. 15, Table 3 p. 16).
- Given the true injection time, CIRCA, N-Sigma and RobustScorer score 0.77/0.95/0.70, 0.86/0.96/0.77 and 0.86/0.95/0.79 (p. 18).
- BARO anomaly-detection F1: 0.82 / 0.75 / 0.81; baselines' recall 1 with precision about 0.5 (Table 2, p. 14).
- Fine-grained BARO Avg@5: 0.61 / 0.81 / 0.67, best others 0.65 / 0.84 / 0.68 (p. 16).
- RCA step takes 0.01 s; detection 30-173 s average, max 7 min (p. 19).
- Symptom onset 1-3 s after injection, judged visually, under 100-200 concurrent users (p. 12).

## Quotable sentences

> "we assume that anomalies should be visible in the metrics, subsequently affecting Latency and/or Errors." (p. 6)

> "we assume the first anomaly corresponds to the time when the failure first occurs." (p. 6)

> "Note that we do not use the p-value to reject/accept a possible root cause as in standard hypothesis testing." (p. 10)

> "Although the true root cause is the misconfiguration, RobustScorer ranks services A and B as the top probable root cause services since they are the immediate successors of the true root cause." (p. 11)

> "we employ a single deployment setting for each microservice system and a single data collection strategy, which potentially limits the generality of our work." (p. 20)

## Methodology weaknesses and things glossed over

- **Faults are loud and match the metrics.** stress-ng CPU/memory and tc delay/loss directly move cAdvisor CPU, memory and network series of the target container. The label (target service) and the strongest signal sit on the same metric. This favours "rank by biggest change". Quiet faults (scheduling, locks, DNS, page cache) are not tested.
- **Only 4 fault types, same 5 services per system, 5 repeats.** 20 distinct (fault, service) settings per system. No held-out services or fault types, so nothing tests generalisation.
- **Detection only looks at latency and error series** (p. 8). A fault that does not move latency or errors is "normal" by design. Our noisy-neighbor style faults ("KPIs barely move") would be invisible to BARO's detector.
- **Ground-truth start time is "visual inspection"** of 1-3 s lag (p. 12). No systematic check.
- **AD evaluation is under-described.** How normal and abnormal samples are built, and their length, is not given. Precision 0.5 / recall 1 baselines suggest a balanced two-sample-per-case setup where "flag everything" already scores F1 0.67.
- **"Consistently outperforms ... for all fault types" (p. 16) is overstated.** BARO is best in 10 of 15 coarse cells (p. 15), not best in fine-grained, and ties N-Sigma with t_inject. LOSS on OB is 0.62 (lower than RobustScorer[UniBCP] 0.79).
- **No variance or significance tests.** Five repeats are averaged but no std or test is reported. BARO's computation is deterministic, so the "repeat to avoid randomness" mainly matters for baselines.
- **Baselines were handicapped.** CIRCA ran with a PC-built graph, not the call graph it is designed for, and only on 15/100 TT cases (p. 16). epsilon-Diagnosis is a third-party re-implementation (p. 14).
- **Restart after every case** (p. 12) gives a clean, steady baseline window. Real systems rarely have that, which helps change-point detection.
- **Self-built data, authors' own method.** Same group later built RCAEval and TORAI where BARO also appears; independent replication is limited.
- **No BARO hyperparameter sensitivity** (BOCPD hazard rate, prior, window length T, sampling interval). Window length and sampling interval are not given in the paper text.
- **Supplement figures S1, S2** (Sock Shop sensitivity) are not in this PDF; cannot check.
- **BARO beats its own oracle on TT** (0.81 vs 0.79) and BARO equals several oracle numbers exactly on SS. Not explained.
- **Correlated failures (3.4.3)** are argued, not tested. BARO returns symptoms (affected services), not the mechanism.

## Open questions the paper leaves

- Does BARO still work when the fault does not move latency/errors or the target's own resource metric (e.g., CPU throttling by cgroup quota, lock contention, scheduler noise)? — Yes, our runs can answer this directly; we have faults chosen for "KPIs barely move".
- Does it name the problem type, or only the place? It ranks metrics; the top metric hints at type (cpu vs memory) only for resource faults. — Our blueprints output a mechanism; we can show the gap.
- How does it do on a realistic baseline window (no restart, background noise)? — Partly; our runs include normal baselines with Toxiproxy in path.
- What is BARO's false-positive rate on long normal runs? — We have normal runs; could measure.
- Does adding kernel-derived time series (e.g., per-container run-queue latency, futex wait) help BARO? — Yes, a "BARO + kernel features" variant is a cheap ablation for us.

## How we can use it

- **Related-work sentence (draft):** "Metric-based RCA methods such as BARO (Pham et al., 2024) detect the failure start with multivariate Bayesian change-point detection and rank metrics by robust deviation from the pre-failure median. They need no labels or call graphs and are strong on resource and network faults injected with stress-ng and tc, but they localise the affected service and metric rather than explain the mechanism, and they assume the fault shows up in latency or error metrics."
- **Method to borrow:**
  - Run BARO as our main non-LLM baseline. Inputs it needs: one wide table per run with a time column and one column per metric named `<service>_<metric>` (CPU, memory, network, latency, errors). The detector needs latency and error columns; or skip detection and pass the known injection time (the oracle setting, `t_inject`). Code: https://github.com/phamquiluan/baro (also packaged inside RCAEval, see `rcaeval-2025.md`). Pure Python, CPU only, trivial cost.
  - Report both "BARO[t_inject]" (oracle) and "BARO" (own detector), as the paper does. This separates "can it rank?" from "can it find the start?".
  - Use the median/IQR score as a reference tool inside blueprints when ranking per-container kernel features (robust to a sloppy window start).
  - Adopt the "Dummy" random baseline and AC@1/AC@3/Avg@5 for the localisation part of our evaluation.
- **Compare with our results:** On our loud families (CPU hog, memory, network delay), expect BARO to be near 0.9+ coarse Avg@5, like here. Our claim must rest on families where BARO falls toward random, and on diagnosis (mechanism) accuracy, which BARO does not produce. To verify: that our per-run metric exports (Prometheus/cAdvisor) include per-container CPU, memory, network, and per-service latency/errors with enough history before injection.
- **Weakness or reviewer comment of ours it helps fix:** "No non-LLM baseline" and "do you even need an agent?". It also raises a threat: if our problems are mostly stress-ng-style, a reviewer can say BARO solves them with 0.01 s and no LLM. PLAN.md ids: to fill by main agent.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Modality: metrics only (no logs, traces, or kernel traces). It is the reference point for "what metrics alone can do".
- BARO's two assumptions (fault visible in latency/errors; first change point = start) are exactly what kernel-level problems can break. Kernel tracing can see causes (run-queue wait, throttling, futex waits) that do not show as a metric change on the target service.
- Encoding of expert knowledge: none. BARO is fully statistical; no SOP, runbook or skill. Its only "knowledge" is the golden-signals assumption. Our blueprints encode a mechanism and a decision rule; BARO encodes none, which is the clean contrast.
- Correlated-failure section admits BARO returns the nearest visible effects, not the hidden cause (p. 11). That is the gap an agent with kernel evidence is meant to close.

## To verify

- That the Zenodo dataset record 11046533 and software DOI 10.5281/zenodo.11094092 are still live (cited p. 21).
- Sampling interval and window length T used in BARO's experiments (not stated in the paper text; check the GitHub repo).
- Units of t_bias in Fig. 5 (not stated).
- Supplement Figs. S1 and S2 (Sock Shop sensitivity) are not in this PDF.
- Which metrics our StrataTrace runs export per container/service, so BARO's input table can be built.

## Terms

- Anomaly detection (AD): deciding whether something abnormal is happening in the monitoring data.
- Change point: a time step where the statistical behaviour of a time series changes.
- BOCPD (Bayesian Online Change Point Detection): a method that, point by point, keeps a probability over "how long since the last change" and flags a change when that run length drops.
- Run length: number of consecutive points since the last change point.
- Inverse-Wishart prior: a standard prior distribution over covariance matrices, used so the multivariate model can be updated in closed form.
- Multivariate CPD: change-point detection that models many series together, so a change in their correlation can also be detected.
- RobustScorer: BARO's ranking step; score of a metric = largest |value - normal median| / normal IQR after the detected start.
- Median and IQR: the middle value and the spread of the middle half of the data; both are barely moved by a few outliers.
- Modified (robust) z-score: a z-score that uses median and IQR (or MAD) instead of mean and standard deviation.
- N-Sigma: flag or rank by how many standard deviations a value is from the mean (3-sigma rule).
- SPOT / dSPOT: anomaly thresholds learned from extreme value theory; dSPOT adapts to drift.
- BIRCH: a fast clustering algorithm; a point in a different cluster from its neighbours is called an anomaly.
- Coarse-grained vs fine-grained RCA: naming the faulty service vs naming the exact faulty metric.
- AC@k: share of cases where the true root cause is in the top k of the ranking.
- Avg@k: average of AC@1 to AC@k; one summary of ranking quality.
- t_inject (oracle time): the known fault injection time, given to a method instead of a detected time to show its best case.
- PC algorithm: a classic causal-discovery method that builds a causal graph from conditional independence tests.
- Four golden signals: traffic, saturation, latency, errors; the standard SRE monitoring signals.
- stress-ng / tc: Linux tools to create CPU/memory load and to add network delay or loss, used here to inject faults.
