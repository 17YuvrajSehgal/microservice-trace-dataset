# Loghub: a large collection of system log datasets

## Citation

- **APA:** Zhu, J., He, S., He, P., Liu, J., & Lyu, M. R. (2023). Loghub: A large collection of system log datasets for AI-driven log analytics. *arXiv preprint* arXiv:2008.06448v3 [cs.SE]. (Venue of the published version: to verify.)
- **In-text:** (Zhu et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_Loghub-A-Large-Collection-of-System-Log-Datasets-for-AI-driven-Log-Ana.pdf`
- **Version:** preprint. The PDF is arXiv:2008.06448v3, dated 13 Sep 2023 (p. 1, side stamp). The first version is from 2020 (arXiv id 2008 = Aug 2020). A peer-reviewed version is commonly cited as ISSRE 2023, but the PDF does not say this. Page numbers may differ from the published version.
- **Cite key:** zhu2023loghub

```bibtex
@misc{zhu2023loghub,
  author  = {Jieming Zhu and Shilin He and Pinjia He and Jinyang Liu and Michael R. Lyu},
  title   = {Loghub: A Large Collection of System Log Datasets for AI-driven Log Analytics},
  year    = {2023},
  eprint  = {2008.06448},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {Version v3, 13 Sep 2023. Published venue, pages and DOI: to verify}
}
```

## Why it matters for our paper (2–4 lines)

Loghub is the standard example of a public dataset paper in software-operations research. It shows what a dataset release in our field usually contains (inventory table, per-system description, usage survey, baseline benchmarks) and, by what it leaves out, what a careful release of our 1079 labelled kernel-trace runs should add (collection protocol, label definition, splits, licence, provenance). Use it in the related work (datasets) and in the discussion of our data release. It is logs only. There are no kernel traces, no RCA labels and no agents.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Dataset / resource paper, with small benchmark studies |
| Data source | 19 log datasets. Some are earlier public logs from other studies (BGL, Thunderbird, HPC, HDFS-v1, HDFS-v3, OpenStack, Hadoop, Linux, Apache). Others were collected in the authors' lab (HDFS-v2, Spark, Zookeeper, OpenSSH, Windows, Mac, Android, HealthApp, Proxifier) (pp. 2-4) |
| Scope (country, system, domain) | Distributed systems, supercomputers, operating systems, mobile, server apps, standalone software (Table I, p. 3) |
| Period | Time spans from 38.7 hours (HDFS-v1) to 263.9 days (Linux, Apache); many are "N.A." (Table I, p. 3) |
| Sample size (N, unit) | 19 datasets, "about 77 GB" total (p. 2); largest is Thunderbird with 211,212,192 lines (p. 3); 6 labelled, 13 unlabelled (p. 2) |
| Main method | Collect, describe and release logs on GitHub; survey of download requests; benchmark 13 log parsers, 6 compressors (incl. 3 logzip variants), 9 anomaly detectors |
| Evaluation (metric, baseline) | Parsing accuracy (PA), compression ratio (CR), precision/recall/F1 for anomaly detection on HDFS only |
| Main finding (one line, with number) | Downloaded 90,000+ times by 450+ organisations (35% industry, 65% academia) (p. 2); Drain has the best average parsing accuracy, 0.865 (Table III, p. 7) |

## Section-by-section notes

### Abstract

- Claim: few AI log-analysis methods reach industry because there are few public log datasets and no open benchmarking (p. 1).
- Loghub gives 19 real-world log datasets from many kinds of systems (p. 1).
- The paper gives statistics, usage scenarios and benchmark results (p. 1).
- About 90,000 downloads "by hundreds of organizations" (p. 1). Hosted at github.com/logpai/loghub (p. 1).

### I. Introduction

- A log line has a timestamp, a verbosity level and free-text content. Example HDFS line given (p. 1).
- Logs grow fast, e.g. 50 GB/hour (citing [51]) (p. 1), so manual analysis is too slow.
- Fig. 1 (p. 2) is a framework picture: development phase (where to log, what to log), runtime phase (collection, compression), operation phase (parsing, analysis with ML/DL). It is a concept diagram, no data.
- Two gaps named (p. 1): (1) researchers use their own private logs, because companies will not release production logs for privacy reasons, so a method that works on one log type may fail on another; (2) without a standard benchmark it is hard to re-implement and reproduce results.
- Loghub is the answer: 19 datasets, about 77 GB (p. 2). Some are production data from earlier studies; some were collected in the lab (p. 2).
- Six are labelled ("normal or abnormal, alerts or not alerts") (p. 2).
- Downloads: 90,000+ times, 450+ organisations, industry 35%, academia 65% (p. 2).
- Three contributions: the collection (§II), usage scenarios plus benchmarks on three tasks (§III, §IV), and release on GitHub with "measurable impact" (p. 2).

### II. Loghub datasets

- "Wherever possible, the logs are not sanitized, anonymized or modified in any way" (p. 2). Size: "over 77 GB" (p. 2).
- Table I columns: description, time span, #lines, uncompressed size, labelled or not (p. 2-3).
- Labelled vs unlabelled: labels serve specific tasks (anomaly detection, duplicate issue identification). Unlabelled data still serve parsing, compression and unsupervised methods (p. 2).

A. Distributed systems (pp. 2-4)
- HDFS-v1: 203-node HDFS, benchmark workloads, "manually labeled through handcrafted rules" (p. 2). Logs are cut into "traces" (log sequences) by block ID; each block is labelled normal or abnormal. Also has anomaly type, so it supports duplicate issue research (p. 2).
- HDFS-v2: lab cluster, 1 name node + 32 data nodes, over 16 GB, "provided as-is without further modification or labeling" (p. 2).
- HDFS-v3: from TraceBench [79], instrumented with MTracer in a real IaaS setting, varied workloads; abnormal logs come from fault injection (p. 2).
- Hadoop: 46 cores on 5 machines (i7-3770, 16 GB RAM), WordCount and PageRank. First runs without faults, then three injected failures: machine down, network disconnection, disk full. Labels of failure type are given (p. 3).
- Spark: 32 lab machines, over 2 GB, as-is, no labels, "involve both normal and abnormal application runs" (p. 3).
- Zookeeper: 32 lab machines, 26.7 days (p. 3-4).
- OpenStack: from DeepLog [15], run on CloudLab, normal and failure-injected cases (p. 4).

B. Supercomputers (p. 4)
- BGL: from [55], LLNL BlueGene/L, 131,072 processors. Alert tags in the first column; "-" means non-alert (p. 4).
- HPC: Los Alamos, System 20, 49 nodes, 6,152 cores (p. 4).
- Thunderbird: Sandia, 9,024 processors; same alert-tag labelling as BGL (p. 4).

C. Operating systems (p. 4)
- Windows: CBS logs from one lab Windows 7 machine, over 27 GB, 226.7 days. The paper spends several lines praising the CBS architecture (p. 4); this text is not about the data.
- Linux: /var/log/messages of one server, 263.9 days, from the Public Security Log Sharing Site [10] (p. 4).
- Mac: /var/log/system.log of one personal MacBook after 7 days (p. 4).

D. Mobile (p. 4)
- Android-v1 is a small sample of Android-v2. Android-v2 covers two issue types, each with over 10 duplicate issue logs. "Due to the high complexity of Android's multi-threading system, it is difficult to pinpoint the abnormal log points" (p. 4).
- HealthApp: one phone, more than 10 days of use (p. 4).

E. Server applications (p. 4)
- Apache error log from the Public Security Log Sharing Site (p. 4).
- OpenSSH: lab server, 28 days (p. 4).

F. Standalone software (p. 4)
- Proxifier: one lab desktop (p. 4).

### III. Usage of loghub datasets

A. Overview (pp. 4-5)
- Available for five years. Usage info comes from a "survey via Zenodo" on download requests (p. 4).
- Named users: IBM, Microsoft, Huawei, Nvidia, MasterCard, Adobe, BMW, Samsung, plus start-ups such as Elastic.co, Splunk, Rapid7 (p. 4). List on the GitHub wiki (footnote 1, p. 4).
- Usage scenarios were "manually categorize[d]"; the authors admit "we could only provide a rough categorization" (p. 5). 23 categories (p. 5). Top 5: anomaly detection, log analysis, security, log parsing, education (p. 5).
- Fig. 2 (p. 5): see Tables and figures below.

B. Log parsing (p. 5): parsing turns free text into event templates (event IDs). Modelled as clustering. Needs large and varied logs, which loghub gives (19 datasets, 6 system categories, 77 GB) (p. 5).

C. Log compression (pp. 5-6): general compressors ignore log structure; log-specific compressors look for repeated text. Any loghub dataset can be used (p. 6).

D. Anomaly detection (p. 6): binary classification on structured events or a matrix; supervised vs unsupervised; F1 is the metric. Loghub has 6 labelled datasets for this (p. 6).

E. Duplicate issue identification (p. 6): clustering of issues by similar log patterns. Example of an Amazon EC2 user reporting a slow node (p. 6). Three datasets carry issue categories: HDFS-v1, Hadoop, Android-v2 (p. 6).

### IV. Benchmarking on loghub datasets

A. Log parsing (pp. 6-8)
- 13 parsers (Table II, p. 6) grouped as frequent-pattern (SLCT, LFA, LogCluster), clustering (LKE, LogSig, SHISO, LenMa, LogMine), heuristics (AEL, IPLoM, Drain), and others (Spell, MoLFI) (pp. 6-7).
- Metric (Eq. 1, p. 7): PA = correctly parsed logs / total logs. A message is correct only if its template groups exactly the same set of messages as the ground truth. Example: [E1,E2,E2] parsed as [E1,E4,E5] gives PA = 1/3 (p. 7).
- Results in Table III (p. 7). Observations: at least one parser gets over 90% on most datasets; 8 of 13 parsers are best on at least two datasets; HDFS and Apache reach 100% because templates are simple (p. 7). OpenStack, Linux, Mac, HealthApp remain hard; Mac has 341 templates (p. 7). Drain has the highest average; IPLoM, AEL, Spell also good; LogSig, LFA, MoLFI, LKE lowest (p. 7).
- Open challenges (pp. 7-8): no parser fits all datasets; many-template logs are hard; parsers only split template vs parameter, but typed parameters (status codes, block IDs) would help engineers; rare messages hurt frequency-based parsers.

B. Log compression (p. 8)
- Six tools: Cowic, LogArchive, Logzip (log-specific) and gzip, bzip2, lzma (general). Logzip runs on top of a general compressor, so three variants (p. 8).
- Metric: CR = original size / compressed size (p. 8).
- Five large datasets: HDFS, Spark, Android, Windows, Thunderbird (Table IV, p. 8).
- Findings: lzma > bzip2 > gzip among general tools; LogArchive beats gzip but not bzip2/lzma; Cowic is worse than gzip because it favours fast queries; Logzip wins on all five, average 4.56x and up to 15.1x over gzip (p. 8).
- Open challenges: CR depends on template count; high CR usually costs search speed; resource use of compressors is "understudied" (p. 8).

C. Anomaly detection (pp. 8-10)
- Nine methods (Table V, p. 9): supervised SVM, Decision Tree, LR; unsupervised Clustering (LogCluster), Invariant Mining, PCA, One-Class SVM, Isolation Forest, LOF. Each has an "Industrial Use" column (e.g. IBM, eBay, Microsoft, Google, H2O.ai) (p. 9).
- All tested only on labelled HDFS (block-ID by event-count matrix) (p. 9).
- Results: Decision Tree best, recall 0.99, F1 0.99, precision 0.99 (p. 9). Supervised beat unsupervised. Invariants Mining best unsupervised. Clustering precision 1.00 but recall 0.72. One-Class SVM precision 0.99 but recall 0.22, "too conservative" (p. 9).
- Text has a copy error: the sentence "This is because the supervised approaches are trained on labeled data" repeats after "among the unsupervised approaches," (p. 9).
- Says "loghub also provides other 4 labeled datasets" (p. 9), which does not match the 6 labelled datasets in Table I.
- Open challenges (pp. 9-10): unsupervised is less accurate; real systems may have about "1 anomaly in a year" so supervised training data is missing; current methods are sequence-based and "provide limited help to developers on further diagnosis, such as root cause analysis" (p. 10); no explanation or visualisation of alerts; efficiency at runtime; concept drift as software evolves (p. 10).

### V. Related work (p. 10)

- Logging practice: where-to-log and what-to-log studies [80], [36], [24].
- Log compression: CLC, DSLC, Logzip, a faster Logzip for cloud [70], CLP and Loggrep for search on compressed logs, LogReducer for log hot spots in the kernel [74].
- Log parsing: frequent pattern, clustering, heuristics (Drain used by IBM), deep learning (UniParser), Spell.
- Log analysis: anomaly detection, duplicate issues, incident diagnosis (Onion [77]), usage statistics, program verification. Examples: PCA [72], DeepLog LSTM [15]. Here it says "The 5 labeled datasets" (p. 10), a third count.
- No related work on other public observability datasets (traces, metrics, multi-modal benchmarks) is discussed.

### VI. Conclusion and future work (p. 10)

- Restates 19 datasets, 77 GB, three benchmark tasks.
- Future: more large-scale datasets; a benchmarking leaderboard on loghub (p. 10).

### VII. Acknowledgement (p. 10)

- Funded by the Hong Kong RGC General Research Fund, CUHK 14206921 (p. 10).

### References (pp. 11-12)

- 81 references. Some are duplicated: [18]/[19] are the same ICDM 2009 paper; [17]/[20] the same ICSE 2014 paper; [23]/[26] both Drain; [67]/[68] both SPINE; [72]/[73] same title at SOSP and ICML (pp. 11-12). Small quality signal only.

## Tables and figures explained

- **Fig. 1 (p. 2), framework.** Concept picture of the log life cycle. No data.
- **Table I (p. 3), dataset summary.** 19 rows. Big range in size: from 2.25 MB (Linux, 25,567 lines) to 29.60 GB (Thunderbird, 211 million lines). Ten of 19 have "N.A." time span, so the period of collection is unknown for half the data. The labelled flag is set for HDFS-v1, HDFS-v3, Hadoop, OpenStack, BGL, Thunderbird (6). The sum of the sizes in the table is about 83 GB by my rough addition, not the "77 GB" in the text (p. 2); maybe a GB/GiB difference, I'm not sure. Meaning for us: this is the minimum inventory table a reviewer expects, but ours should also list label type, number of runs per class, and how labels were made.
- **Fig. 2 (p. 5), usage of loghub (seen as image).** Horizontal bars, percentage of download requests per usage category. Reading the bars: anomaly detection about 36%, log analysis about 13%, security about 7.5%, unknown about 6.6%, log parsing about 6.3%, education about 5.3%, root cause analysis about 4%, performance profiling well under 1%. These are my readings of the bars, not printed numbers. The PDF text layer has hidden labels such as "40, 13.2%" which suggests counts of roughly 300 classified requests, but I'm not sure. Meaning: most people use loghub for anomaly detection; RCA and performance profiling are small. The caption says "Industry Adoption" but the data mixes industry and academia.
- **Table II (p. 6), parsers.** 13 parsers, technique, online/offline, industrial use (only AEL at RIM, LKE at Microsoft, LogCluster at CCDCOE are named). Descriptive, no result.
- **Table III (p. 7), parsing accuracy (seen as image).** PA per parser on 16 datasets (one HDFS, one Android, not all 19). PA 1.0 means every log line was grouped exactly like the ground truth. Drain average 0.865, IPLoM 0.777, AEL 0.754, Spell 0.751; LogSig is lowest at 0.482. Per-dataset best: HDFS 1, Apache 1, Windows 0.997, Spark 0.994; hardest are Linux (best 0.701), HealthApp (0.822), OpenStack (0.871), Mac (0.872). Meaning: the best parser on average still mis-groups about 1 in 7 lines; and the best tool changes per dataset, so a fixed choice of parser carries risk. The paper does not say on how many lines PA was measured or how the ground-truth templates were made (see weaknesses).
- **Table IV (p. 8), compression (seen as image).** Units of "Size" are not stated (probably MB; HDFS raw 1,618, Windows 27,648, Thunderbird 30,720). Example: Windows raw 27,648, gzip 1,638 (CR 16.9), logzip(gzip) 108 (CR 256.0), i.e. 15.1x better than gzip; logzip(lzma) reaches CR 813.2 on Windows (p. 8). On Spark the gain is smaller: logzip(bzip2) only 1.3x over bzip2. Meaning: gains are huge for very repetitive logs (Windows CBS) and modest for others. The "Improvement" rows give size reduction in % and CR ratio in x. No timing or memory numbers, even though the paper itself lists resource use as a gap.
- **Table V (p. 9), anomaly detectors.** Descriptive list with "Industrial Use". No source is given for the industrial-use claims.
- **Fig. 3 (p. 9), supervised detectors on HDFS (seen as image).** Bars for precision, recall, F1. Decision Tree near 1.0 on all three. SVM and LR around 0.93-0.97 by my reading. Meaning: on HDFS block sequences, supervised methods are almost perfect, so HDFS is close to solved for supervised learning.
- **Fig. 4 (p. 9), unsupervised detectors on HDFS (seen as image).** Precision is high for most (about 0.83-1.0). Recall varies a lot: One-Class SVM 0.22 (printed, p. 9), Clustering 0.72 (printed), PCA and LOF roughly 0.55-0.65 by my reading, Invariants Mining highest recall (about 0.95, my reading). Meaning: the unsupervised methods mostly miss anomalies rather than raise false alarms.

## Key findings to cite (with page numbers)

- 19 datasets, about 77 GB, from 6 system categories (pp. 2, 5).
- 6 labelled, 13 unlabelled (p. 2).
- 90,000+ downloads by 450+ organisations, 35% industry, 65% academia (p. 2, p. 5).
- 23 usage categories; top 5 are anomaly detection, log analysis, security, log parsing, education (p. 5).
- Drain has the best average parsing accuracy, 0.865 over 16 datasets (Table III, p. 7).
- Mac logs have 341 templates and remain hard to parse (p. 7).
- Logzip improves CR over gzip by 4.56x on average and up to 15.1x (p. 8).
- On HDFS, Decision Tree reaches 0.99 precision, recall and F1; One-Class SVM recall is only 0.22 (p. 9).
- Current log anomaly detectors "provide limited help to developers on further diagnosis, such as root cause analysis" (p. 10).

## Quotable sentences

> "Logs are scarce data in public for research, because companies are often reluctant to release their production logs due to privacy concerns." (p. 1)

> "Wherever possible, the logs are not sanitized, anonymized or modified in any way." (p. 2)

> "It is worth noting that due to the limited information provided by users, we could only provide a rough categorization for them." (p. 5)

> "In industry, a system may only encounter 1 anomaly in a year, which makes supervised approaches ineffective." (p. 9)

> "Current anomaly detection approaches are all log sequences-based, which provide limited help to developers on further diagnosis, such as root cause analysis." (p. 10)

## Methodology weaknesses and things glossed over

- **Label quality is not described.** HDFS-v1 labels come from "handcrafted rules" (p. 2), but the rules, any check of their accuracy, and inter-rater agreement are not given. For BGL/Thunderbird, labels are alert tags written by the original system, not anomaly ground truth. A benchmark is only as good as its labels.
- **Inconsistent counts of labelled datasets.** 6 in Table I and p. 2, "other 4" on p. 9 (implying 5), "5 labeled datasets" on p. 10. Android-v2 is used for duplicate issues (p. 6) but is not marked labelled in Table I (p. 3). Reviewers would catch this in our paper; we need one source of truth for counts (our runs.csv).
- **Size mismatch.** Table I adds up to about 83 GB, text says about 77 GB (p. 2). Minor, but shows no automated inventory.
- **Collection protocol missing for many sets.** Ten of 19 have unknown time span (p. 3). Workloads, software versions, logging levels and machine specs are given only for Hadoop (p. 3). No per-dataset README contents are described in the paper.
- **Heterogeneous provenance.** Many datasets are re-hosted from earlier studies (BGL, Thunderbird, HPC, HDFS-v1, HDFS-v3, OpenStack, Linux, Apache). The paper does not discuss licence or permission to redistribute them. No licence is stated for loghub itself in the paper.
- **No privacy discussion despite raw release.** Logs are not anonymised (p. 2), yet the intro names privacy as the reason companies do not share logs (p. 1). Personal Mac and phone logs are included (p. 4). The tension is not addressed.
- **Benchmarks lack protocol details.** For parsing, the paper does not say how many lines were used or how ground-truth templates were built (Table III has 16 datasets, not 19). For anomaly detection, no train/test split, no repeats, no variance, no hyper-parameters, and only one dataset (HDFS) (p. 9). Results are single numbers without error bars.
- **No leakage or split guidance.** A benchmark dataset paper usually fixes train/test splits so results can be compared. Loghub gives none in the paper, which lets later papers pick favourable splits.
- **Usage survey is weak evidence.** Usage categories come from free text in a download request form, manually sorted, with an "unknown" class (p. 5). Downloads are not uses; the figure caption says "Industry Adoption" (p. 5) though 65% of requesters are academic.
- **"Industrial Use" columns (Tables II, V) have no citations** (pp. 6, 9).
- **Benchmark tasks are old-style.** All three are classic tasks; RCA, which loghub users ask for (about 4% of requests, Fig. 2), has no benchmark and no RCA labels.
- **Copy-editing errors** (duplicated sentence p. 9, duplicated references pp. 11-12) suggest the v3 update was not checked closely.

## Open questions the paper leaves

- How accurate are the anomaly labels, and how many are wrong? Our work: partly. We label by controlled fault injection with a verify step, so we can report label validity per run (fault actually took effect), which loghub cannot.
- How should log data be split to avoid leakage (same block IDs, same time window in train and test)? Our work: yes for our own data; our frozen dev/test protocol with a held-out test set is exactly this.
- Can a log benchmark support root cause analysis, not just "is this anomalous"? Our work: yes. Every run has a root-cause label (problem family, culprit), which is the missing label type.
- What do compression and parsing tools cost at runtime (CPU, memory)? Not our focus; our overhead numbers for LTTng collection are a related but different question.
- How does performance change under concept drift as software evolves? Our work: partly, via cross-app (Sock Shop vs Train Ticket) and the industry line-card case.

## How we can use it

- **Related-work sentence (draft):** "Public datasets drove progress in log analytics: Loghub (Zhu et al., 2023) collects 19 system log datasets (about 77 GB) and is mainly used for log parsing and anomaly detection. Its labels mark whether a log sequence is abnormal, not why. Our dataset instead pairs kernel traces with root-cause labels from controlled fault injection, so it supports root cause analysis."
- **Method to borrow:**
  - Table I style inventory: per problem family, time span, events, size, label type. Ours must add runs per family, environment, and label source.
  - A usage section with ready-made baselines (our tools-only sweep plays the role of their parser/detector benchmarks).
  - Public GitHub entry point with a request/usage log so impact can be shown later.
- **What our release needs that Loghub's paper does not give (checklist):**
  - Written collection protocol per run (workload, fault recipe, intensity, start/stop times, kernel version, LTTng profile). We have this in collect_trace.sh meta and fault-state.
  - Label definition and validity check (injection verified against cgroup state, not just "fault script ran").
  - Fixed dev/test splits and the frozen protocol, so later work cannot cherry-pick.
  - Licence and redistribution terms, including for the forked apps.
  - Privacy statement (ours is synthetic lab data, so this is easy; the industry traces stay private and must be said so).
  - Known issues list (our CAMPAIGN-ISSUES.md: re-collected runs, UST gap) published with the data. Loghub publishes none in the paper.
  - Provenance archives (TSDB, campaign manifests), which Loghub does not mention.
  - One machine-generated catalog (runs.csv) as the single source for all counts, to avoid Loghub's 4/5/6 labelled-dataset mismatch.
- **Compare with our results:** Their benchmarks are near-ceiling on HDFS (F1 0.99, p. 9). This shows one danger: an easy dataset gets "solved" and stops being useful. We should report per-family difficulty and include hard families, so our benchmark does not saturate.
- **Weakness or reviewer comment of ours it helps fix:** Reviewer threat "why release kernel traces when logs are standard?" Answer from this paper's own words: log methods "provide limited help ... such as root cause analysis" (p. 10). Reviewer threat "is your data realistic?": Loghub mixes real production and lab logs and is accepted; but our data is all lab/fault-injected, so we should be open about this and point to the industry case. PLAN.md ids: to map by main agent (I did not read PLAN.md).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Modality: logs only. No kernel traces, no metrics, no distributed traces. HDFS-v3 is an "instrumented HDFS trace log" from MTracer (p. 2), which is application-level request tracing, not kernel tracing.
- Fault injection for labels (Hadoop: machine down, network disconnect, disk full, p. 3; OpenStack and HDFS-v3 also use fault injection, pp. 2, 4) is the same idea we use, but at much coarser scale and with less documentation.
- The paper names RCA as the missing next step after anomaly detection (p. 10) and RCA is a small usage category (Fig. 2, p. 5). This supports our framing that RCA-labelled observability data is scarce.
- No expert-knowledge encoding (no SOPs, runbooks, blueprints) and no agents. No direct link to the blueprint or selector design.

## To verify

- Published venue, page range and DOI of the peer-reviewed version (commonly said to be ISSRE 2023; not printed in this PDF).
- Whether the GitHub repo states a licence and per-dataset READMEs (not covered in the paper).
- How Table III ground truth was built and on how many lines per dataset (likely from Zhu et al. 2019 ICSE-SEIP [81], not stated here).
- Units of "Size" in Table IV (probably MB, not stated).
- Exact bar values in Figs. 2-4 (I read them from the image; only some are printed in the text).
- Whether later work (e.g. a "Loghub-2.0" release) corrected label or template errors; not in this paper.

## Terms

- Log parsing: turning free-text log lines into fixed event templates plus variable parameters.
- Event template: the constant part of a log message, e.g. "Received block <*> of size <*>", shared by all lines from one logging statement.
- Parsing accuracy (PA): share of log lines whose template groups exactly the same lines as the ground truth.
- Compression ratio (CR): original file size divided by compressed file size; higher is better.
- Log-specific compressor: a compressor that uses log structure (templates) before a general compressor like gzip.
- Supervised anomaly detection: a classifier trained on examples already labelled normal or abnormal.
- Unsupervised anomaly detection: a method that learns normal patterns without labels and flags what deviates.
- Invariant mining: finding fixed relations between event counts (e.g. every "open" has a "close") and flagging runs that break them.
- Duplicate issue identification: grouping user-reported problems that have the same underlying cause, using their logs.
- Alert tag: a label written by the original system into each log line (BGL, Thunderbird) to mark it as an alert or not.
- Concept drift: the data changes over time (e.g. new software versions), so a trained model gets worse.
- Block-ID by event-count matrix: one row per HDFS block, one column per event template, each cell the count of that event.
