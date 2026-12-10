# Dapper: Google's large-scale distributed tracing infrastructure

## Citation

- **APA:** Sigelman, B. H., Barroso, L. A., Burrows, M., Stephenson, P., Plakal, M., Beaver, D., Jaspan, S., & Shanbhag, C. (2010). *Dapper, a large-scale distributed systems tracing infrastructure* (Google Technical Report dapper-2010-1). Google.
- **In-text:** (Sigelman et al., 2010)
- **PDF:** `research-docs/papers/claude-recommendations/2010_Dapper-a-Large-Scale-Distributed-Systems-Tracing-Infrastructure.pdf`
- **Version:** Technical report, as printed on p. 1: "Google Technical Report dapper-2010-1, April 2010". Not a peer-reviewed venue. This is the only version; page numbers are the report's own (1 to 14).
- **Cite key:** sigelman2010dapper

```bibtex
@techreport{sigelman2010dapper,
  author      = {Sigelman, Benjamin H. and Barroso, Luiz Andr{\'e} and Burrows, Mike and Stephenson, Pat and Plakal, Manoj and Beaver, Donald and Jaspan, Saul and Shanbhag, Chandan},
  title       = {Dapper, a Large-Scale Distributed Systems Tracing Infrastructure},
  institution = {Google},
  type        = {Google Technical Report},
  number      = {dapper-2010-1},
  month       = apr,
  year        = {2010}
}
```

## Why it matters for our paper (2-4 lines)

Dapper is the paper behind spans, trace ids and the span tree, which OpenTelemetry (our Sock Shop app-level traces) still uses. Its own "lessons learned" say app-level tracing can find *where* time goes but often not *why*, and that kernel-level events would help but are hard to tie to a request (p. 13). That is a direct, citable motivation for our kernel-trace RCA. Use it in the intro and related work, and in the overhead discussion (Dapper samples 1/1024; we trace the kernel fully).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Experience report / system description (tool) |
| Data source | Google production systems, over two years of use (p. 1, p. 5) |
| Scope (country, system, domain) | Google internal online services (web search, AdWords Ads Review, Bigtable, GFS, App Engine) |
| Period | "over two years" up to April 2010 (p. 1, p. 5) |
| Sample size (N, unit) | No single N. Overhead tests on one web search cluster (Table 2, p. 7) and a daemon load test (Table 1, p. 7); usage counts like 200 UI users per weekday (p. 9) |
| Main method | Annotation-based tracing: instrument a few shared libraries (RPC, threading, control flow), propagate trace/span ids, sample traces, collect out-of-band into Bigtable |
| Evaluation (metric, baseline) | Microbenchmarks (ns per span op), daemon CPU %, % change in average latency and throughput vs no tracing, across sampling rates. Plus qualitative case studies. No comparison against other tracers |
| Main finding (one line, with number) | Tracing every request raised average web-search latency by 16.3%; at 1/1024 sampling the effect (-0.20%) is within the 2.5% measurement error (Table 2, p. 7) |

## Section-by-section notes

### Abstract
- Dapper is Google's production tracing system. Goals: low overhead, application-level transparency, ubiquitous deployment (p. 1).
- Two key choices: sampling, and putting instrumentation in "a rather small number of common libraries" (p. 1).
- Main goal of the paper is to report experience, since "Dapper's foremost measure of success has been its usefulness to developer and operations teams" (p. 1). So this is not a controlled evaluation paper.
- Dapper grew from a tracing tool into a platform others built tools on (p. 1).

### 1. Introduction
- Motivating example: universal search fans a query to hundreds of servers and many sub-systems; thousands of machines can serve one query (p. 1).
- An engineer who only sees overall latency "may know there is a problem, but may not be able to guess which service is at fault, nor why" (p. 1). Three reasons: unknown set of services, no expert on every service, and shared machines where "a performance artifact may be due to the behavior of another application" (p. 1). The last one is noisy-neighbour interference, which is exactly what kernel traces see and spans do not.
- Requirements: ubiquitous deployment and continuous monitoring, because unusual behavior is "difficult or impossible to reproduce" (p. 1-2).
- Design goals: low overhead, application-level transparency, scalability; plus data ready for analysis "ideally within a minute" (p. 2).
- Dapper "is not intended to replace all other tools"; its data "often focuses a performance investigation so that other tools can be applied locally" (p. 2). This is the handoff point where host-level tools (like kernel tracing) take over.

