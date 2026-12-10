# Tracezip: online compression of distributed-tracing spans (P-129)

## Citation

- **APA:** Chen, Z., Pu, J., & Zheng, Z. (2025). Tracezip: Efficient distributed tracing via trace compression. *Proceedings of the ACM on Software Engineering*, 2(ISSTA), Article ISSTA019. https://doi.org/10.1145/3728888
- **In-text:** (Chen et al., 2025)
- **PDF:** `research-docs/papers/claude-recommendations/2025_Tracezip-Efficient-Distributed-Tracing-via-Trace-Compression.pdf`
- **Version:** arXiv preprint 2502.06318v2 (13 Apr 2025) of the ISSTA 2025 paper (p. 1). The PDF carries the ACM layout and the ACM page labels (ISSTA019:1 to :23), so PDF page N = article page N here. The final ACM version may still differ slightly.
- **Cite key:** chen2025tracezip

```bibtex
@article{chen2025tracezip,
  author  = {Chen, Zhuangbin and Pu, Junsong and Zheng, Zibin},
  title   = {Tracezip: Efficient Distributed Tracing via Trace Compression},
  journal = {Proceedings of the ACM on Software Engineering},
  year    = {2025},
  volume  = {2},
  number  = {ISSTA},
  pages   = {ISSTA019:1--ISSTA019:23},
  doi     = {10.1145/3728888}
}
```

First author and year confirmed from p. 1: Zhuangbin Chen, 2025.

## Why it matters for our paper (2–4 lines)

It is the only recent SE-venue paper on compressing trace data while it is collected. It argues that "trace everything, then compress" is an alternative to sampling. We trace everything (kernel + app spans) and our dataset is about 9 TB, so it is a reference for the discussion / threats section ("is full kernel tracing affordable?") and for the dataset storage section. It does not touch kernel traces, RCA or expert knowledge.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool (system paper) |
| Data source | OpenTelemetry spans from Train Ticket and 6 backend components (own deployment, >40 GB collected, p. 5); Alibaba production call-graph traces (26.15 GB, p. 15) |
| Scope (country, system, domain) | Cloud microservices; distributed tracing (OTel spans in JSON) |
| Period | Not stated |
| Sample size (N, unit) | 7 systems (Train Ticket + gRPC, Kafka, Servlet, MySQL, Redis, MongoDB) + 1 production dataset; sizes in GB, no count of spans given |
| Main method | Span Retrieval Tree (SRT): a prefix tree of shared key-value pairs per span name; spans are sent as "path id + unique values"; tree synced to backend by diffs |
| Evaluation (metric, baseline) | Compression Ratio (original/compressed size); baselines gzip, bzip2, lzma alone vs Tracezip + each; throughput MB/s; memory size of SRT |
| Main finding (one line, with number) | Adding Tracezip before a general compressor shrinks output by about 7% to 36% on benchmarks (Table 2, p. 14) and 35% to 44% on Alibaba data (p. 15); throughput goes from 13.78 to 109.68 MB/s (Table 3, p. 17) |

## Section-by-section notes

### Abstract
- Problem: head-based sampling may miss rare events; tail-based sampling must still collect and ingest all traces (p. 1).
- Idea: traces are very redundant, so the same data are sent again and again from services to backend. Tracezip removes this redundancy at the service side and rebuilds full traces at the backend (p. 1).
- Built inside the OpenTelemetry Collector (p. 1).

### 1. Introduction
- Rare events like tail latency need all requests traced; this costs generation, collection and ingestion (p. 2).
- Head sampling rate example: 1% (p. 2).
- Why not existing tools: offline log compressors (Logzip, CLP, uSlope etc.) are slow and need the whole dataset; gzip-style tools only see a short window, "32KB in gzip's Deflate algorithm" (p. 2).
- Claimed results: "around 10%∼45% performance gain" on top of gzip, bzip2, lzma, with "several megabytes" of memory (pp. 2-3).
- Claim: "the first online trace compression system" (p. 3). Code and data at github.com/OpsPAI/TraceZip (p. 3).

