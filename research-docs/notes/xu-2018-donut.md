# Donut: unsupervised anomaly detection on seasonal metrics (KPIs) with a VAE

## Citation

- **APA:** Xu, H., Chen, W., Zhao, N., Li, Z., Bu, J., Li, Z., Liu, Y., Zhao, Y., Pei, D., Feng, Y., Chen, J., Wang, Z., & Qiao, H. (2018). Unsupervised anomaly detection via variational auto-encoder for seasonal KPIs in web applications. In *WWW 2018: The 2018 Web Conference* (Lyon, France). ACM. https://doi.org/10.1145/3178876.3185996
- **In-text:** (Xu et al., 2018)
- **PDF:** `research-docs/papers/claude-recommendations/2018_Unsupervised-Anomaly-Detection-via-Variational-Auto-Encoder-for-Season.pdf`
- **Version:** arXiv preprint 1802.03903v1 (12 Feb 2018), which carries the WWW 2018 camera-ready header and CC BY 4.0 notice (p. 1). Page numbers in these notes are the PDF's pages 1-12. The page numbers in the ACM proceedings are different (they are not printed in this PDF).
- **Cite key:** xu2018donut

```bibtex
@inproceedings{xu2018donut,
  author    = {Xu, Haowen and Chen, Wenxiao and Zhao, Nengwen and Li, Zeyan and Bu, Jiahao and Li, Zhihan and Liu, Ying and Zhao, Youjian and Pei, Dan and Feng, Yang and Chen, Jie and Wang, Zhaogang and Qiao, Honglin},
  title     = {Unsupervised Anomaly Detection via Variational Auto-Encoder for Seasonal KPIs in Web Applications},
  booktitle = {WWW 2018: The 2018 Web Conference},
  year      = {2018},
  pages     = {},
  publisher = {ACM},
  doi       = {10.1145/3178876.3185996}
}
```

First author and year confirmed from p. 1: Haowen Xu, 2018. Authors from Tsinghua University and Alibaba Group; Dan Pei is the corresponding author (p. 1). Code: github.com/korepwx/donut (p. 1, footnote 1).

## Why it matters for our paper (2-4 lines)

Donut is the classic learned "metric baseline": it learns what a normal KPI curve looks like from months of history, then scores each new point by how badly it fits. It answers "is this minute abnormal?" on one metric. It does not answer "why". Our blueprints compare a fault run's kernel-trace signal against a normal run with an explicit rule. Use it in related work (detection on metrics, before RCA) and to answer a reviewer who asks "why not a learned anomaly detector as baseline or first stage?". Its evaluation choices (best F-score with an oracle threshold, point-adjusted segments) are also a warning for how we report our own numbers.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (unsupervised anomaly detection on univariate time series) |
| Data source | 18 business KPIs from "a large Internet company" (Alibaba co-authors); 3 used: A, B, C (p. 5) |
| Scope (country, system, domain) | Web applications; business KPIs (page views, online users, orders) with daily/weekly seasonality (pp. 1-2) |
| Period | Not stated as dates. Each KPI has about 285k-318k one-minute points, so roughly 198-220 days (Table 1, p. 5; my calculation) |
| Sample size (N, unit) | 3 KPIs; 296,460 / 317,522 / 285,120 points; anomaly points 0.41% / 0.59% / 1.54% (Table 1, p. 5) |
| Main method | VAE on sliding windows (W = 120 min); anomaly score = "reconstruction probability" of the last point; three additions: modified ELBO, missing data injection, MCMC imputation (pp. 3-5) |
| Evaluation (metric, baseline) | AUC, best F-score (oracle threshold), alert delay; point-adjusted segment metric; baselines: Opprentice (supervised random forest ensemble), plain VAE, Donut-Prior; 0% / 10% / 100% labels; 10 repeats (pp. 5-7) |
| Main finding (one line, with number) | Unsupervised Donut reaches best F-score 0.75-0.9, above supervised Opprentice in all cases (pp. 1, 7) |

## Section-by-section notes

### Abstract (p. 1)

- Large Internet companies watch KPIs (page views, online users, orders) to catch anomalies and start troubleshooting (p. 1).
- Seasonal KPIs with varied shapes and data quality are hard, "especially without labels" (p. 1).
- Donut is an unsupervised detector based on a variational auto-encoder (VAE). Best F-scores 0.75 to 0.9 on KPIs from "a top global Internet company" (p. 1).
- Claim: first VAE-based detector with a theoretical explanation, via a kernel density estimation (KDE) reading of the reconstruction score (p. 1).

