# MSoFSAnomaly: failure detection from metrics + traces of "fault-sensitive" microservices

## Citation

- **APA:** Fu, N., Cheng, G., Dai, G., Mei, H., Qiu, X., & Teng, Y. (2025). A failure analysis framework to provide pure anomalous data using multi-source data of fault-sensitive microservices. *The Journal of Systems and Software*, 230, 112513. https://doi.org/10.1016/j.jss.2025.112513
- **In-text:** (Fu et al., 2025)
- **PDF:** `research-docs/papers/blueprint-references/prof-recommendation/2MSoFSAnomaly.pdf`
- **Version:** Published journal version (Elsevier JSS, received 23 Dec 2024, revised 17 Apr 2025, accepted 22 May 2025, online 7 June 2025; p. 1). Page numbers below are the PDF's 1-16, which match the printed article pages 1-16.
- **Cite key:** fu2025msofsanomaly

```bibtex
@article{fu2025msofsanomaly,
  author  = {Fu, Nan and Cheng, Guang and Dai, Guangye and Mei, Hantao and Qiu, Xing and Teng, Yue},
  title   = {A failure analysis framework to provide pure anomalous data using multi-source data of fault-sensitive microservices},
  journal = {The Journal of Systems and Software},
  year    = {2025},
  volume  = {230},
  number  = {},
  pages   = {112513},
  doi     = {10.1016/j.jss.2025.112513}
}
```

First author and year confirmed from p. 1: Nan Fu, 2025. Issue number is not printed (see To verify).

## Why it matters for our paper (2-4 lines)

A recent JSS paper (recommended by the supervisor) on anomaly detection for microservices that argues "not every fault needs every data source": metrics catch CPU faults, traces catch code and network faults (Tables 2, 3, 6). That is the same fault-to-modality idea our StrataTrace dataset and blueprints rest on, but it stops at metrics and app traces and never uses kernel data. Use it in related work (detection before RCA, multi-source data) and in the discussion of why per-fault signal choice matters. It also shows label-window problems ("pseudo-normal" data after a fault) that a reviewer may raise against our run labels.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (unsupervised anomaly / failure detection) |
| Data source | Own Kubernetes testbed: Jaeger traces, cAdvisor + Istio metrics (p. 10). Public Eadro Social Network and Train Ticket data used only for motivation (pp. 1, 6, 10) |
| Scope (country, system, domain) | Benchmark microservices: Online Boutique (11 services), Train Ticket (41 services) (p. 10) |
| Period | Not stated. About 9 h of data per system, estimated from Table 4 (p. 11, my calculation) |
| Sample size (N, unit) | OB: 56 fault injections; TT: 45 fault injections; 1-min samples; 3-min faults (Table 4, p. 11) |
| Main method | Pick leaf ("fault-sensitive") services from the call tree; pick features by mutual information; Transformer reconstructs a window; alarm if reconstruction error > (1 + mu) x max validation loss (pp. 4-9) |
| Evaluation (metric, baseline) | Precision, Recall, FPR; 8 unsupervised baselines (N-Sigma, SPOT, JumpStarter, ADSketch, ServiceAnomaly, MicroHECL-SVM, TraceAnomaly, LSTM-AD) (pp. 10-13) |
| Main finding (one line, with number) | OB: P 97.16%, R 97.85%, FPR 3.10%; TT: P 85.17%, R 80.54%, FPR 8.78% (Table 5, p. 13) |

## Section-by-section notes

### Abstract (p. 1)

- Claim: many methods use all data sources from all services for every fault. Not every fault needs that.
- Claim: "impure" anomalous data (a mix of normal and anomalous points sent to the localizer) hurts root cause localization.
- Proposal: pick fault-sensitive services, link fault types to data sources, use a Transformer to detect failures and hand "pure" anomalous data to a localizer.
- Headline numbers: precision 97.16% / 85.17% and recall 97.85% / 80.54% on the two benchmarks (p. 1).

