# TraceRCA: practical root-cause microservice localization from traces

## Citation

- **APA:** Li, Z., Chen, J., Jiao, R., Zhao, N., Wang, Z., Zhang, S., Wu, Y., Jiang, L., Yan, L., Wang, Z., Chen, Z., Zhang, W., Nie, X., Sui, K., & Pei, D. (2021). Practical root cause localization for microservice systems via trace analysis. In *2021 IEEE/ACM 29th International Symposium on Quality of Service (IWQOS)*. https://doi.org/10.1109/IWQOS52092.2021.9521340
- **In-text:** (Li et al., 2021)
- **PDF:** `research-docs/papers/claude-recommendations/Practical_Root_Cause_Localization_for_Microservice_Systems_via_Trace_Analysis.pdf`
- **Version:** Published (IEEE Xplore copy of the IWQoS 2021 paper). Page numbers below are PDF pages 1-10; the proceedings page range is not printed on the PDF.
- **Cite key:** li2021tracerca

First author confirmed: Zeyan Li (Tsinghua University) (p. 1). Corresponding author: Junjie Chen, Tianjin University (p. 1 footnote).

```bibtex
@inproceedings{li2021tracerca,
  author    = {Li, Zeyan and Chen, Junjie and Jiao, Rui and Zhao, Nengwen and Wang, Zhijun and Zhang, Shuwei and Wu, Yanjun and Jiang, Long and Yan, Leiqin and Wang, Zikai and Chen, Zhekang and Zhang, Wenchi and Nie, Xiaohui and Sui, Kaixin and Pei, Dan},
  title     = {Practical Root Cause Localization for Microservice Systems via Trace Analysis},
  booktitle = {2021 IEEE/ACM 29th International Symposium on Quality of Service (IWQOS)},
  year      = {2021},
  pages     = {},
  doi       = {10.1109/IWQOS52092.2021.9521340}
}
```

## Why it matters for our paper (2–4 lines)

TraceRCA is a classic, non-LLM, unsupervised RCA method on distributed traces, often used as a baseline in later RCA papers. It encodes no expert procedure: its "knowledge" is one statistical rule (a service on many abnormal and few normal traces is suspicious). It answers only "which service", not "what mechanism". Use it in related work (classic trace-based RCA) and as a possible localization baseline on the Sock Shop / Train Ticket runs that have spans.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (plus deployment report) |
| Data source | Dataset A: Train-Ticket with injected faults; Dataset B: 22 real faults from a production ISP system (13 microservices); Online Boutique 25 faults only to check the insight (p. 4-5) |
| Scope (country, system, domain) | Microservice systems; Chinese ISP and a large commercial bank (deployment) |
| Period | Not stated |
| Sample size (N, unit) | 222 faults, 1,379,084 traces, 39,728 (2.88%) affected by faults (p. 5) |
| Main method | Per-invocation z-score anomaly detection with adaptive feature selection, then FP-growth + Jaccard Index to mine suspicious service sets, then in/out abnormal-invocation score to rank services (p. 2-5) |
| Evaluation (metric, baseline) | A@1/2/3, MAR, MFR; baselines MicroScope, TraceAnomaly, MEPFL (random forest, supervised), Random Walk, RCSF (p. 5-6) |
| Main finding (one line, with number) | Top-1 accuracy 83% over all 222 faults, 44.8% to 66.1% better than unsupervised baselines; 10.3% worse than supervised RF in top-1 (p. 7) |

## Section-by-section notes

### Abstract
- Problem: find the root-cause microservice fast when a fault occurs. Prior trace-based methods need supervision or "unrealistic assumptions" (p. 1).
- Key insight: "a microservice with more abnormal and less normal traces passing through it is more likely to be the root cause" (p. 1).
- Three stages: trace anomaly detection, suspicious microservice set mining, microservice ranking (p. 1).
- Claims top-1 accuracy beats SOTA unsupervised methods "by 44.8%" (p. 1). This is the lower end of a range (44.8% to 66.1%) given on p. 7. It is a relative improvement, not percentage points.
- Deployed in a large commercial bank (p. 1).

### I. Introduction
- Invocation-based methods look only at adjacent caller/callee pairs; the authors say this misses how faults spread (p. 1).
- Critique of trace-based prior work (p. 1):
  - MicroScope assumes a DAG; real systems (their production system, Train-Ticket) have dependency cycles.
  - TraceAnomaly uses only structure and latency, ignores other metrics.
  - Both assume a fixed anomaly propagation pattern.
  - MEPFL is supervised, needs fault injection covering all fault types, which is impractical.