### 1.1 Summary of contributions
- Close prior work: Pinpoint, Magpie, X-Trace (p. 2). Those were reported early; Dapper reports after years in production (p. 2).
- Sampling is "necessary for low overhead" and "a sample of just one out of thousands of requests provides sufficient information for many common uses" (p. 2).
- Transparency was easier because Google's environment is homogeneous (p. 2). The authors admit this.

### 2. Distributed Tracing in Dapper
- Figure 1 (p. 2): a request goes through frontend A, middle tiers B and C, backends D and E.
- Two families of solutions: black-box (infer causality statistically from message records) and annotation-based (tag every record with a global id) (p. 3). Black-box is more portable but needs more data; annotation-based needs instrumentation (p. 3).
- Dapper is annotation-based but only instruments shared libraries, so it is "effectively transparent" (p. 3).
- Also traces SMTP sessions, HTTP requests, SQL queries, not only RPC (p. 3).

### 2.1 Trace trees and spans
- A span is a node in the trace tree and "a simple log of timestamped records" (start, end, RPC timing, annotations) (p. 3).
- Each span has a name, span id and parent id; all spans of a trace share a trace id; ids are "probabilistically unique 64-bit integers" (p. 3).
- Typically one span per RPC; each tier adds depth (p. 3).
- RPC spans hold annotations from both client and server, so most spans span two hosts (p. 3).
- Clock skew: they bound server timestamps using the fact that the client sends before the server receives, and the server replies before the client receives (p. 4). They do not synchronize clocks; they only get bounds.

### 2.2 Instrumentation points
- Trace context goes into thread-local storage (p. 4).
- Callbacks in the shared control-flow library carry the creator's trace context, so async paths are followed (p. 4).
- The single RPC framework (C++ and Java) is instrumented to create spans and pass ids (p. 4).
- Implication: anything outside these libraries (raw sockets, custom thread handoffs) is invisible or misattributed.

### 2.3 Annotations
- Developers can add timestamped text annotations (Figure 4, p. 4) and key-value annotations (p. 4).
- Per-span cap on annotation volume to stop "accidental overzealous logging" (p. 4).
- Annotations cannot displace structural span data (p. 4).

### 2.4 Sampling
- Overhead is controlled by "recording only a fraction of all traces" (p. 4). Details in 4.4.

### 2.5 Trace collection
- Three stages (Figure 5, p. 5): spans written to local log files, pulled by per-host daemons and collectors, written to regional Bigtable. One trace = one Bigtable row, one column per span (p. 5).
- Median collection latency is under 15 s. The 98th percentile is bimodal: about 75% of the time under two minutes, the other about 25% "many hours" (p. 5). So the tail of the pipeline itself is bad.

### 2.5.1 Out-of-band trace collection
- They do not send trace data back in RPC responses. Reason 1: traces can have thousands of spans while responses are often under 10 KB, so in-band data "would dwarf the application data and bias the results" (p. 5). Reason 2: in-band assumes perfect nesting, but many middleware systems reply before their own backends finish (p. 5).

### 2.6 Security and privacy considerations
- No RPC payload is logged; only method names (p. 5). Annotations are opt-in.
- Unplanned benefit: checking authentication/encryption use and isolation policies (p. 5).

### 3. Dapper Deployment Status / 3.1 Runtime library
- Core instrumentation is under 1000 lines of C++ and under 800 lines of Java; key-value annotations add 500 lines (p. 5). Small, because it is linked into a huge number of binaries.

### 3.2 Production coverage
- Daemon is in the base machine image, so on "virtually every server" (p. 6).
- They cannot measure the exact fraction of traceable processes, because processes that emit nothing are invisible (p. 6). They "estimate that nearly every Google production process supports tracing" (p. 6). This is an estimate, not a measurement.
- Failure cases: non-standard control-flow primitives, and "when Dapper mistakenly attributes causality to unrelated events" (p. 6).
- 40 C++ and 33 Java applications needed manual propagation, out of "thousands" (p. 6). A few programs use raw TCP sockets or SOAP and are not traced at all (p. 6).
- Tracing was off by default early on. Service owners rarely turn it off; all such cases were reverted after measuring overhead as "immaterial" (p. 6). No numbers given for these audits.

### 3.3 Use of trace annotations
- 70% of spans and 90% of traces have at least one application annotation (p. 6).
- 41 Java and 68 C++ apps added custom annotations (p. 6). Java devs annotate more per span, guessed to be because Java workloads are closer to users (p. 6). This is a guess, not tested.

