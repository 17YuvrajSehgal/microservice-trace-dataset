# Enjoy your observability: an industrial survey of microservice tracing and analysis

## Citation

- **APA:** Li, B., Peng, X., Xiang, Q., Wang, H., Xie, T., Sun, J., & Liu, X. (2022). Enjoy your observability: an industrial survey of microservice tracing and analysis. *Empirical Software Engineering*, 27, Article 25. https://doi.org/10.1007/s10664-021-10063-9
- **In-text:** (Li et al., 2022)
- **PDF:** `research-docs/papers/claude-recommendations/s10664-021-10063-9.pdf`
- **Version:** published journal version (Springer). Accepted 11 August 2021, published online 30 November 2021, issue year 2022 (p. 1). Page numbers below are the journal's "Page X of 28".
- **Cite key:** li2022enjoy

```bibtex
@article{li2022enjoy,
  author  = {Li, Bowen and Peng, Xin and Xiang, Qilin and Wang, Hanzhang and Xie, Tao and Sun, Jun and Liu, Xuanzhe},
  title   = {Enjoy your observability: an industrial survey of microservice tracing and analysis},
  journal = {Empirical Software Engineering},
  year    = {2022},
  volume  = {27},
  number  = {},
  pages   = {25},
  doi     = {10.1007/s10664-021-10063-9}
}
```

First author and year confirmed from p. 1: Bowen Li, Empirical Software Engineering (2022) 27: 25. Issue number is not printed (left empty, see To verify).

## Why it matters for our paper (2–4 lines)

Intro / motivation. It is a practitioner-based source (25 engineers, 10 companies) that says: in practice, RCA on traces is mostly visualization plus simple statistics and human expertise (p. 18, p. 20); CPU/memory metrics live outside tracing and joining them to traces is "still a challenge" (p. 14); data fusion across modalities is hard because of different time granularity (p. 21); and labelled fault data is expensive to make (p. 21). Each of these is a gap our work answers (kernel traces as the extra layer, written blueprints as encoded expertise, 1079 labelled runs). It says nothing about kernel tracing.

## At a glance

| Item | Detail |
| --- | --- |
| Type | empirical, qualitative (semi-structured interview study) |
| Data source | interviews with 25 developers and operation engineers; 39,732-word transcript from over 700 minutes of recordings (p. 9) |
| Scope (country, system, domain) | 10 companies, 10 microservice systems; e-commerce, entertainment, finance, manufacturing, ERP (p. 7, p. 9). Authors mostly in China; company countries not stated. |
| Period | study took four months (p. 6); about two months of interview sessions (p. 9); exact dates not given (COVID mentioned, so around 2020, p. 9) |
| Sample size (N, unit) | 25 interviewees (G1 = 6, G2 = 10, G3 = 9), 10 systems; 8 systems with tracing (S1-S8) are the basis of all results (p. 7-8, p. 11) |
| Main method | open coding of transcripts by two students (p. 9) |
| Evaluation (metric, baseline) | none (qualitative); counts are "how many of 8 systems" |
| Main finding (one line, with number) | All 8 tracing systems do RCA, but mostly by visualization and statistics; ML/data mining is "seldom used" and intelligent analysis is "in its infancy" (p. 15, p. 20) |

## Section-by-section notes

### Abstract
Interviews with developers and operation engineers from ten companies (p. 1). Findings: large systems use a common tracing and analysis pipeline; implementations reflect tradeoffs; visualization and statistic-based metrics dominate; ML and data mining are seldom used; tracing is "a new big data problem for software engineering" (p. 1).

### 1. Introduction
- Defines the five-stage pipeline in Fig. 1: logging, collection, preprocessing, storage, analysis (p. 2).
- Two reasons tracing is hard: instrumenting many services in many languages and handling huge volumes ("up to millions of traces per second", p. 3); and analysis is complicated because behavior is influenced by the underlying cloud infrastructure (compute, storage, network) and faults come from configuration, deployment, interactions, or implementation (p. 3).
- Three headline findings and four future directions: adaptive log sampling, data fusion, more intelligent trace analysis, business intelligence (p. 3).