### 1. Introduction (pp. 1-2)

- The RCA workflow is: extract features, then a detector raises an alert, then a time window of data goes to the localizer (Fig. 1, p. 2).
- Motivation numbers on the public Eadro Social Network metrics: SPOT recall 23%, OmniAnomaly recall 35% (p. 1). So existing detectors miss most faults on that data.
- Window size choice varies a lot: MicroCause takes 4 h before the anomaly, Dycause 280 points after it (pp. 1-2).
- Purity experiment: as purity drops, Grace F1 falls from 90% to 60% and Dycause top-5 falls from 71% to 30% (p. 2). No method, data or purity levels are given for this experiment. It is the main motivation of the paper, so this is a gap.
- Three gaps: (1) services differ in how strongly they show a fault; (2) no per-fault analysis of which data source matters; (3) detectors ignore data distribution, so many false positives when anomalies are rare and continuous (p. 2).
- Logs are left out on purpose: text parsing is costly and slow for fast detection (p. 1).
- Code is public at github.com/FuN312/MSoFSAnomaly (p. 2).

### 2. Background (p. 3)

- Definitions: failure (unexpected deviation in service) vs fault (its cause), citing Notaro et al. 2021 (p. 3).
- Failure analysis = detection plus telling operators which features and services show the anomaly (p. 3).
- Long justification of Transformers over LSTM: attention models links across services and gives an "explicit representation of dependencies" (p. 3). The paper later never uses attention weights for interpretation; it uses reconstruction error per feature (Eq. 8). So this claim is not used.

### 3. Related work (pp. 3-4)

- 3.1: two detector types: those that flag an anomalous moment (M) and those that pick an anomalous period (P) via detector + window. Table 1 lists 12 RCA methods, their data, detector and what they pass to the localizer (p. 4).
- Statistical (SPOT, N-sigma, JumpStarter): light but need per-feature baselines and strong distribution assumptions (p. 3).
- Model-based (ADSketch, ServiceAnomaly): pattern or graph matching; no fault-feature correlation analysis (p. 3).
- Learning-based (LSTM-AD, TraceAnomaly): ignore change between adjacent time points; TraceAnomaly works with balanced data but not with scarce, continuous anomalies (p. 4).
- 3.2: metrics vs traces. Cites Eadro and Nezha: metrics show CPU contention; trace latency shows error returns (p. 4).

### 4.1 Method overview (p. 4)

- Unsupervised: train to reconstruct normal data; at test time, error above a threshold from normal data = anomaly (p. 4).
- Three modules: fault-sensitive service selection, feature exploration, Transformer detection and interpretation (Fig. 2, p. 5).

### 4.2 Fault-sensitive microservices selection (pp. 4-6)

- Build call graph from normal traces, turn it into a call tree by keeping only the deepest path (remove frontend to shipping when frontend to checkout to shipping exists) (Fig. 3, p. 5).
- Four propagation patterns by fault location (leaf / intermediate, called / not called) (Fig. 4, p. 5). Conclusion: faults spread down to leaves, so leaves (services that call no one) are "fault-sensitive" (p. 5). If there is a cycle, add all services in the cycle (p. 6).
- Algorithm 1 is O(n + m), worst case O(N^2) (p. 6).
- Indirect links through shared storage (e.g., s3) break the trace context. They argue this only adds extra services to the selection, so it does not hurt precision (p. 6). This is argued, not tested.
- Check on Eadro TT data (27 business services, 7 h normal, 1 h anomalous, 1-s intervals): 17 selected services (p. 6). Fig. 5 (p. 7) counts how many anomalies each service shows.

### 4.3 Feature exploration (pp. 6-8)