### 4. Managing Tracing Overhead
- Costs: trace generation, collection, and storage/analysis resources (p. 6).

### 4.1 Trace generation overhead
- Root span create+destroy: 204 ns average; non-root: 176 ns. The 28 ns gap is the cost of making a global trace id (p. 6).
- Annotation on an unsampled span: about 9 ns (a thread-local lookup). On a sampled span, a string annotation: 40 ns (p. 6).
- Measured on a 2.2 GHz x86 server (p. 6). No variance, no number of runs.
- Local disk writes are the most expensive part, but batched and async; still "can have a perceptible impact" at high throughput when all requests are traced (p. 6).

### 4.2 Trace collection overhead
- Table 1 (p. 7): daemon never uses more than 0.3% of one core in an "unrealistically heavy" load test (p. 7). Memory is "within the noise of heap fragmentation" (p. 7).
- Daemon runs at the lowest scheduler priority (p. 7).
- Average span = 426 bytes; trace collection is under 0.01% of production network traffic (p. 7).

### 4.3 Effect on production workloads
- Table 2 (p. 7): web search cluster, average latency and throughput change by sampling rate. See tables section.
- Authors: sampling "is indeed necessary" to avoid latency degradation; penalties below 1/16 are within error; 1/1024 still gives enough data for high-volume services (p. 7).
- Lower sampling also lets data stay longer on local disk before garbage collection (p. 7).

### 4.4 Adaptive sampling
- First production version: uniform 1/1024 for all processes (p. 7).
- Low-traffic services "may miss important events at such low sampling rates" (p. 7). Fix is to target a rate of sampled traces per unit time instead of a probability; the probability used is stored with the trace (p. 7).
- Status: "We are in the process of deploying" (p. 7). So no result for adaptive sampling is reported.

### 4.5 Coping with aggressive sampling
- Sampling can go as low as 0.01% for high-traffic services (p. 7).
- Claim: "If a notable execution pattern surfaces once in such systems, it will surface thousands of times" (p. 8). This holds for frequent patterns only. Rare one-off failures are the case it does not cover.
- Low-volume services (dozens of requests per second) can trace every request (p. 8).

### 4.6 Additional sampling during collection
- More than 1 TB of sampled trace data per day; users want two weeks of retention (p. 8).
- Second sampling stage in the collector: hash the trace id to z in [0,1], keep the span if z is below a coefficient (p. 8). Because it hashes the trace id, whole traces are kept or dropped together (p. 8).
- Runtime rate is set a bit above what storage can take, and the collector coefficient throttles it; one config change adjusts global write rate (p. 8).

### 5. General-Purpose Dapper Tools / 5.1 Depot API (DAPI)
- Three access modes: by trace id, bulk via MapReduce over a time window, and indexed access (p. 8).
- The index costs a lot: its compressed size is "only 26% less than for the actual trace data itself" (p. 8). Host-only index was dropped for lack of use; final composite index is service name, host, timestamp (p. 9).

### 5.1.1 DAPI usage
- 3 persistent apps, 8 on-demand tools, about 15-20 one-off tools (p. 9). The one-off count is uncertain because the Dapper team does not see all of them (p. 9).

### 5.2 The Dapper user interface
- Five-step workflow (Figure 6, p. 9-10): choose service, time window and cost metric; see a table of execution patterns; view the call tree of one pattern; see a latency histogram with example traces per bucket; inspect one trace on a timeline, where RPC spans are split into server time (green) and network time (blue) (p. 9).
- Real-time mode talks directly to per-host daemons; data within seconds, but no system-level diagrams (p. 9).
- About 200 engineers use the UI per weekday; 750-1000 distinct users per week (p. 9).

### 6. Experiences
- They cover the "basis vectors" of use, not every use (p. 9).

### 6.1 Using Dapper during development (Ads Review)
- Performance: found unnecessary serial requests on the critical path (p. 10).
- Correctness: found queries sent to expensive read-write masters instead of replicas (p. 10).
- Understanding: total query cost across Bigtable and other backends (p. 10).
- Testing: a Dapper-based QA step for releases (p. 10).
- Gaps: no interactive search over annotations (needs MapReduce), and hard to join with debug-log systems (p. 10).
- Team "estimates that their latency numbers have improved by two orders of magnitude" (p. 10). This is a self-reported estimate, with no baseline or method.

