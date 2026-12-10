# DeepLog: log anomaly detection and diagnosis with LSTM (P-140)

## Citation

- **APA:** Du, M., Li, F., Zheng, G., & Srikumar, V. (2017). DeepLog: Anomaly detection and diagnosis from system logs through deep learning. In *CCS'17* (pp. 1285–1298). ACM. https://doi.org/10.1145/3133956.3134015
- **In-text:** (Du et al., 2017)
- **PDF:** `research-docs/papers/claude-recommendations/3133956.3134015.pdf`
- **Version:** Published ACM version (CCS'17, Oct. 30 to Nov. 3, 2017, Dallas, TX, USA; session F2 "Insights from Log(in)s"). Page numbers below are PDF pages 1 to 14 = printed pages 1285 to 1298.
- **Cite key:** du2017deeplog

```bibtex
@inproceedings{du2017deeplog,
  author    = {Du, Min and Li, Feifei and Zheng, Guineng and Srikumar, Vivek},
  title     = {DeepLog: Anomaly Detection and Diagnosis from System Logs through Deep Learning},
  booktitle = {CCS'17},
  year      = {2017},
  pages     = {1285--1298},
  publisher = {ACM},
  doi       = {10.1145/3133956.3134015}
}
```

## Why it matters for our paper (2–4 lines)

DeepLog is the classic "learn normal from logs, flag deviations" method, and the start of the deep-learning log anomaly line (LogAnomaly, LogRobust, etc.). For us it is background in related work: it detects that something is off but does not name a root cause; its "diagnosis" is a learned workflow that a human reads. It also gives a useful contrast on evaluation: one chronological-ish train/test split, no repeats, baselines tuned on test, and "online update" that uses ground-truth labels as feedback. Those are the exact things a reviewer will check in our frozen dev/test protocol.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + empirical evaluation |
| Data source | System logs only: HDFS (public, 200+ EC2 nodes), OpenStack (own CloudLab deployment, injected faults), Blue Gene/L (CFDR), VAST Challenge 2011 IDS/firewall logs, one BROP attack kernel log (pp. 9, 11, 12) |
| Scope (country, system, domain) | Distributed systems and security logs; general-purpose log anomaly detection |
| Period | Not stated for collection; paper 2017 |
| Sample size (N, unit) | HDFS 11,197,954 entries, 4,855 normal training sessions, 553,366 normal + 15,200 abnormal test sessions; OpenStack I 1,335,318 entries, 831 normal train, 5,990 normal + 453 abnormal test sessions; OpenStack II 5,544 normal + 170 abnormal VM runs; BGL 4,747,963 entries, 348,460 anomalous (pp. 9, 10, 11) |
| Main method | Stacked LSTM predicts next log key from last h keys; key is normal if in top-g predictions. Per-key LSTM regression on parameter vectors (incl. time gap) with Gaussian error threshold. Workflow (FSA) built from LSTM or co-occurrence clustering for diagnosis (pp. 3-8) |
| Evaluation (metric, baseline) | FP, FN, precision, recall, F-measure at session level; baselines PCA, Invariant Mining, TFIDF-LSTM, N-gram (pp. 8-10) |
| Main finding (one line, with number) | F-measure 0.96 on HDFS vs 0.94 N-gram, 0.91 IM, 0.79 PCA; 0.98 and 0.97 on OpenStack I and II (pp. 10) |

## Section-by-section notes

### Abstract
- DeepLog models a system log "as a natural language sequence" with an LSTM, learns from normal runs, flags deviations, can update online, and builds workflows to help "diagnose the detected anomaly and perform root cause analysis" (p. 1).
- Claims it beats "existing log-based anomaly detection methods based on traditional data mining" (p. 1).

### 1. Introduction
- Prior log anomaly methods fall in three groups: PCA over log-key counts, invariant mining, workflow-based (p. 1).
- Challenges listed: logs are unstructured and differ per system; detection must be online/streaming; must catch unknown anomaly types, so binary classifiers trained on labelled anomalies are ruled out; concurrency interleaves messages; prior work uses only the log key and drops parameter values and timestamps (pp. 1-2).
- Headline claim: on HDFS, trained on less than 1% of entries (normal only), "almost 100% detection accuracy on the remaining 99%" (p. 2). Note this "almost 100%" is softer in the actual results (F 0.96, p. 10).
- User feedback on false positives updates the model online (p. 2).

### 2. Preliminaries
- **2.1 Log parser.** Each entry becomes a log key (the constant string of the print statement, parameters replaced by `*`) plus a parameter vector. Example: "Took 10 seconds to build instance." gives key "Took * seconds to build instance." (p. 2). Identifiers like `block_id` (HDFS) or `instance_id` (OpenStack) group entries into sessions (p. 2). Parser used: Spell, the authors' own LCS-based streaming parser [9] (p. 2).
- DeepLog keeps parameter values and the time since the previous entry in a vector, which earlier work dropped (p. 2). Table 1 shows OpenStack VM-deletion entries parsed this way (p. 3).
- **2.2 Architecture (Fig. 1, p. 3).** Three parts: log-key model, per-key parameter-value model, workflow model. Training uses normal logs only. At detection, a new entry is checked first by key; if the key is normal, then by its parameter vector. Either one abnormal means anomaly. If a user says it is a false positive, models are updated (p. 3).
- **2.3 Threat model.** Assumes logs are not tampered with and the attacker cannot change source code or logging (p. 3). Two attack types: those that change execution (DoS slowdowns, BROP restarts, aborted tasks) and those that leave traces via monitoring like IDS (p. 3).

### 3. Anomaly detection
- **3.1 Execution path anomaly.** Next-key prediction as multi-class classification over the n distinct keys. Input is a window of the h most recent keys; output is a probability over all keys (p. 3). Training pairs come from sliding windows over normal sequences; example with h=3 (p. 4). At detection, the observed key is normal if among the top-g most likely keys (p. 4). Reason for top-g: several next keys can be normal (e.g. "Waiting for * to respond" vs "Connected to *") (p. 4).
- **3.1.1 N-gram baseline.** Counts-based conditional probability with window N; they set h = N (p. 4).
- **3.1.2 LSTM.** Stacked LSTM, one-hot input, softmax output, categorical cross-entropy loss (pp. 4-5, Fig. 3).
- **3.2 Parameter value and performance anomaly.** A matrix baseline (PCA, SOM over a sparse key-by-time matrix) is argued to fail: sparse, order of concurrent keys is arbitrary, and no auto-correlation (p. 5). DeepLog instead treats each key's parameter-vector sequence as a separate multivariate time series and fits one LSTM per key, with z-score normalisation from training data and MSE loss (p. 5). Threshold: split normal training data into train and validation, model validation errors as a Gaussian, flag values outside a high confidence interval (p. 5). Because the time gap to the previous entry is one dimension, slowdowns show up (pp. 5-6).
- **3.3 Online update.** A user-labelled false positive becomes a new training pair, weights are fine-tuned, no retraining from scratch (p. 6).

### 4. Workflow construction from multi-task execution
- Goal: build a finite state automaton per task from an interleaved log, to help diagnosis. The authors say the workflow is "less effective" than the LSTM for detection but "very useful" for diagnosis (p. 6).
- CloudSeer (prior workflow method) only handles ERROR-level or missing entries and needs one task per log (p. 6).
- **4.1** Assumes tasks do not overlap in time, but keys can be shared across tasks and threads can run inside a task (p. 6).
- **4.2 LSTM-based separation.** If the prediction is uncertain, first try longer h. If still uncertain ("divergence point"): concurrency if the candidate keys appear one after another and predictions get more certain; new task if each candidate leads to its own deterministic chain (pp. 6-7, Fig. 4). Heuristic: a "new task" with very few keys (e.g. 3) always after task Tp is treated as an if-else branch (p. 7). Loops are found as repeated fragments (p. 7).
- **4.3 Density clustering.** Co-occurrence matrix p_d(i,j) = f_d(ki,kj) / (d·f(ki)) (Table 2, p. 7). Grow chains while co-occurrence exceeds τ (e.g. 0.9); concurrency if p_d rises with d (pp. 7-8).
- **4.4 Using the workflow.** Set h as the length of the shortest workflow and g as the max branches at any divergence point (p. 8). Diagnosis example (Fig. 5, p. 8): history [26, 37, 38] predicts 39 but 67 ("Error from libvirt during unfilter") appears; the workflow places the error during cleanup after VM destroy.
- **4.5** Prior workflow mining works on one task only; this handles many tasks and concurrency (p. 8).

### 5. Evaluation
- Built with Keras on TensorFlow (p. 8).
- **5.1.1 Baselines.** PCA (offline, session count vectors, residual subspace), IM (invariants over the same matrix), TFIDF (an LSTM binary classifier that needs labelled anomalies and needs the whole file for smoothing), N-gram (pp. 8-9). CloudSeer not compared because it does not work on HDFS (only 3 of 29 HDFS keys appear the same number of times per session) (p. 9).
- **5.1.2 Data.** HDFS: 11,197,954 entries, about 2.9% abnormal, labelled by Hadoop experts (p. 9). OpenStack: Mitaka on CloudLab, 1 control, 1 network, 8 compute nodes; 1,335,318 entries, about 7% abnormal; VM tasks scheduled by the regex `(Create (Stop Start){0,3} (Pause Unpause){0,3} (Suspend Resume){0,3} Delete)+`; INFO logs from nova-api, nova-scheduler, nova-compute; three injected anomaly types: neutron timeout during create, libvirt error during destroy, libvirt error during cleanup (p. 9).
- **Split.** Sessions grouped by `block_id` / `instance_id` (p. 9). HDFS training = 4,855 normal sessions parsed from the **first 100,000 log entries** (under 1% of 11,197,954) (p. 9). So the split is "first part of the file for training, the rest for test". For OpenStack the training set is 831 normal sessions, but the paper does not say how these were chosen (Table 3, p. 9). TFIDF additionally trains on 1,638 (HDFS) and 50 (OpenStack) abnormal sessions (Table 3, p. 9).
- **Granularity.** DeepLog works per entry, but for comparison a session is abnormal if any one key in it is flagged (p. 9).
- Defaults: g = 9, h = 10, L = 2 layers, α = 64 memory units (p. 9). Baselines: "we explored their parameter space and report their best results" (pp. 9-10). N-gram uses N = 1 because it is best (p. 10).
- **5.1.3 Comparison.** See tables below. Top-g CDF on HDFS: 88.9% of normal next keys are the top-1 prediction, 96.1% in top-2, 99.8% in top-5 (p. 10). OpenStack I: IM recall 1.0 but precision 0.02 because random task repetitions break its invariants; OpenStack II (deterministic `(Create Delete)+`, 5,544 normal, 170 anomalous) was generated to test this; then PCA recall drops to 0.02 because the data has too little variance (p. 10).
- **5.1.4 Sensitivity.** One parameter varied at a time; DeepLog is "fairly stable" (p. 10, Fig. 8). Larger g gives higher precision, lower recall (p. 10). Prediction cost about 1 ms per entry on "our standard workstation" (p. 10).
- **5.2 Parameter values.** OpenStack VM creation with multiple simulated users; network from controller to compute throttled at two points to mimic a DoS (p. 11). Fig. 9: keys 53 and 56 cross the CI thresholds exactly at the two throttles; keys 25 and 45 stay normal. Key 53's anomaly is in the elapsed-time column; key 56 ("Took * seconds to build instance") in the seconds value (p. 11).
- **5.3 Online update.** Blue Gene/L, 4,747,963 entries, 348,460 anomalous; chosen because many keys only show up in certain periods (p. 11). Train on first 1% or first 10%, test on the rest; L = 1, α = 256, g = 6, h = 3 (p. 11). An assumed end user labels every flagged false positive, which is used to update the model (p. 11). Results in Fig. 10 and Table 5.
- **5.4 Security case studies.** HDFS "Namenode not updated after deleting block" is a missing key; "Redundant addStoredBlock" is an extra key (p. 12). VAST 2011 MC2: 5 of 6 ground-truth suspicious activities detected; missed the first appearance of an undocumented IP; one false positive from a bursty repeated message (Table 6, p. 12). BROP: repeated nginx segfault lines in the kernel log are "easily detected" (p. 12). No numbers given for BROP.
- **5.5 Task separation.** Both methods "could successfully separate all tasks" on an OpenStack log; clustering needs τ in [0.85, 0.95]; τ = 1 breaks because background processes interleave (p. 12). Fig. 11 (p. 13) shows the VM-creation workflow; the slow key 53 follows key 52 "Creating image", so the delay is in image creation, which "may reveal" slow network (p. 12).

### 6. Related work
- Rule-based tools (Beehive, Swatch, SEC, PerfAugur, etc.) need domain knowledge (pp. 12-13).
- Generic methods: parse, then count vectors per session or window, then PCA/IM; offline and session-level only (p. 13).
- Supervised methods need labelled anomalies and miss unknown ones (p. 13).
- Workflow mining helps diagnosis more than detection; prior work assumes one task (p. 13).
- Diagnosis tools DISTALYZER (compare problem log to normal log), LogCluster, Stitch work after detection, not for detection (p. 13).

### 7. Conclusion and future work
- Per-entry detection using key, timestamp and parameters; task separation; online update (p. 13).
- Future work: other RNNs; and "integrating log data from different applications and systems to perform more comprehensive system diagnosis (e.g., failure of a MySQL database may be caused by a disk failure as reflected in a separate system log)" (p. 13). This is a cross-layer RCA idea they leave open.

### 8. Acknowledgment and references
- NSF grants 1314945 and 1514520; NSFC 61729202 (p. 13). References 1-45 (pp. 13-14). No appendix.

## Tables and figures explained

- **Table 3 (p. 9), data split (unit: session).** HDFS train 4,855 normal (TFIDF also 1,638 abnormal); test 553,366 normal + 15,200 abnormal; 29 keys. OpenStack train 831 normal (TFIDF also 50 abnormal); test 5,990 normal + 453 abnormal; 40 keys. Meaning: tiny vocabularies (29 and 40 keys), which makes next-key prediction an easy task. Test sets are very imbalanced (HDFS about 2.7% abnormal sessions).
- **Table 4 (p. 10), HDFS FP / FN.** PCA 277 / 5,400; IM 2,122 / 1,217; TFIDF 95,833 / 1,256; N-gram 1,360 / 739; DeepLog 833 / 619. My check: DeepLog TP = 15,200 − 619 = 14,581, so precision = 14,581 / 15,414 = 0.946 and recall = 0.959, matching Fig. 6a. 833 FPs out of 553,366 normal sessions is a false-alarm rate of about 0.15%. The gain over N-gram with N = 1 (a model that looks at only the last key) is small: 527 fewer FPs and 120 fewer FNs.
- **Fig. 6a (p. 10, seen as image), HDFS precision / recall / F.** PCA 0.98 / 0.67 / 0.79; IM 0.88 / 0.95 / 0.91; N-gram 0.92 / 0.96 / 0.94; DeepLog 0.95 / 0.96 / 0.96. Meaning: DeepLog's F lead over a 1-gram counter is 2 points. Most of the lift over PCA is recall.
- **Fig. 6b (p. 10, seen as image), top-g CDF.** g=1: 0.889, 2: 0.961, 3: 0.981, 4: 0.993, 5: 0.998, then 0.9994 and 0.9998 by g=9 to 11. Meaning: on normal HDFS data the next key is almost always one of a handful of candidates. The text says at g = 5 "the anomaly detection rate is 99.994% (only one anomalous session was undetected)" (p. 10). This does not fit Table 4 (619 FN at default g = 9, and Fig. 8c says lower g gives higher recall, so g = 5 should not miss only 1 of 15,200 unless something else is meant). Unclear; flagged below.
- **Fig. 7 (p. 10, seen as image), OpenStack.** I: PCA 0.77 / 0.99 / 0.87; IM 0.02 / 1.0 / 0.05; N-gram 0.91 / 1.0 / 0.95; DeepLog 0.96 / 1.0 / 0.98. II: PCA 1.0 / 0.02 / 0.03; IM 0.83 / 1.0 / 0.91; N-gram 0.83 / 1.0 / 0.91; DeepLog 0.94 / 0.99 / 0.97. Meaning: each classic baseline fails on one data shape (IM on random repeats, PCA on very regular data); DeepLog is consistent on both. Again N-gram is close on OpenStack I (3 points F).
- **Fig. 8 (p. 10, seen as image), sensitivity.** All curves stay in about 0.85 to 0.98 across L = 1..5, α = 32..256, g = 7..12, h = 5..10. L = 1 has the lowest precision (about 0.85). Meaning: on HDFS the hyperparameters do not matter much, but this is on the test data itself, one parameter at a time.
- **Fig. 9 (p. 11, seen as image), parameter-value MSE per VM id.** Keys 25 and 45 stay under the 98/99/99.9% CI lines (key 45 is spiky but stays under). Keys 53 and 56 have clear spikes over all lines at the two throttle points (key 53 near VM id about 120 and 170; key 56 near 130 and 175, read from the plot). Key 56 also has smaller spikes near the 98% line. Meaning: a qualitative demo with 2 injected events; no precision/recall, no count of false alarms across many keys.
- **Fig. 10 (p. 11, seen as image), BGL online update.** 1% training: precision 0.16 → 0.82, recall 1.00 → 1.00, F 0.27 → 0.90. 10% training: precision 0.16 → 0.88, F 0.28 → 0.93. FP rate 40.1% → 1.7% (1%) and 38.2% → 1.1% (10%) (p. 12). Meaning: without feedback DeepLog is unusable on BGL (4 of 5 alarms are false). The fix needs a person to label every false alarm, i.e. test-set labels flow into the model.
- **Table 5 (p. 12), cost per entry.** Without update 1.06 ms (1%) / 1.11 ms (10%); with update 3.48 ms / 2.46 ms. Meaning: roughly 1,000 entries per second on one workstation; hardware not given.
- **Table 6 (p. 12), VAST 2011.** DoS, port scans (3), socially engineered attack detected; undocumented IP not detected. 5 of 6, one FP.
- **Figs. 4, 5, 11 (pp. 7, 8, 13).** Illustrations of task separation, loop finding, and workflow-based diagnosis. Fig. 4 seen as image. No numbers.

## Key findings to cite (with page numbers)

- DeepLog trains on normal data only; HDFS training is 4,855 sessions from the first 100,000 log entries, under 1% of 11,197,954 (p. 9).
- HDFS F-measure 0.96 vs N-gram 0.94, IM 0.91, PCA 0.79 (p. 10, Fig. 6a); 833 FP and 619 FN (p. 10, Table 4).
- OpenStack F-measure 0.98 (I) and 0.97 (II) (p. 10).
- 88.9% of normal next keys are DeepLog's top-1 prediction on HDFS (p. 10).
- Prediction cost about 1 ms per log entry (p. 10); 1.06 to 3.48 ms amortised with updates (p. 12).
- Online feedback cuts BGL false positive rate from 40.1% to 1.7% with 1% training data (p. 12).
- Parameter-value model detects two injected network throttles via elapsed-time and "Took * seconds" values (p. 11).

## Quotable sentences

> "we view log entries as elements of a sequence that follows certain patterns and grammar rules" (p. 1)

> "DeepLog only depends on a small training data set that consists of a sequence of 'normal log entries'." (p. 2)

> "This workflow model can also be used to detect execution path anomalies, but it is less effective compared to DeepLog's LSTM model ... However, the workflow model is very useful towards enabling users to diagnose what had gone wrong" (p. 6)

> "Further investigation following this procedure may reveal that it was caused by slow network speed from control node to compute node." (p. 12)

> "integrating log data from different applications and systems to perform more comprehensive system diagnosis (e.g., failure of a MySQL database may be caused by a disk failure as reflected in a separate system log)" (p. 13)

## Methodology weaknesses and things glossed over

- **Baselines tuned on test.** "We explored their parameter space and report their best results" (pp. 9-10). There is no separate validation set for this. N = 1 is chosen for N-gram because it "shows the best performance" (p. 10). DeepLog's own sensitivity study (Fig. 8) is also on the test data.
- **One split, no repeats.** One run per setting; no seeds, no variance, no confidence intervals. Differences of 2 F points (DeepLog vs N-gram on HDFS) are not tested for significance.
- **OpenStack split not described.** How the 831 training sessions were picked is not stated (Table 3, p. 9).
- **Weak N-gram ablation.** A 1-gram (one previous key) gets F 0.94 on HDFS and 0.95 on OpenStack I. So most of the signal is local, and the LSTM's "long-range" claim adds only a few points.
- **Inconsistent HDFS claim.** "99.994% (only one anomalous session was undetected)" at g = 5 (p. 10) does not match 619 FN at g = 9 (Table 4) and the precision-recall direction in Fig. 8c. The intro's "almost 100% detection accuracy" (p. 2) overstates the 0.96 F.
- **Online update uses ground truth.** BGL "with online training" assumes a user who correctly labels every false positive (p. 11). That is label leakage from the test set into the model. Cost of this human effort is not counted. Also, only FPs are fed back; whether updates teach the model to accept real anomalies is not studied.
- **Parameter-value and workflow results are qualitative.** Two injected throttles shown in a plot (Fig. 9); "successfully separate all tasks" with no metric (p. 12); diagnosis is one worked example (Fig. 5, Fig. 11). No measure of diagnosis accuracy.
- **Self-made faults.** OpenStack anomalies are three injected types; OpenStack II was generated after seeing IM fail, to test a hypothesis (p. 10). Fine as a probe, but the data design follows the results.
- **Session-level scoring.** The per-entry claim is not evaluated per entry; a session counts as caught if any key is flagged (p. 9). This can hide whether the flagged key is the faulty one.
- **Parser dependency.** Results rely on Spell (the authors' parser, p. 2); parsing errors are not studied.
- **Hardware unstated.** "Our standard workstation" (p. 10); timing numbers cannot be reproduced.
- Outside this paper (my note, not from the PDF): later studies re-examined HDFS-based deep log detectors and found results sensitive to split and data leakage. To cite this, find and read that work first.

## Open questions the paper leaves

- How much does the LSTM beat a simple model when splits, tuning and repeats are fair? Not answered here. Our work does not test DeepLog, but our frozen dev/test protocol is the kind of design this needs.
- Can the workflow "diagnosis" point to a root cause, not just a position in a task? The paper stops at "may reveal" (p. 12). Our blueprints go from symptom to a named root cause with a decision rule, so we answer a related but stronger question.
- Cross-source diagnosis (app log + system log, p. 13): left as future work. Our kernel traces plus app data are one route to it.
- What happens when performance problems do not change the log at all (no new key, no slow logged step)? DeepLog cannot see them. Kernel traces can (CPU throttling, scheduler delay, I/O wait). We can give examples from our runs.

## How we can use it

- **Related-work sentence (draft):** "Log-based anomaly detectors such as DeepLog (Du et al., 2017) learn normal log-key sequences with an LSTM and flag deviations; they detect that a run is abnormal but leave root-cause diagnosis to a human reading a mined workflow. Our work instead diagnoses performance problems from kernel traces with written, problem-specific procedures."
- **Method to borrow:** The "normal only" training idea and per-key time-gap modelling are close to our latency signals (a slow step is a large gap between two events). The Gaussian-error threshold fitted on held-out normal data is a simple, defensible way to set thresholds without labels; useful if a blueprint tool needs a learned cutoff.
- **Compare with our results:** No direct numeric comparison: they do detection on logs (session F-measure), we do RCA on kernel traces (correct root cause). We can contrast the evaluation design: they have one split, test-tuned baselines and label feedback; we have frozen dev/test, held-out test, wrong/no-blueprint controls.
- **Expert knowledge:** DeepLog is explicitly knowledge-free ("does not rely on any domain-specific knowledge", p. 13). Our blueprints encode expert knowledge on purpose. A reviewer may ask why not learn from data like DeepLog. Answer: DeepLog-style learning gives an "anomaly" flag, not a cause, and needs logs that reflect the problem; our blueprints give a cause and work on kernel data with no labels for training.
- **Threats a reviewer could raise against us based on it:** (1) Did we tune blueprints or thresholds on test runs, as DeepLog did for baselines? Our frozen protocol must show we did not. (2) Is our improvement over a simple baseline real? DeepLog vs 1-gram is a warning; we should include a simple baseline (e.g. rule on one metric). (3) Do repeated runs of the same problem leak into test? Their HDFS split is by file position; ours must be by run and problem.
- **Weakness or reviewer comment of ours it helps fix:** To verify against PLAN.md ids (not checked in this task).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Modality: logs only (application/system logs; BGL; IDS; one kernel log with nginx segfaults, p. 12). No kernel tracing, no metrics, no distributed traces.
- Performance angle: the parameter-value model uses the time gap between log entries and logged durations to catch slowdowns (pp. 5, 11). This is the log version of the latency signals we read from kernel events. A real limit is that it only sees steps the developer chose to log.
- Diagnosis: the workflow automaton localises where in a task the anomaly happened (Fig. 5, Fig. 11). That is localisation, not root cause. Our blueprints and agent aim at the cause (e.g. CPU cap, lock wait).
- Future work on combining logs from different layers (p. 13) supports our cross-layer motivation.
- No agentic or LLM component (2017).

## To verify

- Full proceedings title (likely "Proceedings of the 2017 ACM SIGSAC Conference on Computer and Communications Security") is not printed in the PDF; booktitle above uses only "CCS'17" as printed.
- Meaning of "anomaly detection rate is 99.994% (only one anomalous session was undetected)" at g = 5 (p. 10) versus 619 FN in Table 4.
- How the 831 OpenStack training sessions were selected (Table 3, p. 9).
- PLAN.md reviewer ids this paper maps to.
- The later re-evaluation studies of DeepLog on HDFS (split and leakage effects) mentioned above are from my background knowledge, not this PDF.

## Terms

- Log key: the fixed text of a print statement, with variable parts replaced by `*`, used as a "word" for the model.
- Log parser: a tool that turns free-text log lines into a log key plus a list of parameter values.
- Session: a group of log entries that share an identifier (like an HDFS block id or a VM instance id), treated as one unit to judge normal or abnormal.
- LSTM (Long Short-Term Memory): a type of recurrent neural network that reads a sequence step by step and keeps a memory of earlier steps.
- Top-g rule: a log key counts as normal if it is among the g keys the model thinks are most likely to come next.
- N-gram model: a counting model that predicts the next item from only the previous N items.
- PCA (Principal Component Analysis) for logs: an offline method that flags sessions whose log-key counts do not fit the main patterns of variation.
- Invariant Mining (IM): a method that finds simple count rules that hold in most sessions (e.g. "open" count equals "close" count) and flags sessions that break them.
- Workflow model / finite state automaton (FSA): a graph of the normal order of log keys for a task, used to see where in a task an anomaly happened.
- Divergence point: a place in a log sequence where several next keys are possible, either because of parallel threads or because a new task starts.
- Co-occurrence matrix: a table of how often two log keys appear within a given distance of each other.
- Online update: changing the model's weights during use, here from user-labelled false alarms, without retraining from scratch.
- False positive / false negative: a normal case flagged as anomaly / an anomaly that was missed.
- F-measure: the harmonic mean of precision and recall, one number that balances both.
- BROP (Blind Return Oriented Programming): an attack that repeatedly crashes a server that auto-restarts, to learn enough to run attacker code.