- Faults grouped into resource, program code, network (p. 6).
- 4.3.1 Metrics: 11 K8s metrics scored by mutual information (MI) per fault, averaged over selected services, keep features above the 90th percentile (p. 6). Result in Table 2 (p. 7): resource faults show in MCUR/NCUR (and NRB on OB); network faults show only in MMUR on TT; no metric shows code faults on either system.
- The MI formula is said to range 0 to 1 (p. 6). Plain MI is not bounded by 1. Minor, but a sign of loose method text.
- 4.3.2 Traces: new feature "Span Offset" = child span end time relative to parent span end (Fig. 6, p. 7). Tested with a "version of N-sigma" (p. 7). Table 3 (p. 8) gives recall only. The authors say they "sacrifice the detection precision" in this test (p. 7). So Table 3 recall numbers come with an unknown false-alarm cost.
- Final feature set: MCUR, NCUR, MMUR (metrics) + Span Duration, Span Offset (traces) (p. 8). NRB was effective on OB (Table 2) but is dropped without a reason. MMUR was marked for network faults but is later said to rise with CPU faults (p. 11). Not consistent.
- 4.3.3 Serialization: z-score with training mean and std; impute missing trace features when a service has no calls in a minute (p. 8). Imputation method not stated.
- 4.3.4 Time alignment: keep only points with the same Unix timestamp; metrics every 1 min; traces aggregated per minute (p. 8). Very coarse: one point per minute.

### 4.4 Transformer detection and interpretation (pp. 8-9)

- Token = all features of all selected services at one minute; sliding window W time points; flatten, linear map, learnable 1D position embedding (Eq. 2, p. 8).
- Encoder: 5-head self-attention, MLP, GELU, LayerNorm, residuals (Eqs. 3-4, p. 8). "H represents the number of features" (p. 8), and there are 5 features, so 5 heads.
- Output layer takes the max over the window per (service, feature) (Eq. 5, p. 9). Loss = mean squared gap between reconstruction and window max (Eq. 6, p. 9).
- Threshold: max validation loss val_re; test threshold = val_re + mu * val_re (Eq. 7, p. 9). They add mu because normal test data look different from normal training data, "because anomalies may influence the normal data in the test set" (p. 9). With mu = 11 the threshold is 12 times the largest validation loss. That is a big hand-tuned factor.
- Fig. 8 (p. 10): 2 h of test data. OB: clean gap between normal and abnormal errors. TT: part of the abnormal points sit inside the normal band; the authors admit the model "fails to capture the feature changes associated with this fault" (p. 9).
- Interpretation: per (service, feature) squared gap (Eq. 8), take top-3 (p. 9). This ranks which features moved. It is not root-cause localization, and it is never checked against the injected service.

### 5.1 Experiment setup (pp. 10-11)

- Testbed: 4 cloud servers, 4 cores 2.5 GHz, 16 GB, CentOS 7.6, Kubernetes; Jaeger, cAdvisor, Istio (p. 10).
- Faults: Chaos Mesh stress (CPU), Chaos Mesh request/response delay (network), Chaos Mesh + Hypno (Python) + Failpoint (Go) for code faults (p. 10). TT: 12 random services; OB: 10 of 11 services (all but loadgenerator). Each fault 3 min (p. 10).
- Table 4 (p. 11): OB 56 injections, anomaly ratio 31.11%; TT 45 injections, 23.44%; SN 72 injections, 21.88%, 1-s interval, 2-min faults.
- The text says SN is used "to evaluate failure detection performance" (p. 10), but SN appears only in the intro motivation. No SN result for MSoFSAnomaly.
- Implementation: Python 3.10, server 3.2 GHz, 132 GB, Ubuntu 20.04; split 7:1:2 train/val/test; Adam, lr 0.001, StepLR, batch 32, 100 epochs, W = 3 (p. 10).
- It does not say whether the split is chronological or random, nor whether training data contain the injected faults. With 31% anomalies in OB this matters for an "unsupervised, train on normal" method.

### 5.2-5.3 Baselines and metrics (pp. 10-11)