### 1. Introduction (p. 1)

- Focus is business KPIs. They follow user behaviour, so they repeat daily and weekly (p. 1).
- Earlier methods suffer from: picking an algorithm and tuning it per KPI, needing many labels, weak accuracy, or no theory (p. 1).
- Three contributions (p. 1):
  - Three techniques: Modified ELBO (M-ELBO) and Missing Data Injection in training, MCMC Imputation in detection.
  - Finding: a VAE for anomaly detection should be trained on normal AND abnormal data, "contrary to common intuition".
  - KDE interpretation in latent space plus a "time gradient" effect that explains why it works on seasonal KPIs.

### 2. Background and Problem (pp. 1-3)

**2.1 Context (pp. 1-2).**
- The KPIs are "seasonal KPIs with local variations": same daily shape, but each day a bit different; also possible slow trends (pp. 1-2).
- Noise is assumed independent zero-mean Gaussian at each point (p. 2).
- "Normal pattern" = seasonal shape with local variations + noise statistics (p. 2).
- Wording: "anomalies" are points that break the normal pattern (spikes, dips). "Abnormal" means anomalies plus missing points (p. 2).
- Missing points are recorded as null, so they are easy to find; the target is anomalies (p. 2).
- Labels exist only "anecdotally", from operators handling incidents; far too few for supervised learning (p. 2).
- Task: for each time t, given the last T points, output a score for "anomaly at t". Operators pick a threshold (p. 2).

**2.2 Previous work (p. 2).**
- Classic statistical detectors (Holt-Winters, ARIMA, wavelets, Kalman, etc.) need an expert to pick and tune per KPI. Simple ensembles do not help much (p. 2).
- Supervised ensembles (EGADS, Opprentice) use scores of classic detectors as features and operator feedback as labels. They need many good labels and are costly to run (p. 2).
- Unsupervised methods (one-class SVM, clustering, KDE, VAE, VRNN) learn the normal region and measure distance from it (p. 2).
- The earlier VAE detector [2] (An and Cho, 2015) was not built for time series and assumes clean training data. VRNN [36] was slow to train and weak in their tests (p. 2). No numbers are shown for the VRNN claim.

**2.3 Problem statement (p. 2).** An unsupervised detector based on deep generative models, with a theoretical explanation, that can also use occasional labels (p. 2).

**2.4 VAE background (p. 3).**
- A VAE has a hidden variable z (prior N(0, I)) and the observed x. A decoder network gives p(x|z). An encoder network approximates the posterior q(z|x) (p. 3, Fig 2).
- Trained with SGVB by maximising the ELBO (Eqn 1). Expectations are estimated by Monte Carlo sampling (Eqn 2) (p. 3).

### 3. Architecture (pp. 3-5)

**Overall (p. 3, Fig 3).** Data preparation (standardise, fill missing with zero, sliding window), training (M-ELBO, missing data injection), detection (MCMC imputation).

**3.1 Network structure (pp. 3-4).**
- VAE is not a sequence model, so each point x_t is represented by the window of the last W points (p. 3).
- Both p(x|z) and q(z|x) are diagonal Gaussians; z has K dimensions (p. 3).
- Standard deviations come from SoftPlus + small epsilon, not from a log-sigma layer. Reason: local variation is so small that sigma goes near zero and log-sigma blows up numerically (p. 4).
- Plain fully connected hidden layers on purpose, to keep the model easy to analyse (p. 4).

**3.2 Training (p. 4).**
- SGVB with one sample (L = 1), reparameterisation trick, shuffled windows, large mini-batches for stability (p. 4).
- They refuse to impute missing/labelled-anomalous points before training: "training a generative model with data generated by another algorithm is quite absurd" (p. 4). Missing points are set to zero instead.
- **M-ELBO (Eqn 3, p. 4):** the reconstruction term only counts points marked normal (alpha_w = 1). The prior term is scaled by beta = share of normal points in the window. With no labels, only missing points are masked.
- In plain words: the model still sees windows that contain bad points, but it is only graded on rebuilding the good points. So it learns to "look past" anomalies.
- The alternative (drop every window that contains a bad point) is said to be worse; shown in Sec 4.5 (p. 4).
- **Missing data injection (p. 4):** before each epoch, set a ratio lambda of normal points to zero as if missing. This is data augmentation that strengthens M-ELBO.

