# Drain (DAG version): online log parsing with a directed acyclic graph

## Citation

- **APA:** He, P., Zhu, J., Xu, P., Zheng, Z., & Lyu, M. R. (2018). A directed acyclic graph approach to online log parsing. *arXiv preprint* arXiv:1806.04356v1 [cs.SE].
- **In-text:** (He et al., 2018)
- **PDF:** `research-docs/papers/claude-recommendations/2018_A-Directed-Acyclic-Graph-Approach-to-Online-Log-Parsing-Drain-DAG.pdf`
- **Version:** Preprint. The arXiv stamp on p. 1 reads "arXiv:1806.04356v1 [cs.SE] 12 Jun 2018". The header is the blank IEEE journal template ("JOURNAL OF LATEX CLASS FILES, VOL. X, NO. X"), so the target journal and final page numbers are not printed. If a published version exists, page numbers will differ. It extends the conference paper "Drain: An online log parsing approach with fixed depth tree", ICWS 2017 (ref [28], p. 14). The ICWS 2017 paper is the one most people cite as "Drain"; this file is the extended DAG version.
- **Cite key:** he2018draindag

First author and year confirmed from p. 1: Pinjia He, arXiv 2018. File name kept as `he-2018-drain-dag.md`.

```bibtex
@misc{he2018draindag,
  author  = {He, Pinjia and Zhu, Jieming and Xu, Pengcheng and Zheng, Zibin and Lyu, Michael R.},
  title   = {A Directed Acyclic Graph Approach to Online Log Parsing},
  year    = {2018},
  eprint  = {1806.04356},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {arXiv preprint, v1}
}
```

## Why it matters for our paper (2–4 lines)

Background for the logs part of our method. Our agent's log tool (`Blueprint/agent/logtool.py`) turns log lines into "templates" by masking variables with regexes. Drain is the standard reference for log parsing (turning raw lines into templates) and its accuracy numbers. It is the citation for the step "log lines are grouped into templates", and it tells us which parts of our masking are a known-good idea (preprocessing regexes) and which are not validated (we skip Drain's grouping step and we never measure our template accuracy). Use in: method (log tool), related work (log analysis), threats to validity.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (online log parser) plus a benchmark dataset release |
| Data source | 11 log datasets: HDFS, Zookeeper, Hadoop, Spark, Apache, BGL, HPC, Thunderbird, Windows, Linux, Proxifier (p. 8, Table 1) |
| Scope (country, system, domain) | System logs from distributed systems, web server, supercomputers, OSes, one desktop app (p. 8) |
| Period | Not stated for the logs |
| Sample size (N, unit) | Log messages per dataset: 2,000 (six datasets) up to 11,175,629 (HDFS) (p. 8, Table 1) |
| Main method | A fixed-depth DAG: preprocess (regex) -> group by token count -> group by first/last token -> similarity match to a template list -> optional merge (pp. 3-7) |
| Evaluation (metric, baseline) | Pairwise F-measure called "parsing accuracy"; running time in seconds; one downstream anomaly detection case (PCA on HDFS). Baselines: LogSig, LKE, IPLoM (offline), SHISO, Spell (online) (pp. 8-9) |
| Main finding (one line, with number) | Drain has the best accuracy on all 11 datasets (0.92 to 1.00) and is 37.15% to 97.14% faster than the best earlier online parser (p. 1, p. 9, p. 10 Tables 2-3) |

## Section-by-section notes

### Abstract

- Problem: logs are unstructured text; most mining methods need structured input. Most parsers run offline (batch). Distributed systems need online (streaming) parsing (p. 1).
- Proposal: Drain, an online parser built on a directed acyclic graph (DAG) that "encodes specially designed rules for parsing" (p. 1). It builds and updates the graph from incoming logs and needs "no pre-defined parameters" (p. 1).
- Claims: highest accuracy on all 11 datasets; 37.15% to 97.14% less running time than the best online parsers; a case study on anomaly detection (p. 1).

### 1. Introduction

