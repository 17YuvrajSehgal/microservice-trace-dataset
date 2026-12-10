# Drain (ICWS 2017): online log parsing with a fixed-depth tree

## Citation

- **APA:** He, P., Zhu, J., Zheng, Z., & Lyu, M. R. (2017). Drain: An online log parsing approach with fixed depth tree. In *2017 IEEE 24th International Conference on Web Services (ICWS)* (pp. 33-40). IEEE. https://doi.org/10.1109/ICWS.2017.13
- **In-text:** (He et al., 2017)
- **PDF:** `research-docs/papers/claude-recommendations/Drain_An_Online_Log_Parsing_Approach_with_Fixed_Depth_Tree.pdf`
- **Version:** Published conference version (IEEE Xplore copy). The footer on p. 33 reads "2017 IEEE 24th International Conference on Web Services", "978-1-5386-0752-7/17 $31.00 © 2017 IEEE", "DOI 10.1109/ICWS.2017.13". Page numbers below are the printed proceedings pages 33 to 40 (PDF page 1 = p. 33, PDF page 8 = p. 40).
- **Cite key:** he2017drain

First author and year confirmed from p. 33: Pinjia He, ICWS 2017. File name kept as `he-2017-drain.md`. This is the paper most people mean when they cite "Drain". The extended version is in `he-2018-drain-dag.md` (see "What differs from the DAG version" below).

```bibtex
@inproceedings{he2017drain,
  author    = {He, Pinjia and Zhu, Jieming and Zheng, Zibin and Lyu, Michael R.},
  title     = {Drain: An Online Log Parsing Approach with Fixed Depth Tree},
  booktitle = {2017 IEEE 24th International Conference on Web Services (ICWS)},
  year      = {2017},
  pages     = {33--40},
  publisher = {IEEE},
  doi       = {10.1109/ICWS.2017.13}
}
```

## Why it matters for our paper (2–4 lines)

This is the standard citation for "log lines are reduced to templates" in the logs part of our method (`Blueprint/agent/logtool.py`). Our tool does only something like Drain's Step 1 (regex masking of variables), not its tree search or similarity grouping. Cite this version (not the 2018 DAG preprint) when we say "we use Drain-style masking" or when we compare with a Drain baseline, because it is the peer-reviewed one and the one Drain3 and most later work point to (Drain3 link: to verify). Use in: method (log tool), related work, threats to validity.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (online log parser), short conference paper |
| Data source | 5 log datasets: BGL, HPC, HDFS, Zookeeper, Proxifier (p. 36, Table I) |
| Scope (country, system, domain) | Supercomputer logs (BGL, HPC), distributed systems (HDFS, Zookeeper), one desktop app (Proxifier) (p. 36). Framed for "Web service management" (p. 33) |
| Period | Not stated for the logs |
| Sample size (N, unit) | Log messages per dataset: 10,108 (Proxifier) to 11,175,629 (HDFS); events per dataset: 8 to 376 (p. 36, Table I) |
| Main method | Fixed-depth parse tree: regex preprocessing -> route by token count -> route by first (depth-2) tokens -> pick the most similar template in the leaf list -> update template or create a new group (pp. 34-36) |
| Evaluation (metric, baseline) | Pairwise F-measure called "accuracy"; running time in seconds; one anomaly detection case (PCA on HDFS). Baselines: LKE, IPLoM (offline), SHISO, Spell (online) (pp. 36-38) |
| Main finding (one line, with number) | Best accuracy on 4 of 5 datasets (Proxifier: 0.86 vs Spell 0.87); 51.85% to 81.47% less running time than the best earlier online parser (p. 33, p. 37 Tables III-IV) |

## Section-by-section notes

### Abstract

- Logs are used for Web service management. The usual pipeline: parse raw logs into structured events, then apply data mining (p. 33).
- Most parsers are offline (batch). As log volume grows, offline training on all logs gets slow (p. 33).
- Drain is online (streaming). It uses "a fixed depth parse tree, which encodes specially designed rules for parsing" (p. 33).
- Claims: 5 datasets, more than 10 million lines; highest accuracy on four, comparable on the fifth; "51.85%∼81.47% improvement in running time compared with the state-of-the-art online parser"; an anomaly detection case study (p. 33).

