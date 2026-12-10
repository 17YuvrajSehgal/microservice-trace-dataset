# Deep Learning or Classical Machine Learning? An Empirical Study on Log-Based Anomaly Detection

## Citation

- **APA:** Yu, B., Yao, J., Fu, Q., Zhong, Z., Xie, H., Wu, Y., Ma, Y., & He, P. (2024). Deep learning or classical machine learning? An empirical study on log-based anomaly detection. In *2024 IEEE/ACM 46th International Conference on Software Engineering (ICSE '24)*, Lisbon, Portugal. ACM. https://doi.org/10.1145/3597503.3623308
- **In-text:** (Yu et al., 2024)
- **PDF:** `research-docs/papers/claude-recommendations/3597503.3623308.pdf`
- **Version:** Published version (ACM, ICSE '24, 13 pages, p. 1). Page numbers here are the PDF's own 1 to 13. Proceedings page range or article number is not printed in the PDF.
- **Cite key:** yu2024dlvsclassical

**Venue/year correction:** the task brief called this "ESEC/FSE'23". The PDF itself says ICSE '24, April 14-20, 2024, Lisbon (p. 1, ACM Reference Format). The file name keeps "2023" as instructed, but cite it as ICSE 2024.

```bibtex
@inproceedings{yu2024dlvsclassical,
  author    = {Yu, Boxi and Yao, Jiayi and Fu, Qiuai and Zhong, Zhiqing and Xie, Haotian and Wu, Yaoliang and Ma, Yuchi and He, Pinjia},
  title     = {Deep Learning or Classical Machine Learning? An Empirical Study on Log-Based Anomaly Detection},
  booktitle = {2024 IEEE/ACM 46th International Conference on Software Engineering (ICSE '24)},
  year      = {2024},
  publisher = {ACM},
  address   = {Lisbon, Portugal},
  pages     = {},
  doi       = {10.1145/3597503.3623308}
}
```

## Why it matters for our paper (2–4 lines)

It is a strong, citable warning that complex models often lose to simple baselines once baselines are tuned and data leakage is checked. Reviewers will expect the same discipline from us: a simple non-LLM baseline (our tools-only sweep, a threshold rule, a nearest-neighbour matcher), a check that test runs are not near-copies of dev runs, and cost/time reported next to accuracy. Use it in related work (evaluation practice) and in threats to validity.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study plus a small comparison framework (LightAD) |
| Data source | Five public log datasets: HDFS, BGL, Thunderbird, Spirit, Liberty (p. 4) |
| Scope (country, system, domain) | Log-based anomaly detection; one distributed file system (HDFS) and four supercomputers |
| Period | Data from 2005-2007 (supercomputers) and 2009 (HDFS) (p. 10) |
| Sample size (N, unit) | HDFS 11,175,629 messages (16,838 anomalous blocks); BGL 4,747,963; Thunderbird 10M; Spirit 7,983,345; Liberty 10M messages (Table 1, p. 4) |
| Main method | Compare 3 simple models (KNN, decision tree, single-hidden-layer net) with 3 DL models (CNN, LogRobust, NeuralLog); measure accuracy, train/inference/preprocessing time; measure train-test duplication; re-test on deduplicated HDFS |
| Evaluation (metric, baseline) | Precision, recall, F1; wall-clock seconds; 5 runs averaged (p. 4) |
| Main finding (one line, with number) | A simple method matches or beats the best DL method on all 5 datasets; on Thunderbird, 1-NN gets F1 0.9970 vs NeuralLog 0.9345 and trains about 1,000x faster (10.2 s vs 10,218.6 s) (Tables 2 and 4, pp. 5-6) |

## Section-by-section notes

### Abstract

- Claim: simple algorithms (KNN, SLFN) beat DL methods (e.g., CNN) on accuracy and time on five public datasets (p. 1).
- Headline example: on Thunderbird, KNN trains 1,000 times faster than NeuralLog with F1 higher by 0.0625 (p. 1).
- Three reasons given: redundant preprocessing, dataset simplicity, and the binary-classification nature of the task (p. 1).
- Proposes LightAD, which tunes hyper-parameters automatically and weighs accuracy against training and inference time (p. 1).
- Message: people proposing expensive models "should benchmark their work against lightweight algorithms" (p. 1).

### 1. Introduction

- Motivation is cost of downtime (e.g., up to $300,000 per hour, p. 1; Amazon $2,646,501 in 13 minutes, p. 2). These are cited marketing figures, not part of the study.
- Logs are huge (50 GB, about 200 million lines per hour in some cloud systems, p. 2).
- Gap: no one compared DL log vectorizers (parsers, BERT) against a plain baseline that removes variables and splits into word tokens (p. 2).
- Inspired by Fu and Menzies "easy over hard" advice (p. 2).
- Three RQs: RQ1 do DL methods beat simple ones; RQ2 why not; RQ3 when do we need DL (p. 2).
- Preview of results: after removing repeated sequences in HDFS, simple methods still get F1 0.9406-0.9410 vs deep 0.8017-0.9244 (p. 2).
- They say prior DL papers over-claim because of (1) weak baselines, (2) poor hyper-parameter tuning, (3) ignored time cost (p. 2).
- Four contributions listed (pp. 2-3).

### 2. Background

- 2.1 Workflow (Fig. 1, p. 4): with parsing = collect, parse to templates, group (fixed, sliding, or session windows), extract features. Without parsing = collect, clean text, neural encoding (BERT) (p. 3).
- Three vector types from earlier work: sequential (event index order), quantitative (event counts), semantic (language model embedding) (p. 3).
- 2.2 Chosen models (p. 3): simple = KNN, SLFN, DT. Deep = CNN (Lu et al.), LogRobust (attention Bi-LSTM on semantic vectors), NeuralLog (BERT + Transformer, no parser).
- They define "simple" by (1) architecture size and (2) compute cost (pp. 3-4). Note a typo: the text says "SVM, DT, and SLFN" are simpler (p. 3) but SVM is not one of their models.

### 3. Experimental setup

- Hardware: one Linux workstation, 192 GB RAM, "GeForce RTX A6000" GPU, Red Hat 4.8.5-28 (p. 4).
- Datasets (Table 1, p. 4). HDFS is labelled per block (session). The four supercomputer sets are labelled per message (alert tag vs "-").
- Thunderbird, Spirit, Liberty: only a chronological subset of 4.7%, 3.9%, 3.7% is used (p. 4).
- Split: HDFS random 80/20. Supercomputer sets chronological 80/20 (p. 4).
- DT, LogRobust, NeuralLog, CNN from open-source code; KNN and SLFN written by the authors (p. 4).
- DL methods with a parser use Drain. Simple methods use no parser: tokenize, drop tokens with digits (p. 4).
- "We evaluate each model five times and take their average results" (p. 4). No spread (std/CI) is reported anywhere.
- Metrics: precision, recall, F1 (pp. 4-5).

### 4.1 RQ1: do DL methods beat simple ones?

- HDFS preprocessing for simple models: drop header, split by space, remove tokens with digits, group by block ID, count events (Fig. 2, p. 6).
- Message-level sets: no vectors at all. Each test message gets the label of its nearest training message by Jaccard distance on token sets (Eq. 1, p. 5). This is 1-nearest-neighbour on token sets.
- "To ensure fairness" they use window size 10 and stride 10 at evaluation, like the DL methods (p. 5). How window labels are formed from per-message predictions is not explained.
- DL models use original paper settings; grid search with cross-validation when not given. Simple models also grid-searched; KNN uses k = 1 (p. 5).
- DT and SLFN are N/A on the message-level sets because the Jaccard setup gives no vectors (p. 5). So on four of five datasets the "simple" side is only 1-NN.
- Accuracy: Table 2 (p. 5). Low-data test with 1% training: Table 3 (p. 6).
- Time: Tables 4 and 5 (p. 6). CNN and LogRobust run out of memory on Spirit even with 192 GB RAM (p. 5).
- RQ1 answer: DL methods are neither more accurate nor faster (p. 6).

### 4.2 RQ2: why?

- 4.2.1 Redundant preprocessing (pp. 6-7). Supercomputer logs are labelled per line, so grouping lines into windows is not justified. Re-running NeuralLog with window size 1 instead of 10 raises F1 by 0.0007 (BGL), 0.0401 (Thunderbird), 0.0077 (Spirit), but it still stays below KNN (Fig. 5, p. 7).
- 4.2.2 Dataset simplicity / leakage (p. 7). They count how many test items appear exactly in the training set. Over 98% on all sets except BGL (about 55%) (Table 6). A "naive match" rule (copy label if exact match, else coin flip) gets F1 0.9968 on HDFS and 1.0 on Liberty, which beats all DL models on HDFS (p. 7).
- Deduplicated HDFS: only 589 log vectors remain (p. 7). All methods drop. Simple ones stay above 0.9 F1; deep ones fall to about 0.8 (Table 7, p. 8). With Bayesian tuning, simple ones reach about 0.94 and CNN rises to 0.9244; LogRobust 0.8017 and NeuralLog 0.8464 (p. 7).
- They do not deduplicate the supercomputer sets because message-level dedup "seems to be far divorced from real-world scenarios" (p. 7).
- 4.2.3 Binary classification (p. 8). Argument, not experiment: KNN/DT work when test looks like train; an SLFN can form arbitrary decision regions (Huang et al.). LogRobust's use of event order may even hurt on HDFS, because HDFS labels were made from event count vectors (p. 8).

### 4.3 RQ3: when do we need DL?

- Prior papers compare against too few baselines: LogRobust and NeuralLog only use LR and SVM; CNN uses no simple baseline (p. 8).
- Weak tuning example: NeuralLog paper reports SVM F1 0.96 using Loglizer's linear SVM; the authors say a polynomial-kernel SVM reaches 0.99 on HDFS (p. 8). No table backs this 0.99.
- LightAD (Fig. 6, p. 8; Fig. 7, p. 10): put simple baselines and the proposed model in a pool; tune each with Bayesian optimisation on a ModelGain score; pick the best.
- ModelGain (Eq. 2, p. 9) = weighted sum of normalised F1, normalised train time per sequence, normalised inference time per sequence. Constants: F0 = 0.2, F~0 = 0.8, T0 = -0.03, T~0 = 0, T1 = -0.002, T~1 = 0 (p. 9).
- Procedure (Fig. 7, p. 10): initial 10 x |space| runs, then Bayesian (Gaussian process) steps up to 10 x |space|^2. Step 7: "Return the model with the highest score on the test dataset". The caption says training and validation data. This is unclear and may mean selection on the test set.
- Only CNN is entered as "the proposed model" (p. 9). Result (Table 10, p. 10): DT wins under accuracy, inference, and balanced priorities; KNN wins under training priority. CNN is last every time.

### 4.4 Threats to validity

- External: all public log datasets are old (2005-2009); future work will collect new ones (p. 10).
- Internal: only supervised models (no DeepLog-style unsupervised); only partial use of three large datasets (p. 10).

### 5. Related work

- 5.1 Other "simple beats DL" studies: Cao et al. (LSTM 1,000x slower and less accurate), Menzies et al. (hundreds of times faster) (p. 10).
- 5.2 Log anomaly detection, supervised vs unsupervised, classical vs DL (p. 10).
- 5.3 Automated log analysis: logging, compression, parsing, mining (pp. 10-11).
- 5.4 Empirical log studies; closest is Le and Zhang "how far are we?" which found DL results depend on data selection and dataset traits. This paper adds Liberty (one more dataset) (p. 11).

### 6. Conclusion and 7. Data availability

- Recommend trying simple methods first and at least using them as baselines (p. 11).
- Future: new datasets (e.g., Apache Kafka) (p. 11).
- Code and data: github.com/BoxiYu/LightAD (ref [3], p. 11).

## Tables and figures explained

- **Fig. 1 (p. 4):** pipeline diagram only, no results.
- **Table 1 (p. 4):** dataset sizes. Note Liberty has 3,256,972 anomalies in 10M lines, i.e. about one in three lines is "abnormal". This is not a rare-event problem.
- **Table 2 (p. 5), full training data.** Best simple vs best deep F1: HDFS 0.9990 (DT) vs 0.9956 (NeuralLog); BGL 0.9802 vs 0.9641; Thunderbird 0.9970 vs 0.9345; Spirit 1.0000 vs 0.9587; Liberty 1.0000 vs 1.0000. Meaning: on HDFS and Liberty everyone is near perfect, so the gap is noise-level. The only real gaps are Thunderbird (+0.06) and Spirit (+0.04). CNN and LogRobust are weak on BGL (F1 0.74-0.75) because of low precision (about 0.60), so they raise many false alarms there.
- **Fig. 4 (p. 6):** bar chart of (best simple - best deep) for P, R, F1. Viewed as image. Largest: Thunderbird recall +0.0975, F1 +0.0625. The HDFS F1 bar says 0.0044, but Table 2 gives 0.9990 - 0.9956 = 0.0034. Small inconsistency.
- **Table 3 (p. 6), 1% training data.** Deep methods collapse on Spirit (CNN F1 0.0440, LogRobust 0.0321, NeuralLog 0.3430), while 1-NN keeps 0.9135. On HDFS DT keeps 0.9856. Meaning: with tiny training sets, memorising neighbours still works because test lines repeat training lines; DL models do not converge.
- **Table 4 (p. 6), seconds.** NeuralLog trains for 5,188-10,219 s; KNN for 1.9-10.2 s. HDFS: KNN train 1.87 s vs NeuralLog 6,044 s (3,225x). Inference gaps are much smaller: on HDFS, KNN 2.31 s vs CNN 2.77 s, almost the same. The big "1,000x" claims are about training, not inference, and NeuralLog is the slowest deep model, so the ratios use the most extreme comparison.
- **Table 5 (p. 6), preprocessing seconds.** Their tokenizer: 23.8-75.1 s. BERT encoding: 205-568 s (4x-12x slower). Drain + semantics: 435-1,245 s (13.6x-19.3x slower); OOM on Spirit. I checked the ratios against the table; they hold.
- **Fig. 5 (p. 7):** NeuralLog window 1 minus window 10. F1 gains 0.0007 / 0.0401 / 0.0077 (BGL / Thunderbird / Spirit); precision drops slightly on BGL recall (-0.0023) and Spirit precision (-0.0101). Viewed as image. Meaning: windowing gives no benefit on per-line labels, but the gain is small except on Thunderbird. Calling the session window "useless" (p. 7) is strong for a +0.0007 change on BGL.
- **Table 6 (p. 7), leakage.** "% Duplicate" = share of test items that appear exactly in training. HDFS 99.96% (only 46 unique test sequences!), Spirit 99.98%, Liberty 100% (1 unique with their tokenizer), Thunderbird 99.46%, BGL about 55%. Naive match F1: HDFS 0.9968, Liberty 1.0, Spirit 0.8926, Thunderbird 0.8726, BGL 0.2222. Meaning: on four of five benchmarks the test set is almost entirely seen before. A lookup table nearly solves them. BGL is the only set with real novelty, and there naive match fails (0.22) while 1-NN (0.98) still works, so 1-NN does generalise on near-matches there.
- **Table 7 (p. 8), deduplicated HDFS.** Default settings: DT 0.9400, SLFN 0.9399, KNN 0.9105 vs CNN 0.8011, LogRobust 0.7979, NeuralLog 0.8005. Deep models get recall 1.0 but precision about 0.67, i.e. they flag nearly everything. After Bayesian tuning: simple 0.9406-0.9410; CNN 0.9244 (gap to DT now 0.0166); LogRobust 0.8017; NeuralLog 0.8464. Meaning: with tuning, the CNN gap is small. With 589 vectors and an 80/20 split, the test set is about 118 items (my estimate, not stated), so 0.0166 F1 may be one or two items.
- Note: NeuralLog "Original HDFS" F1 is 0.9977 in Table 7 but 0.9956 in Table 2 (p. 5 vs p. 8). Same setting, different number; not explained.
- **Fig. 6 (p. 8):** LightAD diagram (pool, Bayesian optimiser, three goals, cross-validation, test data). Viewed as image.
- **Tables 8-9 (p. 9):** hyper-parameter ranges. Read as text. NeuralLog num_heads default 12 but range [2, 6]; the default is outside the tuned range.
- **Table 10 (p. 10):** ModelGain per priority. Accuracy-only: DT 0.7030, KNN 0.7000, SLFN 0.6824, CNN 0.5904. With F0 = 0.2 and F~0 = 0.8, ModelGain = (F1 - 0.8)/0.2, so DT 0.7030 means F1 about 0.9406 and CNN 0.5904 means F1 about 0.918. These do not exactly match Table 7 (DT 0.9410, CNN 0.9244). Probably a different run; not explained. The ranking is driven by the chosen weights and constants, which are hand-set.
- **Fig. 7 (p. 10):** LightAD steps (text box). Viewed as image.

## Key findings to cite (with page numbers)

- On all five public datasets, at least one simple method reaches the best precision, recall and F1 (p. 5).
- Thunderbird: 1-NN F1 0.9970 vs NeuralLog 0.9345; training 10.2 s vs 10,218.6 s (Tables 2, 4; pp. 5-6).
- With 1% training data on Spirit, CNN F1 0.0440 vs 1-NN 0.9135 (Table 3, p. 6).
- Test-train exact duplication exceeds 98% on HDFS, Thunderbird, Spirit, Liberty (Table 6, p. 7).
- A copy-the-label-if-seen rule gets F1 0.9968 on HDFS, beating all three DL models (p. 7).
- After deduplication of HDFS (589 vectors), tuned simple models get F1 0.9406-0.9410 vs DL 0.8017-0.9244 (p. 7, Table 7 p. 8).
- A baseline from a prior paper (linear SVM, F1 0.96) rises to 0.99 with a polynomial kernel (p. 8).
- CNN and LogRobust run out of memory on Spirit with 192 GB RAM (p. 5).

## Quotable sentences

> "Researchers proposing computationally expensive models should benchmark their work against lightweight algorithms to ensure a comprehensive evaluation." (p. 1)

> "Ineffective parameter tuning may provide a false conclusion that the proposed model is better than the naive ones." (p. 8)

> "Our findings serve as a cautionary tale for the log anomaly detection community, highlighting the need to critically analyze datasets and research tasks before adopting DL approaches." (p. 1)

> "However, all the existing public log datasets are old." (p. 10)

## Methodology weaknesses and things glossed over

- **No variance reported.** Five runs averaged (p. 4), but no std or CI. Many gaps are in the third or fourth decimal (HDFS, Liberty), so "simple wins" there is not shown to be real.
- **Simple side is mostly one model.** DT and SLFN are N/A on four of five datasets (p. 5). The "simple methods" claim on supercomputer data rests on 1-NN with Jaccard only.
- **Unclear window evaluation for KNN.** KNN predicts per message, but evaluation uses windows of 10 (p. 5). How window labels are built is not described, so it is unclear if the comparison with DL is on the same units.
- **Possible test-set selection in LightAD.** Fig. 7 step 7 picks the model with the highest score "on the test dataset" (p. 10). If model choice uses the test set, it is optimistic. The caption says train and validation; the text conflicts.
- **LightAD is tested on one tiny dataset and one challenger.** Only deduplicated HDFS (589 vectors) and only CNN as "proposed model" (p. 9). The weights and normalisation constants are hand-picked and decide the ranking.
- **Leakage fix only on HDFS.** They refuse to deduplicate supercomputer sets (p. 7), so the main Thunderbird/Spirit/Liberty wins stay on data where over 99% of test lines were seen in training. The paper itself shows these benchmarks mostly test memory.
- **Random split on HDFS** (p. 4) while supercomputer sets use time order. Random split raises leakage; this is not discussed as a factor.
- **Subsets of large datasets** (3.7-4.7%) chosen chronologically (p. 4); the chosen time slice may be easier or harder. Admitted in threats (p. 10).
- **Number inconsistencies:** Fig. 4 HDFS F1 delta 0.0044 vs 0.0034 from Table 2; NeuralLog HDFS F1 0.9956 (Table 2) vs 0.9977 (Table 7); Table 10 gains imply F1 values that differ from Table 7. Small, but they weaken trust in exact decimals.
- **Unbacked claim:** polynomial SVM reaching 0.99 (p. 8) has no table or setup.
- **RQ2.3 is an argument, not a test.** The "binary classification is easy" reason has no experiment; it is a restatement of the leakage finding plus a universal-approximation citation.
- **Time measurement details missing.** No mention of CPU vs GPU for simple models, threads, or repeats for timing. KNN "training" is just storing vectors, so 1,000x training speedups are partly by construction.
- **Motivation cost figures** (pp. 1-2) are from blogs, not from the study.

## Open questions the paper leaves

- Do simple baselines still win on new, recent datasets with less duplication? — Partly yes for us: our runs are recent and we can measure duplication between dev and test runs.
- How should leakage be measured when labels are per-message and messages repeat by design? — Our runs are labelled per run (per fault injection), so we can split by run and by problem; we can report it.
- Would unsupervised methods (DeepLog) show the same pattern? — Not our scope.
- Does the result hold for multi-class tasks (which fault, which root cause) rather than binary? — Yes, our RCA is multi-class (79 problems); we can test whether a simple nearest-neighbour or rule baseline matches the agent.
- How should accuracy and cost be combined fairly? — Our cost evaluation (tokens, time, dollars per diagnosis) could report a similar trade-off view.

## How we can use it

- **Related-work sentence (draft):** "Yu et al. (2024) showed that, on five public log benchmarks, tuned classical models such as 1-nearest-neighbour match or beat deep anomaly detectors while training up to three orders of magnitude faster, largely because over 98% of test items in four benchmarks also appear in training. We follow their advice: we report simple tool-only baselines next to the agent, split by run, and report cost next to accuracy."
- **Method to borrow:**
  - A "naive match" leakage check: for each test run, does a near-identical run (same problem, same environment, same signal) exist in dev? Report the share, like Table 6.
  - A trivial baseline that copies the label of the nearest dev run (e.g., by kernel-event histogram distance). If it scores high, our test set is too easy.
  - Report train/setup time and inference cost per diagnosis next to accuracy, as in Tables 4-5.
  - Tune baselines as well as the main method (their SVM example, p. 8).
- **Compare with our results:** our tools-only sweep plays the role of their "simple method". If the tools alone already decide most problems, a reviewer will ask what the LLM adds. We should show where the agent adds value (wrong/no-blueprint cases, selector, explanation, industry case), not only accuracy where tools already succeed.
- **Weakness or reviewer comment of ours it helps fix:** IDs from PLAN.md not checked (to verify). Relevant risks: (a) "is the LLM needed when a rule-based tool decides?"; (b) "are test runs near-copies of dev runs?" (1079 runs over 79 problems is about 14 runs per problem, all from the same rig); (c) "no variance over repeats".

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Data: logs only (text log lines), binary normal/abnormal. No kernel traces, no metrics, no app traces, no RCA, no LLM agent. No expert-knowledge encoding (no SOPs or runbooks).
- Real link is evaluation practice. Their main lesson, that benchmarks built from repeated runs of the same system leak heavily between train and test, applies directly to our 1079 labelled runs: repeated injections of the same fault give near-identical kernel traces. Our frozen dev/test protocol should report run-level duplication and a nearest-neighbour baseline.
- Second link: cost. They judge methods by accuracy plus time. Our agent is far more expensive than a trace-analysis script; we must show accuracy and cost together, and show cases where the cheap tool alone fails.

## To verify

- Proceedings page range and any article number (not printed in the PDF).
- Whether the brief's "ESEC/FSE'23" refers to a different paper; this PDF is ICSE '24 (p. 1).
- PLAN.md reviewer/threat IDs for the "How we can use it" line.
- Whether LightAD step 7 really selects on the test set (check the GitHub code, ref [3]).

## Terms

- Log anomaly detection: deciding automatically whether a log line or group of log lines shows abnormal system behaviour.
- Log parsing: turning raw log lines into fixed templates with the variable parts (numbers, IDs) replaced by placeholders.
- Drain: a widely used online log parser that groups log lines into templates with a fixed-depth tree.
- Session window: a group of log lines that share an ID (e.g., an HDFS block ID) and are labelled together.
- Fixed / sliding window: a group of a fixed number of consecutive log lines, either non-overlapping (fixed) or overlapping (sliding).
- Event count vector: a vector that counts how many times each log template appears in a window.
- KNN (k-nearest neighbour): a classifier that gives a new item the majority label of the k most similar training items.
- Jaccard distance: one minus the size of the overlap of two sets divided by the size of their union.
- SLFN (single hidden layer feed-forward network): the smallest multi-layer neural network, with one hidden layer.
- Decision tree: a model that splits the data by simple feature tests in a tree until each leaf gives a label.
- NeuralLog: a log anomaly detector that encodes raw log text with BERT and classifies it with a Transformer, without a parser.
- LogRobust: a log anomaly detector that uses semantic vectors of templates and an attention-based bidirectional LSTM.
- Data leakage (train-test duplication): when test items, or near-copies of them, also appear in training data, so scores measure memory more than generalisation.
- Bayesian optimisation: a hyper-parameter search that fits a surrogate model of the score (e.g., a Gaussian process) and picks the next setting to try from it.
- ModelGain: LightAD's single score that adds weighted, normalised F1, training time, and inference time.
- F1 score: the harmonic mean of precision and recall.
