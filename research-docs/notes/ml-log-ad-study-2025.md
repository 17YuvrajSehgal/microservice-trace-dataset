# A Comprehensive Study of ML Techniques for Log-Based Anomaly Detection (Ali et al., arXiv v5 2025)

## Citation

- **APA:** Ali, S., Boufaied, C., Bianculli, D., Branco, P., & Briand, L. (2025). A comprehensive study of machine learning techniques for log-based anomaly detection. *arXiv preprint* arXiv:2307.16714v5 [cs.SE].
- **In-text:** (Ali et al., 2025)
- **PDF:** `research-docs/papers/claude-recommendations/2025_A-Comprehensive-Study-of-Machine-Learning-Techniques-for-Log-based-Ano.pdf`
- **Version:** Preprint. arXiv:2307.16714v5, dated 23 Jun 2025 (p. 1). No journal name, volume or DOI is printed in the PDF. The funding note mentions an "Author Accepted Manuscript" (p. 60), so a published version probably exists; its page numbers will differ from the ones below.
- **Cite key:** ali2025comprehensive

```bibtex
@misc{ali2025comprehensive,
  author  = {Ali, Shan and Boufaied, Chaima and Bianculli, Domenico and Branco, Paula and Briand, Lionel},
  title   = {A Comprehensive Study of Machine Learning Techniques for Log-Based Anomaly Detection},
  year    = {2025},
  eprint  = {2307.16714},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {Version 5, 23 Jun 2025}
}
```

## Why it matters for our paper (2–4 lines)

This is a large, careful benchmark from Briand's group. Its main message: on the standard log datasets a plain Random Forest matches deep models and is cheaper and more stable. That supports our choice of simple, rule-like decision tools over learned models, and our habit of reporting cost and stability, not only accuracy. It also shows what a reviewer will ask of us: hyperparameter/setting sensitivity, repeats, timing, and a note that "easy" benchmarks hide differences. Use it in related work (log AD, ML vs simple methods) and in the evaluation/threats discussion.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical comparison study (benchmark) |
| Data source | 7 public labelled log datasets: HDFS, Hadoop, F-dataset (session-based); Hades, BGL, Thunderbird, Spirit (log-message-based) (pp. 19–21) |
| Scope (country, system, domain) | System logs from HPC (BGL, Thunderbird, Spirit), Hadoop/HDFS, OpenStack (F-dataset), Spark with faults (Hades) |
| Period | Not stated for the experiments; datasets are older public sets |
| Sample size (N, unit) | 9 techniques x 7 datasets; 278 hyperparameter settings; 54,210 tuning runs (~5.3 compute-years) + 1,755 test runs (~96 days) (p. 29) |
| Main method | Grid search, 5 repeats each, best setting re-trained and tested 5 times; window sizes 10–300 for message-based datasets (pp. 26–29) |
| Evaluation (metric, baseline) | Precision, recall, F1, specificity; re-train time, prediction time; spread of F1 and training time over the grid; Kruskal-Wallis + Dunn's test (pp. 22–31) |
| Main finding (one line, with number) | Supervised RF/SVM match deep models on F1 (Kruskal-Wallis p = 0.88, p. 33); RF is the most stable (HDFS F1 99.27–99.33 over its grid vs LogRobust 0.00–99.34, p. 36) |

## Section-by-section notes

### Abstract
- Argues that the focus on deep learning for log-based anomaly detection (LAD) is "somewhat arbitrary" (p. 1). Proposes four criteria: detection accuracy, time performance, and the sensitivity of each to hyperparameter tuning (p. 1).
- Claims: supervised traditional and deep ML are similar on accuracy and prediction time; traditional ML is less sensitive to tuning; semi-supervised methods are "significantly worse" (p. 2).

### 1. Introduction
- Most LAD work uses deep learning, after parsing logs into templates (e.g., with Drain) and grouping them into windows (p. 2).
- Points out that many studies report only the best hyperparameter setting, and few report time (p. 3).
- Techniques compared: supervised traditional (SVM, RF), supervised deep (LSTM, LogRobust, NeuralLog), semi-supervised traditional (OC-SVM), semi-supervised deep (DeepLog, Logs2Graphs) (p. 3).
- Final recommendation previewed: RF "can fare much better" on the four criteria; semi-supervised is not a good option yet (pp. 3–4).

