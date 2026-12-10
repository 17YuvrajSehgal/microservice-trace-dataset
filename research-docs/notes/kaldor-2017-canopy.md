# Canopy: Facebook's end-to-end performance tracing and analysis system

## Citation

- **APA:** Kaldor, J., Mace, J., Bejda, M., Gao, E., Kuropatwa, W., O'Neill, J., Ong, K. W., Schaller, B., Shan, P., Viscomi, B., Venkataraman, V., Veeraraghavan, K., & Song, Y. J. (2017). Canopy: An end-to-end performance tracing and analysis system. In *Proceedings of the 26th Symposium on Operating Systems Principles (SOSP '17)*, 34-50. https://doi.org/10.1145/3132747.3132749
- **In-text:** (Kaldor et al., 2017)
- **PDF:** `research-docs/papers/claude-recommendations/3132747.3132749.pdf`
- **Version:** Published (ACM SOSP '17, Shanghai, October 28, 2017; open-access copy, ISBN 978-1-4503-5085-3/17/10, p. 34). Page numbers below are the printed proceedings pages 34-50 (PDF page 1 = p. 34, PDF page 17 = p. 50).
- **Cite key:** kaldor2017canopy

```bibtex
@inproceedings{kaldor2017canopy,
  author    = {Kaldor, Jonathan and Mace, Jonathan and Bejda, Micha{\l} and Gao, Edison and Kuropatwa, Wiktor and O'Neill, Joe and Ong, Kian Win and Schaller, Bill and Shan, Pingjia and Viscomi, Brendan and Venkataraman, Vinod and Veeraraghavan, Kaushik and Song, Yee Jiun},
  title     = {Canopy: An End-to-End Performance Tracing And Analysis System},
  booktitle = {Proceedings of the 26th Symposium on Operating Systems Principles (SOSP '17)},
  year      = {2017},
  pages     = {34--50},
  doi       = {10.1145/3132747.3132749}
}
```

## Why it matters for our paper (2-4 lines)

Canopy is the reference industrial example of request-level (application) tracing at scale. It shows the classic pipeline: instrument, collect events, build a trace model, extract features, let humans query. Diagnosis stays human-driven. It is a related-work anchor for the intro and for "why kernel traces": Canopy itself says it cannot see blocking from locks and CPU scheduling on mobile (p. 47) and that client overheads are high because it lacks system-level capture (p. 44). Its feature-extraction DSL is a close cousin of our blueprint tools.

## At a glance

| Item | Detail |
| --- | --- |
| Type | System / experience paper (industrial) |
| Data source | Facebook production: browsers, mobile apps, web servers, backend services |
| Scope (country, system, domain) | Facebook's whole stack; end-to-end request performance |
| Period | In production about 2 years (p. 35); datasets grew Nov 2015 to Apr 2017 (p. 43); case studies Dec 2016 to Apr 2017 |
| Sample size (N, unit) | 1.3 billion traces per day (p. 35); 129 datasets (p. 35); ~1.16 GB/s of event data (p. 43) |
| Main method | TraceID propagation, generic event DAG, rebuilt into a trace model (execution units, blocks, points, edges), then per-trace feature extraction into Scuba/Hive tables for interactive queries |
| Evaluation (metric, baseline) | Overhead with tracing on vs off (Table 1); one load-shedding experiment on mirrored traffic (Fig. 10); qualitative case studies. No RCA accuracy, no baseline system comparison |
| Main finding (one line, with number) | Median web wallclock overhead 2.14%, Android cold start up to 10.78% at finest detail; backend uses <0.1% of datacenter resources (p. 44) |

## Section-by-section notes

### Abstract
- Canopy records causally related performance data across the whole request path: browsers, mobile apps, backend services (p. 34).
- Processes traces in near real time, derives user-specified features, writes to datasets that aggregate over billions of requests (p. 34).
- Three challenges: many execution and performance models; interactive ad-hoc analysis; deep user customization, from sampling to features to visualization (p. 34).
- Over 1 billion traces per day (p. 34).

### 1. Introduction
- Performance depends on clients, networks, backend services, plus dynamic factors: continuous deployment, config changes, experiments, datacenter differences (p. 34).
- Canopy extends X-Trace and Dapper. Core idea is the same: propagate an identifier to correlate data across components (p. 34).
- Challenge 1: data is heterogeneous. Using raw events is too hard at scale; but baking a high-level model into instrumentation is also bad because instrumentation is everywhere, includes legacy code, and is hard to change (p. 34).
- Challenge 2: granularity mismatch. Engineers want aggregated exploratory analysis; a single trace has thousands of events; querying raw traces interactively over 1B+ traces/day is infeasible (p. 34).
- Challenge 3: many engineers share one system, each cares about a small slice. Need both a general entry point and deep customization (p. 35).
- Numbers: in production for 2 years, 1.3 billion traces per day, 129 datasets (p. 35).
- Contributions: (1) decoupled design that separates instrumentation from the trace model; (2) a full pipeline from traces to custom features; (3) customizable components giving multiple views of the same data (p. 35).

### 2. Motivation
- Before Canopy, Facebook had several siloed tracing systems: RPC call trees for backend (hard to adapt to event loops), browser page-load tracing (client plus one server only), and standalone OS-provided tracing on mobile that could not look at aggregate production data (p. 35).
- Analysis was confined to fixed workflows; changes took days to deploy (p. 35).

#### 2.1 Canopy in Action
- March 2017: display time of the initial part of a page regressed by 300 ms, about 13% (p. 35, Fig. 1a).
- Step 1: critical-path breakdown. Server and network time unchanged; browser and resource-fetch time up (p. 35, Fig. 1b).
- Step 2: look at "early flush", a server mechanism that predicts and pre-sends CSS/JS. CSS prediction accuracy dropped 5%; 10 kB more CSS needed before display; early-flush misses up by 1 (p. 36, Fig. 1c-d).
- Step 3: group by page piece. UserInput added 10 kB of CSS; its critical-path latency rose about 150 ms; other pieces unchanged (p. 36, Fig. 1e-f).
- Root cause: a new UserInput feature changed its resources; early flush did not know. Fix: reconfigure early flush (p. 36).
- What it means: this is a drill-down done by a human, step by step, using pre-computed features. Each step is a hypothesis test against a table. This is very close to what our blueprint "procedure" encodes, except here the procedure lives in the engineer's head.

#### 2.2 Challenges
- Diagnosis at Facebook is "usually based on human intuition" (p. 36). They cite a Splunk study saying automated techniques are "relatively rare" (p. 36).
- Goal of Canopy: let human hypotheses be tested quickly (p. 36).
- Modeling trace data: traces are DAGs (nodes = events, edges = causality). Raw DAGs are too low level for users; engineers must know how events map to concepts; data quality varies by software version; missing data is common from best-effort clients (p. 36-37).
- Making a first-class high-level model (like Dapper spans) hurts generality: Zipkin users struggled with queues, async, multiple parents; changing the model forced re-instrumenting everything; HTrace upgrades broke Accumulo/Hadoop; some systems had "severe signal loss" (p. 37).
- Analyzing data: traces can have tens of thousands of events; 1.3B traces/day; interactive queries over raw traces infeasible; writing queries at trace level is hard (p. 37).
- Multiple use cases: tension between one shared curated entry point and per-team lenses; also need to drill down to a single trace, and to sample low-QPS systems enough (p. 37).

### 3. Design
#### 3.1 Canopy Overview
- Pipeline (Fig. 2, p. 38): engineers instrument components; each request gets a TraceID propagated across processes, fan-out and fan-in; instrumentation emits events; events go to the "tailer" (sharded by TraceID); tailer stores events, waits until the trace is complete, maps events to a trace model, runs user feature lambdas, writes rows to datasets (mostly Scuba); engineers query dashboards and drill into raw traces (p. 38).

#### 3.2 Instrumentation APIs
- Three tasks: propagate TraceID; record request structure (where, when, causality across threads/components, network); capture performance data (logs, counters, stack traces) (p. 38).
- Many narrow APIs per language/execution model. Java: `Canopy.block(...)` in try-with-resources. PHP web servers are continuation based, so users only get `inform` (point in time) and `measure` (wrap a function); the runtime itself tracks causality through continuations (p. 38-39).
- Orthogonal APIs: user counters recorded regularly, stack-trace sampling on/off, and "capture OS-level information" (p. 39). The paper does not say what OS-level information is captured. To verify / not stated.
- Why decoupling works: narrow APIs lower the entry barrier and cut errors; hide the representation; new APIs do not break old instrumentation; allowed integrating HTrace and Cassandra tracing (p. 39).

#### 3.3 Trace Events
- Generic representation: events forming a DAG; "make minimal assumptions" (p. 39).
- Event struct (Fig. 3, Thrift): traceID, type, id1, optional id2, optional sequenceNumber, timestamp, optional annotations map (p. 39).
- Structure is rebuilt from related events, e.g. start event plus end event that references it. Sequence numbers and timestamps order events inside a thread/process; random IDs link shared concepts. Cross-process causality: log an EventID at sender, pass TraceID+EventID, log EventID at receiver (p. 39).
- 22 event types currently (p. 39).

#### 3.4 Modeled Traces
- Users never see raw events. Model = execution units (about a thread), blocks (segments inside a unit), points (instants inside a block), edges (non-obvious causal links) (p. 39).
- Queue API emits enqueue/dequeue/complete; locks emit request/acquire/release; these map to blocks in several units plus edges (p. 39). Note: these are application-level lock events from instrumentation, not kernel futex events.
- Edges carry timing and queuing info, needed to get critical-path dependencies right, a stated limitation of prior systems (p. 40).
- One shared model for all traces, so analysis can cross components; the model can change without touching instrumentation (p. 40).

#### 3.5 Trace Datasets
- A dataset row = some trace element (e.g. one row per trace, or one row per (TraceID, PagePieceID)) (p. 40).
- Features = columns: labels, counts, counter deltas, structural/critical-path statistics (p. 40).
- Extraction: `f: Trace -> Collection<Row<Feature>>`, stateless, one trace at a time (p. 40).
- Pre-computing features leaves most trace data unused, but raw events stay stored and can be re-processed with new functions (p. 40).
- "In practice most problems are solved by exploring different combinations of a small set of features" (p. 40).
- Fig. 4: 2,852 columns in 45 datasets, 6 months of queries. Top column (page load latency) used by 23,224 queries; median column used by 70 queries; most under 100 (p. 40).

### 4. Implementation
#### 4.1 Canopy Client Library
- Core API: start trace, log event (p. 40-41, Fig. 5).
- Starting a trace needs a token from a distributed token bucket, rate-limited globally and per tenant. Default 5 traces per second per tenant (p. 41).
- Sampling policies set by users: owner, probability or rate, restraints (endpoint, datacenter, region, feature flag), lifetime, and level of detail (coarse to fine) (p. 41). Teams can also mark a code path as reached and target it (p. 41).
- Backends support only a subset of sampling-policy features (p. 41).
- Some APIs buffer in memory; events flushed to Scribe (p. 41).
- Opportunistic tracing: client buffers events before the server's sampling decision, then flushes or drops them (Fig. 6). Only works with few, known components, not large fan-out (p. 41).

#### 4.2 Canopy Pipeline (tailer)
- Fetchers poll Scribe, write each event to HBase, insert into an in-memory cache grouped by TraceID; a trace expires 15 minutes after its last event; LRU eviction; auxiliary cache of TraceIDs seen in the last 5 hours (p. 42).
- No guarantee events arrive in order or at all. Triggers decide when to process: e.g. 10 min after first event, 10 min after first browser event, one day for build-system traces (p. 42).
- Less than 0.03% of traces get processed more than once (late events), mostly traces that include user clients (p. 42).
- 99.5% of traces are processed straight from cache; the rest go to "delayed extractors" that read HBase (p. 42).
- Model construction passes fix buggy or incomplete data: close blocks/edges missing end events, fix points outside their block, infer missing elements, align timestamps across hosts using causal edges. Corrections are annotated and tracked in datasets; invariants checked, e.g. no cycles (p. 42). This clock alignment via causal edges is relevant to our cross-layer clock work.
- Dataset config: owner, filter predicate, extraction expression, output DB. Per-owner isolation queues, deficit round-robin across queues for fair CPU sharing; full queues spill to delayed extractors (p. 42-43).

#### 4.3 Scalability
- Sharded by TraceID; no communication between tailers (p. 43).
- About 1.16 GB/s of event data; Scribe can scale "several orders of magnitude" more (p. 43).
- Events per trace: ~160 backend, >4500 browser, >7500 mobile (p. 43). Growing event counts raised overhead, so levels of detail were added (p. 43).
- Datasets grew from 35 (Nov 2015) to 129 (Apr 2017) (p. 43).
- CPU split in normal operation: fetchers <5%, builders ~25%, extractors >55% (p. 43). So feature extraction, not collection, is the main backend cost.
- Builder lag capped at about 5 minutes by the 15-minute expiry; HBase problems could make fetchers lag up to 3 days in theory, in practice 20-40 seconds (p. 43-44).

#### 4.4 Feature Extraction
- A DSL of piped functions, compiled (Fig. 8, p. 43). Examples: earliest client point; "display done" marker; latency = difference; critical path from Begin to DisplayDone; sum resource-edge durations; sum CSS bytes on critical path (p. 43).
- Lesson: features grew more complex than expected; DSL needed data structures; engineers found it "insufficiently expressive" for exploratory analysis and had to write UDFs in another language and wait for redeploy. Fix: iPython notebooks for ad-hoc work (p. 43).

#### 4.5 Querying and Visualization
- Entry points: aggregate views (function-call comparison between two app versions for mobile, Fig. 9a; critical-path breakdown sunburst, 9b; Scuba histograms, 9c), single-trace views (web timeline 9d, mobile flame chart 9e), single-element counters (9f) (p. 43-44).
- Fig. 9f shows per-element counters like cpu_duration 40.92 ms, db_duration 1.34 ms, cache_count 169, mem_alloc_bytes 859 KB (p. 44). These are app-level counters, not kernel-level.
- Scuba: subset of SQL, no joins; subsamples data older than 30 days with confidence bounds; queries in a few seconds (p. 44, footnote 2).
- iPython templates for programmatic analysis (p. 44).

### 5. Evaluation
- Claims to show: fast analysis across heterogeneous systems; many concurrent users and customization; independent model evolution; scale with low overhead (p. 44).

#### 5.1 Overheads
- Table 1: latency increase with tracing on (p. 44). Details in the table section below.
- Wallclock overhead is lower than CPU overhead because some work is off the critical path (p. 44).
- Backend overhead tracks request length: ServiceA (short, detailed) 8.15% mean; ServiceB (long, default instrumentation) under 1% (p. 44).
- "Overheads are higher in clients than on servers because we often lack system-level methods for capturing data and instead rely on application-level methods" (p. 44).
- Backend pipeline uses less than 0.1% of datacenter resources (p. 44).

#### 5.2 Load Shedding
- Mirrored one production tailer's traffic for 2 h 40 min; added extra Mobile load at t=10, 40, 70 min; max load t=70-115; back to normal at t=115 (p. 44-45).
- Mobile isolation queue at or near capacity of 5 traces from t=50 to 125; excess Mobile traces rescheduled to delayed extraction (p. 45).
- Delayed extractor lag starts rising at t=90, clears backlog by t=155 (p. 45).
- Non-Mobile output rows match production (p. 45).
- Real spikes: token bucket assumes fixed cost per trace, but events per trace vary; an instrumentation bug added blocks to browser traces, lag only showed the next morning at daily peak (p. 45).

#### 5.3 Trace Model Evolution
- RPC model evolved over 4 steps without changing old instrumentation (Fig. 11, p. 45-46):
  - (a) Dapper-like blocks with CS/SR/SS/CR events. Could not show time blocked waiting for the RPC response.
  - (b) Added execution units, separate from blocks; added instrumentation for idle time; client receive can sit in another block.
  - (c, d) Added a client-queue (CQ) event: response received and queued while the main thread is busy (dedicated network IO threads), or demarshalled but handler deferred (browsers).
  - (e) RPCs became pairs of one-way edges between any blocks, to cover one-way RPCs, multi-response, streaming, pub-sub. Old events translate to pairs of edges.
- HTrace integration: spans to blocks, annotations to points, parent-child to edges between block begin points (p. 46).
- What it means for us: the "time between receiving a response and handling it" (CQ) is exactly the kind of queuing/scheduling delay that kernel scheduler events show directly (wakeup to running). Canopy had to add new app instrumentation to see it.

#### 5.4 Case Studies
- Causal ordering: low-priority "Suggestions" page piece on the critical path in 10.4M requests (Fig. 12a). Engineer looked at which blocks were on the critical path and the latency when present (12b). Client-side cases explained by slow clients. Server-side cases: root cause was a bug in the server runtime where some async continuations were treated differently, so the server blocked waiting for them and delayed the flush (12c) (p. 46).
- Regressions in subpopulations: Dec 2016 cyclone and Jan 2017 cable cuts hurt India; caused a global ~50 ms page-load regression; splitting by country feature and critical-path breakdown showed network/resource time (p. 46).
- Identifying improvements: early-flush team predicted a second wave of resources mid-load would help; it did once built (p. 47). No number given.
- Mobile: call-stack features found a slow regression across releases from more init modules; notebooks found cold-start traces with idle gaps, revealing that the metric included background starts (p. 47).
- Exploratory: critical-path DB time pointed to a query missing an index; fix sped up the query by 99% and page load by 50% (p. 47).
- Custom analysis: search page latency defined as first non-empty page piece, built from modular features (p. 47).

### 6. Experiences
- Common datasets per domain. Critical-path breakdowns used for web, "but not for mobile, where it is more difficult to correctly instrument all blocking (locks, CPU scheduling, framework code, etc.)"; mobile uses resource counters instead (p. 47).
- Open question: can a DSL express all analyses, or is a general-purpose language needed (p. 47).
- Works for average, edge and tail cases at scale; limitation: cannot investigate one specific request that was not sampled (p. 47).
- Fits actions with clear begin and end; poor fit for long-running dataflow pipelines and multiple start points (p. 47).
- Best instrumentation: instrument core frameworks, reuse existing profilers and loggers (p. 47).
- Common errors: confusing TraceID propagation with tracing (wanting to trace everything); wrong propagation causing never-ending traces, handled by blacklisting triggers (p. 47).
- Opportunistic tracing only in some components; open question whether context propagation can carry arbitrary metadata without instrumentation changes (p. 47).

### 7. Related Work
- Input types: logs, end-to-end tracing, system metrics/counters, aggregation systems; Canopy aims to be a common entry point (p. 47-48).
- Black-box causality inference from logs is costly: The Mystery Machine took 2 hours for 1.3M Facebook traces; Canopy handles 1.3B/day because shards do not communicate (p. 48).
- Automated analysis exists (critical path, before/after comparison like Spectroscope, outlier detection), but "operator-driven exploration is a prerequisite to most automated approaches" (p. 48). Canopy is the data pipeline feeding such tools, not a diagnoser.
- G2: 130 million events take 100 s; Canopy queries draw on trillions of events (via pre-computed features) (p. 48).
- Pivot Tracing: dynamic queries but no historical analysis (p. 48).

### 8. Conclusion
- Decoupled instrumentation and analysis; feature extraction as the key intermediate step; 2 years of production use (p. 48).

### 9. Acknowledgements and References
- Read through. References [1]-[68] (p. 48-50). Useful ones for us: Mystery Machine [22], Spectroscope [51], Pivot Tracing [34], Mace's tracing survey [33], Alspaugh Splunk study [3], lprof [68].

## Tables and figures explained

All figures and tables listed here were viewed as page images (PDF pages 3, 5, 7, 11, 12, 13). Figures 5, 6, 7 (architecture diagrams, p. 41-42) were not viewed as images; they carry no results and are described from the text.

- **Fig. 1 (p. 36):** six time series over 2 days. (a) page load +300 ms (+13%) step. (b) critical-path breakdown: Browser and Resources rise, Client/Network/Server flat. (c) JS accuracy flat (~80%), CSS accuracy -5%. (d) early-flush misses +1, CSS bytes +10 kB. (e) only UserInput CSS +10 kB. (f) UserInput critical-path latency +150 ms, MainContent flat. Meaning: a narrowing funnel from page to component to feature. It works because each feature was pre-defined. The figure shows a successful path; we do not see the dead ends.
- **Fig. 2 (p. 38):** architecture, instrument to query. No numbers.
- **Fig. 3 (p. 39):** the 7-field event struct. Shows how small and generic the event schema is (similar in spirit to a CTF event: type, timestamp, ids, key-value payload).
- **Fig. 4 (p. 40):** CDF of column usage across 2,852 columns. Median 70 queries, top column 23,224. Meaning: a long tail. A few features (latency) drive most queries; most custom features are used rarely. Supports "a small set of features solves most problems". Caveat: counts only one UI, and usage is not usefulness.
- **Fig. 8 (p. 43):** DSL expressions for the 2.1 features. Shows features are pipelines over model elements (filter, first, critical path, sum).
- **Fig. 9 (p. 44):** screenshots of tools. Readable at image level only roughly; (f) shows counters like cpu_duration 40.92 ms, db_duration 1.34 ms. Illustrative, not results.
- **Table 1 (p. 44):** latency increase with tracing on, by percentile.
  - WWW CPU: mean 6.76%, p1 11.11%, p25 7.31%, p50 6.86%, p75 6.44%, p99 4.44%.
  - WWW wallclock: mean 2.28%, p1 7.11%, p50 2.14%, p99 2.70%.
  - Android cold start: mean 8.57%, p1 5.29%, p25 4.88%, p50 10.78%, p75 13.37%, p99 0.00%.
  - ServiceA wallclock: mean 8.15%, p50 7.15%, p99 10.44%.
  - ServiceB wallclock: mean 0.76%, p50 0.80%, p99 0.38%.
  - Meaning: for web users the cost is about 2% of wallclock in the median. For short, heavily instrumented backend calls it is 7-10%, which is not small. Android p99 of 0.00% is odd (likely noise or a capped tail); the paper does not explain it. Relative overhead is largest for the fastest requests (WWW p1 11%), as expected from fixed per-event cost. No absolute times, no repeats, no confidence intervals, and the tracing level per row is not fully stated ("finest granularity" only for Android).
- **Fig. 10 (p. 45):** load-shedding run, 160 minutes. (a) extra Mobile load up to ~7 MB/s. (b) Mobile queue median length hits 5. (c) rescheduled Mobile traces up to ~200/s. (d) delayed-extractor lag median rises to ~25-30 min and p95 to ~35 min around t=115, then drains by t=155. (e) non-Mobile rows/s overlap production (~70-90k rows/s). Meaning: tenant isolation holds; the price is that the overloaded tenant's data arrives up to ~30+ min late. One run, one tenant, synthetic spike.
- **Fig. 11 (p. 46):** RPC model evolution (a) to (e), described above.
- **Fig. 12 (p. 46):** (a) Suggestions appears on the critical path in 10.4M requests (bar chart in millions; MainContent highest, ~40M+). (b) Server:AwaitSuggestions and Server:ParseSuggestions blocks are rare (~20-50k) compared with client blocks (~280k and ~420k), but page load latency is similar (~2.1 s for server blocks vs ~4.5-5 s for client blocks, read from the bars; approximate). (c) timeline of one request: server blocked on Suggestions, delaying flush from ideal (3) to actual (5), page done at ~5.4 s. Meaning: rare server-side cases were found only because an engineer noticed something odd in a pre-built feature, then opened a single trace.

## Key findings to cite (with page numbers)

- 1.3 billion traces per day; 129 datasets; 2 years in production (p. 35).
- ~1.16 GB/s of event data (p. 43).
- Events per trace: ~160 backend, >4500 browser, >7500 mobile (p. 43).
- Median web wallclock overhead 2.14%; Android cold start 10.78% median at finest detail; ServiceA 8.15% mean, ServiceB <1% (p. 44).
- Backend uses <0.1% of datacenter resources (p. 44).
- Default rate limit 5 traces per second per tenant (p. 41).
- 99.5% of traces processed from cache; <0.03% processed more than once (p. 42).
- Column usage median 70 queries; top 23,224 (p. 40).
- Mystery Machine: 2 hours for 1.3M traces (p. 48).
- Critical-path analysis not used on mobile because locks and CPU scheduling are hard to instrument (p. 47).

## Quotable sentences

> "In practice at Facebook, successful approaches to diagnosing performance problems are usually based on human intuition" (p. 36)

> "Overheads are higher in clients than on servers because we often lack system-level methods for capturing data and instead rely on application-level methods." (p. 44)

> "we widely use critical path breakdowns for web stack analysis, but not for mobile, where it is more difficult to correctly instrument all blocking (locks, CPU scheduling, framework code, etc.)." (p. 47)

> "It is an open question whether a DSL can express all possible analyses, or if a general purpose language is required." (p. 47)

> "One limitation is investigating a specific instance or request that wasn't sampled, e.g. a single user error report of an anomaly." (p. 47)

> "operator-driven exploration is a prerequisite to most automated approaches in order to identify salient features" (p. 48)

## Methodology weaknesses and things glossed over

- No diagnosis-quality evaluation. Case studies are success stories picked by the authors. No count of problems tried, solved, or missed; no time-to-diagnosis numbers. This matters because it is a claim of usefulness without a denominator.
- Overhead table has no absolute latencies, no repeat count, no variance, and unclear tracing levels per row. Android p99 0.00% is unexplained.
- Load-shedding test is one run, one tenant, one synthetic spike shape.
- "Capture OS-level information" (p. 39) is mentioned once and never described. We cannot tell what system-level data Canopy really has.
- Lock and queue structure come only from app instrumentation. Anything not instrumented (kernel scheduling, page faults, disk waits, futex contention) is invisible or shows as unexplained gaps. The paper admits this for mobile (p. 47) but not for backends.
- Sampling: 5 traces/s per tenant by default (p. 41). Rare problems in unsampled requests are missed (p. 47). The trade-off with diagnosis coverage is not measured.
- Model construction silently "corrects" and "infers" missing elements (p. 42). Errors are tracked, but the size of these corrections and their effect on features are not reported.
- Feature choice is the real expert knowledge, and it is not studied: how features were chosen, how many were wrong, how they age.

## Open questions the paper leaves

- Can a DSL express all analyses? (p. 47) - Partly yes for us: our blueprint tools are fixed per-problem analyses in Python; an LLM agent writes or chooses analyses on the fly, which is one answer to the DSL vs general-language question.
- Can the human drill-down in Fig. 1 be automated? - Our agent + blueprint procedure is a direct attempt; we can report how often it reaches the right cause.
- How to see blocking (locks, CPU scheduling) without app instrumentation? (p. 47) - Yes: kernel traces (sched_switch, sched_wakeup, futex syscalls) see this without touching app code. Our lock/futex and CPU-cap blueprints are examples.
- How to diagnose a single unsampled request? (p. 47) - Not really; our kernel traces are also time-windowed, though they record all activity on the host in the window, not a sampled subset of requests.
- Context propagation of arbitrary metadata without instrumentation changes (p. 47) - No direct answer from us.

## How we can use it

- **Related-work sentence (draft):** Production tracing systems such as Canopy (Kaldor et al., 2017) collect application-level request traces at scale and turn them into pre-computed features, but leave diagnosis to engineers' intuition and cannot see blocking from locks or CPU scheduling unless it is instrumented. We instead diagnose from kernel traces, which record scheduling and blocking without application changes, and we encode the expert drill-down as written blueprints that an LLM agent follows.
- **Method to borrow:**
  - Separate the raw event layer from a trace model, then from features. Our CTF events, our derived per-thread/per-container views, and our blueprint tool outputs map onto this.
  - Their "level of detail" in sampling policies is like our kernel profile groups; we could state overhead per profile level, as Table 1 does per domain.
  - Report overhead by percentile (Table 1 style), not just the mean.
  - Track model-construction corrections (missing end events, clock alignment) as data-quality counters, like Canopy does (p. 42); we could report UST/kernel gaps the same way.
- **Compare with our results:** Canopy reports overhead only, no RCA accuracy. We report accuracy across 79 problems with a held-out test set. Canopy's web overhead (~2% median wallclock) is a reference point when we discuss LTTng kernel tracing overhead, but the settings differ (sampled app events vs full kernel tracing on a host window).
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may say "industry already solved this with distributed tracing". Canopy's own text (p. 44, p. 47) shows app-level tracing misses system-level blocking and depends on human intuition. A reviewer may also ask why we do not use request-level causality: we should say kernel traces lack TraceIDs, so we lose per-request critical paths that Canopy has (a real limit for us; our OTel spans + UST relay partly cover it). Also, a reviewer may ask about sampling bias: our runs are full host-window traces, not sampled requests. No PLAN.md ids checked.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Kernel tracing: Canopy is app-level only. It names exactly the gaps kernel tracing fills: locks and CPU scheduling not instrumentable on mobile (p. 47); client overhead high because no system-level capture (p. 44); RPC response queuing time needed new instrumentation (CQ event, p. 46), which sched_wakeup-to-run latency shows for free in a kernel trace.
- Observability data: shows the event, model, feature, query pipeline at production scale; feature extraction is the expensive step (extractors >55% CPU, p. 43).
- Agentic RCA: diagnosis is human-led; the paper states this as fact at Facebook (p. 36) and notes automation is rare (p. 48). The Fig. 1 drill-down is the kind of procedure our blueprints write down for an agent. Canopy's expert knowledge lives in the chosen features and dashboards, not in a written procedure.
- Clock alignment: builders align timestamps across hosts using causal edges (p. 42). Related to our realtime/monotonic anchors and the UST relay clock bridge.

## To verify

- Volume/issue fields: SOSP '17 proceedings have no volume/issue; none printed. Proceedings full title ("Proceedings of the 26th Symposium on Operating Systems Principles") is not printed in the PDF; only "SOSP '17, October 28, 2017, Shanghai, China" is. To verify the booktitle wording and the conference date range (the PDF says October 28).
- What "OS-level information" Canopy captures (p. 39) is not described in the paper.
- Fig. 12b bar values are read from the image and approximate.

## Terms

- End-to-end tracing: recording what one request does across every component it touches (client, network, servers), linked by a shared ID.
- TraceID: a unique ID given to a request and passed along so all its events can be grouped later.
- Causality (in traces): the "happened because of" link between two events, e.g. a send and its receive.
- DAG (directed acyclic graph): a graph with one-way edges and no loops; here, events are nodes and causal links are edges.
- Span: in Dapper/Zipkin, one timed segment of work in one service, arranged as a tree.
- Trace model: Canopy's high-level view built from raw events: execution units, blocks, points and edges.
- Execution unit: roughly one thread of execution in Canopy's model.
- Block: a segment of computation inside an execution unit, with a start and end.
- Critical path: the chain of dependent steps that decides total latency; speeding up anything off it does not help.
- Feature extraction: computing summary values (columns) from each trace, like latency or CSS bytes on the critical path.
- Tailer: Canopy's sharded backend process that collects events, builds traces and extracts features.
- Sampling policy: a user rule saying which requests to trace, how often, and at what detail.
- Token bucket: a rate limiter that allows an action only when a token is available; tokens refill at a fixed rate.
- Opportunistic tracing: buffering events on the client before the trace decision, then sending or dropping them.
- Load shedding: dropping or delaying extra work when overloaded so other users are not hurt.
- Deficit round-robin: a fair scheduling method that shares processing time between queues.
- Early flush: Facebook's server trick of sending likely-needed CSS/JS to the browser before the page asks for it.
- Scuba: Facebook's in-memory database for fast queries on performance data.
- Scribe: Facebook's distributed log messaging system used to move events.
- Cold start: launching a mobile app from scratch, not from a background state.
- DSL (domain-specific language): a small language made for one job, here for writing feature extraction pipelines.
