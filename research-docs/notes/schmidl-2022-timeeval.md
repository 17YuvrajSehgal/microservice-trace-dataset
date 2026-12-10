# Anomaly Detection in Time Series: A Comprehensive Evaluation (TimeEval)

## Citation

- **APA:** Schmidl, S., Wenig, P., & Papenbrock, T. (2022). Anomaly Detection in Time Series: A Comprehensive Evaluation. *Proceedings of the VLDB Endowment (PVLDB)*, 15(9), 1779–1797. https://doi.org/10.14778/3538598.3538602
- **In-text:** (Schmidl et al., 2022)
- **PDF:** `research-docs/papers/claude-recommendations/2022_Anomaly-Detection-in-Time-Series-A-Comprehensive-Evaluation-TimeEval.pdf`
- **Version:** Published version (PVLDB layout, printed pages 1779–1797, ACM "Artifacts Available" badge). Page numbers below are the printed journal pages. PDF page = printed page minus 1778 (so p. 1786 is PDF page 8).
- **Cite key:** schmidl2022timeeval

```bibtex
@article{schmidl2022timeeval,
  author  = {Schmidl, Sebastian and Wenig, Phillip and Papenbrock, Thorsten},
  title   = {Anomaly Detection in Time Series: A Comprehensive Evaluation},
  journal = {Proceedings of the VLDB Endowment},
  year    = {2022},
  volume  = {15},
  number  = {9},
  pages   = {1779--1797},
  doi     = {10.14778/3538598.3538602}
}
```

First author confirmed: Sebastian Schmidl (Schmidl and Wenig contributed equally, p. 1779). Year 2022 confirmed.

## Why it matters for our paper (2–4 lines)

This is the standard large benchmark of time-series anomaly detection (AD). Its main message is that no detector family wins everywhere, simple methods do about as well as deep learning, and many implementations fail in practice. We can use it in related work and discussion to justify why our blueprints use simple, explicit decision rules on trace-derived signals instead of a learned generic detector. It also gives us a model of careful evaluation practice (one fixed parameter set, reported failure rates, reliability, runtime), and some traps to avoid (tuning on the same data you report on).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical benchmark study plus short survey and a tool (TimeEval) |
| Data source | 24 public collections (NASA, SMD, Yahoo WebscopeS5, NAB, KDD-TSAD, IOPS, Exathlon, medical ECG sets, etc.) plus 193/194 synthetic series from their generator GutenTAG (p. 1785–1786) |
| Scope (country, system, domain) | Generic time series: industry, medical, web KPIs, spacecraft telemetry, server machines (SMD). Not specific to software systems |
| Period | Not stated |
| Sample size (N, unit) | 71 algorithms implemented, 61 analysed; 976 time series after filtering (from 1,354 collected) (p. 1785–1786) |
| Main method | Run every algorithm once on every series in Docker (1 CPU core, 3 GB, 2 h train + 2 h test), with one global parameter set per algorithm tuned on GutenTAG |
| Evaluation (metric, baseline) | Threshold-free AUC-ROC, AUC-PR, AUC-PTRT (range-based); runtime per data point; error/timeout/OOM rates. No single baseline; all against each other |
| Main finding (one line, with number) | No family wins; simple methods are competitive; DWT-MLEAD gives the best cost/benefit with mean AUC-ROC 0.83 at 2.2 ms per point (p. 1790) |

## Section-by-section notes

### Abstract (p. 1779)
- Problem: many AD algorithms from different communities, no study compares them all, so picking one is hard.
- They "collected and re-implemented 71 anomaly detection algorithms" and ran them on 976 time series (p. 1779).
- They judge effectiveness, efficiency and robustness.