- Logs are used for anomaly detection, fault diagnosis, program verification and performance monitoring (p. 1). Log volume can be 50 GB/h (p. 1, citing [17]).
- A log message has a timestamp, a level and free-text content. Each logging statement makes messages of one "log event" (template) (p. 1). Example HDFS line on p. 1.
- Old approach: one hand-written regex per event. Problems: volume, code written by many people who do not know each log's purpose, and statements change often ("hundreds of new logging statements every month", p. 2, citing [19]).
- Source-code-based parsing (Xu et al. [8]) works but needs the code, which is often not available (p. 2). This paper only uses the logs themselves ("data-driven").
- Earlier online parsers (SHISO, Spell) are "not sufficiently accurate and efficient" and need parameter tuning (p. 2).
- Contributions (p. 2): the DAG parser; automatic parameter setup and update; tests on 11 datasets; release of the datasets [26] and code [27] (both on github.com/logpai/logparser, p. 14).
- Over the ICWS 2017 version [28] it adds: DAG design, automatic parameter tuning, one more baseline, six more datasets, a limitations section, and the releases (p. 2).

### 2. Overview of log parsing

- Log parsing separates constants (fixed words) from variables (IDs, numbers, IPs). The constants form the log event, variables become "*" (p. 3, Fig. 1).
- Example (Fig. 1, p. 3): "Received block blk_3587 of size 67108864 from /10.251.42.84" becomes "Event 3: Received block * of size * from *".
- They treat parsing as clustering: messages with the same event go to the same group (p. 3). Output is (a) the list of templates and (b) structured logs (event ID plus fields like timestamp and block ID) (p. 3).

### 3. Methodology

The DAG has five layers (p. 3, Fig. 2 on p. 4). In plain words, each new line walks down a short fixed path and only gets compared with a few candidate templates at the end.

- **3.1 Overview.** Comparing a new line with every known template is too slow. The DAG narrows the search (p. 3).
- **3.2 Preprocessing layer.** The user gives a few simple regexes for well-known variables (IP, block ID). Matches are replaced by a constant, e.g. `blk_[0-9]+` -> "blkID" (p. 3). The point: one small regex per variable type, not one big regex per message type. For BGL, the traditional way needs 376 regexes; Drain needs one ("core_[0-9]+") (p. 3). Every dataset in the paper needs at most two such regexes (p. 3). Earlier online parsers did not have this step (p. 3).
- **3.3 Length layer.** Lines are split by token count. Assumption: lines from one template usually have the same number of tokens (p. 4). Exceptions are handled by the optional merge step (p. 4).
- **3.4 Token layer.** Lines are split again by a "split token", either the first or the last token (p. 4, Algorithm 1). Rule: a token with digits is probably a variable, so avoid it. If the first token has digits and the last does not, use the last; and the reverse. If neither has digits, prefer one without special characters; default is the first token. If both have digits, there is no split token and the line goes to a "*" node (pp. 4-5). Reason given: from the authors' "previous experience", developers tend to start or end a message with a constant (p. 4).
- **3.5 Similarity layer.** Each node holds a list of log groups (template + log IDs). Similarity (Eq. 1, p. 5): count positions where the line token equals the template token and the template token is not "*", divided by the number of non-"*" tokens in the template. So only constants count. Pick the group with the highest score; ties go to the template with fewer wildcards. If score >= threshold st, the line joins that group; else a new group is created (p. 5).
- **3.6 Output layer.** Optional merging of "over-parsed" groups, i.e. one real template split into several because lines had different lengths. Example: "Send * file" where * is one, two or three words (Fig. 3, p. 5).
- **3.7 Cache.** Each length node remembers the last matched group. The next line is checked against it first. This helps because systems often print bursts of the same message (p. 5-6, Fig. 4).

### 4. Update DAG

