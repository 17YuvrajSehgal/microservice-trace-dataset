# Tools and Benchmarks for Automated Log Parsing (Loghub + logparser)

## Citation

- **APA:** Zhu, J., He, S., Liu, J., He, P., Xie, Q., Zheng, Z., & Lyu, M. R. (2019). Tools and benchmarks for automated log parsing. *ICSE'19* (venue as printed on p. 1: "This paper is accepted in ICSE'19"). Pages and DOI: to verify.
- **In-text:** (Zhu et al., 2019)
- **PDF:** `research-docs/papers/claude-recommendations/2019_Tools-and-Benchmarks-for-Automated-Log-Parsing.pdf`
- **Version:** preprint. arXiv:1811.03509v2 [cs.SE], 3 Jan 2019 (p. 1). It says it is accepted at ICSE'19. Page numbers here are the arXiv pages 1-10; the published proceedings pages will differ.
- **Cite key:** zhu2019logparsing

```bibtex
@inproceedings{zhu2019logparsing,
  author    = {Jieming Zhu and Shilin He and Jinyang Liu and Pinjia He and Qi Xie and Zibin Zheng and Michael R. Lyu},
  title     = {Tools and Benchmarks for Automated Log Parsing},
  booktitle = {ICSE'19},
  year      = {2019},
  pages     = {},
  doi       = {}
}
```

