# Eadro: end-to-end anomaly detection + root cause localization on logs, KPIs and traces

## Citation

- **APA:** Lee, C., Yang, T., Chen, Z., Su, Y., & Lyu, M. R. (2023). Eadro: An end-to-end troubleshooting framework for microservices on multi-source data. *arXiv preprint arXiv:2302.05092v1* [cs.SE]. (To verify: published venue and pages; see "To verify".)
- **In-text:** (Lee et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_Eadro-An-End-to-End-Troubleshooting-Framework-for-Microservices-on-Mul.pdf`
- **Version:** preprint. The PDF is arXiv 2302.05092v1, dated 10 Feb 2023 (p. 1 side stamp). The printed paper does not name a venue. Page numbers may differ from any published proceedings version.
- **Cite key:** lee2023eadro

```bibtex
@misc{lee2023eadro,
  author  = {Cheryl Lee and Tianyi Yang and Zhuangbin Chen and Yuxin Su and Michael R. Lyu},
  title   = {Eadro: An End-to-End Troubleshooting Framework for Microservices on Multi-source Data},
  year    = {2023},
  eprint  = {2302.05092},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {arXiv v1. Published venue to verify}
}
```

## Why it matters for our paper (2-4 lines)

Eadro is a classic (non-LLM) supervised deep-learning RCA method that uses three modalities: logs, metrics (KPIs) and distributed traces. It is a standard multi-source baseline and one of the most cited "multi-modal RCA" papers. It uses Train Ticket, which we also use. It gives no kernel-trace input, no encoded expert knowledge, and only says *which service*, not *why*. Use it in related work (multi-modal learned RCA), as a candidate baseline for service localization, and as a contrast for our "mechanism-level" diagnosis.

## At a glance

| Item | Detail |
| --- | --- |
| Type | method (supervised deep learning) |
| Data source | Own testbed: Train Ticket (TT) and DeathStarBench SocialNetwork (SN) in Docker; Jaeger traces, cAdvisor+Prometheus KPIs (7 per service, per second), EFK logs (p. 7) |
| Scope (country, system, domain) | Microservice benchmarks, lab setting |
| Period | Not stated as dates. Normal data: 7 h (TT), 1.2 h (SN) (p. 7) |
| Sample size (N, unit) | 162 fault injections (TT), 72 (SN); 48,296 and 126,384 traces (p. 7). Number of windows not given |
| Main method | Per-modality encoders (Hawkes process on log event counts; dilated causal conv + self-attention on KPIs and on latency), gated fusion, GAT over call graph, joint detector + localizer trained with one loss (pp. 4-7) |
| Evaluation (metric, baseline) | Detection: F1/Rec/Pre vs TraceAnomaly, MultimodalTrace + 4 derived multi-source methods. Localization: HR@1/3/5, NDCG@3/5 vs TBAC, NetMedic, MonitorRank, CloudRanger, DyCause + 4 derived (pp. 7-9) |
| Main finding (one line, with number) | HR@1 = 0.990 (TT) and 0.974 (SN) vs best single-source baseline DyCause 0.231 / 0.273 (Table III, p. 9) |

## Section-by-section notes

### Abstract (p. 1)

- Two claimed gaps: (1) existing RCA uses traces only, but traces cannot show all anomalies; (2) detection and localization are treated as separate steps, and bad detection hurts localization (p. 1).
- Eadro claims to be "the first end-to-end framework" that joins detection and localization on multi-source data (p. 1).
- Code and data are released (p. 1).

### I. Introduction (pp. 1-2)

- Fig. 1 (p. 1, viewed as image): a call chain frontend → preserve → security → order. A fault in "order" makes latency on the whole chain huge (20916.3 ms at frontend, 19119.7 ms preserve→security, 3009.6 ms to order), while off-chain calls stay at 2.7 ms and 3.1 ms. Message: a fault propagates up the chain, so the slowest-looking service is not the culprit.
- Example of why traces miss faults: a CPU exhaustion fault raises CPU usage and log warnings but may not raise latency (p. 1).
- Root cause localization papers "usually apply oversimplified anomaly detectors (e.g., N-sigma)" which feed noisy labels to the localizer (p. 2).
- Three components: modal-wise learning; dependency-aware status learning (fusion + GAT); joint detection and localization (p. 2).
- Headline gains: detection F1 up 53.82%-92.68% vs baselines and 11.47% on average vs derived multi-source methods; HR@1 up 290%-5068% vs five baselines and 43.06% on average vs derived methods (p. 2). These are relative increases, not percentage points (see Tables section).
- Code: https://github.com/BEbillionaireUSD/Eadro (footnote, p. 2).

### II. Problem Statement (pp. 2-3)

- Terms: trace, invocation, invocation latency; log message vs log event (template after removing variables); KPIs sampled uniformly (p. 2-3).
- Formulation: M services. In a T-length observation window (one window = one sample), input is per-service logs, a k-variate KPI series and trace records. Output: y ∈ {0,1} (anomaly or not) and P = [p1..pM], the probability that each service is the culprit (p. 3).
- Important: the output is a *service*, not a fault type or mechanism. One culprit per window is assumed (one-hot ci,s in Eq. 5, p. 6).

### III. Motivation (pp. 3-4)

**A. Can other sources besides traces help?** (p. 3, Figs. 2-4 viewed as images)
- Fig. 2: latency of calls to "travel" in TT. During Network Jam and Packet Loss there are high-latency points (stars, up to about 2.5 s). During CPU Exhaustion latency stays flat near zero.
- Fig. 3: count of log event "Route id: <*>" of service "route". About 1500-2000 normally and under CPU exhaustion; drops to a low level under Network Jam and Packet Loss because fewer calls reach "route".
- Fig. 4: "total CPU usage" of "payment" jumps to noisy 25-100% only under CPU Exhaustion; flat under the network faults.
- These are single hand-picked examples, one service each. They show complementarity but are not a systematic study.
- Logs and KPIs are local per service, so traces are still needed for the dependency picture (pp. 3-4).

**B. Can current anomaly detectors give accurate results?** (p. 4, Table I viewed as image)
- Three detectors used in RCA papers: N-sigma on max latency, feature engineering + OC-SVM (FE+ML), and SPOT (extreme value theory) (p. 4).
- Table I: FOR = 0.632 / 0.830 / 0.638; "FDR" = 0.418 / 0.095 / 0; inference time 0.207 / 1.361 / 549.169 (p. 4).
- They blame a "closed-world assumption" (unseen normal patterns flagged as abnormal) and latency-only input (p. 4).
- Only TT data is implied here ("our data", examples from TrainTicket, p. 3). Data set for Table I is not stated clearly.

### IV. Methodology (pp. 4-7, Fig. 5 viewed as image)

**A. Modal-wise learning**
- Logs (pp. 4-5): ignore log semantics on purpose (quality depends on developers, NLP is costly). Parse with Drain, record event timestamps in the window, fit a Hawkes process (self-exciting point process) per event type with an exponential kernel using the Tick library. Output: intensity vector Λ of length L (number of event types), then an FC layer. Eq. 1 (p. 5).
- KPIs (p. 5): k-variate series of length T → one 1D dilated causal convolution layer → self-attention (Eq. 2).
- Traces (p. 5): only *latency* is used. Average latency per callee per time slot → T-length univariate series per service → DCC + self-attention. Empty slots padded with zeros. Operation names, status codes and span structure are not used as features.

**B. Dependency-aware status learning** (pp. 5-6)
- Dependency graph from historical traces: nodes = services, edge if one invoked the other at least once (p. 6). This graph is static, built from history.
- Fusion: concatenate the three vectors, FC down to 2E, then a Gated Linear Unit (GLU). The paper also claims GLU has "extraordinary resilience to catastrophic forgetting" (p. 6), with no evidence in this paper.
- GAT (Eq. 3) over the graph, then global attention pooling to one system-level vector HF (p. 6).

**C. Joint detection and localization** (pp. 6-7)
- Detector: FC layers + binary cross-entropy (Eq. 4). Localizer: FC layers + cross-entropy over services (Eq. 5). Windows predicted normal are masked before the localizer (p. 6).
- Total loss L = β·L1 + (1-β)·L2 (p. 7). The value of β is not reported.
- Fig. 6 (p. 6, viewed as image) is a mock dashboard: tx/rx bytes, CPU, latency bars, dependency graph and a ranked list (order 0.972, preserve 0.087, security 0.011, frontend 0.010). It is a demo picture, not a result. Note the "probabilities" do not sum to 1, so it is illustrative only.

### V. Evaluation (pp. 7-10)

RQ1 detection, RQ2 localization, RQ3 contribution of each data source (p. 7).

**A. Data collection** (p. 7)
- TT: 41 services (27 business). SN: 21 services (14 business), Thrift RPC.
- Tools: Jaeger traces; cAdvisor + Prometheus KPIs per second stored in InfluxDB: CPU system, CPU total, CPU user, memory usage, working set memory, rx bytes, tx bytes; EFK stack for logs.
- Faults via Chaosblade, three types only: CPU exhaustion (CPU hog), network jam (packet delay), packet loss (p. 7).
- Load: 0.2-0.5 req/s for TT and 2-3 req/s for SN, uniform rate (p. 7). This is very light load.
- Normal data: 7 h (TT), 1.2 h (SN). Fault duration 10 min with 2-min gap (TT); 2 min with 30-s gap (SN). "Each fault is injected into one microservice once." 162 (TT) and 72 (SN) injections (p. 7).
- Split: 60% train, 40% test, "produced in different periods", with "similar distributions in abnormal/normal ratios and root causes" (p. 7).
- Claim: first triple-source fault-injected microservice data set (p. 7).

**B. Baselines** (pp. 7-8)
- Detection: TraceAnomaly (VAE), MultimodalTrace (multi-modal LSTM on traces).
- Localization: TBAC, NetMedic, MonitorRank, CloudRanger, DyCause, all trace-based, statistical or heuristic (Pearson correlation, random walk). Re-implemented from papers or from DyCause's released code (p. 7).
- Derived multi-source: MS-RF-AD/MS-SVM-AD, MS-RF-RCL/MS-SVM-RCL, MS-LSTM, MS-DCC. The last two reuse Eadro's joint detection/localization head (p. 8). So they are ablations of Eadro's encoders more than independent methods.
- Authors admit comparing with single-source baselines "seems a bit unfair" (p. 7).

**C. Implementation** (p. 8)
- One GTX 1080, Python 3.7. FC hidden 64, DCC 64 filters, kernel 3, GAT hidden and fusion 128, 4 heads, one layer per modality, batch norm, Adam lr 0.001, batch 256, 50 epochs.
- Not reported: window length T, slot size, β, Hawkes β, Drain settings, random seeds, number of runs.

**D. Metrics** (p. 8)
- Detection: Rec, Pre, F1. Localization: HR@k (culprit in top k) and NDCG@k for k = 1, 3, 5. NDCG@1 dropped as equal to HR@1.
- The NDCG formula sums predicted probabilities pj / log2(j+1) over all M services (p. 8). This is not the standard NDCG (which uses the relevance of the true item). As written it rewards confident outputs, not correct rank. Probably a writing error, but it makes NDCG numbers hard to interpret.

**E. RQ1 detection** (p. 8, Table II viewed as image)
- Labels: a window is abnormal if a fault was injected during it (p. 8).
- Eadro F1 0.989 (TT) / 0.986 (SN). Best derived MS-LSTM 0.967 / 0.948. Best trace-only MultimodalTrace 0.608 / 0.676.
- Claimed improvement: F1 +53.82%-92.68% vs baselines, +3.13%-25.32% vs derived methods (p. 8). Note p. 2 says "11.47% on average" vs derived methods.

**F. RQ2 localization** (pp. 8-9, Table III viewed as image)
- Baselines get the *ground-truth* anomaly labels; Eadro, MS-LSTM, MS-DCC use their own detector (p. 8). This helps baselines, so it is not the source of the gap.
- Eadro HR@1 0.990 / 0.974. Best trace baseline DyCause 0.231 / 0.273. Best derived MS-DCC 0.767 / 0.789.
- The gap to derived methods is mostly at HR@1; at HR@5 derived methods are already 0.94-0.985 (p. 9). Authors say GAT lets Eadro pick the origin of propagation, while dependency-agnostic models only find the "scope" (p. 9).
- TT is harder for trace methods because TT is slow and traces are sparse in a window (p. 9).
- Summary: HR@1 +290%-5068% vs baselines, +26.93%-66.16% vs derived (p. 9).

**G. RQ3 ablation** (pp. 9-10, Table IV and Fig. 7 viewed as images)
- Variants: w/o L (logs), w/o M (KPIs), w/o T (trace latency), w/o G (GAT replaced by FC).
- HR@1 TT: full 0.990, w/o L 0.926, w/o M 0.776, w/o T 0.785, w/o G 0.803. SN: 0.974, 0.902, 0.684, 0.627, 0.791 (p. 9).
- Logs help least; blamed on no semantics and low logging frequency in young benchmarks (p. 10).
- w/o G: HR@1 drops 23.21%, HR@5 barely moves (p. 10).
- Fig. 7: t-SNE of abnormal test windows in SN, colored by culprit service. Full Eadro gives tight, separate clusters. w/o L is mixed in some clusters. w/o M gives large overlapping blobs (e.g., several services merged at right and top). Consistent with Table IV, but t-SNE pictures are qualitative.
- Conclusion says "traces contribute the most" (p. 10). On TT this is not what Table IV shows: w/o M (0.776) is lower than w/o T (0.785), so KPIs matter slightly more there by HR@1. On SN traces matter most.

### VI. Discussion (pp. 9-11)

**A. Limitations** (pp. 9-11)
- Cannot handle program-logic bugs or "silent issues" that leave no pattern in the observed data (p. 10).
- Needs all three data sources for best results; missing modalities are allowed by design but hurt (pp. 10-11).
- Supervised: needs a lot of labeled data. Suggested fix: unsupervised pseudo-labels plus engineer review (p. 11). Not tested.

**B. Threats to validity** (p. 11)
- Internal: baselines re-implemented; only DyCause and TraceAnomaly had released code (p. 11).
- External: two simulated data sets; argue the benchmarks and faults are standard and that the method is "request- and fault-agnostic" (p. 11). That last claim is not tested, since only three fault types were used.

### VII. Related Work (p. 11)
- Log and KPI anomaly detection for classic distributed systems; trace-based detection (TraceAnomaly, MultimodalTrace) for microservices.
- Trace-based RCA with classic ML (Zhou et al. decision tree; MicroHECL correlation). Seer (CNN+LSTM) and Sage (causal Bayesian networks) cited as deep learning for performance debugging.
- They say "deep learning has not been applied to root cause localization as far as we know" (p. 11), yet cite DeepTraLog (trace + log) in the intro as ref [5] (p. 1, p. 12) and Seer/Sage. The novelty claim is narrow.
- They describe ref [6] as "a crowd-sourcing solution to resolve user-space diagnosis for microservice kernel failures" (p. 11), but [6] in the reference list is MicroCause-style causality inference (Meng et al., IWQoS 2020), and [7] is the exact same paper (p. 12). Citation error.

### VIII. Conclusion (p. 11)
- F1 0.988 and HR@1 0.982 "on average" (averaged over TT and SN). Code and data released.

## Tables and figures explained

- **Table I (p. 4), common detectors.** FOR 0.63-0.83 means that of all windows the detector calls normal, 63-83% are actually faulty. That is very high: the localizer would never see most faults. SPOT has "FDR" 0 but takes 549 units per inference vs 0.2 for N-sigma, about 2,650x slower. Two problems: (1) their "FDR" formula FP/(FP+TN) is actually the false positive rate, not the false discovery rate; (2) the row says "#Infer/ms" but the text says the unit is microseconds (p. 4). So units are unclear.
- **Table II (p. 8), detection.** All multi-source methods beat trace-only ones by a lot (F1 0.77-0.99 vs 0.49-0.68). Eadro vs MS-LSTM/MS-DCC is small: +0.022-0.038 F1. That gap is within what one could get from tuning or a different seed, and there are no error bars. The honest reading: adding KPIs and logs is what matters for detection; Eadro's architecture adds little here.
- **Table III (p. 9), localization.** The big story is HR@1. Eadro ~0.98 vs derived ~0.54-0.79 vs trace baselines 0.001-0.27. Example of what the relative claims mean: "290%-5068%" fits Eadro's mean HR@1 (0.982) divided by the mean over TT and SN of DyCause (0.252, gives about +290%) and TBAC (0.019, gives about +5068%). So these are ratios of two-dataset averages, and the 5068% comes from a baseline that is near zero. I could not reproduce "26.93%-66.16%" vs derived methods exactly from the table (I get about +26% for MS-DCC and about +70% for MS-SVM-RCL with the same averaging). Also the text says HR@5 average is 0.990, while the table gives (0.993+0.991)/2 = 0.992 (p. 8). Small inconsistency.
- **Table IV (p. 9), ablation.** Removing KPIs or trace latency drops HR@1 by about 0.2-0.35 absolute. Removing logs costs 0.06-0.07. Removing GAT costs about 0.18-0.19 HR@1 but only 0.01-0.03 HR@5. So the graph helps choose between the culprit and its callers, not to find the area. Note: w/o T only removes the latency encoder; the dependency graph is still built from traces, so trace information is not fully removed.
- **Figs. 2-4 (p. 3).** One example service per fault. They show that each fault type shows up mainly in one modality: network faults in latency and log counts, CPU hog in CPU usage. This is the "fault → modality" idea, but shown by anecdote.
- **Fig. 5 (p. 5).** Architecture diagram. Matches text.
- **Fig. 6 (p. 6).** Dashboard mock-up. Not a result.
- **Fig. 7 (p. 10).** t-SNE of SN abnormal windows. Full model gives clean per-service clusters; w/o KPIs gives overlap. Qualitative support only.

## Key findings to cite (with page numbers)

- Trace latency did not change under a CPU exhaustion fault on "travel", but did under network jam and packet loss (Fig. 2, p. 3).
- RCA-oriented detectors (N-sigma, FE+ML, SPOT) had false omission rates of 0.632-0.830 on their TT data (Table I, p. 4).
- Eadro detection F1 0.989 (TT) and 0.986 (SN) (Table II, p. 8).
- Eadro HR@1 0.990 (TT) and 0.974 (SN); best trace-only baseline DyCause 0.231 and 0.273 (Table III, p. 9).
- Removing KPIs cuts HR@1 to 0.776 (TT) and 0.684 (SN); removing trace latency to 0.785 and 0.627; removing logs to 0.926 and 0.902 (Table IV, p. 9).
- Replacing GAT with an FC layer lowers HR@1 by 23.21% (p. 10).
- Only three fault types (CPU exhaustion, network delay, packet loss) were injected, at 0.2-0.5 req/s (TT) and 2-3 req/s (SN) (p. 7).

## Quotable sentences

> "traces are insufficient to reveal all potential faults despite their wide usage." (p. 3)

> "latency is sensitive to network-related issues but cannot adequately reflect resource exhaustion-related anomalies." (p. 3)

> "it is only applicable to troubleshooting anomalies manifested in the involved data, so logical bugs out of our scope and silent issues that do not incur abnormal patterns in observed data can not be detected or located." (p. 10)

> "the supervised nature of Eadro requires a large amount of labeled training data, which may be time-consuming in the real world." (p. 11)

## Methodology weaknesses and things glossed over

- **Very small fault space.** Three fault types, each strongly visible in one modality (CPU in KPIs, delay/loss in latency). Near-perfect scores (0.97-0.99) are what one would expect when each fault has a loud, unique signal. Says little about subtle faults (lock contention, scheduling, I/O, memory pressure).
- **Train/test leakage risk.** "Each fault is injected into one microservice once" (p. 7), yet train and test "share similar distributions in ... root causes". Windows from the same injection period (or the same service + fault pair) could end up in both sets, or the split is by time within injection. The window length T is not given, so we cannot tell how many windows each 10-min injection yields. The model may learn "which service is under load" per run, not general diagnosis.
- **Supervised vs unsupervised comparison.** Eadro is trained on labeled culprit services from the same system. The trace baselines are unsupervised/statistical. Most of the gap may be "supervision on in-distribution labels", not the architecture. Authors half admit this (p. 7).
- **Re-implemented baselines.** Most baselines had no code (p. 11). Very low numbers (TBAC HR@1 0.001 on SN) suggest possible weak re-implementation.
- **No variance.** No seeds, repeats or confidence intervals. Differences of 0.02 F1 between Eadro and MS-LSTM/MS-DCC are not shown to be real.
- **Missing hyperparameters.** T, slot size, β (loss weight), Hawkes kernel β not reported (pp. 5, 7, 8).
- **Metric definitions.** "FDR" is really FPR (p. 4); NDCG formula is non-standard (p. 8); unit of inference time is inconsistent (p. 4).
- **Output is a service, not a cause.** It names the culprit service but not the fault type or mechanism. One culprit per window is assumed.
- **Static dependency graph** from historical traces; no handling of changing topology.
- **Very light load** (0.2-0.5 req/s on TT). Real contention effects barely appear at this load.
- **Overstated claims.** "First" multi-source end-to-end framework, "request- and fault-agnostic" (p. 11), and "traces contribute the most" (p. 10) are not fully backed by the data (see Table IV note).
- **Citation errors.** [6] and [7] are the same paper; [6] is described wrongly in related work (pp. 11-12).
- **No cost or runtime numbers for Eadro itself.** They criticize SPOT's inference time (p. 4) but never report Eadro's training or inference time.

## Open questions the paper leaves

- Does accuracy hold for faults whose signal is not in container KPIs or latency (e.g., lock contention, CPU throttling by cgroup, page faults, I/O stalls)? Our kernel-trace problems (79 problems, many not visible in KPIs) could test this directly.
- How much of the score is from the windowing and split? A held-out-run or held-out-fault-type split would answer it. Our frozen dev/test protocol with held-out runs is exactly this kind of check.
- Can it say *why* (mechanism), not only *where*? Our blueprints output the mechanism; Eadro does not.
- How does it behave with an unseen fault type (open-world)? Not tested. Our "no blueprint / wrong blueprint" conditions are a related open-world test for our method.
- What is the label cost in practice? They suggest pseudo-labels but do not test it.

## How we can use it

- **Related-work sentence (draft):** "Learned multi-source methods such as Eadro (Lee et al., 2023) fuse logs, container metrics and trace latency with a graph attention network and reach high top-1 service localization on Train Ticket and SocialNetwork, but they need labeled training data, use only three fault types, and name a culprit service without explaining the mechanism. Our approach instead encodes expert diagnosis procedures and reads kernel traces, so it can name the cause inside a service without training."
- **Method to borrow:**
  - Their motivating Figs. 2-4 (one fault, which modality shows it) are a light version of our pre-registered fault → modality predictions. We can cite them as prior anecdotal evidence and show ours is systematic.
  - Report HR@1/HR@3 for the service-localization part of our task so we are comparable to this line of work.
  - Ablation by modality (w/o L, w/o M, w/o T) is a template for a "remove kernel traces" ablation.
- **Could it run on our data as a baseline? (classic RCA round)**
  - Inputs needed per service per window: (1) raw logs parseable by Drain, (2) container KPIs at 1 s (the 7 cAdvisor metrics: CPU sys/total/user, memory, working set, rx/tx bytes), (3) span latencies per callee, (4) a call graph from historical traces, (5) labels: anomaly yes/no per window and culprit service. Kernel traces are not an input.
  - Our data has metrics, logs and OTel spans for Sock Shop and Train Ticket runs, so a run could be cut into windows. Gaps I am not sure about and should be checked: Sock Shop tracing is only partly instrumented (front-end and catalogue Tier-1 per project notes), so the trace modality and call graph would be sparse there; Train Ticket should be closer to their setup. Our controlled small programs have no services or spans, so Eadro does not apply there.
  - Label mismatch: Eadro predicts a culprit service. Many of our problems are about a mechanism (e.g., throttling vs lock vs fd exhaustion) and some are host-level. We would compare only on "which service" for the subset with a single culprit service.
  - Training: it is supervised. It would need our labeled runs split into train/test; it cannot run zero-shot like our agent. The model is small (64-128 hidden, one layer per modality, p. 8), so it trains fine on the 8 GB laptop GPU.
  - Public code: https://github.com/BEbillionaireUSD/Eadro (p. 2). Data is said to be released too (p. 2, p. 8). I did not check the repository contents or license.
- **Compare with our results:** Their near-perfect HR@1 is on 3 loud fault types with a random-like split. If we report lower numbers on 79 problems with a held-out test set, we should explain the difference in task difficulty and protocol, not let it look like a weaker result.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not compare with a learned multi-modal RCA baseline like Eadro?" We can answer with (a) a service-level comparison on Train Ticket runs, or (b) the argument that Eadro answers a different question (where, not why), needs labels, and has no kernel input. A reviewer could also turn Eadro's high scores against us ("learned methods already get 0.98"); our reply is the fault diversity and held-out protocol. No PLAN.md ids checked (to verify).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: direct link. Eadro is a core multi-modal (logs + metrics + traces) RCA paper on Train Ticket, the same app we use.
- Kernel tracing: no kernel data at all. Its own Fig. 2 shows a CPU exhaustion fault invisible in trace latency (p. 3), and its Limitations admit "silent issues" are out of scope (p. 10). This supports our motivation that some faults need lower-level signals; kernel traces are one such signal.
- Agentic RCA: no direct link. No LLM, no expert knowledge encoding. Expert knowledge enters only through the choice of features and the supervised labels. This is the clear contrast with our blueprints (written procedures plus tools, no training).

## To verify

- Published venue, pages and DOI. The PDF is arXiv v1 and prints no venue. (It is widely reported as ICSE 2023, but this is not printed in the PDF; check before citing.)
- Window length T and how many windows each injection gives; whether the split is by run or by window (check the GitHub code).
- Whether the GitHub repo includes the data, and its license.
- How the "26.93%-66.16%" and "11.47%/43.06% on average" numbers were computed (I could not reproduce them exactly from Tables II-III).
- What our data actually has for Sock Shop span coverage (so we know if Eadro can run on it).
- Plan ids (R1.x, T2.x) for the reviewer-comment link.

## Terms

- Eadro: the method in this paper; a supervised neural network that detects an anomaly and ranks culprit services from logs, metrics and traces at the same time.
- Multi-source / multi-modal data: using several kinds of monitoring data together, here logs, KPIs and traces.
- KPI (key performance indicator): a numeric metric sampled over time, like CPU usage or bytes sent.
- Drain: a popular log parser that turns raw log lines into templates (log events) by removing variable parts.
- Hawkes process: a statistical model for event times where each event makes more events likely soon after (self-exciting).
- Dilated causal convolution (DCC): a 1D convolution over a time series that only looks at the past and skips steps to see a long history cheaply.
- Self-attention: a neural layer that lets each time step weigh all others when building its representation.
- Gated Linear Unit (GLU): a layer that multiplies one half of a vector by a sigmoid "gate" made from the other half, to filter information.
- Graph attention network (GAT): a neural network on a graph where each node combines its neighbors' features with learned weights.
- Multi-task learning (joint learning): training one model on two tasks at once with a shared representation and a combined loss.
- HR@k (hit rate at k): fraction of cases where the true culprit is in the model's top k answers.
- NDCG@k: a ranking score that gives more credit when the right answer is ranked higher.
- False omission rate (FOR): of all cases a detector calls normal, the fraction that were actually faulty.
- N-sigma: flag an anomaly when a value is more than n standard deviations above the normal mean.
- SPOT: a streaming anomaly detector that sets thresholds using extreme value theory.
- Chaosblade: an open-source fault injection tool from Alibaba.
- t-SNE: a method to draw high-dimensional vectors in 2D so that similar ones sit close together.
- TrainTicket / SocialNetwork: open-source benchmark microservice apps (train booking; social network from DeathStarBench).