- **4.1.1 New group.** If no match, the line itself becomes the new template. Missing length, token and similarity nodes are created on the way (p. 6, Fig. 5 example "Open user info file user007").
- **4.1.2 Threshold start.** Each group gets its own threshold. Eq. 3 (p. 7): st_init = 0.5 x (seqLen - digLen) / seqLen, where seqLen is the template's token count and digLen the number of tokens with digits. Meaning: half of the share of tokens that look like constants. This is a lower bound guess for how much of a matching line must agree. Compare SHISO (four manual parameters) and Spell (one) (p. 6).
- **4.2.1 Group update.** When a line joins a group, any position where it differs from the template becomes "*". "Send file file_01" + "Send file file_02" -> "Send file *" (p. 7).
- **4.2.2 Threshold update.** Eq. 4 (p. 7): st = min{1, st_init + 0.5 x log_base(eta + 1)}, where eta counts how many tokens have been turned into "*". Eq. 5: base = max{2, digLen + 1}. Meaning: as more variables are found, joining the group gets harder; groups that look variable-heavy at the start get a slower rise. The authors admit: "we cannot guarantee that the dynamic update mechanism is perfect for all system logs" (p. 7).
- **4.3 Merge.** Optional. When a new group appears, compare its template to all others with longest common subsequence (LCS). Eq. 6 (p. 7): temSim = lenLCS / min(lenNew, lenExist). Merge if above a manual threshold mt; the LCS becomes the merged template (pp. 7-8). Used on only one of the 11 datasets (p. 8).

### 5. Datasets

- 11 datasets, Table 1 (p. 8). Six come from other researchers (HDFS, Hadoop, BGL, HPC, Thunderbird, Apache/Linux from a log-sharing site); Zookeeper and Spark from a 32-node lab cluster; Windows and Proxifier from lab Windows 7 machines (p. 8). (Text says "6 ... from other researchers" and "5 ... collect", which counts Thunderbird oddly; see weaknesses.)
- Six datasets are random 2,000-message samples, because the originals are huge (e.g. 30 GB for Thunderbird) (p. 8).
- Labels made by hand: list the events, then group messages (p. 8). Thunderbird has 154 events (p. 8).
- They call this the first large, varied public log parsing benchmark (p. 8). This became the "loghub/logparser" data.

### 6. Evaluation

- **6.1.1 Baselines (p. 8-9).** LogSig (clustering, offline), LKE (Microsoft, hierarchical clustering, offline), IPLoM (three-step partitioning, offline), SHISO (online tree), Spell (online, LCS + prefix tree).
- **6.1.2 Metric and setup (p. 9).** "Parsing accuracy" = F-measure over pairs of messages (Eqs. 7-8). TP = two same-event messages in the same group; FP = two different-event messages in the same group; FN = two same-event messages in different groups. Machine: Xeon E5-2670v2, 128 GB RAM, Ubuntu 14.04, kernel 3.16. Each experiment run 10 times (p. 9). Preprocessing regexes removed IPs (HPC, Zookeeper, HDFS, Thunderbird, Linux), core IDs (BGL), block IDs (HDFS), node IDs (HPC) (p. 9). The only parameter: mt = 0.95 for Proxifier (p. 9). "For the other log parsers, we re-tune the parameters to optimize their performance" (p. 9).
- **6.2 Accuracy (p. 9, Table 2 p. 10).** Drain 0.92 to 1.00, best or tied-best on all 11. LogSig and LKE could not finish some datasets in hours or days. Reasons the authors give: length + first/last token rules, avoiding digit tokens, the merge step, automatic and per-group thresholds (p. 9).
- **6.3.1 Running time (p. 9-10, Table 3).** Drain fastest among online parsers on all 11. "Drain only needs 2 min to parse 4m BGL log messages and 7 min to parse 11m HDFS log messages" (p. 10). Average improvement 65.54% (p. 10). Similar speed to IPLoM, but IPLoM must load everything into memory (p. 10).
- **6.3.2 Scaling (p. 10-11, Table 4, Fig. 6).** 25 random samples of growing size (5 sizes x 5 datasets). LKE is O(n^2); others O(n). Drain is O((d + cm) n): d = DAG depth, c = candidate groups per similarity node, m = message length; all treated as constants (pp. 10-11). Drain's similarity is O(m) per comparison, while SHISO and Spell use LCS, O(m1 x m2) (p. 11).
- **6.4 Anomaly detection case (p. 11-12, Table 5).** HDFS: 575,061 blocks, 29 event types, 16,838 blocks labelled anomalous by the original authors [8] (p. 11). Pipeline: parse -> event count matrix (rows = blocks, columns = events) -> TF-IDF -> PCA (p. 11). Only the parser changes between rows.
- **6.5 Automatic parameters (p. 12, Figs. 7-8).** Compares the ICWS 2017 version with hand-tuned st and depth ("manual") against this automatic version.

