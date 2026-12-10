# LEMMA-RCA: a large multi-modal, multi-domain dataset for root cause analysis

## Citation

- **APA:** Zheng, L., Chen, Z., Wang, D., Deng, C., Matsuoka, R., & Chen, H. (2026). LEMMA-RCA: A Large Multi-modal Multi-domain Dataset for Root Cause Analysis. In *Proceedings of the 35th ACM International Conference on Information and Knowledge Management (CIKM '26)*, November 7–11, 2026, Rome, Italy. ACM. https://doi.org/10.1145/3799682.3840176
- **In-text:** (Zheng et al., 2026). The arXiv version first appeared in 2024 (arXiv:2406.05375), which is why the file name says 2024.
- **PDF:** `research-docs/papers/claude-recommendations/2024_LEMMA-RCA-A-Large-Multi-modal-Multi-domain-Dataset-for-Root-Cause-Anal.pdf`
- **Version:** arXiv preprint v4 (arXiv:2406.05375v4 [cs.AI], 25 Aug 2026, p. 1), laid out in the CIKM '26 template with the ACM DOI. It looks like the camera-ready text, but it is the arXiv copy. Proceedings page numbers are not printed; the 14 page numbers here are PDF pages.
- **Cite key:** zheng2026lemmarca

```bibtex
@inproceedings{zheng2026lemmarca,
  author    = {Zheng, Lecheng and Chen, Zhengzhang and Wang, Dongjie and Deng, Chengyuan and Matsuoka, Reon and Chen, Haifeng},
  title     = {LEMMA-RCA: A Large Multi-modal Multi-domain Dataset for Root Cause Analysis},
  booktitle = {Proceedings of the 35th ACM International Conference on Information and Knowledge Management (CIKM '26)},
  year      = {2026},
  pages     = {},
  doi       = {10.1145/3799682.3840176}
}
```

## Why it matters for our paper (2–4 lines)

It is the most-cited "large, public, multi-modal" RCA dataset. A reviewer will ask how StrataTrace compares with it. LEMMA-RCA has metrics and logs only, around 10 IT fault cases (one long run per fault), and no kernel traces. We have 1079 labelled runs, 79 problems, repeated runs per problem, and four modalities including LTTng kernel traces. Use it in related work (datasets) and in the dataset comparison table.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Dataset / benchmark paper |
| Data source | 2 microservice platforms built by the authors (Product Review on OpenShift, Cloud Computing on AWS EKS) + 2 public water-plant testbeds (SWaT, WADI from iTrust) (p. 2, p. 7-8) |
| Scope (country, system, domain) | IT (microservices) and OT (water treatment / distribution) |
| Period | Each IT fault run ≥ 49 hours (p. 2); SWaT 11 days; WADI 16 days (p. 2) |
| Sample size (N, unit) | Product Review: 4 fault cases; Cloud Computing: 6 fault types (the result tables look like 4 cases); SWaT 16 faults; WADI 15 faults in text, 9 in Table 2 (p. 2-3) |
| Main method | Collect metrics (Prometheus / CloudWatch, 1 s) and logs (Elasticsearch / CloudWatch Logs); turn logs into 3 time series; run 6 public RCA baselines offline and online |
| Evaluation (metric, baseline) | PR@1/5/10, MRR, MAP@3/5/10; baselines PC, RCD, ε-Diagnosis, CIRCA, BARO, Nezha, default hyperparameters (p. 3-4, p. 14) |
| Main finding (one line, with number) | Baselines are weak; best IT result is BARO multi-modal on Product Review, PR@1 = 0.75, i.e. 3 of 4 faults (p. 4) |

## Section-by-section notes

### Abstract
- Claims RCA research lacks large open datasets. LEMMA-RCA covers IT and OT systems, "hundreds of system entities", "various real-world fault scenarios" (p. 1).
- Six baselines, offline and online, single and multi-modal (p. 1).
- Public at lemmarca.info and Zenodo DOI 10.5281/zenodo.20516735 (p. 1).

### 1. Introduction
- Motivation: public RCA data is scarce because of confidentiality; existing sets use "manually injected faults" and one domain (p. 1).
- Claims logs "with millions of event records" and metrics "with over 100,000 timestamps" (p. 1).
- Labels: timestamp of the fault and the root-cause entity (p. 1).
- Table 1 positions related datasets. It says the Sock-Shop dataset of RCD [14] has 13 microservices, synthetic faults, is not public and single-modal (p. 1). This matters for us: our Sock Shop data is public, has four modalities, and many fault types.
- Note the contradiction: the intro criticises "manually injected faults", but Appendix J says their own faults were "controlled fault scenarios to mimic realistic fault patterns" (p. 12). So their faults are also injected. "Real" here means "realistic fault type on a real deployment", not "production incidents".

### 2. Preliminaries and Related Work
- Defines KPI (e.g. latency) and entity metrics (CPU, memory, disk IO per pod/node) (p. 2).
- RCA task: given metrics and logs, rank the top-K entities most related to the KPI (p. 2). So the label is an entity (pod), not a mechanism. This is a much coarser target than our blueprints, which name a root cause and mechanism.
- Splits methods into single-modal offline, multi-modal offline (Nezha, PDiagnose, MULAN, MM-DAG), and online (p. 2).
- Mentions LLM-based RCA only briefly as "learning causal relations" (p. 2). No LLM is evaluated.

### 3. LEMMA-RCA Data
- **3.1 Collection (p. 2).**
  - Product Review: 6 OpenShift nodes, 216 pods; faults: out-of-memory, high CPU, external-storage-full, DDoS; each ≥ 49 hours. Prometheus at 1 s; logs via Elasticsearch; JMeter latency is the KPI.
  - Cloud Computing: 6 fault types (e.g. cryptojacking, GitOps mistakes, configuration change); CloudWatch metrics and logs (general, API debug, MySQL); KPIs are latency, error rate, utilisation.
  - SWaT: 11 days, 51 sensors, 16 faults. WADI: 16 days, 123 sensors/actuators, 15 faults. These are existing public datasets of cyber attacks on testbeds, re-packaged.
- **3.2 Preprocessing (p. 2-3).**
  - Non-stationary pods are dropped. They do not say how many, or which test.
  - Logs become 3 time series per entity: Drain template counts (10-minute windows, 30 s step), counts of templates with keywords like "error", and the first PCA component of TF-IDF. So the released log "modality" is heavily reduced to 3 numbers per time step.
  - SWaT/WADI: the discrete attack label is turned into a continuous KPI by running an anomaly detector (SVDD, Isolation Forest) and using its score (p. 3). The KPI is thus a model output, not a measured signal.
- **3.3 Fault scenarios:** "10 distinct real-world fault types" across the two IT systems; details deferred to Appendix B.3 (p. 3).

### 4. Experiments
- **4.1 Setup (p. 3-4).** Metrics PR@K, MAP@K, MRR. Six baselines chosen because code is public. For single-modal runs they score each metric separately and average ranks. Default hyperparameters for all (p. 4).
- **4.2 Offline results (p. 4).** PC and ε-Diagnosis are worst. CIRCA is usually best on single modality. Multi-modal input helps: BARO PR@1 goes from 0.25 (metric) and 0 (log) to 0.75 (both) on Product Review.
- Water datasets: CIRCA is best overall; faults are short and close together so methods miss them (p. 4).
- **4.3 Online results (p. 4).** Only RCD, ε-Diagnosis and BARO; CIRCA, PC and Nezha take more than 24 hours per case and are dropped (p. 4). All three drop compared with offline. Online = sliding window of 400 s snapshots (Appendix C).

### 5. Conclusion
- Calls LEMMA-RCA "the first large-scale, open-source dataset featuring real system faults across multiple application domains and data modalities" (p. 5).

### Appendix A. Discussions
- Future work: more domains (security, healthcare), online and multi-modal RCA, LLM-based RCA that uses "domain knowledge" (p. 7).
- Limitation stated only in general terms: fault scenarios "may not fully capture the diversity of real-world conditions" (p. 7).

### Appendix B. More details of the data
- B.1: Product Review pods include ProductPage, MongoDB, review, rating, payment, Catalogue, shipping (p. 7). The figures show the Istio Bookinfo services (productpage, details, reviews v1-v3, ratings v1-v2, mongodb) (p. 13-14). The paper never names Bookinfo. The four faults were on "four different dates" (p. 7).
- Node metrics: 11 types; pod metrics: 6 types (p. 8).
- Cloud Computing: CloudWatch metrics on EC2, 1 s granularity; three log types (p. 8).
- SWaT: 7 normal days then 4 attack days; WADI: 14 normal days then 2 attack days (p. 8).
- B.2: some entities' logs were "limited and insufficient" and were excluded (p. 8).
- B.3 lists 9 scenarios (p. 9-10): cryptojacking, external storage failure, silent pod degradation, noisy neighbour, node resource contention stress test, DDoS, malware attack, bug infection, configuration fault (OOM kill). Plus out-of-memory and high CPU from 3.1. The mapping from these to "10 types" and to the two platforms is not given clearly.
  - Several are CPU-load injections: silent pod degradation = "manually increased the CPU load" on one pod; bug infection = "a script induced increased CPU utilization on one core"; stress test = `openssl speed` on a neighbour (p. 9-10). These are close to our CPU-hog and noisy-neighbour families.
  - Some scenarios mention Jaeger traces ("Jaeger logs") as a data source (p. 9-10), but traces are not part of the released modalities or the benchmark.

### Appendix C. Online setting
- Historical data + streaming part starting 1-2 hours before the fault; 400 s snapshots; window slides; stop when the answer is the same three times in a row, or at the end (p. 10-11).

### Appendix D. SWaT/WADI segmentation
- Keep only attacks on a single sensor; make each case 2 hours by gluing normal data before and after; when attacks are close they "assume the stability" of data around them (p. 11). This edits the original time line.

### Appendix E. More results
- Tables 7 and 8: Cloud Computing offline and online (p. 11).

### Appendix F. License
- CC BY-ND 4.0 (p. 12). "No derivatives" can restrict publishing modified or re-processed versions.

### Appendix G. Reproducibility
- Ubuntu 18, Xeon Silver 4110, one 11 GB GPU, Python 3.8.12, PyTorch 1.7.1 (p. 12). No run times, no seeds, no repeats.

### Appendix H. Baselines
- Short descriptions of PC-based (AutoMAP), CIRCA, ε-Diagnosis, RCD, BARO, Nezha (p. 12).

### Appendix I. Figures for clarity
- Large versions of the architecture and fault figures (p. 12-14).

### Appendix J. Labelling
- Labels come from the injected fault ("faults were systematically induced"); validated by checking metrics/logs against expected effects; "Multiple experts reviewed" (p. 12, p. 14). No inter-rater numbers, no count of experts.

### Appendix K. Parameters
- PC alpha 0.05 fisherz; RCD chisq k=10; ε-Diagnosis and CIRCA test_size 0.6; BARO r=50, k=3; Nezha service level (p. 14).

### Appendix L. Representativeness
- Argues representativeness from: realistic faults, 10 fault types, results trend like PetShop, industry tools (p. 14). No quantitative measure.

## Tables and figures explained

All figures and tables were viewed as page images. Figure 5's axis labels are too small to read; I only describe its shape.

- **Table 1 (p. 2):** feature check marks only. LEMMA-RCA is the only row with all ticks. It does not compare numbers (runs, hours, fault types). It has no column for traces or kernel data, so the comparison is shaped to their strengths.
- **Figure 1 (p. 2):** diagram of single-modal offline vs multi-modal online workflow. No results.
- **Figure 2 (p. 3):** KPI plots for 8 faults. The IT KPIs show clear level shifts or spikes (e.g. one Product Review KPI drops from ~1.0 to a noisy 0.2-0.8 band around timestamp 125,000). SWaT/WADI KPIs are step functions, because they are anomaly-detector scores made from the discrete labels. So the OT "KPI" almost encodes the label.
- **Table 2 (p. 3):** sizes. Product Review 765 GB, 4 fault types, 216 entities, 131,329 timestamps per fault (about 36 hours at 1 s), 153 million max log events per fault. Cloud Computing 540 GB, 6 fault types, 167.71 entities, 109,351 timestamps, 63.8 million log events. SWaT 4.47 GB, WADI 5.67 GB. Meaning: big in bytes and hours, but tiny in number of labelled cases. Odd entries: SWaT/WADI list "7 (node) + 7 (pod)" metrics, which make no sense for water sensors; WADI says 9 fault types here but 15 faults in the text.
- **Table 3 (p. 4), Product Review offline:** every value is a multiple of 0.25. So there are 4 cases, and one case = 25 points. BARO metric 0.25 → multi-modal 0.75 PR@1 means 1 case → 3 cases. CIRCA multi-modal PR@10 = 1.0 means the root cause is in the top 10 for all 4 cases, out of about 216 entities. Nezha, the only native multi-modal method, gets PR@1 = 0.
- **Table 4 (p. 4), SWaT:** steps of 1/16 (0.125 = 2 of 16, 0.188 = 3 of 16). Best PR@1 is CIRCA at 3 of 16 faults. PR@10 is 0.58-0.69, but with only 51 sensors, top-10 is about 20% of all candidates. Random top-10 would hit about 0.20, so PR@10 ~0.6 is better than chance but not strong.
- **Table 5 (p. 4), WADI:** steps of 1/14 (0.071, 0.143, 0.714 = 10/14), so 14 cases, not 15 or 9. CIRCA best: PR@1 = 2 of 14, PR@10 = 10 of 14 over 123 sensors. ε-Diagnosis is near zero.
- **Table 6 (p. 4), Product Review online:** BARO keeps 0.25 PR@1 (1 case); multi-modal BARO drops from 0.75 offline to 0.25. Log-only is almost all zeros. The online multi-modal row is almost identical to metric-only, so logs add nothing online.
- **Figures 3, 6 (p. 7, p. 13):** Product Review architecture (Bookinfo pods across 6 nodes, external storage marked as root cause). The legend in Figure 6 says "Root Cause (High CPU Utilization)" but the red box is on External Storage, a labelling slip. Figure 3(b) shows an Elasticsearch log JSON for a pod "django-search" in namespace "ticket-product", dated 27/Oct/2020. That is not a Bookinfo pod, so the log example may come from a different system.
- **Figure 4, 7, 8 (p. 9, p. 13-14):** diagrams of cryptojacking on EKS (Tokyo region, Fargate) and the disk-full on external NFS propagating mongodb-v1 → ratings-v2 → reviews v1/v2. No results.
- **Figure 5 (p. 10):** six metrics of the mongodb-v1 root-cause pod all drop sharply at the same moment, and the log event plot shows new event IDs appearing at the midpoint. Meaning: for this fault the root-cause entity is very visible in both modalities. This is an easy case.
- **Table 7 (p. 11), Cloud Computing offline:** all PR@1 are 0. Best is CIRCA multi-modal PR@10 = 0.5. Values again move in 0.25 steps, so it seems only 4 cases were scored, though the text says 6 fault types. Meaning: no method finds the root cause first in any Cloud Computing case.
- **Table 8 (p. 11), Cloud Computing online:** PR@1 = 0 everywhere; metric-only and multi-modal rows are the same, so logs again add nothing.

## Key findings to cite (with page numbers)

- Product Review: 6 OpenShift nodes, 216 pods, 4 faults, each ≥ 49 hours, Prometheus at 1 s (p. 2).
- Sizes: Product Review 765 GB, Cloud Computing 540 GB, SWaT 4.47 GB, WADI 5.67 GB (p. 3).
- Modalities: metrics and logs only; logs reduced to 3 time series per entity (p. 2-3).
- BARO PR@1 on Product Review: 0.25 metric, 0 log, 0.75 both (p. 4).
- Cloud Computing: PR@1 = 0 for every method and setting (p. 11).
- CIRCA, PC and Nezha exceed 24 hours per case in the online setting (p. 4).
- Online adaptation drops all three methods compared with offline (p. 4).
- License CC BY-ND 4.0 (p. 12).

## Quotable sentences

> "Available datasets typically contain manually injected faults and cover only a single domain, limiting their utility for real-world scenarios" (p. 1)

> "For each system fault, we designed controlled fault scenarios to mimic realistic fault patterns" (p. 12)

> "Multi-modal input—combining both metric and log data—significantly enhances the performance of RCA methods compared to using either modality alone." (p. 4)

> "Because the runtime of CIRCA, PC, and Nezha exceed 24 hours per case, they are excluded from the online evaluation." (p. 4)

## Methodology weaknesses and things glossed over

- **Very few labelled cases.** About 4 per IT sub-dataset. One case moves any score by 25 points. The claim that multi-modal "significantly" helps rests on 2 extra cases, with no statistical test.
- **"Real faults" is overstated.** Appendix J says the faults were designed and induced (p. 12). Several are scripted CPU load. The difference from "manually injected" datasets they criticise (p. 1) is not explained.
- **No repeats.** One run per fault type, on "four different dates" (p. 7). Day effects, workload drift and the fault cannot be separated. No variance can be reported.
- **Counting inconsistencies.** WADI: 15 faults (text) vs 9 fault types (Table 2) vs 14 cases (scores). Cloud Computing: 6 fault types vs 0.25-step scores. "10 fault types" vs 9 listed scenarios plus 2 more. SWaT/WADI listed with "node" and "pod" metrics.
- **Heavy, lossy log preprocessing.** Raw logs become 3 numbers per window. The "log modality" result is really a result for this feature recipe. Dropping non-stationary pods and entities with few logs is done without counts, which may remove hard cases or even root causes.
- **OT KPI is derived from the label.** An anomaly detector trained on the data produces the KPI (p. 3). This leaks label structure into the input.
- **SWaT/WADI cases are spliced.** Normal data is glued around each attack, assuming stability (p. 11). This creates artificial time series.
- **Baselines with defaults only.** No tuning, no simple baselines (random, "most anomalous metric"). Without a random baseline the numbers are hard to read.
- **Traces mentioned but not released.** Jaeger is used during collection (p. 9-10) but not in the benchmark. No kernel or OS-level data at all.
- **Ground truth is an entity, not a mechanism.** The task asks "which pod", not "why". Many faults (CPU hog, noisy neighbour) have the same symptom pattern.
- **Figure errors.** Figure 6 legend vs marked node; Figure 3(b) log from an unrelated-looking pod. Suggests weak quality control.
- **Restrictive license.** CC BY-ND forbids sharing derivatives, which limits re-labelled or enriched versions.

## Open questions the paper leaves

- Do the multi-modal gains hold with many runs per fault type? Our repeated runs per problem could test this kind of claim for our modalities.
- Which faults need which modality? They do not break results down per fault. Our pre-registered fault→modality predictions (fault_catalog.md) are exactly this question.
- Can an LLM agent with domain knowledge do better? They list it as future work (p. 7). Our blueprint agent answers this for kernel traces.
- How much does OS-level evidence help for CPU-contention faults (noisy neighbour, stress test, bug infection)? Their metrics only show pod CPU. Kernel scheduling events could show who steals the CPU. Our data can answer this.
- Is the log feature recipe the bottleneck for log-only RCA? Not tested.

## How we can use it

- **Related-work sentence (draft):** "LEMMA-RCA (Zheng et al., 2026) releases metrics and logs from two microservice platforms and two water-plant testbeds, with one long run per fault type and about four labelled cases per microservice system. It has no distributed or kernel traces. StrataTrace instead provides 1079 labelled runs over 79 problems on Sock Shop, Train Ticket and controlled programs, with repeated runs per problem and LTTng kernel traces next to metrics, logs and spans."
- **Method to borrow:** the PR@K / MRR / MAP@K definitions (p. 3) if we ever rank entities; their online sliding-window protocol (400 s snapshots, stop after three equal answers, p. 10-11) as a simple way to report "time to stable answer". Their fault list (cryptojacking, noisy neighbour, disk full, config OOM) is a good check for our coverage.
- **Compare with our results:**

  | Item | LEMMA-RCA | StrataTrace (ours) |
  | --- | --- | --- |
  | Systems | Product Review (Bookinfo-like, OpenShift), Cloud Computing (AWS EKS), SWaT, WADI | Sock Shop, Train Ticket, small controlled programs |
  | Modalities | metrics, logs (Jaeger used but not released) | metrics, logs, distributed traces, LTTng kernel traces |
  | Fault types | ~10 IT + 16/15 OT attacks | 79 problems |
  | Labelled units | ~4 + ~4-6 IT cases, 16 + 14 OT cases | 1079 runs |
  | Repeats per fault | 1 | several runs per problem |
  | Size | 765 GB + 540 GB + ~10 GB | see dataset/DATASET-v2-INVENTORY.md (to fill in) |
  | Label | root-cause entity + timestamp | problem, root cause and mechanism (blueprint) |
  | Evaluated methods | 6 classical statistical/causal baselines | LLM agent with blueprints, selector, tools-only sweep |
  | License | CC BY-ND 4.0 | to decide |

- **Weakness or reviewer comment of ours it helps fix:** answers "how is your dataset different from LEMMA-RCA?" (no IDs found in PLAN.md for this round; to map). Also a threat a reviewer could raise against us: like them, our faults are injected. We should state this openly and not call them "real faults". Their small-N problem is a contrast we can point to, since we have repeats. A reviewer could also ask us to run their baselines (BARO, CIRCA, RCD) on our metrics as a non-LLM comparison.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: direct link. It is a metrics+logs RCA dataset on microservices, the same task family as ours.
- Kernel tracing: no kernel or OS-level data. Several of its faults (noisy neighbour, CPU stress on a co-located pod, single-core bug load, OOM kill) are the kind of problems kernel traces (sched_switch, run-queue wait, OOM events) explain at the mechanism level, while their pod metrics only show the symptom. This is the gap our kernel modality fills.
- Agentic RCA: none evaluated. LLM-based RCA with domain knowledge is listed only as future work (p. 7). No SOPs, runbooks or expert procedures are encoded. Expert knowledge appears only as "golden-signal" keywords in log features (p. 8).

## To verify

- Proceedings page numbers for CIKM '26 (not printed in the arXiv copy).
- The exact number of cases per sub-dataset that were scored (scores suggest 4 for both IT sets and 14 for WADI).
- Whether the Zenodo/website release includes raw logs and Jaeger traces or only preprocessed features.
- Our own total size in GB for the comparison table (from dataset/DATASET-v2-INVENTORY.md and runs.csv).

## Terms

- KPI (key performance indicator): one time series, like request latency, used as the sign that the system is healthy or not.
- Entity metrics: per-pod or per-node time series such as CPU, memory and disk usage.
- PR@K (precision at K): share of faults where the true root cause is among the top K ranked candidates.
- MRR (mean reciprocal rank): average of 1 divided by the rank of the first correct root cause; 1.0 means always ranked first.
- MAP@K (mean average precision at K): average of PR@1 to PR@K, rewarding correct answers near the top.
- Offline RCA: analysis after the incident, using all recorded data.
- Online RCA: analysis on a data stream while it arrives, updating the answer as new windows come in.
- Drain: a log parser that groups log lines into templates by masking variable parts.
- TF-IDF: a way to weight words in text by how often they appear in one window versus all windows.
- PCA (principal component analysis): a method that compresses many features into a few combined ones.
- Stationarity: a time series whose statistics (mean, variance) do not change over time.
- PC algorithm: a causal discovery method that builds a graph using conditional independence tests.
- CIRCA, RCD, ε-Diagnosis, BARO, Nezha: published RCA methods based on causal graphs, statistical tests, change-point detection or event graphs.
- SWaT / WADI: public water treatment and water distribution testbed datasets with recorded cyber attacks.
- OT (operational technology): industrial control systems, as opposed to IT systems.
- Cryptojacking: hidden crypto-mining software that steals compute resources.
- Noisy neighbour: another workload on the same machine that slows a service by taking shared resources.
- CC BY-ND: a Creative Commons license that allows sharing with credit but forbids sharing modified versions.
