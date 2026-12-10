# OmniAnomaly: robust anomaly detection for multivariate time series (KDD 2019)

## Citation

- **APA:** Su, Y., Zhao, Y., Niu, C., Liu, R., Sun, W., & Pei, D. (2019). Robust anomaly detection for multivariate time series through stochastic recurrent neural network. In *Proceedings of the 25th ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD '19)* (pp. 2828–2837). ACM. https://doi.org/10.1145/3292500.3330672
- **In-text:** (Su et al., 2019)
- **PDF:** `research-docs/papers/claude-recommendations/3292500.3330672.pdf`
- **Version:** Published version (ACM Digital Library PDF, Applied Data Science Track). Page numbers below are PDF pages 1-10. The printed proceedings page numbers are 2828-2837 (PDF p. 1 = 2828).
- **Cite key:** su2019omnianomaly

```bibtex
@inproceedings{su2019omnianomaly,
  author    = {Su, Ya and Zhao, Youjian and Niu, Chenhao and Liu, Rong and Sun, Wei and Pei, Dan},
  title     = {Robust Anomaly Detection for Multivariate Time Series through Stochastic Recurrent Neural Network},
  booktitle = {Proceedings of the 25th ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD '19)},
  year      = {2019},
  pages     = {2828--2837},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3292500.3330672}
}
```

First author and year confirmed from the paper: Ya Su, 2019 (p. 1). File name kept.

## Why it matters for our paper (2–4 lines)

This is the standard deep-learning baseline for anomaly detection on multivariate metrics, and it released SMD, a server-metrics dataset still used everywhere. It is background for our related work (metric-based detection, not RCA). Its evaluation choices matter most for us: it uses point-adjust and "best F1 over all thresholds", two practices that later work showed inflate scores. A reviewer may ask why we do not compare with metric anomaly detectors; this paper helps us say what they do (detect "something is wrong" plus a ranked metric list) and what they do not do (name a root cause mechanism).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (deep learning model) + new dataset (SMD) |
| Data source | SMD: 5 weeks of server metrics from a large Internet company (p. 10); SMAP and MSL: NASA spacecraft telemetry from Hundman et al. 2018 (p. 10) |
| Scope (country, system, domain) | Server machines (one Chinese Internet company, not named) and two NASA spacecraft |
| Period | SMD: 5 weeks, 1-minute samples (p. 10) |
| Sample size (N, unit) | SMD 28 machines x 38 metrics; SMAP 55 entities x 25 dims; MSL 27 entities x 55 dims (Table 4, p. 10) |
| Main method | GRU + VAE with linked latent variables (linear Gaussian state space model) and planar normalizing flow; anomaly score = reconstruction log-probability; threshold by POT (extreme value theory) (pp. 4-5) |
| Evaluation (metric, baseline) | Precision, recall, F1 with point-adjust; F1best (best threshold, picked using test labels). Baselines: LSTM-NDT, EncDec-AD, DAGMM, LSTM-VAE, Donut (p. 6) |
| Main finding (one line, with number) | F1 0.8599 on the union of the 3 datasets vs 0.7694 for the best baseline LSTM-NDT (+0.09) (Table 2, p. 7) |

## Section-by-section notes

### Abstract
- Devices ("entities") such as servers and spacecraft are watched with many metrics at once (a multivariate time series). The model learns "normal" patterns, rebuilds the input, and flags points it rebuilds badly (p. 1).
- It also "interprets" an anomaly by ranking each single metric by how badly it was rebuilt (p. 1).
- Headline: overall F1 0.86 on three real datasets, 0.09 above the best baseline; interpretation accuracy "up to 0.89" (p. 1). The 0.89 is HitRate@150% on SMD only (p. 8).