- Insight comes from spectrum-based fault localization (SBFL) in program debugging and multi-dimensional root cause localization (p. 1).
- Mining service *sets* (not single services) because some faults only hit traces going through a specific combination (p. 2).
- Evaluation: 222 faults, 10 categories, "most large-scale study in the field" (p. 2). Top-1 in 83% of faults (p. 2).

### II. Basic Concepts
- Node hosts containers; microservice has instances; an invocation (span) belongs to a caller→callee "microservice pair"; all invocations of one user request form a trace (p. 2, Fig. 1).
- Example: Train-Ticket "Buy" click: UI→verification, then UI→payment, etc. (p. 2).

### III. Approach
- Insight derived "by analyzing many real faults and summarizing the manual diagnosis process" (p. 2). No details on how many faults or how.
- Claims insight holds for partly faulty services (one container) and multi-root-cause faults (p. 2).

**A. Trace anomaly detection (p. 2-4)**
- Detect abnormal invocations, then infer abnormal traces. Reason: traces have variable length, so turning them into fixed vectors is slow or inaccurate (p. 2-3).
- Features for Train-Ticket: per-invocation latency and HTTP status; per-microservice CPU, memory, network rx/tx, disk read/write (p. 3). So it needs traces plus resource metrics joined to each span.
- Normal model per feature per microservice pair: mean μf and standard deviation σf. Anomaly severity α = |vf − μf| / σf, a z-score (p. 3).
- History = (1) the last slot just before the fault and (2) the same slot one period earlier (one day). Last-slot catches spikes; last-period protects against slow drift (p. 3).
- Slot length "is always the same as that of the current analyzing fault" (p. 3). So the method must know the fault start time and duration.
- Previous known faulty windows are excluded from history (p. 3). μ and σ are updated online about once per minute (p. 3).
- Feature selection: keep a feature if αafter − αbefore > δfs · αbefore, default δfs = 10% (p. 3).
- An invocation is abnormal if α > δad on any kept feature, default δad = 1 (p. 3). Note: δad = 1 means "more than one standard deviation away", a loose threshold.
- A trace is abnormal if at least one invocation is abnormal (p. 4).

**B. Suspicious root-cause microservice set mining (p. 4)**
- Two metrics per service set: support P(X|Y) = share of abnormal traces that pass through all services in the set; confidence P(Y|X) = share of traces through the set that are abnormal (p. 4).
- Insight check: kernel density plots on 25 Online Boutique faults (not used in evaluation) and 22 production faults (dataset B, which *is* used in evaluation) (p. 4, Fig. 4).
- Search space: FP-growth keeps sets with support > δspt = 10% (p. 4).
- Score: Jaccard Index JI = P(X∩Y)/P(X∪Y), a monotone function of the harmonic mean of support and confidence (p. 4). Top k = 100 sets kept (p. 4).
- They chose JI because it combines both metrics and is "one of the best SBFL techniques" (p. 4).
- Admitted: the "buggy API only triggered from S2" case that motivates set mining was not emulated in the evaluation (p. 4).

**C. Microservice ranking (p. 4-5)**
- In-set score = |#traces with incoming abnormal invocations − #traces with outgoing abnormal invocations| on that service, counted over traces containing the set (p. 4). In Fig. 2, IS(A) = 3, IS(B) = 0 (p. 4).
- Logic: a service with both incoming and outgoing abnormal calls is probably just passing the anomaly on; only one side means it is likely the cause (p. 5).
- This infers propagation direction per fault instead of assuming "most upstream is the root" (p. 5).
- Admitted limit: fails when anomalies spread both up and downstream; "so rare in our scenarios (we mainly focus on infrastructure faults)" (p. 5).
- Final score = max over sets of (JI × in-set score) (p. 5). Multiplication chosen because scales differ (p. 5).

### IV. Experiment