**3.3 Detection (pp. 4-5).**
- Score = "reconstruction probability" E_q(z|x)[log p(x|z)], following [2] (p. 4). Sampling from the prior instead "does not work well enough in practice" (p. 4).
- **MCMC imputation (p. 5, Fig 5):** for known missing points in a test window, repeat M times: encode, decode, replace only the missing values by the reconstruction. This pulls z back toward the normal pattern. It cannot be used for anomalies, because their positions are unknown (p. 5).
- Only the score for the LAST point in the window is used, so alerts come as early as possible (p. 5). Delaying the decision to use more scores is left as future work (p. 5).

### 4. Evaluation (pp. 5-8)

**4.1 Datasets (p. 5).**
- 18 "well-maintained" KPIs obtained; 3 chosen (A, B, C) by noise level using Fig 6 (mean absolute step after standardising): A smooth, B medium, C noisy (p. 5).
- Split 49% train / 21% validation / 30% test (p. 5).
- Operators labelled "all the anomalies" in these three KPIs, treated as full ground truth (p. 5).
- Table 1 (p. 5): about 300k one-minute points each. Anomaly points 0.41% (A), 0.59% (B), 1.54% (C). With W = 120, about 6-7% of windows contain at least one anomaly or missing point. So even a rare anomaly "pollutes" many windows. This is why M-ELBO matters.

**4.2 Performance metrics (pp. 5-6).**
- Outputs at missing points are ignored (p. 5).
- **Best F-score:** try every threshold on the test set and keep the best F-score (p. 5). The authors say it is "the best possible performance of a model on a particular testing set, given an optimal global threshold" (p. 5). So it is an upper bound, not what an operator would get.
- **Point-adjust rule (pp. 5-6, Fig 7):** if any point of a true anomaly segment crosses the threshold, the whole segment counts as detected. Points outside segments count as usual.
- **Alert delay:** time from segment start to first detected point (p. 6).

**4.3 Experiment setup (p. 6).**
- W = 120 (2 hours). Small W cannot see the pattern; big W overfits because parameters grow with W (p. 6).
- K = 3 for B and C (easy to visualise and "luckily" works), K = 8 for A because "3 is too small" (p. 6). It is not said which data showed 3 was too small.
- Two ReLU layers of 100 units each in encoder and decoder. No exhaustive structure search (p. 6).
- Other settings: epsilon 1e-4, injection ratio 0.01, MCMC M = 10, L = 1024 samples at test, batch 256, 250 epochs, Adam lr 1e-3 times 0.75 every 10 epochs, L2 1e-3, gradient clip 10 (p. 6).
- Label settings: 0% (all labels ignored), 10% (whole anomaly segments dropped at random, weighted by length, until 10% remain), 100% (p. 6). Dropping whole segments, not single points, is to avoid leakage between neighbouring points (p. 6). Down-sampling done 10 times, giving 10 repeats (p. 6).

**4.4 Overall performance (pp. 6-7, Fig 8).**
- Baselines (p. 6): Opprentice (random forest over 14 classic detectors with 133 configurations, so a proxy for the "upper bound" of classic detectors); a VAE baseline with the same network but no Donut techniques and with all abnormal windows dropped from training; Donut-Prior (score sampled from the prior).
- Unsupervised Donut best F-score 0.75 to 0.9, better than supervised Opprentice "in all cases" (p. 7).
- With 10% labels, Opprentice drops heavily on A and B; stays acceptable on C, which has many more anomalies (p. 7).
- Odd result: on C, Donut's best F-score with 100% labels is slightly worse than with 10%; same for AUC on B and C (p. 7). Explained later as an optimisation issue (Sec 5.4).
- Donut beats the VAE baseline by a lot on A and B, little on C. Explanation: windows with an anomaly inside hurt the baseline; and on a smooth KPI the same anomaly looks bigger (p. 7).
- Donut-Prior is much worse (p. 7).
- Alert delays of Donut, Opprentice and the VAE baseline are "acceptable"; Donut-Prior's are not (p. 7).

**4.5 Effects of Donut techniques (p. 7, Fig 9).**
- The text says "In Fig 10" but the ablation is Fig 9 (p. 7). A small error in the paper.
- M-ELBO alone gives most of the gain over the VAE baseline (p. 7).
- Key message, in bold in the paper: do not train a VAE detector on normal data only (p. 7).
- Missing data injection: small gain; slightly worse than M-ELBO alone at 0% labels on B and C. They think it needs more epochs but kept epochs equal and "leaving the result as it is" (p. 7).
- MCMC: big gain only in some cases, but "never harms" (p. 7).
- Recommendation: use all three (p. 7).

