# So, you want to trace your distributed system? Key design insights from years of practical experience

## Citation

- **APA:** Sambasivan, R. R., Fonseca, R., Shafer, I., & Ganger, G. R. (2014). *So, you want to trace your distributed system? Key design insights from years of practical experience* (Technical Report CMU-PDL-14-102). Parallel Data Laboratory, Carnegie Mellon University.
- **In-text:** (Sambasivan et al., 2014)
- **PDF:** `research-docs/papers/claude-recommendations/2014_So-You-Want-To-Trace-Your-Distributed-System-Key-Design-Insights-from.pdf`
- **Version:** Technical report (not peer reviewed), April 2014 (p. 1). Page numbers below are **PDF page numbers**. The printed page number in the report is PDF page minus 2 (PDF p. 3 = printed p. 1). I believe a later peer-reviewed version exists (SoCC 2016, "Principled workflow-centric tracing of distributed systems"), but I did not check it. To verify. If we cite the later version, page numbers will differ.
- **Cite key:** sambasivan2014tracing

```bibtex
@techreport{sambasivan2014tracing,
  author      = {Raja R. Sambasivan and Rodrigo Fonseca and Ilari Shafer and Gregory R. Ganger},
  title       = {So, you want to trace your distributed system? Key design insights from years of practical experience},
  institution = {Parallel Data Laboratory, Carnegie Mellon University},
  number      = {CMU-PDL-14-102},
  address     = {Pittsburgh, PA},
  month       = {April},
  year        = {2014}
}
```

## Why it matters for our paper (2–4 lines)