### 2. Background
- 2.1 defines an execution log, log event occurrence, and "execution path anomaly" = unexpected order of events (pp. 4–5). Fig. 1 shows a toy drone-like log (battery, gyroscope, ekf2 readings) (p. 5).
- 2.2 the usual pipeline (Fig. 2, p. 5): parse, group (session or window), represent (sequential, quantitative, semantic vectors), then a model (p. 6).
- 2.3 traditional ML: SVM (RBF kernel, C and gamma), RF (number of trees, features per split), OC-SVM (nu, gamma). RF and SVM picked partly because a 179-classifier/121-dataset study found them most accurate (p. 7).
- 2.4 deep models chosen by citation count in their 42-study table: DeepLog cited by 32/42, LogRobust by 21/42 (p. 8). NeuralLog chosen over LogBERT because LogBERT showed low accuracy on some datasets (p. 8). Logs2Graphs is the only GNN method with public code (p. 8).

### 3. State of the Art
- Le and Zhang (ICSE 2022) found deep LAD results drop below the original papers once data selection, grouping, imbalance and label noise are considered (p. 10).
- Table 1 (pp. 12–14) reviews 42 deep LAD studies: whether they compare to a traditional method, report time, sensitivity to hyperparameters/datasets, which datasets, code availability, window analysis. Their own study is the only row with "+" in all columns (p. 14).
- Closest prior work is Chen et al.'s experience report, which used only HDFS and BGL and did no sensitivity or window study (p. 15).
- "None of the LAD empirical studies reports the results of the hyperparameter tuning" (p. 15).
- Table 2 (p. 16): only 2 of 9 window-size studies tested all alternative techniques across window sizes.

### 4. Log Representation
- They cite Wu et al.: Word2Vec, FastText and BERT give similar accuracy (p. 17). So they use FastText + TF-IDF for RF, SVM, OC-SVM, LSTM, LogRobust; BERT for NeuralLog; GloVe for Logs2Graphs (p. 17).
- Three steps: word vectors (d = 300), TF-IDF weighted average per log event, plain average over the sequence (pp. 17–18). Note: the final averaging throws away event order, so the traditional models see a "bag of events" (my reading, see weaknesses).

### 5. Empirical Study Design
- 5.1 RQ1–RQ4: accuracy and time for supervised (RQ1, RQ2) and semi-supervised (RQ3, RQ4) methods (p. 18).
- 5.2 Datasets. OpenStack dropped: anomalies in only 4 of 2,069 sequences and 98.5% overlap between normal and anomalous sequences (p. 19). ADFA-LD dropped because only numeric IDs are available (pp. 19–20). Drain used with default settings (p. 20).
  - HDFS 575,061 blocks (16,838 anomalous); Hadoop 978 runs (811 abnormal); F-dataset 1,640 runs (451 abnormal) (p. 20).
  - BGL 4.7M messages; first 10M Thunderbird messages; first 5M Spirit messages; Hades 1,048,575 messages with only 575 anomalous (p. 21).
- 5.3 Metrics. They reject accuracy, AUC and FPR for imbalanced data and use precision, recall, F1, plus specificity (pp. 24–25). 41 of 42 prior studies used P/R/F1 (p. 24).
- 5.4 Hyperparameter grids: SVM 16 settings, RF 10 (trees 10–100), OC-SVM 36, each deep model 36 (3 optimizers x 3 batch sizes x 4 epoch values; hidden layers fixed at 2; max 150 epochs for cost) (pp. 25–26). NeuralLog run twice: NeuralLog1 on raw logs, NeuralLog2 on Drain templates (p. 25).
- 5.5.1 Window sizes 10, 15, 20, 50, 100, 150, 200, 250, 300 (p. 26). Table 5: imbalance falls as windows grow, e.g., Hades anomaly share 0.13% at ws=10 to 1.60% at ws=300 (p. 27).
- 5.5.2 Splits (Table 6, p. 28): supervised 70/10/20 per class; semi-supervised trains on 70% of the majority class only, test = 20% of majority + 90% of minority. Grid search, 5 repeats. 278 settings in total (p. 28). 54,210 runs, 1,933 days of compute (p. 29). Run on Alliance clusters Narval, Cedar, Beluga, Graham with A100/P100/V100/T4 GPUs (p. 29, footnote 16).
- For message-based datasets the window size giving the highest F1 is the one reported (p. 29).
- 5.5.3 Test: best setting re-trained on train+val, tested 5 times; 1,755 runs, ~96 days (p. 29). Times measured with Python's `time` function (p. 29).
- Table 7 best settings (p. 30): RF best with 50–100 trees; SVM best C = 1000 on 5 of 7 datasets.
- 5.5.4 Statistics: Kruskal-Wallis on 9 x 7 = 63 values per criterion, alpha 0.05; Dunn's post-hoc when significant (pp. 30–31).