**4.6 Impact of K (pp. 7-8, Fig 10).**
- Too small K underfits or gets stuck; too large K makes it hard to find a good posterior (p. 7).
- Choosing K without labels is left as future work (p. 7).
- Fig 10 uses the TEST set, so it cannot be used to pick K; it only shows the chosen 8, 3, 3 are "quite good" (p. 8).
- Best K: 5 for A, 4 for B, 3 for C. F-score does not drop much up to K = 21. Smoother KPIs seem to need larger K (p. 8).
- Suggested K: 5 to 10 for similar KPIs (p. 8).

### 5. Analysis (pp. 8-10)

**5.1 KDE interpretation (p. 8).**
- E_q[p(x|z)] is "not a well-defined probability", so earlier VAE detectors had no probabilistic meaning (p. 8).
- "Time gradient": windows close in time map to nearby z, so z samples coloured by time of day form a smooth ring (Fig 11a, p. 8). The cause is similar shape, not time itself; Donut sees no time stamps (p. 8).
- For a partially abnormal window, the small latent space keeps only the overall shape, so q(z|x) lands near the normal version of the window (p. 8).
- Main claim (bold, p. 8): the reconstruction probability is a weighted kernel density estimate, with q(z|x) as weights and log p(x|z) as kernels.
- So: Donut asks "which normal pattern does this window resemble?", then "how well does this window fit that pattern?". Sampling from the prior mixes kernels of all patterns, which explains why Donut-Prior fails (p. 8).

**5.2 Finding good posteriors for abnormal x (pp. 8-9).**
- M-ELBO trains the encoder directly to find the right normal pattern in a damaged window; injection amplifies it; MCMC improves it at test time (p. 8, Fig 14).
- Limit: too many anomalies in the window and Donut fails to find a good posterior (p. 9). For long anomalies, only the first few minutes of scores are reliable. Authors say that is enough, since later alerts are filtered anyway (p. 9, footnote 5).

**5.3 Causes of time gradient (pp. 9-10).**
- ELBO split into three terms (Eqn 4, p. 9): reconstruction (pushes different shapes apart), prior (squeezes toward N(0, I)), entropy (makes each posterior spread out).
- The balance of these, plus random start and SGVB, produces the time ring (pp. 9-10, Fig 15). No term pulls similar windows together directly (p. 10).
- Learning rate decay is "very important" to stabilise the layout (p. 10).

**5.4 Sub-optimal equilibrium (p. 10).**
- Sometimes one time region cuts another in two in latent space and training gets stuck (Fig 16b). Final F-score 0.826 versus 0.871 for a good run on B (p. 10, Fig 16 caption).
- Fig 17: validation loss rises soon after the split, so it overfits (p. 10).
- Unlabelled anomalies make training noisier, which can knock the model out of a bad layout; early stopping keeps the best. This is their reason why 100% labels sometimes score lower than 10% (p. 10). Larger K should make this rarer (p. 10). This is a hypothesis, not tested.

### 6. Discussion (pp. 10-11)

**6.1 Broader implications (pp. 10-11).**
- Reconstruction is needed: z for an abnormal window may look normal, because the compression drops the abnormal part (p. 10). They suspect PCA-based detection could also become less sensitive to the number of components if it scored reconstructions (p. 10). Not tested.
- KDE interpretation and the three techniques may help other deep generative detectors (p. 10).
- Time gradient may also help similar-curve search (pp. 10-11).

**6.2 Future work (p. 11).**
- How to choose K (p. 11).
- How to choose the threshold, "quite difficult", especially without labels (p. 11). The paper does not choose one at all.
- Seq2seq RNN instead of fully connected layers for bigger windows (p. 11).

### 7. Conclusion and acknowledgements (p. 11)

- Repeats: best F-score 0.75 to 0.90; reconstruction is needed for dimension-reduction detectors; generative detectors should train on normal and abnormal data (p. 11).
- Funded by NSFC and Alibaba Innovative Research (p. 11).

### References (pp. 11-12)

41 references. Useful ones for us: Opprentice [25] (same group, IMC 2015), EGADS [21], NAB metric [22], An and Cho VAE [2], PCA traffic anomaly work [19, 20, 33].