### 1. Introduction
- Table 1 lists example datasets: server machine (28 entities, 38 metrics: CPU load, network usage, memory usage), SMAP (55, 25), MSL (27, 55), robot system (~39, 17), engine (-, 12) (p. 1).
- Four reasons to detect at entity level, not metric level: operators care about the whole device; one model per metric is too much work (e.g. 1485 = 27*55 metrics for MSL); one incident moves many metrics; other metrics help predict each one (pp. 1-2).
- Fig. 1 (viewed as image, p. 2): 8 server metrics over 48 hours (TCP active opens, TCP retransmissions, memory usage, CPU load, disk write, ETH1 inflow, UDP out, TCP timeout) with two pink anomaly regions near hours 9 and 19. In both regions several metrics spike at the same time (memory, CPU, disk write), which is the authors' point that one incident touches many metrics. TCP retransmissions look like noise the whole time.
- Claimed gap: earlier work is either deterministic (LSTM) or stochastic but ignores time order (DAGMM) (p. 2).
- Unsupervised because anomalies are diverse and labels are rare (p. 2).
- Challenge 1: learn robust latent representations with both time dependence and randomness. Challenge 2: explain the detected anomaly. Their explanation idea comes from what operators do: look at the few metrics that deviate most (p. 2).
- Contributions: the model; "first" interpretation approach for stochastic multivariate detectors; ablation of four techniques; F1 0.86; public code and SMD on GitHub (pp. 2-3).

### 2. Related Work
- Supervised methods need labels and only find known types (p. 3).
- Deterministic: LSTM-NDT (prediction error), EncDec-AD (reconstruction error) (p. 3).
- Stochastic: DAGMM (autoencoder + Gaussian mixture, no time order), LSTM-VAE (LSTM inside a VAE, latent variables not linked over time) (p. 3).
- Short section. No discussion of classic statistical methods or of root cause analysis.

### 3. Preliminaries
- 3.1 Problem: input is a window x_{t-T:t} of M-dimensional points; output is an anomaly score for x_t, then a threshold (p. 3).
- 3.2 Pipeline (Fig. 2, p. 3): preprocessing (standardization + sliding windows of length T+1) -> offline training on a couple of weeks -> POT threshold -> online detection -> interpretation for flagged points. Retrain e.g. weekly or monthly (p. 3).
- 3.3 Background: GRU chosen over LSTM because fewer parameters suit smaller datasets (p. 4). VAE trained with the ELBO (Eq. 1-2). Planar normalizing flow turns a simple Gaussian into a more flexible distribution through K invertible steps (p. 4).

### 4. Design of OmniAnomaly
- 4.1 Architecture (Fig. 3, p. 4): encoder (qnet) GRU reads x_t; its hidden state e_t is concatenated with the previous latent z_{t-1} to give the mean and std of z_t (Eq. 3a-3c); then 20 planar flow steps (Appendix B). Decoder (pnet) links latents with a linear Gaussian state space model, z_t = O(T z_{t-1} + v_t) + eps_t, then a GRU rebuilds x_t (Eq. 4a-4c) (pp. 4-5).
- 4.2 Training: maximize ELBO over windows of length T+1 (Eq. 5, p. 5).
- 4.3 Online detection: score S_t = log p(x_t | z_{t-T:t}). Low score = anomaly (p. 5).
- 4.4 Threshold (POT): fit a generalized Pareto distribution to the low tail of training scores; two knobs, "low quantile" (e.g. under 7%) and q (e.g. 1e-4) (Eq. 6-7, p. 5).
- 4.5 Interpretation: since the output Gaussian is diagonal, the score splits into a sum of per-metric scores (Eq. 8, p. 6). Sort metrics by their score; the lowest are shown to operators "and hopefully the top few dimensions can provide sufficient clues" (p. 6).