### 1. Anomaly Detection Wilderness (p. 1779–1780)
- Defines time series, channels, univariate vs multivariate, point vs subsequence vs correlation anomalies (Figure 1, p. 1779).
- Figure 1a (viewed): on a synthetic ECG, Sub-LOF peaks on the point anomaly but misses the pattern-shift; LSTM-AD peaks on the pattern-shift but ignores the point anomaly. Figure 1b: k-Means peaks on a correlation anomaly between two channels. Message: each method sees a different kind of anomaly.
- They collected 158 publications (p. 1780).
- Existing evaluations use "trivial, cherry-picked, biased, mislabeled, unrealistic, or only few datasets"; they cite Wu and Keogh that all "current time series anomaly detection benchmarks are flawed" (p. 1780).
- Contributions: short survey (158 methods classified) and exhaustive evaluation (71 algorithms, 976 series), plus 14 "research insights" RI 1 to RI 14 (p. 1780).
- Important framing: they judge concrete implementations, not ideas. They did not modify or combine algorithms. They put "the same careful and systematic effort" into parameters for each, which may not be optimal per algorithm but is "representative of the algorithms in practice" (p. 1780).

### 2. Time Series and Anomalies (p. 1780–1781)
- Definition 2.1: an anomaly is a subsequence that deviates from frequent patterns w.r.t. some embedding, model or similarity measure (p. 1780).
- Definition 2.2: every algorithm must output a point-wise score; higher means more anomalous (p. 1781).
- Subsequence scores are spread to each point; overlapping windows are averaged ("maximum aggregation performed worse") (p. 1781).
- Thresholding is removed on purpose; they treat it as a separate problem (p. 1781). So results say nothing about how well a method chooses an alarm threshold.
- Metrics: AUC-ROC, AUC-PR, AUC-PTRT (range-based precision/recall from Tatbul et al. 2018). All give 1.0 if some threshold separates anomalies perfectly (p. 1781).
- AUC-PR is more affected by the number of negatives than AUC-ROC. "AUC-ROC rewards sensitive algorithms while AUC-PR rewards precise algorithms" (p. 1781).

### 3. Anomaly Detection Techniques (p. 1781–1785)
- Seven research areas: deep learning, stochastic learning, classic ML, outlier detection, statistics, data mining, signal analysis (p. 1781). Figure 2 (p. 1782, text read) lists all 158 methods by area.
- Learning types: unsupervised (no training), supervised (labelled normal + anomalous training), semi-supervised (normal-only training) (p. 1781–1782). Supervised methods are rare: 7 of 158 (p. 1786).
- Six method families: forecasting, reconstruction, encoding, distance, distribution, isolation trees (p. 1782).
- They added subsequence versions of LOF, Isolation Forest and Fast-MCD (sliding windows), and, at the request of an industry partner, Random Forest Regressor, Random Black Forest and XGBoost (p. 1782).
- 3.1 Forecasting: predict next point(s) from a context window; anomaly = forecast error. Mostly semi-supervised; ARIMA, SARIMA, NumentaHTM, NoveltySVR, Torsk build on the test series itself. MedianMethod uses the median of the context window as forecast (p. 1782–1783).
- 3.2 Reconstruction: encode windows into latent space, reconstruct, anomaly = reconstruction error (AE, Donut, LSTM-VAE, OmniAnomaly etc.). FFT, SR, PCC, PCI are unsupervised variants (p. 1783).
- 3.3 Encoding: score directly in latent space, e.g. grammar rules (GrammarViz), bitmaps (TSBitmap), graphs (Series2Graph), likelihood models (PST, MultiHMM) (p. 1783–1784).
- 3.4 Distance: nearest-neighbour or cluster distance of points/subsequences; matrix-profile methods (STAMP, STOMP, VALMOD, Left STAMPi); k-Means; NormA-SJ, SAND (p. 1784).
- 3.5 Distribution: fit a distribution, score by tail probability or Mahalanobis distance (DWT-MLEAD, Fast-MCD, HBOS, COPOD, S-H-ESD, DSPOT, Normalizing Flows) (p. 1784).
- 3.6 Isolation trees: iForest and variants; short path length = anomaly (p. 1784–1785).
- Table 1 (p. 1783, text read): for each of 71 algorithms, dimensionality, learning type, area, family, origin (original/community/own), language.

### 4. Experimental Evaluation (p. 1785–1790)
Intro (p. 1785): parameters tuned "globally over a set of well-labeled synthetic datasets". A key disclaimer: "if an algorithm exhibits a bad performance in our evaluation, this does not necessarily mean that its concept is bad. However, a bad performance shows that, in practice, achieving a good result with a particular approach is hard" (p. 1785).