## Tables and figures explained

All figures and Table 1 were looked at as page images (pages 2, 3, 5-10). Bar values below are read by eye from the charts, so they are approximate.

- **Fig 1 (p. 2).** 2.5 days of A, B, C. A is a clean, smooth double hump per day; B is smooth with many missing points (orange); C is noisy. Shows what "seasonal with local variation" means.
- **Fig 6 (p. 5).** CDF of the mean absolute step of the 18 KPIs. A sits near 0.007, B near 0.018, C near 0.08. Most KPIs are between A and B, so C is an outlier for noise. The choice of 3 from 18 is by noise, but the other 15 KPIs are never evaluated.
- **Table 1 (p. 5).** About 300k points per KPI; anomalies 0.41%-1.54%; but 6.07%-6.90% of 120-minute windows contain an abnormal point. Meaning: very rare bad points touch about one window in 15.
- **Fig 7 (p. 6).** Toy example of point-adjust. Point-wise, one alert in the first segment becomes three detected points after adjustment; precision 0.6, recall 0.5. Meaning: a single hit inside a long segment is rewarded as if the whole segment was caught.
- **Fig 8 (p. 6).** Main result. Best F-score, Donut (red): A about 0.75-0.78, B about 0.91-0.93, C about 0.75-0.79 across label levels. Opprentice (blue): A about 0.3 at 10% and 0.63 at 100%; B about 0.72 and 0.80; C about 0.70 and 0.68. VAE baseline (green): A about 0.15-0.42, B about 0.4-0.65, C about 0.73-0.77. Donut-Prior (purple): A near 0.1, B and C about 0.45-0.55. Alert delay: A under about 5 minutes for all but Donut-Prior; B and C about 10-12 minutes for Donut; Donut-Prior about 20-40 minutes. Meaning: on the smooth KPI A, Donut doubles the F-score of a fully supervised ensemble with 10% labels; on noisy C, a plain VAE is already as good as Donut. Error bars (10 repeats) are small for Donut, large for Opprentice at 10%.
- **Fig 9 (p. 7).** Ablation. On A and B, M-ELBO alone moves best F-score from about 0.15-0.65 (VAE baseline) to about 0.7-0.92. Adding injection and MCMC adds only a few hundredths. On C all five variants are about 0.73-0.78. Meaning: the one idea that matters is "train on all windows but grade only the normal points".
- **Fig 10 (p. 8).** Best F-score vs K, unsupervised, on the test set. A: about 0.05 at K = 1, 0.13 at K = 2, 0.56 at K = 3, then about 0.75 from K = 5 to 13, about 0.71 at K = 21. B: about 0.8 at K = 1, about 0.91 from K = 3 on. C: about 0.7 at K = 1, about 0.75-0.77 after. Meaning: too small a latent space is a disaster on the smooth KPI; past about 5 the choice hardly matters.
- **Fig 11 (p. 8).** Latent space (K = 2) of B coloured by time of day. Trained Donut forms a ring ordered by time; an untrained VAE is a blob; a VAE trained without the reconstruction term is uniform noise. Shows the "time gradient".
- **Fig 12 (p. 9).** Picture of the KDE reading: a damaged window maps to a point on the ring; samples around it each give a normal curve; the anomaly scores low against all of them.
- **Fig 13 (p. 9).** 3-D latent spaces of A, B, C, all ring-like.
- **Fig 14 (p. 9).** MCMC with 15% of points set missing: the z sample starts far off and reaches the correct posterior region after about 3 iterations. One example only.
- **Fig 15 (p. 10).** Sketch of how overlapping posteriors of different windows push each other apart.
- **Fig 16 (p. 10).** Training snapshots: good layout (F 0.871) vs stuck layout (F 0.826). A 0.045 drop from a training accident, which is larger than some of the gains they claim for injection and MCMC.
- **Fig 17 (p. 10).** Training and validation loss of the stuck run. Validation loss climbs and becomes spiky after about 20k steps while training loss stays flat. Log-like y axis with large spikes up to 10^6.

## Key findings to cite (with page numbers)

