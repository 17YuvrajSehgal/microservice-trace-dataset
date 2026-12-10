# Combining distributed and kernel tracing (Gelle, Ezzati-Jivan, Dagenais 2021)

## Citation

- **APA:** Gelle, L., Ezzati-Jivan, N., & Dagenais, M. R. (2021). Combining distributed and kernel tracing for performance analysis of cloud applications. *Electronics*, 10, 2610. https://doi.org/10.3390/electronics10212610
- **In-text:** (Gelle et al., 2021)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/gelle-2021-combining-tracing/paper.pdf`
- **Version:** Published version (MDPI *Electronics*, open access, CC BY). Received 10 Sep 2021, accepted 13 Oct 2021, published 26 Oct 2021 (p. 1). Page numbers below are the journal's "X of 24".
- **Cite key:** gelle2021combining

```bibtex
@article{gelle2021combining,
  author  = {Gelle, Lo{\"i}c and Ezzati-Jivan, Naser and Dagenais, Michel R.},
  title   = {Combining Distributed and Kernel Tracing for Performance Analysis of Cloud Applications},
  journal = {Electronics},
  year    = {2021},
  volume  = {10},
  number  = {},
  pages   = {2610},
  doi     = {10.3390/electronics10212610}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest prior work to how StrataTrace joins app spans to LTTng kernel traces. They put span start/end events into the LTTng user-space (UST) stream so that span ids and kernel events share one clock. We do the same idea with our otel-to-lttng relay. Use it in related work (cross-layer tracing), in the method (justify the clock bridge), and in the discussion (their use case is a cgroup CPU cap, which is our `svc_cpu_cap` problem). It has no automation and no RCA accuracy numbers, which is where our agent + blueprints add something.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool (Trace Compass analyses), small evaluation |
| Data source | Self-collected traces: Jaeger spans + LTTng kernel/UST traces |
| Scope (country, system, domain) | Cloud/distributed apps on Linux; HotROD (Jaeger demo) and Apache Cassandra |
| Period | Traces from June 2019 (timestamps in Fig. 1, Fig. 11, p. 5, p. 18) |
| Sample size (N, unit) | Overhead: 10,000 HotROD requests; 1,000,000 read + 1,000,000 write Cassandra requests per scenario (p. 14-15). Use case: one fault (one cgroup CPU cap run) |
| Main method | Patched Jaeger client emits LTTng UST `start_span`/`end_span` events with trace/span ids; associate spans to threads; merge per-thread critical paths into a graph; derive per-request critical paths in Trace Compass |
| Evaluation (metric, baseline) | Mean request processing time vs "Jaeger only" baseline; vs a "fake syscall" join technique from Ardelean et al. [39]; analysis run time vs trace size; one qualitative case study |
| Main finding (one line, with number) | Adding LTTng + sync events costs 3.2-4.7% over Jaeger-only on HotROD, but 17.8-29.1% on Cassandra; the case study shows a 1% cgroup CPU cap as requests stuck in PREEMPTED (p. 14-15, p. 20) |

## Section-by-section notes

### Abstract
- Problem: distributed tracing shows where time goes between services, but not why. Causes like mutex, disk or CPU contention live in the kernel (p. 1).
- Claim: a hybrid collection that "capture[s] and synchronize[s] both kernel and distributed request events", plus a critical path analysis per request, with limited overhead (p. 1).

### 1. Introduction
- Distributed tracing propagates a context id with each request. It gives correct flow and duration, but "cannot explain why some subrequests are too long" when the cause is OS-level contention (CPU, disk, network, mutexes) (p. 1).
- Kernel/software tracers (LTTng) give fine events at high throughput but "cannot easily support the more costly tracing context propagation" (p. 2).
- Critical path definition: longest sequence of execution, as a DAG built from thread interactions in kernel and user space (p. 2).
- Tools: LTTng (kernel+UST tracer), Jaeger (distributed tracer), Trace Compass (analysis GUI) (p. 2).
- Two contributions: (1) an efficient combined collection architecture with an overhead study, (2) a request critical path analysis for root cause finding (p. 2).

### 2. Related Work
- 2.1 Distributed app analysis: ML config tuning [3], fault injection / chaos [4,5], fault-injection-labelled log DB matching [6] (p. 2-3). Log-based RCA [9-13] is limited by log quality; Borderpatrol patches libc at 10-15% cost (p. 3). Distributed tracers: Magpie, X-Trace, Dapper (sampling), weighted sampling [23], Canopy, Pivot Tracing (p. 3).
- 2.2 Low-level tracing: LTTng ~2% impact on intense workloads [1], called the most performant Linux kernel tracer [28]; claims SystemTap, ftrace and eBPF scale worse on multicore [33] (p. 3). LTTng uses CTF and has a flight-recorder (snapshot) mode (p. 3).
- Two prior joins: Ardelean et al. [39] do "vertical context propagation" with a system call at every subrequest start/end, which "can badly scale" (p. 3). Skua [40] patches LTTng and uses a kernel module to attach request context to `task_struct` (p. 4). Both need "explicit synchronization, rather than simple interleaving" (p. 4).
- 2.3 Critical path: prior work on single-host kernel+user critical paths (Fournier et al. [34], Doray et al. [43], DepGraph [42]) (p. 4).
- 2.4 Discussion: they claim no prior work used distributed and kernel tracing together for RCA "to the best of our knowledge" (p. 4). Table 1 compares (p. 5).

### 3. Proposed Solution
**3.1 Instrumenting the distributed tracer (the clock and id join).**
- The gap: distributed traces are microsecond precise; kernel traces are nanosecond precise (p. 6).
- Why precision matters (Fig. 3, p. 6): the span start must be placed correctly relative to `sched_switch` events, or the analysis picks the wrong thread and computes the wrong critical path.
- They reject putting the thread id into Jaeger events (more changes, more overhead) (p. 6) and reject kernel-mode context propagation (p. 6).
- The join: the in-process Jaeger client (Java and Go) is patched to emit an LTTng UST event at every span start and end. Payload = `trace_id_high`, `trace_id_low`, `span_id` (Fig. 5, p. 7). Because "LTTng uses the same clock for kernel and user-space events", these events are already on the kernel timeline "without any additional work needed" (p. 7).
- So the **clock join** is free (one LTTng clock), and the **id join** is the span id inside the UST payload. Thread id and CPU come from LTTng context fields (Fig. 5 shows `cpu_id`; the algorithm uses `e.tid`, p. 10).
- Application code is unchanged, but it must be compiled against the patched client linked to liblttng-ust (Fig. 4, p. 7).
- Spans exist in both Jaeger and LTTng, so you can run Jaeger everywhere and LTTng only on chosen hosts (p. 8).

**3.2 Synchronizing the traces.**
- Trace Compass reads both. Jaeger JSON timestamps are corrected to nanosecond ones using the LTTng start/end events (p. 8).
- Hard part: which thread runs a request at each moment. Simplification: each sub-request is tied to **one thread, the one that started it**; the request's critical path = that thread's critical path (p. 8). Thread pools and pipelines break this; they say it is fixable with more instrumentation (p. 8).
- One thread can hold several requests (nested spans). Rule: the most recently started one is "active"; Algorithm 1 keeps a per-thread stack (p. 8, p. 10).

**3.3 Multi-level critical path algorithm.**
- Trace Compass already has a thread critical path [38] (Giraldeau & Dagenais wait analysis). States: RUNNING, INTERRUPTED, PREEMPTED, TIMER, BLOCK_DEVICE, USER_INPUT, NETWORK (p. 9).
- Problem: per-thread critical paths are linked lists; when two threads wait on the same mutex holder, the shared state appears separately in each list (Fig. 6, p. 9).
- New algorithm (Algorithm 2, p. 11): merge all critical paths of threads of interest into one graph, splitting intervals so that "a single node" stands for contending for the same resource at the same time (p. 9). Nodes have incoming/outgoing edge maps keyed by thread id (Fig. 7, p. 10). Uses Java RangeMaps for log-time interval queries (p. 10).

**3.4 Extending the critical path to requests.**
- Depth-first walk of the merged graph. Each state is copied to the active request of that thread at that time. Other (inactive) requests on the same thread get a "blocked by request X" state (p. 12).

**3.5 Summarizing.**
- Per-request summary of total time per state (blocked by another request, waiting CPU, running, network...) as a pie chart / table (p. 12). They suggest other views, e.g. failed syscalls per request or disk access density (p. 12).

### 4. Evaluation
- Setup: everything on one machine: Intel i7-7820X (8 cores/16 threads, 3.6 GHz), 32 GB RAM (p. 13). HotROD with delays removed, loaded with Apache `ab`; Cassandra with `cassandra-stress`, instrumented to emit Jaeger spans (p. 12-13).
- Scenarios (p. 13): A-1 no tracing; B Jaeger only (the baseline; HotROD 100% sampled, Cassandra 10% sampled); C-1 their solution with LTTng snapshot mode (never flushed); C-2 their solution with LTTng standard mode (written to disk); D-1/D-2 "fake syscall" (`getpid` with the request id as argument, after [39]) in snapshot/standard; A-2 (Cassandra only) Cassandra's built-in request tracing to file.
- Kernel events: "a subset of kernel events required for most analyses in Trace Compass" (p. 13). The exact list is not given.

**4.1.1 HotROD** (10,000 requests, 10 client threads, p. 14): C-1 +3.2%, C-2 +4.7% over B; fake syscall +5.2% (Table 2, p. 14). Compared with Magpie ~4% and X-Trace ~15% (p. 14-15).

**4.1.2 Cassandra** (1M read + 1M write, 20 client threads, p. 15): over B, C-1 +17.8% / +26.5%, C-2 +26.3% / +29.1%. The paper says fake syscall adds "17-18%" over their solution (p. 15); the tables give D-1 vs C-1 is +16.9% and +9.8%, D-2 vs C-2 is +17.4% and +10.6% (Tables 3-4, p. 15). They say production would need sampling lowered "by several orders of magnitude" and snapshot mode (p. 15).

**4.2 Trace analysis duration** (p. 16-17): about 15 s for a 500 MB trace (~20-30 s of tracing). Roughly linear up to ~4.3 GB (~135 s) (Fig. 10, p. 17).

**4.3 Use case: cgroup CPU pressure** (p. 17-20): Cassandra under constant load; its cpu cgroup capped to 1% of CPU, then the cap removed a few seconds later (p. 17).
- Identical requests take ~2 s during the cap vs ~5 ms after (Fig. 12, p. 18).
- Threads show mostly orange (wait for CPU) with small green slices (Fig. 13, p. 19). Machine CPU usage drops during the cap (Fig. 14, p. 19).
- A ~600 ms request is preempted "every 100ms" (Fig. 15, p. 17-20). Summary: mostly PREEMPTED (Fig. 16, p. 20).
- Key sign: thread "preempted but not replaced" on the CPU: `sched_switch` with `prev_state=0` (still runnable) and `next_comm=swapper/2` (CPU goes idle) (Fig. 17, Table 5, p. 20). This rules out a higher priority task stealing the CPU.
- They say the kernel events for applying/waiving the cgroup limit can also be found (p. 20), but do not show them.

**4.4 Discussion** (p. 20-21): overhead "about 5-6%" for HotROD at 100% sampling and "close to 30%" for Cassandra at 10% (p. 21). Short Cassandra requests suffer more from kernel tracing than long HotROD ones (p. 21). They claim the result transfers to un-grouped multicore systems because "the individual components ... are preserved" (p. 21). Multi-host: each event carries the hostname, so running Jaeger+LTTng on each machine "could" track requests across hosts (p. 21). Not tested.

### 5. Conclusions and Future Work
- Restates: join via user-space instrumentation of Jaeger only, no app patch; overhead fine for average-throughput apps, high-throughput apps need lower sampling (p. 21).
- Future: dashboard integration; snapshots triggered by anomaly detection, then automatic processing (p. 21-22); handling user-level schedulers, work queues and thread pools, since the algorithm "will be accurate only if we can track requests being moved between threads" (p. 22); a real network scenario (p. 22).
- Code: https://github.com/loicgelle/jaeger-go-lttng-instr (p. 22). Funded by NSERC, Prompt, Ericsson, Ciena, Google, EfficiOS (p. 22).

## Tables and figures explained

- **Fig. 1 (p. 5), Jaeger view.** A HotROD request of 1.06 s; the `mysql SQL SELECT` span alone is 675.11 ms. Shows the point of the paper: the span tells you MySQL took 675 ms, not why.
- **Fig. 2 (p. 5), request critical path view.** Many concurrent Cassandra CQL query spans, each a coloured bar (green RUNNING, orange PREEMPTED, grey blocked by another request), with arrows between requests. This is the new view.
- **Table 1 (p. 5).** Yes/no grid. Only "This" has distributed tracing + kernel tracing + critical path. It is a self-made grid, not a measurement.
- **Fig. 3 (p. 6), Fig. 4 and Fig. 5 (p. 7).** Design diagrams, read as text only (no result in them). Fig. 5 shows real UST events: e.g. `jaeger_ust:start_span` at 12:46:59.671901514 with `trace_id_low = 4421066052755260657` and `span_id`. The root span has span_id = trace_id_low. The end events are on different CPUs (5, 9, 1), so the request moved across CPUs.
- **Fig. 6 (p. 9).** Threads A, B, C. C holds mutex M; A then B ask for it. In the interval [2,3[ all three critical paths say "C". The merged graph (b) has one node "C [2,3[" with edges labelled A, B, C. That single node is how they detect contention between requests.
- **Fig. 8 / Table 2 (p. 14), HotROD overhead.** Mean request time: A-1 ~36.6 ms, B ~41.8 ms, C-1 ~43.1 ms, C-2 ~43.7 ms, D-1/D-2 ~43.9 ms (read from the bars). Meaning: Jaeger alone costs +14.1%; LTTng on top costs +3.2% (snapshot) or +4.7% (disk). In absolute terms that is ~1.3-1.9 ms per request. The fake-syscall method is only ~0.5% worse than C-2 here, so at this load the two join methods are almost equal.
- **Fig. 9 / Tables 3-4 (p. 15-16), Cassandra overhead.** Requests are tiny (13-47 microseconds), so every event matters. A-1 ~13.4 us (write) / ~13.8 us (read); B ~29.0 / ~32.9 us; C-1 ~34.2 / ~41.6 us; D-2 ~43.1 / ~47 us. Jaeger at 10% sampling already more than doubles request time (+117.7% / +139.0%). Their solution adds 17.8-29.1% more. Total tracing cost vs no tracing is +156% to +209%. This is the honest number for a high-throughput service, and the paper focuses on the smaller "vs Jaeger" number.
  - **Possible label swap:** Table 3 is captioned "read" and Table 4 "write", but the ratios match the opposite bars in Fig. 9. Example: Table 3 B→C-1 = 17.8%; Fig. 9 write bars 29.0→34.2 us = +18%; read bars 32.9→41.6 us = +26%, which matches Table 4's 26.5%. Either the tables or the figure legend is swapped (my reading of the bar heights; to verify).
- **Fig. 10 (p. 17), analysis time.** Linear: ~15 s at 500 MB, ~62 s at 2 GB, ~135 s at ~4.3 GB. "Span analysis only" is drawn slightly above "Full analysis", which is odd (full should include span). They call the parallelism "almost perfect" (p. 16). Experiment creation (loading) is small (~17 s at 4.3 GB).
- **Fig. 11 (p. 18).** Tooltip: one PREEMPTED state on TID 7946 lasting 8.9 us.
- **Fig. 12 (p. 18).** Same CQL queries: ~2 s during the cap vs ~5 ms after. That is a ~400x slowdown. Slow requests are orange (CPU wait) and grey (blocked by another request).
- **Fig. 13 (p. 19).** Control flow of java threads 7947-7959: mostly "Wait for CPU". Tooltip shows one wait of 0.0999726 s (100 ms) on CPU 2. This 100 ms is the cgroup bandwidth period (my reading, the paper does not say "CFS period").
- **Fig. 14 (p. 19).** System CPU usage stays under ~500% (of 1600% possible) during the cap and jumps to ~1000-1500% when the cap is lifted around 14:53:39.6. The machine is idle while the app is slow. This is the signature of a quota throttle, not of contention.
- **Fig. 15 (p. 20).** Request 55cb429799d4a01b takes ~600 ms with a regular 100 ms preemption pattern.
- **Fig. 16 (p. 20), summary.** Total 600.581 ms. PREEMPTED on four java threads: 198.042 + 197.599 + 99.973 + 99.821 = ~595 ms (~99%). RUNNING on those threads adds up to ~3.5 ms (~0.6%). "Blocked by span" 1.593 ms. Meaning: the request did almost no work; it waited ~99% of the time for a CPU it was allowed to use. Note the critical path crosses four threads even though Section 3.2 ties a request to one thread; the extra threads come from the wait-for links in the thread critical path.
- **Fig. 17 / Table 5 (p. 20).** `sched_switch` on CPU 2: `prev_comm=java, prev_tid=7949, prev_prio=20, prev_state=0, next_comm=swapper/2, next_tid=0`. A runnable thread is switched out for idle. Only a throttle (or similar) does that.

## Key findings to cite (with page numbers)

- Span start/end events written into the LTTng UST stream share the kernel's clock, so the two layers are synchronized "without any additional work needed" (p. 7).
- Only the tracer client is patched; the application code is unmodified but recompiled against the patched client (p. 7).
- A request is tied to the single thread that started it; thread pools / migration are not handled (p. 8, p. 22).
- HotROD: +3.2% (snapshot) and +4.7% (standard) over Jaeger-only; Jaeger-only itself is +14.1% over no tracing (p. 14).
- Cassandra: +17.8% to +29.1% over Jaeger-only at 10% sampling; vs no tracing +156% to +209% (p. 15).
- The syscall-based join of [39] costs a further ~10-17% on Cassandra over their UST join (p. 15).
- Analysis takes ~15 s for a 500 MB trace (p. 16).
- Use case: 1% cgroup CPU cap makes identical requests go from ~5 ms to ~2 s (p. 18); a 600 ms request is ~99% PREEMPTED (p. 20); the kernel shows "preempted but not replaced" (p. 18, p. 20).

## Quotable sentences

> "it will provide correct information about the flow and duration of requests but cannot explain why some subrequests are too long when this is caused by operating system level contention" (p. 1)

> "Because LTTng uses the same clock for kernel and user-space events, all the events emitted by a user application will be synchronized with the kernel trace without any additional work needed." (p. 7)

> "For the sake of simplicity, we choose to associate a single thread to each sub-request, namely the thread that started the request." (p. 8)

> "Our algorithms will be accurate only if we can track requests being moved between threads and conversely determine which request is being actively handled by a given thread." (p. 22)

> "We argue that our analysis explains the root cause of actual latencies in a way that distributed tracers alone simply cannot achieve." (p. 21)

## Methodology weaknesses and things glossed over

- **One use case, one fault, the authors injected it.** No accuracy numbers, no other fault types (lock, disk, network), no blind diagnosis. "Root cause finding" is shown, not measured. Our 79 problems with labelled runs and a held-out set are a clear step beyond.
- **The diagnosis is manual.** A human reads Trace Compass views and recognizes the pattern. The jump from "PREEMPTED + CPU idle + prev_state=0" to "cgroup quota" is expert knowledge that the paper does not write down as a rule. That unwritten rule is exactly what our blueprints encode.
- **Single host only.** App, Jaeger and LTTng all on one machine (p. 13). Multi-host is described as possible (p. 21), never tested. Cross-host clock sync (which LTTng alone does not solve) is not discussed.
- **Thread association is weak.** One thread per request (the starter) (p. 8). Java Cassandra and any async/reactor server (Node, Go goroutines over M:N threads) break this. The Go client is instrumented, but goroutines migrate across OS threads, and this is not discussed.
- **Overhead framing.** The headline compares to Jaeger-only, not to no tracing. On Cassandra total cost is +156-209% (p. 15). The claim that lower sampling gives a good trade-off "as shown later on in Table 2" (p. 21) is not backed: no run varies the sampling rate.
- **Snapshot mode never flushed** in C-1 (p. 13). So C-1 measures recording cost only, not the cost of the flush when an anomaly happens.
- **Kernel event set not listed** (p. 13). Overhead depends heavily on which events are enabled, so the numbers are hard to reproduce.
- **No repeats reported for the use case**; overhead has ± values but the number of repeats behind the ± is not stated. Mean only, no tail latency (p99), even though tracing overhead often hits tails.
- **Text/algorithm errors.** Algorithm 1 removes on a start event and pushes on an end event (lines 18-22, p. 10), the reverse of the text. Algorithm 2 has typos (`CREATESTATE(state1.start, state1.start)`, `state2.tart`, p. 11). Tables 3/4 vs Fig. 9 read/write appear swapped (see above). Fig. 10 shows span-only above full analysis. These are small but lower trust in details.
- **Transfer claim** to "un-grouped multi-core cpu systems" (p. 21) is argued, not tested.
- **Clock precision of the UST event itself.** The UST event is emitted when the client library starts/finishes a span, which may be slightly after the real work starts. Not quantified.

## Open questions the paper leaves

- How accurate is the request-to-thread mapping under thread pools and async runtimes? — Partly yes for us: Sock Shop has Go, Java and Node services; we could report how often the relay's tid matches the thread doing the work.
- Does the critical path view find the root cause for faults other than a CPU cap (locks, disk, DNS, network)? — Yes, our 79 problems cover many of these, and our blueprints are scored per problem.
- Can the diagnosis be automated after the anomaly-triggered snapshot (their own future work, p. 21-22)? — Yes, this is our agent + selector. We can cite this as the stated next step that our work takes.
- What is the cross-host clock error when the same method runs on many machines? — Not answered by us either (our runs are single VM); a reviewer could ask.
- What is the overhead at production sampling rates (e.g. 0.1%)? — Not our focus; our overhead story is LTTng-only vs instrumented.

## How we can use it

- **Related-work sentence (draft):** "Gelle et al. (2021) join distributed and kernel traces by emitting span start and end events from a patched Jaeger client into the LTTng user-space stream, so both layers share one clock, and then derive per-request critical paths in Trace Compass. Their diagnosis is manual and shown on a single fault; we encode the diagnosis as blueprints and evaluate an LLM agent on 79 problems."
- **Method to borrow:**
  - Their clock argument (one LTTng clock for kernel and UST) is the cleanest citation for our otel-to-lttng relay as the cross-layer clock bridge.
  - Their "preempted but not replaced" check (`sched_switch` with `prev_state=0` and `next_comm=swapper`) is a crisp decision rule for CPU quota throttling. Check that our `svc_cpu_cap` blueprint uses it, or cite it as prior evidence for the signal.
  - The 100 ms periodic preemption pattern = CFS bandwidth period: a second cue for the same blueprint.
  - Per-request state summary (share of PREEMPTED / RUNNING / blocked) is a good compact tool output for an agent.
- **Compare with our results:** Their CPU-cap case: ~99% of a slow request's time is PREEMPTED, ~400x slowdown at a 1% cap (p. 18, p. 20). We can report the same breakdown on our cpu-cap runs at our cap levels.
- **Weakness or reviewer comment of ours it helps fix:**
  - A reviewer may say "cross-layer kernel+span tracing already exists". Answer: Gelle et al. give the join and a visual analysis, but no automated diagnosis and no multi-fault evaluation.
  - A reviewer may ask about our relay's timestamp precision. Gelle et al. emit UST events in-process at span start/end. Our relay reads spans from docker logs and re-emits them, so the UST event time is relay time, not span time; the join must use the span's own timestamps in the payload plus the clock anchors. We should state this difference and measure the offset. (No PLAN.md ids known to me; to map.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Strong link. Same tools (LTTng, Babeltrace, CTF), same idea of bridging app spans into the kernel trace through UST events with span ids, and the same fault type (cgroup CPU cap) as our `svc_cpu_cap` blueprint and the agentic OS-noise work. Co-author Ezzati-Jivan (Brock University, p. 1). The paper stops at a human reading a GUI. Our work adds the written diagnosis procedure (blueprint with a decision rule), the automatic agent, and a labelled multi-fault evaluation. It is also an early example of "what a kernel trace shows that spans cannot": the span says "slow"; the kernel says "runnable but CPU left idle, every 100 ms", which points to a quota.

How layers are joined (summary for the main agent):
- **Clock:** one LTTng clock for kernel and UST events; Jaeger's microsecond timestamps are replaced by the nanosecond UST ones (p. 7-8).
- **Ids:** `trace_id_high`, `trace_id_low`, `span_id` in the UST payload (p. 7); thread id and CPU from LTTng context (p. 7, p. 10).
- **Thread mapping:** span → thread that emitted its start event; most recent open span on a thread is active (p. 8, p. 10).
- **What only the combination shows:** which request was slowed by which kernel state (PREEMPTED, blocked, network), and which request blocked which other request through a shared thread or lock (p. 12, Fig. 2, Fig. 12, Fig. 16).

## To verify

- Issue number (likely 21 from the DOI `electronics10212610`, but not printed on the pages read). Left empty in BibTeX.
- Whether Tables 3 and 4 have read/write labels swapped relative to Fig. 9 (based on my reading of bar heights).
- Exact numbers read off bar charts (Fig. 8, Fig. 9) and Fig. 10 are approximate.
- Whether `vtid` context was enabled for the UST events (implied by Algorithm 1 using `e.tid`, not stated).

## Terms

- Distributed tracing: recording each user request as a tree of timed "spans" across services, linked by a shared trace id.
- Span: one timed unit of work inside a distributed trace (for example one SQL call), with a start time, duration and parent.
- Jaeger: an open-source distributed tracer that collects and shows spans.
- LTTng: a low-overhead Linux tracer that records kernel events and user-space (UST) events into one trace.
- UST (user-space tracepoint): an LTTng event emitted by a program from user space, stored on the same timeline as kernel events.
- Trace Compass: an Eclipse-based tool that reads traces and computes views such as thread states and critical paths.
- Critical path: the chain of waits and work that decides how long a thread or request takes; shortening anything else does not help.
- Vertical context propagation: passing the request id down from the app into the kernel (for example via a system call) so kernel events can be tagged with it.
- Snapshot (flight recorder) mode: LTTng keeps events in memory ring buffers and writes them to disk only when asked.
- cgroup CPU quota (CFS bandwidth control): a Linux limit on how much CPU time a group of processes may use per period (default 100 ms).
- PREEMPTED state: the thread is ready to run but is not on a CPU.
- `sched_switch` `prev_state=0`: the outgoing thread was still runnable when it was switched out, so it did not choose to wait.
- swapper: the idle task; switching to it means the CPU goes idle.
- HotROD: a small demo ride-booking app shipped with Jaeger.
- cassandra-stress: Cassandra's load generator for read and write benchmarks.