### I. Introduction

- Motivation is service-oriented architecture and cloud services (Amazon EC2). Both providers and users need log analysis (p. 33).
- Uses of logs: anomaly detection, fault diagnosis, performance improvement, business model mining, user behaviour analysis (p. 33).
- Example HDFS line with timestamp, level, component and free text (p. 33).
- Why hand-written regexes do not scale (p. 33): 50 GB (120 to 200 million lines) per hour [13]; code from hundreds of developers; "hundreds of new logging statements every month" [14].
- Source-code-based parsing (Xu et al. [3]) needs the code, often unavailable (p. 34). Data-driven offline parsers are limited by one machine's memory and do not fit a streaming log shipper setup (p. 34).
- Earlier online parsers (Spell [16], SHISO [17]) are "not accurate and efficient enough" (p. 34).
- Contributions (p. 34): the fixed-depth tree parser; experiments on 5 datasets; code release [18] (a personal CUHK URL, `appsrv.cse.cuhk.edu.hk/~pjhe/Drain.py`, p. 40).
- Small inconsistency: the intro says "51.8%∼81.47%" (p. 34) while the abstract and Table IV say 51.85% (p. 33, p. 37).

### II. Overview of log parsing

- Parsing separates the constant part (the log event / template) from the variable part (p. 34).
- Fig. 1 (p. 34): three simplified HDFS lines become templates like "Receiving block * src: * dest: *", each tied to a block ID.
- Like other parsers, they treat parsing as clustering: lines with the same event go into one log group (p. 34).

### III. Methodology

- **A. Overall tree structure (pp. 34-35).** Comparing a new line to every log group is slow because groups grow. The tree bounds how many groups are compared. Root and internal nodes hold only routing rules; leaf nodes hold a list of log groups. Each log group = a log event (template) + a list of log IDs. All leaves sit at the same fixed `depth`. A second parameter `maxChild` caps the number of children of a node to stop "branch explosion" (p. 35).
- **B. Step 1, preprocess by domain knowledge (p. 35).** The user gives simple regexes for common variables (IP, block ID). Matched tokens are "removed" (p. 35); example `blk_[0-9]+`. Regexes match tokens, not whole messages, so they stay simple. "The data sets used in our evaluation section require at most two such regular expressions" (p. 35). Justified by their earlier study [19] showing preprocessing helps.
- **C. Step 2, search by message length (p. 35).** First layer = token count. Assumption: lines of one event "will probably have the same log message length". They say exceptions "can be handled by simple postprocessing", but no postprocessing is described or used in this paper (p. 35).
- **D. Step 3, search by preceding tokens (p. 35).** Assumption: tokens at the start of a line are more likely to be constants. The next (depth - 2) layers each route on one leading token. Tokens with digits go to a special "*" node, to avoid one branch per number (e.g. "120 bytes received"). If a node already has maxChild children, new tokens also go to "*" (p. 35).
- **E. Step 4, search by token similarity (p. 36).** Eq. 1: simSeq = (number of positions where line token equals template token) / n, with n the line length. Note: in this version the "*" positions in the template count as mismatches (a line token never equals "*"), and n includes them. Pick the group with the highest simSeq; join it if simSeq >= st (a fixed, user-set threshold); otherwise return None (p. 36).
- **F. Step 5, update the tree (p. 36).** If a group is found: add the log ID; positions where line and template differ become "*". If not: create a new group whose template is the line itself, and add missing internal nodes and leaf along the path. Fig. 3 example: "Receive 120 bytes" creates a new "Receive" node and a "*" node because "120" has digits (p. 36).

### IV. Evaluation