### 2. Background
- Logs split into application logs and system logs (recorded by OS components) (p. 4).
- Trace = tree of spans; span context carries trace ID, span ID; span tags are key-value pairs (p. 4).
- Fig. 3 (p. 5, viewed as image) shows a Zipkin-style JSON span with traceId, spanId, parentSpanId, timestamp and duration in microseconds, caller/callee endpoints, and four annotations cs/cr/sr/ss (client send, client receive, server receive, server send) (p. 5-6).
- Logs, traces, metrics = "three pillars of observability" (p. 6). Kernel or OS traces are not part of their model.

### 3. Methodology
- 3.1 Planning: 38 candidates found via technical summits (KubeCon 2019, ASE 2019), a forum one author owns, and two industry partners of the lab (p. 7). Background template (T1) used to screen. 25 selected from 10 companies (p. 7).
- 3.2 Process: three groups. G1 (6) work on systems without tracing; G2 (10) build/maintain tracing systems; G3 (9) application developers who use trace data (p. 7-8). Separate templates T2-T4, open-ended, semi-structured (p. 8). Pilot with three engineers, one per group (p. 9). At least two researchers per session; all sessions recorded (p. 9). Planned length 30-80 minutes (p. 7).
- 3.3 Analysis: over 700 minutes transcribed with speech recognition, merged with notes into 39,732 words (p. 9). Two students did open coding (Strauss and Corbin), discussed and refined codes (p. 9). Follow-up interviews with S1-S8 interviewees (p. 9).
- Fig. 4 (p. 6, viewed) shows the timeline: about 0.5 month planning, 2.5 months process, 1 month analysis.

### 4. Results (intro)
- Table 1 (p. 10, viewed): 10 systems, from 10+ to 10,000+ services. S1 10,000+ services; S2 3,000+; S3 1,000+; S4 700+; S5 200+; S6 100+; S7 50+; S8 40+; S9 40+; S10 10+. Four companies are Fortune 500 (C1, C2, C3, C6) (p. 9).
- Note: text on p. 9 says "10+ to 100,000+ services", but Table 1 tops at 10,000+. One of the two is a typo.
- S9 plans tracing; S10 will not adopt it because it is small and traces involve only two to three services (p. 10). Authors conclude tracing is less necessary for small systems (p. 10).
- Pipelines: S1-S6 use a message bus (Kafka or in-house); S1-S4 and S6 use stream engines (Flink or in-house); S1-S4 and S6 built tracing from scratch; S5 and S8 use the ELK stack; S7 uses SkyWalking all-in-one (p. 10-11).

### 4.1 Logging
- Three logger techniques: manual coding (T-MC), tracing framework (T-TF), dynamic binary instrumentation (T-DBI) (p. 11).
- Table 2 (p. 11, viewed): six of eight use T-TF; two (S3, S7) use T-DBI; the three largest (S1-S3) add manual coding for legacy services and business fields such as order ID (p. 12). Coverage 90% to 100% of services. Only Java is supported everywhere. Sampling used by S1-S4 only.
- Table 3 (p. 12): T-MC intrusive, flexible, error prone; T-TF weakly intrusive, "heavy-overhead framework, inflexible"; T-DBI non-intrusive but language dependent.
- Uncovered services are non-core or legacy (p. 12). So even at 90% coverage, the gaps are exactly the old parts.
- Content: trace ID, span ID, service name, timestamp, duration, error tag; plus extras like order ID or data center name (p. 12).
- Format: text says S2 and S7 follow OpenTracing (p. 13); Table 2 says S2 and S8 (p. 11). Inconsistent. Authors recommend OpenTracing as "first choice" (p. 13).
- Sampling: S1-S4 use head-based sampling combining fixed probability and adaptive sampling; S4 switches to log everything when an alarm fires for an instance (p. 13). Others say overhead is negligible at their scale (p. 13). Head sampling cannot see error state or latency (p. 13).