### 5. Evaluation
- 5.1 Datasets: SMD, SMAP, MSL (details in Appendix A). Metrics: precision, recall, F1 (p. 6).
- F1 uses each method's own threshold rule. F1best enumerates all thresholds and keeps the best one (p. 6). This uses test labels to choose the threshold, so it is an upper bound, not a real-world score.
- **Point-adjust** (p. 6): if any one point inside a labelled anomaly segment is flagged, the whole segment counts as detected (all its points become true positives). Points outside segments are scored normally. Borrowed from Donut [24]. Justified as "It is acceptable if an alert for anomalies is triggered within any subset of a ground truth anomaly segment" (p. 6). No delay limit is mentioned here, so a flag at the very end of a long segment still counts.
- 5.2.1 vs baselines (Table 2, p. 7; Fig. 4, p. 6): OmniAnomaly best on MSL and SMD, second on SMAP (LSTM-NDT 0.8905 vs 0.8434). Donut adapted to multivariate by a rule "at least M' metrics anomalous"; best M' found by enumeration was 1, 10, 5 for SMAP, MSL, SMD (p. 6), which is again tuned on test labels.
- Explanations of baseline failures are post hoc stories: LSTM-NDT is prediction-based and some series (TCP retransmissions) are unpredictable; EncDec-AD's final hidden state cannot hold long, wide input; DAGMM has no time order; LSTM-VAE does not link latents (p. 7).
- 5.2.2 Ablation (Fig. 5, p. 7; Table 3, p. 8): C1 swap GRU for RNN or LSTM; C2 link latents only in qnet, only in pnet, or in neither; C3 no planar flow; C4 POT vs F1best. All C1-C3 compared on F1best.
- 5.2.3 Interpretation (p. 8): new metric HitRate@P%: of the |GT| truly faulty metrics, how many appear in the top floor(P% x |GT|) of the ranked list. Toy: ranked {2,3,6,1,5,4}, truth {2,6} gives 0.5 at 100% and 1.0 at 150%. Only SMD has per-metric ground truth. OmniAnomaly: HitRate@100% = 0.8002, @150% = 0.8919. LSTM-VAE with the same method: 0.5046 and 0.6239.

### 6. Discussion
- 6.1 Fig. 6 (p. 8): 3-D latent space of SMD. Anomalous points overlap normal points. Setting one normal point to all zeros (a change of 385,069 standard deviations) moves its latent only a little. The authors read this as "the latent stays normal, so reconstruction of an anomaly is poor", which is how the score works.
- 6.2 Lessons (p. 9): mix stochastic and deterministic models; link the latent variables; allow non-Gaussian latents. For detection: reconstruction beats prediction because real series can be unpredictable; good latent representations matter most; reconstruction-based stochastic models allow per-metric interpretation.

### 7. Conclusion and Acknowledgment
- Repeats claims (p. 9). No limitations or threats-to-validity section. No future work section.

### Appendix A. Datasets
- SMAP and MSL from NASA [6], with given train/test splits and labelled test anomalies (p. 10).
- SMD: 5 weeks from a large Internet company; first half train, second half test; anomalies and their anomalous dimensions "labeled by domain experts based on incident reports" (p. 10).
- All 1-minute sampling (p. 10). Table 4 below.

### Appendix B. Hyper-parameters
- Window 100 (T+1), GRU and dense 500 units, latent dimension 3, planar flow length 20, batch 50, 20 epochs with early stopping, Adam lr 1e-3, gradient clipping 10.0, L2 1e-4, 30% of train held out for validation (p. 10).
- POT: q = 1e-4 everywhere, but low quantile set per dataset: 0.07 SMAP, 0.01 MSL, and 0.0001, 0.0025, 0.005 for "three subsets of SMD" (p. 10). How these were picked is not said.
- One GTX 1080 Ti 11 GB. Training time per epoch: about 48 min SMAP, 11 min MSL, 87 min SMD (p. 10). So 20 epochs on SMD is up to about 29 hours.

### Appendix C. z-space dimension
- Fig. 7 (p. 10): F1best flat for latent dimension 3 to 32 on all three datasets; SMAP drops to about 0.69 at dimension 1-2. They choose 3 "empirically" (p. 10).

## Tables and figures explained

- **Table 2 (p. 7), main result, point-adjusted, each method's own threshold.**

  | Method | SMAP F1 | MSL F1 | SMD F1 | Total P / R / F1 |
  | --- | --- | --- | --- | --- |
  | LSTM-NDT | 0.8905 | 0.5640 | 0.6037 | 0.7598 / 0.7794 / 0.7694 |
  | DAGMM | 0.7105 | 0.7007 | 0.7094 | 0.5835 / 0.9042 / 0.7093 |
  | LSTM-VAE | 0.7298 | 0.6780 | 0.7842 | 0.7782 / 0.7075 / 0.7411 |
  | OmniAnomaly | 0.8434 | 0.8989 | 0.8857 | 0.7797 / 0.9586 / 0.8599 |

  Meaning: OmniAnomaly's gain comes mostly from recall (0.96 on Total), not precision (0.78, about the same as LSTM-NDT and LSTM-VAE). With point-adjust, high recall is cheap: one hit per segment makes the whole segment correct. So the "+0.09 F1" is largely "hits at least one point in more segments". It is also the only method that is never below 0.84 on any dataset, which is the "robustness" claim (p. 6). Baselines swing a lot (LSTM-NDT 0.89 on SMAP but 0.56 on MSL).
  
  Check I did: the LSTM-VAE SMD row does not add up. P 0.7922 and R 0.7075 give F1 about 0.7475, not the printed 0.7842. Its SMD recall (0.7075) is also identical to its Total recall, which looks like a copy error. Other rows I checked (OmniAnomaly Total, LSTM-VAE Total) are consistent.