- **A.1 Datasets (p. 36, Table I).** BGL (BlueGene/L, LLNL), HPC (Los Alamos, 49 nodes), HDFS (203-node EC2 cluster from [3]) came from other researchers. Zookeeper (32-node lab cluster) and Proxifier were collected by the authors. How the ground-truth events were labelled is not described at all.
- **A.2 Baselines (pp. 36-37).** LKE (Microsoft, hierarchical clustering), IPLoM (three-step partitioning), both offline; SHISO (tree with fixed child count) and Spell (longest common subsequence + prefix tree), both online.
- **A.3 Metric and setup (p. 37).** Accuracy = F-measure over pairs of lines (Eqs. 3-5). TP = two same-event lines in the same group; FP = two different-event lines in one group; FN = two same-event lines in different groups. Machine: Xeon E5-2670v2, 128 GB RAM, Ubuntu 14.04.2, kernel 3.16.0. "We run each experiment 10 times to avoid bias" (p. 37). Preprocessing removed IPs (HPC, Zookeeper, HDFS), core IDs (BGL), block IDs (HDFS), application IDs (Proxifier) (p. 37). Drain parameters per dataset in Table II; maxChild = 100 everywhere. Other parsers were re-tuned but their settings are "not presented here because of the space limit" (p. 37).
- **B. Accuracy (p. 37, Table III).** LKE could only run on Proxifier in full; on the other four its accuracy comes from 2k-line random samples (p. 37). Drain best on BGL, HPC, HDFS, Zookeeper; second on Proxifier (0.86 vs 0.87). Reasons given: length + first tokens; ignoring digit tokens avoids over-partitioning; tunable depth and st "allows users to conduct fine-grained tuning on different data sets" (p. 37).
- **C. Efficiency (pp. 37-38, Table IV, Table V, Fig. 4).** Drain fastest of all five parsers on all five datasets. "Drain only needs 2 min to parse 4m BGL log messages and 6 min to parse 10m HDFS log messages" (p. 38). Faster than IPLoM on all five, and IPLoM must load everything into memory (p. 38). Scaling test: 25 random samples (5 sizes x 5 datasets, Table V, p. 38). Complexity O((d + cm)n): d = depth, c = candidate groups in a leaf, m = message length; all treated as constants, so O(n) (p. 38). simSeq is O(m1 + m2); SHISO and Spell use LCS, O(m1 x m2) (p. 38).
- **D. Anomaly detection case (pp. 38-39, Table VI).** HDFS: 575,061 blocks, 29 event types, 16,838 anomalous blocks labelled by the original authors (p. 38). Pipeline: parse -> event count matrix (block x event) -> TF-IDF -> PCA. Only the parser changes. LKE skipped (too slow).

### V. Related work

- Log analysis for service management: mining, behaviour analysis, anomaly detection, fault diagnosis, performance (p. 39).
- Log parsing: source-code-based [3]; data-driven LKE, IPLoM (offline), SHISO, Spell (online) (p. 39). Claims Drain "greatly outperforms existing online log parsers" and "even performs better than the state-of-the-art offline parsers" (p. 40).
- Reliability of Web service systems: QoS-based selection, monitoring, performance prediction (p. 40). Not related to parsing; framing for the ICWS venue.

### VI. Conclusion

- Restates claims; no limitations section and no future work section (p. 40).

### Acknowledgment and references

- Read (p. 40). Funding: NSFC, 973 Program, Hong Kong RGC. Nothing new for results.

## What differs from the DAG version (he-2018-drain-dag.md)

