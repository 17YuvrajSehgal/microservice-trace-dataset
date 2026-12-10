# STEAM: Observability-Preserving Trace Sampling

Page convention: "p. X" is the PDF page (1 to 12). The printed proceedings page is 1749 + X (p. 1 = 1750, p. 12 = 1761).

## Citation

- **APA:** He, S., Feng, B., Li, L., Zhang, X., Kang, Y., Lin, Q., Rajmohan, S., & Zhang, D. (2023). STEAM: Observability-preserving trace sampling. In *Proceedings of the 31st ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE '23)* (pp. 1750–1761). ACM. https://doi.org/10.1145/3611643.3613881
- **In-text:** (He et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/3611643.3613881.pdf`
- **Version:** Published (ACM camera-ready, ESEC/FSE '23, San Francisco, December 3–9, 2023). Not a preprint. Received 2023-05-18, accepted 2023-07-31 (p. 12).
- **Cite key:** he2023steam

```bibtex
@inproceedings{he2023steam,
  author    = {He, Shilin and Feng, Botao and Li, Liqun and Zhang, Xu and Kang, Yu and Lin, Qingwei and Rajmohan, Saravan and Zhang, Dongmei},
  title     = {STEAM: Observability-Preserving Trace Sampling},
  booktitle = {Proceedings of the 31st ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (ESEC/FSE '23)},
  year      = {2023},
  pages     = {1750--1761},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3611643.3613881}
}
```

First author and year confirmed from the ACM reference format on p. 1: Shilin He, 2023. File name kept.

## Why it matters for our paper (2–4 lines)

STEAM shows that what you keep decides what RCA can find: uniform 0.1% to 1% sampling throws away exactly the rare slow and error traces that diagnosis needs (p. 1–2, p. 9). That is a direct argument for our choice to record full, unsampled kernel and app traces inside each labelled run window. It also warns us: biased sampling changes the data distribution, so any blueprint rule built on rates, percentiles or ratios would break on sampled data (the authors say this themselves, p. 10). Use in: related work (data reduction for observability), method (why we do not sample), discussion/threats (cost of always-on kernel tracing).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool (tail-based trace sampler inside the OpenTelemetry Collector) |
| Data source | Distributed traces (OpenTelemetry spans) only. No metrics, logs or kernel traces |
| Scope (country, system, domain) | 4 benchmark microservice apps (Train Ticket, Social Network, Media Service, Online Boutique) on a 12-VM Azure Kubernetes cluster, plus one Microsoft production control-plane system (p. 6) |
| Period | Not stated. Fault experiment: 7 min normal + 7 min fault (p. 9) |
| Sample size (N, unit) | 32,253 to 162,833 traces per benchmark; 73,965 production traces; test sets 12,902 to 58,110 traces (Table 2, p. 7) |
| Main method | GNN (graph isomorphism network) trace embeddings trained with triplet loss on triplets made by ordered logic clauses (expert rules for "which trace is more similar"), then fastDPP (cluster-parallel determinantal point process) to pick a mutually dissimilar subset (p. 4–6) |
| Evaluation (metric, baseline) | Triplet accuracy; coverage and entropy of trace types (operation, structure, latency bucket, combo) at 1% sampling; sampling latency; qualitative fault detection plots. Baselines: Uniform, PERCH, Sifter, Contrast (TraceCRL + DPP) (p. 6–7) |
| Main finding (one line, with number) | At 1% sampling on Train Ticket, STEAM keeps over 90% of trace types on every perspective while uniform keeps about 28% of combo types (p. 7–8) |

## Section-by-section notes

### Abstract
- Problem: most tracing frameworks use uniform sampling to cut overhead. Traces are long-tailed, so rare but important traces vanish (p. 1).
- Method: GNN trace representation + domain knowledge as logic clauses + scalable sampling that favours dissimilar traces (p. 1).
- Implementation: on OpenTelemetry, about 1.6K lines of Go and 2K lines of Python (p. 1).
- Claim: about 15,000 traces processed in about 4 seconds (p. 1).

### 1. Introduction
- Motivating numbers: Uber has thousands of microservices, Netflix over 500 and more than 2 billion daily requests; Google estimated at about 1,000 TB of raw traces per day (p. 1).
- Fig. 1 (production system, log scale): the top operation is about 75% of traces. After uniform sampling at 0.1%, the operations "ListPools", "Refresh" and "GetStatus" have zero traces left (p. 2). So an engineer debugging those APIs would find nothing.
- Long tail exists on three axes: operation, latency (Fig. 1c, "SendReq"), and structure type (Fig. 1d, "GetCluster", types A–F) (p. 2).
- Ad-hoc rules per operation do not scale because operations change over time (p. 2).
- They propose two metrics: coverage (share of trace types kept) and entropy (how balanced the kept set is) (p. 2).
- Prior biased samplers (PERCH [20], Sifter [21]) lack quantitative evaluation and miss structure or latency (p. 2).
- Contributions: (1) first to define observability-preserving sampling with two metrics; (2) STEAM with logic-clause domain knowledge; (3) OpenTelemetry implementation, evaluated on 4 benchmarks + production (p. 2). Per-trace overhead claimed about 15 ms (p. 2).

### 2. Background
- Observability from control theory (Kalman); logs, metrics, traces as "three pillars"; this paper is trace-only (p. 2).
- Head sampling: decision at the root span, knows nothing, so random. Tail sampling: decision after all spans exist, costs caching and compute, but can use status code and latency. STEAM is a tail sampler (p. 3).
- Graph contrastive learning: make two augmented copies of a graph (drop nodes, mask features) as positives, another graph as negative (p. 3).

### 3. Observability-Preserving Trace Sampling
- Coverage = t/T, where T is the number of trace types before sampling and t after (p. 3).
- Entropy: a set with 100% coverage but dominated by one type is "less informative", so entropy measures balance (p. 3).
- Objective: pick a subset where each trace is as dissimilar from the others as possible. Two questions: how to measure trace similarity, and how to pick a dissimilar subset (p. 3).
- Note: "observability" is defined only through these two proxies. There is no link to whether a downstream task (RCA) actually gets better. That link is only shown qualitatively later (Sec. 5.5).

### 4. STEAM Overview
- Sits in the processor stage of the OpenTelemetry Collector (receiver, processor, exporter) (p. 3).
- Two phases: offline training (GNN + logic clauses), online sampling (batches, embed, fastDPP) (p. 4).
- Dynamic model update: cache the latest traces and retrain to handle drift (p. 4). No experiment tests this.

#### 4.1 Graph-based Trace Representation
- Graph isomorphism network over span nodes with attributes: service name, operation name, status, latency, URL, IP (p. 4).
- Why not contrastive augmentation: it creates traces that cannot exist, and it ignores that some differences matter more (status 200 vs 404 matters more than 200 ms vs 400 ms) (p. 4).
- Training: triplets (A, B, C) meaning "A is closer to B than to C"; triplet loss with cosine distance, margin fixed (p. 4).

#### 4.2 Incorporating Domain Knowledge
- Expert knowledge is written as logic clauses H ← P1 ∧ ... ∧ Pn (Horn-clause style) (p. 4–5).
- Predefined difference functions: StructureDiff, LatencyDiff, StatusDiff, LevelDiff (depth at which traces first differ), SpanNameDiff, SpanCountDiff (p. 5).
- Importance is encoded by the ORDER of the clauses: structure first, then latency. Engineers can swap the order if latency matters more (p. 5). This is the key "expert knowledge" mechanism.
- Training data: sample three traces with replacement, keep the triplet if any clause holds; dedupe. To fight the long tail, bucket traces by a DFS hash of service+span names and sample buckets with an inverse-frequency (IDF-like) probability (p. 5).

#### 4.3 Representative Sampling
- DPP picks diverse items given a similarity kernel and budget K. Costs O(N²) for the kernel and O(K²N) for sampling (p. 5).
- fastDPP: split traces into C groups by repeatedly 2-means splitting the largest group (to keep groups balanced), give each group a budget inversely proportional to its density (max centre-to-member distance), run DPP per group in parallel, merge (p. 6).
- Streaming K-means keeps centres across batches (p. 6).
- Note: the text says the budget is "inversely proportional to the density values" where density is the max distance. A larger max distance means a more spread group, which should get more budget. The wording reads backwards relative to the intuition given in the same paragraph ("a less dense group ... should have a larger sampling budget"). It depends on how "density" is turned into a number; the paper does not give the formula (p. 6).

### 5. Experiments

#### 5.1 Experimental Settings
- 4 benchmarks on Azure Kubernetes, 12 VMs, each "2 vcpu (16 cores) and 8 GB memory" (p. 6). The "2 vcpu (16 cores)" is self-contradicting.
- Load from Locust (p. 6). The workload mix is not described.
- Production: Kubernetes-like worldwide system, control-plane traces (create/delete/update VMs, network, storage) (p. 6).
- Train/validation/test split, but how (random or by time) is not stated (p. 6).
- Baselines: Uniform (head sampling), PERCH (count embeddings + extreme clustering, extended to use the same features), Sifter (word2vec-like span reconstruction loss as weight), Contrast (TraceCRL GNN + vanilla DPP) (p. 6–7).
- Implementation: triggers by time tick (e.g., 30 s) or batch size (e.g., 10K). GNN: 2 layers, 32 hidden, PyTorch 1.10, one P100, lr 1e-3, batch 1024, margin 0.1 (p. 7).

#### 5.2 Trace Representation
- Metric: accuracy on held-out triplets (does cosine(A,B) > cosine(A,C)?) (p. 7).
- Table 3: STEAM 0.912–0.974; PERCH 0.783–0.860; Contrast 0.636–0.671; Sifter 0.372–0.672 (p. 7).
- Big weakness: the test triplets are labelled by the same logic clauses STEAM is trained on. STEAM is tested on the rule it learned. The baselines never saw these rules. So this table shows "STEAM learned the rules", not "STEAM measures similarity better" in any neutral sense. Sifter below 0.5 on two apps means worse than a coin flip on this task.

#### 5.3 Trace Sampling
- Trace types are labelled on four perspectives: operation, structure (exact same span names and parent-child links), latency (bucketed, e.g., <200 ms, 200–400 ms, bins chosen from the distribution), and combo (all three) (p. 7).
- Default sampling rate 1% (p. 7).
- Fig. 5 coverage: STEAM highest everywhere; over 90% on all perspectives for Train Ticket; uniform keeps about 28% of combo types (p. 7–8).
- Fig. 6 entropy: STEAM highest; latency entropy is small for everyone because there are few latency bins (p. 8).
- Fig. 7 (Train Ticket, varying rate): STEAM reaches 100% combo coverage above 5%. Its entropy rises then falls as the rate grows, because once all rare traces are in, only common traces are added (p. 8).
- Table 4 (IP-set coverage, Train Ticket): STEAM and Contrast both 1.00; Uniform and PERCH 0.47; Sifter 0.65. Entropy STEAM 6.23 vs Contrast 5.86 vs Uniform 3.65 (p. 8).
- Note: structure and latency are both inputs to the logic clauses (clauses 1–3) and also the axes on which coverage is scored. The training signal and the evaluation axes overlap, which favours STEAM.

#### 5.4 Overhead
- Measured on CPU, 5 repeats averaged, preprocessing excluded (p. 8).
- Train Ticket test set 58,110 traces, 1% rate, 581 sampled. "Sampling latency" = total time / 581 (p. 8).
- Fig. 8 left: STEAM about 15 ms, Sifter similar, Contrast about 30 ms, PERCH about 95–100 ms (read from the plot, p. 8).
- End-to-end: about 15,000 traces in about 4 s on one collector (p. 8).
- Fig. 8 right: from 1 cluster (vanilla DPP, about 30 ms) to 16 clusters (about 15 ms) is 2x faster; flat after 16; coverage stays about 0.9 (p. 8–9).
- Note: "15 ms per trace" is per KEPT trace. Per incoming trace it is about 100x smaller (15,000 traces in 4 s is about 0.27 ms each). The claim of "low overhead ~15 ms per trace" on p. 2 can mislead. Preprocessing is excluded, and the cost of buffering complete traces for tail sampling (memory) is not measured.

#### 5.5 Trace Sampling with Faults
- Train Ticket, faults on 5 core services, 3 pod replicas each, Chaos Mesh: pod failure and 1-second network delay. 7 min normal then 7 min fault (p. 9).
- Only 2 services (basic-service, travel-service) shown "due to the page limits" (p. 9).
- Fig. 9: STEAM's sampled latency distribution is flatter; Origin and Uniform pile up at low latency (p. 9).
- Fig. 10: STEAM keeps more 201, 500 and "Others" status codes; Uniform and PERCH keep almost no 500 or "Others" (p. 9).
- Fig. 11: P95 latency and error counts computed from the sampled traces per 1-minute window. STEAM's P95 spikes at time "9", others after "11" (p. 9). For uniform sampling, max P95 about 20 ms on travel-service (p. 9).
- "Diagnosis" here means: run the same per-service alert and see which service fires. No accuracy, no ranking metric, no repeats.

#### 5.6 Trace Sampling on Production Traces
- Triplet accuracy: Sifter 0.850, PERCH 0.768, Contrast 0.594, STEAM 0.939 (p. 10). They say STEAM beats them "by 10%, 22%, and 58%" (relative improvement, p. 10).
- Fig. 12: combo coverage STEAM 0.7 vs best baseline about 0.32 (p. 10).

### 6. Threats to Validity
- Data quality: missing, incomplete or delayed traces can bias the model (p. 10).
- Domain knowledge may be wrong; detecting clause conflicts is future work (p. 10).
- Applicable scenarios: sampling changes the data distribution, so it is not fit for trend comparison on aggregates; it "fits very well" when minority traces matter, "e.g., root cause analysis" (p. 10).

### 7. Related Work
- Tracing systems: X-Trace, Dapper, Canopy, OpenTelemetry/Jaeger/Zipkin/Lightstep (p. 10).
- Trace uses: temporal provenance (Zeno), latent error prediction (Zhou et al.), PCatch (p. 10).
- Sampling: Sieve [14], PERCH [20], Sifter [21], TraceCRL [47]. Gap claimed: no quantitative evaluation, and missing structure or latency (p. 10).

### 8. Conclusion
- Restates: two metrics, GNN with domain knowledge, efficient sampling, OpenTelemetry, helps detection and diagnosis (p. 10).

### 9. Data Availability
- Only: redeploy the four apps and rerun synthetic load "following Sec. 5.1" (p. 10). No traces, no code, no logic-clause file, no Locust scripts released (as far as the paper says). Production data not available.

### References
- 52 references (p. 11–12). Useful: Sifter [21], PERCH [20], Sieve [14], TraceCRL [47], Train Ticket [48], DeathStarBench [8], Sage [7], Sambasivan request-flow comparison [35].

## Tables and figures explained

- **Fig. 1 (p. 1, seen as image):** log-scale bar charts from production. (a) GetAuth is about 10^4.5 traces, others 10^3 or less. (b) after 0.1% uniform sampling, several bars are gone (ListPools, Refresh, GetStatus). (c) SendReq latency: counts fall about 100x from the 0–0.25 s bin to the 1.75–2 s bin, with a small bump at >2 s. (d) GetCluster structures: type A about 10^3, E and F near 10^0. Meaning: rare = what you lose.
- **Fig. 2, 3, 4 (p. 3, 4, 6):** architecture, GNN training, and fastDPP diagrams. Not result-carrying; read from text only, not rendered as images.
- **Table 1 (p. 6):** three example clauses (same structure beats different structure; among same structure, closer latency wins; among different structures, deeper first difference wins).
- **Table 2 (p. 7):** dataset sizes. Train Ticket 41 services, 245 span names, 162,833 traces; production 335 services, 589 span names, 73,965 traces. Production has fewer traces than Train Ticket, so "much higher complexity" (p. 10) is about structure, not volume.
- **Table 3 (p. 7):** triplet accuracy. STEAM +0.10 to +0.12 over PERCH on every app. See circularity note above.
- **Fig. 5 (p. 7, seen):** coverage bars. Train Ticket latency: Uniform about 0.15, STEAM about 0.95. Social Network combo: Uniform about 0.3, STEAM about 0.75. Media Service: Sifter is near 0.15 on most axes. So the gain is largest on latency and combo, where the tail is.
- **Fig. 6 (p. 8, seen):** entropy bars. Train Ticket combo: Uniform about 3.4, STEAM about 5.6. Entropy is in bits (log base not stated; to verify). Latency entropy under 1 for all methods.
- **Fig. 7 (p. 8, seen):** at 1% rate, combo coverage STEAM about 0.9, PERCH about 0.55, Uniform and Contrast about 0.28, Sifter about 0.2. STEAM reaches 1.0 at 5%; PERCH reaches about 0.95 only at 20%. So STEAM gets the same coverage with roughly 4x fewer kept traces. STEAM entropy peaks about 5.6 near 0.5–1% and falls to about 4.4 at 20%.
- **Table 4 (p. 8):** IP-set coverage. Contrast ties STEAM on coverage (1.00). So for span-level attributes the logic clauses add little over plain contrastive learning; STEAM wins only on entropy (6.23 vs 5.86).
- **Fig. 8 (p. 8, seen):** left, sampling latency per kept trace; right, latency vs cluster count with coverage line flat about 0.9–0.95.
- **Fig. 9 (p. 9, seen):** latency density, log x-axis, basic and travel services. STEAM shows a visible right-side bump (slow traces); Origin/Uniform almost none.
- **Fig. 10 (p. 9, seen):** status-code probability, log y. STEAM keeps 201 at about 0.3 (vs about 0.02 in Origin for basic-service).
- **Fig. 11 (p. 9, seen):** top: P95 latency over 13 normalized time steps. Left (basic): STEAM rises from step 9 and reaches about 250 at 13; PERCH about 190 at 13. Right (travel): STEAM peaks about 65 at step 12; PERCH about 55 at step 11. Bottom: error counts. Left: STEAM spike of 10 at step 8, Sifter 5 at step 9. Right: STEAM and Sifter both about 22 at step 9; Uniform peaks about 18 at step 10. So on the travel error plot, STEAM is NOT earlier than Sifter; they tie. The text's "earlier than all" claim is only clearly true for some panels. There is no "Origin" (unsampled) line, so we cannot see the true P95 or when the fault actually started. The x-axis unit ("normalized time") is not explained, and the fault start step is not marked. Contrast is missing from these plots.
- **Fig. 12 (p. 10, seen):** production coverage: operation STEAM 1.0 vs Uniform about 0.63; combo STEAM 0.7 vs best baseline about 0.32. Entropy: STEAM highest on operation, structure and combo, but on latency Sifter (about 1.2) looks higher than STEAM (about 1.0). The text says STEAM obtains the highest entropy, which the plot does not support for latency.

## Key findings to cite (with page numbers)

- Under 0.1% uniform sampling, three production operations kept zero traces (p. 2).
- The top-1 operation is about 75% of all production traces (p. 2).
- At 1% sampling on Train Ticket, uniform keeps about 28% of combo trace types; STEAM over 90% (p. 7–8).
- STEAM reaches 100% combo coverage at sampling rates above 5% (p. 8).
- Production: combo coverage 0.7 for STEAM vs about 0.32 for the best baseline (p. 10).
- Triplet accuracy on production: STEAM 0.939, Sifter 0.850, PERCH 0.768, Contrast 0.594 (p. 10).
- Sampling latency about 15 ms per kept trace; about 15,000 traces in about 4 s per collector (p. 8).
- Uniform-sampled P95 on travel-service tops out about 20 ms, missing slow traces (p. 9).
- Authors' own limit: biased sampling changes the distribution, not fit for aggregate trend analysis (p. 10).

## Quotable sentences

> "the minorities are likely to be more critical than the majority of traces since the former (high latency and abnormal structure, respectively) could reflect some potential issues and should never be missed after the sampling." (p. 2)

> "two traces should be less similar if their status codes are different (e.g., 200 vs. 404) compared with the latency difference (e.g., 200ms vs. 400ms)." (p. 4)

> "we use the order (the ID column) of logic clauses to incorporate their relative importance." (p. 5)

> "The sampling proposed in this work will change the distribution of the original data, therefore, it might not be appropriate for scenarios that heavily relies on the data distribution" (p. 10)

> "it fits very well the scenarios where the minority traces are important (e.g., root cause analysis)." (p. 10)

## Methodology weaknesses and things glossed over

- **Circular representation test.** Test triplets are made by the same logic clauses used for training (p. 5, p. 7). Baselines are scored on rules they never saw. Table 3 does not show neutral similarity quality.
- **Metric overlap.** Coverage axes (structure, latency) are the same properties the clauses rank (Table 1). STEAM is optimised for what it is scored on.
- **"Observability" = coverage + entropy only.** No downstream task metric. RCA is claimed as a beneficiary (p. 10) but never measured (no top-k, no accuracy).
- **Fault study is anecdotal.** One app, two fault types, 7+7 minutes, 2 of 5 services shown, no repeats, no detection delay statistics, no unsampled reference line (p. 9). Some panels show ties (Fig. 11 bottom right), not the claimed lead.
- **Biased P95.** STEAM's "higher P95" is partly because it over-samples slow traces by design. In normal periods this inflation would also raise false alarms against a fixed threshold. Not discussed.
- **No variance for effectiveness.** Only overhead is repeated 5 times (p. 8). Coverage and entropy are single numbers with no spread or test.
- **Overhead framing.** 15 ms is per kept trace; preprocessing and tail-buffer memory are excluded (p. 8).
- **Split and latency bins undefined.** How train/test traces were split, and the exact bin edges, are not given (p. 6–7). If split is random (not by time), near-duplicate traces leak between train and test.
- **Hardware typo** "2 vcpu (16 cores)" (p. 6).
- **Text vs figure mismatch** on production latency entropy (Fig. 12) and on "earlier than all" (Fig. 11).
- **No artefact.** Data availability says to recollect traces yourself (p. 10). Logic clauses beyond Table 1 not listed. Results not reproducible as published.
- **Drift / retraining** is claimed (p. 4) but not evaluated.
- **Trace-only.** Faults like CPU throttling or noisy neighbours that do not change span structure or status, only small latency shifts, are not tested.

## Open questions the paper leaves

- Does diversity sampling actually improve RCA accuracy (ranking the root-cause service), not just coverage? Our labelled runs with full traces could test this: subsample our app traces with uniform vs diversity rules and re-run our blueprints. Feasible but not in scope now.
- Which faults leave no trace-level sign at all, so any trace sampler is blind? Our kernel-only problems (e.g., cgroup CPU caps, lock contention, noisy neighbour) are direct evidence. Yes, we can answer this.
- Can the same "keep rare, keep diverse" idea apply to kernel event streams, where volume is far larger? Open; we record full LTTng sessions per run and could measure what a sampler would lose.
- How to correct aggregates (P95, error rate) after biased sampling (e.g., inverse-probability weights)? Not addressed.
- How do wrong or conflicting clauses hurt? Left as future work (p. 10).

## How we can use it

- **Related-work sentence (draft):** "Trace volume is usually reduced by sampling, but uniform sampling drops the rare slow and failing requests that diagnosis depends on; STEAM keeps diverse traces with a GNN and expert-ordered similarity rules (He et al., 2023). We avoid this trade-off for evaluation by recording full kernel and application traces within each labelled run window."
- **Method to borrow:** (1) Coverage of "types" as a dataset diversity measure: we could report coverage of problem families, environments and symptom types in our 1079 runs. (2) Ordered rules as a way to encode priority of expert knowledge; our blueprints already encode decision rules, but STEAM's ordering idea is a simple, citable precedent for "which evidence wins when rules disagree".
- **Compare with our results:** STEAM encodes expert knowledge as a few ordered logic clauses used only to train a similarity model; the knowledge never reaches the person diagnosing. Our blueprints encode a whole diagnosis procedure (mechanism, signal, decision rule, limits) that the agent follows and the tool checks. Different level: STEAM decides what data to keep; we decide what the data means.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may say "always-on kernel tracing is too expensive in production; real systems sample." STEAM gives us two answers: sampling loses exactly the rare evidence RCA needs (p. 2, p. 9), and biased sampling breaks distribution-based rules (p. 10), which several of our blueprint decision rules use (ratios, percentiles, rates). Also a threat to us: if a reviewer asks "would your blueprints still work on sampled traces?", we have no experiment; we should state this as a limit. (No PLAN.md ids checked; to verify.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Data reduction vs. RCA evidence: STEAM is about application (span) traces only, but its core result (rare events vanish under uniform sampling; biased sampling distorts aggregates) applies directly to kernel trace volume decisions in our collection.
- Shared benchmark: Train Ticket is used in both (their deployment: 41 services, 245 span names, p. 7).
- Fault types overlap with ours in spirit (pod failure, 1 s network delay via Chaos Mesh, p. 9), but they have no ground-truth RCA scoring.
- No kernel tracing, no LLM or agent. Expert knowledge encoding is only the logic-clause link above.

## To verify

- Entropy log base (bits or nats) is not stated in the paper.
- Whether STEAM code or data were released anywhere outside the paper (paper says nothing beyond Sec. 9).
- The exact fastDPP budget formula (paper wording on "inversely proportional to density" is ambiguous, p. 6).
- Figure values marked "about" were read from plots by eye, not from printed numbers.
- Links to our PLAN.md reviewer ids not checked.

## Terms

- Distributed trace: a record of one request as it passes through many services, made of linked spans.
- Span: one timed step of a request inside one service, with a name, parent, status code and duration.
- Head sampling: deciding to keep or drop a trace at its very start, before anything is known about it (so in practice random).
- Tail sampling: deciding to keep or drop a trace after it is complete, so latency and errors can be used.
- Long-tail distribution: a few kinds of items are very common and many kinds are rare.
- Coverage (STEAM): the share of distinct trace types that are still present after sampling.
- Entropy (STEAM): a number that is high when the kept traces are spread evenly across types and low when one type dominates.
- Graph neural network (GNN): a neural network that turns a graph (here, a trace tree) into a vector.
- Graph isomorphism network (GIN): a GNN design that is good at telling different graph shapes apart.
- Triplet loss: a training rule that pulls an anchor closer to a "similar" example than to a "different" one by at least a margin.
- Contrastive learning: training a model to tell similar items from different ones, often by making altered copies of the same item.
- Logic clause: an if-then rule (conclusion if condition 1 and condition 2 ...), here used to say which of two traces is more similar.
- Determinantal point process (DPP): a sampling method that prefers picking items that are different from each other.
- fastDPP: STEAM's faster DPP that splits traces into balanced clusters and samples each cluster in parallel.
- OpenTelemetry Collector: the standard service that receives, processes and exports telemetry; STEAM runs in its processor stage.
- Chaos Mesh: a Kubernetes tool for injecting faults like pod failures and network delays.
- P95 latency: the latency below which 95% of requests finish.