- 8 baselines listed above. LSTM-AD run in single-modality form (p. 11).
- Metrics: Precision, FPR, Recall on the test set (p. 11). The unit (per minute? per window? per fault event?) is not defined.

### 5.4 RQ1: detection by fault, feature, data (pp. 11-12)

- Overall (Fig. 9, p. 11): numbers as in the headline.
- Why TT is worse: TT normal training data is less tightly clustered; some normal and anomalous points are "incredibly close" (p. 11).
- Per-fault recall (Fig. 10, p. 11). OB: exception code 97.14%, error return 91.43%, network delay 98.75%, CPU contention 97.5%, CPU consumed 100%. TT: 76.69%, 72.22%, 80.88%, 97.14% for the first four. TT has no CPU-consumed bar and no explanation.
- Interpretation heat map (Fig. 11, p. 12) and time plots (Fig. 12, p. 12): see below.
- "Pseudo-normal" data (p. 12): points right after a fault ends still look abnormal (recovery). The authors say flagging them "does not indicate a misclassification". But they still count them as false positives in the metrics, as far as the text shows. Relabelling was not done, so this is an explanation, not a fix.

### 5.5 RQ2: overall vs baselines (pp. 12-13)

- Table 5 and Table 6 (p. 13), explained below.
- 5.5.2: N-Sigma, SPOT, JumpStarter are run per feature per fault-sensitive service (p. 13). So the baselines are fed only the selected services, not their original setup.
- 5.5.3: explanations of why each baseline fails are qualitative (p. 13).

### 5.6 RQ3: efficiency and scalability (pp. 13-14)

- Table 7 (p. 14): test time 0.030 s (OB) / 0.031 s (TT) vs TraceAnomaly 0.516 / 0.8912 s, LSTM-AD 0.499 / 0.884 s, MicroHECL-SVM 0.007 s. "Same size of test data" but the size is not given.
- Fig. 13 (p. 14): performance vs number of services (1 to 28) on TT; levels off after about 15.

### 5.7 RQ4: fault-sensitive services (p. 14)

- 15 selected TT services give similar results to "all" services (Fig. 13). Fig. 14: selected vs other services (p. 14).

### 5.8 RQ5: hyperparameters (pp. 14-15)

- mu from 1 to 13: best at 10-12, set to 11. W from 1 to 4: best at 3 (Fig. 15, p. 15). Done on OB data only. The text does not say which split was used to choose them.

### 6. Discussion (pp. 14-15)

- Future work: adaptive feature choice for other architectures (service mesh, serverless, edge); efficiency at scale; a theory (probabilistic model) for why leaf services are best, which "it does not provide" now (p. 14).
- Threats (p. 15): internal = noisy normal training data; conclusion = threshold and mu; external = only two benchmark systems, 11 and 41 services.

### 7. Conclusion, statements (p. 15)

- Restates claims. Funding: NSFC grant 62172093. **Data availability: "Data will be made available on request."** (p. 15). Code is public, data is not.

## Tables and figures explained

All figures and tables below were looked at as page images.