| Aspect | ICWS 2017 (this paper) | 2018 DAG preprint |
| --- | --- | --- |
| Structure | Fixed-depth tree: length -> first (depth-2) tokens -> leaf list (p. 35) | Five-layer DAG: preprocess -> length -> first-or-last split token -> similarity -> output/merge |
| Routing token | Leading tokens only; digit tokens go to "*" (p. 35) | First or last token, chosen by a rule (avoid digits, then special characters) |
| Parameters | User sets `depth` and `st` per dataset (Table II, p. 37) plus maxChild = 100 | No depth/st to tune; per-group st starts from a formula and rises as wildcards appear |
| Similarity | simSeq over all n positions; "*" counts as mismatch (Eq. 1, p. 36) | Counts only non-"*" template positions; ties go to fewer wildcards |
| Merge step | None (only promised "simple postprocessing", p. 35) | Optional LCS merge (used on Proxifier, mt = 0.95) |
| Cache | None | Last-matched-group cache per length node |
| Datasets | 5 (BGL, HPC, HDFS, Zookeeper, Proxifier) | 11 (adds Thunderbird, Hadoop, Spark, Windows, Linux, Apache) |
| Baselines | LKE, IPLoM, SHISO, Spell | Adds LogSig |
| Accuracy (HPC / Proxifier) | 0.84 / 0.86 (p. 37) | 0.96 / 0.92 |
| Speed claim | 51.85% to 81.47% faster than best online parser | 37.15% to 97.14% (65.54% mean) |
| HDFS anomaly case | Drain = IPLoM exactly: 10,998 reported, 10,720 detected, 278 false alarms (p. 39) | Drain 11,013 reported, 10,720 detected, 293 false alarms |
| Limitations / future work | None | Has a discussion section (event IDs, distributed parsing) |

What it means: the 2017 version needs hand-tuned depth and st per dataset (st from 0.3 to 0.5, depth 3 or 4). The DAG version's Fig. 8 shows hand-tuned parameters can fail badly on another system. So anyone running Drain 2017-style (and Drain3, which keeps depth and st as settings; to verify against Drain3 docs) must report the settings and say how they were chosen. The DAG version also fixed the two weak datasets (HPC, Proxifier) where this version only tied or lost.

## Tables and figures explained

All tables and figures below were viewed as page images (pp. 35, 36, 37, 39).