#### 4.1 Environment and Setup (p. 1785)
- TimeEval: Python 3.8 tool, one task = one algorithm on one dataset, each in its own Docker container (p. 1785).
- 14 servers, Xeon E5-2630 v4; each container 1 CPU core, 3 GB RAM; 140 tasks in parallel; no GPUs (p. 1785).
- Time limits: 2 h for training and 2 h for execution; early stopping and checkpointing for iterative trainers (p. 1785).

#### 4.1.1 Algorithms (p. 1785)
- 22 original author implementations, 10 community, 39 re-implemented by the authors (p. 1785). So more than half are the authors' own code.
- 5 algorithms could not finish any dataset; 5 more produced no reasonable result. These 10 were dropped, leaving 61 (p. 1785).

#### 4.1.2 Datasets (p. 1785–1786)
- 1,354 datasets from 24 collections, plus 194 GutenTAG series (p. 1785). Table 2 lists GutenTAG with 193 total and 187 used, so the counts do not match exactly.
- GutenTAG: 5 base types (sine, ECG, random walk, Cylinder-Bell-Funnel, polynomial) and 9 anomaly types (amplitude, extremum, frequency, mean, pattern, pattern shift, platform, trend, variance) (p. 1786).
- Filters (p. 1786): drop series (a) with no anomalies, (b) contamination > 10%, (c) that fewer than 50% of algorithms could process, (d) where no algorithm reached AUC-ROC 0.8 ("indicates a bad label quality"). Some NAB series were kept anyway, plus 4 large Exathlon/IOPS series. Result: 976 series.

#### 4.1.3 Parameterization (p. 1786)
- 192 parameters total; full grid is infeasible. They assume parameter independence and tune each parameter separately for best average AUC-ROC on all GutenTAG series (p. 1786).
- Parameters classed as fixed (99), dependent (12, e.g. window size from period), shared (11), optimize (70) (p. 1786).
- 5 equidistant values per numeric parameter, all values for categorical ones (p. 1786).
- The best values become defaults for the whole evaluation (p. 1786).

#### 4.2 Quality of Results (p. 1786–1789)
**4.2.1 AUC metrics (p. 1786–1788)**
- 39 of 61 unsupervised, 19 semi-supervised (3 supervised) (p. 1786).
- RI 1: supervised methods "do not achieve superior results" despite using labels. NF is the exception but finished only 34% of datasets (p. 1786).
- Univariate algorithms do slightly better on average. Multivariate algorithms did 6% worse in AUC-ROC on univariate data than on multivariate data (p. 1786).
- RI 2: "there is no one-size-fits-all solution"; you need a multivariate method for correlation anomalies, a univariate one for univariate data (p. 1786).
- Failures: NF, HealthESN, EncDec-AD, TAnoGan finished < 50% within time; COF, LSTM-AD, EncDec-AD ran out of memory in > 20% of runs (p. 1787).
- RI 3: high error rates even with strong effort; "every practical algorithm deployment needs careful testing"; only DWT-MLEAD, KNN, Sub-LOF look "both robust and effective" (p. 1787).
- RI 4: AUC-ROC and AUC-PR rankings "clearly deviate". DeepAnT is much stronger in AUC-ROC than AUC-PR; DBStream best in AUC-PR but mediocre in AUC-ROC. Reason: some methods mark only edges of an anomaly, others the whole region; forecasters fire late (p. 1788).
- Scores are higher and less spread on GutenTAG than on all datasets. Partly because parameters were tuned on GutenTAG; partly because real data is harder or worse labelled (p. 1788).
- MedianMethod does better on real data, because real data has more extreme-value anomalies (p. 1788).
- k-Means (simple subsequence clustering) is a very effective multivariate method, against earlier claims that subsequence clustering is meaningless (p. 1788).
- RI 5: "every anomaly detection family can be effective and there is no clear winner"; no algorithm got perfect scores (p. 1788).

**4.2.2 Reliability (p. 1788)**
- 87% of algorithms processed > 70% of datasets; 35% processed > 99% (p. 1788).
- DWT-MLEAD: mean AUC-ROC 0.83 at 100% reliability. RobustPCA: 0.54 at 100% (close to random) (p. 1788).
- 8 algorithms below 52% reliability. Among them HealthESN, NF and LSTM-AD "performed great", but on few datasets, so their high scores are not representative (p. 1788).
- Text says these methods struggled "with the 4 h time limit" (p. 1788), while 4.1 says 2 h train + 2 h test. Probably 4 h total; not stated clearly.