First author and year confirmed from p. 1: Jieming Zhu (Huawei Noah's Ark Lab), 2019.

## Why it matters for our paper (2–4 lines)

This is the standard reference for log parsing (turning free-text log lines into templates) and for the Loghub log datasets. It matters for related work and for the logs modality: if we parse Sock Shop / Train Ticket logs (our logtool.py, the INQUEST-derived tool), Drain from this paper is the default choice and the expected accuracy range. It also shows a benchmark design (shared tool, public data, labelled ground truth, one strict metric) that our dataset and frozen protocol can be compared with.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical benchmark study + tool and dataset release |
| Data source | Loghub: logs from 16 systems (distributed systems, supercomputers, OS, mobile, server apps, standalone software) (p. 5, Table III) |
| Scope (country, system, domain) | Software logs, open-source and lab-collected; plus one Huawei production system ("System X") (p. 8) |
| Period | Dataset time spans from 7 days (Mac) to 263.9 days (Linux, Apache); several are "N.A." (p. 5) |
| Sample size (N, unit) | 440 million log messages, 77 GB total (p. 5). Accuracy uses 2,000 randomly sampled, hand-labelled messages per dataset (p. 6) |
| Main method | Re-implement or wrap 13 log parsers into one Python toolkit (logparser, 11.7K LOC), run all on all 16 datasets (p. 4-5) |
| Evaluation (metric, baseline) | Parsing Accuracy (PA, strict group match), robustness (spread across datasets; accuracy vs log size), efficiency (run time vs log size) (p. 5-6) |
| Main finding (one line, with number) | Drain is best: average PA 0.865, high (>0.9) on 9 of 16 datasets, smallest spread; but no parser works well on all logs, and accuracy drops when moving from 2k samples to large logs (p. 6-7) |

## Section-by-section notes

### Abstract

- Logs are huge and unstructured. The first step of log analysis is to parse them into structured data (p. 1).
- They evaluate 13 parsers on 16 datasets for accuracy, robustness and efficiency, and share lessons from Huawei (p. 1).

### I. Introduction

- Logs are used for usage statistics, security, performance anomalies, and error diagnosis (p. 1).
- Volume example: "about gigabytes of data per hour for a commercial cloud application" (p. 1, citing [8]).
- Fig. 1 (p. 1) shows the core idea. A raw HDFS line has a header (timestamp, level, component) and free-text content. Parsing splits the content into a constant template "Received block <*> of size <*> from /<*>" and a list of parameters (block id, size, IP) (p. 1-2).
- Hand-written regex or grok rules are slow to write and error prone. Example: "over 76K templates in our Android dataset" (p. 2). Logging code can change by "thousands of log statements every month" (p. 2, citing [17]).
- Static analysis of source code can extract templates, but code is not always available (third-party components) and tools are language-specific (p. 2).
- Data-driven parsers exist (SLCT, LogCluster, IPLoM, LKE, Spell, Drain, etc.). Their own earlier study [9] (DSN 2016) compared 4 parsers (p. 2).
- Contributions: Loghub data (over 77 GB, 16 systems, requested by over 150 organizations) and an open-source toolkit with 13 parsers (p. 2).

### II. Log Parsing

**A. Motivating applications (p. 2-3).** Usage analysis, anomaly detection (PCA, invariant mining, deep learning), duplicate issue identification (Microsoft), performance modeling (Facebook's "Mystery Machine" [3]), and failure diagnosis / root cause analysis. Parsing is described as a prerequisite for all of them.

**B. Characteristics of log parsers (p. 3-4).**
- Table I lists 10 industry log tools (Splunk, ELK, Graylog, Loggly, etc.). Industry auto-parsing only covers common formats (Apache, Nginx); other logs need regex or grok by the user. Industrial tools are put out of scope (p. 3).
- Table II lists the 13 research parsers with properties (p. 3-4):
  - Technique: 7 types (frequent pattern mining, clustering, iterative partitioning, LCS, parsing tree, evolutionary algorithms, heuristics).
  - Mode: offline (batch, needs all data first) vs online (streaming, one message at a time).
  - Efficiency: high / medium / low.
  - Coverage: can it parse every message? SLCT and LogCluster cannot (they miss rare templates).
  - Preprocessing: does the method need user regexes to mask IPs, numbers, etc.?
  - Open source, and industrial use.

**C. Techniques (p. 4).**
- Frequent pattern mining (SLCT, LFA, LogCluster): several passes over the data, find frequent tokens, group messages, extract templates.
- Clustering (LKE, LogSig, LogMine offline; SHISO, LenMa online): group similar messages; online versions match each new message to existing clusters or start a new one.
- Heuristics (AEL, IPLoM, Drain): use log-specific structure. IPLoM splits by message length, token position and mapping. Drain uses a fixed-depth tree.
- Others: Spell (longest common subsequence, streaming) and MoLFI (multi-objective evolutionary search).

**D. Tool implementation (p. 4-5).** logparser toolkit, Python, 11.7K LOC, over two years as a part-time project. Only 5 of the 13 parsers had public code (SLCT, LogCluster, LenMa, Drain, MoLFI), in different languages and formats. The authors re-implemented the rest and gave all of them one input/output interface: raw log in, structured log file and template file with event counts out (p. 5).

### III. Evaluation

Three qualities: accuracy (separating constant and variable parts), robustness (consistent accuracy across datasets and sizes), efficiency (run time) (p. 5).

**A. Experimental setup (p. 5-6).**
- Dataset: Loghub, Table III. Some are old production logs from earlier papers (HDFS, Hadoop, BGL); others were collected "in our lab" (Spark, ZooKeeper, HealthApp, Android) (p. 5). Logs are not sanitized where possible. Downloaded over 1000 times by over 150 organizations, 35% industry, 65% academia (p. 5).
- Ground truth: 2,000 random messages per dataset, templates labelled by hand. "#Templates (total)" in Table III comes from a rule-based parser, not hand labels (p. 6).
- Metric: Parsing Accuracy (PA) = share of messages parsed correctly. A message is correct only if its predicted group contains exactly the same messages as its true group. Example: true [E1, E2, E2] parsed as [E1, E4, E5] gives PA = 1/3 (p. 6). They call it stricter than precision/recall/F1 used before (p. 6).
- Fairness: same preprocessing rules for all parsers; parameters "fine tuned through over 10 runs and the best results are reported" (p. 6).
- Hardware: 32 Intel Xeon 2.60 GHz CPUs, 62 GB RAM, Ubuntu 16.04.3 (p. 6).

**B. Accuracy (p. 6-7).**
- Accuracy is measured only on the 2k samples because some parsers (e.g., LKE) cannot finish the full data "even days" (p. 6).
- Results in Table IV (see below). Drain average 0.865, best overall. IPLoM, AEL and Spell come next (p. 6).
- Hard datasets: OpenStack, Linux, Mac, HealthApp; none reach 0.9 (p. 6).
- Their conclusion: parsers should use log-specific structure, not generic clustering or frequent pattern mining (p. 7).

**C. Robustness (p. 7).**
- Across datasets (Fig. 2 boxplot): most parsers reach a maximum above 0.9 but with large variance. "There is still no log parser that performs well on all log data" (p. 7). Drain has the highest average and smallest variance.
- Across volume (Fig. 3): 6 parsers (MoLFI, Spell, LenMa, IPLoM, AEL, Drain) on HDFS, BGL, Android, size 300 KB to 1 GB. Parameters stay fixed at the values tuned on the 2k sample. 300 KB is about the size of a 2k sample. Larger sizes are made by truncating the raw file (p. 7). Time limit is 6 hours.
- Finding: "parameters tuned on small log samples cannot fit well to large log data" (p. 7). Android degrades for all parsers.

**D. Efficiency (p. 7-8).**
- Fig. 4: run time grows with size. Drain and IPLoM scale linearly and parse 1 GB in tens of minutes (p. 7). AEL slows on large BGL because it compares each message with all in a bin (p. 8). LenMa and MoLFI cannot finish 1 GB of BGL or Android in 6 hours (p. 8).
- Speed depends on number of templates: HDFS (30 templates) is parsed by all within an hour at 1 GB; Android is slow (p. 8).

### IV. Industrial Deployment (p. 8-9)

- Huawei "System X" produces "over terabytes of log data daily" (p. 8). Platform LogKit does search, rule-based diagnosis and dashboards. The regex rule base became unmanageable: incomplete coverage and frequent log changes (p. 8).
- They chose Drain and adapted it (p. 8-9):
  1. Preprocessing: mask IPs, package names, numbers, file paths; some masks reused from the old rule base. System X has "over ten thousand event templates" (p. 8).
  2. Deduplication of identical messages (e.g., "VM terminated.", or "Connected to <IP>" after masking) (p. 9).
  3. Partitioning by level and component in the header, since different levels/components come from different logging statements (p. 9).
  4. Parallelization on Spark using those partitions (p. 9).
- Result: Drain in production "for more than one year", "over 90% accuracy in System X" (p. 9). How this 90% was measured is not said.
- Open problems (p. 9): (1) state identification ("DB connection ok" vs "DB connection error"; parsers treat state words as parameters), (2) variable-length messages from one statement (e.g., printing a list), (3) automatic parameter tuning.

### V. Related Work (p. 9)

- Log quality: logging practice studies (Yuan, Fu), LogAdvisor, Log20, LogEnhancer, Log2.
- Log parsing: rule-based, source-code-based, data-driven. Parallel parsing on Spark (He et al., TDSC 2018), neural models (Thaler), multi-line structure (DATAMARAN).
- Log analysis: anomaly detection (PCA by Xu et al., DeepLog), problem diagnosis, performance modeling.

### VI. Conclusion (p. 9)

Restates: 13 parsers, 16 datasets, open toolkit and data, Huawei experience.

### Acknowledgment and References (p. 9-10)

Funding from Chinese and Hong Kong grants. 57 references. Nothing else to note.

## Tables and figures explained

**Fig. 1 (p. 1).** One HDFS line split into header fields and template + parameters. This is the definition of the task.

**Table I (p. 3, viewed as image).** 10 industry tools. Automated parsing: yes for Splunk, VMWare Log Insight, Azure Log Analytics, Logentries, Loggly, Logz.io; no for ELK, Graylog, Sumo Logic, Insight finder. Custom parsing is mostly regex or grok. Meaning: in 2019 industry still relied on users writing patterns for unusual logs.

**Table II (p. 3, viewed as image).** 13 parsers, 2003-2018. Only 2 online parsers with high efficiency (SHISO, Spell, Drain are online; LenMa online but medium). Only Drain is online + high efficiency + full coverage + open source. Industrial use before this paper: AEL, LKE, LogCluster, LogMine. Drain was marked "no" for industrial use, which this paper's Huawei section then changes.

**Table III (p. 5).** The 16 Loghub datasets. Key numbers: HDFS 11.2M messages, 30 templates total, 14 in the 2k sample. Thunderbird is the largest, 29.60 GB, 211M messages. Android has 76,923 total templates but only 166 in the 2k sample. Meaning: the 2k sample sees only a tiny slice of the template variety for big, complex logs (Android 166 of ~77K; Windows 50 of 4,833). Accuracy on 2k says little about rare templates.

**Table IV (p. 6, viewed as image).** PA for 13 parsers x 16 datasets. Bold = above 0.9; * = best per dataset.
- Averages: Drain 0.865, IPLoM 0.777, AEL 0.754, Spell 0.751, LenMa 0.721, LogMine 0.694, SHISO 0.669, LogCluster 0.665, LFA 0.652, SLCT 0.637, MoLFI 0.605, LKE 0.563, LogSig 0.482.
- Best per dataset: 12 of 16 datasets have some parser above 0.9. The 4 that do not: OpenStack 0.871, Mac 0.872, HealthApp 0.822, Linux 0.701.
- Easy cases: HDFS (several at 1.0) and Apache (11 parsers at 1.0). Apache 2k has only 6 templates.
- Big spreads: Proxifier ranges from 0.013 (MoLFI) to 0.967 (LogSig). OpenStack LFA and LogSig are 0.200.
- What it means: Drain wins on average by about 9 points over the next one (0.865 vs 0.777). But the per-dataset best is spread over many parsers, so picking a parser by the average alone can be wrong for a given system. And PA of 0.865 still means about 1 in 7 messages lands in a wrong group on average.

**Fig. 2 (p. 7, viewed as image).** Boxplots of PA across the 16 datasets, sorted by average. Drain's box is tight and high (median about 0.92, minimum about 0.69). MoLFI's box reaches down to about 0.0. LenMa has one outlier at 0.174 (HealthApp). Meaning: Drain is not only best on average but also the least likely to fail badly on a new log type.

**Fig. 3 (p. 8, viewed as image).** PA vs log size (300 KB to 1 GB), parameters fixed.
- HDFS: most stay near 0.8-1.0; IPLoM falls to about 0.68 at 500 MB-1 GB; Spell holds about 0.9.
- BGL: Drain, AEL, IPLoM stay near 0.9; MoLFI falls to about 0.4 at 500 MB and then stops; Spell drops to about 0.75 at 1 GB.
- Android: all fall. Drain about 0.7 at 1 GB, AEL and IPLoM about 0.5, Spell about 0.2.
- Meaning: the 2k-sample numbers in Table IV are optimistic for real log volumes, especially for logs with many templates. (Values read from the plot by eye; approximate.)

**Fig. 4 (p. 8, viewed as image).** Run time (minutes, log scale) vs log size. At 1 GB, Drain and IPLoM take roughly 20-50 minutes depending on dataset. LenMa and MoLFI leave the chart (beyond 6 hours) on BGL and Android. AEL jumps on BGL above 100 MB. Meaning: for GB-scale logs only Drain and IPLoM are practical; time is mostly linear for them. Single-threaded Python speed, so absolute times are an upper bound.

## Key findings to cite (with page numbers)

- 13 parsers evaluated on 16 datasets from 6 kinds of systems (p. 1, p. 5).
- Loghub: 440 million log messages, 77 GB (p. 5).
- Drain has the highest average parsing accuracy, 0.865, and is above 0.9 on 9 of 16 datasets (p. 6, Table IV).
- No parser performs well on all log types; users should try several on their own logs (p. 7).
- Parameters tuned on 2k samples do not transfer well to large logs; all six top parsers lose accuracy or fluctuate as size grows (p. 7, Fig. 3).
- Drain and IPLoM parse 1 GB in tens of minutes; LenMa and MoLFI cannot finish 1 GB of BGL or Android within 6 hours (p. 7-8, Fig. 4).
- At Huawei, an adapted Drain ran in production for over one year with over 90% accuracy (p. 9).
- Open problems: state values, variable-length messages, automatic parameter tuning (p. 9).

## Quotable sentences

> "Due to the unstructured nature of logs, a first crucial step is to parse log messages into structured data for subsequent analysis." (p. 1)

> "There is still no log parser that performs well on all log data. Therefore, we suggest users to try different log parsers on their own logs first." (p. 7)

> "we can see that parameters tuned on small log samples cannot fit well to large log data." (p. 7)

> "log parsers should take full advantage of the inherent structure and characteristics of log messages to achieve good parsing accuracy, instead of directly applying standard algorithms such as clustering and frequent pattern mining." (p. 7)

> "current log parsers cannot distinguish state values from other parameters." (p. 9)

## Methodology weaknesses and things glossed over

- **Tuning on the test set.** Parameters are "fine tuned through over 10 runs and the best results are reported" (p. 6) on the same 2k labelled sample used to score. There is no separate tuning and test split. Table IV is therefore best-case. Fig. 3 partly shows the cost of this (accuracy falls on bigger data).
- **Small, possibly unrepresentative ground truth.** 2,000 messages per dataset (p. 6). For Android this covers 166 of 76,923 templates (p. 5). Rare templates, which often matter most for failures, are barely tested. The claim that the sample "retains the key properties" (p. 6) is not shown.
- **Ground truth quality not reported.** Hand labelling of templates is described in one sentence (p. 6). No number of labellers, no agreement measure, no rules for edge cases (e.g., is a state word a constant or a parameter?). Later work found label errors in these 2k sets (outside this paper; to verify, Loghub-2.0 / Khan et al. 2022).
- **PA only checks grouping, not template text.** A message is "correct" if grouped right, even if the template string or the parameter split is wrong (p. 6). For downstream use that needs the parameters (latency values, IDs), PA can overstate quality.
- **No repeats or variance reported.** Only the best run is shown; no standard deviation for randomized parsers (LogSig, MoLFI) (p. 6).
- **Re-implementations.** 8 of 13 parsers had no public code and were re-implemented by the authors (p. 5). Poor scores (e.g., LogSig, LKE) may partly reflect implementation choices. Not discussed.
- **Text vs table mismatches.** The text says the four lowest averages are "LogSig, LFA, MoLFI, and LKE" (p. 7), but Table IV gives SLCT 0.637 below LFA 0.652, so the four lowest are LogSig, LKE, MoLFI, SLCT. The text says "8 out of 13 log parsers attain the best accuracy on at least two log datasets" (p. 6); counting the stars in Table IV (including the Apache ties) gives 9 (IPLoM, LKE, LFA, AEL, Spell, Drain, MoLFI, LenMa, LogMine). Small, but shows the table and text were not cross-checked.
- **Uniform preprocessing may favour some parsers.** Same masking rules for all (p. 6), but several parsers were not designed with preprocessing (Table II). Effect not separated.
- **Volume test by truncation.** Larger sizes are prefixes of the file (p. 7), so they mix the volume effect with time-period/template drift. Ground truth for 1 GB comes from "readily available" templates (p. 7), probably the rule-based parser, not hand labels; not stated clearly.
- **Industrial result is anecdotal.** "Over 90% accuracy in System X" (p. 9) has no description of how it was measured, on what sample, or against what baseline. Also authors evaluate their own earlier parser (Drain, by He, Zhu, Zheng, Lyu [25]), a conflict of interest that is not mentioned.
- **No downstream evaluation.** Parsing is motivated by anomaly detection and RCA (p. 2-3), but the paper never measures how parser errors change those tasks (their earlier DSN'16 work [9] did partly).

## Open questions the paper leaves

- How much does parser accuracy change downstream results such as RCA? Our work could answer a small version: run our log-based blueprint tools with Drain templates vs raw lines and see if verdicts change.
- How to tell state words from parameters (p. 9)? Relevant for us: "connection refused" vs "connection ok" is the signal in our dependency_outage and DNS problems. Not answered by us directly, but we can report cases where masking hides the state.
- How do parsers behave on microservice container logs (JSON lines, mixed languages, stack traces)? Loghub has no microservice app logs like Sock Shop or Train Ticket. Our dataset could add this.
- Automatic parameter tuning without labels (p. 9). Not our topic.
- How do parsers handle logs that change between versions (p. 2, p. 8)? Our v2/v3/v4 collections use pinned versions, so we cannot answer this.

## How we can use it

- **Related-work sentence (draft):** "Log parsing turns free-text log lines into event templates and is the usual first step of log-based anomaly detection and diagnosis; Zhu et al. (2019) benchmarked 13 parsers on 16 Loghub datasets and found Drain the most accurate and robust, yet no parser worked well on all log types. Our approach does not depend on log templates: the main evidence comes from kernel traces, which are already structured events."
- **Method to borrow:**
  - Use Drain (logparser or drain3) with header partitioning by service/container and level, plus masking of IPs, IDs, numbers, as in the Huawei setup (p. 8-9), if any blueprint needs log templates.
  - Benchmark design pattern: one shared toolkit, one fixed metric, a labelled subset, public data. We already do this with the catalog and frozen protocol; cite as precedent.
  - Report the "tuned on small, tested on large" gap. Our frozen dev/test split avoids the tuning-on-test problem this paper has; we can say so explicitly.
- **Compare with our results:**
  - Their numbers are parsing accuracy, not diagnosis accuracy, so no direct comparison. Use only as context for how reliable a log modality pipeline can be (about 0.87 average PA for the best parser on 2k samples, lower at scale).
  - Kernel trace events (LTTng) have fixed, typed fields, so they need no parsing step. This is an argument for the kernel modality: no template errors.
- **Weakness or reviewer comment of ours it helps fix:** Reviewers may ask why we do not use logs, or why our log tools use simple regex instead of a learned parser. This paper shows hand rules are common, and that learned parsers also fail on some log types and at scale. It also supports the threat: if we tune blueprint thresholds on the same runs we score, we repeat this paper's flaw; our held-out test set answers that. (No PLAN.md ids given in the brief; to map later.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Logs are one of our four modalities. Parsing is the standard first step for log-based RCA and anomaly detection, which this paper lists as main use cases (p. 2-3). Our log tools (logtool.py) sit in this space.
- Contrast with kernel traces: LTTng events are already structured (event name + typed fields), so the whole "template extraction" problem does not exist there. This is a real point for our method's choice of kernel traces as main evidence.
- Expert knowledge encoding: the Huawei "rule-based diagnosis" in LogKit (p. 8) is an older form of encoded expert rules on top of parsed logs. Our blueprints are a richer form (mechanism, signal, decision rule, procedure) that an agent follows. The paper does not describe the diagnosis rules themselves.
- No agent, no LLM, no kernel tracing in this paper.

## To verify

- Published version: ICSE 2019, likely the Software Engineering in Practice (SEIP) track. Proceedings pages and DOI not printed in this arXiv PDF; check on IEEE Xplore.
- Whether the 1 GB ground truth in Fig. 3 is hand-labelled or from the rule-based parser (p. 7 says only "readily available").
- Later reports of label errors in the Loghub 2k ground truth (Loghub-2.0, Khan et al. 2022): confirm before citing as a weakness.
- The count "8 out of 13" parsers best on at least two datasets (p. 6) vs 9 by my count from Table IV.

## Terms

- Log parsing: turning a free-text log line into a fixed template plus a list of variable values.
- Event template: the constant part of a log message, with variable positions shown as `<*>`.
- Parameters: the variable values in a log message, such as an IP, size or ID.
- Loghub: a public collection of logs from 16 systems (77 GB) released by the same group for log research.
- logparser: the open-source Python toolkit from this paper that runs 13 log parsers with one interface.
- Drain: an online log parser that groups messages using a fixed-depth tree; the most accurate one in this study.
- IPLoM: an offline parser that splits messages step by step by length, token position and token mappings.
- Spell: an online parser that groups messages using the longest common subsequence of their tokens.
- Online vs offline parser: online handles messages one at a time as they arrive; offline needs the whole log first.
- Parsing Accuracy (PA): share of messages whose predicted group has exactly the same members as the true group.
- Preprocessing (masking): replacing known variable patterns such as IPs and numbers with a placeholder before parsing.
- Grok pattern: a named regular-expression pattern used in Logstash/ELK to pull fields from log lines.
- Coverage: whether a parser gives a template to every log message, including rare ones.