- Unsupervised Donut best F-score 0.75 to 0.9 on three KPIs from a large Internet company (pp. 1, 7, 11).
- Unsupervised Donut beats the supervised Opprentice ensemble in all tested cases (p. 7).
- Modified ELBO alone gives most of the gain over a plain VAE (p. 7, Fig 9).
- A VAE detector should be trained on data that includes abnormal points, masked in the loss, not on clean data only (p. 7).
- About 6-7% of 2-hour windows contain an abnormal point even when under 1.6% of points are anomalies (Table 1, p. 5).
- Best K was 5, 4, 3 for A, B, C; F-score stable up to K = 21 (p. 8).
- Score is computed for the last point of each window so alerts come early (p. 5).
- Training can get stuck in a bad latent layout: F-score 0.826 vs 0.871 on the same KPI (p. 10).

## Quotable sentences

> "it would not be a good practice to train a VAE for anomaly detection using only normal data, although it seems natural for a generative model" (p. 7)

> "The best F-score indicates the best possible performance of a model on a particular testing set, given an optimal global threshold." (p. 5)

> "the reconstruction probability E_q(z|x)[log p(x|z)] in Donut can be seen as weighted kernel density estimation, with q(z|x) as weights and log p(x|z) as kernels" (p. 8; math typed in plain text)

> "We did not discuss how to choose the right threshold for detection. This is also a quite difficult problem, especially in the unsupervised scenario." (p. 11)

## Methodology weaknesses and things glossed over

- **Only 3 of 18 KPIs evaluated** (p. 5). The other 15 are described only through Fig 6. The general claim rests on three curves from one company.
- **Best F-score uses an oracle threshold picked on the test set** (p. 5). The paper admits it is the "best possible" value. Real alerting needs a threshold chosen in advance, which the paper leaves open (p. 11). All headline numbers are upper bounds.
- **Point-adjust metric inflates scores** (pp. 5-6). One alert anywhere in a long segment counts the whole segment as found. Later literature criticised this protocol for making even random scores look good (to verify which paper; I believe Kim et al., AAAI 2022). Alert delay partly offsets this, but is only shown as an average.
- **Hyper-parameters picked by eye.** K = 3 "luckily" works for B and C; K = 8 for A because 3 was "too small", with no statement of which data showed it (p. 6). Fig 10 is on the test set (p. 8). There is a risk of test-set influence on design choices.
- **Baselines are thin.** No classic seasonal baseline (Holt-Winters, STL residual, same-time-yesterday) is run directly; Opprentice stands in as a proxy (p. 6). VRNN is dismissed with no numbers (p. 2). The VAE baseline is built by the authors, not taken from its original code.
- **Opprentice gets no 0% setting**, so the headline "unsupervised beats supervised" compares Donut at 0% to Opprentice at 10% and 100% (Fig 8, p. 6).
- **Labels assumed complete** (p. 5). Operator labels are treated as full ground truth, with no agreement check.
- **Injection result left unresolved.** They suspect more epochs are needed but do not test it (p. 7).
- **Odd label result explained by a hypothesis** (unlabelled anomalies shake training out of bad layouts) that is not tested (pp. 7, 10).
- **No statistical tests.** Only error bars from 10 repeats (p. 6).
- **No cost numbers.** Training time, inference time and hardware are not reported, though cost was a stated reason against Opprentice (p. 2).
- **Univariate only.** One model per KPI; no cross-metric relations; nothing about where the cause lies.
- **Data not public** (company KPIs); only code is released (p. 1).

## Open questions the paper leaves

- How to set the alert threshold with no labels (p. 11). Our blueprints use explicit thresholds with a verdict line; we face the same question, but answer it with a stated rule calibrated on dev runs. We can report how we picked each threshold and test it on the held-out set, which Donut never does.
- How to choose K without labels (p. 11). Not our problem.
- Does Donut work on non-seasonal, short, bursty signals? Our runs are minutes long under a steady load generator, with no daily cycle. Our data could show that seasonal-model assumptions do not hold there. Not tested by us yet.
- Does detecting "when" help find "why"? Donut stops at detection. Our work starts after a fault is known to exist and asks for the root cause from kernel traces.
- How much do the results depend on the point-adjust metric? Could be re-checked on public KPI data; not by us.

## How we can use it

