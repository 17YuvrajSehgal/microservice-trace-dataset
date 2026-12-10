# Log-based Anomaly Detection with Deep Learning: How Far Are We? (Le & Zhang, ICSE 2022)

## Citation

- **APA:** Le, V.-H., & Zhang, H. (2022). Log-based anomaly detection with deep learning: How far are we? In *44th International Conference on Software Engineering (ICSE '22)*, May 21–29, 2022, Pittsburgh, PA, USA. ACM. https://doi.org/10.1145/3510003.3510155
- **In-text:** (Le & Zhang, 2022)
- **PDF:** `research-docs/papers/claude-recommendations/2022_Log-based-Anomaly-Detection-with-Deep-Learning-How-Far-Are-We.pdf`
- **Version:** arXiv preprint arXiv:2202.04301v2 [cs.SE], 15 Feb 2022 (p. 1, side stamp). It carries the ICSE '22 header and ACM copyright, so it looks like the camera-ready text. The page numbers below are the PDF's own pages 1-12. The proceedings page range is not printed in the PDF, so it may differ.
- **Cite key:** le2022logad

First author and year confirmed: Van-Hoang Le (first) and Hongyu Zhang, both at The University of Newcastle, Australia. Published 2022 (p. 1).

```bibtex
@inproceedings{le2022logad,
  author    = {Le, Van-Hoang and Zhang, Hongyu},
  title     = {Log-based Anomaly Detection with Deep Learning: How Far Are We?},
  booktitle = {44th International Conference on Software Engineering (ICSE '22)},
  year      = {2022},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3510003.3510155}
}
```

## Why it matters for our paper (2–4 lines)

This is the standard citation for "evaluation setups inflate results". It shows that a random train/test split gives better scores than a time-ordered split, because the model sees the future (p. 6). It also shows how 1% label noise collapses F1, and why precision/recall/F1 alone hide false alarms. We use it in the **evaluation/method** section to justify our frozen dev/test protocol and held-out test set, and in **threats to validity** (label noise in runs, near-duplicate runs, false-alarm reporting).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study (re-evaluation of existing models) |
| Data source | Four public log datasets from Loghub: HDFS, BGL, Spirit, Thunderbird (p. 4) |
| Scope (country, system, domain) | System logs from a Hadoop cluster (HDFS) and three supercomputers (BGL, Spirit, Thunderbird) |
| Period | Not stated per dataset (historic Loghub data) |
| Sample size (N, unit) | HDFS 11,175,629 log lines; BGL 4,747,963; Spirit first 5 M lines; Thunderbird 10 M continuous lines (p. 4-5). Unit of evaluation = log sequence (window or session), e.g. 575,061 HDFS sessions, 209 Thunderbird 1-hour windows (p. 6, Table 1) |
| Main method | Re-run five deep-learning detectors (DeepLog, LogAnomaly, PLELog, LogRobust, CNN) under controlled changes: split strategy, window type and size, anomaly ratio, label noise, log parser, early detection (p. 4-5) |
| Evaluation (metric, baseline) | Precision, Recall, Specificity, F1; average of 5 runs (p. 6). No external baseline; models compared with each other and with their own reported numbers |
| Main finding (one line, with number) | Random split inflates results: DeepLog F1 on BGL is 0.927 with random split but 0.426 with a chronological split (p. 6, Table 2 on p. 7) |

## Section-by-section notes

### Abstract
- Many deep-learning (DL) log anomaly detectors report F1 above 0.9 on HDFS (p. 1).
- The authors test five models on four datasets and look at training data selection, data grouping, class distribution, data noise, and early detection (p. 1).
- Claim: all these aspects have a big effect, models "do not always work well", and the problem "has not been solved yet" (p. 1).

### 1. Introduction
- Logs are parsed into templates ("log events"). Fig. 1 shows three HDFS lines turned into two templates (p. 1).
- Prior DL work (DeepLog, LogAnomaly) reports F1 > 0.9 on HDFS and BGL (p. 1).
- Research questions in plain words: are DL detectors as good as claimed, and what factors change their scores (p. 1)?
- Five findings listed up front (p. 2): (1) random split causes data leakage and "unreasonably high detection accuracy"; (2) grouping method matters, shorter sequences hurt; (3) class imbalance hurts, and P/R/F1 are "not comprehensive enough"; (4) small label noise and parser errors hurt, supervised models are more sensitive to mislabels; (5) models differ in how early they detect.
- Contributions: the evaluation itself, the claim that models do not generalise, and pros/cons plus future work (p. 2).

### 2. Log-based anomaly detection with deep learning
- **2.1 Models (p. 2).** DeepLog (LSTM predicts the next log event; reported F1 0.96 on HDFS). LogAnomaly (LSTM on sequential + count vectors, template2vec; reported 0.95 HDFS, 0.96 BGL). PLELog (probabilistic label estimation + attention GRU; reported 0.96 HDFS, 0.98 BGL). LogRobust (FastText + TF-IDF vectors into attention Bi-LSTM; reported 0.99 HDFS). CNN (reported 0.98 HDFS).
- Two families: forecasting-based (DeepLog, LogAnomaly: flag when the next event is not predicted) and classification-based (PLELog, LogRobust, CNN: label the whole sequence) (p. 2).
- Logsy, an AutoEncoder approach, and SwissLog are excluded because their code is not public (p. 2).
- **2.2 Workflow (p. 2-3, Fig. 2).** Four steps: parsing, grouping, representation, DL model.
  - Grouping: fixed window (by time or count), sliding window (size + step), session window (by an ID such as HDFS block_id) (p. 3).
  - Representation: sequential vectors (event index order), quantitative vectors (event counts), semantic vectors (word embeddings of the template text) (p. 3).
  - Models: RNN/LSTM/GRU, CNN, Transformer (p. 3).

### 3. Study design
- **3.1 Motivation (p. 3-4).** Five aspects:
  - 3.1.1 Training data selection. Chronological = split by timestamp. Random = window, shuffle, then split. Random "may lead to the data leakage problem": training holds future data and testing holds past data, which is not how a real deployment works (p. 3-4).
  - 3.1.2 Grouping: small windows miss anomalies spread across windows; big windows mix several anomalies (p. 4).
  - 3.1.3 Imbalance: anomalies are 0.5% to 15% of a dataset (p. 4). P/R/F1 may mislead under imbalance (p. 4).
  - 3.1.4 Data quality: manual labels add noise; parsing errors and log statement changes add noise. Cites Zhang et al.: 30.3% of logs changed in the latest version at Microsoft (p. 4).
  - 3.1.5 Early detection matters for online use (p. 4).
- **3.2 Models (p. 4).** Public code for all five. They say they confirmed correctness by reproducing the original papers' results. For LogAnomaly the operator-made synonym/antonym lists are missing, so they substitute FastText. LogRobust was ported from Keras to PyTorch. Hyperparameters: original values when reported, "Otherwise, we tune their hyperparameters empirically" (p. 4).
- **3.3 Datasets (p. 4-5).**
  - HDFS: >200 EC2 nodes, 11,175,629 lines, 16,838 anomalous blocks (2.93%) (p. 4).
  - BGL: 4,747,963 lines, 348,460 anomalous lines (7.34%) (p. 4).
  - Spirit: first 5 M lines, 764,500 abnormal lines (15.29%) (p. 4).
  - Thunderbird: 10 M continuous lines, 4,934 abnormal (0.49%) (p. 4-5).
- **3.4 RQs (p. 5).**
  - RQ1 split: Random = sort by time, fixed windows, shuffle, 80:20. Chronological = first 80% of raw logs for training, last 20% for testing, then window; no shuffle. 1-hour windows; BGL, Thunderbird, Spirit only. HDFS excluded because, they say, it "does not contain timestamp information" (p. 5).
  - RQ2 grouping: 1 h and 0.5 h windows, 20-200 message windows, session windows (block_id for HDFS, node_id for BGL) (p. 5).
  - RQ3 imbalance: randomly remove normal or abnormal sequences to make anomaly ratios of 0.1%, 0.5%, 1%, 5%, 10%, 15% (p. 5).
  - RQ4 noise: add 1-10% anomalies into the normal-only training data (semi-supervised), or flip 1-10% of labels (supervised). Ratios 1, 2, 5, 8, 10%. Plus four parsers: Drain, Spell, AEL, IPLoM (p. 5).
  - RQ5 early detection: count log messages examined before the alert, online mode (p. 5).
- **3.5 Setup (p. 5-6).** Drain with default settings. A window is labelled abnormal if it contains any anomalous message (p. 5). Window size F from 20, 100, 200 messages to 0.5 h and 1 h (p. 5). DeepLog and LogAnomaly: two LSTM layers, 128 units; LogRobust: two-layer Bi-LSTM, 128 units + attention; PLELog: one GRU layer; CNN: three conv layers + max-pool (p. 5). Each experiment run five times, average reported (p. 6). Hardware: Windows Server 2012 R2, Xeon E5-2609, 128 GB RAM, Tesla K40c (p. 6).
- **3.6 Metrics (p. 6).** Precision, Recall, Specificity = TN/(TN+FP), F1. Unit is the log sequence.

### 4. Results and findings
- **4.1 RQ1 split (p. 6, Table 2 p. 7).** Semi-supervised models drop a lot under chronological split. DeepLog BGL F1 0.927 to 0.426 (p. 6). Reason given: with random split the model sees future log events (leakage). DeepLog flags any new event as an anomaly, so new events in later data give many false alarms (p. 6). Supervised models (LogRobust, CNN) hold up: about 0.94 F1 on Thunderbird chronological (p. 6). They adopt chronological split for all later RQs (p. 6).
- **4.2 RQ2 grouping (p. 6-7, Tables 3-4).** Smaller fixed windows mostly hurt on BGL. F1 drop from the 1 h setting to the 100-message setting ranges from 4.84% (PLELog) to 50.31% (LogAnomaly) (p. 7). Best window size differs by model and dataset (p. 7). Session windows give much better scores on BGL; all models > 0.9 F1 on HDFS (p. 7). Spirit and Thunderbird have no session ID, so no session test there (p. 7).
- **4.3 RQ3 imbalance (p. 7-8, Table 5).** On Spirit with random split, DeepLog and LogAnomaly have P, R, F1 > 0.86 but Specificity < 0.5 (p. 7). On Thunderbird they flag almost all normal sequences (Specificity about 0) (p. 7). With more anomalies, all four metrics go up. LogRobust on BGL improves 63.8% (P), 10.1% (R), 2.6% (S), 38.4% (F1) from 0.1% to 15% (p. 7). They propose adding Specificity as a metric (p. 8).
- **4.4.1 RQ4 mislabels (p. 8, Fig. 3).** On HDFS, 1% noise cuts LogRobust F1 by 37.2% and CNN by 36.2%. At 10% noise they reach 0.161 and 0.263 (p. 8). One stated reason: HDFS has many duplicate sequences, so a wrong label spreads (p. 8). LogAnomaly barely moves at 1% (0.915 to 0.897) (p. 8). Summary: supervised models are more sensitive; forecasting models are more robust to mislabels (p. 8).
- **4.4.2 RQ4 parser (p. 8-9, Table 6).** Parser choice changes results a lot. DeepLog on Spirit: F1 0.755, Spec 0.545 with IPLoM; F1 0.609, Spec 0.099 with Drain (p. 8-9), even though Drain is among the most accurate parsers on a benchmark (p. 9). Drain makes extra events, which hurt forecasting models. Semantic-vector models (LogRobust, CNN) cope better (p. 9).
- **4.5 RQ5 early detection (p. 9-10, Figs. 4-5).** DeepLog alerts earliest: on average after 14.3 messages (100-message windows) and 90.6 messages (0.5 h windows) (p. 9). Classification models alert later. In one BGL case DeepLog alerts after 11 logs, PLELog after 64 (p. 9). Cost on BGL: DeepLog 19.2 min train / 0.6 min test; LogRobust and CNN 31.7 and 28.3 min training (the text says "training and testing", but then gives 0.3 min test, so 31.7/28.3 look like training times; wording is unclear); LogAnomaly 56.7 / 1.6 min; PLELog 36.6 min clustering + 69.1 min GRU training, 10.8 min test (p. 9). They conclude PLELog is not suited to online use (p. 10).

### 5. Discussion
- **5.1 Pros/cons (p. 10, Table 7 p. 11).** DeepLog: needs only normal data, early detection, but weak on complex datasets and parser errors. LogAnomaly: similar, plus template matching, but weak on parser errors and large event sets. PLELog: partially labelled data, semantic, but slow and weak on noise and early detection. LogRobust and CNN: best accuracy, handle parser errors, but need full labels and break with mislabels.
- **5.2 Future work (p. 10-11).** More datasets ("A good result on one dataset does not necessarily reflect good performance on other datasets", p. 10). Limited labels; better semi-/unsupervised models. Early detection with high accuracy. Evolving systems: new log events keep appearing, so models should learn whole-message semantics (p. 10-11). Richer relations between log events beyond sequence (p. 11).
- **5.3 Threats (p. 11).** Only five models with public code. Re-implementation (Keras to PyTorch for LogRobust; FastText substitutes for missing embeddings in LogAnomaly and CNN); they say they matched the original reported values under the original settings. Only four public datasets; synthetic variants used to cover other properties. Data quality: datasets are manually labelled and may contain noise.

### 6. Conclusion
- "the performance of the models is often not as good as expected" and the problem "has not been solved yet" (p. 11). Code and data at github.com/LogIntelligence/LogADEmpirical (p. 11).

### Appendices
- None. References on p. 11-12.

## Tables and figures explained

All tables and figures with results (Tables 1-7, Figs. 3-5) were viewed as rendered page images (pp. 6-10). Fig. 1 and Fig. 2 were read as text only; they are an example and a workflow diagram with no results.

- **Table 1 (p. 6): dataset statistics per grouping.** Shows the evaluation unit is the window, not the log line. Key point: the number of sequences gets very small with 1-hour windows. Thunderbird 1 h has only 209 windows; the test set has 40-42 windows with 6-8 anomalies. So one extra correct or wrong window moves recall by 12-17 points. Spirit 1 h windows are 81-88% anomalous in training, because one bad line marks the whole hour as bad. The class balance also shifts between train and test in the chronological split: Spirit 100-message windows are 48.5% anomalous in training but 3.5% in test; Thunderbird 1.0% vs 0.1%. So "chronological vs random" changes both leakage and the class ratio at the same time.
- **Table 2 (p. 7): random vs chronological split.** Each cell is random/chronological. DeepLog BGL F1 0.927/0.426, Precision 0.952/0.270, Specificity 0.990/0.437. Meaning: under a time split DeepLog still catches almost every anomaly (recall 0.988) but raises an alarm on more than half of the normal hours. The recall did not fall; the false alarms exploded. LogAnomaly is similar (F1 0.931/0.483). LogRobust barely changes (0.981/0.967) and CNN drops modestly (0.978/0.908). On Thunderbird, DeepLog and LogAnomaly have Specificity 0.007/0 and 0.014/0.156, i.e. they flag nearly every normal window in both splits; F1 stays about 0.37 only because recall is 1.0. So the leakage effect is large for models that treat unseen events as anomalies, small for semantic supervised models.
- **Table 3 (p. 7): fixed window size (20, 100, 200 messages, 0.5 h), chronological.** No size is best for every model. BGL F1 for DeepLog grows from 0.227 (20 msgs) to 0.345 (0.5 h); for CNN from 0.767 to 0.883. On Thunderbird, DeepLog and LogAnomaly have F1 from 0.008 to 0.279: almost useless. Note: the second "P" row for LogAnomaly is a typo for "R" (the values 0.970-1.0 match recall).
- **Table 4 (p. 7): session windows, BGL (node_id) and HDFS (block_id).** BGL near-perfect for all models (F1 0.994-1.0); HDFS F1 0.908-0.982. Important: Table 1 marks both session settings as "(random)" split, and BGL session data is 45% anomalous. So these near-perfect scores mix three effects: session grouping, random split (the leakage RQ1 warned about), and a near-balanced class ratio. The paper credits the session grouping alone.
- **Table 5 (p. 8): synthetic anomaly ratios 0.1% to 15%.** On HDFS, DeepLog F1 rises from 0.640 to 0.978 and LogRobust from 0.513 to 0.982. On BGL, DeepLog stays poor (0.221 to 0.432) because Specificity stays about 0.42-0.44: it rejects most normal sequences regardless of ratio. CNN on BGL is the most stable (0.779 to 0.883). Meaning: the same model can look excellent or mediocre depending only on how rare anomalies are in the test set.
- **Fig. 3 (p. 8): F1 vs mislabelled ratio (0-10%), HDFS and BGL.** I looked at the image. On HDFS, LogRobust and CNN fall from about 0.97 to about 0.6 at 1% noise, then to about 0.16 and 0.26 at 10%. LogAnomaly stays about 0.9 until 5% and ends about 0.74. DeepLog falls to about 0.79 at 1% then flat about 0.74-0.75. PLELog falls to about 0.73 at 1% and about 0.59 at 5-10%. On BGL the curves are flatter: LogRobust 0.97 to about 0.70, CNN 0.91 to 0.80, DeepLog and LogAnomaly stay low (about 0.41-0.48) all along. Values read off the plot are approximate except those stated in the text.
- **Table 6 (p. 9): four parsers on BGL and Spirit.** LogAnomaly on BGL: F1 0.483 (Drain) vs 0.700 (IPLoM), a 0.22 gap from the parser alone. PLELog on BGL: 0.744 (Drain) vs 0.476 (Spell). LogRobust on BGL: 0.967 (Drain) vs 0.833 (IPLoM). So "which parser is best" flips by model. Preprocessing choice is as large an effect as model choice for some pairs.
- **Fig. 4 (p. 9): box plots of messages examined before alert.** I looked at the image. With 100-message windows, medians are roughly 14 (DeepLog), 16 (LogAnomaly), 26 (PLELog), 17-18 (LogRobust, CNN); whiskers up to about 58 for PLELog. With 0.5 h windows, DeepLog and LogAnomaly stay below about 50, PLELog's box reaches about 800 and whisker about 1,530; LogRobust and CNN up to about 500. Medians are approximate readings from the plot.
- **Fig. 5 (p. 10): one BGL anomaly timeline.** Arrows in order DeepLog, LogAnomaly, LogRobust, CNN, PLELog. A single illustrative case, not a statistic.
- **Table 7 (p. 11): qualitative pros/cons and data needs per model.** Summary, no numbers.

## Key findings to cite (with page numbers)

- Random selection of training data "could cause the data leakage problem and unreasonably high detection accuracy" (p. 2).
- DeepLog BGL F1 0.927 (random) vs 0.426 (chronological) (p. 6).
- LogRobust BGL F1 0.981 vs 0.967: semantic supervised models suffer much less from the split change (p. 7, Table 2).
- On BGL, moving from 1 h to 100-message windows cuts F1 by 4.84% (PLELog) to 50.31% (LogAnomaly) (p. 7).
- With 1% mislabelled training data on HDFS, LogRobust F1 drops 37.2% and CNN 36.2%; at 10%, F1 is 0.161 and 0.263 (p. 8).
- Parser alone changes DeepLog on Spirit from F1 0.755 / Spec 0.545 (IPLoM) to 0.609 / 0.099 (Drain) (p. 8-9).
- DeepLog alerts after 14.3 messages on average (100-message windows) and 90.6 (0.5 h windows) (p. 9).
- PLELog costs 36.6 + 69.1 min training and 10.8 min testing on BGL (p. 9).

## Quotable sentences

> "Randomly selecting training data could cause the data leakage problem and unreasonably high detection accuracy." (p. 2)

> "it is possible that the training set contains parts of future data, and the testing set contains parts of past data, thus making it not suitable for real-world scenarios where we only use historical logs to build a detection model." (p. 3-4)

> "Commonly-used metrics, including Precision, Recall, and F-measure, are not comprehensive enough for evaluating a log-based anomaly detection model with highly imbalanced data." (p. 2)

> "A good result on one dataset does not necessarily reflect good performance on other datasets due to a variety of data characteristics (e.g., class distributions, noise, etc.)." (p. 10)

> "The problem of log-based anomaly detection has not been solved yet." (p. 1)

## Methodology weaknesses and things glossed over

- **Leakage and distribution shift are mixed together.** The chronological split also changes the anomaly ratio between train and test (Spirit 100-msg: 48.5% vs 3.5%; Thunderbird 1.0% vs 0.1%, p. 6) and brings new, unseen log events. The paper calls the whole gap "data leakage" (p. 6). Part of it is honest temporal drift, which is a different thing. A design that controls the class ratio would separate the two.
- **Session results use the random split they just warned against.** Table 1 lists HDFS and BGL session grouping as "(random)" (p. 6). Table 4's near-perfect BGL scores (p. 7) are then compared with chronological fixed windows from Table 2, so split strategy, grouping and class ratio (45% anomalous) are confounded. The claim "session windows lead to better results" (p. 7) is not cleanly supported.
- **HDFS "has no timestamps" looks wrong.** The paper's own Fig. 2 shows an HDFS line starting "081109 205931" (p. 3), which is a date and time. Excluding HDFS from RQ1 (p. 5) may be a choice, not a necessity. I'm not sure whether they mean the preprocessed session file lacks time; it is not explained.
- **Tiny test sets.** Thunderbird 1 h test has 40-42 windows with 6-8 anomalies (p. 6). Spirit 1 h random test has 172 windows. Scores on such sets are noisy, but no variance, confidence interval or significance test is reported; only the mean of five runs (p. 6).
- **Odd class ratio in a random split.** Spirit 1 h random: 88.11% anomalous in train but 41.28% in test (p. 6). A random shuffle should give similar ratios. This is not explained and may signal a data-preparation issue.
- **"Any anomalous line" labelling inflates positives.** With 1 h windows most Spirit windows become anomalous (81-88%, p. 6). F1 on the positive class then means little, which the authors partly notice via Specificity (p. 7).
- **Hyperparameter tuning data not stated.** "we tune their hyperparameters empirically" (p. 4). If tuning used the test split, that is a second leakage source in a paper about leakage.
- **Detection threshold choices not given.** DeepLog/LogAnomaly depend on a top-k threshold; the value used is not reported, but it directly sets the false-alarm rate that drives most of their findings.
- **Specificity is a partial fix.** Under heavy imbalance Specificity is easily high (many normals). Threshold-free or balanced metrics (PR-AUC, MCC, false alarms per day) are not discussed.
- **Imbalance simulation also changes training size.** Removing sequences to reach a ratio changes the amount of training data too (p. 5). The effect of ratio and of data size are mixed.
- **Early detection counts messages, not time,** and it is unclear whether missed anomalies are counted (p. 9). Fig. 5 is one case.
- **Re-implementation fidelity.** FastText replaces LogAnomaly's operator-made template2vec lists (p. 4). The "we confirm the correctness" claim (p. 4) is not backed by a table of reproduced vs original numbers.
- **Small typo:** Table 3 has a second "P" row for LogAnomaly that is really Recall (p. 7).

## Open questions the paper leaves

- How much of the random-vs-chronological gap is leakage and how much is drift or class-ratio change? Not directly answerable by us (we do not train detectors on log streams), but our design can avoid the confound by splitting on whole runs.
- Do these pitfalls transfer to traces and multi-modal data? Our dataset (independent labelled runs with known injection times) could test this for kernel traces.
- How do label errors in fault-injection datasets (failed or weak injections) affect evaluation? We can measure this: our injection verification and contaminated-baseline issues are real label noise.
- How do detectors behave on evolving systems with new event types? Partly answerable: our Sock Shop vs Train Ticket vs controlled programs is a form of shift.
- Does early detection trade off against accuracy in a measurable way? Not our focus.

## How we can use it

- **Related-work sentence (draft):** "Evaluation choices can inflate reported accuracy: Le and Zhang (2022) show that randomly splitting log windows leaks future data into training and lifts DeepLog's F1 on BGL from 0.43 to 0.93, and that 1% mislabelled training data can cut F1 by more than a third. We therefore fix a dev/test split before tuning, keep the test set held out, and report false alarms on fault-free runs."
- **Method to borrow:**
  - Split on whole runs, never on windows cut from the same run. Windows of one run in both dev and test is the run-level version of their leakage.
  - Freeze blueprints and tools on dev before touching test (our frozen protocol already does this); state it as a leakage guard, citing this paper.
  - Report Specificity / false-alarm rate on healthy baseline runs, not only accuracy on faulty runs. Wrong-blueprint and no-blueprint conditions are where false alarms show.
  - A sensitivity check like their RQ4: how many runs are mislabelled (weak or failed injection), and does removing them change results? Our CAMPAIGN-ISSUES contaminated baselines are exactly this kind of noise.
  - Report variance across repeats (they did not).
- **Compare with our results:** Their headline "great on the benchmark, weak under a realistic split" is the risk a reviewer will check for us. Our analogue of their chronological split is a test set from a different campaign (v2 vs v3/v4), environment, or application. If our scores hold across those, we can say so explicitly.
- **Weakness or reviewer comment of ours it helps fix:** PLAN.md has no reviewer-comment IDs yet. Likely reviewer threats this paper supports:
  - "Blueprints were written after looking at the same runs they are tested on" (leakage). Answer: frozen dev/test protocol, blueprints fixed before test.
  - "Near-duplicate repeated runs of the same fault in dev and test" (like the HDFS duplicates they mention on p. 8). Answer: split by problem and/or campaign, or show results hold when splitting that way.
  - "Only accuracy on faulty runs reported; what about false alarms?" Answer: report verdicts on healthy runs (Specificity).
  - "Label noise in fault injection" (p. 8 shows how much it matters). Answer: injection verification plus a re-score without the doubtful runs.
  - "Results on one app may not transfer" (p. 10). Answer: Sock Shop, Train Ticket, controlled programs, and the industry case.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Real but indirect link. The paper is about log anomaly detection with trained DL models, not RCA, kernel traces or agents. It uses logs only.
- The link is evaluation methodology. Its pitfalls map onto any observability evaluation: windowing choice (our analysis window around the fault), preprocessing choice (their log parser; for us, trace conversion tool and version such as babeltrace 2.0.4 vs 2.1.2), leakage across splits (our dev/test protocol), label noise (fault injection that did not take effect), and false alarms under imbalance (healthy runs).
- No expert knowledge (SOPs, runbooks, blueprints) is encoded in this paper; detection is learned from data. Our blueprints are written expert procedures, so "training data leakage" for us means the author tuning blueprints on test runs, not model weights seeing test data.

## To verify

- Proceedings page range for ICSE '22 (not printed in this arXiv PDF).
- Whether HDFS really lacks timestamps in the file they used (Fig. 2 on p. 3 shows a timestamped HDFS line).
- Spirit 1 h random split ratio (88.11% train vs 41.28% test, p. 6): check the LogADEmpirical repo.
- LogRobust/CNN timing sentence on p. 9: whether 31.7 and 28.3 min are training-only.

## Terms

- Log parsing: turning a raw log line into a fixed template plus variable parameters, e.g. "Served block * to *".
- Log event / log template: the constant part of a log message after parsing; one template stands for many similar lines.
- Fixed window: a group of consecutive log lines cut by a fixed count or time span.
- Sliding window: a fixed-size window that moves forward by a step smaller than its size, so windows overlap.
- Session window: a group of log lines that share an ID (such as an HDFS block ID), representing one task's execution.
- Chronological split: training on the earlier part of the data and testing on the later part, as in real deployment.
- Random split: shuffling all samples before dividing into train and test, which can put future data in training.
- Data leakage: information from the test data (here, future logs) reaching the model during training, which inflates scores.
- Semi-supervised detection (in this paper): training only on normal data and flagging what does not fit.
- Forecasting-based detection: predicting the next log event and raising an alarm when the real one was not predicted.
- Classification-based detection: labelling a whole log sequence as normal or abnormal with a trained classifier.
- Semantic vector: a numeric embedding of a template's words, so similar messages get similar vectors.
- Specificity: the share of truly normal samples that the model correctly calls normal; low specificity means many false alarms.
- Class imbalance: when one class (here anomalies) is much rarer than the other, which distorts training and metrics.
- Label noise / mislabelled data: training samples whose label is wrong, e.g. an anomaly marked as normal.
- Early detection: raising an alarm after seeing as few log messages as possible.
- HDFS / BGL / Spirit / Thunderbird: four public log datasets (a Hadoop file system and three supercomputers) commonly used as benchmarks.