**A. Study data (p. 5)**
- Train-Ticket: 41 microservices, Kubernetes on 7 physical machines (12-core 2.4 GHz, 12 GB RAM), multiple instances per service; workload generator imitates the bank's user access pattern (p. 5).
- Fault types: application bug (Istio swaps responses), CPU exhausted (stress-ng), network delay (Istio) at microservice, container, API levels; 5 strategies (p. 5, Table I).
- Random target selection; multi-root faults inject several targets at once. Each fault about 5 minutes (p. 5).
- A: 200 faults, 242,259 traces, 22,675 (9.36%) affected; 11 multi-root faults (p. 5).
- B: production system of a large ISP with over 50 million users, 13 microservices (part of the system); 22 faults in 5 categories (CPU exhaustion, memory exhaustion, host network error, container network error, database failures); 1,136,825 traces, 17,041 (1.50%) affected (p. 5).
- Datasets published at https://github.com/NetManAIOps/TraceRCA (p. 5 footnote).
- Supervised split: for each fault, 20% of traces random for training, the rest for test; same fault types in both; unsupervised methods use only the test set (p. 5).

**B. Overall RCA performance (p. 5-7)**
- Metrics: A@k (k = 1, 2, 3), MAR (mean of average rank of all root causes), MFR (mean of first root-cause rank) (p. 5).
- Baselines adapted: MicroScope run on TraceRCA's own anomaly detector "because they did not describe theirs"; MEPFL as random forest on TraceRCA's features; Random Walk weighted by TraceRCA's anomaly severity; TraceAnomaly extended from latency-only to all metrics (p. 6).
- Trace-by-trace methods (MS, TA, MEPFL) are turned into a service ranking by voting over abnormal traces (p. 6).
- Results: see Tables section. Conclusion 1: TraceRCA beats unsupervised baselines across levels and single/multi-root faults (p. 7).
- Versus supervised RF: TraceRCA is 10.3% worse in top-1 and 9.4% worse in MAR on average (p. 7).
- Coverage experiment: remove a fault type or service from RF's training data; RF drops quickly, unsupervised methods stay flat (p. 7, Fig. 5). Conclusion 2 (p. 7).

**C. Trace anomaly detection (p. 7-8)**
- TraceRCA-AD vs RF-Trace (supervised), Isolation Forest per microservice pair, TA-AD (p. 7).
- TraceRCA-AD and RF-Trace both F1 > 0.8; IF and TA-AD poor because of noisy features without selection (p. 7, Fig. 6).
- Fig. 9: RF-Trace F1 drops as fault types or services are missing from training (p. 8).
- Fig. 7 ablation: feature selection helps at low δad by cutting false positives (p. 8). Conclusion 3.
- Noise injection: flip anomaly labels with probability "noise ratio". Under 4% noise little change; above 8% TraceRCA degrades but stays above other unsupervised methods (p. 8, Fig. 10). Conclusion 4.
- Admitted limit: cannot detect *structural* trace anomalies (unexpected caller/callee pairs with normal metrics), which engineers say are rare but may signal attacks (p. 8).

**D. Parameters (p. 8)**
- δspt, k, δad, δfs varied; Conclusion 5: "insensitive to it in a large range" (p. 8). Best δad in Fig. 7 is 2, not the default 1 (p. 8).

**E. Scalability (p. 8-9)**
- Server with 12 cores, 64 GB RAM; everything in Python (p. 8).
- 100,000 traces per minute, 5-minute fault: about 60 seconds to localize (p. 8).
- Run time about linear in number of traces (Fig. 14a, p. 8-9).
- With 1/16 of traces sampled: "about 80∼90% of the best performance" (p. 9). This is the only experiment with repeats (three runs, std band) (p. 9).

### V. Deployment and learned lessons (p. 9)
- Deployed in a bank's service-oriented system with over 80 services and over 100,000 traces per minute, using default parameters (p. 9).
- Evidence of success is only operator feedback: helps "many times and saves much effort" (p. 9). No numbers.
- Lesson 1: traces are needed, not only invocations. Fig. 15a: all abnormal traces meet at ECT. Fig. 15b: SSP and NPS are two independent roots, because most traces with NPS do not include SSP (p. 9).
- Lesson 2: different services show different abnormal metrics for one fault (latency up, or flat latency but success rate down if connections are refused) so multi-metric detection is needed (p. 9).
- Lesson 3: interpretability matters, because results decide which team is responsible; TraceRCA shows abnormal traces and highlights their intersection (p. 9).