**4.2.3 Anomaly types and dataset characteristics (p. 1789)** (GutenTAG only)
- RI 6: extremum is easiest (mean AUC-ROC > 0.8). RI 7: trend is hardest (mean < 0.6) (p. 1789).
- Extremum: trees and point detectors excel. Trend: only a few encoding, distance and forecasting methods are acceptable (p. 1789).
- RI 8: frequency and pattern-shift anomalies split methods: distance and forecasting can, reconstruction and trees mostly cannot (p. 1789).
- RI 9: chaotic CBF series are hardest; random walk gets a "suspiciously high" 0.75 because it cannot contain pattern anomalies (p. 1789).
- Trends barely hurt the average; quadratic trend a little (p. 1789).
- RI 10: periodic easier than non-periodic; means differ by only 0.03, but 16 algorithms exceed 0.90 on periodic vs 2 on non-periodic (p. 1789).
- Univariate is easier than multivariate by 0.06 mean AUC-ROC, mostly because generated anomalies sit in one channel and look like noise (p. 1789).
- RI 11: most reconstruction methods score about 0.5 (random); EncDec-AD and Donut are exceptions. Forecasting and distance methods (DeepAnT, Sub-LOF) are near the top on almost every characteristic (p. 1789).

#### 4.3 Runtime and Memory (p. 1790)
- Runtime normalised per data point, univariate series only, train + test, timeouts counted as the limit (p. 1790).
- RI 12: (semi-)supervised methods are slowest, 255 ms per point on average, mostly training. XGBoosting, RobustPCA, TARZAN, LaserDBN are < 2.5 ms. Some unsupervised ones (Triple ES, NormA-SJ, HOT SAX, DSPOT, ARIMA) take > 125 ms (p. 1790).
- RI 13: "neither the fastest algorithms nor the slowest algorithms delivered qualitatively good results". Best cost/benefit is DWT-MLEAD: 83% AUC-ROC at 2.2 ms per point (p. 1790).
- RI 14: few struggle with 3 GB. LSTM-AD and EncDec-AD hit the limit in 50% and 26% of runs; COF in 24% (p. 1790).

### 5. Discussion (p. 1790)
- Deep learning "not (yet) competitive" despite more training effort, in line with Exathlon (p. 1790).
- They confirm Hand (2006) that "simple methods yield performance almost as good as more sophisticated methods" (p. 1790).
- Three future directions: Flexibility (hybrid systems combining strengths), Reliability (robustness and scalability), Simplicity (methods need on average seven parameter settings and are sensitive to them; need auto-configuring, self-tuning methods) (p. 1790).
- Funding: German LuFo VI aviation program; Rolls-Royce Deutschland supported the work (p. 1790).

### References (p. 1791–1797)
- Read through. Key ones: [56] Hand 2006 "Classifier Technology and the Illusion of Progress"; [67] Exathlon (Jacob et al., PVLDB 2021); [131] Tatbul et al. 2018 range-based precision/recall; [147] Wu and Keogh 2020 "Current Time Series Anomaly Detection Benchmarks are Flawed..." (arXiv); [81] Lin, Keogh, Truppel 2003 on meaningless subsequence clustering.
- No appendix in this PDF. Parameter values and full results are on the artifact page (p. 1786).

## Tables and figures explained