### 6.1.1 Integration with exception monitoring
- Exception reports carry trace and span ids if the request was sampled, so they link to traces (p. 11). Simple ids make cross-system joins easy (p. 11).

### 6.2 Addressing long tail latency
- "even our best and most experienced engineers routinely guess wrong about the root cause of poor end-to-end performance" (p. 11).
- An engineer built a critical-path library over DAPI traces (p. 11).
- Findings: momentary network degradation on the critical path does not hurt throughput but strongly hurts outlier latency (Figure 7, p. 11); many expensive query patterns came from unintended service interactions (p. 11); slow example queries were built by joining an external logs repository with Dapper via trace id (p. 11).

### 6.3 Inferring service dependencies
- Dependencies change dynamically, so config alone cannot give them (p. 11). The Service Dependencies project uses Dapper plus annotations (e.g. Bigtable table names) via MapReduce to infer job-to-job and job-to-resource dependencies (p. 11).

### 6.4 Network usage of different services
- Network operators could see link health but not which application caused the load (p. 12). A Dapper-based console shows top application-level endpoints of inter-cluster traffic, with the causal trace root; built "in less than 2 weeks" (p. 12).

### 6.5 Layered and shared storage systems
- In layered systems (App Engine on entity store on Bigtable on Chubby and GFS), lower layers cannot tell one heavy user from many (p. 12). Dapper UI can group and rank clients of a shared service by network load or service time (p. 12).

### 6.6 Firefighting with Dapper
- Useful for some, not all, firefighting (p. 12). For high latency or timeouts it can often isolate the bottleneck; in catastrophic failures example traces suffice (p. 12).
- For shared storage spikes, aggregates are needed fast; "until bulk analysis of collected Dapper data can complete within 10 minutes of an event onset, Dapper will not be as useful as it could be" (p. 12).

### 7. Other Lessons Learned
- Positive: many unintended uses (resource accounting, communication-pattern checks, RPC compression analysis), credited to the open API (p. 12). Legacy support needed only a recompile (p. 12).
- **Coalescing effects:** the model assumes work is done for one request at a time. Batching (e.g. coalesced disk writes) blames one traced request for a big unit of work, and only one of several batched requests appears responsible (p. 12).
- **Batch workloads:** designed for online serving; MapReduce needs a different unit of work (p. 13).
- **Finding a root cause:** Dapper finds which part is slow but "is not always sufficient for finding the root causes"; e.g. a request is slow "because other requests were queued ahead of it" (p. 13). Workarounds: annotate queue sizes, or ProfileMe-style paired sampling of overlapping requests (p. 13).
- **Logging kernel-level information:** "Detailed information about kernel-visible events would sometimes be useful in root cause determination" (p. 13). Kernel tools exist but "tying that information to a trace context that resides at user level is difficult to accomplish in a general and unobtrusive manner" (p. 13). Proposed compromise: snapshot a few kernel activity parameters from user level and attach them to the active span (p. 13). No result given.

### 8. Related Work
- Dapper is more useful for performance issues than fault discovery (p. 13).
- Black-box systems (Project5, WAP5, Sherlock) are more transparent but less precise and maybe costlier in inference (p. 13).
- Annotation-heavy: Pip, Webmon. Library/middleware: X-Trace, Pinpoint, Magpie; Dapper is closest to these and uses a global id (p. 13). Magpie dropped global ids for per-application event schemas; authors doubt schemas give transparency in practice (p. 13). X-Trace also records across software layers inside a node; Dapper avoided this for overhead (p. 13).

### 9. Conclusions
- Deployed across "virtually all" Google systems, no app changes for most large workloads, "no noticeable performance impact" (p. 13).
- Claims to be the first article on a large production tracing framework (p. 13).
- Transparency helped by "the somewhat unusual homogeneity of our computing deployment" (p. 13). Design suggests "sufficient conditions" for transparency (p. 14).
- Opening the trace store let others build many more tools (p. 14).

### Acknowledgments and References (p. 14)
- Read. 16 references; nothing affects the notes.

## Tables and figures explained