### 7. Discussions (limitations and future work)

- Only one downstream task (anomaly detection), because labelled reliability datasets are scarce (p. 12).
- Suggests that developers add event IDs to logging statements, which would make parsing unnecessary; plans automatic event-ID insertion (p. 12).
- Plans a distributed parser on each node, sending structured logs to the center (p. 13).

### 8. Related work

- Log parsing: source-code-based (Xu et al. [8]), offline data-driven (SLCT, IPLoM, LogSig, LKE, POP), online (SHISO, Spell) (p. 13). POP is not compared because it is offline and parallel (p. 13).
- Log analysis: PCA anomaly detection [8], finite state machines [9], [37], performance diagnosis by comparing logs (Nagaraj et al. [16]), deployment bug detection [15] (p. 13).
- Log management: Splunk and ELK need hand-written patterns; Drain could complement them (p. 13).

### 9. Conclusion

Restates the claims: online, self-tuning, best accuracy on 11 datasets, 37.15% to 97.14% faster, code and data released (p. 13).

### References and author bios

Read (p. 13-14). Nothing new for results. Bios confirm all authors except Zheng (Sun Yat-sen) and Zhu (Huawei / CUHK) are at CUHK (p. 1, p. 14).

## Tables and figures explained

All figures and tables below were viewed as page images (pp. 4, 8, 10, 11, 12).