- **Figure 1 (p. 1779, image viewed):** two toy series. Shows that a distance method (Sub-LOF) and a forecaster (LSTM-AD) light up on different anomalies. Meaning: the anomaly type decides which detector works.
- **Table 1 (p. 1783, read as text):** catalogue of the 71 algorithms. Useful for "origin": 39 are "own" re-implementations, so results partly test the authors' code.
- **Table 2 (p. 1785, read as text):** collections with average length and contamination (share of anomalous points). E.g. WebscopeS5 367 series, 360 used, 0.7% contamination; SMD 28 series, 23 used, 4.2%; Exathlon 39, only 2 used; GHL, Kitsune, LTDB, Metro, OPPORTUNITY, Occupancy, SSA, Dodgers 0 used. So the final 976 series are dominated by WebscopeS5 (360), KDD-TSAD (249), GutenTAG (187). Large real systems datasets (Exathlon, IOPS) are nearly absent because of the time and memory limits.
- **Table 3 (p. 1787, image viewed):** box plots per algorithm of AUC-ROC, AUC-PR, AUC-PTRT over all datasets, plus AUC-ROC on GutenTAG only; with TL/OOM/ERR percentages. Exact means are not printed as numbers, only drawn. What I can see: Sub-LOF, GrammarViz, DWT-MLEAD, VALMOD, SAND lead the univariate unsupervised group (means roughly 0.8 to 0.85 by eye); Donut leads semi-supervised univariate; k-Means leads multivariate unsupervised; LSTM-AD and HealthESN top multivariate semi-supervised but with high TL/OOM (LSTM-AD 14% TL, 50% OOM; HealthESN 66% TL). AUC-PR boxes are much lower and wider than AUC-ROC for almost every method, so precision is the weak spot. GutenTAG boxes are tighter and higher (tuned there). S-H-ESD 49% errors, DBStream 78% errors, MultiHMM 52% errors.
- **Figure 3 (p. 1788, image viewed):** scores of six family representatives on one GutenTAG sine series with five anomalies. All get AUC-ROC 0.975 to 0.998, yet the score shapes differ a lot (DWT-MLEAD wide high regions, DeepAnT late peaks). Meaning: a single AUC number hides how usable the score curve is for a human.
- **Figure 4 (p. 1788, image viewed):** x = mean AUC-ROC, y = share of datasets processed. Most points sit at reliability 0.7 to 1.0 and AUC-ROC 0.5 to 0.9. DWT-MLEAD is top right (about 0.83, 1.0). The best-looking scores (NF, LSTM-AD, HealthESN around 0.83 to 0.88) sit at about 0.33 reliability. Meaning: high averages from methods that fail on two thirds of inputs are not trustworthy.
- **Figure 5 (p. 1789, image viewed):** mean AUC-ROC per algorithm per GutenTAG characteristic, with a mean line. The mean line moves from about 0.85 (extremum) down to about 0.57 (trend). "Best algorithm" labels are almost all near 1.0 (e.g. MedianMethod 1.0000 on extremum, NF 1.0000 on mean/frequency/platform, GrammarViz 0.9058 on trend). The winner changes from row to row. Meaning: the best method depends on anomaly type; even the "best" on trend is only 0.91.
- **Figure 6 (p. 1790, image viewed):** log-scale runtime per point. Unsupervised methods range from about 1 ms (TSBitmap, MedianMethod) up to about 0.1 s (Triple ES, NormA-SJ). Semi-supervised deep methods are near or above 1 s per point and many are marked with a dagger (timeouts, so true runtime is longer). Meaning: deep methods cost 100 to 1000 times more per point without better accuracy.

## Key findings to cite (with page numbers)

- 71 algorithms implemented, 61 analysed, on 976 time series (p. 1779, p. 1785–1786).
- Supervised methods are not better than semi- or unsupervised ones (RI 1, p. 1786).
- "There is no one-size-fits-all solution" (RI 2, p. 1786); "every anomaly detection family can be effective and there is no clear winner" (RI 5, p. 1788).
- Metric choice changes rankings: AUC-ROC vs AUC-PR rankings "clearly deviate" (RI 4, p. 1788).
- Only DWT-MLEAD, KNN and Sub-LOF look both robust and effective (RI 3, p. 1787).
- DWT-MLEAD: mean AUC-ROC 0.83, 100% reliability, 2.2 ms per point (p. 1788, p. 1790).
- Most reconstruction methods score about 0.5 AUC-ROC (RI 11, p. 1789).
- (Semi-)supervised methods average 255 ms per point (RI 12, p. 1790).
- Extremum anomalies easiest (> 0.8), trend anomalies hardest (< 0.6) (RI 6, RI 7, p. 1789).
- Deep learning "not (yet) competitive"; simple methods nearly as good (p. 1790).
- Methods need on average seven parameter settings and are sensitive to them (p. 1790).

## Quotable sentences