- **Figure 1 (p. 2), viewed as image:** a request graph with user, frontend A, middle tier B and C, backends D and E, and rpc1-rpc4. It only sets up the example.
- **Figure 2 (p. 3), viewed:** five spans on a time axis (20 to 30 units): Frontend.Request (span 1, no parent), Backend.Call (span 2), Backend.DoSomething (span 3), two Helper.Call spans (4 and 5, parent 3). Shows that a span tree carries both causality (parent ids) and timing. Note what it does not show: what the thread was doing inside a span (on CPU, waiting on a lock, blocked on disk).
- **Figure 3 (p. 3), viewed:** one span (trace id 100, span 5, parent 3) with client events (Start, Client Send, Client Recv, End) and server events (Server Recv, "foo", Server Send). The gap between Client Send and Server Recv is network plus queueing; the span cannot split them further.
- **Figure 4 (p. 4):** code snippet for annotation APIs (TRACEPRINTF in C++, Tracer.record in Java). Not a result.
- **Figure 5 (p. 5), viewed:** pipeline: binaries write log files, Dapper daemon reads them, collectors read from all hosts, write to a Bigtable where each row is a trace id and each column a span; most cells are nil (sparse).
- **Table 1 (p. 7), viewed:** daemon CPU under load test. 25 processes at 10K/sec each: 0.125% of one core; 10 processes at 200K/sec: 0.267%; 50 at 2K/sec: 0.130%. Meaning: cost tracks total data rate more than process count, and even the worst row is about a quarter of one percent of one core. Units of "10K/sec" (spans? bytes?) are not stated. Only three points, no variance.
- **Table 2 (p. 7), viewed:** % change in average latency and throughput by sampling rate on one web search cluster. 1/1: +16.3% latency, -1.48% throughput. 1/2: +9.40%, -0.73%. 1/4: +6.38%, -0.30%. 1/8: +4.12%, -0.23%. 1/16: +2.12%, -0.08%. 1/1024: -0.20%, -0.06%. Stated error: 2.5% latency, 0.15% throughput.
  - What it means: tracing everything costs about one sixth more average latency. Latency cost falls roughly with the sampling fraction. Throughput barely moves (under 1.5% even at full tracing), because the work is mostly async disk writes that add delay more than they use capacity.
  - Note: 1/16 at 2.12% is already inside the 2.5% latency error, and 1/1024 at -0.20% is just noise (tracing cannot make things faster). The text says "less than 1/16" are within error (p. 7); by their own numbers 1/16 itself also is.
  - Only averages. No tail latency (p99), which is what the paper itself says matters most for users (Section 6.2). Only one cluster. Number of repeats not given. "[non-adaptive]" in the caption: adaptive sampling was not measured.
- **Figure 6 (p. 10), viewed:** UI screenshot in 5 panels. Panel 2 table: all calls 40,990,720 with total 139,773,132.8 ms; pattern E is 8.42% of calls but 28.22% of total time and 46.81% of the global 90th-percentile contribution; pattern R is 4.05% of calls and 40.02% of total time. Meaning: a small share of execution patterns carries most of the time, which is why the UI ranks patterns by cost. Panel 4 histogram of latency for pattern E (about 2 ms to 80 ms, log axis) with example traces per bucket. Panel 5 timeline with green (server) and blue (network) bars. These numbers are an example screenshot, not an evaluation.
- **Figure 7 (p. 11), viewed:** % of universal search requests with unusual network lag on their critical path, against end-to-end latency (0 to 1000 ms). Near 0-40 ms it is about 0%; there is a sharp spike to about 48% near 50 ms; it drops to about 20% around 100 ms, then rises fairly steadily to about 80% at 500 ms and about 90-92% at 800-1000 ms, with a dip to about 47% near 390 ms. Meaning: the slower the request, the more likely network lag was on its critical path. This is correlation only. "Unusually high network lag" is not defined, the sample size per bucket is not shown, and the 50 ms spike is not explained.

## Key findings to cite (with page numbers)

- Full tracing (1/1) raised average web search latency by 16.3% and cut throughput by 1.48%; at 1/16 the latency cost was 2.12%; at 1/1024 effects were within error (Table 2, p. 7).
- Root span create/destroy 204 ns, non-root 176 ns; annotation 9 ns unsampled, 40 ns sampled, on a 2.2 GHz x86 server (p. 6).
- Collection daemon under 0.3% of one core; span average 426 bytes; under 0.01% of network traffic (p. 7).
- Default production sampling was 1 in 1024; sometimes as low as 0.01% (p. 7).
- More than 1 TB of sampled trace data per day; two-week retention wanted (p. 8).
- Median collection delay under 15 s; p98 is under two minutes about 75% of the time but "many hours" about 25% of the time (p. 5).
- 70% of spans and 90% of traces carry an application annotation (p. 6).
- 40 C++ and 33 Java apps needed manual context propagation, out of thousands (p. 6).
- Dapper finds where a slowdown is, but not always why; queueing behind other requests is the example (p. 13).
- Kernel-visible events would help root cause, but linking them to a user-level trace context is hard (p. 13).
- Batching/coalescing breaks the one-request-at-a-time model and misattributes work (p. 12).