- **Fig. 1 (p. 2):** workflow cartoon: all-service data, then selected features, then detector, then a failure window that contains "unexpected normal data", then the localizer. No numbers.
- **Table 1 (p. 4):** 12 RCA methods; 10 use metrics only or metrics+traces; most pass a window (4 h, 10 min, 280 points, 30 s, 5 s) to the localizer. Shows how arbitrary window choice is in the field.
- **Fig. 2 (p. 5):** framework diagram. Fig. 3 (p. 5): OB call graph and call tree; leaves are productcatalog, cart, email, payment, shipping, ad, currency, so 7 of 10 business services are selected. That is only a small reduction on OB.
- **Fig. 4 (p. 5):** four propagation patterns (a)-(d). Conceptual only.
- **Fig. 5 (p. 7):** anomaly counts per service on Eadro TT data. Selected services (orange, 17) sit in the middle of the ranking. The top two services, travel (about 940) and food (about 840), are **not** selected (blue). Several unselected ones (travel2, inside-payment, seat, basic) are also in the middle. So the figure does not show that the selected services sense faults best; it shows they sense them roughly as well as the rest. The text says it shows "significant failure sense capabilities" (p. 6), which is an overstatement.
- **Fig. 6 (p. 7):** Span Offset: positive when the parent ends after the child; two negative cases depending on whether the child runs past the parent end.
- **Table 2 (p. 7):** metrics with high MI per fault type. Key message: no metric reflects code faults on either system; network faults have no metric on OB. This supports "metrics alone are blind to code faults".
- **Table 3 (p. 8):** recall of Span Offset / Span Duration / both. OB network delay: Offset 100%, Duration 42.9%, both 100%. OB error return: 0%, 33.3%, 33.3%. OB exception code: 33.3%, 33.3%, 66.7%. TT: both features reach 100% for all three. Meaning: on OB, trace features alone still miss most code faults (only 1 in 3 error returns), so the final model's 91-97% code-fault recall (Fig. 10) must come from combining features and the window model. These recalls were measured with precision deliberately sacrificed (p. 7), so they are an upper bound, not a usable detector score. The percentages (33.3%, 66.7%, 42.9%) suggest only 3 to 7 events per cell; very small samples.
- **Fig. 7 (p. 9):** model diagram: two encoder blocks, two decoder blocks, max output block.
- **Fig. 8 (p. 10):** reconstruction error over 2 h, log scale. OB: normal at about 10^7, abnormal 2x10^7 to 2x10^9, clear gap. TT: normal about 10, abnormal 10 to 3000, with several abnormal points inside the normal band (around minutes 10-20). The OB error scale (10^7) is odd for z-scored inputs and is not explained.
- **Table 4 (p. 11):** datasets. My calculation: OB 56 faults x 3 min = 168 anomalous minutes; at 31.11% that is about 540 minutes (about 9 h) total, about 108 test points at a 20% split, of which about 34 anomalous (about 11 faults). TT: 135 / 0.2344 is about 576 minutes, about 115 test points. So each headline percentage rests on roughly 100 one-minute points and about 10 fault events. One extra error moves precision by about 1-3 points.
- **Fig. 9 (p. 11):** bar chart of the headline numbers (matches Table 5).
- **Fig. 10 (p. 11):** per-fault recall (numbers in 5.4 above). Gap between OB and TT is largest for code faults (error return 91.43% vs 72.22%). On TT about 1 in 4 code faults is missed.
- **Fig. 11 (p. 12):** heat map of how often each (service, feature) is in the top-3 of Eq. 8. OB: "ad" dominates (Offset 156, Duration 152, NCUR 158); MCUR and MMUR are 0 for every OB service; payment is 0 everywhere. TT: "delivery" dominates (Duration 67, MCUR 67, MMUR 60). Meaning: the "interpretation" mostly points at a few noisy services, not at the injected services. "ad" was a fault target only some of the time, yet it is top-3 almost always. The paper says this tells admins to "focus their monitoring" on ad, productcatalog, cart (p. 11), but that is not checked against ground truth. Also MCUR scoring 0 on OB contradicts Table 2, where MCUR was the key OB resource-fault metric.
- **Fig. 12 (p. 12):** averaged features over a 4-h window with detection boxes. OB: ad and productcatalog show the same regular square pulses, lining up with the detected boxes. TT: marked false-negative and false-positive regions. The regular pulses suggest a fixed injection schedule; a periodic schedule could make detection easier than real incidents.
- **Table 5 (p. 13):** main comparison. OB: ours 97.16 / 3.10 / 97.85 (P / FPR / R) vs best baseline LSTM-AD 81.44 / 9.68 / 94.05. So about +16 points precision and one third of the FPR. TT: ours 85.17 / 8.78 / 80.54 vs TraceAnomaly 80.70 / 12.45 / 83.19. On TT the gain is small (+4.5 precision, -3.7 FPR) and recall is **lower** than 6 of 8 baselines (N-Sigma 89.63, JumpStarter 88.24, ServiceAnomaly 91.11, MicroHECL 88.15, LSTM-AD 88.89, TraceAnomaly 83.19). On TT, N-Sigma, JumpStarter and ServiceAnomaly have FPR 80-88%: they flag almost everything, so their precision (21-53%) sits near the 23% anomaly ratio. Those baselines are near chance on TT, which makes "beats all baselines" weaker than it looks.
- **Table 6 (p. 13):** modality ablation. OB: metrics only 50.50 / 76.37 / 71.79; traces only 85.32 / 18.60 / 95.71; both 97.16 / 3.10 / 97.85. TT: metrics only 37.67 / 65.16 / 62.90; traces only 57.64 / 34.56 / 75.11; both 85.17 / 8.78 / 80.54. Meaning: traces carry most of the signal; metrics alone are close to useless (FPR 65-76%), yet adding them to traces cuts FPR by a factor of 4-6. This is the clearest result in the paper and the one most relevant to our modality study. It is still one run each, no variance.
- **Table 7 (p. 14):** test time per method. 0.03 s vs about 0.5-0.9 s for the other deep models. Input size not given; with 1-min data, all of these are far below any real-time limit, so speed is not a real differentiator here.
- **Fig. 13 (p. 14):** TT, number of services 1-28. Precision goes from about 32% (1 service) to about 85% (15), recall from about 45% to about 81%, FPR from about 61% to about 9%; flat after 15, small drop at 28. "All microservices" ends at 28, not 41, without explanation.
- **Fig. 14 (p. 14):** selected services: P about 85, R about 80, FPR about 9 (matches TT). Other services: P about 49, R about 62, FPR about 40. Dataset not named in the caption; looks like TT. The "others" set is not the same size as the selected set, which may explain part of the gap.
- **Fig. 15 (p. 15):** OB tuning. At mu = 11, precision about 99.6%, recall about 99.3%, FPR about 0.4%. At W = 3, precision about 99.6%, recall about 99.3%, FPR about 0.4%. These are **higher than the final OB numbers in Table 5** (97.16 / 97.85 / 3.10). The paper does not explain the gap. If Fig. 15 was measured on the test set, the hyperparameters were tuned on test data.

