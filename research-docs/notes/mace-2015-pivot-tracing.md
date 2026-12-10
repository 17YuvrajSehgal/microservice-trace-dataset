# Pivot Tracing: dynamic causal monitoring for distributed systems

## Citation

- **APA:** Mace, J., Roelke, R., & Fonseca, R. (2015). Pivot Tracing: Dynamic causal monitoring for distributed systems. In *SOSP'15* (pp. 378–393). ACM. https://doi.org/10.1145/2815400.2815415
- **In-text:** (Mace et al., 2015)
- **PDF:** `research-docs/papers/claude-recommendations/2815400.2815415.pdf`
- **Version:** published (ACM, SOSP'15, October 4–7, 2015, Monterey, CA; DOI printed on p. 378). Page numbers below are the printed proceedings pages 378–393 (PDF page n = printed page 377 + n).
- **Cite key:** mace2015pivot

First author confirmed: Jonathan Mace (Brown University), with Ryan Roelke and Rodrigo Fonseca (p. 378).

```bibtex
@inproceedings{mace2015pivot,
  author    = {Mace, Jonathan and Roelke, Ryan and Fonseca, Rodrigo},
  title     = {Pivot Tracing: Dynamic Causal Monitoring for Distributed Systems},
  booktitle = {SOSP'15},
  year      = {2015},
  pages     = {378--393},
  publisher = {ACM},
  doi       = {10.1145/2815400.2815415}
}
```

## Why it matters for our paper (2–4 lines)

It is the classic argument against "record everything up front": what gets recorded is fixed a priori, so you trade recall against overhead (p. 378, 381). It answers with targeted, query-driven dynamic instrumentation plus causal context. Our method does the opposite: always-on full kernel tracing, then targeted analysis after the fact by blueprint tools. Use it in related work and in the discussion of why we record a full kernel profile, and as a reviewer threat ("why not trace only what the query needs?").

## At a glance

| Item | Detail |
| --- | --- |
| Type | method + tool (systems paper) |
| Data source | Application-level tracepoints (Java methods) woven at runtime; no kernel events |
| Scope (country, system, domain) | Hadoop stack: HDFS, HBase, MapReduce, YARN (Java) |
| Period | not stated; Apache issues accessed Feb–Mar 2015 (p. 390–392) |
| Sample size (N, unit) | One 8-machine cluster; 2 detailed case studies + 2 replicated ones; 1 overhead benchmark with 4 request types |
| Main method | Dynamic instrumentation (Javassist bytecode rewriting) + "baggage" causal metadata propagation, queried with a LINQ-like language whose key operator is the happened-before join |
| Evaluation (metric, baseline) | Case-study diagnosis (qualitative); latency overhead vs unmodified HDFS (Table 5); baggage API microbenchmarks (Fig. 10) |
| Main finding (one line, with number) | Cross-component causal queries are possible at runtime with at most 0.3% overhead when enabled but idle, and up to 14.3–15.9% on short CPU-bound requests with heavy queries or 60-tuple baggage (p. 389) |

## Section-by-section notes

### Abstract

Logs, counters and metrics have two limits: what is recorded is defined a priori, and data is component- or machine-centric, so events across boundaries are hard to correlate (p. 378). Pivot Tracing combines dynamic instrumentation with a new relational operator, the happened-before join. Prototype in Java on HDFS, HBase, MapReduce, YARN. Claims: finds software bugs, misconfiguration, limping hardware; dynamic, extensible, cross-tier, low overhead (p. 378).

### 1. Introduction

- ML and static analysis improve logs but still carry "an inherent tradeoff between recall and overhead, as what gets logged must be defined a priori" (p. 378).
- DTrace and Fay can pick tracepoints at runtime but cannot correlate events across address spaces or OS instances, because they cannot propagate context across those boundaries (p. 378).
- Key contribution: the happened-before join, based on Lamport's happened-before relation. Queries can group and filter events by properties of any event that causally preceded them (p. 378).
- Joins are evaluated inline during request execution by carrying partial query state in the request ("baggage"), not globally (p. 379).
- Name comes from spreadsheet pivot tables; meant for both one-off interactive queries and standing monitoring queries; "truly no overhead when disabled" (p. 379).
- Four contributions: the operator; an optimization strategy; a Java prototype; evaluation on real problems (p. 379).

### 2. Motivation

**2.1 Pivot Tracing in action.** 8 machines running HBase, MapReduce and direct HDFS clients. Six client workloads (FSread4m, FSread64m, Hget, Hscan, MRsort10g, MRsort100g) (p. 379).
- Q1 reproduces the built-in per-DataNode read metric by hooking `DataNodeMetrics.incrBytesRead` and grouping by host (p. 379).
- Q2 adds `Join cl In First(ClientProtocols) On cl -> incr` so HDFS disk bytes get grouped by the high-level client process name. HDFS alone cannot see this, because it only knows its direct client (p. 379).
- Fig. 1c applies the same idea to Java `FileInputStream`/`FileOutputStream` to get a per-host, per-phase pivot table (p. 379–380).
- Out-of-the-box metrics cannot answer these questions; metrics are ad hoc per system (HDFS sums bytes, HBase reports ops/s) (p. 380).

**2.2 Overview.** Needs two mechanisms: dynamic code injection and causal metadata propagation (p. 380). Tracepoints are like AOP pointcuts, defined by an expert, and form the "vocabulary for queries" (p. 380–381). Queries compile to "advice", which agents install at tracepoints. Baggage carries packed tuples along the execution path. Emitted tuples are aggregated locally and streamed to the user over a message bus (Fig. 2, p. 380).

**2.3 Challenges.**
- "One size does not fit all": the needed information is often not in logs. Many Apache JIRA issues ask for new metrics or breakdowns and stay unresolved due to developer pushback or inertia (p. 381).
- Always-on cost example: HBase SchemaMetrics cost all users about 10% overhead (p. 381). HBase docs warn that its metric volume can overwhelm Ganglia (p. 381).
- "Needle-in-a-haystack": more recorded data needs long system familiarity to use (p. 381).
- DTrace, Fay, SystemTap are dynamic but side-effect free, so probes cannot share information across address spaces (Fay) or OS instances (DTrace) (p. 381).
- Crossing boundaries: root cause and symptom appear in different processes, machines, tiers (HBASE-4145, MESOS-1949 quotes) (p. 381).
- End-to-end tracers (Dapper, HTrace, Zipkin) record traces for offline analysis, so they still face the "what to record" problem (p. 381).

### 3. Design

Goals: (1) configure and install monitoring at runtime, (2) low overhead to allow "always on" monitoring, (3) capture causality across processes and applications (p. 381).
- **Tracepoints:** locations in code; export named variables plus defaults (host, timestamp, pid, process name, tracepoint definition) (p. 382).
- **Query language:** From, Union, Where, Select, aggregation (Count, Sum, Max, Min, Average), GroupBy, temporal filters (MostRecent, MostRecentN, First, FirstN), and the happened-before join (Table 1, p. 382).
- **Happened-before join:** a → b if a causally preceded b *within the same request*. Footnote: this misses cross-request influence (e.g. one request slowing another) "but could be extended if necessary" (p. 382). Fig. 3 gives a worked example of which tuple pairs each join produces.
- Only happened-before joins are optimized; general equijoins are not (p. 382).
- **Advice:** small instruction set: Observe, Unpack, Filter, Pack, Emit (Table 2, p. 383). No jumps or recursion, so advice always terminates (p. 383). Q2 compiles to A1 (observe + pack-first procName) and A2 (unpack procName, observe delta, emit SUM) (p. 383, Fig. 4).
- Weaving = load advice code, configure the tracepoint to call it, activate it everywhere (Fig. 5, p. 383).

### 4. Pivot Tracing Optimizations

- Naive happened-before join = global equijoin / θ-join after collecting all tuples, as in Magpie's temporal joins; expensive (p. 383, Fig. 6a).
- Baggage: per-request tuple container carried across threads, apps, machines, so the join is done in place (Fig. 6b, p. 383–384).
- Process-level pre-aggregation: Q2 drops from about 600 tuples/s to 6 tuples/s per DataNode (p. 384). That is a 100x cut in reporting traffic.
- Query rewrites push projection, selection, aggregation toward the source tracepoint to shrink baggage (Table 3, p. 384).
- Baggage size is not bounded; authors compare it to a database full-table scan risk and say in practice queries only propagate aggregates, first or most-recent tuples (p. 384). A fallback plan (emit everything, keep only causal IDs like X-Trace/Dapper) and an "explain" query are proposed but not built ("could") (p. 384).

### 5. Implementation

- Agent thread in every process; gets instructions over pub/sub; publishes partial results every 1 s by default (p. 384).
- Dynamic instrumentation via `java.lang.instrument` and Javassist; tracepoints at method entry, exit, exception, or line number; AspectJ-like patterns; boot-classpath agent for JDK classes (p. 384–385).
- "Zero-probe effect": untouched methods until advice is woven (p. 385).
- Baggage in thread-locals, lazily (de)serialized with protocol buffers; cost only for modified baggage at boundaries (p. 385). API in Table 4.
- **Developers must add baggage propagation** across thread, process and async boundaries (p. 385).
- Branch/rejoin handled with interval tree clocks so tuples from one branch are invisible to the other until they rejoin (p. 385).

### 6. Evaluation

Setup: four Hadoop systems instrumented. One-time changes: 50–200 lines of manual code per system, plus AspectJ rules for Thread, Runnable, Callable, Queue, and manually extended RPC protocol definitions (p. 386).

**6.1 HDFS replica selection bug.** 96 stress clients, 8 DataNodes + 1 NameNode; 8 cores, 16 GB RAM, 1 Gbit NIC each; closed-loop random 8 kB reads over 10,000 files of 128 MB, replication 3 (p. 386).
- Symptom: clients on hosts A and D slower (Fig. 8a); network skewed (Fig. 8b).
- Q3: DataNode request rate per host: host A about 150 ops/s vs host H about 25 ops/s (p. 386), a 6x skew.
- Q4: clients read files uniformly (Fig. 8d). Q5: replicas spread near-uniformly (Fig. 8e). Q6: clients still favor some DataNodes; 39% local reads explain the diagonal (p. 387). Q7 (three-way causal join, filtered to non-local reads): host A always chosen when it holds a replica, then D, etc. (Fig. 8g, p. 388).
- Root cause: client takes the first location and NameNode does not shuffle rack-local replicas. Already reported and fixed as HDFS-6268 (p. 386, 388).
- Note: the diagnosis is a human-driven sequence of 5 queries, each chosen from the previous result.

**6.2 End-to-end latency.** Q8 measures receive-to-response latency with MostRecent; Q9 averages per job (p. 388).
- Real incident: faulty cable dropped one link from 1 Gbit to 100 Mbit (network limplock). HBase requests showed spikes (Fig. 9a). Per-component decomposition of slow requests (>30 s) vs average pointed to time blocked on the network in the DataNode on host B (Fig. 9b, Fig. 9c) (p. 388).
- Also replicated: rogue GC in HBase RegionServers (from VScope [93]) and NameNode overloaded by exclusive write locking (from Retro [67]) (p. 388). No figures or numbers for these two.

**6.3 Overheads.**
- Empty baggage = 0 bytes. Largest in the paper: Q7, 4 tuples, about 137 bytes per request (p. 388).
- Benchmarks HiBench, YCSB, DFSIO, NNBench: "no significant performance change" because they bottleneck on disk or network (p. 388). No numbers given.
- CPU-bound HDFS stress test, five settings (Table 5, p. 389): see the table section.
- JVM HotSwap needs Java debug mode; HotSpot full-speed debugging is said to be good enough to leave on (p. 389). Reloading a class costs about 100 ms once (p. 389).

### 7. Related Work

- Dynamic instrumentation follows AOP and extends DTrace, Fay, SystemTap with cross-boundary causality (p. 389).
- Happened-before join is a θ-join with a happened-before condition, and a special case of graph path queries, but evaluated at runtime instead of offline (p. 389).
- Baggage is not strictly necessary: Magpie infers causality after the fact if start/end and send/receive events can be matched. "For any Pivot Tracing query with happened-before join there is an equivalent query that explicitly encodes causal boundaries and uses only temporal joins", but it needs global evaluation (p. 389). This is the key point for us: offline reconstruction from a full trace is equivalent in power, just costlier.
- VScope defers to 500 MB of debug logs with 99.1% overhead (p. 390). Sampling controls overhead but "risks missing important information about rare but interesting events" (p. 390).

### 8. Discussion

- Not a replacement for logs in security auditing, forensics, debugging (p. 390).
- Several queries could be on by default; automatic problem detection and exploration is left to future work (p. 390).
- Without dynamic instrumentation, hard-coded tracepoints still work, but cost at least a conditional check when inactive (p. 390).
- Systems without baggage fall back to DTrace/Fay-like behaviour. "Kernel-level execution context propagation [36, 40, 82] can provide language-independent access to baggage variables" (p. 390).
- Advice is not guaranteed side-effect free; security analysis out of scope (p. 390).
- Only 8 nodes evaluated; a 200-node run with constant-size baggage showed "negligible" impact (no data) (p. 390). Advice-level sampling is future work.
- Idea: integrate happened-before join with Fay or DTrace (p. 390).

### 9. Conclusion

Claims to be "the first monitoring system to combine dynamic instrumentation and causal tracing" (p. 390).

## Tables and figures explained

All result figures and tables were viewed as page images (Fig. 1, 2, 8, 9, 10, Table 5).

- **Fig. 1 (p. 380):** (a) total HDFS throughput per host stays around 100–150 MB/s over 15 min. (b) the same bytes split by client app: MRsort100g and Hscan take most bandwidth; FSread64m bursts early. (c) sparkline pivot table of disk read/write per host and per MapReduce phase (HDFS, Map, Shuffle, Reduce). Point: the same raw counter can be cut by a dimension that only exists in another process.
- **Fig. 8 (p. 387):** (a) clients A and D run at about 55–62 req/s vs about 75 for the others (read from graph). (c) DataNode rate per host ranges from about 150 ops/s (A) to about 25 (H) (text, p. 386). (d) read distributions look the same for all clients. (e) replica locations near uniform. (f) strong diagonal (local reads) plus clear off-diagonal favourites. (g) a near-triangular matrix: a strict global order of preference. The triangle is the visual proof of the static-ordering bug.
- **Fig. 9 (p. 388):** (a) most HBase requests under about 60 s, but a band of spikes at 120–240 s. (b) read from the graph: an average request is about 27 s total; a slow request (>30 s) is about 58 s, and most of the extra time is "DN Blocked". (c) host B network flat at about 100 Mbit/s while others peak at 400–700 Mbit/s and settle near 150. Decomposing slow vs average requests by component is the key step.
- **Fig. 10 (p. 389):** baggage microbenchmarks with 8-byte tuples. Costs are flat up to about 8 tuples, then grow. At 256 tuples: pack about 4.5 µs, unpack about 0.9 µs, serialize about 13 µs, deserialize about 20 µs. At the paper's real sizes (1–4 tuples) all costs are below about 1 µs. So the per-request cost is tiny unless baggage grows large.
- **Table 5 (p. 389):** latency overhead vs unmodified HDFS, for 4 CPU-bound requests.

| Setting | Read8k | Open | Create | Rename |
| --- | --- | --- | --- | --- |
| Enabled, no queries | 0.3% | 0.3% | <0.1% | 0.2% |
| Baggage 1 tuple | 0.8% | 0.4% | 0.6% | 0.8% |
| Baggage 60 tuples (~1 kB) | 0.82% | 15.9% | 8.6% | 4.1% |
| Queries §6.1 | 1.5% | 4.0% | 6.0% | 0.3% |
| Queries §6.2 | 1.9% | 14.3% | 8.2% | 5.5% |

  What it means: idle cost is near zero. Cost scales with how much work the queries do per request and how short the request is. Open is a single metadata lookup, so fixed per-request work weighs heavily (15.9% and 14.3%). Read8k does real I/O and stays under 2%. Rename triggers no §6.1 advice (0.3%) but does trigger §6.2 latency advice (5.5%), which shows cost is paid only where advice runs (p. 389). These are percentages of end-to-end latency; absolute latencies, run counts and variance are not given.

## Key findings to cite (with page numbers)

- Pre-defined logging/metrics force a "tradeoff between recall and overhead" (p. 378).
- HBase SchemaMetrics impose about 10% overhead on all users whether useful or not (p. 381).
- Process-level aggregation cut Q2 traffic from about 600 to 6 tuples/s per DataNode (p. 384).
- Each Hadoop system needed 50–200 lines of manual change for baggage propagation (p. 386).
- HDFS replica bug: host A about 150 ops/s vs host H about 25 ops/s; 39% local reads (p. 386–387).
- Largest baggage: 4 tuples, about 137 bytes per request (p. 388).
- Overhead enabled but idle: at most 0.3%; worst case 15.9% (Open, 60-tuple baggage) and 14.3% (Open, §6.2 queries) (p. 389).
- Class reload with woven advice: about 100 ms one-time (p. 389).
- VScope's debug logs: 500 MB, 99.1% overhead (p. 390).
- Any happened-before join query has an equivalent offline temporal-join query over explicit causal boundaries, at the cost of global evaluation (p. 389).

## Quotable sentences

> "what gets recorded is defined a priori, at development or deployment time, and the information is captured in a component- or machine-centric way" (p. 378)

> "Pivot Tracing queries impose truly no overhead when disabled and utilize dynamic instrumentation for runtime installation." (p. 379)

> "while causal tracing enables coherent sampling [84, 87] which controls overheads, sampling risks missing important information about rare but interesting events." (p. 390)

> "for any Pivot Tracing query with happened-before join there is an equivalent query that explicitly encodes causal boundaries and uses only temporal joins. However, such a query could not take advantage of the optimizations outlined in this paper, and necessitates global evaluation." (p. 389)

> "Kernel-level execution context propagation [36, 40, 82] can provide language-independent access to baggage variables." (p. 390)

> "We leave it to future work to explore the use of Pivot Tracing for automatic problem detection and exploration." (p. 390)

## Methodology weaknesses and things glossed over

- **You must know where to look first.** Dynamic tracing only records what a query asks for. Every case study is driven by a human expert who already suspects the area and writes the next query. A problem that happened before the query was installed, or in a place nobody thought of, is not captured. The paper never measures this "first-occurrence" gap. This is the main reason a reviewer could accept our always-on approach.
- **Developer effort is real.** 50–200 lines per system plus manual RPC protocol edits (p. 386); "zero instrumentation" applies only to tracepoints, not to baggage. Polyglot or closed-source components are not covered.
- **No kernel visibility.** All tracepoints are Java methods. Scheduler delay, page faults, I/O wait, softirq, cgroup throttling are invisible unless a JVM method happens to wrap them. The limplock case was found at the "DN Blocked" app level plus machine network counters, not by OS-level cause.
- **Overhead evaluation is thin.** One cluster, 4 request types, percentages only; no absolute latency, no number of runs, no variance, no confidence intervals (Table 5, p. 389). The "no significant change" for HiBench/YCSB/DFSIO gives no numbers (p. 388). The 200-node claim has no data (p. 390).
- **Java debug mode cost** is described as small but not shown separately (p. 389).
- **Case studies are anecdotal.** 2 detailed + 2 "replicated" with no figures; no count of problems tried, no failures reported, no comparison of time-to-diagnosis vs logs or DTrace. "Effective" is not quantified.
- **Unbounded baggage** risk is acknowledged; the fallback query plan and the "explain" estimator are proposed, not implemented (p. 384).
- **Within-request causality only** (footnote, p. 382). Contention between requests (noisy neighbour, lock contention, resource interference) is exactly the case the operator does not model directly; they needed per-component latency decomposition to reach it.
- **Side effects and security** of advice are out of scope (p. 390).

## Open questions the paper leaves

- How often is the needed tracepoint not yet installed when a transient problem first occurs? Our always-on kernel traces capture first occurrences; we could report how many of our problems would be missed by a query installed only after the symptom.
- Can happened-before reasoning be done offline from kernel events alone (Magpie-style reconstruction from send/receive, wakeup, futex events)? Our blueprint tools partly do this (e.g. wakeup chains). We could state the equivalence argument from p. 389 to justify offline analysis.
- How should cross-request causality (interference) be modelled? Our cgroup, noisy-neighbour, lock blueprints address it at the kernel level.
- Automatic problem detection and exploration is explicitly future work (p. 390). An LLM agent choosing which analysis to run is one answer; our agent + selector is close to an automated version of the human "next query" loop in §6.1.
- Integrating happened-before join with DTrace/Fay (kernel-level) is left open (p. 390). eBPF now makes this more practical; not something our paper does.

## How we can use it

- **Related-work sentence (draft):** "Pivot Tracing (Mace et al., 2015) avoids the recall–overhead trade-off of pre-defined logs by installing instrumentation at runtime and joining events by happened-before through propagated request context. It needs an operator to know which query to install, and it sees only application-level tracepoints. We instead record a fixed, full kernel profile on every run and move the targeting to analysis time: each blueprint is the expert's query, encoded as tools over the stored trace."
- **Method to borrow:** (1) the slow-vs-average per-component latency decomposition of Fig. 9b as a pattern for a latency blueprint report; (2) Table 5 format for our tracing-overhead table: idle tracer, tracer with full profile, per request type; but add absolute values, run counts and variance, which Pivot Tracing lacks; (3) the "pivot" framing (metric at one place, grouped by a dimension from another place) as a way to explain cross-layer joins between kernel events and UST/OTel spans.
- **Compare with our results:** their idle cost is ≤0.3% and their heavy-query cost reaches 14–16% on short CPU-bound requests (p. 389). Our full kernel profile cost must be reported against this scale. If our LTTng overhead is higher, argue it buys first-occurrence capture and no code changes in the application; if similar, say so.
- **Weakness or reviewer comment of ours it helps fix:** a reviewer may ask "why always-on full kernel tracing instead of targeted, dynamic tracing?" Answer with this paper's own limits: needs prior knowledge of where to look (p. 380–381), sampling and targeting miss rare events (p. 390), developer changes are needed for context propagation (p. 386), and offline evaluation is equivalent in power to the online join (p. 389). Threat it raises against us: storage and overhead of full traces, and the "needle-in-a-haystack" problem of too much data (p. 381); our blueprints are the answer to the haystack, and we must show overhead numbers. PLAN.md ids: to verify (not checked).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Always-on full vs targeted tracing.** Pivot Tracing is the strongest argument for targeted tracing: zero cost when off, pay only for what you ask (p. 379, 385). Its cost is that the question must be known before the data exists. Our design accepts the cost of always-on kernel tracing so that the question can be asked later, by an agent, over a stored trace. The paper itself gives the bridge: offline temporal joins are equivalent to its online happened-before join, just evaluated globally (p. 389). That sentence is a citable justification for offline causal analysis of stored kernel traces.
- **Kernel context propagation.** The paper names kernel-level context propagation as a language-independent way to carry baggage (p. 390). In our setting, the kernel already sees every thread and socket; matching send/receive and wakeup events gives causal links without application changes.
- **Agentic RCA.** §6.1 is a human doing iterative hypothesis testing: each query narrows the cause. That loop is what our agent does with blueprint tools. Pivot Tracing leaves "automatic problem detection and exploration" to future work (p. 390).
- **Expert knowledge encoding.** Tracepoints are defined by "someone with knowledge of the system" and form the "vocabulary for queries" (p. 380–381). That is expert knowledge as reusable probes and queries. Our blueprints go further: they encode the full diagnosis procedure (mechanism, signal, decision rule, limits), not only where to probe.
- **Modality.** Application tracepoints + machine counters only. No logs used as input, no kernel traces.
- **Evaluation contrast.** No labelled problem set, no baselines, no repeats, no held-out data. Our 79 problems / 1079 labelled runs and frozen test protocol are a clear step beyond this style of case-study evaluation.

## To verify

- Full proceedings title (e.g. "Proceedings of the 25th Symposium on Operating Systems Principles") and publisher location are not printed in full in the PDF; only "SOSP'15, October 4–7, 2015, Monterey, CA" and ACM ISBN 978-1-4503-3834-9/15/10 (p. 378).
- Whether an extended journal version of this paper exists (I'm not sure; not stated in the PDF).
- Figure-read values (Fig. 8a client rates, Fig. 9b bar lengths, Fig. 10 endpoint values) are estimated from the plots, not stated in the text.
- PLAN.md reviewer ids for the "why not targeted tracing" threat.

## Terms

- Dynamic instrumentation: adding probe code to a running program at runtime, without rebuilding or restarting it (like DTrace or bpftrace).
- Happened-before relation: Lamport's rule that event a "happened before" event b if a could have caused b, for example earlier in the same thread or a message send before its receive.
- Happened-before join: a query operator that pairs an event with earlier events that causally led to it within the same request.
- Baggage: a small container of key data that travels with a request across threads, processes and machines, so later code can read what earlier code recorded.
- Causal metadata propagation: passing request identifiers or context along every hop of a request so events can be linked to the request later.
- Tracepoint (in Pivot Tracing): a named place in the program code (method entry, exit, line) where probe code can be attached.
- Advice: the small compiled program that runs at a tracepoint when a query is active (term from aspect-oriented programming).
- Weaving: inserting advice code into a program's methods, here by rewriting Java bytecode at runtime.
- Aspect-oriented programming (AOP): a programming style where extra behaviour (like logging) is added at matching code points ("pointcuts") without editing those points by hand.
- Temporal join: joining events by time and explicit IDs after collection, instead of by causal context carried with the request.
- θ-join (theta-join): a database join that pairs rows from two tables when a general condition between them is true.
- Interval tree clock: a logical clock that can split and merge IDs when an execution branches and rejoins, used to keep track of which branch saw which data.
- Limplock / limpware: hardware that still works but far slower than normal (e.g. a 1 Gbit link running at 100 Mbit), which can slow a whole cluster.
- Zero-probe effect: no runtime cost at all from a tracepoint until something is attached to it.
- Coherent sampling: tracing only a sample of requests, but keeping all events of each sampled request, to cut overhead.
