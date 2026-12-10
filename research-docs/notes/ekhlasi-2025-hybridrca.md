# HybridRCA: critical-path-aware hybrid tracing for RCA in microservices

## Citation

- **APA:** Ekhlasi, M., Fiorini, A., Dagenais, M., Ezzati-jivan, N., & Lamothe, M. (2025). HybridRCA: Lightweight critical-path-aware hybrid tracing for root-cause analysis in production microservices. In *2025 IEEE International Conference on Software Maintenance and Evolution (ICSME)* (pp. 553–564). IEEE. https://doi.org/10.1109/ICSME64153.2025.00056
- **In-text:** (Ekhlasi et al., 2025)
- **PDF:** `research-docs/papers/round1/Ekhlasi_2025_HybridRCA.pdf`
- **Version:** Published (IEEE Xplore copy). Page numbers below are the printed proceedings pages 553–564. PDF page 1 = printed p. 553.
- **Cite key:** ekhlasi2025hybridrca

```bibtex
@inproceedings{ekhlasi2025hybridrca,
  author    = {Ekhlasi, Maryam and Fiorini, Arnaud and Dagenais, Michel and Ezzati-jivan, Naser and Lamothe, Maxime},
  title     = {HybridRCA: Lightweight Critical-Path-Aware Hybrid Tracing for Root-Cause Analysis in Production Microservices},
  booktitle = {2025 IEEE International Conference on Software Maintenance and Evolution (ICSME)},
  year      = {2025},
  pages     = {553--564},
  publisher = {IEEE},
  doi       = {10.1109/ICSME64153.2025.00056}
}
```

## Why it matters for our paper (2–4 lines)

It is the closest prior work from our own tracing community: OpenTracing spans plus LTTng kernel events, used for RCA of latency problems. But it has no expert knowledge encoding, no LLM, and the kernel part is only shown as a table of thread states, never scored. Use it in related work (hybrid span + kernel tracing) and in the discussion of why our blueprints add the "what is the mechanism" step that HybridRCA leaves to a human.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool |
| Data source | Own HotROD traces (OpenTracing + LTTng); public Nezha dataset (TrainTicket, OnlineBoutique; spans/metrics/logs, no kernel traces); one TiDB reproduction |
| Scope (country, system, domain) | Microservice latency RCA; motivated by two named industry partners (telecom/network domain) |
| Period | Not stated |
| Sample size (N, unit) | Nezha dataset: 56 injected faults (42 resource, 14 code defects) (p. 560). HotROD and TiDB run counts not stated |
| Main method | Group requests by type and by exact critical-path shape; per-group latency threshold; PageRank-weighted SBFL (Tarantula) to rank spans; LTTng event rule triggers kernel tracing only for the suspicious span's PID/TID |
| Evaluation (metric, baseline) | Precision/recall/F1 for anomaly detection (Table III); service-level R@1–3 vs MicroRank, Nezha, HemiRCA (Table IV); storage size (Table II); span count (Fig. 5) |
| Main finding (one line, with number) | Same RCA accuracy as MicroRank (R@1 74.23 vs 74 on OnlineBoutique, 62.01 vs 61.98 on TrainTicket, p. 561) with >99% less kernel trace storage (p. 561) |

## Section-by-section notes

### Abstract (p. 553)

- Problem: production systems at their partners make millions of spans per day. Full-granularity capture is too costly (p. 553).
- Method in three steps: extract each request's critical path; PageRank-weighted spectrum analysis to find suspicious spans; collect system metrics only for those spans (p. 553).
- Claims: recall "improves ... by an average of 0.45% over the best existing methods", up to 22.6% fewer spans analysed, kernel storage reduced by over 99% (p. 553).
- Note: the 0.45% recall claim does not match the conclusion or Table IV (see weaknesses).

### I. Introduction (pp. 553–554)