## Key findings to cite (with page numbers)

- Combining metrics and traces: OB precision 97.16%, recall 97.85%, FPR 3.10%; TT precision 85.17%, recall 80.54%, FPR 8.78% (Table 5, p. 13).
- Metrics alone: OB FPR 76.37%, TT FPR 65.16%; traces alone: OB FPR 18.60%, TT FPR 34.56% (Table 6, p. 13).
- None of 11 K8s metrics reflects program code faults on either system (Table 2, p. 7).
- Detector recall on public SN metrics: SPOT 23%, OmniAnomaly 35% (p. 1).
- Lower data purity: Grace F1 90% to 60%, Dycause top-5 71% to 30% (p. 2).
- Points after a fault window still look abnormal ("pseudo-normal"), a cause of false positives (p. 12).
- Performance levels off at about 15 selected services in TT (p. 14).

## Quotable sentences

> "Not all faults require such comprehensive data." (p. 1)

> "for resource-based faults, such as CPU contention, features from metrics alone are sufficient to reflect the fault. In contrast, for program code faults, such as error returns, metrics alone do not adequately capture the issue." (p. 2)

> "Logs are rarely used in failure detection in the RCA workflow because the complexity of text parsing and high computational costs make them unsuitable for rapid detection." (p. 1)

> "data labeled as normal for a certain period following anomalous events may still exhibit anomalous feature distributions due to the lingering effects of those anomalies." (p. 12)

> "it does not provide a theoretical reasoning for this microservice selection." (p. 14)

## Methodology weaknesses and things glossed over