### 2. Background and Motivation
- 2.1: Standard span model (trace_id, span_id, parent, timestamps, attributes, events). Backend reassembles by IDs (p. 3).
- Scale claims: Google about 1,000 TB raw traces per day (p. 3); Netflix more than 2 billion daily requests (p. 4). No citation is given for the Google number in the text.
- 2.2 study: >40 GB of OTel traces collected with zero-code instrumentation (p. 5).
- Redundancy measure: for each KV pair, count how often it occurs; split pairs into those occurring <1,000 times vs more (p. 5).
- Finding 1: in Train Ticket about 70% of KV pairs are "highly repetitive" (p. 5). Kafka is the exception, because its spans carry message-queue data (p. 5).
- Finding 2: attribute keys share words by OTel naming convention (network.local.address, network.local.port), and values share prefixes (java.io.IIOException, java.io.EOFException) (pp. 5-6).

### 3. Methodology
- 3.1 Overview: compressor at service side, decompressor at backend entry; both hold an SRT and a dictionary; a differential update keeps them in sync (p. 6, Fig. 3).
- 3.2 Span format: spans are treated as JSON key-value sets; also said to work with Protobuf (p. 7). Key assumption, "structural locality": all spans with the same Name have the same set of keys, only values differ (p. 7).
- 3.3 SRT: a multi-way prefix tree. Non-leaf nodes hold KV pairs that are shared (universal fields). The leaf holds only the keys of unique fields (local fields: IDs, timestamps). A span is sent as one path id plus the values of its local fields (pp. 7-9).
  - Algorithm 1 (p. 8): new span name gives a new path. Known name: walk the tree; at the first unseen KV pair, branch. Then count distinct values per depth; keys with more than ψ distinct values move to the leaf; reorder keys by ascending number of distinct values; renumber paths.
  - Time fields: a time_base at the root, leaves store offsets; time_base reset e.g. every second (p. 10).
  - Nested JSON is flattened with prefixed keys; depth limit default two; deeper values become strings (p. 10).
- 3.4.1 Restructuring: put low-cardinality keys high in the tree so identical nodes merge (Fig. 5, pp. 10-11).
- 3.4.2 Mapping: a dictionary maps repeated keys/values to short base-62 ids ([0-9a-zA-Z]); keys are split on "." and "_" and each token is mapped. Values of local fields are not mapped (pp. 10-11).

### 4. Implementation
- About 3K lines of Go inside the OTel Collector; compression in the exporter (service side), decompression in the receiver (backend) (pp. 11-12).
- 4.1: each path is turned into a comma-joined string and looked up in a Go map {path: id} instead of walking a linked tree (p. 12).
- 4.2: the receiver keeps {id: path}. Only changes (new path, deleted path, dictionary changes) are sent. The OTel batch processor buffers spans, and the sync is done before a batch is released (p. 12).

### 5. Experimental Evaluation
- 5.1.1 Setup: Train Ticket (41 microservices) driven by Locust with workloads from the original Train Ticket paper; six components with "typical" workloads (p. 13). Spans serialized to JSON, sent over HTTP (p. 13).
- 5.1.2 Metric: CR = original size / compressed size (p. 13).
- 5.1.3 Baselines: no prior trace compressor exists, they say; sampling is "orthogonal"; so they use gzip, bzip2, lzma (p. 13).
- 5.2.1 Results on open systems (Table 2, p. 14): Tracezip alone CR 3.94 to 6.46. General tools: about 10 on Train Ticket, about 20 on components. Tracezip + tool gains most on Train Ticket ("30%∼35%"), least on Kafka (<10%) (p. 14).
- Their explanation (p. 15): in their lab, connection info (IPs, ports, hostnames) is fairly static, so gzip already handles it in backend components. Train Ticket has more business-logic attributes and a richer call graph, so redundancy is spread farther apart than gzip's window. They admit "Our experimental environment may not be able to accurately replicate the conditions of the production scenarios" (p. 15).
- 5.2.2 Alibaba production data: 26.15 GB raw; gzip/bzip2/lzma CR 6.55/7.30/8.52 (3.99/3.58/3.07 GB); Tracezip adds 35.1%, 43.6%, 37.8%; best is Tracezip + lzma, CR 13.69, 1.91 GB (p. 15).
- 5.3.1 Space: on one Alibaba microservice, ψ=1,000 gives SRT + maps of 2.56 MB and 33.8% gain; gain plateaus at ψ=10,000; a hard cap e.g. 5 MB (p. 16).
- 5.3.2 Time: O(m) per span, m (attributes) "typically remains below 20" (p. 16). Throughput test on one Train Ticket service, collector in a container with 1 core and 1 GB (p. 17). Tracezip CPU use is "merely 20%∼40%" of Original and +gzip (p. 18).
- 5.4 Threats: internal (benchmark choice, tuning) and external (generalization). Both are short and generic; no concrete threat is tested (p. 18).