- Based on "a couple of interviews" with partner engineers (p. 553). Three stated requirements: (1) at least 10x less trace volume, (2) find latency problems within an on-call shift, (3) no changes to service source code, plus compatibility with OpenTelemetry (p. 553).
- Argument: high-level traces show request flow but little system insight; low-level traces show CPU/memory/I/O but not inter-service flow and need a lot of storage (p. 553). Hybrid approaches exist but are costly and need clock sync (p. 553).
- Parallel branches: only spans on the critical path drive user-visible latency, so analysing every span "can mislead RCA" (pp. 553–554).
- Contributions (p. 554): grouping of similar traces; critical path extraction; collect only related system metrics; hybrid high/low-level tracing with clock sync; "no predefined anomaly window".
- Requirement (3) conflicts with the evaluation: they instrumented the OpenTracing client library with LTTng (p. 560). That is not service code, but it is a library change.
- Source code link given: github.com/maryamekhlasi/adaptive rootCause analysis (p. 554, footnote; URL is broken across lines in the PDF).

### II. Background and Related Work (pp. 554–555)

- A. RCA: three groups of methods: service-level localization, metric-based, multimodal (p. 554).
- B. High-level tracing: spans and trace IDs. Duration-based methods miss **self-time**, so a slow child makes the parent look slow too (p. 554).
- C. Low-level tracing: LTTng and perf. Two problems when linking to spans: clock drift across nodes, and metrics at pod/node granularity not per span (p. 554).
- D. Hybrid tracing: prior work from the same group [9, 12] does "double instrumentation" to get kernel events per span. This solves sync but costs storage because kernel events are collected for all spans (p. 554).
- E. Critical path: longest dependent chain. Earlier RCA works [38, 39, 4] treat all spans equally (p. 554).
- F. SBFL: Tarantula, Ochiai, Wong2. Each request is a test case, each span a component. They follow MicroRank [38] and pick Tarantula as most accurate "for our approach" (p. 555). No numbers shown for that choice.
- G. Personalized PageRank to reduce the bias of frequent spans (p. 555).

### III. Methodology (pp. 555–559)

Four modules (Fig. 1, p. 556): Trace Collector, Request Structuring, Anomaly Detector, Root Cause Localizer.

**A. Trace Collector (p. 555).** Prometheus/Datadog cannot link metrics to spans. HybridRCA collects distributed traces always, and system metrics only for spans flagged as suspicious. Fig. 1 shows the stack: application with Jaeger-client and liblttng-ust; Jaeger-agent and Jaeger-collector to "Jaeger Traces"; LTTng session daemon/consumers to "LTTng traces"; a Trace Synchronizer and a Metric Extractor (start span, metrics, end span) in the Root Cause Localizer.

**B. Request Structuring (pp. 556–557).**
1. Request Classifier: group by request type, usually the root span / API endpoint. Example: GET /status at 50 ms vs POST /checkout at 800 ms; a global mean hides a slow /status at 200 ms (p. 556).
2. Critical Path Extractor: overlap test between children, merge overlapping intervals, parent self-time = parent duration minus merged child time. Path latency = self-time + max over parallel children + sum over sequential children (p. 557). Fig. 4 shows parent self-time t1 + t2 (p. 560).
3. Aggregator: merge consecutive spans with the same name (for retries). Example: login with 1–3 cache retries is one group; a fallback to the database is a different group (Fig. 2, p. 557).
4. Similar Structure Extractor: group critical paths by exact sequence match with a hash lookup, O(N). Table I compares exact match, Jaccard, Levenshtein, clustering (p. 557). Only complexity is compared, not accuracy.
- Text glitch: the sentence "The Trace Collector only collects system metrics for services that have been affected..." is repeated inside the critical-path section (p. 556). Copy-paste error.