### 6. Results
#### 6.1 RQ1 (supervised accuracy)
- Table 9 (p. 34). HDFS: all F1 between 95.60 and 99.78. Thunderbird: all between 98.24 and 99.98. F-dataset: RF 96.58, SVM 89.82, LSTM 76.25, LogRobust and both NeuralLogs 0.00 (pp. 31, 34). Authors blame few anomalous sequences (p. 32).
- Hades: SVM 93.88, NeuralLog1 84.00, LSTM 83.11, RF 72.73, LogRobust 68.50, NeuralLog2 49.26 (pp. 32, 34).
- They cite Landauer et al.: simple non-ML checks such as sequence length already detect most anomalies on these datasets (p. 32).
- NeuralLog1 (raw logs) beats NeuralLog2 (templates) everywhere (p. 33).
- Window size: best F1 mostly at 10–20 for supervised methods (Table 8, p. 32). On Hades RF drops from 72.73 at ws=10 to 0.0 at ws=300 (p. 33).
- Kruskal-Wallis p = 0.88: no significant accuracy difference (p. 33).
- Sensitivity (Fig. 4, p. 36; Fig. 5, p. 39): RF F1 range on HDFS 99.27–99.33 (sd 0.02); LogRobust 0.00–99.34 (sd 46.58); LSTM 4.84–98.51 on HDFS (pp. 36–37). NeuralLog and LogRobust stay at 0 on F-dataset for every setting, "the model is not learning" (p. 37). Kruskal-Wallis p = 0.052, so sensitivity is called not distinguishing (p. 38).

#### 6.2 RQ2 (supervised time)
- Table 10 (p. 41). Re-train on HDFS: RF 96 s, SVM 398 s, LogRobust 1,136 s, LSTM 2,222 s, NeuralLog2 13,719 s, NeuralLog1 57,497 s. Thunderbird: RF 847 s vs LSTM 16,135 s (p. 40).
- Prediction under one minute for most; exceptions NeuralLog2 on HDFS 180.64 s and NeuralLog1 on Spirit 190.62 s (p. 40).
- Re-train time not significantly different (p = 0.0826); prediction time significant overall (p = 0.047) but no Dunn pair is significant (p. 40). Training-time sensitivity p = 0.11 (p. 43).
- Training-time spread (Fig. 6, p. 42): NeuralLog2 on HDFS 7,091–138,370 s (p. 41). Bigger windows mean fewer sequences and shorter, more stable training (p. 43).

#### 6.3 RQ3 (semi-supervised accuracy)
- Table 11 (p. 45). HDFS: DeepLog 81.16, Logs2Graphs 61.02, OC-SVM 55.09. They explain DeepLog's win by HDFS redundancy: 575,061 sequences reduce to 26,814 unique ones (p. 43).
- Hadoop: all about 64–65 F1 with specificity 3–9% (p. 46). Landauer et al.: 75.5% of Hadoop anomalous sequences are identical to normal ones (p. 46).
- Logs2Graphs best on all four message-based datasets, e.g., Thunderbird F1 90.55, spec 96.82 vs DeepLog 67.98/42.11 and OC-SVM 77.82/13.33 (p. 46).
- Accuracy difference not significant (p = 0.56) (p. 47). Sensitivity differs (p = 0.006); Dunn: DeepLog vs Logs2Graphs p = 0.0077, DeepLog vs OC-SVM p = 0.0476 (p. 50, Table 12). DeepLog is the most stable semi-supervised method.

#### 6.4 RQ4 (semi-supervised time)
- Table 13 (p. 53). HDFS re-train: DeepLog 2,398 s, OC-SVM 53,897 s (~15 h), Logs2Graphs 65,496 s (~18 h) (p. 52). On Spirit OC-SVM prediction takes 11,060 s (~3 h) (p. 53).
- Times depend mostly on how many sequences each method gets, which depends on its chosen window size (pp. 52–53).
- No significant differences (p = 0.4437 re-train, 0.9744 predict, 0.2 sensitivity) (pp. 54–55). Authors: "we cannot draw general conclusions" (p. 55).

