# Nezha: interpretable fine-grained RCA on metrics, logs and traces

## Citation

- **APA:** Yu, G., Chen, P., Li, Y., Chen, H., Li, X., & Zheng, Z. (2023). Nezha: Interpretable fine-grained root causes analysis for microservices on multi-modal observability data. In *Proceedings of the 31st ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE '23)* (pp. 553–565). ACM. https://doi.org/10.1145/3611643.3616249
- **In-text:** (Yu et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/3611643.3616249.pdf`
- **Version:** Published (ACM camera-ready, 13 pages). Page numbers below are the printed proceedings pages 553–565. PDF page 1 = p. 553, PDF page 13 = p. 565.
- **Cite key:** yu2023nezha

```bibtex
@inproceedings{yu2023nezha,
  author    = {Guangba Yu and Pengfei Chen and Yufeng Li and Hongyang Chen and Xiaoyun Li and Zibin Zheng},
  title     = {Nezha: Interpretable Fine-Grained Root Causes Analysis for Microservices on Multi-modal Observability Data},
  booktitle = {Proceedings of the 31st ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE '23)},
  year      = {2023},
  pages     = {553--565},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3611643.3616249}
}
```

First author confirmed: Guangba Yu (Sun Yat-sen University). Corresponding author: Pengfei Chen (p. 553).

## Why it matters for our paper (2–4 lines)

Nezha is the best-known classic (non-LLM, unsupervised, statistical) multi-modal RCA method, and it uses Train Ticket, one of our two apps. It is the natural "classic baseline" and the reference for "fine-grained root cause" claims in our related work. It uses metrics, logs and app traces only. No kernel data at all. Its "resource type" output (CPU, memory, network alert) is exactly the coarse level our kernel-trace blueprints go below.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (unsupervised statistical RCA) + tool + small dataset |
| Data source | Own testbed: OnlineBoutique (OB) and TrainTicket (TT) on Kubernetes, 12 VMs (p. 560) |
| Scope (country, system, domain) | Microservice apps, lab testbed, China (Sun Yat-sen University) |
| Period | Not stated. Tool references "accessed Jan. 6, 2023" (p. 564) |
| Sample size (N, unit) | 101 injected faults: OB 56 (42 resource, 14 code), TT 45 (20 resource, 25 code) (p. 560) |
| Main method | Turn metrics (as alerts), logs (as Drain templates) and spans (start/end events) into one event graph per request; mine 1-hop patterns; compare pattern support in fault-free vs faulty window; rank (pp. 556–560) |
| Evaluation (metric, baseline) | Top-k accuracy at service level (AS@k) and inner-service level (AIS@k); 7 unsupervised baselines: MicroScope, MicroRCA, SBLD, LogFaultFlagger, MicroRank, TraceAnomaly, PDiagnose; 3 ablations (p. 560–562) |
| Main finding (one line, with number) | Average top-1 accuracy 89.77% (OB 92.86, TT 86.67), vs best baseline average AS@1 of about 28% (p. 553, p. 561) |

## Section-by-section notes

### Abstract (p. 553)
- Problem: RCA in microservices. Single-modal methods give coarse, hard-to-explain root causes.
- Nezha turns metrics, traces and logs into one "event" form, builds event graphs, mines patterns.
- Core idea: compare patterns in the fault-free phase with patterns in the faulty phase.
- Output level: "code region and resource type", not just the service.
- Headline: top-1 accuracy 89.77% on average, on two apps. Two ablation studies.

### 1. Introduction (pp. 553–554)
- Three limits of prior RCA (p. 553–554): (1) only one modality; (2) root cause only at service level; (3) weak interpretability. Example: PDiagnose turns logs and traces into time series and so loses request context (p. 554).
- Pipeline in words: Anomaly Detector triggers on front-end requests, Data Integrator builds events, Pattern Miner, Expected Pattern Ranker (patterns that were common before and are rare now), Actual Pattern Ranker (new patterns that appear now), Pattern Aggregator pairs them (p. 554).
- Claims: AS@1 beats baselines by 61.45 to 74.63 points; AIS@1 by 67.47 to 74.85 points (p. 554). These are percentage points over the averaged OB/TT score (I re-checked: 89.77 minus MicroRank's average 28.3 gives 61.45).
- Contributions include open-sourcing "augmented" OB and TT with better observability (trace IDs in logs) (p. 554).

### 2. Background and motivation (pp. 554–556)
- 2.1 Background (p. 554–555): metrics split into system-level (CPU, memory) and application-level (latency, success ratio). Application metrics are symptoms, so used only for detection. System metrics are used for RCA. Logs = template + parameters. Traces = spans with IDs. They say traces are "coarse-grained service operation-level information" (p. 555).
- Motivation 1 (p. 555, Fig. 2): logs from concurrent requests interleave. Put trace ID into each log line, then logs can be grouped per request.
- Motivation 2 (p. 555, Fig. 3): in OB, CPU contention and network jam show only in metrics. Error return shows only in logs and traces. So all three are needed.
- Motivation 3 (p. 555–556, Table 1): most methods use one modality. Merging results of separate single-modal tools by hand is costly.
- Motivation 4 (p. 556): supervised multi-modal methods (Dejavu, CloudRCA) need labels. Nezha is unsupervised.
- 2.3 Problem formulation (p. 556): data in a sliding window (1 minute). Input: fault-free data (construction phase C) and faulty data (production phase P). Output: ranked list of (expected pattern, actual pattern, score) pairs.

### 3. Overview (p. 556, Fig. 4)
- Construction phase: fault-free data of "all request types" in a window, mined offline and stored.
- They call getting a short fault-free window "trivial" because faults are rare in production (p. 556). Window size = metric interval, 1 minute.

### 4. Detailed design (pp. 556–560)
- 4.1 Anomaly Detector (p. 556–557): k-sigma rule (k = 3) on front-end success ratio and P90 latency, mean and std from the construction phase. One-minute interval. Note: they define P90 as "the average latency for the slowest 10% of requests" (p. 557), which is not the usual P90 definition (that would be the 90th percentile value).
- 4.2.1 Events (p. 557–558):
  - Metrics become alert events (k-sigma or static threshold). Only system-level metrics. Alerts that also fire in the fault-free phase are dropped.
  - Logs: Drain parses templates; the template is the event, with trace ID, span ID and timestamp.
  - Traces: each sync span gives two events (name_start, name_end); async span gives one event (name_asyn).
- 4.2.2 Event graph (p. 558): per request: (1) order log and trace events inside each span by timestamp; (2) insert the service's metric alerts after the first event of the group ("without loss of generality"); (3) attach child groups. Same instance: by timestamp. Cross-service RPC: by parent span ID, to avoid clock drift. Graphs, not sequences, because async calls change order.
- 4.3 Pattern Miner (p. 558, Table 2): a pattern is a subgraph of directly connected events. Support = total count over all graphs. Patterns with support below s_min = 5 are dropped.
- 4.4 Pattern Ranker (p. 559): Score_E(p) = s_C / (s_P + s_C). Score_A(p) = s_P / (s_C + s_P). Threshold Score_min removes patterns that did not change.
- 4.5 Pattern Aggregator (p. 559–560, Fig. 8): join chains e_i→e_j and e_j→e_k when the first score is at least the second; keep only root patterns. Pair each expected pattern with the actual pattern that shares its prefix. Ties broken by deeper depth first, because shallow patterns are more likely propagation (p. 560). A demo UI shows code lines (e.g. adservice.java:130 → :140 expected, → :151 actual) or the metric alert (p. 559, Fig. 9).

### 5. Experimental evaluation (pp. 560–562)
- RQs: RQ1 service level, RQ2 inner-service level, RQ3 contribution of each modality (p. 560).
- 5.1 Setup (p. 560):
  - OB and TT on Kubernetes, 12 VMs, 8 cores 2.1 GHz, 16 GB, Ubuntu 18.04.
  - They added the OpenTelemetry SDK to every service for full traces, and put trace/span IDs into logs (one line of logging config in Java; 2 lines plus each log statement in other languages, Fig. 10).
  - Collection: OTel Collector → Grafana Tempo (traces); Promtail → Loki (logs); cAdvisor (system metrics), Istio (app metrics), node exporter → Prometheus.
  - Faults: CPU contention and network jam (resource); error return and exception (code), injected at runtime with Byteman (Java), failpoint (Go), hypno (Python). Each fault lasts 3 minutes. One fault in one service at a time, chosen at random.
  - Counts: OB 56 faults (42 resource, 14 code); TT 45 faults (20 resource, 25 code).
  - Metrics: AS@k (root cause service in top k), AIS@k (code region or resource type in top k).
  - Nezha in Python 3.6. Score_min = 0.67 by default.
- 5.2 Baselines (p. 560–561): six single-modal plus PDiagnose (multi-modal). Supervised methods excluded because they need labels.
- 5.3.1 RQ1 (p. 561, Table 3): Nezha AS@1 92.86 (OB), 86.67 (TT). Best baselines: MicroRank and PDiagnose 41.07 on OB; MicroRCA 20.00 on TT. Metric methods miss code faults. Log methods miss resource faults. Trace methods (latency based) miss error/exception faults. PDiagnose drops on TT (82.14 → 22.22 AS@5) because voting does not work with 41 services.
- 5.3.2 RQ2 (p. 561–562, Table 4): only SBLD, LogFaultFlagger, PDiagnose can give inner-service answers. A baseline counts as correct if its output error log lies inside the root-cause code region. Nezha AIS@1 92.86 / 86.67.
- 5.3.3 RQ3 ablation (p. 562): w/o metrics+logs (traces only) is worst (OB 14.28, TT 6.67 AS@1). w/o logs is 2nd best on OB (more resource faults); w/o metrics is 2nd best on TT (more code faults). They argue traces still matter because they link everything.
- 5.3.4 Efficiency (p. 562, Fig. 11): time grows about linearly with events per minute. At 50,000 events: 16 s (OB), 30 s (TT). Fault-free pattern mining time is not counted.
- 5.3.5 Sensitivity (p. 562, Fig. 12): Score_min = 0.67 gives the best accuracy on both datasets. They say it is less sensitive above 0.6, and "the best configuration of Score_min highly depends on the characteristics of datasets" (p. 562).

### 6. Discussion (pp. 562–563)
- 6.1 Limits (p. 562): needs the anomaly detector to fire first. Cannot find "byzantine" faults (wrong result, no pattern change). Non-change faults still produce a suspicion list (more false alarms); they say SREs accept this. There is an odd sentence "if a non-change fault is not filtered by me" (p. 562), likely an editing slip.
- 6.2 Threats (p. 562–563): (internal) fault-free data must be clean and cover all request types with a similar request count; Score_min choice. (external) needs trace IDs in logs; only two lab systems. They argue >600 events per request and parallel/async calls make it close to industry, and that the faults come from real industrial faults.

### 7. Related work (p. 563)
- Metric RCA: CauseInfer, MicroScope (PC algorithm), MicroRCA (PageRank), MicroDiag (Granger), GROOT (event causality graph). Critique: metrics give "a superficial analysis".
- Log RCA: SBLD (spectrum), Facebook fast dimensional analysis, LogCluster. Critique: no request context; miss faults where logs do not change.
- Trace RCA: GMTA (eBay), T-Rank, MicroRank, TraceRank. Critique: granularity is operation level; no resource view.

### 8. Conclusion and 9. Data availability (p. 563)
- Code and data: Zenodo (doi 10.5281/zenodo.8276375, ref [69], p. 565) and GitHub https://github.com/IntelligentDDS/Nezha (p. 563). Augmented apps: github.com/IntelligentDDS/Augmented-OnlineBoutique and Augmented-TrainTicket (p. 564).

### References (pp. 564–565)
- Read through. Ref [51] (Pan et al., ISSTA 2021, "diagnosis of microservice kernel failure from user space") is the only reference with "kernel" in the title. Ref [9] (Doray and Dagenais, TPDS 2017) compares multi-level execution traces; it is the closest kernel-tracing work they cite, but they only list it in the intro (p. 553), with no discussion.

## Tables and figures explained

All figures and tables below were viewed as page images (pages 555, 557, 558, 559, 561, 562).

- **Fig. 2 (p. 555):** three panels. Logs of two services without trace IDs cannot be matched to the failed request. After adding trace IDs, the red failed request can be followed from Front to Product. It is an illustration, not a result.
- **Fig. 3 (p. 555):** timeline of three faults on OB product service. CPU contention and network jam show only metric anomaly marks. Error return shows log and trace marks only. This is the core motivation. It is one example, no counts.
- **Table 1 (p. 556):** which modalities nine prior methods use and their output level. Only PDiagnose and Nezha use all three. Nobody uses kernel data.
- **Fig. 4 (p. 557):** pipeline diagram. Fig. 5: span → start/end events. Fig. 6: an event graph in OB where Mem_Alert and CPU_Alert are put inside the Cart group.
- **Fig. 7 + Table 2 (p. 558):** toy example. e2→e3 seen 3 times before and 1 time after: Score_E = 3/4 = 0.75, top rank. e2→e6 never before, 2 times after: Score_A = 1, it becomes the "actual" pattern. e3→e5 also has 0.75 but is removed as a downstream copy. Note: Table 2 uses s_P(e2→e3) = 1, but in the drawn production graphs e2→e3 appears once (third request), consistent.
- **Fig. 8 (p. 559):** six patterns collapse into three after aggregation (e1→e2 0.8, e5→e6 0.7, e5→e8 0.6).
- **Fig. 9 (p. 559):** demo screen. Candidate 1: adservice, code line change :140 → :151. Candidate 2: cartservice, CPU usage alert. This shows what "resource type" means: just the name of a metric alert.
- **Table 3 (p. 561), service level, values in %:**
  - Nezha: OB 92.86 / 96.43 / 96.43; TT 86.67 / 97.78 / 97.78 (AS@1/3/5).
  - Strongest baselines: OB AS@1 41.07 (MicroRank, PDiagnose); OB AS@5 92.75 (MicroRCA); TT AS@1 20.00 (MicroRCA).
  - Meaning: at top-1, Nezha is right about 2.3 times as often as the best baseline on OB and about 4.3 times on TT. At top-5 on OB, MicroRCA (92.75) is close to Nezha (96.43), so the gap is mostly about ranking the right answer first.
  - With 56 OB faults, one fault = 1.79 points. 92.86 = 52/56. With 45 TT faults, one fault = 2.22 points. 86.67 = 39/45. So the gap of 3.57 points between AS@1 and AS@3 on OB is just 2 faults.
  - MicroRCA OB AS@5 = 92.75 is not a multiple of 1/56 (52/56 = 92.86). Probably a typo.
- **Table 4 (p. 561), inner-service level:** Nezha AIS@k numbers are exactly the same as its AS@k numbers in Table 3, also for the ablation rows. That means every time Nezha found the right service, it also found the right code region or resource type. Possible, but the paper does not comment on it. For resource faults the "resource type" is only CPU vs network alert, so it is an easy second step. Baselines get lower numbers in Table 4 than Table 3 (e.g. PDiagnose OB AS@1 41.07 → AIS@1 35.71).
- **Ablation rows (Table 3/4):** traces only: OB 14.28, TT 6.67 AS@1. That is lower than every baseline. Without metrics: OB 26.78, TT 55.56. Without logs: OB 64.28, TT 42.22. The full model adds about 28 to 31 points over the best single drop. Each ablation result tracks the fault mix (OB mostly resource, TT mostly code), so the ablation mostly measures the dataset composition.
- **Fig. 11 (p. 562):** RCA time vs events per minute (5k to 50k). OB grows from about 5 s to 16 s; TT from about 8 s to 30 s. Roughly linear. Offline fault-free mining is excluded. Single run per point, no error bars.
- **Fig. 12 (p. 562):** AIS@1 and AIS@3 vs Score_min (about 0.1 to 0.9). Flat from 0.1 to 0.5 (OB AIS@1 about 78%, TT AIS@1 about 83%). A sharp peak at 0.67 (OB AIS@1 about 93%, TT about 87%, TT AIS@3 about 97%), then a drop at about 0.7 (OB AIS@1 about 88%, later about 82–83%). So the reported headline sits on a single tuned spike, and the threshold was tuned on the same faults used for testing. Axis legend says "ASI" (typo for AIS).

## Key findings to cite (with page numbers)

- Average top-1 accuracy 89.77% at code region / resource type level (p. 553).
- Nezha AS@1: 92.86% on OnlineBoutique, 86.67% on TrainTicket; AS@3 and AS@5 96.43% and 97.78% (p. 561, Table 3).
- Improves AS@1 by 61.45 to 74.63 points and AS@5 by 28.51 to 73.28 points over baselines on average (p. 561).
- Improves AIS@1 by 67.47 to 74.85 points and AIS@5 by 53.61 to 75.96 points (p. 562).
- 101 faults: 56 on OB (42 resource, 14 code), 45 on TT (20 resource, 25 code), 3 minutes each (p. 560).
- Traces-only variant: 14.28% (OB) and 6.67% (TT) AS@1 (p. 561).
- PDiagnose AS@5 falls from 82.14% (OB) to 22.22% (TT) (p. 561).
- 50,000 events per minute take 16 s (OB) and 30 s (TT) to diagnose (p. 562).
- Score_min = 0.67 best; "highly depends on the characteristics of datasets" (p. 562).
- CPU contention and network jam faults leave no log or trace anomaly in OnlineBoutique (p. 555, Fig. 3).

## Quotable sentences

> "existing RCA approaches that rely on single-modal data are constrained in the granularity and interpretability of root causes" (p. 553)

> "system-level metrics cannot help solve problems caused by code defects." (p. 554)

> "log and trace anomalies are absent when CPU contention and network jam faults are injected, because these faults do not alter the execution paths of OnlineBoutique." (p. 555)

> "Note that the best configuration of Score_min highly depends on the characteristics of datasets." (p. 562)

> "Some byzantine faults, such as returning an unreasonable result to the user, cannot be identified by Nezha because these faults do not manifest themselves as any abnormal patterns." (p. 562)

> "Obtaining a short window of fault-free data is trivial for SREs" (p. 556)

## Methodology weaknesses and things glossed over

- **Small and narrow fault set.** 101 faults, only four fault types (CPU contention, network jam, error return, exception) (p. 560). Each fault type maps neatly to one modality. That is close to a design that favours a method combining all three.
- **"Resource type" is shallow.** It is the name of the metric alert (CPU, memory, network) (p. 559, Fig. 9). It says nothing about why: throttling vs noisy neighbour vs lock, etc. With only CPU and network resource faults, picking the right "type" is almost a two-way choice.
- **Identical AS@k and AIS@k for Nezha** (Tables 3 and 4, p. 561). Not discussed. Could mean the inner-service level is not harder for Nezha on this data, i.e. the task is easy once the service is found.
- **Threshold tuned on the test faults.** Score_min = 0.67 is the peak of a sharp spike in Fig. 12 (p. 562). There is no dev/test split. The headline number is an optimistic upper bound.
- **No repeats, no variance.** Each fault injected once; no confidence intervals. One fault = 1.8 to 2.2 points.
- **Baseline unfairness possible.** Baselines were re-run by the authors; tuning of baselines is not described. For inner-service level, baselines are judged on "error logs within the code region" (p. 561), a different criterion.
- **Strong instrumentation needed.** Every service got the OTel SDK and trace IDs in logs (p. 560). Stock apps do not have this. Real systems often lack it.
- **Clean fault-free baseline assumed.** Needs a fault-free window with all request types and a similar request count (p. 562). Workload shift between windows will look like a fault.
- **Fault is code-injected at a known spot.** Byteman/failpoint/hypno injection creates a new log/exception path right at the injected line, which is exactly what the pattern diff detects. Real latent bugs may not change the path.
- **Detection is assumed.** RCA is triggered by k-sigma on front-end P90/success ratio. The paper does not report how many of the 101 faults the detector actually caught, or whether accuracy is computed only on detected ones.
- **Efficiency is narrow.** Only diagnosis time; no overhead of the added instrumentation; fault-free mining time excluded (p. 562).
- **P90 defined oddly** as the average of the slowest 10% (p. 557).
- **Small editing slips:** "Excepted Pattern" in Fig. 9 and §1; "Deepth" in Table 2; "if a non-change fault is not filtered by me" (p. 562).

## Open questions the paper leaves

- How does Nezha do on faults that do not change logs, spans or the simple container metrics, e.g. lock contention, scheduler delay, page cache, fd exhaustion? Our kernel-trace problems could answer this directly.
- How stable is the result across repeated runs of the same fault? Our dataset has repeated labelled runs and could answer it.
- What happens with no tuning on test data (frozen threshold, held-out faults)? Our frozen dev/test protocol could answer it.
- Can "resource type" be refined to a mechanism (CPU throttling vs CPU contention vs IRQ)? Kernel traces are the obvious next layer. This is our contribution.
- How well does it work with partial instrumentation (only some services traced)? Our Sock Shop setup has partial tracing; worth testing.

## How we can use it

- **Related-work sentence (draft):** "Nezha (Yu et al., 2023) unifies metrics, logs and traces into per-request event graphs and compares fault-free with faulty event patterns, reaching about 90% top-1 accuracy at the code-region or resource-type level on 101 injected faults. Its resource-level root cause is the name of a container metric alert; it uses no kernel data, and it encodes no expert diagnosis procedure."
- **Method to borrow:**
  - The "expected vs actual" pair as an explanation format: show what normally happens and what happened instead. Our blueprint verdict lines could report a baseline vs fault contrast in the same way.
  - The fault-free vs faulty support ratio, Score = s_C / (s_C + s_P), is a cheap, label-free contrast score we could apply to kernel event bigrams (e.g. syscall or sched event pairs per thread).
  - AS@k / AIS@k as a two-level metric: service level and mechanism level. We could report "component" and "mechanism" accuracy separately.
- **Compare with our results:** Nezha's 89.77% top-1 is on four easy fault types with a tuned threshold. Our numbers come from 79 problem types and a held-out set, so a direct number comparison is unfair; say so.
- **Can it run on our data as a baseline? (classic RCA round)**
  - Inputs it needs: (1) distributed traces with span and parent IDs for every service; (2) application logs with trace ID and span ID in each line; (3) system-level metrics per service (container CPU/memory/network) to turn into alerts; (4) front-end success ratio and P90 latency per minute for the trigger; (5) a fault-free window of the same workload.
  - Our Sock Shop data: we have Prometheus metrics, docker logs and OTel spans, but spans only from the instrumented tier-1 services (front-end, catalogue), and as far as I know our logs do not carry trace IDs. So Nezha would mostly run as "w/o logs" with partial traces. We have normal/baseline runs per problem, which can serve as the construction phase. I'm not sure of the exact span coverage; check `dataset/DATASET-v2-INVENTORY.md`.
  - Our Train Ticket data: Java services; the paper says one line of logging config gives trace IDs in logs (p. 560). Whether our TT deployment did this needs checking.
  - Our controlled programs: no distributed traces, so Nezha cannot build event graphs. Not applicable.
  - Expected behaviour on our kernel-level problems: at best "service X + CPU/memory alert". It would score at the service level, not the mechanism level. That is the point we want to show.
  - Public code: https://github.com/IntelligentDDS/Nezha (p. 563) and Zenodo artifact doi 10.5281/zenodo.8276375 (p. 565). Python 3.6 (p. 560). I did not open the repo.
- **Does its dataset contain kernel-level data?** No. Metrics come from cAdvisor, Istio and Prometheus node exporter; logs from Promtail/Loki; traces from OTel/Tempo (p. 560). Node exporter gives host-level counters read from /proc and /sys (CPU, memory, network), but no kernel tracing (no syscalls, scheduler events, or tracepoints). So the "Nezha dataset" used by HybridRCA has no kernel traces. Fault types are only CPU contention, network jam, error return, exception.
- **Reviewer threats against us this paper raises:**
  - "Why not compare with Nezha, a standard multi-modal RCA baseline on Train Ticket?" We should run it, or explain why its inputs are missing.
  - "Classic methods already reach 90% top-1; why an LLM agent?" Answer: their fault set is narrow and their resource output is shallow; our problems need mechanism-level answers.
  - Nezha needs no labels and no expert writing. Our blueprints need expert effort per problem. We must report that cost.
- **Weakness or reviewer comment of ours it helps fix:** To verify against PLAN.md ids (not checked).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to observability RCA: it is a multi-modal (metrics, logs, app traces) RCA method on Train Ticket, one of our apps.
- No kernel tracing. Its "resource type" stops at container metric alerts. Our kernel traces target the layer below: why CPU or network looks bad.
- Not agentic, no LLM, no encoded expert procedure. The only "knowledge" is a statistical diff against a fault-free window. Our blueprints encode expert procedures as text plus tools.
- Its Fig. 3 claim (resource faults leave no log/trace anomaly) supports our motivation that app-level data misses some faults; kernel traces can show them.

## To verify

- Whether the GitHub repo still runs and which data format it expects (not opened).
- Whether Nezha's accuracy is computed only on faults the anomaly detector caught (paper does not say).
- MicroRCA OB AS@5 = 92.75 looks like a typo (not a multiple of 1/56).
- Exact span and log trace-ID coverage of our Sock Shop and Train Ticket runs, before planning Nezha as a baseline.
- Mapping to PLAN.md reviewer ids.

## Terms

- Multi-modal observability data: metrics, logs and traces used together.
- Construction phase: a fault-free time window used as the "normal" reference.
- Production phase: the time window where a fault is happening and RCA is run.
- Event graph: a per-request graph where log lines, span starts/ends and metric alerts are nodes, linked in execution order.
- Event pattern: a small chain of directly connected events (for example A followed by B) counted across many requests.
- Support: how many times a pattern appears across all event graphs in a window.
- Expected pattern: a pattern that is common in the normal window but rare in the faulty window.
- Actual pattern: a pattern that is new or much more common in the faulty window.
- Score_min: the score threshold that drops patterns that did not change enough.
- k-sigma rule: flag a value as abnormal if it is more than k standard deviations from the normal mean.
- Drain: a fast log parser that splits a log line into a fixed template and variable parameters.
- AS@k / AIS@k: share of faults where the true root-cause service (AS) or the true code region / resource type (AIS) is in the top k answers.
- Byzantine fault: a fault where the system returns a wrong result but shows no abnormal behaviour in its data.
- Byteman / failpoint / hypno: tools that inject faults into running Java, Go and Python programs.
- cAdvisor: a tool that collects CPU, memory and network usage per container.