**C. Anomaly Detector (pp. 557–559).**
- Only successful (non-error) requests are analysed (pp. 557–558). So error-status faults are out of scope.
- Threshold per group: Lmax = sum over critical-path operations of count_o x (mean self-time + n x std self-time) (Eq. 1, p. 558). Mean and std come from all occurrences in the group, not only the critical path. **n = 0.03 "based on our evaluation"** (p. 558). That is a very tight threshold: barely above the mean. It was tuned on the evaluation data.
- Personalized PageRank on a service graph along the critical path; transition matrix with a weight ω for service links and links to anomalous requests (Eqs. 2–4, p. 558). Values of the damping factor d and ω are not reported.
- Weighted SBFL: the four spectrum counts are multiplied by the PageRank score of the span in the abnormal graph (F) or normal graph (P) (Eq. 5, p. 558), then Tarantula (Eq. 6, p. 559). This is close to MicroRank's design; the new part is running it on critical paths with self-time.

**D. Root Cause Localizer (p. 559).**
- Uses an LTTng feature called **event rules** (triggers). LTTng watches user-space events by the suspicious span's name. When that span starts, LTTng starts collecting kernel events for the process and thread ID of that span (p. 559).
- Kernel events are converted "programmatically" to CPU usage, memory usage, I/O wait etc. (p. 559). The exact kernel tracepoints are **not listed**. Section II-D mentions context switches and system calls (p. 554). Figs. 3 and 6 show derived thread-state times: WAITBLOCKED, RUN, RUNSYSTEMCALL, INTERRUPTED, WAITCPU (pp. 560, 562). These are the Trace Compass thread-state categories, which come from sched_switch / sched_wakeup, syscall entry/exit and irq/softirq events. My inference, not stated in the paper.
- The mapping R from (metrics, traces) to root causes C(Si) is only defined in notation (p. 559). There is no rule, model, or decision procedure for going from thread-state numbers to a root cause. A human reads the table.
- Important gap: the trigger fires **after** a span is flagged suspicious. So kernel data exists only for later occurrences of the same span. The paper does not discuss what happens to one-off or short incidents.

### IV. Experimental Evaluation (pp. 559–562)

**Setup.** Two kinds of evidence: open benchmarks (HotROD, TrainTicket, OnlineBoutique) and a TiDB reproduction (p. 559).
- A. Applications: HotROD (7 services, Uber/Jaeger demo) and TiDB (distributed SQL DB). They instrumented the OpenTracing source with LTTng to get PID/TID. They **removed the intentionally injected sleep code** from HotROD (p. 560).
- B. Datasets: the public Nezha dataset [39]: TrainTicket (41 services in the text) and OnlineBoutique; "11 microservices and a total of 56 injected faults—42 related to resource issues and 14 from code defects" (p. 560). The sentence is unclear about which app has 11 services.
- C. Platform: two machines, AMD Ryzen 7 5700G, 32 GB, Ubuntu 20.04.1, kernel 5.15.0-71, LTTng 2.13.9 (p. 560).
- D. Metrics: Top@K, precision, recall, F1 (p. 560). No exact definitions (per fault? per request? per span?).
- E. Fault injection: "Specifically, CPU contention was applied" (p. 560). This contradicts the dataset having code-defect faults too. HotROD fault details are not given.

**F. Trace number and size (p. 560).** Critical path cuts examined spans up to 22.6% (Fig. 5). Selective kernel capture cuts storage by 99% (Table II).

**G. Anomaly Detector effectiveness (pp. 560–561).** Table III. Recall 100% HotROD, >90% elsewhere; precision 85–97%; F1 87–98%. Text says F1 "between 88% and 98%" but the table has 87 for Two RC Online Boutique (pp. 560–561). Text also calls Table III "Figure III".

**H. Root Cause Localizer effectiveness (p. 561).** TiDB issue #44584: an update made index requests go from 4,397 ms to 7,663 ms (from prior work [9]). Reproduced with SysBench, 32 threads, 1 minute. "Our tool successfully detected the degraded service" (p. 561). One case, one run, no root-cause-nature result reported even though that was stated as a goal.

**I. Comparison (p. 561).** MicroRank, Nezha, HemiRCA, service level. For Nezha they changed their output to pod names. Gains over MicroRank at R@1: +0.23 on OnlineBoutique, +0.03 on TrainTicket. Authors admit these are "minor" (p. 561).

