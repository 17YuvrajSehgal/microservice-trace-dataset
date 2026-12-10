# DiagFusion: robust failure diagnosis of microservices from multimodal data

## Citation

- **APA:** Zhang, S., Jin, P., Lin, Z., Sun, Y., Zhang, B., Xia, S., Li, Z., Zhong, Z., Ma, M., Jin, W., Zhang, D., Zhu, Z., & Pei, D. (2023). Robust failure diagnosis of microservice system through multimodal data. *arXiv preprint* arXiv:2302.10512v2.
- **In-text:** (Zhang et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_Robust-Failure-Diagnosis-of-Microservice-System-through-Multimodal-Dat.pdf`
- **Version:** preprint (arXiv 2302.10512v2, cs.SE, 31 May 2023, p. 1). IEEE journal-style layout, but the PDF prints no journal name, volume or DOI. Page numbers below are the arXiv pages (1 to 14); they may differ from the published version.
- **Cite key:** zhang2023diagfusion

```bibtex
@article{zhang2023diagfusion,
  author  = {Zhang, Shenglin and Jin, Pengxiang and Lin, Zihan and Sun, Yongqian and Zhang, Bicheng and Xia, Sibo and Li, Zhengdan and Zhong, Zhenyu and Ma, Minghua and Jin, Wa and Zhang, Dai and Zhu, Zhenyu and Pei, Dan},
  title   = {Robust Failure Diagnosis of Microservice System through Multimodal Data},
  journal = {arXiv preprint arXiv:2302.10512},
  year    = {2023},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

DiagFusion is the standard "classic" (non-LLM) multimodal RCA baseline: metrics + logs + app traces, learned from labelled past failures, giving both the root-cause instance and the failure type. It is the main thing a reviewer will ask us to compare against. It needs many labelled training cases per failure type and encodes no expert knowledge; our blueprints encode expert procedure and work on kernel traces. Use in: related work, baseline section, discussion of "why not a supervised model".

## At a glance

| Item | Detail |
| --- | --- |
| Type | method (with a small empirical motivation study) |
| Data source | D1 = GAIA open dataset (CloudWise; simulated system, 10 microservices + MySQL + Redis, 5 hosts); D2 = private management system of a commercial bank (p. 3–4, 7) |
| Scope (country, system, domain) | Microservice systems; China (Nankai, Tsinghua, ZhejiangE-CommerceBank) plus Microsoft incident statistics (p. 1, 4) |
| Period | D2 failures Jan–Jun 2021 (p. 7); Microsoft IcM records Aug 2021–Aug 2022 (p. 4); D1 period not stated |
| Sample size (N, unit) | D1: 160 train + 939 test failure cases, 17 instances; D2: 80 train + 79 test, 18 instances (Table 2, p. 7) |
| Main method | Per-instance anomaly events from traces (3-sigma, status-code counts), logs (Drain templates), metrics (3-sigma, up/down) → fastText embedding with data augmentation → GNN (TAGConv) over a trace+deployment dependency graph → service group + failure type; instance ranked by count of anomaly events (p. 4–6) |
| Evaluation (metric, baseline) | Task 1: A@1..A@5, Avg@5 vs MicroHECL, MicroRank, AutoMAP, MS-Rank, PDiagnose. Task 2: weighted precision/recall/F1 vs Cloud19, LogCluster, CloudRCA. 5 repeats, mean only (p. 7–8) |
| Main finding (one line, with number) | Avg@5 0.75 (D1) and 0.76 (D2) vs best baseline 0.62 / 0.57; failure-type F1 0.839 / 0.800 vs best baseline 0.756 / 0.605 (Fig. 8, Table 3, p. 8) |

## Section-by-section notes

### Abstract

- Claims most diagnosis methods use one modality; an empirical study shows combining metrics, logs and traces helps (p. 1).
- Two challenges named: representing very different data in one form, and imbalanced failure types (p. 1).
- Method: embeddings + data augmentation for instance data; a dependency graph from deployment data and traces; a GNN for root-cause instance and failure type (p. 1).
- Headline: root-cause localization improved by 20.9% to 368%, failure type by 11.0% to 169% over existing methods (p. 1). These are relative gains over each baseline, so the large numbers come from comparing with very weak baselines (see Tables section).

### 1. Introduction

- Three modalities defined: traces (call trees), logs (semi-structured text), metrics (time series); "modality" means one data type (p. 1).
- Two reasons single modality fails: a failure touches several modalities, and some failures do not show in a given modality at all (p. 1–2).
- Fig. 1 example: a "missing file" failure gives error logs, more HTTP 500s in traces, and a drop in network-out bytes (p. 2).
- Contributions: (1) DiagFusion, "among the first" to learn one representation of trace, log and metric (p. 2); (2) data augmentation for few and imbalanced labels (p. 2); (3) experiments on two datasets, trained on 160 and 80 cases (p. 2).
- Code: "publicly available" at an anonymous link, https://anonymous.4open.science/r/DiagFusion-378D (p. 2, footnote 1).

### 2. Background

- 2.1: describes traces (Dapper spans; fields like start time, caller, callee, response time, status code), logs (timestamp, level, message; parsers like Drain), metrics (system and user-perceived). Adds **deployment data**: which instance runs where, used for propagation paths (p. 2–3). Data collection itself is out of scope (p. 2).
- 2.2: fastText chosen over word2vec/GloVe because it "can utilize more information"; it is trained in supervised mode (predicts the class of a document) and its hidden layer is used as the embedding (p. 3). GNN basics (GCN, GraphSAGE, GAT) (p. 3).
- 2.3 Problem statement: Task 1 = root cause instance localization (a ranking problem); Task 2 = failure type determination (classification into a predefined set) (p. 3). Labels come from operators' post-failure analysis or chaos engineering (p. 3).

### 3. Empirical study

- Done on GAIA: 10 microservices, MySQL, Redis, 5 hosts; five injected failure types (System stuck, Process crash, Login failure, File missing, Access denied) (p. 3–4).
- Table 1 (p. 3) gives one "typical symptom" per type per modality and the case counts: 505, 16, 527, 36, 15. The authors say "no modality alone can distinguish the patterns of these five types" (p. 4).
- Imbalance: Process crash + File missing + Access denied = 67 cases, only 12% of Login failure's 527 (p. 4).
- Microsoft IcM: N "completed" failures from Aug 2021 to Aug 2022, grouped into code, data, network, hardware, external. Fig. 2 (seen as image, p. 4): code ≈ 0.43N, external ≈ 0.32N, network ≈ 0.10N, data ≈ 0.08N, hardware ≈ 0.06N (read off the bars; N itself hidden for company policy, p. 4).
- My reading: the "empirical study" is thin. Table 1 shows one example symptom per type, not a measured analysis of hundreds of cases, although the text says "we examine hundreds of service instance failures" (p. 2). The Microsoft data only supports the imbalance claim, not the multimodal claim.

### 4. Approach

- 4.1 Overview (Fig. 3, p. 4): extract events from traces, logs, metrics → order by time → learn event embeddings with augmentation → build dependency graph (DG) from traces + deployment → GNN trained on historical failures. Online, an alert (from predefined rules) triggers diagnosis (Fig. 5, p. 6).
- 4.2 Unified event representation (p. 4–5):
  - "Instance" = a running container; "service group" = the logical service it belongs to (e.g. Billing vs Billing_cff19b) (p. 4).
  - Trace events: group spans by caller–callee pair; 3-sigma on numeric fields (response time); for categorical fields (status code), a "dramatic" increase in a value's count = anomaly. Event = <timestamp, caller-instance, callee-instance> (p. 4–5). The threshold for "dramatic" is not given.
  - Log events: Drain templates, hashed to a template id. Event = <timestamp, instance, template-id> (p. 5). Note: every log template becomes an event, not only error ones; in Fig. 7 INFO lines appear in the sequence (p. 7).
  - Metric events: 3-sigma, with direction up/down. Event = <timestamp, instance, metric, direction> (p. 5).
  - The shared keys are timestamp and instance id. Events are grouped per instance and sorted by time (Fig. 4, p. 5).
  - Relabeling: root-cause instance's sequence gets the failure type label; all other instances get "non-root-cause". p failures × q instances = N sequences (p. 5).
  - fastText trained supervised on these sequences (Eq. 1, negative log-likelihood), its output used as event vectors (p. 5).
- 4.3 GNN (p. 5–6):
  - Node feature = mean of the instance's event vectors (Eq. 2, p. 5).
  - Edges: caller↔callee in both directions from aggregated traces; plus edges between co-deployed instances (shared resources) from deployment data. Justified by two propagation ways: function calls and resource contention (p. 5).
  - Topology adaptive graph convolution (TAGConv) (Eq. 3, p. 6), then MaxPooling readout over the whole graph, then a fully connected layer: one output per service group (Task 1) or per failure type (Task 2) (p. 6).
- 4.4 Training (p. 6):
  - Augmentation: train fastText once (V0); make new sequences per class by copying a random sequence and swapping one event for its nearest neighbour (Euclidean) in V0; grow each class to e.g. 1000; retrain fastText (V1) (p. 6).
  - Ranking strategy: the GNN predicts a service group, not an instance, so the model survives container churn. Inside the group, instances are ranked "by the length of their event sequences": more anomaly events = higher rank (p. 6). This is a plain counting heuristic, so the instance-level part of Task 1 is not learned.
  - Joint learning: one loss summing cross-entropy over service groups and failure types (Eq. 4, p. 6). Justified mostly by halving training time (p. 6).
- 4.5 Running example (Fig. 6, Fig. 7, p. 6–7): D1 case, instance B1 "access denied" at 10:46; events from three modalities are interleaved in time; GNN predicts group "B" and "access denied"; B1 is Top-1; the whole process "takes less than 10 seconds" (p. 7). Fig. 7 seen in text extraction only (it is a diagram, no result numbers).

### 5. Evaluation

- RQ1 effectiveness, RQ2 ablation, RQ3 efficiency, RQ4 hyperparameters (p. 7).
- 5.1.1 Datasets (p. 7): split by time, earlier = train, later = test, "to prevent data leakage". D1 from Section 3. D2: bank management system, text says "14 instances" (p. 7) but Table 2 says 18 (p. 7). Five D2 types: CPU, memory, JVM-CPU, JVM-memory, IO; labelled by two operators separately then reconciled (p. 7). D2 is under NDA, not public (p. 7).
- Table 2 records (p. 7): D1 traces 2,321,280, logs 87,974,577, metrics 56,684,196; D2 traces 1,123,200, logs 21,356,923, metrics 8,228,010.
- 5.1.2 Baselines (p. 7–8): Task 1: MicroHECL, MicroRank (trace), AutoMAP, MS-Rank (metric), PDiagnose (multimodal). Task 2: Cloud19, LogCluster (log), CloudRCA (multimodal). Parameters "according to their papers", dataset-specific ones adapted "according to the range the papers provide or to our data" (p. 7–8). No tuning budget stated.
- 5.1.3 Metrics (p. 8): A@k (fraction of cases where the true root-cause instance is in the top k) and Avg@5 (mean of A@1..A@5). Weighted precision/recall/F1 for Task 2.
- 5.1.4 Implementation (p. 8): Python 3.7, PyTorch 1.10, fastText 0.9.2, DGL 0.9.0; 12-core Xeon E5-2650 v4, 128 GB RAM, **no GPU**. Each experiment repeated five times, average reported. No standard deviation.
- 5.2 RQ1 (p. 8): Avg@5 > 0.75 on both datasets; at least 0.13 above single-modal baselines; at least 0.18 above PDiagnose. Task 2 F1 0.80 on D2, at least 0.195 above baselines.
- 5.3 RQ2 ablation (p. 8–9): C1 no augmentation; C2 word2vec; C3 GloVe; C4 decision tree instead of GNN output; C5 kNN instead of GNN output. Authors claim DiagFusion beats all variants (p. 8), but see Table 4 notes below.
- 5.4 RQ3 efficiency (p. 9): online diagnosis within 12 s on average, called "quasi-real-time" because data interval is at least 30 s. Authors admit no clear speed advantage (p. 9).
- 5.5 RQ4 hyperparameters (Fig. 9, p. 9–10): embedding size 100 chosen; augmentation helps up to a point then adds noise; GNN depth best below 3; time window has little effect.

### 6. Discussion

- 6.1 Why learning (p. 9–10): accuracy, generalization, handles complex data; manual rules are "time-consuming and error-prone" (p. 9). fastText over BERT/GPT because failure cases are too few to train large models (p. 9). GNN over random walk because domain knowledge differs between systems (p. 10). Label cost answered by: incident systems give labels, 160/80 training cases are enough, chaos engineering makes more (p. 10).
- 6.2 Robustness (p. 10): three causes of missing modalities (collection, availability, retrieval). 62 D1 cases lack metrics; Table 6 compares with PDiagnose on these.
- 6.3 Deployment and validity (p. 10–11): retrain only when a new service group appears; can work with any two of three modalities (p. 10). Threats: small datasets, and some D1 failures "simpler than industrial failures" (p. 11). They still call broader use "very promising" (p. 11), which is not tested.

### 7. Related work

- Metric-based (Microscope, MS-Rank, AutoMAP depend on parameters; Graph-RCA, iSQUAD need many failure cases) (p. 11).
- Trace-based (TraceRCA, MEPFL, MicroHECL, MicroRank) look at global features, not instance-local ones (p. 11).
- Log-based (LogCluster, Cloud19, Onion, DeepLog, LogFlash) ignore topology (p. 11).
- Multimodal: CloudRCA (metric+log, PC algorithm + Bayesian network), PDiagnose (vote over three modalities), Groot (event graph, many predefined rules, "degrades its applicability") (p. 11). Table 7 summarises (p. 11).
- Note for us: Groot is criticised for needing hand-written rules. That is the same criticism a reviewer could aim at our blueprints.

### 8. Conclusion

- Restates method and says evaluation "confirm[s] the effectiveness and efficiency" (p. 11). No future work section.

### Back matter

- References (p. 11–13) and author bios (p. 13–14). Read; nothing method-related.

## Tables and figures explained

- **Table 1 (p. 3):** five GAIA failure types, one example symptom per modality, and counts. Metric-only symptoms for System stuck and Process crash; log+trace symptoms for the three service failures. So in D1, each type has its "home" modality. This also means a single-modality method chosen per type could do well; the table does not show a case that needs two modalities at once.
- **Fig. 2 (p. 4, seen):** Microsoft failure-type shares. Code and external dominate (about 75% together), hardware is smallest (about 6%). Only shows imbalance.
- **Fig. 8 (p. 8, seen as image):** Task 1. Avg@5 D1: MicroHECL 0.62, MicroRank 0.16, AutoMAP 0.30, MS-Rank 0.26, PDiagnose 0.49, DiagFusion 0.75. Avg@5 D2: 0.34, 0.11, 0.18, 0.33, 0.57, 0.76. A@5 for DiagFusion ≈ 0.90 (D1), 0.85 (D2). Meaning: against the strongest baseline the gain is +0.13 Avg@5 on D1 (vs MicroHECL) and +0.19 on D2 (vs PDiagnose). The "368%" headline is vs MicroRank (0.75/0.16 ≈ 4.7×). On D2 MicroRank is 0.11, which would give about 590%, not 368%; I could not reproduce the upper bound from the plotted values. A@1 for DiagFusion on D1 is only 0.419 (Table 4, p. 9): it puts the right instance first in fewer than half the cases.
- **Table 3 (p. 8):** Task 2 weighted F1. D1: DiagFusion 0.839, Cloud19 0.756, LogCluster 0.336, CloudRCA 0.357. D2: 0.800, 0.297, 0.605, 0.538. On D1 the gain over the log-only Cloud19 is only +0.083 F1 (11%), which is small given D1's types are separable from logs/metrics. Weighted F1 is dominated by the big classes (Login failure 527, System stuck 505), so rare-class performance, the stated motivation, is not shown.
- **Table 4 (p. 9):** ablation. D1: removing augmentation drops Avg@5 0.750 → 0.641 and F1 0.839 → 0.779. word2vec/GloVe drop Avg@5 to about 0.59. Decision tree and kNN heads crash Task 2 F1 to about 0.10 on D1 (0.104, 0.095), which looks like a broken setup rather than a fair baseline (a kNN on the same features should not be near zero when the classes are this imbalanced). kNN (C5) on D1 Task 1 is almost equal (Avg@5 0.744 vs 0.750, A@1 equal 0.419), so the GNN adds almost nothing for localization on D1. D2: no augmentation hurts a lot (Avg@5 0.790 → 0.471), GloVe (C3) is better on A@1 (0.671 vs 0.646); word2vec/GloVe are within 0.01 Avg@5. So "outperforms all variants" (p. 8) is not strictly true. With five repeats and no variance shown, many of these gaps may be noise, especially on D2 with 79 test cases (one case = 1.3 points).
- **Table 5 (p. 9):** seconds per case. DiagFusion online 10.95 (D1), 3.26 (D2); training per case 11.02 / 3.59. Log methods are under 0.1 s; PDiagnose 42.5 / 68.7 s; MicroHECL 66 s on D1. Meaning: DiagFusion is mid-range; cost is CPU-only, no GPU. Units not printed in the table; text implies seconds (p. 9).
- **Table 6 (p. 10):** 62 D1 cases without metrics. DiagFusion A@1 0.419 → 0.274, A@3 0.813 → 0.661; PDiagnose A@1 0.272 → 0, A@3 0.554 → 0.161. Caveat: the "Trace, Log, Metric" row seems to be the full test set result (same 0.419/0.813 as Table 4), while the second row is the 62-case subset, so the two rows compare different case sets. The drop may partly be because those 62 cases are harder, not only because metrics are missing.
- **Fig. 9 (p. 10, seen as image):** D1 Avg@5 rises from about 0.65 (dim 5) to about 0.75 (dim ≥ 30); D2 F1 swings between about 0.60 and 0.84 with dimension, so D2 is unstable. Augmented samples: D1 Avg@5 from about 0.64 (50) to about 0.77 (2000). GNN layers: D2 drops from about 0.75 to about 0.60 at 5 layers. Time window (2–20, unit not stated): nearly flat. The values are evaluated on the reported data (no validation set mentioned), so the chosen settings may be tuned on test.
- **Fig. 1, 3, 4, 5, 6, 7:** diagrams of data and pipeline; no result numbers. Seen as text; Fig. 3 seen as image (p. 4).

## Key findings to cite (with page numbers)

- DiagFusion Avg@5 0.75 (D1) and 0.76 (D2); best baselines 0.62 (MicroHECL, D1) and 0.57 (PDiagnose, D2) (Fig. 8, p. 8).
- Failure-type F1 0.839 (D1) and 0.800 (D2) (Table 3, p. 8).
- Trained on only 160 (D1) and 80 (D2) labelled cases (p. 2, Table 2 p. 7).
- Without data augmentation, D2 Avg@5 falls from 0.790 to 0.471 (Table 4, p. 9).
- Online diagnosis about 11 s per case on D1 and 3.3 s on D2, CPU only (Table 5, p. 9; p. 8).
- With metrics missing (62 D1 cases), A@1 drops to 0.274; PDiagnose drops to 0 (Table 6, p. 10).
- Imbalance in GAIA: three rare types total 67 cases, 12% of the largest type (p. 4).

## Quotable sentences

> "relying solely on single-modal data for diagnosing failures is not effective enough for two reasons" (p. 1)

> "we are among the first to learn a unified representation of the three modalities for the failure diagnosis of microservice systems" (p. 2)

> "manually setting up rules for failure diagnosis becomes time-consuming and error-prone" (p. 9)

> "Some failure cases of D1 are simpler than industrial failures and represent only a limited part of different types of failures." (p. 11)

> "The only situation in which DiagFusion needs to be retrained is when new service groups are created." (p. 10)

## Methodology weaknesses and things glossed over

- **Closed-set, supervised.** Failure types must be predefined and seen in training (p. 3). A new type cannot be diagnosed. The paper never tests an unseen failure type. This is the main gap our blueprints/selector can speak to.
- **Small and odd splits.** D1: 160 train vs 939 test; D2: 80 vs 79 (Table 2, p. 7). With ~16 to 32 training cases per class (and only some cases for rare classes like Process crash, 16 total), it is unclear how many rare-class cases are in training at all. Per-class results are never shown.
- **No validation set.** Hyperparameters (Fig. 9) appear to be picked on the evaluated data; the 100-dim choice is "best overall performance" (p. 9). Possible test-set tuning.
- **No variance.** Five repeats, means only (p. 8). Many ablation gaps are 0.01–0.05.
- **Instance ranking is a heuristic.** The learned part predicts a service group; the instance is picked by event count (p. 6). With 17–18 instances, top-5 covers a large share of all instances, so A@5 ≈ 0.9 is less impressive than it sounds. No random or "most-anomalous-instance" baseline is reported.
- **Weak or broken baselines.** MicroRank at 0.11–0.16 Avg@5 and C4/C5 at F1 ≈ 0.10 suggest poor setups. Baseline tuning is described only vaguely (p. 7–8).
- **Inconsistencies.** D2 has "14 instances" in text but 18 in Table 2 (p. 7). The 368% upper bound does not match the D2 MicroRank bar (p. 1, p. 8). Table 4 shows GloVe beating DiagFusion on D2 A@1, while the text says DiagFusion beats all variants (p. 8–9).
- **Augmentation leakage risk.** Not said whether augmentation and the first fastText (V0) use only training data (p. 6). Probably yes, but unstated.
- **Labels feed the embedding.** fastText is trained supervised on failure labels (p. 5), so the "unified representation" is a classifier output, not a general representation.
- **Robustness test compares different case sets** (Table 6, p. 10), see above.
- **Empirical study is anecdotal.** One symptom per type; no counts of how often each modality is abnormal (p. 3).
- **Alert trigger and time window assumed.** Diagnosis starts from a rule-based alert (p. 4); anomaly detection quality is assumed ("With accurate anomaly detection", p. 9). How the window is aligned to the failure is not described.
- **Performance faults are narrow.** D1 is mostly functional faults (login, file missing, access denied); D2 is coarse resource classes (CPU, memory, JVM, IO). No CPU throttling, scheduling, lock or I/O-latency mechanisms of the kind our kernel traces show.
- **Code link is an anonymous review link** (p. 2); long-term availability not guaranteed.

## Open questions the paper leaves

- How does it do on failure types not in training? — Yes, our selector + "no blueprint" setting and held-out problems could show this contrast directly.
- Which modality carries each failure type? No per-modality ablation is reported (only "metrics missing"). — Our StrataTrace modality ablation (including kernel) answers this.
- Per-class results for rare types, the paper's stated motivation. — We report per-problem results.
- Does the event-sequence idea work with kernel events (syscall latency, scheduler waits, cgroup throttling)? — We could test this by adding a kernel event extractor.
- Is A@k meaningful with 17 instances, against a trivial "most anomalies" ranking? — We can run that trivial baseline.
- Can it explain why (mechanism), not just name a type? — No, output is a label. Our blueprints give mechanism and evidence.

## How we can use it

- **Related-work sentence (draft):** "Learning-based multimodal methods such as DiagFusion (Zhang et al., 2023) turn metric, log and trace anomalies into events, embed them, and train a graph neural network on labelled past failures to output a root-cause service and a failure type from a fixed set. They need labelled cases of every failure type and return a label without a mechanism; our blueprints instead encode the diagnosis procedure and verify it against kernel-trace evidence."
- **Method to borrow:**
  - The event abstraction <timestamp, instance, signal, direction> is a clean way to put kernel signals next to metrics/logs/traces if we build a classic baseline.
  - Time-ordered split "to prevent data leakage" (p. 7) matches our frozen dev/test protocol; cite as common practice.
  - Its two-task output (where + what) maps to our verdict (which service + which problem).
- **Can it run on our data as a baseline? Inputs needed:**
  - Traces with caller/callee, response time, status code: we have OTel spans for Sock Shop and Train Ticket (yes).
  - Logs per instance: container logs (yes), parsed with Drain.
  - Metrics per instance: Prometheus/cAdvisor (yes).
  - Deployment data (which container on which host): derivable; our setups are single-VM, so co-deployment edges would connect everything, which weakens the graph.
  - Labels per run: root-cause service + failure type (we have problem labels and target service in `runs.csv`).
  - Enough training runs per type: we have about 1079 runs over 79 problems (≈ 13 per problem); with a dev/test split, few training cases per class. Workable but tight, similar to D2's 80 training cases.
  - Not applicable to the controlled small programs (no traces, no service graph) or the line-card industry case (kernel traces only).
  - Kernel traces are not an input. A fair "DiagFusion + kernel" variant would need our own kernel event extractor.
  - Code: anonymous link in paper (p. 2). A public GitHub repo by the Nankai AIOps lab likely exists but is not printed in the PDF (to verify).
- **Compare with our results:** It reports Avg@5 ≈ 0.75 and F1 ≈ 0.8 on closed-set types with 80–160 training cases. We should report A@1 (its A@1 is only 0.42 on D1) and results on held-out problems, where a closed-set classifier cannot answer.
- **Weakness or reviewer comment of ours it helps fix:** Expect "why no supervised multimodal baseline like DiagFusion?" Answer: run it on Sock Shop/Train Ticket with app modalities, and show the unseen-problem setting. Also expect the Groot-style criticism (p. 11) that hand-written rules "degrade applicability"; we need the selector, wrong-blueprint, and cost results to answer it. PLAN.md ids: to fill by main agent.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: direct. It is a core multimodal (metrics, logs, app traces) RCA method for microservices.
- Kernel tracing: none in the paper. Its "modalities" stop at the application/container level. Its D2 classes (CPU, memory, JVM, IO, p. 7) are exactly the kind of resource faults where kernel traces show the mechanism, so it gives a clear gap to point to.
- Agentic RCA: none. It is a pre-LLM supervised baseline. It argues large models (BERT/GPT) are unsuitable because failure data is scarce (p. 9); LLM agents with blueprints avoid training altogether, which is a point for our discussion.

## To verify

- Published venue, volume, pages, DOI (believed to be an IEEE journal; not printed in the arXiv PDF).
- Public GitHub repository for DiagFusion (only an anonymous.4open.science link is printed, p. 2).
- Whether augmentation uses training data only.
- Whether Table 6 row 1 is the full test set or the same 62 cases.
- Exact source of the 368% figure.

## Terms

- Multimodal data: monitoring data of several kinds (metrics, logs, traces) used together.
- Root cause instance localization: ranking running containers so the faulty one is near the top.
- Failure type determination: classifying a failure into one of a fixed list of types.
- Service group: the logical service (e.g. "Billing") that several running containers belong to.
- 3-sigma rule: flag a value as abnormal if it is more than three standard deviations from the mean.
- Drain: a log parser that splits log lines into a fixed template and variable parts.
- fastText: a small, fast neural text model; here it turns event sequences into vectors using failure labels.
- Event embedding: a vector of numbers that represents one anomaly event so similar events are close.
- Data augmentation: making extra training examples by slightly changing real ones (here, swapping one event for a similar one).
- Graph neural network (GNN): a model that learns over a graph by passing information between connected nodes.
- Topology adaptive graph convolution (TAGConv): a GNN layer that mixes information from neighbours up to K hops away.
- Dependency graph: a graph of which services call each other and which share a host.
- A@k (Top-k accuracy): share of cases where the true root cause is in the method's top k answers.
- Avg@5: mean of A@1 to A@5.
- Weighted F1: F1 averaged over classes, weighted by how many cases each class has.
- GAIA dataset: an open microservice failure dataset from CloudWise with metrics, logs and traces.
- Joint learning: training one model on two tasks at once with a summed loss.
- Chaos engineering: deliberately injecting failures into a system to test it and to collect failure data.