> "if an algorithm exhibits a bad performance in our evaluation, this does not necessarily mean that its concept is bad. However, a bad performance shows that, in practice, achieving a good result with a particular approach is hard." (p. 1785)

> "The relatively high overall error susceptibility despite our strong investment into each implementation shows that every practical algorithm deployment needs careful testing" (p. 1787)

> "The most relevant scoring metric, therefore, depends on the use case and what the results are expected to indicate." (p. 1788)

> "In line with related work [67], we found that deep learning approaches are not (yet) competitive despite their higher processing effort on training data." (p. 1790)

> "We could also confirm that “simple methods yield performance almost as good as more sophisticated methods” [56]." (p. 1790)

## Methodology weaknesses and things glossed over

- **Tuning and testing overlap.** Parameters are tuned for average AUC-ROC on all GutenTAG series, and GutenTAG is then part of the 976 test series and gets its own result column. The authors admit scores are higher partly because of this (p. 1788). No held-out split for the tuning data. This is exactly the leakage our frozen dev/test protocol avoids.
- **Tuned only on AUC-ROC.** AUC-PR and AUC-PTRT results come from AUC-ROC-tuned settings (p. 1786), which may disadvantage precise methods.
- **Parameter independence assumption** with only 5 values per numeric parameter (p. 1786). Methods with interacting parameters (deep models) may be under-tuned. Could partly explain the deep-learning result.
- **Dataset filter (d) is circular.** Dropping series where no algorithm reaches AUC-ROC 0.8 (p. 1786) assumes bad labels, but it also removes truly hard series and biases the benchmark to what current methods already solve.
- **Filter (c) removes large real data.** Series that half the algorithms could not process were dropped; Exathlon (2 of 39) and IOPS (4 of 29) are nearly gone (p. 1785–1786). So results say little about long, high-volume operational data like ours.
- **Dataset mix is skewed.** WebscopeS5 and KDD-TSAD alone are about 609 of 976 series (Table 2, p. 1785). KDD-TSAD is the UCR set Wu and Keogh built, with one anomaly per series. Averages are dominated by these.
- **One run per task.** No repeats or seeds for stochastic models, no confidence intervals, no statistical tests. Differences between neighbouring methods in Table 3 may be noise.
- **Means not printed.** Table 3 only shows box plots; exact numbers are on the artifact page. Hard to cite precise rankings.
- **Thresholding removed** (p. 1781). In practice, picking the threshold is often the hard part; AUC hides this. Figure 3 shows five methods with AUC near 0.99 but very different usable score curves.
- **Implementation, not concept.** 39 of 71 are the authors' own re-implementations (p. 1785). Bad scores for a method may be bugs. The authors say this openly (p. 1785).
- **CPU only, 3 GB, 1 core** (p. 1785). Deep methods are judged under a budget they were not designed for. Fair for practice, unfair for concept.
- **Small inconsistencies.** 2 h + 2 h limits (p. 1785) vs "the 4 h time limit" (p. 1788); 194 generated series in text (p. 1785) vs 193 in Table 2; "24 collections" (p. 1785) vs 23 rows in Table 2.
- **Detection only.** No root cause, no localisation, no explanation. The anomaly is a time region in one series, not a cause.

## Open questions the paper leaves

- How do these detectors behave on systems telemetry (per-service metrics, kernel event rates) where anomalies are caused by known faults? Our 1079 labelled runs with injected faults could give a clean, fault-labelled test bed, without the label-quality problem they had to filter around.
- Does the "simple methods are enough" result hold for root-cause analysis, not only detection? Our tools-only sweep (simple rules per blueprint) vs agent comparison partly answers this for RCA.
- How to pick the right detector without labels (their "Flexibility" and "Simplicity" points)? Our selector, which picks a blueprint per problem, is a related idea at the RCA level: picking the procedure rather than a generic detector.
- How much do results change with proper held-out tuning? Not answered; we cannot answer it either, but our protocol shows how.
- What does a threshold choice cost in false alarms? Our blueprints emit a verdict line (a fixed decision rule), so we must report false alarms directly; this paper avoids the question.

## How we can use it

