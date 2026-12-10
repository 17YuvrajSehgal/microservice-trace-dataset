# Sifter: biased tail-based sampling of distributed traces (Las-Casas et al., SoCC 2019)

## Citation

- **APA:** Las-Casas, P., Papakerashvili, G., Anand, V., & Mace, J. (2019). Sifter: Scalable sampling for distributed traces, without feature engineering. In *ACM Symposium on Cloud Computing (SoCC '19)*, November 20-23, 2019, Santa Cruz, CA, USA (pp. 312-324). ACM. https://doi.org/10.1145/3357223.3362736
- **In-text:** (Las-Casas et al., 2019)
- **PDF:** `research-docs/papers/claude-recommendations/3357223.3362736.pdf`
- **Version:** Published ACM version (13 pages). Page numbers below are the proceedings page numbers printed on each page (312-324). PDF page = proceedings page minus 311 (so p. 319 = PDF page 8).
- **Cite key:** lascasas2019sifter

```bibtex
@inproceedings{lascasas2019sifter,
  author    = {Las-Casas, Pedro and Papakerashvili, Giorgi and Anand, Vaastav and Mace, Jonathan},
  title     = {Sifter: Scalable Sampling for Distributed Traces, without Feature Engineering},
  booktitle = {ACM Symposium on Cloud Computing (SoCC '19)},
  year      = {2019},
  pages     = {312--324},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3357223.3362736}
}
```

First author and year confirmed from the ACM reference block on p. 312: Pedro Las-Casas, 2019. Affiliation for all four authors: Max Planck Institute for Software Systems (p. 312).

## Why it matters for our paper (2-4 lines)

Sifter is the standard reference for "keep only the interesting traces". It decides what trace data survives into storage, which is exactly the data an RCA tool later needs. It keeps traces whose structure (event order) is unusual and ignores timing (p. 322). Many of our problems (CPU caps, noisy neighbours, slow disks) change timing and kernel behaviour, not request structure. So Sifter-style sampling would likely throw away the evidence our blueprints rely on. Useful in related work and discussion (data collection cost vs RCA needs; why we keep full kernel traces per run).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + system (online trace sampler) |
| Data source | Application-level distributed traces (X-Trace events; Jaeger/Zipkin converters) (p. 318) |
| Scope (country, system, domain) | HDFS on a 9-node cluster; DeathStar social network (36 microservices, one machine); 676 production traces from an unnamed "large internet company" (p. 319) |
| Period | Not stated |
| Sample size (N, unit) | HDFS 70,966 traces; DeathStar 15,148 traces; Production 676 traces (Table 1, p. 319). Most experiments replay 1,000 traces (p. 319-321) |
| Main method | Small 2-layer neural "language model" over N=5 label paths of the trace DAG; trained online on every trace; prediction loss = "how unusual"; loss mapped to a sampling probability via a window of the last k=50 losses (p. 317-318) |
| Evaluation (metric, baseline) | Loss and sampling-probability plots; share of each API type in the sample; MSE vs equal split (Table 2); latency per decision. Baselines: uniform random sampling, hierarchical clustering [17], and "Lifter" (linearized ablation) (p. 319-322) |
| Main finding (one line, with number) | With target rate 1%, rare HDFS write traces got average sampling probability 0.3325 vs 0.0084 for common reads (about 40x), at 3-20 ms per decision (p. 319, 322) |

## Section-by-section notes

### Abstract

- Most tracers sample uniformly at random. This keeps many redundant common-case traces (p. 312).
- Sifter biases sampling toward edge-case code paths, rare request types and anomalies. It builds an unbiased low-dimensional model of common behaviour from the trace stream and samples traces the model fits badly (p. 312).
- Claims: biases toward anomalies, robust to noise and heterogeneity, efficient, scalable, adapts to workload change (p. 312).

### 1. Introduction

- Sampling is per request: the whole end-to-end trace is kept or dropped (p. 312).
- The most valuable traces for troubleshooting are edge-case and anomalous ones, but random sampling mostly keeps normal ones (p. 312).
- Three challenges: (1) no hand-made features, but raw trace features are very high-dimensional; (2) robust to noise (timing differences) and to mixed instrumentation detail; (3) fast, scalable, online (p. 312).
- Idea: keep a small fixed-size probabilistic model of execution paths. Because the model is small, it can only learn the most common paths. Inspired by neural language modeling (p. 312).
- The model is updated with every trace, not only sampled ones, so it stays unbiased (p. 313).
- Implemented in Python + TensorFlow; supports X-Trace, Jaeger, Zipkin. Evaluated on HDFS, YARN, Spark, DeathStar and production traces (p. 313). Note: YARN and Spark are named here but no YARN or Spark results appear in Section 7 (see weaknesses).
- Contributions: unbiased probabilistic model from traces; prediction loss as the outlier signal; Sifter design; implementation and evaluation (p. 313).

### 2. Motivation

- 2.1: Traces record events plus causal order and concurrency across all components. This is what makes them useful for diagnosis (p. 313).
- 2.2 (Fig. 1): pipeline = generate trace on the request path, route via pub/sub (Kafka, Scribe), aggregate in a sharded backend by request ID, process, store. Each trace is processed in isolation (p. 313).
- 2.3: Sampling rates can be as low as 0.1% (Dapper) (p. 313). Head-based sampling (Dapper, Canopy) decides at request entry, so it is random and blind to content. Tail-based sampling records everything, then decides after the trace is complete, paying the generation cost but saving processing and storage (p. 313-314, Fig. 2).
- Claim: runtime trace generation cost is "not dominant" compared to processing, querying and storage (p. 314). No number is given for this.

### 3. Limitations of existing approaches

- 3.1 Feature engineering: prior samplers use hand features such as request latency (Canopy) (p. 314). Hand features only cover what developers predict in advance, and are often added only after a problem happened (p. 314). Authors want features learned, not engineered.
- 3.2 Operational requirements: graph kernels + clustering [21] are offline only; hierarchical clustering [17] needed a special sliding window; Magpie uses approximate string edit distance and nearest-centroid (p. 314-315). All prior methods keep state that grows with the number of traces seen or sampled (p. 315).
- 3.3 Goal: a function S_alpha(T, Theta) -> rho, Theta' that keeps average rate alpha, has O(1) cost per decision, bounded memory B, and no engineered features (p. 315).

### 4. Challenges

- 4.1 Primer: events are like log statements with timestamps, host, PID, TID (p. 315). Facebook traces have thousands of events; their Hadoop/Spark traces have hundreds of thousands (p. 315). The key content is happened-before order; this is what separates traces from logs and metrics (p. 315). A trace is a DAG; span trees map into DAGs (p. 315).
- 4.2 Heterogeneous annotations: event text is free-form. Sifter uses only the event origin (source file + line number) as a label (p. 316).
- 4.3 Structure: a bag of label counts misses ordering. Enumerating all paths explodes. Two bets: the number of "high signal" paths is manageable, and useful paths are short (p. 316).
- 4.4 Approximate matching: exact matching fails. Their HDFS dataset has 70,966 traces of 7 types and no two DAGs are isomorphic (p. 316). Cleaning traces is rejected as hidden feature engineering (p. 316).
- 4.5 Cross-component: different services have different instrumentation detail, so node counting biases toward verbose services; microservices share sub-calls; workloads and code change over time (p. 316).

### 5. Design

- 5.1 (Fig. 3): extract all N-length paths that follow happened-before edges, map events to labels, predict the middle label from the others. Model = the paragraph-vector "distributed memory, concatenation" network: embed each input label into P dims, concatenate, softmax over the label alphabet (p. 317). Small P forces approximation, so common paths are predicted better than rare ones (p. 317).
- 5.2: one forward pass over all paths of a trace gives a loss. High loss = the trace has paths the model did not expect = interesting (p. 317).
- 5.3: keep the last k losses. Weight w_i = loss_i minus the minimum loss in the window. rho = w_{k+1} / sum(w) x (k+1) x alpha. The lowest-loss trace gets probability 0; probability grows linearly with loss. A constant can be added as a floor (p. 318).
- 5.4 (Fig. 4): per trace: extract paths, forward pass, backward pass (update weights), compute rho, update window, sample or drop (p. 318).
- 5.5: state = |Sigma| x P + (N-1) x P x |Sigma| weights + k losses. Constant in workload volume and number of sampled traces (p. 318). It does grow with vocabulary size (stated later, p. 322).

### 6. Implementation

- Python + TensorFlow. API: sample(T) -> boolean (p. 318).
- Vocabulary grows on the fly (p. 318).
- Defaults: N = 5, P = 10, k = 50, learning rate 0.01 (p. 318). No sensitivity study for these.

### 7. Evaluation

- Claims tested: low overhead and constant state; separates anomalies; no pretraining; adapts to drift; structure matters (p. 318-319).
- Main baseline: hierarchical clustering [17], which counts labels and compares traces pairwise (p. 319). [17] is the same first author's SoCC'18 paper.
- 7.1 Datasets (p. 319):
  - HDFS: X-Trace, 9 nodes, logging calls turned into events. 1MB writes; reads of 1kB to 100MB; random reads 1-100kB. 70,966 traces.
  - DeathStar: 36 microservices on one machine, 7 API types. Two anomaly classes: manually triggered exceptions, and an accidental Docker misconfiguration that restarted containers. 15,148 traces.
  - Production: 676 traces, 5 API types, span-based.
  - Table 1 averages: HDFS 1428 nodes, 38 labels, 2547 walks; DeathStar 127 / 82 / 155; Production 71 / 56 / 130.
- 7.2 Anomalies and outliers (p. 319-320):
  - HDFS: 1000 read traces with 5 write traces (0.5%). Read average rho 0.0084, write average 0.3325 (p. 319).
  - ComposePost with 5 injected exceptions: anomalies get 0.12 to 0.28; normal traces about 0.01 (p. 319).
  - ReadUserTimeline with real Docker restart failures at 10%: regular 0.008, failures 0.029 (p. 320).
- 7.3 Representative sampling (p. 320-321):
  - Production: API mix set to 2/8/15/25/50%. Sifter raises rare APIs, lowers common ones (Fig. 8a).
  - DeathStar: 14,000 traces, mix 0.5/2/2/2.75/2.75/45/45% (p. 320). ComposePost gets the biggest share because it is internally the most diverse.
  - HDFS: 1% writes and reads at 45/25/15/7.5/4.5/2%. Writes go to 25% of the sample; reads stay roughly proportional because large reads only repeat the same labels (p. 320). Hierarchical clustering favours large traces because it counts labels (p. 320).
  - Table 2: MSE vs an equal split, Sifter lowest on all three.
- 7.4 Change over time (p. 321):
  - Alternating 90/10 and 10/90 read/write mixes for 9 iterations; the minority class always gets the higher probability (Fig. 9).
  - Bootstrapping from random weights, 5%/95% production API mix: rare class loss stays higher after a short warm-up; repeated 100 times with "the same behavior each time" (p. 321). No numbers given for the repeats.
- 7.5 Importance of structure (p. 321-322): "Lifter" flattens a trace into one timestamp-ordered sequence. On 90% 1kB / 10% 100kB HDFS reads, Lifter gives both classes 0.010; Sifter gives 0.007 vs 0.034 (p. 321).
- 7.6 Overheads (p. 322): Sifter decisions take 3 to 20 ms (Fig. 13), driven by trace size and unique labels, not by volume or past samples. Hierarchical clustering latency grows with sampled traces (Fig. 12).

### 8. Discussion

- Authors believe "differences in high-level metrics can always be explained by differences in the timing and ordering of events in the underlying traces" (p. 322). But Sifter itself uses only ordering, not timing.
- Sifter does not replace latency-based sampling; when a known useful feature like latency exists, simple statistics do well (p. 322).
- Stratified policies: one shared model, separate loss windows and alpha per sub-population (p. 322).
- Hyperparameters and architecture were not explored exhaustively (p. 322-323).
- Vocabulary growth: evict labels with LRU or hash labels (p. 322).
- Only labels and happened-before are used. Timing is "a natural next step"; other annotations are open (p. 322).
- Fig. 14: PCA of the learned embeddings separates trace types (HDFS 10MB vs 100kB reads; DeathStar APIs). Loss was a stronger sampling signal than embedding position, especially for never-seen traces (p. 323).

### 9. Related work

- Trace uses: anomalous requests by structure or timing, steady-state problems, slow components, workload modeling, bottlenecks (p. 323).
- Pairwise comparison is the common primitive (Magpie, Pinpoint, Spectroscope-style request-flow comparison, graph kernels); most use approximations such as linearization, counts, or grammars (p. 323).
- Alternatives not used: frequent subgraph mining, maximal common subgraph, graph kernels (p. 323).
- Online learning and concept drift: they want adaptation but cannot quantify the rate of change (p. 323). They rely on class imbalance and did not try subsampling (p. 323).
- Trace retention (how long to keep data) is out of scope. Dapper and Stardust keep two weeks, Canopy a month (p. 323).

### 10. Conclusion

- Restates: unbiased model of common behaviour, prediction error as the signal, low memory, few ms per decision (p. 323).

### References

- 43 references (p. 323-324). Self-citations [14] Canopy, [17] weighted sampling SoCC'18, [21]-[23] Mace's earlier work.

## Tables and figures explained

All result figures (Fig. 5-14) and Tables 1-2 were viewed as rendered page images. Fig. 1-4 are diagrams; read from text only.

- **Table 1 (p. 319):** dataset size. HDFS traces are huge (avg 1428 events, 2547 paths) but have few distinct labels (38). DeathStar traces are smaller (127 events) but use more labels (82). So HDFS is "long and repetitive", DeathStar is "short and varied". Production is small: only 676 traces.
- **Fig. 5 (p. 319):** HDFS reads with 5 writes. Five clear loss spikes (about 4-6 vs about 0.5 baseline) line up with five probability spikes (about 0.3-0.35). Average 0.3325 vs 0.0084, about 40x. This is the easy case: writes share almost no events with reads (p. 319).
- **Fig. 6 (p. 320):** ComposePost with 5 exceptions. Spikes reach 0.12-0.28. In the image the normal traces also show several smaller spikes up to about 0.05-0.08, and one spike near trace 1000 reaches about 0.3. So there is more noise; separation is good but not clean.
- **Fig. 7 (p. 320):** real Docker restart failures at 10%. Failure probability 0.029 vs regular 0.008, about 3.6x. This is the most realistic test and the weakest effect. In the image the failure line sits only a little above the regular band, with one big spike near trace 575. Because failures are 10% of the traffic, they are not rare, so the model learns them and their loss drops (p. 320). Practical meaning: frequent problems get only a mild boost.
- **Fig. 8 (p. 321):** stacked bars of how many sampled traces each API takes.
  - (a) Production: under random, the 50% API takes half; under Sifter it falls to about 25% and the 2% API rises to about 26% (read from the image). Hierarchical clustering barely changes the mix.
  - (b) DeathStar: Sifter spreads samples much more evenly; ComposePost takes about 29% (read from image).
  - (c) HDFS: Sifter puts about 25% of samples on writes (1% of input). Hierarchical clustering puts about 85% on the 10MB and 100MB reads because it counts nodes (read from image).
- **Table 2 (p. 320):** MSE between sampled share per API and an equal split (20% for 5 APIs; 14.3% for 7). Lower = more even. Sifter: 35.95 / 46.31 / 119.91 (Production / DeathStar / HDFS). Hierarchical: 193.12 / 246.26 / 404.22. Random: 283.60 / 377.72 / 218.28. Units are not stated; they look like squared percentage points. Note: on HDFS, hierarchical clustering is worse than random. Also note: "evenness across API types" is a proxy goal the authors chose, not a measure of diagnostic value.
- **Fig. 9 (p. 321):** per-iteration average probability. The minority class gets about 0.028-0.041, the majority about 0.01. The minority probability drifts down across iterations (about 0.041 at iteration 2 to about 0.028 at iteration 9, read from image), which suggests the model gradually remembers both classes and the boost shrinks. Not discussed by authors.
- **Fig. 10 (p. 321):** bootstrapping. Loss starts around 22 for both classes. The 95% class drops to near 1-2 within about 200 traces; the 5% class stays at about 5-10 for longer. The probability for the rare class rises over about 300 traces. So "no pre-training" really means a warm-up of a few hundred traces with near-random decisions.
- **Fig. 11 (p. 322):** Sifter vs Lifter. With Sifter, 100kB read loss is a steady line above the 1kB band; probability 0.034 vs 0.007. With Lifter, losses overlap and both get 0.010. Meaning: the 1kB vs 100kB difference is in concurrency structure, which flattening destroys.
- **Fig. 12 (p. 322):** hierarchical clustering mean latency vs "Tree Size" (10 to 500). DeathStar grows from about 25 to about 72 ms; HDFS and Production stay at about 10-28 ms. The caption says latency grows with sampled traces, but the x-axis label is "Tree Size". Not clear if these are the same thing.
- **Fig. 13 (p. 322):** CDF of Sifter decision latency. Most decisions take 4-8 ms; all under 20 ms. No hardware is stated, so the numbers are hard to compare. At 10 ms per trace, one Python process does about 100 traces/s. The paper does not discuss throughput.
- **Fig. 14 (p. 323):** PCA of trace embeddings. Clear clusters per trace type. Qualitative only; no clustering metric.

## Key findings to cite (with page numbers)

- Uniform random sampling mostly keeps redundant common-case traces; sampling rates can be as low as 0.1% (p. 312-313).
- Sifter's sampling probability for rare HDFS write traces averaged 0.3325 vs 0.0084 for common reads at a 1% target rate (p. 319).
- Injected exceptions in ComposePost got 0.12-0.28 vs about 0.01 for normal traces (p. 319).
- Real failures from Docker restarts at a 10% rate got only 0.029 vs 0.008 (p. 320).
- Sifter's MSE against an even API split: 35.95 / 46.31 / 119.91 vs random 283.60 / 377.72 / 218.28 (Table 2, p. 320).
- Flattening traces (Lifter) removes the signal: 0.010 vs 0.010, compared with Sifter's 0.007 vs 0.034 (p. 321).
- Sifter decision latency: 3 to 20 ms (p. 322).
- No two HDFS trace DAGs out of 70,966 were isomorphic (p. 316).
- Sifter uses only event labels and happened-before; timing is not used (p. 322).

## Quotable sentences

> "the most valuable traces for analysis and troubleshooting are traces of edge-case and anomalous executions." (p. 312)

> "Causal ordering is a first-class concept for all distributed tracing frameworks, and distinguishes distributed tracing from other types of monitoring data, such as logs and performance counters, which do not explicitly capture the causal ordering of events." (p. 315)

> "We believe that differences in high-level metrics can always be explained by differences in the timing and ordering of events in the underlying traces, so it is here that sampling should be done." (p. 322)

> "Sifter only considers happened-before relationships and event labels, as we were primarily interested in trace structure. A natural next step would be to incorporate event timing" (p. 322)

> "it is undesirable for features to be identified and incorporated only in response to a problem occurring, which is commonly how new features are added to trace processing pipelines" (p. 314)

## Methodology weaknesses and things glossed over

- **No downstream diagnosis test.** The paper never checks if the sampled set helps anyone find a root cause. "Interesting" is measured as rarity of structure, not usefulness for RCA. This matters for us: rare is not the same as diagnostic.
- **Timing is ignored.** A request that is slow but follows the normal path gets low loss and is dropped (p. 322). Most performance problems (contention, CPU throttling, slow I/O) look like this. The paper says Sifter is not meant to replace latency sampling (p. 322), but never tests a slow-but-same-shape fault.
- **Frequent problems lose their boost.** With 10% real failures the boost was only about 3.6x (p. 320). Fig. 9 shows the minority boost shrinking over iterations. A long incident would get under-sampled once the model learns it.
- **Tiny, mostly synthetic anomaly sets.** Five injected anomalies in 1000 traces per experiment (p. 319). No precision, recall, or ROC. No variance across runs except a vague "same behavior each time" for 100 bootstrapping repeats (p. 321).
- **Table 2 metric is a proxy.** MSE vs an even split rewards evenness, which the authors chose as the goal. Units not stated. On HDFS, Sifter's skew toward writes (25%) is still called "desirable" (p. 320).
- **YARN and Spark are promised but absent.** Named in the intro (p. 313) and Hadoop/Spark trace sizes mentioned (p. 315), but no YARN or Spark results in Section 7.
- **Production data is small and opaque.** 676 traces, unnamed company, API mix artificially set (p. 320).
- **Instrumentation is the authors' own.** HDFS and DeathStar were instrumented by turning logging calls into X-Trace events (p. 319). Results may depend on that choice.
- **Overhead under-reported.** No hardware, no throughput, no CPU or memory number for the model; Python + TensorFlow. Fig. 12 x-axis ("Tree Size") does not match its caption (sampled traces).
- **No hyperparameter sensitivity.** N=5, P=10, k=50 fixed (p. 318); authors admit no exploration (p. 322).
- **Baseline is the authors' own prior method** [17], and Lifter is an internal ablation. No comparison with simple latency-based tail sampling, the industry default.
- **Claim that runtime trace cost is "not dominant"** (p. 314) has no number. Tail sampling still pays full generation cost.

## Open questions the paper leaves

- Does biased sampling keep the evidence needed for root-cause analysis, not just rare paths? Our work could partly answer this: we have labelled runs and blueprint tools, so we could test which signals survive a sampled subset of requests.
- How to add timing to the model (p. 322)? Not our goal, but our data shows which faults are timing-only.
- How should sampling handle long incidents where the "anomaly" becomes common? Our runs with sustained faults are exactly this case.
- Can the same idea work below the application, for example on kernel events (syscalls, sched_switch)? LTTng has no per-request sampling; it is all-or-nothing per session. Open for us; not tested in our work.
- Retention: how to progressively subsample old traces (p. 323). Not addressed by us.

## How we can use it

- **Related-work sentence (draft):** "Tail-based samplers such as Sifter (Las-Casas et al., 2019) keep traces whose causal structure is unusual, using a small online model of common execution paths. Sifter ignores event timing, so a request that is slow but follows the normal path is dropped. Many performance faults we study change timing and kernel scheduling, not request structure, which is why we keep full kernel traces for each run."
- **Method to borrow:**
  - Their framing of "what data does diagnosis need" vs "what data is cheap to keep" is useful in our discussion of collection cost.
  - The Lifter ablation idea (destroy structure, see if the signal vanishes) is a clean ablation design. We could do the same for a blueprint tool: shuffle or flatten event order and check if the verdict changes, to show the tool uses the mechanism and not a shortcut.
  - The "prediction loss as unusualness" idea could be a cheap pre-filter for a selector, but we have not tested this.
- **Compare with our results:** They have no RCA accuracy, so no direct number comparison. Contrast: their evaluation is 5 anomalies per 1000 traces with no repeats; ours uses labelled runs, repeats and a held-out test set.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "full kernel traces are expensive; why not sample?" Sifter shows that the best known structural sampler is blind to timing, which is where our faults show up. We should also admit our cost: we keep everything per run, which is only possible because runs are short and controlled. (No PLAN.md id checked; to map later.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Sifter works on application-level distributed traces (X-Trace, Jaeger, Zipkin), not kernel traces (p. 318). Events are labelled by source file and line (p. 316). Kernel tracepoints already have fixed names, so the "label" step would be trivial for LTTng events, but kernel events have no per-request happened-before graph unless you build one.
- The paper's view that logs and counters lack causal order (p. 315) supports the value of cross-layer correlation, which our UST relay and clock bridging try to provide.
- For RCA data needs: Sifter shows that what you keep is decided before anyone knows the problem. Its keep rule (rare structure) does not match timing faults (CPU caps, noisy neighbour, slow disk), which are most of our problems. This is a concrete argument for why our dataset keeps full kernel traces.
- No link to expert-knowledge encoding (no SOPs, runbooks or agents). No LLMs.

## To verify

- Volume/issue: ACM SoCC '19 proceedings have no volume number; pages 312-324 are printed on the pages. Check the ACM DL record for the exact pages field.
- Whether Fig. 12's x-axis "Tree Size" means number of sampled traces (caption) or trace size.
- Percentages read from Fig. 8 bars (about 25%, 26%, 29%, 85%) are my estimates from the image, not numbers in the text.

## Terms

- Distributed tracing: recording the path of one request across many services, with the order of events, so you can see the whole request end to end.
- Span: one timed unit of work in a trace (for example one service call); spans form a tree per request.
- Head-based sampling: deciding to trace a request at random when it enters the system, before anything is known about it.
- Tail-based sampling: recording every request, then deciding to keep or drop each trace after it finishes, based on its content.
- Biased sampling: keeping some traces with higher probability than others, for example rare or unusual ones.
- Happened-before relation: Lamport's rule for causal order; event A happened before B if A could have influenced B.
- DAG (directed acyclic graph): a graph with one-way edges and no loops; here events are nodes and causal order gives the edges.
- X-Trace: an early research distributed tracing framework that records events and their causal links.
- Feature engineering: hand-writing functions that turn raw data into numbers (like request latency) for a model.
- Embedding: a short vector of numbers that a model learns to represent something, such as a word or an event label.
- Paragraph vector (doc2vec): a neural model that learns embeddings for words and documents by predicting a word from its neighbours.
- Prediction loss: how wrong a model's guess was; Sifter uses high loss as a sign that a trace is unusual.
- Concept drift: when the data a model sees changes over time, so old learning becomes less correct.
- Class imbalance: when some kinds of examples are much more common than others, so a model learns the common ones better.
- Lifter: the paper's ablation that flattens a trace into one time-ordered list, losing concurrency structure.
- Hierarchical clustering sampler: the authors' earlier method that groups traces by label counts and samples across groups.
- DeathStarBench: an open-source microservice benchmark suite; here its social network app with 36 services.
- PCA (principal component analysis): a method that squeezes many numbers into two or three for plotting while keeping most variation.