### 4.2 Collection
- Agent-based (a sidecar agent pushes logs) vs agent-less (service sends logs itself) (p. 13, Fig. 5 p. 14). S1-S6 agent-based; S7, S8 agent-less (p. 14).

### 4.3 Preprocessing
- Data formatting (S1, S2), metric aggregation (S1, S2, S3, S4, S7) into QPS, average response time, error rate (p. 14).
- Key line: CPU and memory metrics "are collected in a way independent of distributed tracing and how to incorporate these metrics into trace analysis is still a challenge" (p. 14).
- Tail-based sampling in S1, S2, S4; S1 keeps traces with error tags or incomplete traces (p. 14).

### 4.4 Storage
- S1 in-house columnar DB + HBase; S2 ClickHouse + Neo4j; S3 HBase + in-memory DB; S4-S8 ElasticSearch; S4 considering HBase for volume (p. 15).

### 4.5 Analysis
- Table 4 (p. 15, viewed): five applications.
  - Timeline analysis: span log, visualization, all 8 systems.
  - Service dependency analysis: span log, statistics + visualization, S1-S7.
  - Aggregation analysis: span log + application log + system metrics, S1-S4, S7.
  - Root cause analysis: span log + application log + system metrics, statistics + visualization, all 8.
  - Anomaly detection: span log only, rule-based decision + visualization, S1-S4, S7.
- Timeline analysis narrows down "time-related problems such as service invocation latency and timeout" (p. 16).
- Dependency analysis also used for change impact and rollback scope (S1) and canary release (S7) (p. 16-17).
- Aggregation: traces with identical services and order form a "path"; paths form a "business flow". System metrics "usually associated with traces based on timestamps"; trace IDs embedded in application logs to join logs to traces (p. 17).
- RCA (p. 17-18): basic = single trace, follow upstream/downstream error propagation; compare failing vs successful traces; advanced = query traces by time range and condition and look at aggregated metrics (error rate, latency, CPU). The goal is often to "narrow down the range of troubleshooting, e.g., by determining whether the root cause lies in code defects or infrastructure failures" (p. 18).
- Anomaly detection = predefined rules such as jitter or thresholds on latency (p. 18).
- Large companies do "semi-automatic" RCA with data mining/ML and logs+metrics; small companies use visualization and "rely more on human expertise" (p. 18).
- S2 combines dependency + aggregation for RCA; S1 and S3 combine anomaly detection with RCA to suggest candidate root causes (p. 18).

### 4.6 Summary
- Large firms build their own tracing due to reliability, performance, and custom analysis needs; small firms use SkyWalking-like all-in-one (p. 19).
- Sampling is a tradeoff between overhead and completeness, and loses "important traces for trace analysis tasks such as root cause analysis" (p. 19).
- Incorporating logs and metrics into trace analysis is tried, "However, the alignment between different monitoring data is difficult" (p. 20).
- No system uses a service mesh for tracing: new, needs Kubernetes, migration cost high (p. 20).

### 5. Discussion
- Table 5 (p. 20): four challenges with supporting systems: adaptive log sampling (S1-S4), data fusion (S1-S5, S7), more intelligent trace analysis (S1-S4), business intelligence (S1, S2).
- Adaptive sampling: anomalies are rare but RCA depends on having the relevant traces; current rules are simple; propose a feedback loop from preprocessing to loggers (p. 20-21).
- Data fusion: faults are rooted in config, deployment, interactions, implementation; infrastructure incidents also affect traces (p. 21). Resource metrics come "at fixed intervals (e.g., every one minute)", so one "can only roughly associate a trace with the metrics with the closest timestamps" (p. 21). Confounding environmental effects make joint analysis hard (p. 21).
- More intelligent analysis: AIOps works at infrastructure level (disk damage, bad memory, network latency) because types are few; trace analysis is harder (p. 21). Trace data quality is low (incomplete or wrong traces); annotation is expensive, fault classes hard to define, and the architecture keeps changing (p. 21). Suggest unsupervised or weakly supervised learning and debugging techniques (p. 21).
- Business intelligence: use traces to tie resource use to business transactions, e.g., ROI of data centers (p. 21-22).