**J. Lessons learned (pp. 561–562).**
- Clock sync must be precise; they use the online sync algorithm of Jabbarifar et al. [15] in Trace Compass. "Even a small clock drift (2–3 ms) can misalign events and lead to incorrect root causes" (p. 561).
- Engineers found a list of suspicious critical-path spans more useful than large span tables (pp. 561–562). Anecdotal; no user study.
- Group traces by structure to reduce noise (p. 562).
- Collect kernel events on demand; event types are configurable; companies keep trace data weeks to months (p. 562).

### V. Threats to Validity (p. 562)

- a) Off-critical-path slowdowns are missed by design.
- b) Class imbalance: works best when most requests are normal; degrades in sustained failures.
- c) Baselines were re-implemented from papers; differences may affect results.
- d) Industrial transfer: evaluated only on open benchmarks; network latency, clock sync and container runtimes need adaptation.
- Missing threats: tuning n on test data, no repeats, Table II workload, no runtime overhead measurement.

### VI. Conclusion and future work (p. 562)

- Claims "on average, our method improves top-1 recall by 5.7% and increases precision by up to 0.45%", and 22.3% fewer spans (p. 562). Both differ from the abstract and Table IV.
- Future work: production deployment under live traffic, streaming analysis, container metadata and network telemetry, long-running asynchronous requests, multi-tenant noise (p. 562).

### Acknowledgment and References (pp. 562–564)

- Funding from industry partners, AMD, EfficiOS, NSERC, Prompt (p. 562). 47 references; key ones: MicroRank [38], Nezha [39], HemiRCA [47], DTraComp [9], Gelle et al. [12], clock sync [15], CPT critical path [8].

## Tables and figures explained