- **Fig. 4 (p. 6), F1best of all six methods, viewed as image.** Bars are small; my readings are approximate. Total: all baselines around 0.78-0.80, OmniAnomaly about 0.89 (text gives 0.8871 vs 0.8012 for LSTM-NDT, p. 6). SMD: OmniAnomaly about 0.96, others about 0.69-0.80. MSL: DAGMM looks about 0.86, close to OmniAnomaly's about 0.90. That does not fit the claim "no significant difference between their F1 and F1best" (p. 6), since DAGMM's MSL F1 in Table 2 is 0.7007. I am not fully sure of the bar height; flag as "to verify".

- **Fig. 5 (p. 7), ablation, F1best, viewed as image.** On SMD the full model (~0.96) is clearly above "C2-no z connected" (~0.75) and C2-pnet (~0.83). On SMAP the variants drop to roughly 0.70-0.83 vs 0.85. On MSL all variants sit around 0.89-0.90, so the components barely matter there; the authors admit this (MSL is "easy" with one-hot data, p. 8). So the evidence that each part helps comes mainly from SMAP and SMD. One run each, no error bars.

- **Table 3 (p. 8), POT threshold vs best threshold.** F1 with POT: 0.8434 / 0.8989 / 0.8857; F1best: 0.8535 / 0.9014 / 0.9620 (SMAP / MSL / SMD). The gap is small on SMAP and MSL (0.010, 0.0025) but 0.077 on SMD. The text says the gap is "0.003~0.077" (p. 8). So automatic thresholding loses almost 8 points on the server dataset, the one closest to our domain. And the POT low-quantile knob itself was set per dataset and per SMD subset (p. 10).

- **Table 4 (p. 10), datasets.** SMAP: 55 entities, 25 dims, train 135,183, test 427,617, anomaly ratio 13.13%. MSL: 27, 55, 58,317, 73,729, 10.72%. SMD: 28, 38, 708,405, 708,420, 4.16%. Meaning: SMAP and MSL have very high anomaly ratios (one point in 8-10 is anomalous), and long segments; with point-adjust this makes high F1 easy. SMD is lower at 4.16%.

- **Interpretation numbers (p. 8).** HitRate@100% 0.80 means: if a true anomaly involves 5 metrics, on average 4 of them are in the model's top 5. LSTM-VAE gets about 2.5 of 5 (0.50). Only SMD, only detected anomalies (so misses are not counted), one run.

- **Fig. 6 (p. 8) and Fig. 7 (p. 10)** viewed as images; described in sections 6.1 and Appendix C above. Fig. 6 is a qualitative picture, not a result.

## Key findings to cite (with page numbers)

- OmniAnomaly F1 0.8599 on the union of SMAP, MSL, SMD vs 0.7694 for LSTM-NDT (Table 2, p. 7).
- F1best 0.8871 vs 0.8012 for LSTM-NDT on Total (p. 6).
- Precision and recall above 0.74 on all three datasets, which no baseline achieves (p. 6).
- POT automatic threshold loses 0.003 to 0.077 F1 vs the best threshold (Table 3, p. 8).
- Per-metric interpretation on SMD: HitRate@100% 0.8002, HitRate@150% 0.8919; LSTM-VAE 0.5046 and 0.6239 (p. 8).
- SMD: 28 machines, 38 metrics, 5 weeks, 1-minute, anomaly ratio 4.16%, labels from incident reports by domain experts (p. 10).
- Evaluation uses point-adjust from Donut [24] (p. 6).