#### 6.5 Discussion and threats
- Recommendation: "RF is therefore our recommendation" (p. 56). Small windows help supervised models and give earlier detection (p. 56).
- No stable best hyperparameters for semi-supervised methods; e.g., OC-SVM nu ranges 0.1 to 0.9 across datasets (p. 58).
- Internal threats: third-party implementations may be faulty; most prior LAD results are not reproducible because settings are not shared (pp. 58–59); limited grids due to cost; no preprocessing improvements (p. 59).
- External threats: only 5 supervised and 3 semi-supervised techniques (p. 59).

### 7. Conclusion and Future Work
- Restates findings; RF preferred (pp. 59–60). Future work: data distributions, model complexity, and diagnosis of anomaly causes, because "detecting log anomalies is not sufficient for system engineers" (p. 60).
- Replication package on figshare with datasets, scripts, implementations, detailed results (p. 61).

## Tables and figures explained

- **Table 1 (pp. 12–14):** survey of how 42 deep LAD papers evaluate. Most report only accuracy for all techniques; time and sensitivity are rarely measured for all methods. Read as a list of evaluation gaps. Read from extracted text only; symbol layout partly garbled.
- **Table 3 (p. 21) and Table 5 (p. 27):** dataset sizes and imbalance. Key meaning: Hades has 56–139 anomalous windows in total depending on window size, so its F1 rests on very few test positives (about 20% of 139, roughly 28, at ws=10, my estimate). Small changes there swing F1 a lot.
- **Table 7 (p. 30, viewed as image):** best settings. No setting is best everywhere for deep models; RF just likes more trees.
- **Table 9 (p. 34, viewed):** supervised accuracy. On HDFS, BGL, Thunderbird, Spirit everything is 85–100 F1; the gap between methods is mostly a few points. Two warnings: (1) Hadoop: all methods have specificity 0.00 (RF 2.94) and recall 100, so they predict "anomaly" for everything. Since 811 of 978 Hadoop runs are anomalous, an all-anomaly guess gives precision about 83% and F1 about 90.7, which is what the table shows. The Hadoop F1 numbers carry no information. (2) F-dataset: three deep models give F1 0, so the "deep fails" result there is really "deep did not train".
- **Table 10 (p. 41, text):** supervised times in seconds. RF re-trains about 10x faster than LSTM on HDFS and about 600x faster than NeuralLog1. On F-dataset NeuralLog1 and NeuralLog2 show identical numbers (13.87 s, 0.48 s), which looks like a copy error.
- **Table 11 (p. 45, viewed):** semi-supervised accuracy. Logs2Graphs on Thunderbird shows precision 87.44, recall 17.22, F1 90.55. These cannot fit together: precision 87.44 and recall 17.22 give F1 about 28.8. One of the cells is wrong. Also F-dataset OC-SVM and DeepLog have specificity 0, again "flag everything" behaviour.
- **Table 13 (p. 53, text):** semi-supervised times; OC-SVM scales badly with many sequences (15 h train on HDFS, 3 h predict on Spirit).
- **Fig. 3 (p. 35, viewed):** F1 vs window size, supervised. Hades curves fall steeply after ws=20; Thunderbird is flat near 100 for all but NeuralLog2 (which dips to about 39 at ws=200). Meaning: on the harder, more imbalanced dataset, window choice matters more than model choice.
- **Fig. 4 (p. 36, viewed):** box plots of F1 across the grid, session datasets. RF is a flat line; LogRobust's box spans 0 to 99 on HDFS. Meaning: a deep model's reported score can be a lucky setting.
- **Fig. 5 (p. 39, viewed):** same for message datasets and every window. RF boxes are narrow everywhere; LogRobust and LSTM boxes are very wide on BGL and Spirit. On Hades, NeuralLog collapses to near 0 for ws ≥ 50.
- **Fig. 6 and 7 (pp. 42, 44, viewed):** training-time spread. NeuralLog boxes and outliers reach 1e5 s (over a day) at small windows; RF stays near 0 on the plot scale.
- **Fig. 8 (p. 48, viewed):** semi-supervised F1 vs window. Logs2Graphs jumps wildly (e.g., Thunderbird about 90 at ws=15, about 0 from ws=150). At Hades ws=10 the plot shows Logs2Graphs near 88, while Table 11 reports 80.60; maybe validation vs test, not explained.
- **Fig. 9 and 10 (pp. 49, 51, viewed):** semi-supervised F1 spread. DeepLog boxes are narrow; Logs2Graphs and OC-SVM are wide.
- **Fig. 11 and 12 (pp. 56, 57, viewed):** semi-supervised training-time spread; OC-SVM very slow and variable at small windows (up to about 190,000 s on Thunderbird ws=10).