### 6. Related Work
- 6.1 Tracing systems: Magpie, X-Trace, Dapper, Pivot Tracing, Canopy, DeepFlow (eBPF, kernel-side network tracing), OpenTelemetry (p. 18).
- 6.2 Trace use: RCA from traces (MicroRank, TraceRank, TraceAnomaly etc.), multimodal (Eadro, Nezha) (p. 19).
- 6.3 Sampling: Sieve, Sifter, SampleHST, STEAM, Hindsight (retroactive sampling) (p. 19). Tracezip claims to be complementary.

### 7. Conclusion
- Restates design; no future work list given (pp. 19-20).

### Appendices
- None. Pages 20-23 are references.

## Tables and figures explained

- **Fig. 2 (p. 5), redundancy study.** Left: about 16 Train Ticket services; "Others" (KV pairs seen ≥1,000 times) sits at about 0.65 to 0.75. Right: 8 component services; most at about 0.75 to 0.82 repetitive, but services 3 and 4 drop to about 0.3 (these are likely Kafka producer/consumer; the paper does not label the IDs). Meaning: most key-value content is repeated, so there is room for compression beyond per-message tricks. Note the threshold is an absolute count (1,000) not tied to dataset size, and only ~16 of 41 Train Ticket services are shown. Y-axis on the right says "Radio" (typo).
- **Fig. 4 / Table 1 (pp. 8-9).** Toy example of the SRT; illustration only, no result.
- **Table 2 (p. 14), main result.** Sizes in GB, CR is a ratio. Key rows for Train Ticket: Raw 21.0 GB; Tracezip alone 5.19 (CR 4.05); gzip 1.93 (CR 10.90); Tracezip+gzip 1.29 (CR 16.26), a 33.0% smaller file. So Tracezip alone is much weaker than gzip alone; its value is only as a pre-step before a normal compressor. On backend components the extra gain is 6.5% to 22.7%. In plain terms: you save roughly one fifth to one third of the already-compressed size.
  - Inconsistencies I found by recomputing from the sizes: Train Ticket bzip2 row says 30.3% but 2.41 → 1.34 GB is a 44% reduction; lzma row says 35.7% but 1.93 → 1.55 GB is about 20%. The CR ratios (1.75x, 1.24x) fit the sizes better than the % labels. Kafka Tracezip(lzma) size "0.012" must be a typo for about 0.12 (2.47/0.012 would give CR 205, not 20.58). gRPC gzip: 3.08/0.140 = 22.0, not 22.81. Also odd: Tracezip+lzma on Train Ticket (CR 13.54) is worse than Tracezip+gzip (16.26), while lzma is usually the strongest; not explained.
- **Fig. 6 (p. 16), Alibaba.** Bar heights match the text (about 4.0, 3.6, 3.1 GB down to about 2.6, 2.0, 1.9 GB). The label on the lzma bar says 19.8%, but the text says 37.8% (p. 15) and 3.07 → 1.91 GB is 37.8%. The figure label is wrong. Meaning: on real production data the gain over the best general tool is about a third, larger than in their lab, which supports the "global redundancy" argument.
- **Fig. 7 (p. 17), ψ sweep.** ψ=10: about 0.7 MB, about 13% gain; ψ=100: about 1.75 MB, about 27%; ψ=1,000: 2.56 MB, 33.8%; ψ=10,000: same as 1,000. Meaning: memory cost is a few MB and the setting is easy, because attribute cardinalities are either small or huge, with nothing in between (p. 16). Measured on one service only.
- **Table 3 (p. 17), throughput in MB/s.** Original about 14 MB/s; +gzip about 14; +Tracezip 89 to 110; +Tracezip(gzip) 61 to 69. The "8x" is mostly because JSON serialization is the bottleneck and Tracezip shrinks the data before serialization (p. 17). It is throughput of the exporter on 1 core, measured as uncompressed bytes per second, not end-to-end service latency. Odd: with ψ=1 almost all fields become local, yet throughput is already 89 MB/s; the paper does not explain where that gain comes from.