- **Fig. 1 (p. 3).** Three HDFS lines turned into three templates and a structured table (time, block ID, event ID). This is exactly what "log template" means in our tool.
- **Fig. 2 (p. 4).** The five-layer DAG. Two branches by length (3 and 5), then token nodes "First: Send", "Last: node" and "*", then template groups, then output nodes. Template3 and Template4 point to the same output node (Output3), which is how a merge is shown (p. 5).
- **Algorithm 1 (p. 4).** Split-token rule; summarized in 3.4 above.
- **Fig. 3 (p. 5).** Four "Send <X> file" lines with 1-2 word middle parts. Shows why the length layer can over-split.
- **Figs. 4 and 5 (p. 6).** Cache edge, and the graph before/after adding "Open user info file user007". Illustrative only.
- **Table 1 (p. 8).** Dataset sizes. Range: 2,000 to 11,175,629 messages; message length 5 to 133 tokens; 6 (Apache) to 376 (BGL) events. Note that 6 of 11 datasets are only 2,000 lines; accuracy on those is measured on very small samples.
- **Table 2 (p. 10), accuracy.** Drain: BGL 0.99, HPC 0.96, Thunderbird 0.99, HDFS 0.99, Zookeeper 0.99, Hadoop 0.99, Spark 0.99, Windows 0.99, Linux 0.98, Apache 1.00, Proxifier 0.92. What it means: on 8 of 11 datasets Drain ties with at least one other parser (often IPLoM or Spell at 0.99). The real gaps are on HPC (Drain 0.96 vs Spell 0.82, IPLoM 0.65), Proxifier (0.92 vs Spell 0.87) and HDFS vs Spell (0.99 vs 0.87). So "best on all 11" is mostly "tied for best", with clear wins on 2-3 datasets. Also, F-measure over pairs is lenient: big groups dominate the pair count, so a parser can score 0.99 while getting many rare templates wrong.
- **Table 3 (p. 10), seconds.** Drain BGL 128.03 s vs Spell 447.14 s vs SHISO 10,964.55 s; HDFS 425.15 vs Spell 676.45 vs SHISO 6,649.23. The "Improve." row compares Drain with the faster of SHISO and Spell (checked: BGL (447.14-128.03)/447.14 = 71.4%; Thunderbird uses SHISO 4.12 -> (4.12-0.12)/4.12 = 97.1%). The 97.14% headline comes from a 2,000-line dataset where times are 0.12 s vs 4.12 s. On the small datasets the absolute times are 0.06 to 0.49 s, so the % gains there mean very little in practice. The large, meaningful gains are on BGL (319 s saved) and HDFS (251 s saved). IPLoM is as fast or faster on several (e.g. HDFS 333.03 s vs Drain 425.15 s). No variance is reported even though each run was repeated 10 times (p. 9).
- **Table 4 (p. 10).** Sample sizes for scaling: e.g. BGL 400 to 4m, HDFS 1k to 10m.
- **Fig. 6 (p. 11), log-scale time vs size.** All lines are roughly straight (linear growth). Drain (red star) and IPLoM (blue circle) sit at the bottom and nearly overlap; Spell is a few times slower than Drain; SHISO and LogSig are 10 to 100 times slower; LKE stops early (too slow). On HDFS, IPLoM is slightly below Drain at the larger sizes; on Proxifier, IPLoM is below Drain at all sizes. So Drain is not the fastest overall, only the fastest online parser.
- **Table 5 (p. 12), anomaly detection on HDFS (16,838 true anomalies).** Drain: 11,013 reported, 10,720 detected (63%), 293 false alarms (2.6%). Ground-truth parsing: 11,473 reported, 11,195 (66%), 278 (2.4%). IPLoM gives the same 10,720 detected with fewer false alarms (278). Spell (accuracy 0.87) gives 10,674 detected, 275 false alarms. SHISO (0.93) gives 1,907 false alarms (14.6%). What it means: (1) the PCA detector caps the result at 66% even with perfect parsing, so parsing is not the bottleneck; (2) Drain is within 3 points of perfect parsing; (3) parsing accuracy does not predict downstream quality well: Spell at 0.87 does as well as Drain at 0.99, while SHISO at 0.93 is much worse. The authors themselves say Spell's errors did not hurt because PCA is robust to them (p. 12). The false alarm % is false alarms / reported, not a false positive rate over normal blocks.
- **Fig. 7 (p. 12), manual vs automatic parameters.** Read from the bar chart: equal (about 0.99) on BGL, HDFS, Zookeeper; automatic better on HPC (about 0.84 -> 0.96) and Proxifier (about 0.84 -> 0.92). So the self-tuning does not lose accuracy compared with hand tuning per dataset.
- **Fig. 8 (p. 12), manual parameters tuned on Proxifier, reused on others.** Read from the chart: manual BGL about 0.25 (vs automatic 0.99), Zookeeper about 0.76, HPC about 0.84, HDFS about 0.98. Meaning: hand-tuned parameters do not transfer between systems; the automatic rule does. This is the strongest evidence for the "no parameter" claim. Values are my reading of the bars, not printed numbers.

## Key findings to cite (with page numbers)

- Drain parsing accuracy is 0.92 to 1.00 on 11 datasets, best or tied-best on all (p. 9, Table 2 p. 10).
- Drain is 37.15% to 97.14% faster than the best earlier online parser, 65.54% on average (p. 10, Table 3).
- Drain parses 4 million BGL lines in about 2 minutes and 11 million HDFS lines in about 7 minutes on one 2013-era Xeon server (p. 10; hardware p. 9).
- Drain's time cost is linear in the number of lines, O((d + cm) n) (pp. 10-11).
- Preprocessing needs at most two simple variable regexes per dataset; BGL needs one instead of 376 full-message regexes (p. 3).
- With PCA anomaly detection on HDFS, Drain parsing finds 10,720 of 16,838 anomalies with 293 false alarms; perfect parsing finds 11,195 with 278 (p. 12, Table 5).
- A parser with 0.93 accuracy (SHISO) produced about 6 times more false alarms than the others downstream (p. 12).
- Parameters tuned by hand on one system can drop accuracy to about 0.25 on another (BGL), while Drain's automatic rule keeps 0.99 (p. 12, Fig. 8; read from chart).

## Quotable sentences

> "Although high accuracy is necessary for log parsing methods, it does not guarantee good performance in system reliability management tasks." (p. 11)

> "Although we cannot guarantee that the dynamic update mechanism is perfect for all system logs, we find it generally works well on a wide range of system logs, as demonstrated in our experiments." (p. 7)