## Quotable sentences

> "An engineer looking only at the overall latency may know there is a problem, but may not be able to guess which service is at fault, nor why it is behaving poorly." (p. 1)

> "services and machines may be shared simultaneously by many different clients, so a performance artifact may be due to the behavior of another application." (p. 1)

> "We have found that Dapper's system-wide data often focuses a performance investigation so that other tools can be applied locally." (p. 2)

> "even our best and most experienced engineers routinely guess wrong about the root cause of poor end-to-end performance." (p. 11)

> "Dapper is effective in determining which part of a system is experiencing slowdowns, but is not always sufficient for finding the root causes. For example, a request may be slow not because of its own behavior, but because other requests were queued ahead of it." (p. 13)

> "Detailed information about kernel-visible events would sometimes be useful in root cause determination. We have a number of tools capable of tracing or otherwise profiling kernel execution, but tying that information to a trace context that resides at user level is difficult to accomplish in a general and unobtrusive manner." (p. 13)

> "If a notable execution pattern surfaces once in such systems, it will surface thousands of times." (p. 8)

## Methodology weaknesses and things glossed over

- Experience report, not a controlled study. The authors say success is measured by usefulness to teams (p. 1). Most claims (Ads Review "two orders of magnitude", p. 10) are self-reported with no method.
- Overhead (Table 2) uses average latency only, on one cluster, with no repeat count. Tail latency is not reported, though Section 6.2 says the tail is what matters. A tracer can leave the mean flat and still hurt p99.
- Table 2's error bar (2.5%) is large compared with the effects at 1/8 and 1/16, so the "where it becomes negligible" point is fuzzy.
- Table 1 does not state the unit of "Data Rate", and is a synthetic load test.
- Coverage is an estimate ("nearly every") because silent processes are invisible (p. 6). Uncovered paths (raw sockets, non-standard control flow) are exactly the blind spots that matter for RCA.
- The sampling argument ("surfaces thousands of times", p. 8) is about frequent patterns. Rare faults and short incidents can be missed. Adaptive sampling was not yet deployed and has no results (p. 7).
- Clock skew is handled only with send/receive bounds (p. 4). Accuracy of these bounds is not measured.
- Transparency depends on Google's homogeneous stack (p. 2, p. 13). Heterogeneous microservices (many languages, async runtimes, sidecars) would need much more instrumentation work. Sock Shop is like this.
- Figure 7 is correlation; "unusually high network lag" is undefined and bucket counts are hidden.
- No comparison against other tracers or black-box methods.

## Open questions the paper leaves

- How to tie kernel events to a request context without heavy instrumentation (p. 13). Our work partly answers this: we use LTTng kernel traces plus a UST relay of OTel spans as a clock bridge, and blueprints that reason from kernel signals. We do not do per-request attribution in general, so we answer the "why" side, not the full linking problem.
- How to diagnose "slow because something else was queued ahead" (p. 13). Kernel traces show run-queue waits, futex waits, and I/O blocking; several of our blueprints (CPU cap, noisy neighbour, lock contention) target exactly this. Yes, our work can speak to it.
- How to attribute batched/coalesced work (p. 12). Not addressed by us directly; kernel block-layer events could show coalesced writes but not which request caused them.
- Does low sampling miss rare faults? Not measured in the paper. We trace fully during runs, so we avoid this but pay overhead; we could report what a sampled app-level trace would have missed.
- Does fast bulk analysis (under 10 minutes, p. 12) make tracing more useful in firefighting? Our cost/latency numbers for the agent are relevant here.

## How we can use it