- **Fig. 1 (p. 34).** Three HDFS lines -> three templates, each with a block ID. Shows what "template" and "structured log" mean.
- **Fig. 2 (p. 35).** Tree with depth 3: Root -> "Length: 4 / 5 / ... / 10" -> "Send", "Receive", "Starting", "*" -> leaf list of log groups. Example group: "Receive from node *" with log IDs [1, 23, 25, 46, 345, ...].
- **Fig. 3 (p. 36), depth = 4.** Before: Root -> Length 3 -> Send -> block -> group "Send block 44". After "Receive 120 bytes": new "Receive" node -> "*" node (because "120" has digits) -> new group. Illustrative only.
- **Table I (p. 36), datasets.** BGL 4,747,963 lines, length 10 to 102, 376 events; HPC 433,490, 6 to 104, 105 events; HDFS 11,175,629, 8 to 29, 29 events; Zookeeper 74,380, 8 to 27, 80 events; Proxifier 10,108, 10 to 27, 8 events. All full datasets, unlike the 2k samples later used in the DAG version for six other systems.
- **Table II (p. 37), Drain settings.** depth: BGL 3, HPC 4, HDFS 3, Zookeeper 3, Proxifier 4. st: 0.3, 0.4, 0.5, 0.3, 0.3. Meaning: each dataset got its own settings, and there is no word on how they were picked (likely tuned on the same data that is then scored).
- **Table III (p. 37), accuracy.** Drain: BGL 0.99, HPC 0.84, HDFS 0.99, Zookeeper 0.99, Proxifier 0.86. IPLoM: 0.99, 0.65, 0.99, 0.99, 0.85. Spell: 0.98, 0.82, 0.87, 0.99, 0.87. SHISO: 0.87, 0.53, 0.93, 0.68, 0.85. LKE: 0.67, 0.17, 0.57, 0.78, 0.85. What it means: "best on four" is mostly ties. On BGL, HDFS and Zookeeper Drain ties IPLoM at 0.99 (and Spell on Zookeeper). The only clear wins are HPC (0.84 vs Spell 0.82, a 2-point gap) and HDFS vs the online parsers (0.99 vs Spell 0.87). Proxifier has only 8 events and everyone scores 0.85 to 0.87, so it barely separates anything. HPC 0.84 is the weakest number; it is the dataset the DAG version later raised to 0.96. Also, LKE's numbers on four datasets come from 2k samples, while the others appear to be on the full data (the text does not say clearly), so LKE's row is not like-for-like.
- **Table IV (p. 37), running time in seconds.** Drain: BGL 115.96, HPC 8.76, HDFS 325.7, Zookeeper 1.81, Proxifier 0.27. Spell: 447.14, 47.28, 676.45, 5.27, 0.87. SHISO: 10,964.55, 582.14, 6,649.23, 87.61, 8.41. IPLoM: 140.57, 12.74, 333.03, 2.17, 0.38. LKE: N/A except Proxifier 8,888.49. The "Improvement" row is against Spell, the faster online baseline. I checked: BGL (447.14 - 115.96) / 447.14 = 74.07%; HPC (47.28 - 8.76) / 47.28 = 81.47%; HDFS (676.45 - 325.7) / 676.45 = 51.85%. What it means: real time saved is large on BGL (331 s) and HDFS (351 s). Drain vs IPLoM on HDFS is 325.7 vs 333.03 s, a 2% gap, so "faster than IPLoM on all five" is true but small. One value per cell; no spread over the 10 runs.
- **Table V (p. 38).** Scaling sample sizes, e.g. BGL 400 to 4m, HDFS 1k to 10m, Proxifier 600 to 9,600.
- **Fig. 4 (p. 39), log-scale time vs size, five panels.** All curves are near-straight lines (linear growth). Drain (red star) is the lowest line on every panel, with IPLoM (open blue circle) almost on top of it at larger sizes. Spell is about 2 to 5 times slower; SHISO 10 to 100 times slower; LKE stops after a few sizes and rises much faster (quadratic). On Proxifier the gap between Drain and IPLoM is clearest at the smallest size. Read from the chart; no exact values are printed.
- **Table VI (p. 39), HDFS anomaly detection, 16,838 true anomalies.** Drain and IPLoM: identical rows, 10,998 reported, 10,720 detected (63%), 278 false alarms (2.5%). Spell (accuracy 0.87): 10,949 reported, 10,674 detected (63%), 275 false alarms. SHISO (0.93): 13,050 reported, 11,143 detected (66%), 1,907 false alarms (14.6%). Ground truth parsing: 11,473 reported, 11,195 detected (66%), 278 false alarms (2.4%). What it means: (1) The PCA detector misses 34% even with perfect parsing, so the detector, not the parser, is the main limit. (2) Drain is 475 detections (about 3 points of recall) below perfect parsing. (3) Parsing accuracy does not predict the downstream result: Spell at 0.87 is almost as good as Drain at 0.99; SHISO at 0.93 detects more anomalies than Drain (11,143 vs 10,720) but with about 7 times more false alarms. The authors present SHISO only as "6 times worse" on false alarms (p. 39) and do not mention that it has higher recall. (4) The "%" in the false alarm column is false alarms / reported, not a false positive rate over the 558,223 normal blocks.

## Key findings to cite (with page numbers)

- Drain has the best or tied-best accuracy on 4 of 5 datasets (BGL 0.99, HPC 0.84, HDFS 0.99, Zookeeper 0.99) and 0.86 on Proxifier vs Spell's 0.87 (p. 37, Table III).
- Drain needs 51.85% to 81.47% less running time than Spell, the best earlier online parser (p. 37, Table IV).
- Drain parses 4.7M BGL lines in 116 s and 11.2M HDFS lines in 326 s on one Xeon server (p. 37, Table IV; hardware p. 37).
- Each evaluated dataset needs at most two simple preprocessing regexes (p. 35).
- Drain's time cost is O((d + cm)n), linear in the number of lines (p. 38).
- On HDFS with PCA, Drain parsing detects 10,720 of 16,838 anomalies with 278 false alarms; perfect parsing detects 11,195 with 278 (p. 39, Table VI).
- A parser with 0.93 accuracy (SHISO) produced 1,907 false alarms, about 6 to 7 times more than the others (p. 39, Table VI).

## Quotable sentences

> "Although high accuracy is necessary for log parsing methods, it does not guarantee good performance in the subsequent log mining task." (p. 38)