> "even when all the log messages are correctly parsed, the log mining model still leaves 34% of anomalies at large." (p. 12)

> "Adding log event IDs into the logging statements can improve the accuracy of log parsing, because developers can generate structured logs based on log event IDs directly." (p. 12)

## Methodology weaknesses and things glossed over

- **Lenient metric.** Pairwise F-measure is dominated by frequent templates. A parser can mis-group most rare templates and still score 0.99. Rare templates (errors, new failure messages) are exactly the ones that matter for RCA. The paper never reports per-template correctness. (Later benchmark work defined stricter metrics; outside this paper, to verify which.)
- **Small samples.** Six of 11 datasets are 2,000 random lines (p. 8). Random sampling also breaks the time order, which matters for an online parser that learns as it goes.
- **Unclear labels for big datasets.** They say all 11 were labelled by hand (p. 8), but BGL has 4.7M and HDFS 11.2M lines. How the full sets were labelled (by hand? by regex lists?) is not explained.
- **"No parameters" is partly true.** Per-dataset preprocessing regexes are domain knowledge (p. 9), the special-character set is fixed and can be customised (p. 5), and mt = 0.95 was set for Proxifier (p. 9). The constants 0.5 in Eqs. 3-4 and the log base rule are fixed design choices, tuned (implicitly) on these same datasets.
- **Design tuned on the test data.** The split-token rules come from the authors' "previous experience" (p. 4) on largely the same datasets. There is no held-out system. Rules like "first or last token is a constant" may fail on other formats (e.g. logfmt key=value lines, JSON lines, lines that start with a timestamp or a request ID).
- **Baselines tuned by the authors.** "We re-tune the parameters to optimize their performance" (p. 9), with no details of the search. Fairness cannot be checked.
- **No variance.** Runs were repeated 10 times (p. 9) but only one number is shown per cell. Is it the mean? Not stated.
- **Speed percentages on tiny times.** 97.14% is 4.12 s vs 0.12 s on 2,000 lines (Table 3). The relative numbers inflate the effect.
- **Memory claim not measured.** They say IPLoM needs all data in memory and Drain does not (p. 10), but they report no memory numbers.
- **One downstream task, one dataset.** Anomaly detection on HDFS only (p. 11-12), and that task barely separates the parsers (Drain = IPLoM on detected anomalies). It shows parsing accuracy and downstream use do not line up, which slightly undercuts the focus on Table 2.
- **Length assumption.** Templates whose variable part has a variable number of tokens (free text, stack traces, paths with spaces) get split into many groups. The fix (merge) is optional and was used once.
- **Small inconsistency.** Text says 6 datasets came from others and 5 were collected (p. 8), while listing Thunderbird among the others' datasets in a way that does not add up cleanly to the stated split. Minor, but shows loose reporting.

## Open questions the paper leaves

- How accurate is Drain on rare and new templates (the error lines)? Could our work answer it: partly. We have labelled fault runs where the important log lines are rare error templates; we could measure whether our masking keeps them separate.
- How well does it handle structured formats (logfmt, JSON, Spring prefixes with trace IDs)? Our Sock Shop logs are exactly these formats; our tool special-cases logfmt for this reason.
- Does parsing quality change RCA results (not just anomaly detection)? We could test: our log tool with regex masking vs with Drain templates, scored on the RCA verdict. Not done yet.
- How does accuracy behave when log statements change mid-stream (version updates)? The paper claims adaptivity but never tests an update.
- The event-ID idea (p. 12): if apps logged event IDs, parsing would be trivial. Not tested.

## How we can use it

- **Related-work sentence (draft):** "Log lines are usually reduced to templates before analysis; Drain (He et al., 2018) does this online with a fixed-depth tree and reports pairwise parsing accuracy of 0.92 to 1.00 on 11 public system-log datasets. Our log tool uses only the regex masking step of this kind of parser, because the agent reads templates rather than feeding them to a statistical model."
- **Method to borrow:**
  - The core idea is simple and is already close to what we do: mask variables (IPs, IDs, numbers) with small regexes, then count each template over time. Drain's evidence that a few variable regexes go a long way (one regex for BGL, p. 3) supports our regex-only design.
  - If we ever need real grouping (lines that differ in more than masked tokens), use Drain3 or the logpai implementation rather than writing our own. Pin the version and report its settings.
  - Their downstream check (Table 5): compare a task result with "ground-truth parsing" to see whether parsing is the bottleneck. We could do the same: run the log blueprints with our templates vs hand-labelled templates on a few runs.