- **Related-work sentence (draft):** "Request-level distributed tracing, introduced at scale by Dapper (Sigelman et al., 2010), shows which service a slow request spends its time in, but its authors note it often cannot explain why, for example when a request waits behind others, and that kernel-visible events would help but are hard to link to a user-level trace context. We take the kernel trace as the primary evidence for root-cause analysis."
- **Method to borrow:**
  - Their overhead reporting format (Table 2: % change in latency and throughput, with stated error) is a minimal template. We should do better: report tail latency (p95/p99), repeats, and compare lttng_only vs app tracing.
  - Trace-id hashing to keep or drop whole traces (p. 8) is a clean idea if we ever subsample spans in the dataset.
  - The UI workflow (rank execution patterns by cost, then drill into example traces, p. 9) is close to how an agent could first localise, then explain.
- **Compare with our results:**
  - Dapper samples 1/1024 to keep latency cost under noise; full tracing cost 16.3% average latency (p. 7). Our kernel tracing records everything during a run. We should place our measured LTTng overhead next to this number.
  - Dapper encodes no expert diagnosis knowledge; it is a data platform, and diagnosis is left to engineers who "routinely guess wrong" (p. 11). Our blueprints write that expert knowledge down as procedure plus tools. Dapper is the data layer; blueprints are the reasoning layer.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer: "Why not just use distributed traces?" Answer with p. 13 (root cause not always found; queueing; kernel events wanted) and p. 1 (shared machines, other applications).
  - Reviewer: "Kernel tracing overhead is too high for production." Dapper shows even app-level tracing needs sampling (p. 7). We must report our overhead honestly and discuss sampling or windowed collection as a deployment path. No PLAN.md ids checked; to verify.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link. Dapper's own limits section names the kernel-level gap: kernel events "would sometimes be useful in root cause determination" but linking them to user-level trace context is "difficult" (p. 13). Our StrataTrace setup links them through the OTel-to-LTTng UST relay and shared clocks, and our agent diagnoses from the kernel side.
- What app-level spans see: request path, per-span timing, client vs server vs network split, service dependencies, annotations (p. 3-4, p. 9).
- What they cannot see: why time is spent inside a span (CPU scheduling delay, cgroup throttling, lock waits, disk I/O, page faults), interference from other applications on the same host (p. 1), queueing behind other requests (p. 13), batched work (p. 12), and anything on uninstrumented paths like raw sockets (p. 6). These are the signals our blueprints read from kernel traces.
- Sampling: app-level tracing at Google needed 1/1024 sampling (p. 7). This is a contrast with full kernel tracing per run, and a likely reviewer question on our overhead.
- No link to LLM agents or knowledge encoding; that part is ours.

## To verify

- No DOI or URL is printed in the PDF. A common URL is research.google/pubs (not checked); leave out until verified.
- Whether this report was later published at a peer-reviewed venue: not stated in the PDF. Treat as technical report.
- Units of "Data Rate (per process)" in Table 1 (p. 7) are not stated.
- Our own reviewer-comment ids in PLAN.md were not checked.

## Terms

- Distributed tracing: recording the path and timing of one request as it passes through many services and machines.
- Span: one unit of work in a trace (often one RPC), with a start time, end time, name, and ids.
- Trace id: a random id shared by all spans of one request, used to group them.
- Parent id / root span: the id of the span that caused this one; a root span has no parent and starts the trace.
- Trace tree: the spans of one request linked by parent ids into a tree.
- Annotation: extra timestamped text or key-value data a developer attaches to a span.
- Trace context: the small set of ids (trace id, span id) carried with a request, here in thread-local storage.
- Context propagation: passing the trace context across threads, callbacks and RPCs so spans link up.
- Application-level transparency: tracing works without developers changing their code.
- Black-box tracing: inferring request paths statistically from message logs, without ids in the code.
- Annotation-based tracing: tagging every record with a global id through instrumented code or libraries.
- Sampling rate: the fraction of requests that are traced (for example 1/1024).
- Adaptive sampling: changing the sampling probability per service to hit a target number of traces per second.
- Collection-time sampling: a second sampling step in the collector that keeps or drops whole traces by hashing the trace id.
- Out-of-band collection: sending trace data through a separate channel (local logs plus daemons), not inside RPC replies.
- Clock skew: the difference between clocks on two machines, which makes cross-host timestamps unreliable.
- Critical path: the chain of work in a request that decides its total latency.
- Tail latency: the latency of the slowest requests (for example the 99th percentile), not the average.
- Coalescing: grouping several requests' work into one operation (like one disk write), which confuses per-request attribution.
- Bigtable: Google's sparse, wide-column storage system, used here to store one trace per row.