### 6. Related Work
- Magpie and X-Trace "focused on performance analysis of physical machines and operating systems in detail" but "do not apply to modern complicated distributed systems" (p. 22). Then Dapper, open-source tracers, OpenTracing/OpenCensus/OpenTelemetry (p. 22).
- Trace-based anomaly detection and diagnosis work (Pivot Tracing, Pham et al., Zhou et al.) (p. 22).
- Microservice industry surveys; claims to be "the very first empirical study on distributed tracing" (p. 23).

### 7. Conclusion
- Restates findings; main difficulties are trace data quality, lack of annotation, and changing architecture (p. 23). Future work: adapt program analysis, reverse engineering, debugging (p. 23).

### Back matter
- References (p. 23-25), author bios (p. 26-28). Hanzhang Wang is from eBay (p. 27). No appendix.

## Tables and figures explained

- **Table 1 (p. 10, image viewed):** system sizes. Means the sample is skewed to large Internet companies: four systems have 700+ services. Results about "large companies" rest on roughly four systems (S1-S4).
- **Table 2 (p. 11, image viewed):** logging practice per system. Coverage numbers (90%, 98%, 100%) are interviewee estimates, not measurements. Only four systems sample, so the sampling findings come from four companies.
- **Table 3 (p. 12):** qualitative pros/cons of logger techniques. Not measured. "Heavy-overhead framework" has no number.
- **Table 4 (p. 15, image viewed):** the key table for us. RCA is present in 8 of 8 systems, but the listed techniques are only "statistics, visualization". Anomaly detection uses only span logs and rules. No system lists ML as its technique, which matches the "seldom used" claim. The "applied in" counts mean presence of the feature, not how well it works.
- **Table 5 (p. 20):** which systems raised each challenge. Data fusion is the most widely raised (6 of 8 systems).
- **Fig. 1 and Fig. 5 (p. 2, p. 14):** pipeline and collection diagrams. Read from extracted text, not rendered; they carry no results.
- **Fig. 2, 3 (p. 5, image viewed):** span tree and an example span JSON. Fig. 3 timestamps are microseconds, and cs/cr/sr/ss annotations let you split client vs server time.
- **Fig. 4 (p. 6, image viewed):** study procedure, 38 candidates to 25 interviewees, ~4 months total.
- **Fig. 6 (p. 16, image viewed):** Jaeger timeline of a Train Ticket trace: duration 3.86 s, 17 services, depth 9, 141 spans. Shows that a single request in Train Ticket is already deep. Illustration only.
- **Fig. 7 (p. 17, image viewed):** Jaeger dependency graph of Train Ticket with call counts on edges. Illustration only.

## Key findings to cite (with page numbers)

- 25 interviewees from 10 companies, 5 domains; 8 of 10 systems have distributed tracing (p. 7, p. 10).
- RCA is done in all 8 tracing systems, by statistics and visualization over span logs, application logs and system metrics (p. 15, Table 4).
- Small companies "rely more on human expertise"; large companies do "semi-automatic" RCA (p. 18).
- ML and data mining are "seldom used"; intelligent analysis is "still in its infancy" (p. 20).
- CPU/memory metrics are collected separately from tracing; incorporating them is "still a challenge" (p. 14).
- Resource metrics at ~1-minute intervals can "only roughly" be joined to traces by nearest timestamp (p. 21).
- Trace data quality is low; annotation is expensive and fault classes are hard to define (p. 21).
- Head-based sampling in 4 of 8 systems loses traces that RCA needs (p. 13, p. 19).
- Logging coverage 90-100%; uncovered services are legacy or non-core (p. 11-12).
- No surveyed system uses a service mesh for tracing (p. 20).