- **Fig. 1 (p. 556), viewed.** Architecture. Shows that the kernel side is LTTng (session daemon + consumers) fed by liblttng-ust inside the Jaeger client, and that a Trace Synchronizer aligns Jaeger and LTTng traces before metric extraction.
- **Table I (p. 557).** Grouping methods by complexity only. Exact match O(N), Jaccard and Levenshtein O(N^2), clustering O(N log N). No measured effect on accuracy, so the choice is argued, not tested.
- **Fig. 2 (p. 557), viewed.** Req. 1 = Login -> Cache (failed, red X) -> Cache; Req. 2 = Login -> Cache. After merging consecutive same-name spans, both become Login -> Cache and fall in one group.
- **Fig. 3 (p. 560), viewed.** Trace Compass "Span Metrics Summary" for HotROD `/driver.DriverService/FindNearest` spans. Columns: start/end time, duration, span ID, trace ID, thread ID, WAITBLOCKED, RUN, RUNSYSTEMCALL, INTERRUPTED, WAITCPU. Durations ~175,000–226,000 (units not given; likely µs, so ~175–226 ms). WAITBLOCKED values ~174–225 million (likely ns, so ~174–225 ms). Meaning: the span spends almost all its time blocked, not running. RUN is ~40–95 thousand (tens of µs if ns). One row has WAITBLOCKED 5,448,481,876 for a span of ~186 ms, which cannot be one thread's time. Units and aggregation are never explained. The paper gives no interpretation; it only says it "is aligned with the previous work" (p. 560).
- **Fig. 4 (p. 560), viewed.** Parent with two children that overlap; parent self-time = t1 + t2 (time with no active child).
- **Table II (p. 561), viewed.** Storage. Five rows from 50 requests / 250 spans / 29.6 MB to 5,000 requests / 250,000 spans / 1.7 GB. Kernel part dominates (29.2 MB of 29.6 MB; 1.7 GB of 1.7 GB). Reduced kernel is 75–375 KB, so 99.57–99.98% reduction. Meaning: almost all trace size is the kernel trace, and keeping it for only a few suspicious spans removes nearly all of it. Odd points: 500 requests give 225 KB reduced kernel but 250 requests give 375 KB; spans per request jump from 5 to 50 between rows 3 and 4. The workload, which spans were flagged, and how many kernel events per span are not described. The comparison is against "trace everything for all spans", not against a sampled or filtered baseline.
- **Fig. 5 (p. 561), viewed.** Average spans per trace vs average trace size (KB, 0–~100). Total spans rise to ~71, critical-path spans to ~54–60. Gap is small for small traces and grows to at most 22.6%. Meaning: the critical path does not cut much; most spans are already on the path in these apps. Which app the points come from is not said.
- **Table III (p. 561), viewed.** Anomaly detection: HotROD R/P/F1 100/97/98 (one RC) and 100/94/97 (two RC); TrainTicket 97/91/94 and 96/93/94; OnlineBoutique 92/89/90 and 90/85/87. Meaning: the per-group threshold finds slow requests well. The unit (request, fault, or span?) is not defined, and n = 0.03 was tuned on this data.
- **Table IV (p. 561), viewed.** Service-level recall. OnlineBoutique R@1/2/3: MicroRank 74/74.15/79.58, Nezha 64.28 x3, HemiRCA 71.3/73.4/78.4, Ours 74.23/75.78/79.44. TrainTicket: MicroRank 61.98/62.68/62.65, Nezha 42.22/44.44/44.44, HemiRCA 60.49/61/61.78, Ours 62.01/63.56/62.71. Meaning: HybridRCA is a tie with MicroRank (differences of 0.03–0.23 points at R@1, and it is worse at R@3 on OnlineBoutique: 79.44 vs 79.58). Ours is bolded at R@3 on OnlineBoutique though it is not the best. R@3 below R@2 (Ours TrainTicket 62.71 < 63.56; MicroRank 62.65 < 62.68) should be impossible for a cumulative top-k metric. With 56 faults, a 0.23-point gap is far less than one fault. No repeats or variance. Note also Table IV is much lower than Table III, because Table III is detection, not localization.
- **Fig. 6 (p. 562), viewed.** Trace Compass span metrics for TiDB `SQL SELECT` spans (durations ~113,000–238,000, units not given). WAITBLOCKED ranges 27,742 to 1,625,923; RUN 53,332–162,623; WAITCPU mostly 0, two rows 11,731 and 13,564. No baseline (normal) rows are shown next to these, so a reader cannot see what changed. No root cause statement is drawn from it.

## Key findings to cite (with page numbers)

- Kernel trace storage cut by 99.57–99.98% by collecting kernel events only for suspicious spans (Table II, p. 561).
- Critical-path analysis reduces examined spans by up to 22.6% (p. 560, Fig. 5 p. 561).
- R@1 74.23 (OnlineBoutique) and 62.01 (TrainTicket), vs MicroRank 74 and 61.98 (Table IV, p. 561).
- Anomaly detection F1 87–98% across three systems, one and two root causes (Table III, p. 561).
- A clock drift of 2–3 ms between nodes can misalign spans with kernel events (p. 561).
- Kernel tracing is started on demand with LTTng event rules keyed on the suspicious span name, filtered to its PID/TID (p. 559).
- Per-group latency threshold with n = 0.03 (p. 558).

## Quotable sentences

> "only spans on the critical path—the longest chain of dependent calls—directly influence user-visible latency, so analysing every span can mislead RCA." (pp. 553–554)

> "When this span is triggered, LTTng automatically starts to collect the kernel-level events corresponding to the process and thread ID of the targeted span." (p. 559)

> "Even a small clock drift (2–3 ms) can misalign events and lead to incorrect root causes." (p. 561)

> "Although these recall improvements are minor, our approach maintains similar accuracy while reducing data collection and storage requirements" (p. 561)

> "If a service experiences a local latency spike but is not on the critical path of the request, it may not be detected." (p. 562)

## Methodology weaknesses and things glossed over