- **"Pure data for the localizer" is never tested end to end.** No localizer is run on MSoFSAnomaly's output. The core claim of the title rests on the intro experiment (p. 2), which has no setup details.
- **Small test sets.** About 100 one-minute test points and about 10 fault events per system (my estimate from Table 4, p. 11). One run, no seeds, no variance, no confidence intervals, no significance tests.
- **Possible tuning on test data.** mu and W chosen by sweeping test metrics on OB (Fig. 15, p. 15); Fig. 15 values do not match Table 5. Same mu then reused for TT. The threshold factor (12x validation max loss) is large and hand-set.
- **Split and leakage unclear.** 7:1:2 split; not said if chronological; not said whether faults are removed from training (p. 10). With overlapping windows (W = 3) a random split leaks.
- **Unit of evaluation undefined.** Point-wise vs event-wise metrics not stated (p. 11).
- **Pseudo-normal points.** Authors argue their false positives are partly correct (p. 12) but do not relabel or report a corrected score.
- **Fault-sensitive selection evidence is weak.** Fig. 5 shows the two most sensitive services were not selected (p. 7). The cycle and shared-storage cases are argued, not tested (p. 6). OB keeps 7 of 10 services, so the "minimal cost" saving is small there.
- **Feature choice inconsistent.** NRB dropped without reason; MMUR first linked to network faults (Table 2), later to CPU faults (p. 11); MCUR never in OB top-3 (Fig. 11) though Table 2 says it is the OB resource signal.
- **Interpretation not validated.** Top-3 (service, feature) is never compared with the injected service. Counts concentrate on one noisy service per system (Fig. 11).
- **Baselines run in a changed setup.** Statistical baselines run per feature on only the selected services (p. 13). Several baselines are near chance on TT (FPR 80-88%), inflating the win. Baseline hyperparameters not reported.
- **TT missing CPU-consumed bar** in Fig. 10 (p. 11), not explained. **SN dataset** said to be used for evaluation (p. 10) but no SN result.
- **Coarse time:** 1-minute metrics and traces aggregated to a minute (p. 8). 3-minute faults become 3 data points. Short or bursty faults below a minute cannot be seen.
- **Data not public** ("on request", p. 15). Results cannot be checked without the authors.
- **No kernel or OS-level signals at all**; cAdvisor metrics are the lowest level used.

## Open questions the paper leaves

- Does "purer" detector output actually improve a localizer's top-k accuracy? Our work does not run a two-stage detector + localizer, so we cannot answer this directly.
- Which fault types need which modality, measured with variance across many runs? Yes: our StrataTrace runs (1079 labelled runs, 79 problems) and per-family blueprints give a much larger base, and add kernel traces as a fourth source.
- Can code faults that metrics cannot see (Table 2) be seen in kernel traces (syscall errors, futex waits, scheduling)? Our code_* and event-loop blueprints are a partial answer.
- How should labels treat the recovery tail after a fault ("pseudo-normal")? Our run-level labels and fault-state ground truth with exact start/stop times can measure how long the tail lasts per fault family.
- Why do leaf services sense faults best, in theory? Not our question.
- Does the method work at sub-minute resolution or on real production systems? Not answered here; our kernel traces are nanosecond level, so sub-minute behaviour is something we can show.

## How we can use it

- **Related-work sentence (draft):** "Fu et al. (2025) show that the useful data source depends on the fault type: on two benchmarks, no container metric reflected program-code faults, and metrics alone gave false-positive rates of 65-76%, while traces carried most of the detection signal. Their study, like most multi-source work, stops at container metrics and application traces; we add kernel traces and encode the per-fault choice of signal in written blueprints rather than in a learned model."
- **Method to borrow:**
  - Their modality ablation table (Table 6) format: one row per source removed, P / FPR / R. We can report the same for our blueprint tools (kernel-only vs with metrics/traces) where we have it.
  - The "pseudo-normal" idea: measure and report how long after a fault ends our kernel signals stay abnormal, so window labels are defended.
  - Span Offset (child end vs parent end) is a cheap trace feature; a kernel analogue is wakeup-to-run or syscall-exit vs request-end gaps.