## Key findings to cite (with page numbers)

- Supervised traditional vs deep accuracy: Kruskal-Wallis p = 0.88, no significant difference (p. 33).
- RF F1 across its grid on HDFS: 99.27–99.33 (sd 0.02) vs LogRobust 0.00–99.34 (sd 46.58) (p. 36).
- RF re-train on HDFS 96.01 s vs LSTM 2,222.09 s vs NeuralLog1 57,497.17 s (p. 41).
- On F-dataset, LogRobust and both NeuralLog versions score F1 0.00 at every setting (pp. 34, 37).
- Full study cost: 54,210 tuning runs, about 1,933 days (5.3 years) of compute (p. 29).
- None of the prior LAD studies report hyperparameter tuning results; they report only the best setting (p. 15).
- Semi-supervised sensitivity differs significantly (p = 0.006); DeepLog is the most stable (Table 12, p. 50).
- Simple non-ML checks like sequence length work well on common benchmarks (citing Landauer et al.) (p. 32).

## Quotable sentences

> "that focus on deep learning techniques is somewhat arbitrary as traditional Machine Learning (ML) techniques may perform well in many cases, depending on the context and datasets." (p. 1)

> "A common practice across these studies consists of reporting only the exact hyperparameter settings that lead to the best results they report in the corresponding research papers." (p. 15)

> "RF is therefore our recommendation to detect execution path log anomalies from a practical standpoint." (p. 56)

> "detecting log anomalies is not sufficient for system engineers as it does not provide them with enough details about the cause(s) of anomalies." (p. 60)

## Methodology weaknesses and things glossed over

- **Timing on mixed hardware.** Runs were spread over four clusters with A100, P100, V100 and T4 GPUs (p. 29). The paper does not say which run used which GPU, or whether RF/SVM ran on CPU. Time comparisons across techniques may partly reflect hardware. Python `time` only (p. 29); no warm-up or repeat-variance reported for time.
- **Hadoop and F-dataset results are trivial classifiers.** Specificity 0 with recall 100 means "flag everything" (pp. 34, 45). The paper explains low specificity as a majority-class effect (p. 38) but still counts these F1 values in the statistics.
- **Statistical test design.** Kruskal-Wallis treats the 63 values as independent groups. The same datasets are used by every technique, so a paired test (e.g., Friedman) would fit better. With 7 values per group the power is low. "Not significant" is then used as "similar", which is not the same as showing equivalence. Sensitivity p = 0.052 is called "not a distinguishing factor" (p. 38), yet the text and conclusion claim RF is clearly less sensitive.
- **"Semi-supervised significantly worse" is not tested.** The conclusion says "significantly worse" (pp. 2, 60), but no test compares supervised vs semi-supervised groups. Also the test sets differ: semi-supervised test = 20% normal + 90% anomalous, supervised = 20% of each (p. 28). F1 depends on the anomaly share in the test set, so the two groups' F1 values are not directly comparable.
- **Window size picked by best F1.** For message-based datasets they "reported the results associated with the one which yields the highest detection accuracy" (p. 29). It is not fully clear whether this choice used validation or test data. If test, results are optimistic.
- **Random splits, no time order.** The splits are by class proportion (p. 28). No chronological split is mentioned. HDFS has huge duplication (575,061 to 26,814 unique, p. 43), so identical sequences likely sit in both train and test. This leaks and inflates scores for all methods.
- **Order is averaged away for the traditional models.** The sequence vector is a plain average of event vectors (p. 18). RF/SVM cannot see event order, yet the task is defined as "unexpected order" (p. 5). That they still match deep models supports the "benchmarks are easy" point more than a "RF is as good" point.
- **Fixed deep architecture.** Hidden layers fixed at 2 and epochs capped at 150 (p. 26). Deep models may be undertuned, which favours the stability result for RF.
- **Internal inconsistencies.** Table 11 Thunderbird Logs2Graphs recall 17.22 vs F1 90.55 (p. 45); identical NeuralLog1/2 times on F-dataset (p. 41); F-dataset minority share described as "1189 normal sequences" when 451 anomalous is the minority (p. 21); Fig. 8a vs Table 11 for Logs2Graphs on Hades.
- **Datasets are old and easy.** The authors cite evidence that the benchmarks are easy (p. 32) but still generalise to a practical recommendation (p. 56).

## Open questions the paper leaves