### VI. Related work (p. 9-10)
- Random walk family (CloudRanger, MS-Rank, AutoMAP, etc.), RCSF (frequent sequential patterns on call paths), supervised methods (MEPFL, Pham et al.), unsupervised trace-based (MicroScope, TraceAnomaly) (p. 9).
- SBFL: element covered by more failed and fewer passed tests is suspicious. Difference: SBFL has user-defined tests and needs no anomaly detection, and mines single elements, not sets (p. 9-10).

### VII. Conclusion (p. 10)
- Restates the three stages and "the largest experimental studies in the field" (p. 10). No separate future work section; future work is scattered: better anomaly detection, structural anomalies (p. 8).

### VIII. Acknowledgement and references (p. 10)
- Chinese national funding. No appendix.

## Tables and figures explained

All figures and tables below were viewed as page images (pages 3, 4, 6, 7, 8, 9). Values read from plots are approximate.

- **Fig. 2 (p. 3):** Toy example with five traces. {SA, SB} has support 1, confidence 1, JI 1. {SA} and {SB} have JI 3/4. In-set: SA In 0, Out 3, Diff 3; SB In 3, Out 3, Diff 0. So SA ranks first. Shows the whole pipeline clearly.
- **Fig. 3 (p. 3):** Flow of the invocation detector: last period + last slot → mean and std → anomaly severity of after-fault invocations → select features → detect abnormal invocations.
- **Fig. 4 (p. 4):** Density of (support, confidence). Online Boutique: root-cause sets sit near (1, 1). Production B: root-cause sets sit near support 1 but confidence only about 0.5, not the top-right corner. So the text claim "concentrated on the right-top corner" (p. 4) fits (a) but only partly fits (b). Also B is the same data later used for evaluation.
- **Table I (p. 6):** 58 application bug, 59 CPU exhausted, 59 + 10 + 14 network delay (microservice, container, API). Sum 200. Container and API levels exist only for network delay, so "three levels" are really three levels of one fault type.
- **Table II (p. 6), main result.**
  - A (Train-Ticket, 200 faults): TraceRCA A@1 0.82, A@3 0.95, MAR 1.54. MicroScope 0.55, TraceAnomaly 0.45, RW 0.51, RCSF 0.50. MEPFL (RF) 0.92, MAR 1.40.
  - Meaning: TraceRCA puts the right service first in about 4 of 5 faults and in the top 3 in 19 of 20. Unsupervised baselines are right about half the time. Supervised RF is better by 10 points of A@1, but see leakage below.
  - B (22 faults): TraceRCA 0.88 A@1, A@2 = 1. RW 0.82, MS 0.82, RF 0.94. With 22 faults, one fault = 4.5 points, so 0.88 vs 0.82 is about one or two faults. The large relative numbers (87.23% over RCSF) come from RCSF's 0.47 A@1 while its A@2 is 1.
  - The "⇑" columns are relative improvement rates, which look big when the baseline is small. Example: 81.22% over TraceAnomaly on A is 0.82 vs 0.45.
  - The overall "83%" A@1 and MAR 1.50 are the fault-weighted means of A and B ((200×0.82 + 22×0.88)/222 ≈ 0.826; my own calculation).
- **Table III (p. 6), by level on A.**
  - Microservice (176 faults): TraceRCA 0.83, RF 0.94.
  - Container (10 faults): TraceRCA A@1 0.80 but A@3 still 0.80 and MAR 3.80. So for 2 of 10 faults the root cause is ranked far down. RF MAR 1.40 and RCSF MAR 3.60 are both better than TraceRCA on MAR. The ⇑MAR cell for TraceRCA shows "0%" where a dash is expected (typo).
  - API (14 faults): TraceRCA 0.83 flat across A@1-3. MicroScope A@3 0.92 beats TraceRCA. Random Walk A@2 0.75 but A@3 0.64, which is impossible for top-k accuracy (A@3 must be ≥ A@2). Many API values are multiples of 1/12 (0.83, 0.58, 0.42), not 1/14, while TraceAnomaly's are multiples of 1/14 (0.21, 0.36, 0.50). So the API denominator is unclear.