- **Numbers disagree across the paper.** Abstract: recall +0.45% on average (p. 553). Conclusion: top-1 recall +5.7% and precision up to +0.45% (p. 562). Table IV: +0.23 and +0.03 points (p. 561). Span reduction 22.6% (pp. 553, 560) vs 22.3% (p. 562). A reviewer would catch this; we should not cite the 5.7%.
- **Table IV has impossible values** (R@3 < R@2 for two methods on TrainTicket) and a wrong bold (p. 561). Suggests manual table errors.
- **The kernel part is not evaluated.** Table IV accuracy comes from the Nezha dataset, which has no kernel traces. So the RCA accuracy is purely from spans. The kernel side only appears in storage numbers (Table II) and two screenshots (Figs. 3, 6). No metric says whether kernel data improved diagnosis.
- **No "root cause nature" result.** Sec. IV-H promises to test whether the tool "can correctly determine the nature of the issue" (p. 561) but reports only that the degraded service was found. The mapping R (p. 559) is notation with no algorithm. A human must read thread states.
- **Kernel events not specified.** No list of tracepoints, no LTTng session config, no per-event volume. "The types of kernel events collected are configurable" (p. 562).
- **Trigger-after-detection gap.** Kernel data is collected only once a span is flagged, so the first occurrence and transient faults have no kernel data. Not discussed.
- **Runtime overhead never measured.** "Low overhead" is claimed but only storage is measured. No CPU or latency overhead of liblttng-ust or of the event-rule trigger.
- **Tuning on test data.** n = 0.03 "based on our evaluation" (p. 558). PageRank d and ω not reported. No held-out split.
- **No repeats, no variance, no statistical test.** Differences of 0.03 points on 56 faults are noise.
- **Baselines re-implemented** (p. 562), and Nezha's output level was changed to pods (p. 561). Both may move baseline scores.
- **Fault types unclear.** "CPU contention was applied" (p. 560) vs a dataset with 42 resource and 14 code-defect faults. HotROD fault and run counts not given.
- **HotROD sleep removed** (p. 560): HotROD's known built-in latency was taken out, but what was injected instead is not described.
- **Only successful requests analysed** (p. 558): error-status faults out of scope.
- **Industry claim weak.** The design comes from "a couple of interviews" (p. 553); engineer feedback in IV-J is anecdotal; evaluation is only on open benchmarks (p. 562).
- **Metric definitions missing** (p. 560): what is a true positive in Table III?

## Open questions the paper leaves

- Does span-scoped kernel data actually help name the mechanism (CPU throttling vs I/O vs lock wait)? — Yes, our blueprints answer this directly: each one maps kernel signals to a named mechanism with a verdict, scored on 1079 labelled runs.
- What is the runtime overhead of always-on liblttng-ust in the tracer plus event-rule triggers? — Partly; we have LTTng overhead measurements from our VM runs (lttng_only vs instrumented), though not for event-rule triggers.
- How much is lost when the kernel trace starts only after detection? — We record full kernel traces for every run, so we could simulate "trigger after first anomalous span" and measure what evidence is lost.
- Which faults are invisible on the critical path (e.g., noisy neighbours, background CPU contention that slows off-path work)? — We have such fault families (e.g., noisy_neighbor); could test.
- Is a 0.03 sigma threshold robust across apps and loads? — Not our focus.

## How we can use it

- **Related-work sentence (draft):** "Ekhlasi et al. (2025) combine OpenTracing spans with LTTng kernel events and use LTTng event rules to record kernel data only for spans flagged by a critical-path, PageRank-weighted spectrum analysis, cutting kernel trace storage by over 99%. Their localisation, however, is driven by span data, and the step from kernel thread states to a named root cause is left to the engineer. Our blueprints encode that step as a written procedure with tools that return a verdict."
- **Method to borrow:**
  - Per-request-type and per-critical-path grouping before thresholding (useful in the Train Ticket / Sock Shop latency blueprints to avoid global-mean blind spots).
  - Self-time with merged child overlap as a clean definition for span-level latency attribution.
  - Thread-state breakdown (RUN, WAITCPU, WAITBLOCKED, RUNSYSTEMCALL, INTERRUPTED) as a compact kernel summary per span; several of our blueprints already use similar states.
  - Event-rule triggered kernel capture as a "production cost" argument in our discussion: our blueprints could run on triggered slices instead of full traces.
