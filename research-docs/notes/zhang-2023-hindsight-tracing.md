# Hindsight: retroactive sampling for edge-case distributed traces

## Citation

- **APA:** Zhang, L., Anand, V., Xie, Z., Vigfusson, Y., & Mace, J. (2023). The benefit of hindsight: Tracing edge-cases in distributed systems. *{venue to verify}*.
- **In-text:** (Zhang et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_The-Benefit-of-Hindsight-Tracing-Edge-Cases-in-Distributed-Systems.pdf`
- **Version:** Author version. The PDF has no venue header, no page range and no DOI printed (p. 1). The year 2023 comes from the file name only. It is widely cited as a USENIX NSDI 2023 paper, but that is not printed in this PDF, so treat it as "to verify". Page numbers here are the PDF's own 1 to 18 and may differ from the proceedings.
- **Cite key:** zhang2023hindsight

```bibtex
@inproceedings{zhang2023hindsight,
  author    = {Zhang, Lei and Anand, Vaastav and Xie, Zhiqiang and Vigfusson, Ymir and Mace, Jonathan},
  title     = {The Benefit of Hindsight: Tracing Edge-Cases in Distributed Systems},
  booktitle = {},
  year      = {2023},
  pages     = {},
  doi       = {}
}
```

## Why it matters for our paper (2–4 lines)

It is the main reference for "record everything cheaply in memory, keep only what a trigger asks for". Our runs record the full kernel trace (LTTng) to disk for the whole run, which is the "trace everything, ingest everything" corner that this paper says is too costly in production. Use it in the discussion / threats section to answer "how would this run in production?": LTTng's in-memory ring buffers with snapshot-on-trigger are the kernel version of Hindsight's retroactive sampling. It also gives us vocabulary (event horizon, trigger, coherence, lateral traces).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Systems / tool paper (design + implementation + evaluation) |
| Data source | Own experiments: MicroBricks benchmark with a 93-service topology derived from the Alibaba microservice trace dataset; DeathStar Social Network (DSB); HDFS; microbenchmarks (p. 8) |
| Scope (country, system, domain) | Application-level distributed tracing (OpenTelemetry, Jaeger, X-Trace) in microservices and HDFS. No kernel data (p. 12) |
| Period | Not stated (web references accessed April 2022, p. 14) |
| Sample size (N, unit) | Load sweeps up to 14k r/s (p. 9), 28k r/s (p. 9), ~71k r/s (p. 11); microbenchmarks ≈10–50 million traces per 1-minute run (p. 11). Number of repeats not given ("multiple times", p. 9) |
| Main method | Retroactive sampling: every request writes trace data into a local shared-memory buffer pool; nothing is sent unless a trigger fires; a coordinator follows "breadcrumbs" to collect the trace slice from every machine the request visited (p. 4–8) |
| Evaluation (metric, baseline) | Latency–throughput curves, % coherent edge-case traces captured, network bandwidth, CPU cores, API latency in ns. Baselines: no tracing, Jaeger 1% (and 10%) head sampling, Jaeger tail sampling (async and sync) (p. 8–11) |
| Main finding (one line, with number) | Tracing 100% of requests, Hindsight keeps peak throughput within <3.5% of no tracing and captures 99–100% of edge-case traces at all loads, while tail sampling falls to 28% coherent edge cases at 3,000 r/s (p. 9) |

## Section-by-section notes

### Abstract

- The problem is a trade-off: head sampling is cheap but misses rare requests; tail sampling catches them but costs a lot (p. 1).
- Scope is limited on purpose: edge cases "with symptoms that can be programmatically detected" (high tail latency, errors, bottlenecked queues) (p. 1).
- Analogy: a car dash-cam that saves the last hour of footage after a jolt (p. 1).
- Claims: millions of r/s, nanosecond-level overhead to generate data, GB/s per node, works with existing tracing systems (p. 1). Note: "millions of requests per second" is not directly shown in any figure. The largest end-to-end load is ~71k r/s (p. 11); the microbenchmark is 10–50 million traces per minute (p. 11), which is roughly 0.2–0.8 million per second.

### 1. Introduction

- Edge-case troubleshooting (rare, outlier behaviour like tail latency) needs coverage of all requests (p. 1).
- Production tracers sample as little as 0.001% of traces (p. 1).
- Key idea: "generate all trace data but only collect useful data through a retrieval mechanism" (p. 1).
- Retroactive sampling "reports the same volume of trace data as other sampling methods, but ensures that edge-case traces are not missed" (p. 1).
- Design splits a data plane (write into fast local memory) from control logic (indexing, coordination, triggers) (p. 1).
- Evaluated on DSB, HDFS, an Alibaba-derived benchmark and microbenchmarks; integrated with OpenTelemetry and X-Trace (p. 2).

### 2. Motivation

**2.1 Edge-case troubleshooting (p. 2).** Three use cases used through the paper:
- UC1 error diagnosis: rare errors whose symptom shows far from the cause.
- UC2 tail-latency troubleshooting: p99 spikes in a metric; the developer needs to find which service or code path.
- UC3 temporal provenance: a slow request R may not be the culprit; the culprit is another request that filled a shared queue. You need "lateral traces" of the related requests.

**2.2 Distributed tracing (p. 2–3).** Standard design (Fig. 1): traceId plus a sampled flag propagate with the request; client libraries "eagerly" send spans to backend collectors; the backend joins spans by traceId.
- Scale: each traced Facebook request makes several MB of trace data, about 1 billion traces per day (p. 3).
- Coherence: a partial trace has "limited value in diagnosis" (p. 3). So sampling is per whole trace.
- Head sampling: decide at the start. Jaeger default 0.1%; some production systems 0.001% (p. 3).
- Tail sampling: trace everything, decide at the backend before storage. Saves storage only; still pays generation and ingestion (p. 3).

**2.3 Edge-case troubleshooting troubles (p. 3–4).**
- Head sampling at 0.1% gives a trace of the problem with probability 0.1% (p. 3). For UC3 the chance that all requests in a queue are traced is "vanishing" (p. 3).
- Tail sampling costs: 2× throughput reduction with OpenTelemetry tail sampling; up to 200 MB/s per node of network; one chatty RPC server can overwhelm a collector; needs ~100× the collector capacity of 1% head sampling (p. 4).
- Commercial tail-sampling ingestion limits: <350 kB/s per host, <34 spans/s per host, <6 MB/s per collector (p. 4). After that, vendors fall back to head sampling or drop spans.

### 3. Approach (p. 4–5)

Four insights, each giving one design rule:
1. Generating trace data is cheap; ingesting it is expensive. Support: Intel PT gives 100–200 MB/s per core at 5–15% overhead; Android method tracing <1 ns per tracepoint and <3% overhead (p. 4). Rule: nodes generate all data, ingest none by default.
2. Symptoms are local and easy to detect even when root causes are not (p. 4). Rule: applications embed triggers. Detection is decoupled from collection.
3. Triggers are local, but trace data is spread over many machines (p. 4). Rule: requests leave "breadcrumbs" so a trigger can reach all machines.
4. Trace data must expire. The time between writing data and overwriting it is the "event horizon". They argue tens of seconds is enough because triggers spread in milliseconds to seconds (p. 4–5). Rule: triggers are best effort.

### 4. Design (p. 5–6)

- Walkthrough (Fig. 2, p. 5): traceId propagation; tracepoint API writes locally; a per-machine agent indexes metadata by traceId, does not inspect data, evicts old traces; app calls trigger(traceId); local agent tells a central coordinator; coordinator follows breadcrumbs recursively; each agent sends its slice asynchronously to the backend.
- Compatible with head sampling (fire a trigger immediately when sampled) and with tail sampling backends (p. 5).
- 4.1 Coherence (p. 5–6): eviction is per whole trace; breadcrumb traversal takes "a few milliseconds"; under overload, all agents use the same priority from consistent hashing of traceId, so they drop the same traces; weighted fair sharing across trigger types so a spammy trigger does not starve rare ones.
- 4.2 Data management (p. 6): the hot path is app to local agent. Data plane: shared-memory pool of buffers; each buffer belongs to one traceId at a time; a trace can be split over non-contiguous buffers. Control plane: agent only touches metadata via two shared-memory queues.
- 4.3 Triggers (p. 6): autotrigger library on percentiles, categories, exceptions. All existing tail-sampling policies can be expressed as autotriggers. Lateral traces: a trigger can name a group of related traceIds (e.g. the previous N requests through a queue), collected atomically. Tail sampling cannot do this because collectors shard by traceId (p. 6).

### 5. Implementation (p. 6–8)

- Client library ≈4 KLOC of C; agent and coordinator ≈5.5 KLOC of Go (p. 6).
- Buffers default 32 kB in a fixed-size pre-allocated pool (p. 6).
- Client API (Table 1, p. 7): begin, tracepoint, breadcrumb, serialize, end, trigger(traceId, triggerId, lateralTraceIds...).
- tracepoint writes to a thread-local buffer without locks. If no free buffer exists, the client writes to a "null buffer" that is discarded (p. 7). So data loss is silent at the client side.
- Autotriggers (Table 2, p. 7): PercentileTrigger(p), CategoryTrigger(f), ExceptionTrigger, TriggerSet(T,N) (adds the last N traceIds as lateral traces).
- Fired triggers also propagate with the request, like the sampled flag (p. 7).
- Agent evicts least-recently-used untriggered traces when the index passes 80% of pool capacity (p. 7).
- Local triggers are rate-limited per triggerId; remote triggers are not (p. 8).
- Overload: weighted fair queueing over reporting queues; drop lowest-priority traces by consistent hash; max-min fairness across trigger types (p. 8).

### 6. Evaluation (p. 8–12)

Setup (p. 8): HDFS (≈300 LOC JNI Java client), DSB Social Network, and MicroBricks (≈3 KLOC C++ gRPC benchmark with topologies from the Alibaba trace dataset). Baselines: OpenTelemetry with Jaeger, 1% head sampling unless said otherwise, and tail sampling.

Summary claims (p. 8): <3.5% end-to-end latency/throughput impact when tracing 100% of requests and generating >200 MB/s per node; up to 55 GB/s write throughput. Note: the 55 GB/s figure does not appear again in §6; Fig. 7 right reaches about 35–40 GB/s (p. 12). I could not find where 55 GB/s comes from.

**6.1 Overheads vs edge cases (p. 8–9).** 93-service Alibaba topology, 544-core private cluster (10 × 48-core 1.5 TB plus 4 × 16-core 256 GB machines), one container per service. 1% of requests are randomly marked as edge cases at completion. Results in Fig. 3 (see below).

**6.2 Scalability and overload (p. 9–10).** Load up to 28k r/s; three triggers fire at 0.1%, 1% and 50% (the 50% one is "faulty"); collector bandwidth capped at 1 MB/s per agent to force a backlog. Results in Fig. 4.

**6.3 Case studies (p. 10–11).**
- UC1: DSB on 13 CloudLab c6320 nodes, 300 r/s (max ≈350 r/s, footnote p. 10); exceptions injected at 1–10%; collector limited to ~1% or ~5% of total trace data.
- UC2: PercentileTrigger at p99, p95, p90; 10% of requests injected with 20–30 ms extra latency.
- UC3: HDFS on 10 machines; QueueTrigger = TriggerSet + PercentileTrigger, captures the last N = 10 dequeued requests when 99.99th-percentile queue latency is seen; closed-loop 8 kB reads, 10 concurrent; a burst of 10 expensive createfile requests injected at ~21 s.

**6.4 Performance (p. 11–12).** End-to-end overhead on a 2-service topology with no compute (Fig. 6); API microbenchmarks (Table 3); buffer-size trade-off (Fig. 7).

### 7. Discussion (p. 12–13)

- 7.1 Failures: if the app crashes, the agent still holds the shared-memory pool, so traces survive (p. 12). If the agent crashes, recovery is not implemented, and breadcrumb traversal breaks at that node; fix proposed: carry the last N breadcrumbs (p. 12). Kernel or hardware crashes lose the data (p. 12).
- 7.2 Cross-layer tracing: distributed tracing only sees what the app sees. Cross-layer and lower-layer problems are "an open research problem" (p. 12). Hindsight only persists traces for symptoms visible at the application level; short network congestion is not detected unless it becomes an SLO violation (p. 13). Cross-layer integration is their "ongoing work" (p. 13).
- 7.3 Event horizon depends on pool size, data rate, and delay from request end to trigger (p. 13). If too short, fall back to head/tail sampling. A "trace percentage" knob (default 100%) can lower the share of requests traced; 50% halves the data rate and doubles the horizon (p. 13). The global horizon is set by the shortest horizon of any process on the request path (p. 13). Fixed-size pool chosen to bound memory (p. 13). One agent per process in their setup; a machine-wide pool is possible but not built (p. 13).
- 7.4 Tail sampling also has an event horizon: the collector waits (30 s default in OpenTelemetry) for all spans and can run out of memory (p. 13). Tail sampling decisions for one trace cannot affect other traces (p. 13).

### 8. Related work (p. 13–14)

- Distributed tracing uses: anomalous request structure, steady-state change, workload modelling, contention (p. 13).
- Logging: log pipelines are not request-aware and handle less data (Chukwa 10 kB/s per node; Splunk 330 kB/s per node; CloudWatch 5 MB/s per log stream) (p. 14). Trace detail usually exceeds debug-level logs because head sampling lets teams instrument finely (p. 14).
- Network provenance (ExSPAN, SNP, SyNDB, SPP, Zeno-style temporal provenance) is similar in spirit but tracks packet metadata (p. 14).

### 9. Conclusion (p. 14)

Shifts the question from mechanism ("how to collect traces") to policy ("what traces should be collected") (p. 14).

### References and appendices

References on p. 14–18. There are no appendices.

## Tables and figures explained

- **Fig. 1 (p. 3) and Fig. 2 (p. 5):** architecture diagrams (standard eager tracing vs Hindsight lifecycle). No results. Read from text; Fig. 2 page rendered but these are diagrams only.
- **Fig. 3 (p. 9), viewed as image.** 93-service topology, 1% edge cases. Three panels share the x-axis (offered load, 0–14k r/s).
  - (a) Latency (log scale): Hindsight and 1% head sit on the No Tracing curve until ~12k r/s. Jaeger Tail breaks near ~10–11k r/s (text: 14% lower peak throughput). Jaeger Tail Sync breaks near ~8k r/s (text: 42% lower peak throughput).
  - (b) % coherent edge-case traces: Hindsight flat at ~100% to the end. Jaeger Tail drops fast: 71% at 2k r/s, 28% at 3k r/s, and near 0 after (p. 9). At peak, 98.8% of captured tail traces are incoherent, so it captures fewer edge cases per second (1.44/s) than 1% head sampling (1.64/s) (p. 9). Head sampling sits at ~1% (close to 0 on the plot).
  - (c) Bandwidth (log scale): Hindsight up to 2.6 MB/s, head 1.4 MB/s, tail 78 MB/s, tail sync 72.2 MB/s (p. 9).
  - Meaning: Hindsight costs about 2× the network of 1% head sampling but ~30× less than tail sampling, and it is the only option that keeps full edge-case coverage under load. The tail-sampling collapse is partly a property of the specific Jaeger/OTel setup and collector count (see weaknesses).
  - Small text mismatch: the text says Fig. 3b plots percentage, but then quotes rates in traces per second (p. 9).
- **Fig. 4 (p. 9), viewed as image.**
  - (a) Under a spammy 50% trigger and a 1 MB/s per-agent cap, the 0.1% and 1% triggers keep ~100% coherent capture at all loads; the 50% trigger falls from ~100% to below 20% as load rises to ~25k r/s. Total ≈2,000 coherent traces per second (p. 10). Meaning: the fair-sharing design protects rare triggers from noisy ones.
  - (b) Event horizon with small pools: 10 MB pool → 58% coherence at 500 ms delay, <20% at 600 ms; 100 MB pool → >90% up to 3 s, <20% by 6.4 s (p. 10). The drop is a cliff, not a slope. Default 1 GB pool is claimed to give ~1 minute horizon (p. 10), but 1 GB was not plotted here.
  - (c) Breadcrumb traversal time vs number of agents in the trace: under 13 ms at ~0.1k triggers/s; up to 86 ms under 4k–12k triggers/s; grows sub-linearly with trace size (p. 10). Meaning: collection latency (≤100 ms) is far below the event horizon (seconds to a minute).
- **Fig. 5 (p. 10), viewed as image.**
  - (a) UC1: errors per 30 s window rise to ~750; Hindsight with a 5% cap collects ~400 per window (flat at the cap), with 1% cap ~50; head sampling near 0. When errors are below the cap, Hindsight gets all of them (p. 10).
  - (b) UC2: CDFs of latency of captured requests. Head sampling's CDF equals "All" requests; Hindsight's CDF sits right of the p99/p95/p90 threshold lines. Meaning: triggers really select the slow tail. No numeric precision/recall is given.
  - (c) UC3: HDFS NameNode queue latency spikes to ~500 ms around 22 s; trigger captured the 10 prior requests, including the culprit. Totals: all 10 expensive requests sampled, plus 8 unrelated requests before the first expensive one, plus 9 extra read8k requests (p. 11). It also caught GC-caused spikes (p. 11). Meaning: about 27 lateral traces to find 10 culprits; a single demo run, no repeats.
- **Fig. 6 (p. 11), viewed as image.** 2-service topology, no compute, so tracing overhead is exaggerated on purpose. Peak throughput: No Tracing 71.0k r/s, Jaeger 1% head 70.2k, Hindsight 70.4k (−0.9%), Jaeger tail 41.4k (−41.7%) (p. 11). Hindsight writes 330 MB/s of trace data at peak with a 5.2 s event horizon, using 0.3 CPU cores in total for agents, coordinator and collector; tail sampling drops 94% of data and uses 4.5 cores (p. 11). The plot also shows "Hindsight 1% Trigger" and "Jaeger 10%-Head" curves; the text does not discuss them. From the image, Jaeger 10% head has visibly higher latency than Hindsight at mid load.
  - Note: 5.2 s horizon at 330 MB/s implies roughly a 1.7 GB pool-equivalent, which does not obviously match the 1 GB default. Pool size for this test is not stated.
- **Table 3 (p. 11), viewed as image.** API latency in nanoseconds for 1/4/8 threads.
  - tracepoint (32-byte event): 7.9 / 8.4 / 8.6 ns. Without timestamps ≈4 ns. 2 kB payload: 160–193 ns (p. 11).
  - begin: 72.7 / 194.8 / 237.9 ns; end: 70.7 / 205.8 / 216.6 ns. They grow with threads due to shared-queue contention (p. 11).
  - Category(.01): ~45–47 ns. Percentile(99): 275–307 ns; Percentile(99.99): 629–1,134 ns. TriggerSet(10): 6.6–52 ns.
  - Meaning: per-event cost is a memory copy. Per-request cost (begin + end + a percentile trigger) is around 0.5–1.5 µs, which is small against ms-scale RPCs. Caption says default tracepoint writes "a 32 kB trace event" but the text says 32-byte events (p. 11); the caption is probably a typo.
- **Fig. 7 (p. 12), viewed as image.** Buffer size vs client write throughput (GB/s) and agent indexing rate (million buffers/s).
  - Left (1 thread): 128 kB buffers reach 12.1 GB/s client throughput with little agent work. Small buffers (128–256 B) push the agent to ~6–7 Mbufs/s, and goodput drops (lost data). With ≥1 kB buffers the agent keeps up (p. 12).
  - Right (1–8 threads): 16 kB and above reach peak write throughput (~35–40 GB/s at 8 threads from the image) within agent limits. They choose 32 kB (p. 12).

## Key findings to cite (with page numbers)

- Production tracers sample as little as 0.001% of traces; Jaeger's default is 0.1% (p. 1, p. 3).
- Tail sampling needs ~100× the collector capacity of 1% head sampling, even with perfect scaling (p. 4).
- With 1% edge cases on a 93-service topology, Hindsight captures 99–100% of edge-case traces at all loads, with <3.5% peak-throughput loss and at most 2.6 MB/s network (p. 9).
- Jaeger tail sampling captures 71% of edge cases at 2,000 r/s and 28% at 3,000 r/s; at peak 98.8% of its traces are incoherent (p. 9).
- On a no-compute 2-service topology, Hindsight costs 0.9% peak throughput (70.4k vs 71.0k r/s) while writing 330 MB/s of trace data, vs 41.7% for tail sampling (p. 11).
- tracepoint costs 7.9–8.6 ns per 32-byte event (p. 11).
- A 10 MB pool loses most traces once trigger delay exceeds ~500–600 ms; a 100 MB pool tolerates ~3 s (p. 10).
- Breadcrumb collection takes <13 ms normally and <100 ms under heavy trigger load (p. 10).
- Kernel or hardware crashes lose Hindsight's data; cross-layer problems are an open research problem (p. 12).

## Quotable sentences

> "Hindsight is analogous to a car dash-cam that, upon detecting a sudden jolt in momentum, persists the last hour of footage." (p. 1)

> "The key idea is to generate all trace data but only collect useful data through a retrieval mechanism." (p. 1)

> "Ingesting data is expensive, incurring network and backend infrastructure costs. Generating data into local memory is not" (p. 4)

> "We believe that the key to capturing edge-cases is to decouple detection of symptoms from collection of traces." (p. 4)

> "Cross-layer and lower-layer issues are a challenge in their own right and an open research problem" (p. 12)

> "Hindsight can only persist traces for symptoms that can be observed at the application level." (p. 13)

## Methodology weaknesses and things glossed over

- **Repeats and variance not reported.** "We repeat the experiment multiple times" (p. 9) with no count, no error bars, no confidence intervals in any figure. UC3 is a single demo run (p. 11).
- **Edge cases are synthetic.** In §6.1 edge cases are random 1% coin flips at request end (p. 9). In UC1/UC2 the faults are injected exceptions and injected 20–30 ms delays (p. 10). The "symptomatic" assumption is satisfied by construction. Real edge cases where the symptom is late or not visible at the app are not tested.
- **Baseline tuning.** The tail-sampling collapse depends on how many OpenTelemetry collectors were deployed and how they were sized; the paper uses one collector machine (p. 9). A horizontally scaled collector would change the picture. They acknowledge ideal scaling needs ~100× capacity (p. 4) but do not test it.
- **Trigger quality is not measured.** UC2 shows CDFs but no precision/recall of the trigger, no false-trigger rate. The cost of a trigger that fires on the wrong request is not studied, except the deliberate 50% "faulty" trigger.
- **Overhead in a worst-case-friendly setting.** Fig. 6 uses no compute, which exaggerates tracing cost; good. But memory cost (the 1 GB pool per agent, one agent per process, p. 13) is never reported as a resource cost on the host. With many containers per machine, this is many GB.
- **Inconsistent numbers.** "55 GB/s" (p. 8) is not shown in §6.4.3; Table 3 caption says 32 kB events while the text says 32-byte (p. 11); "millions of requests per second" (p. 1) is not shown end to end.
- **Pool size of Fig. 6 not stated.** The 5.2 s event horizon at 330 MB/s (p. 11) cannot be checked against the 1 GB default.
- **Silent data loss.** If the available queue is empty, the client writes to a null buffer and the data is dropped (p. 7). There is no signal to the user that a trace is now incoherent until collection.
- **Application-level only.** Kernel, network and hardware symptoms are out of scope (p. 12–13). Root causes that live below the app (CPU throttling, noisy neighbour, disk) can only be caught if they bubble up as app latency, and even then the trace shows the app view only.
- **Diagnosis itself is not evaluated.** The paper shows that the right traces are kept. It does not show that a developer or tool finds the root cause faster with them. The UC3 GC finding is an anecdote.

## Open questions the paper leaves

- Can retroactive sampling work for kernel traces, where data rates are much higher and the trace is not request-scoped? Our work could give data: per-run kernel event rates and buffer sizes from LTTng.
- How long must the event horizon be for real performance faults (not injected 1% coin flips)? Some kernel-level causes (e.g. a memory leak, slow CPU cap) start minutes before the app symptom. Our labelled runs record fault start time and symptom time, so we could measure this gap per problem type.
- Is the captured window enough for diagnosis? The paper measures "kept the trace", not "found the cause". Our blueprint agent could be run on short windows cut around a trigger to measure how much accuracy is lost.
- How do triggers from other layers (network, kernel) fire application-level collection (p. 13)? Not answered; our cross-layer clock bridge (OTel spans relayed into LTTng UST) is one practical link.
- What is the right trigger for lateral traces in general, beyond "last N requests through a queue"? Open.

## How we can use it

- **Related-work sentence (draft):** "Always-on tracing is usually limited by ingestion cost, not by generation cost. Hindsight (Zhang et al., 2023) records all application trace data into local memory and only collects it when a programmatic trigger fires, keeping overhead within a few percent. We apply the same view to kernel traces: LTTng writes to per-CPU ring buffers, and a snapshot can be taken on a symptom trigger, so our analysis needs only the window before the symptom."
- **Method to borrow:**
  - The "event horizon" idea: report, for each problem family, how long before the symptom the kernel evidence starts. That tells us the minimum LTTng snapshot buffer needed for production use.
  - The evaluation pattern of Fig. 3: overhead (latency–throughput) vs coverage (% of faults we can diagnose) vs data volume, for full recording vs a windowed/snapshot setting.
  - Their honest split of "generation cost" from "ingestion cost" when we report LTTng overhead (our fair comparison is LTTng-only vs LTTng + relay, per project memory).
- **Compare with our results:** Their per-event cost is ~8 ns for an in-memory user-space write (p. 11). LTTng kernel and UST tracepoints are in the same class (lockless per-CPU ring buffers). Do not quote LTTng numbers from memory; measure on the collection VM. Their 330 MB/s per node at <1% throughput loss (p. 11) is a useful upper reference when we report kernel trace volume per run.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer threat: "Full kernel tracing of every run is not deployable in production." Answer with Hindsight's argument (generation is cheap, ingestion is not) plus LTTng snapshot mode, and ideally one experiment: run blueprints on a window cut at the symptom time.
  - Reviewer threat: "Your faults are injected and symptoms are known." Hindsight has the same limit (p. 9–10), so it is a field-wide limit, but we should still state it.
  - Reviewer threat: "Application traces would be enough." Hindsight itself says app-level tracing cannot see lower-layer causes and calls cross-layer an open problem (p. 12–13). This supports the case for kernel traces.
  - No PLAN.md ids checked; to map later.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Always-on vs sampling, and overhead.** This is the clearest link. Our collection is "trace everything, write everything to disk" per run, which is the expensive end. For a lab dataset that is fine and gives the agent full context. For production, Hindsight's argument maps directly to LTTng: per-CPU ring buffers in memory (data plane) plus an on-demand snapshot (`lttng snapshot record`) when a symptom fires (trigger). The concept of event horizon becomes "ring buffer size / kernel event rate". Our gate run produced about 2.3 million kernel events, so a per-run event rate is easy to compute and would give a concrete horizon for a given buffer size.
- **Trigger source.** Hindsight triggers come from app symptoms (latency percentile, exceptions, queue time). Our selector and blueprints start after a symptom is known. A natural pipeline: app-level or metric SLO trigger, then kernel snapshot, then blueprint selection. This is a design point, not a result; we have not tested it.
- **Cross-layer gap.** The paper says lower-layer causes are invisible to app tracing and cross-layer integration is open (p. 12–13). Our kernel-trace blueprints for CPU caps, noisy neighbours, disk, futex locks, etc. are exactly the lower-layer cases they leave out.
- **Lateral traces = other tenants.** UC3's idea that the slow request is not the culprit (p. 2, p. 11) matches our noisy-neighbour and contention problems, where the cause is another process. In kernel traces this "lateral" evidence is already present (all processes on the CPU), which is an advantage of system-wide kernel tracing over request-scoped tracing.
- **Knowledge encoding.** None. Hindsight has no runbooks, SOPs or agent; it only decides which data is kept. Triggers are hand-written rules, not diagnosis procedures.
- **Modality.** Application distributed traces only (OpenTelemetry/Jaeger/X-Trace). No logs, metrics (except as trigger inputs) or kernel traces.

## To verify

- Venue, pages and DOI. The PDF prints none. Probably USENIX NSDI 2023, but confirm from the proceedings before citing.
- Year 2023 is from the file name, not printed in the PDF.
- Where the "up to 55 GB/s write throughput" (p. 8) comes from; not visible in Fig. 7.
- Buffer pool size used in the Fig. 6 run (5.2 s horizon at 330 MB/s, p. 11).
- Whether the Hindsight code is released (no artifact link in this PDF).

## Terms

- Distributed tracing: recording one request's path and timing across all services it visits, grouped by a shared trace ID.
- Span: one timed unit of work inside a trace, such as one RPC call in one service.
- Head sampling: deciding at the start of a request, usually at random, whether to trace it.
- Tail sampling: tracing every request and deciding at the collector, after the trace is complete, which ones to keep.
- Retroactive sampling: recording every request into local memory and only sending it out if a later trigger asks for it.
- Trigger: a small check in the application (e.g. latency above p99, an exception) that marks a request as worth keeping.
- Autotrigger: a ready-made trigger from the Hindsight library, based on percentiles, rare categories or exceptions.
- Event horizon: how long trace data stays in local memory before it is overwritten; a trigger later than this finds nothing.
- Trace coherence: having all parts of a trace from all machines; a trace missing any part is called incoherent.
- Breadcrumb: a pointer left on each machine to the previous or next machine a request visited, used to find all parts of a trace later.
- Lateral traces: traces of other requests related to the slow one, for example requests that shared the same queue.
- Temporal provenance: finding which earlier events (often other requests) caused a request to be slow.
- Data plane / control plane: the fast path that writes data, versus the slower logic that indexes, coordinates and decides.
- Consistent hashing (here): giving each trace ID the same priority on every machine, so all machines drop the same traces under overload.
- Null buffer: a dummy buffer the client writes to when no free buffer exists; its data is thrown away.
- Ring buffer / snapshot mode (LTTng): the tracer keeps recent events in fixed memory and writes them out only when asked, the kernel-side analogue of retroactive sampling.
