# DeepTraLog: trace + log anomaly detection with a graph neural network (Train Ticket)

## Citation

- **APA:** Zhang, C., Peng, X., Sha, C., Zhang, K., Fu, Z., Wu, X., Lin, Q., & Zhang, D. (2022). DeepTraLog: Trace-Log Combined Microservice Anomaly Detection through Graph-based Deep Learning. In *44th International Conference on Software Engineering (ICSE '22)*, May 21–29, 2022, Pittsburgh, PA, USA (pp. 623–634). ACM. https://doi.org/10.1145/3510003.3510180
- **In-text:** (Zhang et al., 2022)
- **PDF:** `research-docs/papers/claude-recommendations/3510003.3510180.pdf`
- **Version:** Published (ICSE 2022 proceedings, ACM / IEEE). First author confirmed: Chenxi Zhang, Fudan University (p. 623).
- **Page numbers:** the notes use the printed proceedings pages 623–634. PDF page 1 = p. 623, PDF page 12 = p. 634.
- **Cite key:** zhang2022deeptralog

```bibtex
@inproceedings{zhang2022deeptralog,
  author    = {Zhang, Chenxi and Peng, Xin and Sha, Chaofeng and Zhang, Ke and Fu, Zhenqing and Wu, Xiya and Lin, Qingwei and Zhang, Dongmei},
  title     = {DeepTraLog: Trace-Log Combined Microservice Anomaly Detection through Graph-based Deep Learning},
  booktitle = {44th International Conference on Software Engineering (ICSE '22)},
  year      = {2022},
  pages     = {623--634},
  publisher = {ACM},
  doi       = {10.1145/3510003.3510180}
}
```

## Why it matters for our paper (2–4 lines)

A well-cited ICSE paper that uses **Train Ticket** with labelled faults and **two modalities (app traces + logs)**. It is the standard "deep learning on traces and logs" comparison point for our related work and for our dataset section. It only does **detection** (is this trace anomalous?), not root cause. It has no kernel data, no expert knowledge, no LLM. Its fault set is the Train Ticket code-bug branches (F1–F14), which are very different from our performance and resource problems.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (deep learning model) with empirical evaluation |
| Data source | Self-collected on TrainTicket v0.2.0, 14 fault branches + 1 normal version, SkyWalking traces + logs stored in Elasticsearch (pp. 629–630) |
| Scope (country, system, domain) | One open-source benchmark microservice system (Train Ticket, 45 services, Java/JS/Python), Kubernetes on 8 VMs (p. 629) |
| Period | Not stated (collection dates not given) |
| Sample size (N, unit) | 132,485 traces, 7,705,050 log messages; 23,334 traces (17.6%) anomalous, from 73 fault instances in 14 fault cases (p. 630) |
| Main method | Trace Event Graph (TEG): span events + log events as nodes, 4 edge types; GGNN encoder trained with Deep SVDD (one-class) loss (pp. 625–629) |
| Evaluation (metric, baseline) | Trace-level precision / recall / F1. Baselines: TraceAnomaly, MultimodalTrace, DeepLog, LogAnomaly, plus a GRU-sequence ablation (p. 630) |
| Main finding (one line, with number) | P 0.930, R 0.978, F1 0.954 vs best baseline F1 0.741 (DeepLog) and 0.818 (own GRU ablation) (p. 630) |

## Section-by-section notes

### Abstract
- Claims trace methods treat a trace as a flat sequence and lose hierarchy and parallel/async calls. Log methods treat logs as one sequence and cannot handle logs spread over many services (p. 623).
- Proposes one graph that holds the trace structure with log events inside it. Trains a GGNN-based Deep SVDD model (p. 623).
- Headline: precision 0.93, recall 0.97, average F1 gain of 0.37 over trace/log baselines (p. 623). (Table 2 gives recall 0.978; the abstract rounds down to 0.97.)

### 1. Introduction
- Motivation: distributed tracing (OpenTracing, SkyWalking) is common in industry. Trace IDs and span IDs can be injected into log lines, so logs can be linked to traces (pp. 623–624).
- Prior trace detectors (TraceAnomaly [20], MultimodalTrace [26]) use sequences and ignore logs. Prior log detectors (DeepLog, LogAnomaly) use one event sequence per request (p. 624).
- Says DeepTraLog needs no trace labels. It only needs the training set to be mostly normal (p. 624).
- Claims 64.94% average precision gain and 101.59% average recall gain over baselines, and 7.64% / 26.03% over its sequence variant (p. 624). See my check below: these are averages of relative gains, and the recall number is driven by one weak baseline.
- "Significance" paragraph says the graph could also help root cause analysis and architecture understanding (p. 624). This is not tested in the paper.

### 2. Background and motivation
- 2.1: A trace is a tree of spans. Each span has trace ID, span ID, parent, operation name (e.g., `POST /api/v1/foodservice/orders`) (p. 625). Async calls go through message queues; parallel calls use threads (p. 625).
- A log message = constant part (log event / template) + variable parts. Example from Train Ticket: "[assignSeat] Requested seat type is <*> and number is <*>" (p. 625).
- SkyWalking injects trace and span IDs via Java MDC (Log4j / Logback) (p. 625).
- 2.2 Motivation, two arguments (p. 625):
  1. Some anomalies are only visible by joining logs of two spans. Example: Span D logs "do not need food", but Span F logs "food order created". Neither log alone is wrong.
  2. Sorting all events by time breaks the structure. Adjacent log events of a parent get split by child events, and parallel / async children interleave in random order.
- Figures 1 and 2 (p. 624, viewed as image) show the example trace tree and the time overlap of spans B/D (parallel) and F (async, ends after D).

### 3. Approach
- Six steps: log parsing, trace parsing, event embedding, graph construction, model training, anomaly detection (Figure 3, p. 626, viewed).
- **3.1 Log parsing:** Drain parser; trace ID and span ID pulled out of each log line before parsing (p. 626).
- **3.2 Trace parsing:** each span becomes "span events". Client/Server span (sync) gives 4 events: Client Request / Server Request / Server Response / Client Response. Producer/Consumer span (async) gives a Producer event on the parent and a Consumer event on the child (p. 626). Each span event has a timestamp from the span record.
- **3.3 Event embedding:** every event (log or span) is treated as a sentence. Preprocess (drop symbols and stop words, split compound words like "verifycode"), take 300-dim GloVe vectors, combine with TF-IDF weights (Eq. 1). TF-IDF computed separately for log events and span events (pp. 626–627).
- **3.4 Graph construction (TEG):** four edge types: Sequence (inside one span), Synchronous Request, Synchronous Response, Asynchronous Request. Steps: chain log events of a span by time; insert span events into that chain by time; link parent and child spans with request/response edges (p. 627). An async call shows as a request edge with no response edge. Parallel calls show as overlapping request/response ranges in the parent (p. 628). Figure 4 (p. 627, viewed) shows the TEG for the example trace.
- **3.5 Model training:** one-class problem. Deep SVDD: learn a vector per graph and a small sphere that holds most training graphs (p. 628). Encoder = gated graph neural network (GGNN) with GRU updates (Eqs. 2–4), graph vector by soft attention over nodes (Eq. 5). Loss (Eq. 6) = R² + penalty for graphs outside the sphere (weighted by 1/μ) + weight decay λ. μ allows some training points outside the sphere, so a few anomalies in training are tolerated (p. 628). R is updated every k epochs by linear search as the (1−μ) percentile of distances; centre c = mean of the first forward pass (pp. 628–629). Value of k is not given.
- They argue Deep SVDD avoids picking a reconstruction-error threshold like autoencoders need (p. 628). But μ plays the role of a threshold (it sets the percentile for R), so the threshold problem is moved, not removed.
- **3.6 Anomaly detection:** score = ||h_g − c||² − R̂² (Eq. 7). Score > 0 means anomalous (p. 629). Visual explanation: nodes with high attention scores are highlighted (Figure 5, p. 629, viewed). No evaluation of whether the highlighted nodes are the real fault location.

### 4. Evaluation
- Implementation: Python 3.8.8, PyTorch 1.8.0, PyTorch Geometric 1.7.2 (p. 629).
- RQ1 effectiveness + ablation, RQ2 efficiency and scaling, RQ3 hyperparameters (p. 629).
- **4.1.1 Benchmark and dataset** (pp. 629–630):
  - TrainTicket v0.2.0, 45 services (p. 629).
  - 14 fault cases from the TrainTicket fault branches, in 4 types (Table 1, p. 629): Asynchronous Interaction (F1, F2, F13), Multi-Instance (F8, F11, F12), Configuration (F3, F4, F5, F7), Monolithic (F6, F9, F10, F14). Examples: F1 async message delivery without sequence control; F4 bad SSL config; F12 states not synced across instances; F14 wrong ticket price calculation.
  - Each fault case may have several fault instances in different services. 1 normal + 14 faulty versions (p. 629).
  - Kubernetes cluster, 8 VMs, each 16-core 3.0 GHz, 32 GB RAM (p. 629).
  - Load: a Python "execution controller" runs automated test cases to simulate users (pp. 629–630).
  - SkyWalking for traces and logs, Elasticsearch for storage (p. 630).
  - Result: 132,485 traces, 7,705,050 log messages, 23,334 anomalous traces (17.6%), 73 faults (p. 630). Public replication package [5] (p. 630).
- **4.1.2 Baselines** (p. 630): TraceAnomaly (VAE, service-level), MultimodalTrace (LSTM on span sequence + response time), DeepLog (LSTM next-event), LogAnomaly (LSTM + event counts). Log baselines get all span + log events of a trace merged into one time-sorted sequence. MultimodalTrace and LogAnomaly were **re-implemented by the authors** (no public code). Ablation "GRU-based Deep SVDD": same pipeline but a flat time-sorted sequence and GRU instead of GGNN. "For all these baseline approaches we experimentally choose the best parameters and use their optimal results" (p. 630).
- **4.1.3 Metrics:** trace-level precision, recall, F1 (p. 630).
- **4.1.4 Settings** (p. 630): i9-10900X, 128 GB RAM, RTX 3090 24 GB, Ubuntu 18.04.5. Embedding 300, 3 GGNN layers, hidden 300, λ = 0.001, μ = 0.05, batch 32, lr 1e-4 for 60 epochs then 1e-5 for 40 epochs. Split: 60% of normal traces train, 10% normal validation, test = remaining 30% normal + **all** anomalous traces.
  - My arithmetic: normal = 132,485 − 23,334 = 109,151. 60% ≈ 65,490 (matches RQ2 training count, p. 631). Test = 30% normal (≈32,745) + 23,334 = 56,079 ≈ 56,080 (matches p. 631). So the test set is about 42% anomalous, much higher than the 17.6% in the full data. Precision depends strongly on this ratio.
  - The training set has **no** anomalous traces, although the method claims to tolerate some.
- **4.2 RQ1 Effectiveness** (pp. 630–631): see Table 2 below. Trace-only baselines miss log-level anomalies. Log baselines have high recall but low precision because a sliding window has no global view and flags unseen subsequences (p. 631). Figure 6 t-SNE (p. 630, viewed) shows the GGNN embedding separates normal and anomalous points more cleanly than the GRU variant. Note: t-SNE pictures are a weak form of evidence.
- **4.3 RQ2 Efficiency** (p. 631): Table 3 below. Over 800 distinct log/span events in their data vs about 40 in HDFS, which makes LogAnomaly's count vectors very large (p. 631). Scaling test: event-count bins 0–900 in steps of 100, 100 traces per bin, each run 300 times; response time grows linearly; about 4 ms per trace at 800–900 events (p. 631; Figure 7, p. 632).
- **4.4 RQ3 Configurations** (pp. 631–632): μ and number of GGNN layers (Figure 8, p. 632). μ = 0.07 gives best F1 (p. 632), but the main results use μ = 0.05 (p. 630). More layers lowers recall and F1 (over-smoothing) (p. 632).
- **4.5 Threats to validity** (p. 632):
  - Internal: two baselines re-implemented; best configs chosen "experimentally"; normal traces may contain latent anomalies. Mitigation: tested normal scenarios before running and manually checked a sample of traces.
  - External: only TrainTicket. They argue trace size (about 900 events) is close to industry and that TrainTicket faults are copied from real industrial faults [42].

### 5. Related work
- Log anomaly detection: two stages (parse with Drain/Spell, then detect). Classic: invariants (Lou), PCA (Xu), clustering (Lin), log + metrics (He). Deep: DeepLog, LogAnomaly, LogRobust (supervised BiLSTM), PLELog (semi-supervised) (pp. 632–633).
- Trace analysis: visualisation (Zhou [42], Guo [10]); supervised trace classification with fault injection (Zhou [43]); unsupervised on normal traces (Nedelkoski [25, 26], TraceAnomaly [20]). None use logs, and most treat traces as sequences (p. 633).

### 6. Conclusion
- Future work: support response-time (latency) anomalies, and test on other microservice systems (p. 633). This means the current version **does not target latency anomalies**, which is most of our problem space.

### 7. Data availability
- Data and results in the replication package https://fudanselab.github.io/DeepTraLog/ [5] (p. 633).

## Tables and figures explained

**Table 1 (p. 629, viewed): fault types.** 14 fault cases in 4 groups. These are functional and logic bugs (wrong ordering, wrong config, unsynced state, wrong price). They are not CPU, memory, disk, network or lock contention problems. Each case lives in its own code branch.

**Table 2 (p. 630, viewed): effectiveness.**

| Approach | P | R | F1 |
| --- | --- | --- | --- |
| TraceAnomaly | 0.742 | 0.205 | 0.321 |
| MultimodalTrace | 0.591 | 0.776 | 0.671 |
| DeepLog | 0.608 | 0.948 | 0.741 |
| LogAnomaly | 0.415 | 0.977 | 0.582 |
| GRU-based Deep SVDD | 0.864 | 0.776 | 0.818 |
| DeepTraLog | 0.930 | 0.978 | 0.954 |

What it means:
- The real gain is mostly **precision**. Log baselines already find almost every anomalous trace (recall 0.948–0.977), but they raise many false alarms (precision 0.415–0.608). DeepTraLog keeps recall and cuts false alarms.
- With a 42% anomalous test set, a detector that flags everything gets precision about 0.42. LogAnomaly (0.415) is at that level. So LogAnomaly is close to "flag all".
- The "101.59% average recall gain" (p. 631) is the mean of per-baseline relative gains: +377% vs TraceAnomaly, +26% vs MultimodalTrace, +3.2% vs DeepLog, +0.1% vs LogAnomaly (my calculation). One weak baseline makes the average look huge. The precision figure 64.94% is computed the same way (+25%, +57%, +53%, +124%). The abstract's "+0.37 F1" is also the mean of the four F1 gaps (0.633, 0.283, 0.213, 0.372).
- The fairest comparison is the ablation: graph vs flat sequence with the same embeddings and loss. F1 0.954 vs 0.818, mostly from recall (0.978 vs 0.776). This is the evidence that structure matters.
- No error bars, no repeated runs, no seeds, no per-fault-case breakdown. A single number per method.

**Figure 6 (p. 630, viewed): t-SNE of latent vectors.** Blue normal, orange anomalous. In (a) DeepTraLog the normal points form a central blob with anomalies around it. In (b) GRU the clusters are more mixed. This is only a 2-D picture; t-SNE layout can mislead and should not count as proof.

**Table 3 (p. 631): time.** Training: TraceAnomaly 30 m, MultimodalTrace 30.4 m, DeepLog 77.6 m, LogAnomaly 816 m, GRU 138.8 m, DeepTraLog 67.1 m. Test on 56,080 traces: 137 s, 148 s, 278 s, 3,136 s, 105 s, 77 s. DeepTraLog tests 56k traces in 77 s, about 1.4 ms per trace. All methods are cheap; cost is not a real issue for any except LogAnomaly.

**Figure 7 (p. 632, viewed): response time vs event count.** DeepTraLog goes from about 1.7 ms (100 events) to about 3.8 ms (900 events). GRU variant goes from about 1.6 ms to about 15.5 ms. Both look linear; DeepTraLog's slope is much smaller because GGNN processes nodes in parallel.

**Figure 8 (p. 632, viewed): hyperparameters.**
- (a) μ from 0.01 to 0.19: at μ = 0.01 precision about 1.0 and recall about 0.85; from μ = 0.05 on, recall stays about 0.98 and precision drifts down to about 0.85–0.9. F1 stays in about 0.91–0.97. So the method is fairly stable in μ, but the trade-off is real.
- (b) layers 2 to 8: precision stays about 0.93–0.99; recall falls from about 0.98 (3 layers) to about 0.70 (8 layers); F1 from about 0.96 to about 0.82.
- These curves appear to be measured on the test set (no other set is named), so the chosen μ and layer count may be tuned on test data.

**Figures 1–5 (pp. 624–629, viewed):** illustrative only (example trace, timeline, pipeline, TEG example, anomalous-TEG visualisation). No numbers.

## Key findings to cite (with page numbers)

- Dataset: 132,485 traces, 7,705,050 log messages, 23,334 (17.6%) anomalous traces from 73 faults in 14 fault cases on TrainTicket v0.2.0 (p. 630).
- DeepTraLog P 0.930, R 0.978, F1 0.954; best external baseline DeepLog F1 0.741 (p. 630).
- Graph vs flat-sequence ablation: F1 0.954 vs 0.818; +7.64% precision, +26.03% recall (pp. 630–631).
- Over 800 distinct log/span events in TrainTicket vs about 40 in HDFS (p. 631).
- About 4 ms per prediction for traces of 800–900 events (p. 631).
- Future work names response-time anomalies as not yet supported (p. 633).

## Quotable sentences

> "Existing trace anomaly detection approaches ignore the complex structures of traces. Moreover, they do not consider the log messages which describe the behaviors of individual service instances involved in a trace." (p. 624)

> "Note that DeepTraLog does not rely on trace labelling and just requires that the majority of traces in the training set are produced in normal execution of the system." (p. 624)

> "It is thus possible that the normal traces may include latent anomalies." (p. 632)

> "Our future work will extend DeepTraLog to support more different kinds of anomalies of microservice systems such as response time anomalies" (p. 633)

## Methodology weaknesses and things glossed over

- **Labels by version, not by trace.** Normal traces come from the normal version and anomalous traces from faulty versions (p. 632). The paper does not say how a trace from a faulty branch is judged anomalous. If all traces whose request touched a faulty service are labelled anomalous, some "anomalous" traces may look perfectly normal, and vice versa. The 23,334 count is given without the rule behind it.
- **Branch confound.** Each fault is a separate code branch. A branch can add or change log statements or endpoints. Then a new log template alone makes a trace "unseen", and any detector of unseen events will flag it. The paper does not check whether the model detects the fault behaviour or just the code difference. This could explain why log baselines already have recall about 0.95–0.98.
- **Test-set composition.** All anomalous traces go into test; test is about 42% anomalous (my arithmetic from p. 630–631), much higher than reality. Precision would drop a lot at a realistic rate. No PR curve or AUC is reported.
- **Tuning on test data.** Baselines use their "optimal results" (p. 630). Figure 8 sweeps appear to use the test set. The 10% validation split is never said to be used for selection. This favours all methods but is not a clean held-out evaluation.
- **No repeats.** One run per method, no variance, no significance test. Deep SVDD is known to depend on the random init of the centre c.
- **Re-implemented baselines** (MultimodalTrace, LogAnomaly) may be weaker than the originals (p. 632). TraceAnomaly works at service level only, so recall 0.205 is partly a design mismatch.
- **No per-fault results.** We cannot see which of the 14 faults or 4 types are easy or hard. The async-interaction faults, which motivate the graph design, are not shown separately.
- **Explanation not evaluated.** Attention highlighting (Figure 5, p. 629) is shown once as a picture, with no measure of whether it points at the faulty service.
- **Scope gap.** No latency faults, no resource faults; the authors admit response-time anomalies are future work (p. 633). Also no infrastructure-level data (metrics, kernel).
- **"Real industrial faults" claim** for external validity rests on [42]; the benchmark is still one medium-size system with scripted load.

## Open questions the paper leaves

- Does it still work when the anomaly is latency or resource contention, with no change in log text or call structure? — Our dataset has many such Train Ticket runs (CPU caps, memory, disk, network delay). We could test this directly; our expectation is that trace+log structure alone misses many of them, and kernel data is where the signal is.
- How much of the score comes from new log templates introduced by fault branches? — Our faults are injected at runtime on the same image (no code branch for infra faults), so our labels do not have this confound for most families. Our `code_*` families are the closest analogue.
- Does the attention highlighting localise the root cause? — Not answered; our blueprints output a named root cause with evidence, which is a stronger output.
- What is precision at a realistic anomaly rate? — Not answered by us either unless we run a detector.

## How we can use it

- **Related-work sentence (draft):** "DeepTraLog (Zhang et al., 2022) joins distributed traces and logs into one graph per request and trains a one-class graph network on Train Ticket, reaching F1 0.954 on 14 code-level fault cases. It detects anomalous traces but does not explain their root cause, uses no kernel data, and leaves response-time anomalies to future work. Our work targets exactly these performance problems and produces a root cause with evidence."
- **Method to borrow:**
  - The idea of treating sync vs async vs parallel structure explicitly. Our kernel-level tools already see threads and wake-ups; a blueprint for async/queue problems could use the same "request edge without response edge" idea.
  - The trace-ID-in-logs join (SkyWalking MDC) is the same as our cross-layer bridge idea (OTel spans relayed into LTTng UST).
  - Report relative gains per baseline, not one averaged number, so we do not repeat their inflated "101.59%".
- **Compare with our results / dataset:**

| Aspect | DeepTraLog | Ours |
| --- | --- | --- |
| System | TrainTicket v0.2.0, 45 services, K8s on 8 VMs (p. 629) | Sock Shop + Train Ticket (Docker compose, one GCP VM) + small controlled programs |
| Modalities | App traces (SkyWalking) + logs (p. 630) | Metrics, logs, OTel app traces, **LTTng kernel traces** |
| Faults | 14 code/config/async/multi-instance branch faults, 73 instances (p. 630) | 79 problems, mostly performance/resource (CPU, memory, disk, network, locks, scheduling) plus a few code families |
| Unit of label | One trace (request) | One run with a known injected problem |
| Size | 132,485 traces, 7.7 M log lines (p. 630) | 1079 labelled runs |
| Task | Binary anomaly detection | Root cause analysis (which problem, which mechanism, evidence) |
| Expert knowledge | None; learned from normal data | Written blueprints per problem + tools + selector |
| Evaluation | One split, test 42% anomalous, tuned configs, no repeats | Frozen dev/test protocol with held-out test set; correct/wrong/no blueprint; cost |

- **Threats a reviewer could raise against us, based on this paper:**
  - "Why not compare with a learned detector like DeepTraLog?" Answer: different task (detection vs RCA) and DeepTraLog does not target latency faults (p. 633). We could still run it as a detection-stage baseline on our Train Ticket runs if a reviewer insists; the replication package is public.
  - "Your faults are injected on a benchmark, so they are not representative." DeepTraLog faces the same threat and answers it the same way (p. 632). Our industry line-card case is a stronger answer than they had.
  - "Your labels may contain latent anomalies in 'normal' runs." Same threat they name (p. 632). We should state our baseline-cleanliness checks (e.g., contaminated baselines replaced in v2).
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md IDs checked here. To verify which IDs apply.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: direct link. It is a strong example of combining two modalities (traces + logs) through shared IDs, and shows structure matters (F1 0.954 vs 0.818 for flat sequence, p. 630).
- Kernel tracing: no direct link. The paper uses no kernel or OS data. Its gap (no latency or resource anomalies, p. 633) is the space where kernel traces help.
- Agentic RCA: no direct link. No LLM, no expert procedures, no root cause output. It is a detection front-end that could feed an RCA agent.
- Dataset: direct link. Same application (Train Ticket) as one of ours, different fault families. Useful for the dataset comparison table.

## To verify

- Exact pages in the ACM DL record (proceedings show 623–634 on the PDF; confirm the DL lists the same).
- Publisher field: the PDF footer says "2022 IEEE/ACM 44th International Conference on Software Engineering (ICSE)" and the copyright line says ACM (p. 623). Check which publisher to use in our bibliography style.
- How anomalous traces were labelled inside faulty versions (check the replication package https://fudanselab.github.io/DeepTraLog/).
- Whether the TrainTicket fault branches add or change log statements (would confirm or rule out the branch confound).
- Which PLAN.md reviewer IDs this paper helps with.

## Terms

- Span: one service call inside a distributed trace, with a start time, end time, parent and operation name.
- Trace ID / span ID: unique identifiers that let you group all spans and log lines of one user request.
- Log event (log template): the fixed text of a log line with the variable parts replaced by `<*>`.
- Drain: a fast online log parser that turns raw log lines into log templates using a fixed-depth tree.
- Span event: DeepTraLog's name for a request, response, producer or consumer point derived from a span.
- Trace Event Graph (TEG): a graph per request whose nodes are span events and log events and whose edges show order, sync request, sync response and async request.
- GloVe: pre-trained word vectors; each English word maps to a fixed vector (300 numbers here).
- TF-IDF: a weight that makes a word count more when it is frequent in one sentence but rare across all sentences.
- GGNN (gated graph neural network): a neural network that updates each node by passing messages along graph edges and uses a GRU to decide what to keep.
- GRU (gated recurrent unit): a small recurrent network cell that reads a sequence step by step and keeps a memory.
- Deep SVDD: a one-class method that maps normal data close to a centre point; things far from the centre are anomalies.
- One-class classification: training only on normal data and flagging anything that looks different.
- Hypersphere radius R / μ: the sphere size that encloses most normal training points; μ sets what fraction may fall outside.
- Over-smoothing: when a graph network has too many layers, all node vectors become similar and lose detail.
- t-SNE: a method that squeezes high-dimensional vectors into a 2-D picture; useful to look at, weak as proof.
- SkyWalking: an open-source tracing system that can also inject trace IDs into application logs.
- MDC (Mapped Diagnostic Context): a Java logging feature that adds context values, such as trace IDs, to every log line.
- Fault branch (TrainTicket): a separate code version of TrainTicket that contains one replicated bug.
