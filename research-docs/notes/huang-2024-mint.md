# Mint: cost-efficient tracing that keeps every request (commonality + variability)

## Citation

- **APA:** Huang, H., Chen, C., Chen, K., Chen, P., Yu, G., He, Z., Wang, Y., Zhang, H., & Zhou, Q. (2025). Mint: Cost-efficient tracing with all requests collection via commonality and variability analysis. In *Proceedings of the 29th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 1 (ASPLOS '25)*. ACM. (DOI not usable in this copy, see To verify.)
- **In-text:** (Huang et al., 2025)
- **PDF:** `research-docs/papers/claude-recommendations/2024_Mint-Cost-Efficient-Tracing-with-All-Requests-Collection-via-Commonali.pdf`
- **Version:** arXiv preprint 2411.04605v1, 7 Nov 2024 (p. 1). It carries the ASPLOS '25 header (March 30 to April 3, 2025, Rotterdam), but the DOI is a placeholder "10.1145/XXXXXX.XXXXXX" (p. 1). So this is the camera-ready text posted to arXiv, not the ACM version. Page numbers here are the arXiv page numbers (1 to 15). The ACM page range may differ.
- **Cite key:** huang2025mint <!-- file name keeps "2024" (arXiv year); the venue year is 2025 -->
- First author confirmed: Haiyu Huang, Sun Yat-sen University (p. 1). Corresponding author: Pengfei Chen (p. 1). Four Alibaba co-authors.

```bibtex
@inproceedings{huang2025mint,
  author    = {Huang, Haiyu and Chen, Cheng and Chen, Kunyi and Chen, Pengfei and Yu, Guangba and He, Zilong and Wang, Yilun and Zhang, Huxing and Zhou, Qi},
  title     = {Mint: Cost-Efficient Tracing with All Requests Collection via Commonality and Variability Analysis},
  booktitle = {Proceedings of the 29th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 1 (ASPLOS '25)},
  year      = {2025},
  publisher = {ACM},
  address   = {Rotterdam, Netherlands},
  pages     = {},
  doi       = {}
}
```

## Why it matters for our paper (2–4 lines)

Mint is the clearest recent statement that trace collection cost is a real production problem (Alibaba: 18.6 to 20.5 PB of traces per day, p. 2) and that throwing traces away hurts later RCA (RCA top-1 accuracy below 38% with sampled traces, p. 11). We use it in the cost / threats section: a reviewer can say "kernel traces are even bigger than spans, so your method is not deployable". Mint gives us both the argument (cost matters) and the counter-argument (RCA needs the normal-case data that sampling drops). It is about application spans (OpenTelemetry), not kernel traces.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool (tracing framework), with an empirical motivation study |
| Data source | Alibaba production traces (study and some experiments); OnlineBoutique and TrainTicket benchmarks |
| Scope (country, system, domain) | Distributed tracing (spans) in microservices; Alibaba (China) |
| Period | Study: Feb 21 to Mar 20, 2024 (p. 3); query experiment 14 days (p. 10); latency test dates 05/11 to 05/26 (Fig. 15, p. 12) |
| Sample size (N, unit) | 3,419,503 traces in one day for the commonality study (p. 4); 56 injected faults for RCA (p. 10); 6 Alibaba datasets of 142K to 1.87M traces for compression (Fig. 13, p. 11); 14 load tests (p. 12) |
| Main method | Parse each span into pattern + parameters, and each per-node sub-trace into a topology pattern; store all patterns plus a Bloom filter of trace IDs per pattern; send parameters only for sampled traces |
| Evaluation (metric, baseline) | Storage and network MB/min; query hit rate; RCA top-1 accuracy (A@1) with MicroRank, TraceRCA, TraceAnomaly; compression ratio vs LogZip, LogReducer, CLP; CPU, memory, latency. Baselines: OT-Head, OT-Tail, Hindsight, Sieve |
| Main finding (one line, with number) | Keeps at least an approximate record of every request while storage falls to 2.7% and network to 4.2% of full tracing (p. 1, p. 10) |

## Section-by-section notes

### Abstract
- Problem: traces are huge. Old methods use a "1 or 0" strategy: keep a sampled trace fully, drop the rest fully (p. 1).
- New idea: "commonality + variability". Split traces into shared patterns and variable parameters. Aggregate the patterns, filter the parameters (p. 1).
- Done on the agent side (the process on each host), so it saves network as well as storage (p. 1).
- Headline numbers: storage reduced to an average of 2.7%, network to 4.2% (p. 1). "Lightweight enough for production use" (p. 1).

### 1. Introduction
- Alibaba e-commerce system makes about 18.6 to 20.5 PB of traces per day (Fig. 1, p. 2).
- Two problems with "1 or 0" sampling (p. 2):
  - Dropped traces may be needed later. With current sampling, 27.17% of trace queries miss (p. 2).
  - Sampling only cuts the number of traces. It does not shrink each trace. Generic compressors and log compressors do poorly on traces because traces are trees (p. 2).
- Mint: for unsampled traces keep only the "commonality part" (pattern + membership). For sampled traces keep everything, compressed (p. 2).
- Deployed in Alibaba production "for over two months" (p. 2).
- Four contributions: empirical study, the new paradigm, the Mint framework, experiments (p. 2).

### 2. Background and Motivation
**2.1 Related work (pp. 2–3).** Classic tracers (Magpie, X-Trace, Dapper, Pinpoint, Pivot), OpenTelemetry, Jaeger, Zipkin. Trace reduction is head sampling, tail sampling, and retroactive sampling (Hindsight). Log compressors (LogArchive, Cowic, MLC, LogZip, CLP, LogGrep, etc.) split logs into template and variables, but logs have no topology, so they fit traces badly (p. 3).

**2.2 Empirical study on Alibaba traces (pp. 3–5).** Systems on over 1 million nodes and more than 20,000 microservices (p. 3). Three RQs.

- **RQ1, overhead (p. 3).** Trace life cycle: init, generate, report (network cost), store (storage cost). Top 5 services by trace volume, Feb 21 to Mar 20, 2024. Average 7,639 GB of trace storage per day. At $0.50/GiB per month, that is about $114.59k per month (p. 3). Tracing adds up to 102 MB/min of bandwidth (Fig. 2b, p. 3). Finding 1: both storage and network cost matter, so reduce on the agent side (p. 3).
- **RQ2, limits of sampling (p. 4).** A real case: on Mar 25 analysts needed specific trace IDs from Mar 21, which nobody could know in advance (p. 4). Miss rate (share of queried traces that were not kept) averaged 27.17% over 30 days, under OpenTelemetry head + tail sampling (Fig. 3, p. 4). Also more than 11% of traces are larger than 1.2 MB (p. 4). Finding 2: "1 or 0" does not balance the tradeoff (p. 4).
- **RQ3, data characteristics (pp. 4–5).** A span has three parts: topology (span_id, parent_id, kind), metadata (trace_id, name, duration, start time), attributes (user-added detail like SQL text) (Fig. 4, p. 5). From 3,419,503 traces in one day (p. 4), they see commonality at two levels: inter-trace (same request type, same path) and inter-span (same code, same keys, similar values). Table 1 gives the share of trace or span pairs that share a pattern: 34% to 56% inter-trace, 25% to 45% inter-span (p. 5). Finding 3: commonality and variability are everywhere (p. 5).

### 3. Techniques
**3.1 Overview (p. 5, Fig. 5 p. 6).** Six steps: (1) spans made by Mint's client API go to the Span Parser instead of being sent; (2) span parser splits each span into pattern ID + parameters, parameters wait in a Params Buffer; (3) Trace Parser groups spans of one request on one node into a sub-trace, matches it to a topology pattern, and adds the trace ID to that pattern's Bloom filter; (4) patterns and Bloom filters are uploaded periodically; (5) two samplers mark traces as sampled; (6) parameters of sampled traces are uploaded from all agents (p. 5).

**3.2 Inter-span parsing (pp. 6–7).**
- Offline warm-up on m = 5,000 random recent spans per node to avoid a cold start (p. 6).
- One parser per attribute. String attributes: similarity = LCS of word tokens / max length; cluster above threshold 0.8; the pattern is the shortest regular expression covering the cluster (p. 6).
- Numeric attributes: exponential buckets. alpha = 0.5, gamma = (1+alpha)/(1-alpha) = 3, bucket index = ceil(log_gamma(d)) (p. 6). So buckets are (1,3], (3,9], (9,27], (27,81] and so on. Fig. 7 shows a duration in bucket (27, 81] (p. 7). Meaning: in a pattern, a duration is only known to within a factor of 3.
- String patterns live in a prefix tree (p. 6). Patterns of attributes that appear together form a span pattern with a UUID (pp. 6–7).
- Online: "Hierarchical Attribute Parsing" parses attributes in parallel. Strings: variables pulled out by regex. Numbers: the parameter is the difference from the bucket's lower bound (p. 7). New patterns are added on the fly (p. 7).

**3.3 Inter-trace parsing (p. 7).** Sub-trace = spans of one trace on one node. Only per-node topology is analyzed, to avoid waiting on other agents (p. 7). Pattern = list of parent-to-child relations of span pattern IDs (Fig. 8, p. 7). Exact match or add new. Each sub-trace pattern has a Bloom filter of trace IDs. Bloom filters can give false positives but never false negatives; false positives "can be alleviated" through upstream-downstream checks across agents (p. 7).

**3.4 Data reporting (pp. 7–8).** Patterns and Bloom filters are always uploaded, so no trace is fully lost (p. 8). "Millions of traces typically have only hundreds of patterns"; storing patterns costs about 0.5% of raw trace data (p. 8). Compatible with head and tail sampling. Mint's own samplers are like retroactive sampling but also target rare paths (p. 8).

### 4. Implementation
- **4.1 Agent (p. 8).** About 2.5K lines of Java. Supports OpenTelemetry, Zipkin, Jaeger formats. Pattern Library in shared memory. When the system changes, developers must call a "reconstruct" interface to rebuild patterns (p. 8). Bloom filter: fixed 4 KB each, Guava, false positive probability 0.01; when full it is reported and reset (p. 8). Params Buffer: 4 MB FIFO; oldest trace block is dropped when full (p. 8).
- **4.2 Collector (p. 8).** About 0.8K lines of Java. Patterns uploaded every 1 minute; Bloom filters on fill, on average every 1.2 seconds (p. 8). Symptom Sampler: numeric parameters above P95, or strings with user-defined "abnormal words" (p. 8). Edge-Case Sampler: raises sampling probability for rare topology patterns (pp. 8–9).
- **4.3 Backend and querier (p. 9).** Query by trace ID: test every Bloom filter, stitch matching sub-trace patterns into an approximate trace. If sampled, fill in exact parameters (p. 9). Fig. 10 shows an approximate trace in the UI with `<*>` masks and bucketed numbers (p. 9).

### 5. Evaluation
Setup (p. 9): OnlineBoutique (10 services, gRPC) and TrainTicket (45 services) on Kubernetes, 12 VMs, each 8 cores at 2.10 GHz, 16 GB, Ubuntu 18.04. Plus an Alibaba production system. Baselines: OT-Head (5% head sampling, stored in Grafana Tempo and Elasticsearch), OT-Tail (filter on an injected `is_abnormal` tag), Hindsight (default config), Sieve (RRCF-based tail sampling) (p. 9).

**5.1 Reducing trace data (pp. 9–10, Fig. 11 p. 11).** 5% of traffic is tagged `is_abnormal`; all biased samplers sample on that tag so they keep the same number of traces (p. 10). Network = bandwidth from nodes to backend; storage = size stored in Elasticsearch; varied throughput (p. 10). OT-Head cuts both to about 5%. OT-Tail and Sieve cut storage but not network, since they decide at the backend. Hindsight cuts both but sends "breadcrumbs", so network is slightly above head sampling. Mint: storage 2.7%, network 4.2% on average (p. 10).

**5.2 Keeping more information (pp. 10–11).** Fixed budget: every framework stores 5% of original size (p. 10).
- Query response: three random Alibaba subsystems, 14 days, all requests fed through each framework, real user trace-ID queries replayed. Exact hit / partial hit / miss (p. 10). Mint answers all queries with at least a partial (approximate) hit (Fig. 12, p. 11).
- Downstream RCA: Chaosblade, 56 faults over OB and TT. Fault types: CPU exhaustion, memory exhaustion, network delay, code exception, error return (Table 2, p. 10). RCA methods: MicroRank, TraceRCA, TraceAnomaly; metric A@1 (p. 10). Mint wins every cell (Table 3, p. 10). Reason given: these RCA methods need many normal traces (spectrum analysis or normal templates), and "1 or 0" sampling throws normal traces away; baselines stay below 38% A@1 (p. 11). Average A@1 goes "from 25% to 50%" (p. 11).

**5.3 Contribution of commonality and variability analysis (p. 11).** Compression must keep data queryable without full decompression, so gzip / bzip2 are excluded (p. 11). Compared with LogZip, LogReducer, CLP, and two ablations (without span-level parsing, without trace-level parsing) on 6 Alibaba datasets (Fig. 13, Table 4, p. 11). Mint beats the log compressors by 14.90 to 28.38 in compression ratio on average, and its ablations by 8.45 to 26.45 (p. 11).

**5.4 Overhead and scalability (p. 12).** Three identical replicas of an Alibaba production system (web, MongoDB, MySQL): Mint, OT-Head, no tracing. Same 10% sampling rate. 14 load tests, 200 to 1,000 QPS, 1 to 8 APIs (Fig. 14, p. 12). Egress bandwidth: Mint +2.88% over no tracing, OT-Head +19.35%. CPU: Mint +0.86% over no tracing, 0.39% less than OT-Head. "Storage overhead" +1.8% over no tracing (p. 12). Request latency +0.21% on average; query latency 4.2% longer than OpenTelemetry, P95 under 1 second (Fig. 15, p. 12). Pattern counts: 79K to 147K traces per sub-service per hour collapse into 7 to 14 span patterns and 3 to 8 trace patterns (Table 5, p. 12).

### 6. Discussions
- **6.1 Parameter sensitivity (p. 13).** Main knob is the span similarity threshold. Tested 0.2, 0.4, 0.6, 0.8 on two sub-services, no sampling or compression. Total size of patterns + parameters drops as the threshold rises; 0.8 is the default (Fig. 16, p. 13).
- **6.2 Trace coherence (p. 13).** Coherence (an end-to-end trace is not broken into pieces) comes from: all topology patterns reported, Bloom filters never miss, and entry/exit operations of each segment link upstream and downstream segments (p. 13).
- **6.3 Production use cases (p. 13).** UC1: in the Mar 25 case, approximate traces kept "approximately 80% of the Trace Explorer functionality" (execution path, flame graph, operation types, approximate content) (p. 13). UC2: batch analysis used to get only 3,000 to 5,000 spans per query; with approximate traces it reaches "millions" (p. 13).

### 7. Conclusions (p. 13)
Restates the paradigm and says Alibaba user feedback showed "a significant improvement in user experience". No limitations or future-work section in the paper.

### Acknowledgments and references (pp. 13–15)
Funded partly by an Alibaba project grant (p. 13). Shepherd: Ryan Huang. 60 references. No code or artifact link anywhere in the paper that I could find.

## Tables and figures explained

I viewed Figures 1–4, 10–16 and Tables 1, 3, 4, 5 as page images. Figures 5–9 (method diagrams on pp. 6–8) I read only as extracted text; they carry no results.

- **Fig. 1 (p. 2).** Daily trace volume, axis in TB, 18,000 to 21,000 TB, so roughly 19–21 PB per day, fairly flat with dips. Meaning: tracing at hyperscale is a petabyte-per-day storage problem.
- **Fig. 2 (p. 3).** (a) Box plots of daily trace storage for 5 services: roughly 5,500 to 10,800 GB per service; svc C is the largest at about 10,500 GB. (b) Stacked bars: tracing part vs business part of bandwidth. For several services the tracing part looks about as large as, or larger than, the business part (svc A about 50 business + 65 tracing MB/min, read from the image). Meaning: tracing can roughly double node-to-node traffic. The $114.59k figure checks out: 7,639 GB/day x 30 x $0.50 is about $114.6k (they mix GB and GiB).
- **Fig. 3 (p. 4).** Daily miss rate in two regions. Region A swings from about 0.17 to 0.63; region B from about 0.12 to 0.34. Average 27.17%. Meaning: about one in four trace lookups by engineers returns nothing under head + tail sampling. The definition of the denominator (which queries count) is not given.
- **Table 1 (p. 5).** Pairs sharing a pattern: inter-trace 48.20% / 56.14% / 34.44%; inter-span 35.31% / 45.34% / 25.55% for services A/B/C. Meaning: one third to one half of random trace pairs look alike. See weaknesses: the raw counts look odd.
- **Fig. 11 (p. 11).** Storage and network MB/min vs request throughput (0 to about 110,000 req/min). Read from the image: at about 100,000 req/min OT-Full storage is about 40,000 MB/min, OT-Head / OT-Tail / Hindsight / Sieve about 2,000, Mint about 1,000. Network: OT-Full, OT-Tail and Sieve about 50,000 MB/min; OT-Head and Hindsight about 2,000 to 3,000; Mint about 1,500 to 2,000. Meaning: Mint is about half the size of 5% sampling while also keeping a pattern-level record of the other 95%. All lines grow linearly with load; no saturation shown. OT-Full at 40 GB/min means about 400 KB stored per request.
- **Fig. 12 (p. 11).** Daily query hits over 14 days. Total queries per day is small, about 80 to 250. Mint-Partial equals Total every day. Mint-Exact (about 30 to 140) is only a little above Hindsight and OT-Tail on most days; OT-Head is near 10. Meaning: the big win is "approximate answer for everything", not many more exact answers.
- **Table 3 (p. 10).** A@1 per framework and RCA method. OB: baselines 0.16 to 0.38, Mint 0.66 to 0.70. TT: baselines 0.07 to 0.32, Mint 0.50 to 0.57. Mint roughly doubles the best baseline in each row (e.g., TT MicroRank 0.1786 to 0.5357). Meaning: what you keep decides how well trace-based RCA works, even with the same 5% byte budget.
- **Fig. 13 + Table 4 (p. 11).** Six Alibaba datasets: 142K to 1.87M traces, 2 to 8 APIs, average depth 6 to 52. Compression ratio (original size / compressed size, higher is better): Mint 22.8 to 45.2; best log compressor CLP 11.6 to 22.7; ablations 8.9 to 23.1. Mint is about 2x CLP. Hardest dataset is C (depth 52), where Mint drops to 22.8. Both ablations lose a lot, so both parsing levels matter.
- **Fig. 14 (p. 12).** Four panels over one 7-hour window (14:00 to 21:00), three replicas. (a) Ingress identical across replicas, so load is matched. (b) Egress: one line clearly above the other two in most tests. (c) CPU 0 to 14%; the three lines overlap heavily and are noisy. (d) Memory in GB rising slowly from about 9.75 to 10.45 GB; two lines on top, one about 0.15 to 0.2 GB lower. I could not map line colours to systems with confidence from the rendered image, so I rely on the text numbers. Panel (d) is labelled "Memory Usage (GB)" but the text calls it "storage overhead" (p. 12).
- **Fig. 15 (p. 12).** (a) Request latency over one hour-ish run, three lines nearly identical (steps from about 0 to about 10 ms to about 300–350 ms as request type changes). (b) Query latency 05/11 to 05/26, mostly 200 to 600 ms, with spikes to about 1,200 and about 1,450 ms. Meaning: mean query latency is fine, but there are tail spikes above 1 s; the P95 claim hides them.
- **Table 5 (p. 12).** S1 to S5: 79,179 to 146,985 raw traces become 7 to 14 span patterns and 3 to 8 trace patterns in one hour. The "compression ratios" 6,681 to 13,362 and 15,780 to 30,842 are just trace count divided by pattern count (e.g., 146,985 / 11 = 13,362). This is not a byte ratio.
- **Fig. 16 (p. 13).** Storage of patterns + parameters vs threshold. Sub-service 1 is flat near 42,300 MB from 0.2 to 0.6 then drops to about 37,800 MB at 0.8 (about 11% less). Sub-service 2 drops steadily from about 36,500 to about 32,500 MB. Meaning: the threshold matters by about 10%; values above 0.8 were not tested.

## Key findings to cite (with page numbers)

- An Alibaba tracing system produces 18.6 to 20.5 PB of traces per day (p. 2, Fig. 1).
- Top 5 services store an average 7,639 GB of traces per day, about $114.59k per month at $0.50/GiB-month (p. 3).
- Tracing adds up to 102 MB/min of bandwidth (p. 3).
- Head + tail sampling leaves a 27.17% average miss rate for engineer trace queries over 30 days (p. 4).
- More than 11% of Alibaba traces exceed 1.2 MB (p. 4).
- Mint reduces storage to 2.7% and network to 4.2% of full tracing on average (p. 10).
- With the same 5% storage budget, trace-based RCA A@1 rises from about 25% to about 50% on average (p. 11); sampled baselines stay below 38% (p. 11).
- Mint's compression ratio is 22.8 to 45.2 vs 11.6 to 22.7 for CLP (Table 4, p. 11).
- Production overhead: egress +2.88% (OT-Head +19.35%), CPU +0.86%, request latency +0.21% (p. 12).
- Pattern storage is about 0.5% of raw trace data (p. 8).

## Quotable sentences

> "those discarded traces may also be queried by Site reliability engineers (SREs) because the characteristics of the traces needing analysis are often unpredictable." (p. 2)

> "some traces that need to be analyzed cannot be determined until the analysis is performed." (p. 4)

> "The previous '1 or 0' sampling strategy, which entirely discarded common traces, severely weakened these RCA methods, resulting in A@1 below 38%." (p. 11)

> "due to widely existing commonality, millions of traces typically have only hundreds of patterns." (p. 8)

## Methodology weaknesses and things glossed over

- **Unsampled traces are lossy in a way that matters for latency RCA.** Numeric buckets use gamma = 3 (p. 6), so an unsampled span's duration is only known within a factor of 3 (e.g., (27, 81] ms, Fig. 7, p. 7). The paper calls this "near-full trace information" (p. 2) and says it "is sufficient for analysis" (p. 2) without measuring what is lost.
- **The RCA comparison may favour Mint by design.** The baselines' biased samplers all keep only the `is_abnormal`-tagged 5% (p. 10), so OT-Tail, Sieve and Hindsight keep almost no normal traces, which spectrum-based RCA needs (p. 11). Mint keeps patterns for all normal traces. It is not said whether Mint's own samplers or the tag were used for Mint in this test, or whether RCA ran on approximate traces with bucketed durations.
- **Fault counts do not add up.** Text says 56 faults (p. 10). OB A@1 values are multiples of 1/32 (0.15625 = 5/32) and TT values multiples of 1/28 (0.0714 = 2/28), which suggests 32 + 28 = 60 cases. One OB cell (Mint TraceAnomaly 0.7037 = 19/27) has yet another denominator. No repeats, no variance, no significance test.
- **Table 1 counts look strange.** Six counts all end in "701" or "101" (145,701; 169,701; 104,101; 3,382,701; 5,302,701; 2,448,701) (p. 5). Also, pair counts for millions of traces should be about 10^12, not 10^5. The text says one day (p. 4) then "within a week" for Table 1 (p. 5). The caption says "company A" while the text says Alibaba (p. 5). I cannot check this; treat Table 1 with care.
- **Mislabelled metric.** Fig. 14(d) is memory in GB, but the text reports it as "storage overhead" (p. 12).
- **Overhead percentages are unclear.** "CPU usage increase of 0.86%" (p. 12): relative or percentage points? Not said.
- **"Two baseline methods"** in the Table 4 text (p. 11) when there are three log compressors.
- **Table 5 "compression ratio"** is a count ratio (traces per pattern), not a size ratio (p. 12).
- **Small query sample.** The query experiment has about 80 to 250 queries per day (Fig. 12, p. 11). Mint's exact-hit gain over Hindsight is small; the claim rests on partial hits.
- **Params Buffer eviction not measured.** It is a 4 MB FIFO (p. 8). If a trace is marked sampled after its parameters are evicted, they are gone. The paper's own motivating case (query 4 days later, p. 4) can only ever get an approximate trace.
- **Bloom filter false positives** at p = 0.01 (p. 8) with filters reset every 1.2 s (p. 8): a query must test very many filters, so false-positive sub-traces may be stitched in. "Can be alleviated" (p. 7) is not measured.
- **System change handling is manual.** Developers must trigger a rebuild of patterns (p. 8). Pattern drift after deploys is not evaluated.
- **No limitations or threats-to-validity section**, no code release, and production claims rest on Alibaba-internal data no one can check. Parameter sensitivity stops at 0.8 (p. 13).
- **"User feedback indicated a significant improvement"** (p. 13) is anecdotal, no study.

## Open questions the paper leaves

- How much RCA accuracy is lost when the RCA runs only on approximate traces (bucketed durations, masked strings)? Our work could partly answer this for kernel data: run our blueprint tools on traces with durations bucketed by a factor of 3 and see which verdicts flip.
- Does commonality + variability work for kernel event streams (syscalls, sched_switch, block I/O)? Kernel events are far more numerous but also very repetitive. Not tested by them; we could measure pattern counts on our LTTng runs.
- What is the right "sample trigger" for kernel data? Mint uses P95 outliers and rare paths. For kernel traces the equivalent might be a blueprint's decision rule firing. Our blueprints could act as triggers.
- How does Mint behave under system change (new deploys, new code paths)? Not measured.
- Which kinds of faults need the exact parameters (sampled) vs only the patterns? Their Table 3 does not break down by fault type.

## How we can use it

- **Related-work sentence (draft):** "Trace volume is a first-order cost in production: Alibaba reports 18.6 to 20.5 PB of distributed traces per day, and sampling that drops whole traces lowers trace-based RCA top-1 accuracy below 38% (Huang et al., 2025). Our work instead collects full kernel traces in a controlled setting and studies what an agent can diagnose from them; reducing their volume is complementary."
- **Method to borrow:**
  - Their cost framing: report bytes per request (or per run), bytes per second, and $ per month at a stated storage price. We can do the same for our LTTng runs (e.g., size per run and per minute, from `runs.csv` and the Trillium sizes).
  - Their "same byte budget" comparison: if we ever test reduced kernel profiles, compare blueprint accuracy at a fixed trace size, not a fixed event list.
  - Pattern + parameter split as a cheap way to summarise kernel events before giving them to the LLM agent (fewer tokens). Bloom-filter style membership could tell the agent "this PID/TID appeared in pattern X" without raw events.
- **Compare with our results:** Their overhead numbers are for app spans (+0.86% CPU, +0.21% latency, p. 12). Our LTTng kernel overhead numbers (from the VM) can be put next to them, clearly marked as a different layer. Their RCA uses span-only methods on Chaosblade faults (CPU, memory, network delay, exceptions, error returns, Table 2, p. 10) on TrainTicket, which overlaps with our Train Ticket fault families.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids were given in my brief, so none listed. Threats it raises against us: (1) "Kernel traces are too expensive to collect always-on in production; your method assumes full traces." We should state trace size per run and note LTTng snapshot / flight-recorder mode as the production path (similar in spirit to retroactive sampling). (2) "Would your blueprints still work on sampled or compressed traces?" We have not tested this; say so in threats, or run a small bucketing / dropping experiment. (3) Mint's result that RCA needs normal-case data supports our use of baseline (no-fault) runs.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on **trace collection cost**, but at the application-span layer, not the kernel layer. The paper never mentions kernel tracing, eBPF or LTTng.
- Our kernel traces are bigger per request than spans (an LTTng gate run had 2.3M kernel events; the 54 re-collected Sock Shop runs are 156.4 GB of archives, about 2.9 GB per run). Mint's argument that full collection is costly applies to us even more strongly. Its counter-finding (dropping normal data hurts RCA, p. 11) supports keeping full kernel traces for diagnosis datasets.
- Mint's split into patterns and parameters maps naturally onto kernel events: event name + fields as the pattern, PIDs, file descriptors, timestamps and latencies as parameters. Our blueprints mostly rely on exact timings (scheduling delay, futex waits, I/O latency), which is exactly what Mint coarsens for unsampled data. So Mint-style reduction would be fine for "which path ran" questions and risky for "how long did it wait" questions.
- Its RCA evaluation uses classic trace-based methods (MicroRank, TraceRCA, TraceAnomaly), no LLM agent and no encoded expert knowledge (no SOPs or runbooks). No link to blueprints, except that Mint's samplers are hand-set rules (P95, user-defined "abnormal words", p. 8), a weak form of expert knowledge.

## To verify

- Final ACM DOI and page range for ASPLOS '25 Volume 1 (this copy has the placeholder "10.1145/XXXXXX.XXXXXX", p. 1).
- Whether the ACM version fixes the Table 1 counts, the 56 vs 60 fault count, and the Fig. 14(d) label.
- Whether code was released (no link found in this PDF).
- Line colours in Fig. 14 and Fig. 15 (could not map them to systems with confidence from the rendered page).

## Terms

- Distributed trace: the record of one request as it passes through many services, made of spans linked in a tree.
- Span: one unit of work in a trace (one call), with IDs, timing and key-value attributes.
- Head sampling: deciding at the start of a request, usually at random, whether to keep its whole trace.
- Tail sampling: deciding after the request ends (at the backend) whether to keep its trace, for example keeping only errors.
- Retroactive sampling: keeping trace data briefly on each host and only sending it if a later trigger asks for it (Hindsight).
- "1 or 0" strategy: the paper's name for keeping a trace fully or dropping it fully.
- Commonality + variability paradigm: splitting data into a shared pattern (kept for everything) and variable parameters (kept only when needed).
- Sub-trace: the part of one trace that ran on a single node.
- Approximate trace: a trace rebuilt from patterns only, with variables masked and numbers shown as ranges.
- Bloom filter: a small bit array that answers "is this item in the set?" with no false "no" answers but some false "yes" answers.
- Trace coherence: keeping all pieces of one trace together so the end-to-end path is not broken.
- Miss rate: the share of trace queries by engineers that return nothing because the trace was not kept.
- A@1 (top-1 accuracy): the share of faults where the RCA method's first-ranked candidate is the true root cause.
- Compression ratio: original data size divided by compressed size; higher is better.
- Agent side (tracing agent): the process on each application host that collects and sends trace data.
- Chaosblade: an open-source chaos-engineering tool used to inject faults such as CPU or network problems.
- LCS (longest common subsequence): the longest sequence of tokens two strings share in order, used here as a similarity score.