- **Compare with our results:**
  - Their RCA is service localisation (R@k). Ours is mechanism diagnosis from kernel traces. Make this difference explicit so reviewers do not ask for R@k against MicroRank.
  - Their kernel trace sizes (29 MB for 50 requests, 1.7 GB for 5,000) give a reference point for our per-run kernel trace sizes and for the cost argument.
- **Weakness or reviewer comment of ours it helps fix:**
  - "Full kernel tracing is too expensive for production" — cite their triggered capture as a known mitigation and say our blueprints are compatible with narrow, PID-filtered slices. Check our tools still work on such slices before claiming it.
  - Reviewer may say "same group already did hybrid kernel RCA". Answer: HybridRCA never scores kernel-based diagnosis; we do, with a held-out test set, repeats, and wrong/no blueprint controls.
  - Their weaknesses (tuning on test data, no repeats, numbers that disagree) are exactly what our frozen dev/test protocol avoids. Worth stating our protocol clearly.
  - Threat for us: clock alignment between UST and kernel events. They report 2–3 ms drift can cause wrong root causes (p. 561). Our Phase-0 audit measured 0.001 ms drift on one host; multi-host would need the same care.
  - PLAN.md ids: none checked. To fill by the main agent.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Strong link on kernel tracing and observability: LTTng kernel + UST, per-span kernel thread states, Trace Compass clock sync, critical path. Same research community (Polytechnique Montreal / Brock tracing group). No link to agentic RCA or LLMs: there is no encoded expert knowledge (no SOPs, runbooks or skills), only a statistical ranking pipeline. The gap it leaves (kernel data collected but not turned into a diagnosis) is the gap our blueprint agent fills.

## To verify

- Exact source code URL (footnote is split across lines, p. 554): appears to be `https://github.com/maryamekhlasi/adaptive_rootCause_analysis` (underscores are my guess).
- Units in Figs. 3 and 6 (durations and thread-state columns) are not given in the paper; my µs/ns reading is an inference.
- Which app has "11 microservices" in the dataset sentence (p. 560).
- Whether the Nezha dataset includes any kernel data (I believe it does not; check Nezha paper).

## Terms

- Critical path: the longest chain of dependent calls in a request; it sets when the request finishes.
- Self-time: time a span spends on its own work, not waiting for child calls.
- Span: one timed operation inside a distributed trace, linked to others by a trace ID.
- Spectrum-based fault localization (SBFL): ranks components by how often they appear in failed versus passing runs.
- Tarantula: one SBFL formula that scores a component higher when it appears mostly in failed runs.
- Personalized PageRank (PPR): a random-walk score on a graph that favours nodes close to a chosen set of start nodes (here, anomalous requests).
- LTTng event rule (trigger): an LTTng feature that reacts to a matching event (here, a user-space span event) and starts an action such as kernel tracing.
- liblttng-ust: the LTTng library that lets an application emit user-space trace events.
- Hybrid tracing: linking high-level request traces (spans) with low-level kernel events of the same thread.
- Thread states (WAITBLOCKED, RUN, RUNSYSTEMCALL, INTERRUPTED, WAITCPU): Trace Compass categories for where a thread spends time: blocked, running user code, in a syscall, in an interrupt, or ready but waiting for a CPU.
- Trace Compass: an Eclipse tool for viewing and analysing LTTng traces, including clock sync across machines.
- R@k (Recall at k): share of faults whose true root cause appears in the top k ranked candidates.
- HotROD: a small ride-sharing demo app from the Jaeger project, used as a tracing benchmark.
- Nezha dataset: a public multi-modal RCA dataset (TrainTicket, OnlineBoutique) with injected faults, from the Nezha paper.