## Quotable sentences

> "Visualization and statistic-based metrics are the most common means for trace analysis, while more advanced analysis techniques such as machine learning and data mining are seldom used." (p. 1)

> "Other metrics such as CPU usage and memory usage are collected in a way independent of distributed tracing and how to incorporate these metrics into trace analysis is still a challenge." (p. 14)

> "small companies often use basic analysis capabilities such as trace and dependency visualization and rely more on human expertise." (p. 18)

> "Thus we can only roughly associate a trace with the metrics with the closest timestamps." (p. 21)

> "the alignment between different monitoring data is difficult." (p. 20)

> "trace data annotation is often expensive and challenging." (p. 21)

> "This analysis can help developers and operation engineers to narrow down the range of troubleshooting, e.g., by determining whether the root cause lies in code defects or infrastructure failures." (p. 18)

## Methodology weaknesses and things glossed over

- Convenience sample: candidates came from the authors' conference contacts, a forum one author owns, and two lab partners (p. 7). Likely biased toward Chinese large Internet firms and toward people already interested in tracing.
- No threats-to-validity section at all. Unusual for EMSE.
- Distribution of the 25 interviewees over the 10 systems is not given. Some systems may rest on one person. Findings are counted per system, so one voice can speak for a whole company.
- Coding by two students; no inter-rater agreement reported (p. 9). The codebook is not published. Transcripts are not shared.
- Over 700 minutes for 25 people is about 28 minutes on average, below the planned 30-80 minutes (p. 7, p. 9). Likely some joint sessions, but not explained.
- Internal inconsistencies: "10+ to 100,000+ services" (p. 9) vs 10,000+ in Table 1 (p. 10); OpenTracing users S2 and S7 in text (p. 13) vs S2 and S8 in Table 2 (p. 11).
- Tension: p. 18 says large companies use data mining/ML for RCA, but p. 20 says ML is seldom used and Table 4 lists no ML. How much ML is really used is unclear.
- Coverage percentages and overhead claims are self-reported, not measured.
- No measurement of how well RCA works in practice (time to diagnose, success rate). "RCA present in 8/8" says nothing about effectiveness.
- The model of observability stops at the three pillars. Kernel-level or OS-level tracing is not asked about, so "what tracing misses" below the service layer is never probed. Infrastructure faults are only seen through coarse system metrics.
- Exact study dates and country of each company are missing.

## Open questions the paper leaves

- How often does trace-based RCA in practice end at "it is infrastructure, not code" with no finer answer? Our kernel-trace blueprints go below that line. We could show cases where span-level evidence stops and kernel evidence names the mechanism.
- How should expert diagnosis knowledge ("human expertise", p. 18) be captured and reused? Not studied. Our blueprints are one answer: written, structured, testable procedures.
- How to align modalities with different time granularity (p. 21)? Our dataset has clock anchors and fine-grained kernel events; we could report alignment error measured, not estimated.
- How to get labelled fault data cheaply (p. 21)? Our 1079 labelled runs from controlled injection partly answer this, with the known limit that injected faults are not production faults.
- Does sampling drop the traces RCA needs (p. 19)? Not measured; we do not study sampling either.
- How effective is semi-automatic RCA in industry? No numbers. We cannot answer for industry, but our single anonymised industry case gives one data point.

## How we can use it