## Key findings to cite (with page numbers)

- About 70% of KV pairs in Train Ticket spans are highly repetitive (p. 5).
- Tracezip alone: CR 3.94 to 6.46 on seven systems (p. 14).
- Tracezip + gzip on Train Ticket: 1.93 → 1.29 GB, CR 10.90 → 16.26 (Table 2, p. 14).
- Alibaba 26.15 GB: lzma alone 3.07 GB (CR 8.52), Tracezip + lzma 1.91 GB (CR 13.69); gains 35.1% / 43.6% / 37.8% over gzip/bzip2/lzma (p. 15).
- SRT + maps 2.56 MB at ψ=1,000 with 33.8% gain (p. 16).
- Throughput 13.78 → 109.68 MB/s on 1 core (Table 3, p. 17); CPU use 20%∼40% of baseline (p. 18).
- gzip window limit cited as 32 KB (p. 2).

## Quotable sentences

> "Our key insight is that there exists significant redundancy among traces, which results in repetitive transmission of identical data between services and the backend." (p. 1)

> "General-purpose compression algorithms (e.g., gzip and bzip) ... can only exploit redundant information within a short sliding window (e.g., 32KB in gzip's Deflate algorithm)." (p. 2)

> "Tracezip is orthogonal to trace sampling methods and can work with log compression techniques once trace data have been efficiently transmitted to the backend." (p. 2)

> "Our experimental environment may not be able to accurately replicate the conditions of the production scenarios." (p. 15)

## Methodology weaknesses and things glossed over

- **Weak baselines.** Only gzip, bzip2, lzma. No zstd, and no long-window mode (e.g. zstd --long), which directly attacks the "32 KB window" argument the paper rests on. No log compressors (Logzip, CLP, LogShrink, uSlope) as offline upper bounds, though they cite them (p. 2).
- **Table and figure errors.** Several % values in Table 2 do not match the sizes; Kafka lzma size typo; Fig. 6 lzma label 19.8% vs 37.8% in text (pp. 14-16). The abstract range "10%∼45%" cannot be checked cleanly against this table.
- **No repeats or variance.** Every number is a single run; no error bars on throughput or CR (pp. 14-17).
- **Alibaba data use is not explained.** The Alibaba traces are call-graph records, not OTel JSON spans. How they were turned into spans, and whether the run was online or offline, is not said (p. 15).
- **Losslessness not tested.** The paper says spans are "restored to their original form" (p. 6), but deep values are converted to strings (p. 10). No round-trip check is reported.
- **Fault tolerance ignored.** What happens if a sync message is lost, the receiver restarts, or a collector scales out? Not discussed. A lost diff would make later spans undecodable.
- **Structural locality is assumed, not measured** (p. 7). Spans with optional attributes (errors, exceptions) break it; impact unknown.
- **Throughput test is narrow.** One service, 1 core, JSON over HTTP; JSON serialization is the bottleneck, so the 8x mostly measures "less JSON to write" (p. 17). OTLP/protobuf (the common production path) is not tested.
- **Space test on one service** with "diverse spans" chosen by the authors (p. 16).
- **Threats section is generic** and does not address the points above (p. 18).
- **Redundancy measure is crude.** Fixed absolute threshold of 1,000 occurrences, not normalized by dataset size (p. 5).

## Open questions the paper leaves

- How does it compare with zstd with a large window or a trained dictionary? We could answer this for our OTLP `spans.jsonl` files cheaply.
- Does the SRT idea carry over to binary, schema-based formats like CTF (LTTng), where the schema is already stored once? Our kernel traces are a natural test bed; nobody has measured it in the paper.
- What is the effect on downstream analysis (RCA accuracy) if lossy variants are used? Not asked; our blueprint tools could measure it.
- Robustness to sync loss and collector restarts. Not in our scope.