- **Table IV (p. 6), 11 multi-root faults.** TraceRCA A@1 0.45, A@2 0.82, A@3 0.95. TraceAnomaly has higher A@1 (0.50) and better MFR (1.00 vs 1.09). RF ties A@1 and beats A@2 (0.95). 0.95 is not a multiple of 1/11, so A@k for multi-root faults must use some partial credit that is not defined. Conclusion 1 says TraceRCA "significantly outperforms" here; on 11 faults and with TA ahead in A@1, that is too strong.
- **Fig. 5 (p. 6):** TraceRCA flat at about 0.82 A@1. RF starts near 0.92 and falls to about 0.5 with 2 fault types missed, and to near 0 with about 30 services missed. Other unsupervised methods flat near 0.5. Point: supervised methods need coverage.
- **Fig. 6 (p. 7):** Approximate: TraceRCA-AD precision ~0.88, recall ~0.82, F1 ~0.82. RF-Trace ~0.97 on all three. IF precision ~0.08, recall ~0.70, F1 ~0.15. TA-AD precision ~0.43, recall ~0.66, F1 ~0.49. IF flags many normal traces as abnormal.
- **Fig. 7 (p. 7):** F1 vs δad. With selection: ~0.82 at δad 1 and 2. Without selection: ~0.62 at 1, ~0.78 at 2. Both ~0.65 at 3 and ~0.27 at 4-5. So feature selection matters only at loose thresholds; at the best threshold (2) the gain is small.
- **Fig. 8 (p. 7):** F1 between 0.81 and 0.83 for δfs from 0.01 to about 3, then a drop near 5-10. The y-axis range is tiny (0.81-0.83), so this plot shows a flat line.
- **Fig. 9 (p. 8):** RF-Trace F1 ~0.88 → ~0.67 → ~0.30 with 0, 1, 2 missed fault types; to near 0 with many missed services. TraceRCA-AD flat ~0.82; TA-AD ~0.49; IF ~0.13.
- **Fig. 10 (p. 8):** Top-1 vs noise ratio. TraceRCA ~0.75 at low noise, ~0.6 at 0.2, ~0.35 at 0.3, ~0.25 at 0.6. Others fall to near 0 by ~0.2-0.3. RF flat ~0.9 because it does not use the detector. MAR rises for all. So TraceRCA is more robust but still strongly tied to detector quality.
- **Fig. 11 (p. 8):** On A, top-1 goes from ~0.82 at δspt 0.1 to ~0.55 at 0.9; MAR from ~1.5 to ~3. On B, top-1 flat ~0.88; MAR jumps briefly at 0.6. So "insensitive" holds on B but on A there is a clear drop at high δspt.
- **Fig. 12 (p. 8):** k = 1 gives very low top-1 on both datasets; from about k = 5 upward top-1 is flat (~0.8 on A, ~0.88 on B). Default k = 100 is far in the flat zone.
- **Fig. 13 (p. 8), log scale, traces per second per core, approximate:** (a) TraceRCA-AD ~8,000, RF-Trace ~800, IF ~600, TA-AD ~1,600. (b) TraceRCA ~4×10^4, MicroScope ~10^5 (fastest), RF ~5,000, RW ~10^4, RCSF ~1,500, TA ~2×10^4.
- **Fig. 14 (p. 9):** (a) relative run time falls from ~1 at full data to ~0.15 at 1/16 sampling, about linear. (b) A@1 drops by about 0.18 at 1/16 sampling, A@3 by about 0.1; 3 repeats.
- **Fig. 15 (p. 9):** Real bank faults. (a) PLS→ECT 54/54 abnormal, PLS→SC 54/80, PLS→SD 54/159, SB→SD 1/219: all abnormal traces cross ECT. (b) every edge into SSP and NPS fully abnormal (e.g., NPS→SSP 600/600, D→NPS 1267/1267); TraceRCA finds two independent roots. These are two examples, not an evaluation.

## Key findings to cite (with page numbers)

- Top-1 accuracy 83% and MAR 1.50 over 222 faults (p. 7).
- 44.8% to 66.1% relative improvement in top-1 and 17.2% to 78.7% in MAR over unsupervised baselines (p. 7).
- 10.3% lower top-1 and 9.4% worse MAR than supervised random forest (MEPFL) (p. 7).
- On Train-Ticket A: A@1 0.82, A@3 0.95, MAR 1.54; MicroScope 0.55, TraceAnomaly 0.45 (p. 6, Table II).
- Anomaly detection F1 above 0.8, close to supervised RF-Trace (p. 7, Fig. 6).
- Little change under 4% detector noise; degrades above 8% (p. 8).
- About 60 s to localize a 5-minute fault at 100,000 traces/min (p. 8).
- With 1/16 of traces, about 80-90% of best performance (p. 9).
- Deployed at a bank with over 80 services and over 100,000 traces per minute (p. 9).