- **Related-work sentence (draft):** "An interview study of 25 engineers from ten companies found that trace-based root cause analysis in industry still relies mostly on visualization, simple statistics and human expertise, and that joining resource metrics to traces remains hard (Li et al., 2022). We encode that expertise as written diagnosis blueprints and add the kernel layer that service traces and coarse metrics do not show."
- **Method to borrow:** their RCA framing "is the root cause in code or infrastructure" (p. 18) is a useful first split; our selector can be described as going past this split. Their failing-vs-successful trace comparison is a known baseline idea for contrast.
- **Compare with our results:** they report metrics at ~1-minute granularity joined roughly by nearest timestamp (p. 21); we can contrast with our measured clock alignment (Phase 0 gate: about 0.001 ms drift across modalities, from our own progress notes, not from this paper).
- **Weakness or reviewer comment of ours it helps fix:** motivation reviewers who ask "do practitioners need this?" (the paper shows RCA is manual and fusion is hard). Also helps justify why we use controlled labelled runs: annotation in production is expensive (p. 21). PLAN.md ids: to be assigned by the main agent.
- **Threats a reviewer could raise from it:** (1) industry systems are huge (10,000+ services) and our apps are Sock Shop and Train Ticket, so scale differs; (2) practitioners say tracing is less needed for small systems (p. 10), so a reviewer may question small benchmarks; (3) practitioners already have trace and metric pipelines, so we must argue why kernel tracing is worth its cost (the paper flags overhead as the main reason to sample, p. 13); (4) industry faults are many and varied (p. 21), while our fault set is a fixed catalog.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on the observability and RCA side: it is a practitioner source saying RCA is mostly human-driven visualization, intelligent analysis is immature, and multi-modality fusion is the most widely raised challenge (6 of 8 systems, Table 5, p. 20). This motivates both our agentic RCA and our multi-modality data.
- Gap for kernel tracing: system resource data appears only as coarse CPU/memory metrics collected separately from traces (p. 14, p. 21). The paper notes that microservice behavior is influenced by the underlying compute, storage and network (p. 3) but offers no way to see it. Kernel traces fill exactly this hole. The paper itself does not mention kernel tracing; OS-level tracing appears only as older work (Magpie, X-Trace) described as not fitting modern systems (p. 22), which is a claim we can push back on.
- No link to LLMs or agents (paper predates them).

## To verify

- Issue number of Empirical Software Engineering vol. 27 is not printed in the PDF; left empty.
- Countries of the ten companies are not stated; do not claim "Chinese companies" without checking.
- Which number is correct: 100,000+ (p. 9 text) or 10,000+ (Table 1, p. 10) for the largest system.
- Which systems use OpenTracing format: text p. 13 (S2, S7) vs Table 2 p. 11 (S2, S8).

## Terms

- Distributed tracing: recording each request as it passes through many services, so the full path can be rebuilt later.
- Span: one timed operation (one service call) inside a trace, with its own ID and a link to its parent.
- Span context: the trace ID, span ID and other data passed along with a request so downstream services can join the same trace.
- Span log: the record a service writes for one span (IDs, timestamp, duration, endpoints).
- Head-based sampling: deciding whether to record a trace at the start of a request, before knowing if it fails or is slow.
- Tail-based sampling: deciding which traces to keep after the full trace is collected, so errors and slow traces can be kept.
- Adaptive sampling: changing the sampling rate at run time, for example to keep log volume steady or to log everything after an alarm.
- Dynamic binary instrumentation: injecting logging code into a running program by an agent, with no change to the source code.
- Agent-based collection: a separate helper process on each host gathers logs and sends them to a central collector.
- OpenTracing: an open, vendor-neutral standard for trace data and APIs; later merged into OpenTelemetry.
- Timeline analysis: a Gantt-chart view of one trace showing nested spans and their durations.
- Service dependency analysis: a graph of which services call which, with call counts.
- Aggregation analysis: grouping traces by path or business flow and computing metrics like error rate and response time per group.
- Open coding: a qualitative method where researchers label pieces of interview text and group the labels into themes.
- Service mesh: an infrastructure layer of sidecar proxies that handles service-to-service traffic and can emit traces without code changes.
- AIOps: using machine learning and data analysis to automate IT operations tasks such as incident prediction and diagnosis.