- Do the findings hold on harder data with real order-dependent anomalies? Our controlled programs and microservice runs have known root causes; we could show whether simple rule tools vs learned models differ there. Partly answerable by us.
- How should a fair time/cost comparison be measured across CPU and GPU methods? We report agent cost and tool runtime; we should pin hardware.
- What happens after detection? They name diagnosis as future work (p. 60). That is exactly our RCA problem.
- How sensitive are results to the split strategy (random vs time-ordered vs per-run)? Our held-out test set and per-run split address a version of this.

## How we can use it

- **Related-work sentence (draft):** "Large benchmarks of log-based anomaly detection find that simple supervised learners such as Random Forest match deep models on standard datasets while being cheaper and far less sensitive to tuning (Ali et al., 2025). These studies stop at detection; diagnosis of the cause is left open, which is the gap our blueprints target."
- **Method to borrow:** Report the spread of results over settings (box plots), not only the best run. For us: spread across repeats of the agent, across model choices, and across blueprint versions. Also report time/cost per method, and say which hardware ran what.
- **Compare with our results:** Their RF-vs-deep message is similar to our case for deterministic, expert-written decision rules as tools: simple, explainable checks can match heavier learned approaches. Our tools-only sweep plays the role of their "simple baseline".
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "did you just pick the best configuration?" Our frozen dev/test protocol and held-out test answer this; cite this paper for why reporting only best settings is a known problem (p. 15). A reviewer may also ask whether our problems are too easy, as this paper shows for log benchmarks (p. 32); we should report a trivial baseline (e.g., a threshold on one metric) per problem family. No PLAN.md ids checked.
- **Threats against us drawn from this paper:** (1) duplicated or near-identical runs across dev and test (their HDFS issue); (2) trivial "flag everything" behaviour hidden by one metric; we should report per-class results and a confusion view; (3) timing on mixed hardware.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Modality is logs only (system and application logs), no kernel traces, no metrics, no distributed traces. Task is detection, not root cause analysis.
- No expert knowledge is encoded as SOPs or runbooks. Knowledge is only in the models and in hand-picked settings.
- The direct links are evaluation practice (repeats, sensitivity, time cost, imbalance-aware metrics, specificity) and the finding that simple methods often suffice. The authors' own future work, diagnosing the cause of anomalies (p. 60), is the problem our blueprint agent addresses.

## To verify

- Published venue, volume, pages and DOI (the PDF is arXiv v5 only; the paper may be in a journal such as Empirical Software Engineering, not confirmed).
- Whether window size was selected on validation or test data (p. 29 wording is unclear).
- Which hardware ran each technique for the timing tables.
- Table 11 Thunderbird Logs2Graphs recall value (17.22 vs F1 90.55).
- Tables 1, 2, 3, 4, 5, 10, 12, 13 were read from extracted text, not as images; Tables 7, 9, 11 and all Figures 1–12 were viewed as images.

## Terms

- Log-based anomaly detection (LAD): spotting abnormal system behaviour by reading the system's log messages.
- Log template / log event: the fixed text of a log line with the variable values removed.
- Drain: a widely used tool that turns raw log lines into templates.
- Session-based dataset: logs grouped and labelled per full run or session (e.g., one HDFS block).
- Log-message-based dataset: logs labelled per line, which must be cut into windows before learning.
- Fixed window size (ws): the number of log lines grouped into one sequence for the model.
- Imbalance ratio (IR): the share of the smaller class (usually anomalies) in a dataset.
- Supervised learning: training with both normal and anomalous labelled examples.
- Semi-supervised learning (here): training only on normal data and flagging what looks different.
- Random Forest (RF): many decision trees voting together; robust and fast.
- SVM / OC-SVM: a classifier that draws a boundary between classes; the one-class version learns the boundary of normal data only.
- LSTM: a neural network for sequences that can remember long patterns.
- DeepLog: an LSTM model that predicts the next log event and flags surprises.
- LogRobust: an attention-based Bi-LSTM classifier that uses word meanings of log events.
- NeuralLog: a transformer (BERT-based) classifier that works on raw log lines without parsing.
- Logs2Graphs: a graph neural network that turns log sequences into graphs of events.
- FastText / TF-IDF: a word-embedding method and a word-weighting method, used together to turn log text into numbers.
- Specificity: the share of normal cases correctly called normal; low specificity means many false alarms.
- Hyperparameter sensitivity: how much a method's result changes when its settings change.
- Grid search: trying every combination from a fixed list of settings.
- Kruskal-Wallis test: a rank-based test of whether several groups differ, without assuming normal data.
- Dunn's test: a follow-up test that checks which pairs of groups differ.