> "because log mining could be sensitive to some critical events, little parsing error may cause an order of magnitude performance degradation in log mining" (p. 38)

> "even when all the log messages are correctly parsed, the log mining model still leaves 34% of anomalies at large." (p. 39)

> "the data sets used in our evaluation section require at most two such regular expressions." (p. 35)

> "This step is based on the assumption that tokens in the beginning positions of a log message are more likely to be constants." (p. 35)

## Methodology weaknesses and things glossed over

- **Parameters tuned per dataset, on the test data.** depth and st differ per dataset (Table II, p. 37) with no tuning procedure and no held-out data. The claim that tuning "allows users to conduct fine-grained tuning" (p. 37) is presented as a strength, but it means the accuracy numbers are best-case. The DAG paper's Fig. 8 later shows transferred settings can collapse accuracy.
- **Baseline settings hidden.** "We also re-tune the parameters of other log parsers ... which is not presented here because of the space limit" (p. 37). Fairness cannot be checked from the paper.
- **Labels not described.** No word on how ground-truth events for 11M HDFS or 4.7M BGL lines were made (p. 36). The accuracy scores depend fully on them.
- **Lenient metric.** Pairwise F-measure is dominated by frequent events. Rare error templates, the ones that matter for RCA, can be wrong with little effect on the score.
- **No variance.** 10 repeats (p. 37) but one number per cell. Is it the mean? Not stated. Timing differences like 325.7 vs 333.03 s (HDFS, Drain vs IPLoM) may be within noise.
- **Mixed evaluation sizes.** LKE accuracy on 2k samples vs others on full data (p. 37). Scaling samples are random draws (p. 38), which break time order. That matters for an online parser whose templates depend on arrival order.
- **Length assumption left open.** Lines of one event with different token counts become separate groups. The promised "simple postprocessing" (p. 35) is never defined or tested here.
- **"Leading tokens are constants" is untested.** It comes from intuition (p. 35). Logs that start with a request ID, thread name, or a key=value pair break it; such lines fall into "*" nodes and leaf lists grow, which also weakens the O(n) claim (c is "regarded as a constant", p. 38, not measured).
- **Memory claim not measured.** Drain "is not limited by the memory of single computer" (p. 38), but Drain keeps all log IDs in its groups (Fig. 2), which also grows with n. No memory numbers.
- **One downstream task, one dataset, and selective reading of it.** Table VI shows SHISO has higher recall than Drain; the text reports only its false alarms (p. 39). The case also cannot separate Drain from IPLoM.
- **No threats or limitations section** (pp. 33-40).
- **Code link is a personal university URL** (p. 40), likely not durable. The maintained code is in the logpai repository (to verify).

## Open questions the paper leaves

- How should depth and st be set on a new system with no labels? Could our work answer it: partly. If we ever run Drain on Sock Shop or Train Ticket logs, we must choose settings without tuning on test runs; our frozen dev/test protocol gives a clean way to do this.
- Does the leading-token assumption hold for container logs (logfmt, JSON, Spring lines with trace IDs)? Our logs are these formats. We could check how many lines fall into "*" routes.
- Does parsing quality change RCA results, not just PCA anomaly detection? We could compare our regex masking vs Drain templates on the log blueprints, scored on the RCA verdict. Not done.
- How does order matter for an online parser? The paper samples randomly. Our runs are time-ordered, fault starts mid-run; a new error template must appear as a new group and not be absorbed. Not tested here.

## How we can use it

- **Related-work sentence (draft):** "Log analysis usually starts by reducing lines to templates. Drain (He et al., 2017) does this online with a fixed-depth parse tree after a small set of variable-masking regexes, and reports pairwise parsing accuracy of 0.84 to 0.99 on five system-log datasets. Our log tool keeps only the masking step, because the agent reads and counts templates rather than feeding them to a statistical model."
- **Method to borrow:**
  - Step 1 idea: a few token-level regexes (IDs, IPs, numbers) go a long way (at most two per dataset, p. 35). This is the part our `template()` already does.
  - The Table VI design: run the same downstream task with "ground truth" parsing vs automatic parsing to see whether parsing is the bottleneck. We could do this on a few labelled runs.
  - If we add a real parser as a baseline, use a maintained implementation (Drain3 or logpai), report depth and st, and fix them on dev runs only.