- **Related-work sentence (draft):** "Learned metric baselines such as Donut (Xu et al., 2018) model the normal daily shape of a single KPI with a variational auto-encoder and flag points that fit poorly. They tell operators when a metric misbehaves, but not why; our blueprints start from that point and explain the cause from kernel-level evidence."
- **Second sentence option (on evaluation):** "Detection papers often report the best F-score over all thresholds on the test set (Xu et al., 2018); we instead fix every decision threshold on development runs and report it unchanged on a held-out test set."
- **Method to borrow:**
  - The core lesson of M-ELBO in plain terms: do not throw away "dirty" baseline data; keep it, but do not score on the dirty parts. For our baseline runs, if a normal run has a short hiccup, we could mask it in the baseline statistics rather than drop the whole run. Only if we see this problem.
  - Their label down-sampling by whole segments, not single points, to avoid leakage between neighbouring points (p. 6). Same idea applies to our dev/test split: split by run, never by window inside a run.
  - Reporting alert delay next to accuracy (p. 6). For us: time from fault start to the first trace evidence the tool uses.
- **Compare with our results:** Not a direct numeric comparison (different task, data, and metric). We can contrast design: Donut needs about 100 days of one-minute history for training (49% of about 206 days for A; my calculation from Table 1 and p. 5). Our blueprints need one normal run of a few minutes as baseline. That is a real practical difference worth one sentence.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not first detect anomalies on metrics with a learned model?" Answer: detection is a different step; Donut is univariate, needs long seasonal history, gives no cause, and has no threshold rule. Also a reviewer may attack our numbers as threshold-tuned; Donut shows the field standard is weaker (oracle threshold), and our frozen dev/test protocol is the fix. No PLAN.md ids checked for this paper.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Modality: metrics only (business KPIs at one-minute resolution). No logs, no app traces, no kernel traces.
- It encodes no expert procedure. Knowledge is learned from history; the only expert input is optional labels. This is the opposite end from our blueprints, which write the expert procedure down.
- Link to "metric baselines": Donut's idea of "normal" is the learned seasonal shape of the same KPI over weeks. Our idea of "normal" is a matched normal run under the same load. In our controlled runs there is no daily cycle, so a seasonal model has nothing to learn; a direct run-vs-run comparison is the simpler and fairer baseline. This is a choice we should state in the paper.
- Possible use as a first stage in an end-to-end pipeline (detector raises alarm, selector picks blueprint). We do not do this now; it would only matter if we claim a fully automatic pipeline.
- No direct link to kernel tracing.

## To verify

- Page range in the ACM WWW 2018 proceedings (not printed in this arXiv PDF).
- Exact proceedings title for bibtex (the PDF says "WWW 2018: The 2018 Web Conference"; ACM may list it as "Proceedings of the 2018 World Wide Web Conference").
- Which later paper criticised the point-adjust metric (I believe Kim et al., AAAI 2022, "Towards a Rigorous Evaluation of Time-Series Anomaly Detection"); check before citing.
- Bar values from Figs 8-10 are read by eye; check against the released code or a later reproduction if we quote exact numbers.

## Terms

- KPI (key performance indicator): a number a company tracks over time, such as page views per minute.
- Seasonal time series: a series whose shape repeats on a schedule, for example every day or every week.
- Anomaly detection: finding points in data that do not follow the normal pattern.
- Unsupervised learning: training a model without labels that say which points are good or bad.
- Variational auto-encoder (VAE): a neural network that squeezes input into a few hidden numbers (z) and rebuilds the input from them, learning what typical data looks like.
- Latent variable (z): the small set of hidden numbers a model uses to summarise an input.
- ELBO (evidence lower bound): the training objective of a VAE; a quantity it maximises that balances good rebuilding against keeping z simple.
- M-ELBO (modified ELBO): Donut's version of the ELBO that ignores missing and labelled-anomalous points when scoring the rebuild.
- Reconstruction probability: how likely the model thinks the real input is, given its own rebuild; low means abnormal.
- Kernel density estimation (KDE): estimating how common a value is by placing a small bump at each known example and adding the bumps.
- MCMC imputation: filling missing values by repeatedly rebuilding the input with the model and keeping the rebuilt values only at the missing spots.
- Missing data injection: hiding some normal points during training on purpose, so the model learns to cope with gaps.
- Sliding window: taking the last W points as one input, moving one step at a time.
- Best F-score: the highest F-score found over all possible thresholds on the test set; an upper bound on real performance.
- Point-adjust: an evaluation rule that marks a whole anomaly segment as detected if any one point in it is flagged.
- Alert delay: time from the start of a true anomaly to the first alert.
- Opprentice: an earlier supervised method that combines many classic detectors with a random forest trained on operator labels.
- Time gradient: Donut's finding that windows close in time land close together in the latent space, forming a ring ordered by time of day.