## Quotable sentences

> "It is acceptable if an alert for anomalies is triggered within any subset of a ground truth anomaly segment. Thus, a point-adjust approach was proposed by [24] to calculate the performance." (p. 6)

> "In case a model gives no specific way to select thresholds, or we want to calculate a model's best F1 in theory, we enumerate all possible anomaly thresholds to search for the best F1, denoted as F1best" (p. 6)

> "In practice, when manually checking and troubleshooting entity anomalies, operators typically look for the top few individual metrics that deviate from historical patterns the most." (p. 2)

> "The ordered list is presented to the operators as the anomaly interpretation, and hopefully the top few dimensions can provide sufficient clues for operators to understand and troubleshoot the detected entity anomaly." (p. 6)

> "Anomalies and their anomalous dimensions in SMD testing set have been labeled by domain experts based on incident reports." (p. 10)

## Methodology weaknesses and things glossed over

- **Point-adjust inflates scores.** One flagged point turns a whole segment into true positives. With SMAP/MSL anomaly ratios of 13% and 11% (p. 10), long segments reward any detector that fires once. The paper gives no non-adjusted numbers, so we cannot see the raw point-wise skill. (Outside this paper: later work, e.g. Kim et al., AAAI 2022, showed that even random scores can look strong under point-adjust. To verify the exact reference before citing.)
- **Thresholds chosen with test labels.** F1best enumerates thresholds on the test set (p. 6); Donut's M' was found by enumeration (p. 6); POT low quantiles were set per dataset and per SMD subset with no stated procedure (p. 10). This is label leakage into the reported scores. There is no held-out tuning set for these choices.
- **One run, no variance.** No seeds, repeats, confidence intervals or significance tests, although the abstract says "significantly outperforming" (p. 1). A VAE with sampling is random; differences like 0.8434 vs 0.8905 may or may not be stable.
- **Baselines tuning not described.** We are not told how baseline hyper-parameters were set or whether they got the same effort.
- **Arithmetic inconsistency** in the LSTM-VAE SMD row of Table 2 (F1 does not match P and R) (p. 7). Small, but it lowers trust in the table.
- **"Total dataset"** is called the union of three datasets (p. 6), but it is not explained how P/R/F1 are pooled (per point? per entity? averaged?).
- **Interpretation evaluated only on SMD and only on detected anomalies** (p. 8). Missed anomalies are not in HitRate, so a detector that finds only easy cases looks better. The metric is self-defined.
- **SMD labels** come from incident reports "by domain experts" (p. 10), with no agreement measure or description of how segment boundaries were set.
- **One model per entity?** The paper says SMD has "three subsets" (p. 10) but does not clearly say whether a model is trained per machine or per dataset. Not explained.
- **Interpretation is not root cause.** The ranked metric list shows where the symptom is biggest, not why. The paper says "hopefully" it gives clues (p. 6). No study with operators.
- No threats-to-validity or limitations section at all.

## Open questions the paper leaves

- How much of the F1 survives without point-adjust, or with a delay limit? Our work can report both strict and adjusted scores for any detection step we have.
- Does the top-ranked metric actually point to the root cause, or just to the loudest symptom? Our labelled runs have a known injected cause, so we could test "top deviating metric vs true cause" directly. This is a nice gap our blueprints address.
- Would kernel-level signals (scheduler, syscalls, lock waits) separate anomalies that 1-minute metrics blur? 1-minute sampling hides short events. Our kernel traces could show that.
- How stable are the results across seeds? Not answerable by us unless we rerun it.
- How to choose thresholds without test labels? Our frozen dev/test protocol is one answer for our setting.

## How we can use it