- **Compare with our results:** No direct comparison. We do not measure template accuracy. If we report it, Table III gives a scale, but our logs (microservice container logs) differ from these system logs.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not Drain?" Answer: (1) Table VI here shows downstream results are often insensitive to parsing accuracy; (2) Drain's own settings are dataset-tuned (Table II), which our protocol would have to handle; (3) our signal "new template first seen mid-run" needs rare templates kept separate, which pairwise accuracy does not measure. PLAN.md ids not checked (to verify).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Real link to the logs modality only. Drain is the reference for turning log lines into templates, the input of our log tool. Our `logtool.py` `template()` is close to Drain's Step 1 alone (regex masking), without Steps 2 to 5 (length, leading tokens, similarity, wildcard update). So two lines that differ in an unmasked word stay separate templates in our tool; Drain with st around 0.3 to 0.5 would often merge them. That is a design choice we should state.
- Drain's Step 5 turns differing positions into "*" as more lines arrive. For our "new error template mid-run" signal, an aggressive st could absorb a new error line into an old group of the same length and first token. Our regex-only approach does not have this risk.
- No link to kernel tracing: LTTng events are already structured (event name + fields) and need no parsing.
- No link to agent design or expert-knowledge encoding (no SOPs, runbooks, skills). The routing rules are parser heuristics, not diagnosis knowledge.
- Speed: our per-container logs are far smaller than millions of lines, so parsing speed does not matter for us.

## To verify

- Whether Drain3 (the common Python library) follows this 2017 tree design with depth and st (it seems to, from general knowledge, but not checked here).
- Whether the logpai/logparser repo is the maintained home of the code (the paper gives only a personal CUHK URL, p. 40).
- How the ground-truth labels for the five datasets were made (not in this paper; maybe in ref [19], He et al. DSN'16).
- Whether Table III accuracy for IPLoM, SHISO, Spell and Drain was on full datasets or samples (text is unclear, p. 37).
- PLAN.md ids for a "log template accuracy" reviewer comment.

## Terms

- Log parsing: turning free-text log lines into a template (fixed words) plus a list of variable values.
- Log event / log template: the fixed part of a log line, with variables replaced by "*"; one per logging statement in the code.
- Log group: Drain's cluster of lines that share one template, stored as the template plus the IDs of its lines.
- Online (streaming) parser: a parser that handles one line at a time as it arrives, with no separate training pass.
- Offline (batch) parser: a parser that needs all log lines first before it can build templates.
- Fixed-depth parse tree: a tree where every path from the root to a leaf has the same length, so the work per line is bounded.
- depth (Drain parameter): the fixed depth of the leaves; it sets how many leading tokens are used for routing (depth minus 2).
- maxChild: the maximum number of children a tree node may have; extra tokens are routed to a "*" child.
- Similarity threshold (st): the minimum share of matching tokens needed for a line to join an existing log group.
- simSeq: Drain's similarity score, the share of token positions where a line and a template have the same token.
- Wildcard (*): a placeholder that marks a variable position in a template.
- Branch explosion: the tree growing one branch per distinct value (for example per number), which makes it huge and slow.
- Over-partitioning / under-partitioning: splitting one real event into several groups / merging different events into one group.
- Pairwise F-measure (parsing accuracy here): a 0-to-1 score that checks, for every pair of lines, whether the parser put them in the same group exactly when the ground truth does.
- Longest common subsequence (LCS): the longest list of tokens that appears in the same order in two sequences, not necessarily next to each other.
- Event count matrix: a table with one row per session (here an HDFS block) and one column per template, holding how often each template occurs.
- TF-IDF: a weighting that lowers the weight of templates that occur in almost every row.
- PCA anomaly detection: a method that learns the normal pattern of the count matrix and flags rows that do not fit it.