This is the standard "design space" paper for request-level (end-to-end, Dapper/Zipkin/OpenTelemetry-style) tracing. It says plainly what such traces are built to show and what they leave out: contention between requests (only Whodunit tracks it, p. 11), joins and waiting at synchronisation points (Dapper's tree model cannot show joins, p. 19), and anything outside the instrumented code (happens-before "can be incomplete", p. 8). Those gaps are what kernel traces (scheduling, futex, I/O, cgroup throttling) cover. Use it in the intro and related work to say why app traces alone are not enough for our problem families. It also helps explain our own design choices: no sampling, and OTel spans with trace IDs carried along with each request.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Design-space / experience paper (technical report). No new system, no experiments. |
| Data source | Authors' experience building Stardust, X-Trace and tools on Dapper, plus a literature survey of about 15 tracing systems (p. 4, p. 18) |
| Scope (country, system, domain) | Metadata-propagation end-to-end tracing of distributed systems (storage systems, RPC services, web services) |
| Period | About ten years of research up to 2014 (p. 4) |
| Sample size (N, unit) | No dataset. Table 5 compares 11 implementations across 5 use cases (p. 18) |
| Main method | Name four design axes: (1) which causal relationships to keep, (2) how to track them (metadata), (3) how to sample, (4) how to visualize. Then map each use case to good choices (p. 4) |
| Evaluation (metric, baseline) | None quantitative. Qualitative comparison of existing systems against the suggested choices (Table 5, p. 18) |
| Main finding (one line, with number) | Tracing is not "one size fits all". Design choices must match the use case. Example: head-based sampling with submitter causality inflates a 0.1% sampling rate to 65% of trace points after two levels of 32-item aggregation (p. 14). |

## Section-by-section notes

### Abstract
- End-to-end tracing records the workflow of causally related work inside and between the components of a distributed system (p. 1).
- The paper names the key design axes, suggests good choices per use case, and shows where earlier systems fall short (p. 1).
- Claim: building a tracer without understanding these axes "will likely result in infrastructures that are not useful for their intended purposes" (p. 1).

### 1. Introduction
- Motivation: "traditional machine-centric monitoring and tracing mechanisms [32,46] are not effective". They "cannot provide a coherent view of the work done by a distributed service's nodes and dependencies" (p. 3). The references are Ganglia and **strace**. So the paper places per-machine tracing (our kernel-trace world) on the "not enough" side. Note that this is about stitching requests across machines. It is not about whether per-machine data is useful for root cause.
- With sampling, end-to-end tracing costs "less than 1% runtime overhead" (p. 3), citing Stardust‡ and Dapper.
- Use cases: anomaly detection, steady-state diagnosis, profiling, resource attribution (p. 3). Industry: Dapper, HTrace, Zipkin (p. 3).
- Figure 1 (p. 3, viewed): two requests through an app server, table store and distributed filesystem. One request hits the cache. The other fans out to two storage nodes at the same time. A zoom shows latencies between trace points (1 to 3 ms). The point: a trace can carry structure, timing and resource usage, but each use case needs only part of it.
- Origin story (p. 4): their first diagnosis tool (Spectroscope) reused a tracer built for resource attribution (original Stardust). That gave "a very limited tool that incurred high overheads". Reason: such tracers "will not show critical paths in the face of on-demand evictions, may not show synchronization points, and are incompatible with certain forms of sampling" (p. 4).
- The four axes: which causal relationships to keep, how to track them, how to sample, how to visualize (p. 4).
- They claim to be "the first paper to identify these design axes" (p. 4).

### 2. Background
**2.1 Use cases (p. 4–6), Table 1 (p. 5).**
- Anomaly detection: rare workflows, for example at the "99.9th percentile". These differ in structure, latency or resource use (p. 5). Magpie, Pinpoint.
- Diagnosing steady-state problems: problems that affect many requests, "the 50th or 75th percentile", mostly performance. Example: a config change sends requests to different storage nodes (p. 5). Dapper, Pip, Pinpoint, Stardust‡, X-Trace.
- Distributed profiling: find slow components or functions, binned by calling stack (p. 5). Whodunit, Dapper, ETE.
- Resource attribution: "Who should be charged for this piece of work executed deep in the stack?" (p. 5). Quanto, original Stardust.
- Workload modeling: a catch-all, such as Magpie clustering or Stardust what-if queueing models (p. 6).
- Dapper "has proven less useful than initially thought because it cannot be used to detect certain types of anomalies" (p. 5). The source is "personal communication with Google engineers" (ref [35], p. 24), so it is weak evidence.

**2.2 Approaches (p. 6).**
- Metadata propagation: modify components to pass an ID. This is the paper's focus, and they say it is "more scalable and produce[s] more accurate traces" (p. 6). Trace points "resemble log messages" (p. 6).
- Schema-based (ETE, Magpie): developers write join schemas over logs. Not compatible with sampling (p. 6).
- Black-box inference (no code change, e.g. vPath, Aguilera et al., log mining): these "cannot properly attribute causality in the face of asynchronous behaviour (e.g., caching, event-driven systems), concurrency, aggregation, or code-specific design patterns" (p. 6). This matters for us. Kernel-only request reconstruction is a black-box approach and has these limits. Our method does not try to rebuild requests from kernel data. It uses the kernel to look at resources and waits.

**2.3 Anatomy (p. 6–8).** Figure 2 (p. 7, viewed) shows the parts: trace points, causal tracking, sampling decision, optional trace storage, optional trace construction, and the presentation layer.
- Two conceptual questions: which relationships to keep, and which model to express them (p. 6–7).
- Model: a tree is enough for call/reply (RPC) patterns. Used by original X-Trace, Dapper, Whodunit (p. 7). "Trees cannot be used to represent nodes with multiple parents", so they cannot show joins. Revised Stardust and X-Trace moved to DAGs (p. 7).
- Trace points sit in common libraries (RPC) or are added by developers. Binary rewriting or aspect-oriented programming can add them at function boundaries (p. 7).
- Coherent sampling of under 1% of workflows gives under 1% overhead for Stardust‡ and Dapper (p. 7–8).
- Good engineering from Dapper: log records asynchronously into an in-memory circular buffer, "discarding them if the buffer is full", with a separate writer thread. Keep traces for two weeks (p. 8). This is the same design as LTTng ring buffers, including dropping events when the buffer is full.

### 3. Which causal relationships should be preserved?
- The ideal tracer keeps all true causal relationships. That would include "inter-request causal relationships due to resource contention (e.g., for caches) or built-up state" (p. 8).
- In practice tracers use Lamport's happens-before. It is both "too indiscriminate and incomplete". It is incomplete "because it is impossible to know all channels of influence, which can be outside of the system" (p. 8).
- Tracers cut the graph down with assumptions. For example, memory protection lets them drop edges between processes. They also track only developer-placed trace points (p. 8). So by design, anything that crosses process boundaries without a message (shared CPU, shared disk, page cache, cgroup limits) is outside the trace.
- Tracking everything costs too much: "even the most efficient software taint-tracking mechanisms yield a 2x to 8x slowdown" (p. 8).

**3.1 Intra-request slices (p. 9–11).**
- Latent work (for example, dirty data in a write-back cache) can be charged to the request that submitted it, or to the request that later triggers it (p. 9).
- Submitter-preserving slice (3.1.1, p. 9): links deep work back to the original client. Best for resource attribution. Figure 3 left: request two's trace shows only the eviction's latency, not its work.
- Trigger-preserving slice (3.1.2, p. 10): a request's trace shows everything on its critical path, including another client's latent work. Traces "always end with a client reply". This should be used for diagnosis ("Why is this request so slow?") (p. 10). Switching to it was "perhaps the most important change" from Stardust to Stardust‡ (p. 10).
- Figure 3 (p. 10, viewed): two write requests. Submitter view: request one has a "1min" gap and then evict/disk write/block persisted (10 µs steps). Request two shows a 30 µs gap. Trigger view: the evict work (green, dotted) sits inside request two between cache write and insert block, with 5 µs edges. The "1min" is an artifact of measuring between trace points (p. 10).
- Keeping both slices (3.1.3, p. 10) answers "Who was responsible for evicting my client's cached data?" and "Which clients tend to interfere with each other most?". That is noisy-neighbour diagnosis.
- Structure (3.1.4, p. 10–11): keeping forks and concurrency lets you diagnose too much or too little parallelism. Keeping joins lets you find "excessive waiting at synchronization points" and critical paths (p. 11).
- Table 2 (p. 9): anomaly detection and steady-state diagnosis need the trigger slice plus forks/joins. Profiling can use either slice and no structure. Resource attribution needs the submitter slice. Workload modeling depends on the goal.

**3.2 Inter-request slices (p. 11).**
- Contention-preserving slice: links requests holding a lock to requests waiting for it. "Can help explain unexpected performance slowdowns or timeouts. Only Whodunit [9] preserves this slice." (p. 11)
- Read-after-write slice: a request depends on data written by another request (p. 11).
- This is the key "what app-level tracing misses" point for us. Mainstream tracers (Dapper, Zipkin, and by extension OTel) do not record contention between requests. Our lock/futex, CPU-cap and noisy-neighbour blueprints read exactly this from kernel events.

### 4. How should causal relationships be tracked?
- Metadata is "threaded" with workflows, often stored in thread-local variables, and propagated across threads, caches and components in common libraries (p. 11). They argue systems should be designed to propagate "reasonably generic metadata" (p. 11).
- Forks and joins need extra "structural trace points" (p. 11).
- 4.1 Metadata types (p. 11–13). Three criteria: size, brittleness when data is lost, and whether traces are available right away without a construction step.
  - Static fixed-width: one 64-bit workflow ID. Ordering relies on external clues: clocks, send/receive points, thread IDs. Brittle if clues are lost, for example "if thread IDs are lost or are not available" (p. 12). Pip, Pinpoint, Quanto.
  - Dynamic fixed-width: ID plus one logical clock that changes at each trace point. Brittle: one lost record means the two fragments around it cannot be ordered (p. 12). X-Trace.
  - Hybrid (Dapper, Stardust): external clock inside a component, logical clocks between components (p. 12).
  - Dynamic variable-width: interval-tree clocks, or even carrying records in the metadata. Resilient and gives traces right away, but large. "No existing tracing infrastructure uses vector clocks or interval-tree clocks" (p. 13). Whodunit carries function names (p. 13).
- Table 3 (p. 12, viewed as image because the check marks were lost in text): Static: constant size only. Dynamic fixed-width: constant size only. Hybrid: resilience "—" (partial) and constant size. Dynamic variable-width: resilient and immediate, but not constant size. All rows: use cases "All".
- 4.2 Forks/joins (p. 13): one-to-many and many-to-one trace points with thread IDs or logical-clock values. Mann et al. learn join points by comparing many Dapper traces (p. 13).

### 5. How should sampling be used to reduce overhead?
- Sampling is "the most important technique" for limiting overhead (p. 13).
- Key overhead numbers, cited from Dapper: logging every trace point (asynchronously) costs "1.5% throughput and 16% response time overhead" on a web-search workload. Sampling 0.01% cuts this to 0.20% response time and 0.06% throughput (p. 13). Meaning: full-fidelity request tracing is not free even with async logging. 16% latency overhead is large. This is useful context when a reviewer asks about the overhead of our full, unsampled kernel traces.
- Three schemes (p. 13–15):
  - Head-based coherent: decide at request start and propagate the decision. Simple and common (p. 14). With submitter causality it inflates. 0.1% of workflows becomes 3.2% of trace points after aggregating 32 items, and 65% after two such levels (p. 14). Their real case: Ursa Minor had a 32-item aggregating cache near the entry point. "a sampling rate of 10%, meaning that 97% all trace points executed after this aggregation were always sampled" (p. 15). I checked the math: 1 - 0.999^32 ≈ 3.15%, 1 - 0.968^32 ≈ 65%, 1 - 0.9^32 ≈ 97%. The numbers hold if each aggregated item is sampled independently.
  - Tail-based coherent: decide at request end, so it can keep only anomalous (slow) requests. It must buffer all records until then, which is "not always feasible". So most tracers do not use it (p. 15).
  - Hybrid: head-based plus per-node circular buffers sized for p50/p75 latency. You can go back and grab requests that fail fast, but this "is not sufficient for performance anomalies (e.g., requests that take a very long time to execute)" (p. 15).
  - Unitary: sample single trace points with no coherence. No full traces. Fine for attribution (p. 15).
- Rates in use: "often between 0.01% and 10%" (p. 15). Small workloads get few samples. Dapper's adaptive rate (e.g., "500 trace points/second or 100 workflows/second") risks "biased results when the captured data is used for statistical purposes" (p. 15).
- Figure 4 (p. 14, viewed): four panels over a cache that aggregates five blocks. Head-based/submitter: one orange (sampled) input forces the whole aggregator path to be sampled. Tail-based: everything is cached (green) until the decision is propagated back. Unitary: isolated sampled points. Head-based/trigger: only the aggregator's own decision matters, so all its points are discarded (black) when it is not sampled.

### 6. How should traces be visualized?
- Bad visualizations push developers to other tools (p. 15–16). Visualization is a key open challenge in diagnosis (Oliner et al., p. 16).
- Gantt charts (Dapper, ETE): show one trace. Concurrency is visible as overlap. Forks and joins must be inferred. Dapper subtracts server time to show network time (p. 16).
- Flow graphs (Stardust‡, X-Trace‡): DAGs. Precise forks, joins and concurrency. They can merge requests with the same workflow (p. 16).
- Call/focus graphs (Dapper): no concurrency, forks or joins. They can show infeasible paths when merging different workflows (p. 16–17).
- CCTs (Whodunit): every root-to-leaf path is real. Good for profiling summaries (p. 17).
- Table 4 (p. 16) and Figure 5 (p. 17, viewed): Gantt = forks/joins/concurrency inferred, many same flows Y, different flows N. Flow graphs = Y/Y/Y, same Y, different N. Call & focus graphs = N/N/N, Y, Y (with infeasible paths). CCTs = N/N/N, Y, Y. These visualizations have been used for traces "up to a few hundred trace points" (p. 16). Figure 5 shows the same a/b/c/d/e example in each form. The call graph has an infeasible a→b→c→d path.
- Pip uses an "expectation language" instead of pictures. "Formal user studies are required to compare" them. The authors did not do any (p. 16).

### 7. Putting it all together
- 7.1 Suggested choices (p. 17–19), Table 5 (p. 18, viewed):
  - Most use cases: hybrid fixed-width metadata (S/DF). Use head-based coherent sampling when it is enough. Tail-based "subsumes the former" (p. 17–18).
  - Anomaly detection: tail-based coherent sampling, trigger slice, forks/joins yes, S/DF, flow graphs (p. 18).
  - Steady-state diagnosis: same, but head-based sampling is fine, "since, even with low sampling rates, it is unlikely that problems will go unnoticed" (p. 19).
  - Distributed profiling: unitary sampling, either slice, no structure, dynamic variable-width metadata, CCTs (p. 19).
  - Resource attribution: unitary sampling, submitter slice, DV metadata, no visualization. DAG model still needed (p. 19).
  - Workload modeling: depends. Flow graphs or CCTs (p. 19).
- 7.2 Existing systems vs suggestions (p. 19–20):
  - Magpie and Pinpoint do no sampling, so they catch every anomaly "but also means they cannot scale" (p. 19).
  - Dapper "cannot preserve joins because it uses a tree" (p. 19). Table 5 lists Dapper as "Forks/conc.", not "Yes".
  - Pip and focus graphs are "best used when developers already have a component-of-interest in mind, not for problem-localization tasks" (p. 20).
  - Stardust‡ and X-Trace‡ "independently converged to use almost the same design choices" (p. 20).
  - Resource attribution systems do not sample and "hence cannot scale" (p. 20).

### 8. Challenges & opportunities
- 8.1 Collection (p. 20–21): head-based sampling scales but "will not capture rare bugs". Tail-based is relevant but does not scale. Ideas they suggest: drop a request's records as soon as it is judged uninteresting, or collect low-resolution traces and raise resolution on interest. Both need research on which attributes decide this (p. 20).
- Interpretability (p. 20): the people who instrument are not the people who read traces. In a user study, the authors "had to manually translate the trace-point names" for general experts (p. 20). They call for research on good instrumentation practice, and on automatic and on-the-fly instrumentation "(e.g., as in DTrace [8])" (p. 20). This links to our blueprints. A blueprint is a written guide that turns raw kernel event names into a diagnosis an agent can follow.
- Integration of different tracers (Dapper, Stardust, X-Trace, Zipkin, Tracelytics) for true end-to-end traces. Points to the Open Provenance Model (p. 20–21). (OpenTelemetry later took this role. That is my note, not the paper's.)
- 8.2 Visualization (p. 21): HDFS traces have "1,000s of trace points" per trace, and Graphviz cannot show them. Users struggled with "100s of trace points" (p. 21). They need summaries, levels of detail, and interactivity. Our kernel traces have millions of events per run (2.3M in the gate run, per project notes). So the scale problem is much worse for us. That is one reason we give the LLM tools that summarise, not raw events.
- 8.3 Analysis (p. 21): many use cases remain. Longitudinal comparison across traces (Spectroscope) "is not sufficient". Suggests graph kernels and frequent-subgraph mining (p. 21).

### 9. Conclusion
- Choices decide usefulness. The paper gives guidance and open questions (p. 21).

### References (p. 22–25)
- 53 references. Note [35] (Dapper's limits) and [36] are "personal communication" (p. 24), not published evidence.

## Tables and figures explained

- **Figure 1 (p. 3):** Shows what a trace is. Two requests, one served from cache and one fanning out to two storage nodes at once. Latencies between trace points are 1 to 3 ms. There are no results, only a concept.
- **Table 1 (p. 5):** Use case to systems. Main point: each system is good for a few use cases, not all.
- **Figure 2 (p. 7):** Parts of a tracer. It is useful as a checklist to describe our own pipeline: OTel trace points, trace ID propagation, no sampling, collector to spans.jsonl, our own construction and analysis.
- **Table 2 (p. 9):** Slice per use case. Diagnosis = trigger slice + forks/joins/concurrency.
- **Figure 3 (p. 10):** The same two writes seen two ways. In the trigger view, request two's trace includes the eviction of request one's data (evict, disk write, block persisted, 10 µs each). In the submitter view, request two shows only an unexplained 30 µs gap. Meaning: with the wrong slice, the cause of a slow request is hidden inside a gap. The same thing happens in OTel spans when the time goes into CPU-run-queue waits or futex waits that no span records. A kernel trace fills that gap.
- **Table 3 (p. 12):** Metadata types vs resilience, immediacy and size. Only dynamic variable-width is resilient and immediate, and it is the only one without constant size. Hybrid is a middle point.
- **Figure 4 (p. 14):** Visual proof of sampling inflation. One sampled input to an aggregating cache forces the whole downstream path to be sampled when you use the submitter slice.
- **Sampling math (p. 14–15):** 0.1% → 3.2% → 65% across two levels of 32-item aggregation. 10% → 97% in Ursa Minor. Meaning: head-based sampling can give almost no overhead saving in systems with batching or caching. These are worked examples, not measurements across systems.
- **Table 4 / Figure 5 (p. 16–17):** Visualization tradeoffs. Only flow graphs show forks, joins and concurrency precisely. Only CCTs and call graphs summarise different workflows, and call graphs can show paths that never happened.
- **Table 5 (p. 18):** Suggested choices vs 11 systems. Systems that are good at a use case mostly match the suggestions. This is the authors' own qualitative ordering, with no score.

## Key findings to cite (with page numbers)

- Machine-centric monitoring and tracing (Ganglia, strace) "cannot provide a coherent view of the work done by a distributed service's nodes and dependencies" (p. 3).
- Sampled end-to-end tracing costs under 1% runtime overhead (Stardust‡, Dapper) (p. 3, p. 7–8).
- Unsampled (all trace points) Dapper costs 1.5% throughput and 16% response time. At 0.01% sampling it costs 0.06% and 0.20% (p. 13).
- Happens-before is "incomplete because it is impossible to know all channels of influence, which can be outside of the system" (p. 8).
- Taint tracking of all causality costs a 2x to 8x slowdown (p. 8).
- Only Whodunit preserves contention between requests (lock holders vs waiters) (p. 11).
- Trigger causality should be preserved for diagnosis. Switching to it was the most important Stardust change (p. 10).
- Dapper cannot preserve joins because it uses a tree model (p. 19).
- Black-box inference cannot attribute causality under async behaviour, concurrency or aggregation (p. 6).
- Head-based sampling plus submitter causality: 0.1% → 65% of trace points after two 32-item aggregations. In Ursa Minor, 10% → 97% (p. 14–15).
- Circular-buffer hybrid sampling "is not sufficient for performance anomalies" (p. 15).
- Visualizations have been used for traces of "up to a few hundred trace points" (p. 16). HDFS traces reach thousands (p. 21).

## Quotable sentences

> "traditional machine-centric monitoring and tracing mechanisms [32,46] are not effective. In particular, they cannot provide a coherent view of the work done by a distributed service's nodes and dependencies." (p. 3)

> "It can be incomplete because it is impossible to know all channels of influence, which can be outside of the system [12]." (p. 8)

> "Preserving causality between requests holding a resource lock and those waiting for it can help explain unexpected performance slowdowns or timeouts. Only Whodunit [9] preserves this slice." (p. 11)

> "trigger causality should be preserved for diagnosis tasks, which often involve answering questions of the form 'Why is this request so slow?'" (p. 10)

> "these approaches cannot properly attribute causality in the face of asynchronous behaviour (e.g., caching, event-driven systems), concurrency, aggregation, or code-specific design patterns" (p. 6)

> "In many cases, the developers responsible for instrumenting a distributed system are not the same as those tasked with using the resulting traces." (p. 20)

## Methodology weaknesses and things glossed over

- No experiments. All claims come from experience and from the cited systems. The overhead numbers are all quoted from Dapper and Stardust, not measured here. A tech report, not peer reviewed.
- Authors built two of the systems they rank (Stardust, X-Trace). Table 5's "ordered by similarity to our suggestions" is subjective, and their own revised systems match the suggestions best. There is possible self-confirmation.
- Key evidence is anecdotal. "Dapper has proven less useful than initially thought" rests on personal communication (p. 5, ref [35]).
- Sampling inflation math assumes independent sampling of aggregated items. The paper gives no derivation and no measurements beyond one Ursa Minor anecdote (p. 14–15).
- Machine-level resources are treated only as something to attribute (resource attribution) or as noise. The paper does not ask how per-host kernel signals (scheduler, I/O, locks) could explain the gaps in a trace. Contention is named as a slice (p. 11) and then left alone. It is not in Table 5's axes.
- Visualization claims have no user-study support. The authors say this themselves (p. 16).
- Age: 2014, before OpenTelemetry, containers and service meshes. Some points (tree vs DAG, integration of tracers) are now partly solved by OTel span links and a shared standard. Others (no contention slice, no joins in tree views) still hold.

## Open questions the paper leaves

- How do you capture inter-request contention cheaply at scale? Our kernel traces get it from sched_switch, futex and cgroup events without app changes. Our blueprint results on lock and CPU-cap problems are partial evidence.
- Which trace attributes decide that a request is "uninteresting" and can be dropped early (p. 20)? We do not sample, so we cannot answer this directly.
- How do you make traces readable for people who did not instrument them (p. 20)? Our blueprints plus an LLM agent are one answer. We can test it: agent with vs without a blueprint.
- How do you summarise traces with thousands of points (p. 21)? Ours have millions of events. Our tools-as-summaries design is one answer. We should not claim it is a general solution.
- Can graph methods compare traces over time (p. 21)? Not our focus.

## How we can use it

- **Related-work sentence (draft):** "Request-level tracing records the causal path of each request, but by design it keeps only some causal relationships. Sambasivan et al. (2014) note that mainstream tracers do not record contention between requests, and that happens-before tracking misses influences outside the instrumented code. Kernel traces record exactly these shared-resource waits, which is why we use them for root-cause analysis."
- **Method to borrow:**
  - Their four axes (relationships, tracking, sampling, visualization) as a short checklist to describe our trace setup in the dataset section. Our answers: OTel spans with W3C trace-context IDs (static fixed-width ID plus parent span IDs, roughly Dapper's hybrid model, to verify against OTel docs). No sampling (we keep every span and every kernel event in the profile). Kernel events have no request ID. Clock anchors are used for alignment.
  - The trigger vs submitter idea when we describe blueprints for latent work (page cache writeback, dirty pages, GC). For example, an fsync stall in one request may be caused by another request's dirty pages. That is "trigger" causality, visible only in the kernel.
- **Compare with our results:**
  - Their overhead numbers: unsampled Dapper costs 16% response time and sampled costs under 1% (p. 13). These give a frame for reporting our LTTng overhead. Our setup records everything, so a reviewer will compare our overhead to the "under 1%" figure.
  - Their 2014 limit of "a few hundred trace points" for human reading (p. 16) vs our millions of kernel events per run. This supports tool-based summarising before the LLM sees anything.
- **Weakness or reviewer comment of ours it helps fix:**
  - A reviewer may ask why not just use app traces (OTel). Answer: app traces record the request path, but not contention between requests or influences outside the code (p. 8, p. 11). Our CPU-cap, noisy-neighbour, lock and I/O problems live there.
  - A reviewer may say that kernel traces have no request causality. This paper (p. 6) agrees that black-box inference fails under async behaviour and aggregation. So we should not claim per-request causality from kernel data. We should describe kernel data as resource and wait evidence, linked to services by container/cgroup and time, not by request.
  - A reviewer may say that we trace everything with no sampling, so the cost is unrealistic. This paper shows that sampling choices interact with what you can diagnose (tail vs head, p. 15). Rare anomalies need everything or tail-based sampling. We need our own overhead number and should state the gap honestly.
  - (No PLAN.md ids checked. To verify which reviewer ids apply.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- What app-level (request) tracing misses, according to this paper:
  - Contention between requests (lock holders vs waiters). Only Whodunit records it (p. 11). Kernel futex and sched_switch events record it for every process.
  - Influences outside the instrumented code: "channels of influence, which can be outside of the system" (p. 8). For example, CPU throttling, run-queue delay, disk queueing, memory pressure, and other tenants. The kernel sees these.
  - Joins and waiting at synchronisation points, when the tracer uses a tree model such as Dapper (p. 11, p. 19). A gap between spans can be shown, but not explained.
  - Latent work done in a request's critical path for someone else (Figure 3, p. 10). In span data it looks like an unexplained gap. In kernel data it shows up as writeback or I/O by another task.
  - Anything that was never sampled (head-based sampling misses rare anomalies, p. 20). We avoid this by keeping all spans.
- Design choices relevant to our setup:
  - Async logging to an in-memory circular buffer, dropping records when full (p. 8). This is the same as LTTng's ring buffers. Dropped events are a known risk we should report (lost-event counts).
  - Ordering across machines without synced clocks uses send/receive pairs (p. 12). Our single-host setup uses clock anchors (realtime/monotonic/boottime) and the OTel-to-LTTng UST relay as a bridge. That avoids the cross-host problem, but it means our results are single-host.
  - Their call for "on the fly re-instrumentation (e.g., as in DTrace)" (p. 20) is about dynamic tracing (eBPF/bpftrace today). This is a possible future-work link for blueprints that ask for extra events.
- Agentic RCA: there is no direct link (the paper is from 2014). Its interpretability challenge (p. 20) is the gap our blueprints fill. They are written expert knowledge that turns raw trace events into a diagnosis procedure.

## To verify

- Whether a later peer-reviewed version exists (I believe SoCC 2016, "Principled workflow-centric tracing of distributed systems"). If we cite it, check the venue, pages and DOI.
- Whether the report has a DOI or a stable CMU PDL URL. None is printed in the PDF.
- How OTel trace context maps to their metadata types (my "roughly hybrid/static" reading is not from the paper).
- Which PLAN.md reviewer ids this paper addresses.

## Terms

- End-to-end tracing: recording the full path of work for one request (or other workflow) across all components of a distributed system.
- Workflow-centric tracing: same as end-to-end tracing. The trace follows a request, not a single machine.
- Machine-centric tracing: tracing that records what happens on one machine (for example strace or kernel tracing), without linking it to requests on other machines.
- Trace point: a marker in code that writes a record (location, time, metadata) when a request passes it.
- Metadata propagation: passing an ID (and sometimes a logical clock) along with a request so that records from different components can be joined.
- Happens-before relation: Lamport's rule that event a may have influenced event b if a came before b through the same process or a message. It is an approximation of true causality.
- Submitter-preserving slice: charging deferred work (for example a cache flush) to the request that originally created it.
- Trigger-preserving slice: charging deferred work to the request that forced it to run, so each trace shows everything on its critical path.
- Contention-preserving slice: recording links between requests that hold a shared resource (such as a lock) and requests waiting for it.
- Latent work: work created by one request but done later, for example dirty data written to disk on eviction.
- Fork / join: the points where work splits into parallel branches and where it waits for those branches to finish.
- Critical path: the chain of dependent steps that decides how long a request takes end to end.
- Coherent sampling: keeping all or none of the trace points of a request, so full traces can be built.
- Head-based sampling: deciding at the start of a request whether to keep its trace.
- Tail-based sampling: deciding at the end of a request (for example, keep only slow ones). This needs buffering until then.
- Unitary sampling: sampling single trace points independently. This does not give full traces.
- Sampling inflation: when one sampled input to an aggregating step forces many more trace points to be sampled than the base rate.
- Static / dynamic / variable-width metadata: whether the propagated ID stays fixed, changes at each trace point (logical clock), or grows in size.
- Interval-tree clock: a logical clock that can grow and shrink with the number of active threads and can tell whether two events are concurrent.
- Black-box inference: rebuilding request paths from logs or timings without changing the code. It struggles with async work and concurrency.
- Flow graph: a DAG picture of a request that shows forks, joins and concurrency precisely.
- Calling context tree (CCT): a tree that merges many requests' call stacks, where every root-to-leaf path really happened.
- Gantt chart (swimlane): a timeline with one bar per span or sub-request, used for single traces.
- Resource attribution: charging resource use deep in the system (CPU, disk) to the client that caused it.