- **Related-work sentence (draft):** "Large benchmarks of time-series anomaly detection find no single winning method family and show that simple methods perform almost as well as deep learning, while many implementations fail under realistic time and memory limits (Schmidl et al., 2022). We therefore encode problem-specific decision rules over kernel-trace signals rather than relying on a generic learned detector."
- **Method to borrow:**
  - Report failure rates (timeouts, errors) next to accuracy, and plot accuracy vs reliability (their Figure 4). For us: per blueprint tool, how often the tool fails to produce a verdict, next to how often it is right.
  - Report runtime per unit (they use per data point; we could use per run or per million events) and cost/benefit.
  - Fix one parameter set per method before testing ("same effort for each"), like our frozen dev/test protocol.
  - Show results per anomaly/problem type, not only an overall average (their Figure 5); the winner changes by type.
  - Show more than one metric and say which fits the use case (RI 4).
- **Compare with our results:** If our tools-only sweep shows simple per-problem rules already reach high accuracy, this matches their "simple methods" finding. Their "no clear winner by type" supports our design of one blueprint per problem plus a selector.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not just run a standard time-series anomaly detector on the kernel-trace metrics?" This paper gives the answer that generic detectors vary widely by anomaly type, need tuning, often fail, and only output a score, not a cause. A reviewer could also use this paper against us: our thresholds inside blueprints were set on our own data; we must show the frozen dev/test split and that thresholds were not tuned on test runs (the leakage this paper has). IDs from PLAN.md: to verify.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Indirect link. The paper is about detection on generic time series, not RCA, and has no kernel traces. Only SMD (server machine metrics) and Exathlon (Spark) are close to systems data, and Exathlon is almost filtered out.
- Real links: (1) its evidence that simple, cheap detectors are as good as deep ones supports using simple, explicit signal rules in our blueprints; (2) its anomaly-type results (extremum easy, trend hard, frequency/pattern-shift split by family) map to kernel-trace signals: a sudden latency spike is an "extremum", a slow memory leak or growing run-queue is a "trend" and is hardest for generic detectors; (3) its evaluation practice (reliability, runtime, per-type breakdown) is a template for our tools-only sweep.

## To verify

- PLAN.md reviewer/weakness IDs to link (not checked).
- Exact mean AUC-ROC values per algorithm in Table 3 (only on the artifact page, https://hpi.de/naumann/s/time-series-anomaly-detection-evaluation).
- Whether the time limit is 2 h + 2 h or 4 h in total (p. 1785 vs p. 1788).
- GutenTAG count: 194 (text, p. 1785) vs 193 (Table 2, p. 1785).

## Terms

- Time-series anomaly detection: finding points or stretches in a time-ordered signal that do not look like the usual pattern.
- Point anomaly: a single value that is unusual, like one spike.
- Subsequence anomaly: a stretch of values that is unusual as a whole, even if each value looks normal.
- Correlation anomaly: an anomaly where channels stop moving together as they usually do, in a multivariate series.
- Univariate / multivariate: a series with one variable vs several variables recorded at each time step.
- Unsupervised / semi-supervised / supervised: no training data / training only on normal data / training on data labelled normal and anomalous.
- Contamination: the share of points in a series that are labelled anomalous.
- AUC-ROC: area under the curve of true-positive rate vs false-positive rate over all thresholds; 0.5 is random, 1.0 is perfect.
- AUC-PR: area under the precision-recall curve over all thresholds; stricter than AUC-ROC when anomalies are rare.
- Range-based precision/recall (AUC-PTRT): precision and recall that give credit for overlapping anomaly ranges, not just exact points.
- Matrix profile: for each window of a series, the distance to its most similar other window; large values mark unusual windows.
- Discord: the subsequence most different from all others in a series.
- LOF (Local Outlier Factor): scores a point by how much sparser its neighbourhood is than its neighbours' neighbourhoods.
- Isolation Forest: random trees that split data; points isolated in few splits are anomalous.
- DWT-MLEAD: a detector that applies a wavelet transform and scores windows by how unlikely they are under a fitted Gaussian.
- GutenTAG: the authors' generator of synthetic time series with labelled injected anomalies of known types.
- TimeEval: the authors' tool that runs each detector on each dataset in a Docker container with fixed limits and collects metrics.
- Point-wise scoring: giving every time step an anomaly score so different detectors can be compared the same way.