- **Related-work sentence (draft):** "Metric-based detectors such as OmniAnomaly (Su et al., 2019) learn normal patterns of multivariate metrics and flag points they reconstruct poorly; they can rank which metrics deviate most, but they do not name the cause or the mechanism behind it. Our blueprints start from the kernel trace and end with a named root cause and a decision rule."
- **Encoding expert knowledge:** OmniAnomaly encodes no explicit expert knowledge. Its "interpretation" copies one operator habit (look at the top deviating metrics, p. 2) as a sorting step. Our blueprints write down the whole procedure (cause, mechanism, signal, decision rule, limits). This is a clear contrast for the intro.
- **Data/modality:** metrics only, 1-minute resolution (p. 10). No logs, no app traces, no kernel traces. We use kernel traces at event resolution.
- **Evaluation contrast:** they tune thresholds on test labels and use point-adjust, single run. We have a frozen dev/test split and a held-out test set, which we can point to as stronger practice. We should avoid point-adjust-style credit in our own scoring, or report it alongside a strict version.
- **Method to borrow:** HitRate@P% (p. 8) is a simple way to score a ranked list of suspect items against a ground-truth set. We could reuse it if the agent or selector outputs a ranked list (e.g. ranked blueprints or ranked suspect threads/containers). The POT idea (fit the tail of normal scores to set a threshold without labels) could serve a tools-only detector threshold.
- **Compare with our results:** not directly comparable (detection vs RCA, different data). Only use it to position the task.
- **Threats a reviewer could raise from it:** "Why not first run a metric anomaly detector like OmniAnomaly, then the agent?" Answer: our task assumes a known problem window; detection is a different step. Also "Your scores may be inflated like point-adjust": make sure our credit rules are strict and written before the test run.
- **Weakness or reviewer comment of ours it helps fix:** to verify against PLAN.md ids (none checked here).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Real link on the **observability data** side: SMD is server metrics (CPU, memory, TCP, disk) from production, the kind of KPIs our metrics modality also has (p. 1, p. 10).
- Link to **RCA**: its per-metric ranking is a weak form of localization ("which metric"), which is the step before what our blueprints do ("which mechanism"). Useful as the baseline idea that the field had before agentic RCA.
- No kernel tracing and no agents in this paper.

## To verify

- Exact proceedings page range 2828-2837 is read from the page footers (pp. 1-10); confirm in ACM DL.
- Fig. 4 bar heights are my approximate readings from a small image (DAGMM on MSL looks about 0.86, which conflicts with the "no significant difference" claim on p. 6).
- Whether a model is trained per entity (per machine) or per dataset; the paper does not say clearly.
- Reference for the later point-adjust critique (Kim et al., "Towards a Rigorous Evaluation of Time-series Anomaly Detection", AAAI 2022) is from my knowledge, not this paper; check before citing.
- GitHub link given: https://github.com/smallcowbaby/OmniAnomaly (p. 3). Later the code is usually found under the NetManAIOps organization; check which is current.

## Terms

- Multivariate time series: many metrics recorded at the same time steps for one device, treated as one signal.
- Entity: one monitored device or machine whose metrics are modelled together.
- VAE (variational autoencoder): a neural network that compresses input to a small random code and rebuilds it; badly rebuilt input is suspicious.
- GRU (gated recurrent unit): a recurrent network cell that keeps a memory of earlier time steps, similar to LSTM but smaller.
- Latent variable (z-space): the small hidden code the model uses to describe an input.
- Planar normalizing flow: a chain of simple invertible transforms that lets the hidden code follow a more flexible shape than a plain Gaussian.
- Linear Gaussian state space model: a model where each hidden state is a linear function of the previous one plus Gaussian noise.
- Reconstruction probability: how likely the model thinks the real input is, given its rebuild; low means anomalous.
- ELBO (evidence lower bound): the training objective of a VAE, a lower bound on how well the model explains the data.
- POT (Peaks-Over-Threshold): an extreme value theory method that fits the tail of a score distribution to pick an alarm threshold without labels.
- Extreme value theory (EVT): statistics about the rare extreme values in the tail of a distribution.
- Generalized Pareto distribution: the distribution POT fits to values beyond a starting threshold.
- Point-adjust: a scoring rule where detecting any one point in a true anomaly segment counts the whole segment as detected.
- F1best: the best F1 found by trying every threshold on the test set; an optimistic upper bound.
- HitRate@P%: share of the truly faulty metrics that appear in the top P% x (number of faulty metrics) of a ranked list.
- SMD (Server Machine Dataset): public 5-week, 28-machine, 38-metric server dataset released with this paper.
- SMAP / MSL: two NASA spacecraft telemetry datasets often used as anomaly detection benchmarks.
- Unsupervised anomaly detection: finding anomalies without labelled examples during training.