- **Compare with our results:** Their claim "metrics suffice for CPU faults, traces needed for code and network faults" is a testable prediction against our pre-registered fault-to-modality catalog (`dataset/preparation/fault_catalog.md`). Where our kernel blueprints catch code faults that metrics miss, it fits their Table 2 and extends it.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why kernel traces when metrics + app traces already give 97% precision?" Answer from this paper itself: those numbers come from about 10 fault events per system, 1-min data, one run, tuning that may use test data, and code-fault recall of 72% on TT (Fig. 10, p. 11). It also shows the field's evaluation habits (single run, no held-out tuning) that our frozen dev/test protocol avoids. No PLAN.md IDs assigned yet (to verify against PLAN.md).
- **Threat a reviewer could raise against us from it:** label windows. If our runs label the whole fault period as anomalous and the after-period as normal, the recovery tail can bias tool scores. We should state how our labels treat the tail. Also: they argue logs are too costly for fast detection (p. 1); we should be ready to argue kernel tracing cost (overhead numbers from the VM).
- **Expert knowledge:** this paper encodes no SOPs, runbooks or written procedures. Its "knowledge" is a structural prior (leaf services sense faults) and an MI-based feature list per fault type, then a learned model. Our blueprints write that per-fault knowledge out as readable rules and tools, and use an LLM agent to apply them.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: direct link. It is a multi-source (metrics + distributed traces) anomaly detection paper on Train Ticket, which is one of our two apps.
- Kernel tracing: no kernel data. The lowest layer is cAdvisor container metrics. Its finding that metrics cannot see code faults (Table 2, p. 7) is a reason to look below the container level, which is where kernel traces sit.
- Agentic RCA: no link. No LLM, no agent; the "interpretation" is a top-3 feature ranking, not root-cause localization.
- Fault-to-modality mapping: strong link to our modality-ablation idea and the fault catalog.

## To verify

- Issue number of JSS volume 230 (not printed on the PDF; article number 112513).
- Whether the public GitHub repo (github.com/FuN312/MSoFSAnomaly, p. 2) includes the data split code (chronological or random).
- Whether Fig. 15 was measured on the validation or test split.
- PLAN.md reviewer IDs this note should map to.

## Terms

- Fault-sensitive microservice: in this paper, a service that calls no other service (a leaf in the call tree), assumed to show downstream effects of faults most clearly.
- Call tree: a tree made from the trace call graph that keeps each service at its deepest call level so its depth in the chain is clear.
- Span Offset: the time gap between when a child span ends and when its parent span ends; can be positive or negative.
- Span Duration: how long one operation (span) in a distributed trace takes.
- Mutual information (MI): a score of how much knowing one variable (a metric) tells you about another (normal vs anomalous).
- Reconstruction error: how far a model's rebuilt copy of the input is from the real input; large error is treated as an anomaly.
- Pure anomalous data: a window passed to a root-cause localizer that contains only abnormal points, no normal ones.
- Pseudo-normal data: points labelled normal (after a fault ends) that still look abnormal because the system is recovering.
- Locally anomalous data: a data layout where anomalies are rare and come in short continuous runs inside long normal periods.
- N-sigma: flag a value as anomalous when it is more than N standard deviations from the normal mean.
- SPOT: a streaming detector that sets thresholds using extreme value theory on past data.
- FPR (false positive rate): share of truly normal points that the detector wrongly flags.
- Chaos Mesh: an open-source Kubernetes tool for injecting faults such as CPU stress and network delay.
- Failpoint / Hypno: tools to inject code-level faults into running Go and Python programs.
- cAdvisor: a container monitoring agent that reports per-container CPU, memory and network use.