## Quotable sentences

> "a microservice with more abnormal and less normal traces passing through it is more likely to be the root cause." (p. 1)

> "the propagation of anomaly can be either upwards (e.g., upstream services receive wrong parameters from a downstream service) or downwards (e.g., downstream services wait too long for an upstream service)." (p. 5)

> "supervised approaches heavily rely on high coverage of fault types and microservices in training data." (p. 7)

> "TraceRCA is not able to detect structurally abnormal traces" (p. 8)

> "the interpretability of a root cause localization approach is important for operators to accept its results and take action." (p. 9)

## Methodology weaknesses and things glossed over

- **Fault window is given to the method.** The after-fault window and the slot length come from the known fault duration (p. 3), and known past faults are removed from history (p. 3). In real use, the start and length of a fault are not known. This is label information the method uses at test time.
- **Supervised baseline leakage.** RF is trained on 20% of the traces *of the same fault* it is tested on (p. 5). That inflates RF, which makes "TraceRCA is only 10% worse than supervised" look weaker for TraceRCA than it is. It also makes Fig. 5 / Fig. 9 the only fair supervised comparison.
- **Baselines rebuilt by the authors.** MicroScope runs on TraceRCA's detector; MEPFL uses TraceRCA's features; RW uses TraceRCA's anomaly severity; TraceAnomaly is extended to all metrics (p. 6). Baseline quality depends on these reimplementations. No sign that original authors' code was used.
- **No held-out tuning.** Insight is checked on Online Boutique (held out) but also on B, which is in the evaluation (p. 4). Parameter studies are on the evaluation data (p. 8). Default δad = 1 differs from the best (2) seen in Fig. 7 (p. 8), which at least shows no tuning to the best value.
- **Small subsets drive big percentages.** Container level has 10 faults, API 14, multi-root 11, B 22 (p. 5-6). A 300% "improvement" at container level is 8/10 vs 2/10. No confidence intervals or significance tests. No repeated runs except trace sampling (3 repeats, p. 9).
- **Table errors.** RW API A@3 (0.64) lower than A@2 (0.75); unclear API denominator; multi-root A@3 0.95 not a multiple of 1/11; "0%" in TraceRCA's own ⇑MAR cell (p. 6). A@k for multi-root faults is not defined.
- **Narrow fault set.** Train-Ticket has only three fault types, all injected by Istio or stress-ng, and container/API levels only for network delay (p. 6, Table I). The service-set motivating case was not tested (p. 4). Authors say they mainly target infrastructure faults (p. 5).
- **Fault type not reported.** Output is a ranked list of services. It never says *what* went wrong (CPU, network, bug).
- **Deployment evidence is anecdotal.** "Many times and saves much effort" with no counts, accuracy or time saved (p. 9). The deployed system is service-oriented, not microservices (p. 9). Dataset B is from an ISP; the deployment is a bank (p. 5, 9).
- **"Most large-scale study" claim** (p. 2) is by fault count at the time; it is not checked against other work in the paper.
- **Anomaly threshold is a z-score with mean/std**, which assumes roughly stable, unimodal data per pair; heavy-tailed latency is not discussed.

## Open questions the paper leaves

- How well does it work without knowing the fault start and duration? Our runs have ground-truth windows too, so we could test both with and without the window.
- Does the "many abnormal, few normal traces" rule hold for faults that do not show in span metrics (lock contention, fd exhaustion, kernel scheduling noise)? Our kernel-trace problems could answer this: TraceRCA would localize, but cannot tell the mechanism.
- How does it handle faults whose cause is outside any service (host noisy neighbor, node-level issue)? Our noisy-neighbor and cgroup families test this.
- Is the structural anomaly gap important in practice? Not our focus.
- What about multi-root and API-level faults at larger N? Our catalog has more problem types but mostly single-root.

## How we can use it

- **Related-work sentence (draft):** Classic trace-based RCA methods such as TraceRCA (Li et al., 2021) rank the suspicious microservice by mining service sets that abnormal traces share, using span latency, status and resource metrics. They need distributed traces and only name a service; they do not explain the mechanism of the fault, which is what our blueprints and kernel-trace tools target.
- **Method to borrow:**
  - The A@k / MAR / MFR metric set for any localization part of our evaluation.
  - The "remove a fault type from training" coverage test (Fig. 5) is close to our held-out test; it is a ready argument for why we report a held-out split.
  - The detector-noise robustness test (flip labels with a probability, Fig. 10) could be copied to test how our agent degrades when a tool's verdict is wrong.
  - Their interpretability lesson (show abnormal traces and their intersection, p. 9) supports our evidence sections in blueprints.
