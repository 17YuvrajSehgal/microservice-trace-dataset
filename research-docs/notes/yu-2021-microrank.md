# MicroRank: latency issue localization from distributed traces (PageRank + spectrum analysis)

## Citation

- **APA:** Yu, G., Chen, P., Chen, H., Guan, Z., Huang, Z., Jing, L., Weng, T., Sun, X., & Li, X. (2021). MicroRank: End-to-End Latency Issue Localization with Extended Spectrum Analysis in Microservice Environments. In *Proceedings of the Web Conference 2021 (WWW '21)*, 3087–3098. ACM. https://doi.org/10.1145/3442381.3449905
- **In-text:** (Yu et al., 2021)
- **PDF:** `research-docs/papers/claude-recommendations/3442381.3449905.pdf`
- **Version:** Published (ACM, CC-BY 4.0). First author confirmed: Guangba Yu (Sun Yat-Sen University). Corresponding author: Pengfei Chen (p. 1). In these notes "p. X" is the PDF page (1 to 12). The printed proceedings page is 3086 + X (p. 1 = 3087, p. 12 = 3098).
- **Cite key:** yu2021microrank

```bibtex
@inproceedings{yu2021microrank,
  author    = {Yu, Guangba and Chen, Pengfei and Chen, Hongyang and Guan, Zijie and Huang, Zicheng and Jing, Linxiao and Weng, Tianjun and Sun, Xinmeng and Li, Xiaoyun},
  title     = {MicroRank: End-to-End Latency Issue Localization with Extended Spectrum Analysis in Microservice Environments},
  booktitle = {Proceedings of the Web Conference 2021 (WWW '21)},
  year      = {2021},
  pages     = {3087--3098},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3442381.3449905}
}
```

## Why it matters for our paper (2–4 lines)

MicroRank is a classic, widely cited, non-LLM trace-based RCA method. It answers "which service instance is the root cause" using only distributed-trace coverage (which spans each request touched) and latency. It encodes no expert knowledge at all: no runbook, no mechanism. It is a natural related-work entry and a candidate classic baseline for the Sock Shop / Train Ticket runs, at the "which service" level only. It cannot say *why* (mechanism), which is exactly what our blueprints add with kernel traces.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (unsupervised RCA algorithm + prototype) |
| Data source | Distributed traces (OpenTelemetry/Jaeger spans) only. Plus an offline normal-period profile of each operation's latency. |
| Scope (country, system, domain) | Microservices: Hipster-Shop (Google Online Boutique, 10 services, gRPC) on Kubernetes; plus 2020 AIOps Challenge production data from China Mobile Zhejiang |
| Period | Hipster-Shop injections in Oct 2020 (Fig. 7, p. 8); dataset C faults from 31 May 2020 (p. 7) |
| Sample size (N, unit) | 157 injected faults: A = 50 single faults, B = 100 faults as 50 pairs, C = 7 production faults (Table 2, p. 7; p. 2). Traces: A 8,384K, B 8,244K, C 168k |
| Main method | Trace-level anomaly detector (expected latency from per-operation mean + 1.5 std). Then personalized PageRank on an operation-trace graph, run separately on normal and anomalous traces. These scores weight a classic spectrum-based fault localization formula (Ochiai by default). |
| Evaluation (metric, baseline) | R@k (k = 1,3,5 single; 2,3,5 double) and Exam Score. Baselines: plain spectrum (SP), PageRank alone (PR), and 7 re-implemented RCA methods (FChain, NetMedic, Sieve, CauseInfer, Roots, MicroScope, AutoMap) |
| Main finding (one line, with number) | With Ochiai, R@1 = 94% on A vs 88% for plain spectrum and 88% for AutoMap; R@3 = 76% on B; 100% R@1 on the 7 faults of C (Tables 4–6, p. 9; Fig. 14, p. 12) |

## Section-by-section notes

### Abstract

- MicroRank uses both normal and abnormal traces to rank root-cause service instances for latency issues (p. 1).
- Pipeline: Anomaly Detector triggers; then abnormal traces are separated; PageRank Scorer weights traces; spectrum formulae make the ranking (p. 1).
- Claims "6% to 22% improvement in recall" over state-of-the-art (p. 1). From the figures, 6% is vs AutoMap on A (R@1 94 vs 88) and 22% looks like vs NetMedic on B (R@2 66 vs 44, Fig. 15, p. 12). The abstract does not say which baseline gives which number.

### 1. Introduction

- Motivation: most microservice faults show up as higher latency or time-outs, so latency is the main SLO concern (p. 1, citing Zhou/Peng et al.).
- Per-instance metrics (Prometheus) show a latency spike but "tell us very little about the relations among different instances" (p. 1).
- Three challenges: complex trace paths, many cause candidates because faults propagate upstream, and a dynamic runtime (frequent deploys, containers starting and stopping) (p. 2).
- Critique of prior work: CauseInfer and Sieve cannot get the exact dependency direction; Roots is not built for microservices; MicroScope uses only abnormal traces (p. 2).
- Contributions (p. 2): (1) first to combine normal and anomalous traces for microservice RCA; (2) extended spectrum analysis with PageRank; (3) OpenTelemetry instrumentation of Hipster-Shop (released at github.com/yuxiaoba/Hipster-Shop, footnote 7); (4) prototype evaluated on 157 faults.

### 2. Background (2.1 Microservice end-to-end tracing)

- Contrasts end-to-end tracing (per-request, across hosts) with host-level tracing like DTrace (p. 2). This is the one place host/kernel-level tracing is mentioned, and only to set it aside.
- Spans carry trace ID, span ID, parent span, operation, and they add the service instance name to each span. This is what lets them rank at instance level (p. 3, Fig. 1).
- Claims their Hipster-Shop is "the first complete microservice benchmark equipped with OpenTelemetry" (p. 3).

### 3. Latency issue localization

**3.1 Problem formulation (p. 3).** From traces they get (a) end-to-end latency and per-operation handling time, (b) a trace coverage graph (each trace's tree of instance-operations, merged), (c) a call graph (deduplicated edges). Given traces in a time window, split them into normal and abnormal, then rank service instances so the root cause comes first.

**3.2 Motivation (pp. 3–4).** They map spectrum-based fault localization (SBFL) from program debugging to microservices: a request is like a test case, a service instance is like a program element. A failed test = an anomalous trace. Each instance gets counts (Oef, Oep, Onf, Onp) and a formula such as Tarantula gives a suspicion score.

Two limitations of plain SBFL:

1. **All requests count the same** (p. 4, Fig. 3, Table 1). Example: 100 ms delay on product. Tarantula gives recommend and product the same top score (1.0). But anomalous Req-1 only touches front and product, so product is the better answer. Requests that touch fewer services should count more.
2. **Unbalanced request mix** (p. 4, Fig. 4). Real users repeat some requests (view products) far more than others (checkout). With two faults (product + currency), Jaccard ranks recommend above the true root cause currency, because frequent request kinds dominate. Rare request kinds should count more.

### 4. System design

**4.1 Overview (p. 4, Fig. 5 p. 5).** Four modules: Anomaly Detector, Data Preparator, PageRank Scorer, Weighted Spectrum Ranker. Sliding window of 30 s.

**4.2 Anomaly Detector (p. 5).**
- Argues that SLO checks on the front-end mix short and long requests, so a long but normal request looks anomalous.
- Offline step: from about one hour of normal traces, compute mean µo and std σo of each operation's handling time.
- Online: expected latency of a trace = Σ count_o × (µo + n·σo), with n = 1.5 (Eq. 1). If real latency > expected, the trace is anomalous.
- One anomalous trace triggers RCA. After a trigger the detection window (5 min) is flushed to avoid repeat triggers.
- Profiles are only updated "unless a series of false positives have occurred" (p. 5). No rule for this is given.

**4.3 Data Preparator (p. 5).** Splits the window's traces into normal and anomalous lists using Eq. 1. Fetches full traces by trace ID from storage, builds each coverage tree. Traces with the same coverage tree are one "kind"; counts occurrences per kind. Builds the operation-trace graph (operations and traces are both nodes) and the call graph.

**4.4 PageRank Scorer (pp. 5–6).**
- Three insights (p. 6): (1) an operation covered by more anomalous traces is more suspicious; (2) an anomalous trace covering fewer operations is more informative; (3) rarer trace kinds deserve more weight.
- Uses personalized PageRank (Eq. 3–4) because the graph has two node types (operations and traces).
- Transition matrix A has blocks: operation-to-operation (call graph, weighted by ω), operation-to-trace, trace-to-operation (Eq. 5–6). They believe the operation-trace graph matters more than the call graph.
- Preference vector: operations get 0. For anomalous traces, θi = φ × (normalized 1/ni) + (1−φ) × (normalized 1/ki), where ni = operations in trace i, ki = anomalous traces of that kind, φ = 0.5 (Eq. 7, p. 6). For normal traces, only the kind term is used.
- Worked example gives anomalous scores front 0.990, recommend 0.328, checkout 0.328, product 1 (p. 6).

**4.5 Weighted Spectrum Ranker (p. 7).** Multiplies the usual SBFL counts by the PageRank scores: Oef = F × Nef, Onf = F × (Nf − Nef), Oep = P × Nep, Onp = P × (Np − Nep), where F and P are the operation's anomalous and normal PageRank scores (Eq. 8). Missing scores become 0.0001. Then any SBFL formula is applied. Operation names include the instance, so the ranked list maps to instances. In the Fig. 3 example, Tarantula now ranks product first (0.666 vs front 0.5) (Table 1, p. 4).

### 5. Experimental evaluations

**5.1 Datasets (p. 7).**
- A: Hipster-Shop, one fault at a time, 50 faults. B: two faults at a time, 100 faults. C: China Mobile production data from the 2020 AIOps Challenge, 7 faults (Table 2).
- Testbed: 8 VMs (4 cores, 16 GB, Ubuntu 18.04), Kubernetes with 2 masters + 6 workers, Jaeger + Elasticsearch (p. 7).
- Faults (p. 7): network delay and CPU exhaustion via ChaosBlade; IO read/write slowdowns by delaying read/write syscalls with **strace** fault injection. Each fault lasts 3 minutes; gap between injections > 6 minutes.
- At most two simultaneous root causes, justified by "Occam's razor" (p. 7).
- "100 injection operations ... injected 150 faults" (p. 7) = 50 single + 50 double.
- C: only microservice-related faults from 31 May 2020 were kept. C has no operation information, so each instance is treated as one operation (p. 7).

**5.2 Spectrum formulae (pp. 7–8, Table 3).** Eight formulae: Dstar2, Ochiai, Goodman, Sørensen, Jaccard, RussellRao, M2, Dice. Ochiai is the default.

**5.3 Metrics (p. 8).**
- R@k: chance the root cause is in the top k instances. They cite a survey that more than 73% of developers only look at the top 5.
- Exam Score: mean number of false-positive candidates to discard before reaching all root causes. If the root cause is outside the top 5, the penalty is fixed at 10.

**5.4.1 Overall effectiveness (p. 8, Tables 4–6 p. 9).** See tables section below. Key claims: R@1 > 88% on A and C; R@3 > 60% on B; at least one of the two faults is found in B more than 90% of the time (that last number is not shown in any table). Ochiai is best. MicroRank varies less across formulae (best vs worst R@1 on A differ by < 6%). PageRank alone (PR) is worse than both. On C, PR gets R@1 = 0 because every request goes through db_003, db_007, db_009; the normal scores cancel these out in MicroRank, so docker_008 rises to the top (pp. 8–9).

**5.4.2 Anomaly Detector (p. 9, Fig. 9).** A: recall 98, precision 94, F1 96. B: recall 100, precision 94, F1 97. Not run on C because they lack the full fault list. They say false positives are acceptable because missing an anomaly is worse.

**5.4.3 Configuration (pp. 9–10, Figs. 10–12 on p. 11).** All on dataset A, measured by Exam Score.
- Damping d: little effect; largest change across d is only 0.2.
- Call graph weight ω: Exam Score drops sharply when ω goes from 0 to 0.002, then is flat. So a very small call-graph weight is needed to break ties.
- φ (scope vs kind): U-shaped; best in the middle. Using only scope (φ = 1) or only kind (φ = 0) is worse.

**5.4.4 Trace number (p. 10, Fig. 13 p. 11).** Exam Score drops fast up to about 100 traces per window, then flattens. They conclude MicroRank needs few traces and tolerates partial trace loss.

**5.4.5 Comparison with other RCA methods (p. 10, Figs. 14–15 p. 12).** They re-implement FChain, NetMedic, Sieve (with Sysdig for call graph and Granger causality), Roots, MicroScope, CauseInfer (packet capture + lag correlation + DFS) and AutoMap. MicroRank R@1 = 94% on A, "at least 6% higher" than others; > 16% better than NetMedic. Also best on B (R@2). Their two reasons: trace-built call graph is more accurate than statistical dependency inference, and using normal + abnormal traces beats using abnormal only.

**5.5 Discussion (p. 10, Table 7).**
- Overhead: instrumented client 2% ± 1% of one core; Anomaly Detector 8% ± 4%, 0.8 s; Data Preparator 60% ± 5%, 1.5 s; PageRank Scorer 20% ± 5%, 5.5 s; Spectrum Scorer 2% ± 1%, 0.1 s. Total localization time is about 8 s per incident.
- Limitations (pp. 10–11): only faults that cause request latency deviations; depends on trace quality (too much lost trace data hurts); instrumentation overhead; reactive, not proactive.

### 6. Related work (p. 11)

- Tracing-based: Magpie, Pinpoint-style path analysis, X-Trace, Canopy; request-flow comparison (Sambasivan et al.; Doray & Dagenais, who compare multi-level execution traces); Pip needs developer-written expectations, which they say does not fit dynamic microservices.
- Dependency-graph based: CauseInfer, Sieve, MicroScope (intercepts system calls on network sockets to get dependencies). No instrumentation needed, but less fine-grained.
- ML-based: RBM-based methods, DTW causality. Need more data to adapt.

### 7. Conclusion and future work (p. 11)

- MicroRank is "relatively lightweight and can scale out readily". Future work: benchmarks with more services and more complex dependencies.

## Tables and figures explained

All figures and tables below were viewed as rendered page images (pp. 4, 8, 9, 11, 12). Fig. 1, 2, 5, 6 (pages 3, 5) are diagrams; I read them from the extracted text only, they carry no results.

- **Table 1 (p. 4): Tarantula on the toy example.** Plain spectrum ties recommend and product at 1.0. After PageRank weighting, product = 0.666, front = 0.5, recommend = 0.4. This is a hand-picked illustration of 3–4 requests, not evidence.
- **Fig. 7 (p. 8): example injections.** Five injections with MicroRank's top 3. In all five, the injected instance appears in the top 3, and usually first (e.g., front-1 CPU -> front-1/Recv. first; email-2 IOWrite -> email-2/SendOrder first). For the cart-2 + currency-3 pair, cart-2 is first and currency-3 third, with currency-2 (not injected) second. Shows that ranking is at operation level and other instances of the same service can sneak in.
- **Fig. 8 (p. 8): fault distribution.** Radar plots of fault type by service for A and B. Faults are spread across all 10 services and four types, but counts per cell are small (1–4 in A, up to about 9 in B). So per-type or per-service results would rest on very few cases. The paper gives no per-type breakdown.
- **Table 4 (p. 9), dataset A, 50 single faults.** Ochiai: R@1 PR 78 / SP 88 / MR 94; R@3 86 / 94 / 96; R@5 92 / 96 / 96; Exam Score 1.16 / 0.56 / 0.42. Meaning: with 50 cases, each case is 2 points. MicroRank over plain spectrum is +6 points R@1 = 3 more faults ranked first out of 50. At R@5 there is no gain (96 vs 96). The "IMP" columns are relative drops in Exam Score (e.g., 0.56 -> 0.42 = 25%), not recall gains, so they look larger than the real effect. For Goodman, Jaccard, Sørensen, Dice the R@1 gain is 2 points = one fault.
- **Table 5 (p. 9), dataset B, 50 double-fault cases.** Ochiai: R@2 60 -> 66, R@3 68 -> 76, R@5 82 -> 84, Exam 1.14 -> 0.94. Biggest gain is RussellRao (R@3 50 -> 74, R@5 56 -> 84), but RussellRao is a weak formula to start from. With Ochiai the gain is 3–4 cases out of 50. Even the best setting puts both faults in the top 2 only two-thirds of the time.
- **Table 6 (p. 9), dataset C, 7 faults.** MR = 100 for every formula and every k; SP R@1 = 85 (6 of 7) for most formulae; PR = 0. With 7 faults, 85 vs 100 is one fault. The "100% improvement" in IMP is a relative drop of Exam Score from 0.14 to 0 (one case). This dataset has one trace kind and 13 instances, so it is very simple.
- **Fig. 9 (p. 9): anomaly detection.** A: recall 98, precision 94, F1 96; B: 100 / 94 / 97. The unit is not stated (per trace, per window, or per fault). With 50 faults per dataset, "98" is likely 49 of 50 if per fault, but I am not sure.
- **Figs. 10–12 (p. 11): sensitivity on A.** Read from the image: Exam Score stays at about 0.4 (Dstar2, M2, Ochiai, RussellRao group) and about 0.85 (Goodman, Jaccard, Sørensen, Dice group) across d. ω = 0 gives about 0.65–1.05; ω ≥ 0.002 gives about 0.4 or 0.85. φ: best about 0.4–0.7, worse at the ends (up to about 1.3 for Goodman at φ = 0). The two formula groups stay apart in all plots, so the formula choice matters more than any hyperparameter.
- **Fig. 13 (p. 11): trace count.** At 50 traces per window Exam Score is about 1.1–1.2 for all formulae; by 150–200 traces it settles (about 0.4 or 0.85). So "does not require lots of traces" means about 100–200 traces per 30 s window.
- **Figs. 14–15 (p. 12): comparison with other methods.** These are drawn as a ruler with lines to labels, so I read values approximately from the image. Fig. 14 (A, R@1): MicroRank 94; Spectrum and AutoMap about 88; Microscope about 84–86; CauseInfer about 82; FChain, Roots, Sieve about 80–81; NetMedic and PageRank about 78. Fig. 15 (B, R@2): MicroRank 66; Spectrum and AutoMap about 60; Microscope about 54; CauseInfer about 52; FChain, Roots, Sieve about 50; NetMedic about 44. The exact values per baseline are not given in text, so only 94, 88 (AutoMap, from "6% higher"), and 78 (NetMedic, from "over 16%") are firm.
- **Table 7 (p. 10): overhead.** CPU share of a single core and wall time per stage. About 8 s per localization, dominated by PageRank (5.5 s). No trace volume is given for these timings.

## Key findings to cite (with page numbers)

- MicroRank with Ochiai: R@1 = 94% on single-fault dataset A, vs 88% for plain spectrum and 78% for PageRank alone (Table 4, p. 9).
- On two-fault dataset B: R@3 = 76% vs 68% plain spectrum (Ochiai) (Table 5, p. 9).
- On 7 production faults (C): R@1 = 100% for all formulae (Table 6, p. 9).
- At least 6% higher R@1 than all 7 re-implemented baselines on A, including AutoMap; over 16% over NetMedic (p. 10).
- Trace-level detector: recall 98/100, precision 94/94 on A/B (Fig. 9, p. 9).
- Localization costs about 8 s, with PageRank 5.5 s and data preparation 1.5 s (Table 7, p. 10).
- Effectiveness levels off after about 100 traces per window (p. 10, Fig. 13 p. 11).
- Scope: "it cannot localize faults that would not cause request latency deviations" (pp. 10–11).

## Quotable sentences

> "These metrics of a single instance are definitely helpful, but they tell us very little about the relations among different instances." (p. 1)

> "analyzing tracing data manually is inefficient and depends heavily on expert knowledge" (p. 2)

> "MicroRank is the first approach to weave the clues provided by normal and anomalous traces to conduct root cause localization for microservice applications." (p. 2)

> "MicroRank focuses on the latency issues localization, so it cannot localize faults that would not cause request latency deviations." (pp. 10–11)

> "MicroRank relies on the quality of tracing data." (p. 11)

## Methodology weaknesses and things glossed over

- **Tuning and testing on the same data.** All sensitivity studies (d, ω, φ, trace count) are run on dataset A, which is also the main result dataset (p. 9). There is no held-out split. The defaults (n = 1.5, φ = 0.5, ω, d, Ochiai) may be fit to A. This is a point our frozen dev/test protocol avoids.
- **Small samples, no uncertainty.** 50 cases in A and B, 7 in C. Each case in A is 2 points; in C, 14 points. No confidence intervals, no repeats, no significance tests. Most MicroRank-vs-spectrum gains are 1 to 4 cases.
- **"IMP" columns overstate gains.** They report relative Exam Score drops (e.g., 100% on C from 0.14 to 0), not recall gains (Tables 4–6, p. 9).
- **Exam Score is capped.** Any root cause outside top 5 counts as 10 (p. 8). This makes the metric depend on an arbitrary constant.
- **Baselines are re-implementations by the authors** with their own choices (e.g., Sysdig for Sieve, packet capture for CauseInfer) (p. 10). No baseline code, settings or tuning are described. Several baselines (FChain, NetMedic, CauseInfer, Sieve) are metric-based methods put on a trace-native task. Three baselines (CauseInfer, MicroScope, AutoMap) have Pengfei Chen, the corresponding author here, as a co-author (refs. 5, 19, 22, pp. 11–12).
- **Exact baseline numbers are only shown as a ruler figure** (Figs. 14–15, p. 12), not a table.
- **Detection and localization are entangled but evaluated separately.** It is not clear if localization results in Tables 4–6 use the detector's windows or windows chosen from the ground-truth injection time. Fig. 9's unit (trace, window or fault) is not stated.
- **"Over 90% of the time it finds one of the two faults"** on B (p. 8) is not backed by any table.
- **Fault types are mild and narrow.** Network delay, CPU burn, and IO syscall delays via strace, 3 minutes each, one or two at a time (p. 7). All are "the slow instance itself" faults. No faults where the root cause instance is not slow itself (e.g., noisy neighbour on the host, lock contention across services, config faults).
- **Ground truth is the instance, not the mechanism.** A correct answer is just "front-1". The method gives no explanation of why.
- **Dataset C is very simple** (13 instances, one trace kind, no operation info) (p. 8). 100% there says little.
- **Normal profile needs a clean hour** and is "not updated unless a series of false positives" occurs (p. 5). In a system with frequent deploys (their own challenge 3, p. 2) this is a real gap they do not test.
- **Occam's razor** is used to justify at most two faults (p. 7). That is a convenience, not evidence.
- **Public code.** The paper links only the instrumented Hipster-Shop (footnote 7, p. 2) and says the instrumentation will be released after review (p. 7). It gives no link to MicroRank code. See "To verify".
- Typos and small errors ("distinguishs", "excepted latency", "Fig. 3 shows the anomalous request-operation graph of Fig. 1" where Fig. 6 is meant, p. 5) suggest limited proofreading but do not change results.

## Open questions the paper leaves

- How does MicroRank do when the root cause is not on the request path or not the slow span (e.g., a co-located CPU hog, host-level I/O, kernel scheduling)? — Yes, our dataset has noisy-neighbour, CPU cap, I/O and lock faults with labelled ground truth. Running MicroRank on our Sock Shop / Train Ticket spans would answer this directly.
- How much does the result depend on which services are instrumented? — Yes, partly. Our Sock Shop has only some services instrumented (tier-1 front-end, catalogue, Java services via agent), so we can show what happens with partial coverage.
- Is the detector stable across deploys and load changes? — Not directly; our runs are short and controlled.
- What is the per-fault-type accuracy? — The paper does not report it. Our per-problem evaluation can.
- Can a trace-coverage method say *why* a service is slow? — No, by design. This is the gap our blueprints fill.

## How we can use it

- **Related-work sentence (draft):** "Trace-based RCA methods such as MicroRank (Yu et al., 2021) rank the service instances most likely to cause a latency issue by weighting spectrum-based fault localization with personalized PageRank over request traces. They point to *where* the problem is, at service-instance level, but encode no knowledge of the mechanism and cannot see below the application layer."
- **How it encodes expert knowledge:** It does not. Knowledge is implicit in three hand-set heuristics (short traces are more informative, rare trace kinds matter more, normal traces discount always-present services) and a latency threshold (µ + 1.5σ). There is no SOP, runbook or skill. Ours is the opposite: written per-problem procedures with decision rules and tools.
- **Modality:** distributed application traces only (spans, durations, parent-child, instance names). No metrics, no logs, no kernel traces. Ours: kernel traces (LTTng) as the main signal.
- **Could it run on our data as a baseline? Inputs needed:**
  - Spans with trace ID, span ID, parent span ID, operation name, service instance, start time and duration. Our OTLP `spans.jsonl` (Sock Shop) has these for instrumented services; Train Ticket would need checking.
  - A normal period to compute per-operation mean and std. Our baseline runs can serve.
  - Enough traces per 30 s window (about 100+, Fig. 13). Our load generator should meet this, but check per run.
  - Ground truth at instance (container) level. Our fault catalog has the target container.
  - It will not run on the small controlled programs (no request traces) or on the industry line-card traces (kernel only). Uninstrumented services are invisible to it, so it can only rank instrumented ones.
  - It outputs a service ranking, so it can be compared to our agent only on "which service" (R@1/R@3), not on root-cause mechanism. That limited comparison is still useful: it shows what a strong classic trace method gets right and what it misses (e.g., host-level causes).
- **Method to borrow:** The normal-vs-anomalous contrast (spectrum idea) is a simple, explainable rule. A blueprint tool could use the same idea on kernel data (e.g., which threads/syscalls appear in slow requests but not fast ones). Also the R@k + Exam Score pair is a standard way to report rankings in this literature.
- **Compare with our results:** Their numbers (R@1 94% on 50 single faults) come from easy, on-path faults on one benchmark with no held-out set. If we report MicroRank on our data, we should report it on the held-out test set with the same splits as our agent.
- **Threats a reviewer could raise against us based on it:** (1) "Why not just use a cheap classic trace method? MicroRank localizes in about 8 s with no LLM cost (Table 7, p. 10)." We should show cases where service-level ranking is right but useless (mechanism unknown) or wrong (cause off the request path). (2) "Do you compare against classic RCA baselines?" This paper is a standard one to include. (3) Like them, we should not tune on test data.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to observability-based RCA: it is a classic trace-based RCA baseline for microservice latency faults, on a benchmark very close to Sock Shop (Hipster-Shop / Online Boutique).
- Kernel tracing: no direct use. The paper mentions host-level tracing (DTrace) only to contrast with end-to-end tracing (p. 2). Interestingly, it uses strace to inject IO faults (p. 7), so its IO faults are syscall-level slowdowns that a kernel trace would see directly, but MicroRank only sees them as slower spans.
- Agentic RCA: no link; no LLM, no agent. It is useful as the "classic, no-knowledge" end of the spectrum against which a blueprint-guided agent is compared.

## To verify

- Public MicroRank code: the paper gives no repository link. A repo may exist under the authors' lab (possibly an "IntelligentDDS" GitHub org) — to verify before citing as available.
- Whether the Hipster-Shop instrumentation repo (github.com/yuxiaoba/Hipster-Shop, p. 2) is still online.
- Exact baseline values in Figs. 14–15 (read approximately from the image).
- Whether Train Ticket runs in our dataset have full spans with instance names (needed to run MicroRank there).
- Volume/issue fields are not applicable (conference proceedings); page range 3087–3098 is printed on the PDF.

## Terms

- Spectrum-based fault localization (SBFL): a debugging technique that scores each code element by how often it appears in failing vs passing tests.
- Tarantula / Ochiai / Jaccard / Dstar2 (etc.): standard SBFL formulas that turn the four coverage counts into one suspicion score.
- Oef, Oep, Onf, Onp: counts of failed or passed tests (here, anomalous or normal traces) that do or do not cover an element.
- PageRank: an algorithm that scores graph nodes by how many and how important the nodes linking to them are.
- Personalized PageRank: PageRank where the random walk restarts according to a chosen preference vector, so some nodes are favoured.
- Damping factor: the PageRank parameter that sets how often the random walk follows links versus jumping back to the preference vector.
- Operation-trace graph: a graph whose nodes are both service operations and traces, with edges from each trace to the operations it touched.
- Coverage tree: the tree of service-instance operations one request visited, built from span parent-child links.
- Trace kind: a group of traces that have the same coverage tree (same path through the services).
- R@k (Recall at top k): the share of faults whose true root cause appears among the first k ranked candidates.
- Exam Score: the average number of wrong candidates an operator must check before reaching all true root causes.
- Hipster-Shop: Google's 10-service gRPC microservice demo shop, also called Online Boutique.
- ChaosBlade: an open-source chaos engineering tool for injecting faults like network delay and CPU load.
- SLO (Service Level Objective): a target for a service's behaviour, such as a latency limit.