## How we can use it

- **Related-work sentence (draft):** "Full tracing produces large volumes of data. Sampling reduces it but can miss rare events, while compression keeps all events: Tracezip removes cross-span redundancy before transmission and shrinks already-compressed OpenTelemetry traces by a further 7% to 44% (Chen et al., 2025). We keep every kernel event and report the storage cost instead."
- **Method to borrow:**
  - The "universal vs local field" split is a good lens for our kernel events: fields like `prev_comm`, `next_comm`, syscall id, CPU have low cardinality; timestamps and some pointers have high cardinality. This explains why kernel traces compress well and where they do not.
  - Report storage the way they do: raw size, size after a standard compressor, CR. For our ~9 TB dataset, a small table "raw CTF vs zstd vs xz per modality, on a sample of runs" would answer the reviewer cost question with numbers. A cheap measurement on one run: `zstd -19 --long=27 -T0 -k <stream>` and `xz -9 -T0 -k <stream>`, then compare sizes with `du -b`. I have not measured this; it is a suggestion.
- **Compare with our results:** Their sizes are GB-scale per system (21 GB for Train Ticket, p. 14). Our kernel modality is much larger per run. We should state that their technique targets JSON spans, not kernel event streams, so their CRs do not transfer to our CTF data.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may say "full kernel tracing of every request is too costly for production, so the method is impractical." This paper supports the view that the field now treats "collect all, reduce volume by compression" as a valid answer to sampling. It does not cover kernel overhead (CPU cost of LTTng at collection time), so we still need our own overhead numbers. No PLAN.md ids checked; to map later.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Observability data cost:** direct link. Our dataset is about 9 TB, mostly kernel traces. Tracezip is about shrinking trace volume, and gives a measurement style (CR vs gzip/bzip2/lzma, memory cost, throughput) we can reuse for a storage table in the dataset paper.
- **App traces:** direct link for our `spans.jsonl` (OTLP JSON from Train Ticket and Sock Shop). This is exactly Tracezip's input format and one of its benchmarks (Train Ticket). We could run their released tool on our span files.
- **Kernel traces:** indirect only. LTTng CTF already stores event layouts once in metadata and payloads in binary, so the "same span name has the same keys" saving that Tracezip exploits is already built into CTF. Remaining redundancy is in repeated field values, which the SRT idea could target, but the paper does not test this.
- **Agentic RCA / expert knowledge:** no direct link. No runbooks, SOPs, RCA or LLMs in the paper.

## To verify

- Page numbers come from the arXiv v2 PDF; check against the ACM Digital Library version before final citation.
- Which service IDs in Fig. 2 (right) are Kafka; the paper does not label them.
- Whether "10%∼45%" in the abstract (p. 2-3) was computed from a corrected Table 2.
- The released repo (github.com/OpsPAI/TraceZip, p. 3) for how the Alibaba data were converted into spans.

## Terms

- Span: one unit of work in a distributed trace (one service operation), with IDs, timestamps and key-value attributes.
- Head-based sampling: deciding at the start of a request, usually at random, whether to trace it.
- Tail-based sampling: tracing every request, then keeping only interesting traces (slow, errors) after they finish.
- Compression Ratio (CR): original size divided by compressed size; higher means smaller output.
- Span Retrieval Tree (SRT): Tracezip's prefix tree that stores key-value pairs shared by many spans so each span can be sent as a short path id.
- Universal field: a span field with few distinct values, stored once in the tree.
- Local field: a span field with many distinct values (IDs, timestamps), sent with every span.
- ψ (psi) threshold: the number of distinct values above which a field is treated as local.
- Differential synchronization: sending only the changes to a shared structure, not the whole structure.
- OpenTelemetry Collector: a standard agent/service that receives, processes and exports telemetry (spans, metrics, logs).
- Zero-code instrumentation: adding tracing to an application through agents or libraries without editing its source code.
- Sliding window (in gzip): the recent span of data (32 KB in Deflate) where the compressor looks for repeats; repeats farther back are missed.
- Structural locality: the assumption that all spans with the same name have the same set of keys.