- **Compare with our results:**
  - **Could it run on our data as a baseline?** Partly. Inputs needed: per-span trace data with trace ID and caller→callee (service pair), per-span latency and status, per-service CPU/memory/net/disk metrics, a normal history window before the fault (last slot, ideally a day earlier), and the fault window.
    - Sock Shop: spans come only from the instrumented services (front-end and catalogue via OTel, plus the Java agents) in `otlp-out/spans.jsonl`; coverage of the full call graph is partial, so service sets would be incomplete. Metrics exist (Prometheus). No "same slot one day earlier" history in short runs; would need to use only the last slot (the normal/baseline runs).
    - Train Ticket: depends on whether our collection has full span coverage for the Java services (to check in the run catalog).
    - Controlled small programs and the industry line-card traces: no distributed traces, so TraceRCA cannot run.
    - Its output is only a service rank, so it can only be compared on the "which service" part, not on root-cause type or mechanism.
  - **Public code:** the paper links https://github.com/NetManAIOps/TraceRCA and says the datasets were published there (p. 5). Whether the method code is in the same repo and runs is not stated in the paper (to verify).
- **Weakness or reviewer comment of ours it helps fix:**
  - A reviewer may ask "why not compare with a classic trace RCA baseline?" TraceRCA is a natural one for the span-equipped runs; we should either run it on that subset or explain that it answers a different question (service, not mechanism) and needs inputs we do not have for kernel-only problems.
  - Threat it raises against us: TraceRCA shows that a cheap statistical rule reaches ~80% top-1 service localization on injected faults. If our agent's gain is only in localization, a reviewer will ask if an LLM is needed. Our answer must be the mechanism-level diagnosis and kernel-only faults.
  - Threat: TraceRCA uses the fault window at test time; we should state clearly whether our agent gets the fault window and how.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: direct link. It joins span data with per-service resource metrics, the two non-kernel modalities in our dataset.
- Kernel tracing: no direct use. The SBFL-style idea (an entity on many abnormal and few normal paths is suspicious) could be tried on kernel-level entities (threads, syscalls, CPUs) in our traces, but the paper does not do this.
- Agentic RCA: no direct link. It is a fixed pipeline with no expert procedure; useful as the classic contrast to our blueprint approach.

## To verify

- Page range in the IWQoS 2021 proceedings (not printed on the PDF).
- Whether https://github.com/NetManAIOps/TraceRCA contains runnable method code, not only datasets.
- Whether our Train Ticket runs have full span coverage (needed to run TraceRCA as a baseline).
- My readings of plot values (Figs. 5-14) are approximate, from log or small-range axes.

## Terms

- Root-cause microservice localization: finding which service in a microservice system caused a fault.
- Span (invocation): one call from a caller service to a callee service inside a request, with its own timing and status.
- Trace: all spans that serve one user request, linked by a shared trace ID.
- Microservice pair: the caller→callee combination that a span belongs to.
- Anomaly severity (z-score): how many standard deviations a value is from its historical mean.
- Spectrum-based fault localization (SBFL): a debugging idea that ranks code parts by how often they appear in failing versus passing tests.
- Support P(X|Y): share of abnormal traces that pass through a given set of services.
- Confidence P(Y|X): share of traces through a given set of services that are abnormal.
- Jaccard Index: overlap of two sets divided by their union; here, overlap between "traces through the set" and "abnormal traces".
- FP-growth: a fast algorithm that finds item sets appearing often in a dataset without listing all candidates.
- Top-k accuracy (A@k): share of faults where the true root cause is in the first k results.
- MAR (mean average rank): average position of the true root causes in the ranked list; lower is better.
- MFR (mean first rank): average position of the first true root cause in the list; lower is better.
- Random walk RCA: methods that walk over a service graph and rank services by how often the walk visits them.
- Isolation Forest: an unsupervised anomaly detector that flags points that are easy to separate from the rest.
- Structural trace anomaly: a trace with an unexpected call path, even if timing and status look normal.
- Trace sampling: keeping only a fraction of traces to reduce load.