- **Compare with our results:** Not a direct comparison. If we report how many templates per container our tool produces and how many error templates appear only in fault windows, Drain's numbers give readers a scale. We cannot claim an accuracy number for our masking unless we label some logs.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not a standard parser like Drain, and how accurate are your templates?" Answer: (1) the agent only needs stable keys for counting and first-seen time, and Table 5 here shows that downstream results are often insensitive to parsing accuracy; (2) we can add a small labelled check. Also cite it for the risk that rare templates get merged or split, which would hide the "new template mid-run" signal our tool uses. (No PLAN.md ids checked; to verify.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Real link to the logs modality only. Drain is the standard way to turn logs into templates, which is the input to our log tool. Our `Blueprint/agent/logtool.py` `template()` function is roughly Drain's preprocessing layer alone (regex masks for UUIDs, hex IDs, IPs, timestamps, numbers), plus logfmt-aware handling. It does not do Drain's length/token/similarity grouping. So two lines that differ in an unmasked word stay as two templates (Drain would merge them; that is a design choice we should state).
- Our tool's "template first seen mid-run" signal depends on templates not being over-merged. Drain's per-group thresholds make merging harder as groups get more variables (p. 7), which is the safer direction for this signal.
- No link to kernel tracing. Drain is for text logs; kernel trace events (LTTng) are already structured (event name + fields), so they need no parsing of this kind.
- No link to agent design or expert knowledge encoding (no SOPs, runbooks or skills). The heuristic rules are hand-designed parser rules, not diagnosis knowledge.
- Speed: our runs are minutes long per container, far below the millions of lines here, so parsing speed is not a concern for us.

## To verify

- Whether this extended version was published in a journal (venue, volume, pages, DOI). The PDF has only blank template headers.
- Exact accuracy values in Figs. 7-8: only bar charts, no printed numbers. My readings (e.g. BGL manual about 0.25) are approximate.
- Which stricter parsing metrics later benchmark papers proposed (e.g. Zhu et al. 2019 "Tools and benchmarks for automated log parsing", Loghub-2.0). Outside this paper; not checked here.
- Whether Drain3 (the common Python library) follows this DAG version or the ICWS 2017 fixed-depth tree. Not stated in this paper.
- Whether PLAN.md has a reviewer-comment id for "log template accuracy".

## Terms

- Log parsing: turning free-text log lines into a template (fixed words) plus a list of variable values.
- Log template / log event: the fixed part of a log message with variables replaced by "*", one per logging statement in the code.
- Online (streaming) parser: a parser that handles one line at a time as it arrives and updates its templates, instead of reading the whole log first.
- Offline (batch) parser: a parser that needs all log lines up front before it can build templates.
- Directed acyclic graph (DAG): a graph whose edges have a direction and that has no loops; here it is a short fixed path that narrows which templates a line is compared with.
- Split token: the first or last word of a line, used by Drain to route the line, chosen to avoid words with digits.
- Over-parsing: one real template wrongly split into several templates.
- Under-parsing: different templates wrongly merged into one.
- Similarity threshold (st): the minimum share of matching fixed words needed for a line to join an existing template.
- Longest common subsequence (LCS): the longest list of tokens that appears in the same order in two sequences, not necessarily next to each other.
- Pairwise F-measure (parsing accuracy here): a score from 0 to 1 that checks, for every pair of lines, whether the parser put them together exactly when the ground truth does.
- Event count matrix: a table with one row per session (here an HDFS block) and one column per template, holding how often each template appeared.
- TF-IDF: a weighting that lowers the weight of templates that appear in almost every row.
- PCA anomaly detection: a method that learns the normal pattern of the count matrix and flags rows that do not fit it.
- Preprocessing regex: a small regular expression that replaces a known variable type (IP, block ID) with a fixed placeholder before parsing.
