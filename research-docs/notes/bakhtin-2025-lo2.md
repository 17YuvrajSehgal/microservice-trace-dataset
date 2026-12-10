# LO2: Microservice API Anomaly Dataset of Logs and Metrics

## Citation

- **APA:** Bakhtin, A., Nyyssölä, J., Wang, Y., Ahmad, N., Ping, K., Esposito, M., Mäntylä, M., & Taibi, D. (2025). LO2: Microservice API anomaly dataset of logs and metrics. In *21st International Conference on Predictive Models and Data Analytics in Software Engineering (PROMISE '25)*, June 26, 2025, Trondheim, Norway. ACM. https://doi.org/10.1145/3727582.3728682
- **In-text:** (Bakhtin et al., 2025)
- **PDF:** `research-docs/papers/claude-recommendations/2025_LO2-Microservice-API-Anomaly-Dataset-of-Logs-and-Metrics.pdf`
- **Version:** arXiv copy (arXiv:2504.12067v1 [cs.SE], 16 Apr 2025, stamp on p. 1) of the PROMISE '25 paper. It carries the ACM header, DOI and "10 pages" line (p. 1), so it looks like the camera-ready text. Page numbers in these notes are PDF pages 1 to 10. Proceedings page range is not printed; it may differ.
- **Cite key:** bakhtin2025lo2

```bibtex
@inproceedings{bakhtin2025lo2,
  author    = {Bakhtin, Alexander and Nyyss{\"o}l{\"a}, Jesse and Wang, Yuqing and Ahmad, Noman and Ping, Ke and Esposito, Matteo and M{\"a}ntyl{\"a}, Mika and Taibi, Davide},
  title     = {{LO2}: Microservice {API} Anomaly Dataset of Logs and Metrics},
  booktitle = {21st International Conference on Predictive Models and Data Analytics in Software Engineering (PROMISE '25)},
  year      = {2025},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3727582.3728682}
}
```

First author and year confirmed from p. 1: Alexander Bakhtin, 2025.

## Why it matters for our paper (2–4 lines)

LO2 is a recent public microservice dataset with logs and host metrics, 1740 runs, 53 labelled API-error classes, 540 GB raw (p. 4). It has no kernel traces, no fault injection and no usable distributed traces (pp. 4, 7). It is a good row in our related-work / dataset-comparison table: it shows how a peer dataset defines "anomaly" (bad API calls, not performance faults) and what modalities others manage to collect. It also gives us a cautionary example on label confounds and PCA scaling.

## At a glance

| Item | Detail |
| --- | --- |
| Type | dataset paper (with small preliminary analysis) |
| Data source | Light-OAuth2 (networknt), open-source "production" OAuth2.0 system: 7 microservices + MySQL, Docker Compose (pp. 2-3) |
| Scope (country, system, domain) | One system, one research server at a Finnish university; OAuth2.0 / API errors |
| Period | Hourly cron runs, July to August 2024 (p. 4); sample listings are stamped 2024-06-28 (p. 10) |
| Sample size (N, unit) | 1740 runs x 54 tests (1 correct + 53 error) = about 94,000 test segments; about 657,000 log files, over 2 billion log lines; over 45.5 million metric files, 485 metrics; about 540 GB uncompressed (pp. 1, 4) |
| Main method | Locust load tests: correct API tasks plus "negative tests" (deliberately wrong requests); collect docker logs, Prometheus node-exporter host metrics, Jaeger traces (pp. 3-4) |
| Evaluation (metric, baseline) | Log anomaly detection with LogLead: 4 unsupervised + 2 supervised models, 3 representations, F1 and AUC-ROC, 100 sampled runs, 50/50 split, 10 repeats (stage 1) (pp. 4-6); PCA on metrics (p. 6) |
| Main finding (one line, with number) | Pooled-service log detection is near random (unsupervised AUC-ROC about 0.42-0.58; best is DecisionTree, F1 0.70-0.73), but per-service DecisionTree on token logs reaches mean F1 0.980 (pp. 6, 9) |

## Section-by-section notes

### Abstract

- Goal: dataset for anomaly detection and "architectural degradation" in microservices, from a production system, to support multi-modal fusion (p. 1).
- Method: test the APIs of an OAuth2.0 microservice system with Locust; collect logs and metrics for correct and wrong calls; label by the error triggered (p. 1).
- Size: about 657,000 log files, over two billion log lines, over 45 million metric files, 485 unique metrics (p. 1).
- Admits up front that traces were a problem: they "discuss challenges in collecting traces" (p. 1). So the title says "Logs and Metrics", but the abstract "Aim" still says "logs, metrics, and traces" (p. 1). Small mismatch.

### 1. Introduction

- Motivation: running microservice systems to collect data is costly; researchers keep re-running the same few benchmarks (p. 1).
- Anomaly defined broadly as unexpected behaviour or performance issues: latency, resource exhaustion, failures (p. 1). Note: their own dataset does not contain this kind of anomaly (see 3.3).
- Gap claimed: existing three-modality datasets are either OSS benchmarks (TrainTicket, DeathStarBench) or closed proprietary systems (p. 2).
- Contributions (p. 2): (1) dataset from a "production-ready (non-demo)" system whose code is open; (2) replication scripts; (3) preliminary log AD and metric PCA; (4) ideas for future use. Shared under FAIR principles.
- They say clearly that for Light-OAuth2 "we only obtained a significant amount of logs and metrics" (p. 2).

### 2. Related Work

- Compares with Nezha (TrainTicket, OnlineBoutique; logs+metrics+traces; CPU contention, CPU consumption, network delay, code defects), DeepTraLog (TrainTicket; logs+traces; 14 fault versions), Eadro (TrainTicket, SocialNetwork; 3 performance faults: CPU exhaustion, network delay, packet loss), DéjàVu (metrics only; TrainTicket + commercial ISP/bank systems), AIOps Challenge 2021 (commercial bank; 3 modalities; 7 performance faults), RCAEval (TrainTicket, OnlineBoutique, SockShop; 3 modalities; 6 performance + 5 code-defect types) (p. 2, Table 1 p. 3).
- Their novelty claim: OSS (not proprietary) and production (not benchmark) system (p. 2).
- No dataset in their Table 1 has kernel traces. That is consistent with our claim that kernel traces are missing from public microservice datasets.

### 3. Data Collection

#### 3.1 System under study
- Light-OAuth2: open-source OAuth2.0 implementation, 7 microservices + MySQL (p. 2-3). The project was archived after data collection began (p. 3). So it is "production-grade" code, but no longer maintained.

#### 3.2 Test preparation
- Covered OAuth2.0 flows: authorization code with and without PKCE, client credentials, refresh token; plus CRUD for client, user, service (p. 3).
- Excluded: Resource Owner Password flow, custom Light-OAuth2 functions such as key management, token scopes (p. 3).
- Two authors with API-security experience wrote Locust tasks from documentation and cross-reviewed (p. 3). This is their form of "expert knowledge": a hand-written test suite, not a diagnosis procedure.
- Negative tests: each documented error (e.g. 404 SERVICE_NOT_FOUND, 400 SERVICE_ID_EXISTS) gets its own Locust task and its own label (p. 3).
- Table 2 (p. 3): 24 correct tasks and 53 error tasks over 6 services; oauth2-key has 0 tasks.

#### 3.3 Test execution
- One run (pp. 3-4): deploy compose; wait for health; 60 s of correct tasks only; query data; then for each error task, 10 s of correct + that one error task; query data; stop compose.
- Hourly cron on a research server, July to August 2024, until 540 GB of disk filled (p. 4).
- They state: "We did not attempt fault injection, such as hardware/host anomalies, network delays or slow disk usage" (p. 4).
- Total: 1740 runs, 54 tests per run (p. 4).
- My check: 1740 hourly runs is about 72.5 days, a bit more than July+August (62 days). The p. 10 listing timestamps are 28 June 2024. So the window likely started in late June, or the listing is from a pilot. To verify.

#### 3.4 Data collection
- Logs: `docker logs` per container; Locust logs per run (p. 4).
- Traces: jaeger-agent injected into compose. Metrics: Prometheus node exporter. Both pulled every five seconds through APIs into JSON (metrics) and CSV (traces) (p. 4).
- Node exporter means host-wide metrics only (confirmed on p. 7: "Capture metrics for each service, and not only host-wide metrics" is listed as future work).

### 4. Data Description

- 4.1 Logs: one file per run x test x service; about 657,000 files (1740 x 54 x 7); DEBUG level; over two billion lines (p. 4). Check: 1740 x 54 x 7 = 657,720. Fits.
- 4.2 Metrics: 485 metrics as JSON, over 45.5 million files; scripts to merge into longer series (p. 4). Check: 1740 x 54 x 485 = 45,570,600. Fits.
- 4.3 Traces: CSV with trace ID, span ID, operation, start, end, tags. Every trace has only one span. The agent only catches direct MySQL calls; most services make no such calls, so most trace CSVs are empty (p. 4). Proper tracing would need manual OpenTelemetry work, which they judged infeasible (p. 4).
- 4.4 Metadata: Locust logs give per-request ground truth with timestamps (p. 4). A data appendix with file-size distributions is on Zenodo; they note that simple predictors like sequence length can be competitive for AD (p. 4, citing Landauer et al.).

### 5. Preliminary Analysis

#### 5.1 Log analysis
- Tool: LogLead (p. 4). Unit = one log file (run x test x service), label = error or correct test (p. 5).
- Stage 1 (p. 5): all services pooled. Models: DecisionTree, LogisticRegression (supervised); IsolationForest, KMeans, RarityModel, OOV Detector (unsupervised, trained on correct data only). Representations: words, trigrams, parsed event IDs.
- Sampling (p. 5): 100 runs; from each, the correct test and one random error test; 7 services -> 700 sequences; balanced; random 50/50 train/test; 10 repeats, mean ± sd.
- Stage 2 (p. 5): one model per (error, service) pair, a 53 x 7 matrix; 200 sequences per pair; one repeat only. They admit it "is not practically viable as it requires knowledge of the error cases beforehand" (p. 5).
- Metrics: F1 for supervised, AUC-ROC first for unsupervised; F1 for unsupervised uses a label-informed threshold optimizer (p. 5).
- Results stage 1 (Table 3, p. 6): see tables section. Conclusion: "simple concatenation of the services is not a good approach" (p. 5).
- Results stage 2 (Table 4, p. 9): client and token logs best, key worst. Token explanation: in error tests the multi-step OAuth flow breaks early, so token is called successfully less often (p. 6).

#### 5.2 Metric analysis
- PCA on 172 timestamps x 1124 feature series (Prometheus' own metrics removed) -> 172 components; top 3 explain more than 99% of variance (p. 6).
- Top-5 loadings from top-3 components give 10 distinct features: disk written bytes, filesystem available bytes, and 8 memory byte counters (AnonHugePages, AnonPages, Committed_AS, Inactive_anon, Inactive, MemAvailable, MemFree, Shmem) (p. 6).
- Not said: which run(s) the 172 timestamps come from, whether features were standardized, and whether the components separate correct from error tests. No AD result on metrics at all.

#### 5.3 Traces
- Not analysed (p. 6).

### 6. Future work based on the dataset
- Claim: most log AD datasets are from monoliths or aggregate distributed logs; LO2 shows that pooling does not work (p. 6).
- Open challenges they list (p. 6): which service logs to train on when the error is unknown; how to set thresholds and normalize across services; how to find the root cause when one error shows up in many services.
- Metrics: they "expect the impact of test case selection to remain light on most performance metrics as the system under study manages to handle the errors gracefully" (p. 6). So the metric modality probably carries little signal for these labels. Fair admission.
- Long-term: a common schema across traces, logs, metrics with shared request IDs and timestamps for temporal alignment (p. 6).

### 7. Contributing to the dataset
- Wanted improvements (pp. 6-7): real tracing (source instrumentation or networknt's own tracing); non-uniform task weights and load spikes (e.g. HTTP error mix from World Cup 1998 logs); per-service metrics; host/hardware faults (slow or broken network, slow disk, container crashes); a second system, ideally another OAuth2.0 implementation. Community contributions through GitHub issues.

### 8. How to use the dataset
- Two Zenodo records: replication package (10.5281/zenodo.14229369) and full data with 1740 runs plus cleaned samples (10.5281/zenodo.14257989) (p. 7, refs p. 8). Cite paper plus exact Zenodo version (p. 7).

### 9. License
- CC BY 4.0 (p. 7).

### 10. Threats to Validity
- Construct (p. 7): design choices based on prior work; incomplete API docs could lead to wrong tests, reduced by two-author review and OAuth2.0 RFC. Traces could not be made complete; manual instrumentation "would not represent the actual approach to deploying and tracing microservice at scale adopted in the Industry" (p. 7). This is debatable: industry does instrument with OpenTelemetry.
- Internal (p. 7): broad coverage of flows; repeated runs over a long time captured load variation "such as during university downtime"; DB reset each run; no hardware anomalies, on purpose, to keep API misuse as the only cause.
- External (pp. 7-8): one system, one university server; equal task probability gives an unrealistic error ratio; users can re-sample from the dataset to change correct/error frequencies.

### 11. Conclusion
- Restates: logs + host metrics + (thin) traces from Light-OAuth2; replication pipeline; preliminary log AD and PCA; enables log-metric fusion work (p. 8).

### Listings (p. 10)
- Listing 1: DEBUG Java log lines with request IDs (e.g. `dfzUR0LpRACkFzgALOYflA`) and thread names. The request ID could have been used for cross-modal joins.
- Listing 2: metrics as CSV with timestamp, test_name, Go runtime metrics (gc_duration, goroutines). Rows are about 5 to 13 s apart.
- Listing 3: trace rows; operations are SQL statements on `oauth2.refresh_token` and bare `GET`; single spans.

## Tables and figures explained

- **Table 1 (p. 3), existing datasets.** Seven rows incl. LO2. LO2 is the only row whose anomaly type is "API errors" via "negative testing"; all others inject performance faults (3 to 10 types) and some code defects. LO2 has no traces tick. Meaning: LO2 is not a performance-fault dataset; it fills a different niche (functional request errors). No row has kernel data.
- **Table 2 (p. 3), services and tasks.** token 3/12, code 2/9, service 5/8, client 5/10, user 6/11, refresh-token 3/3, key 0/0 (correct/error). Errors sum to 53, matching the 53 error tests. Key service has no tasks, which explains its bad scores later.
- **Figure 1 (p. 5), pipeline.** Locust (correct, Error1..Error53, 1740 runs) -> Light-OAuth2 (7 services + MySQL) -> Docker logs per service, Prometheus metric_1..485.json, Jaeger per-service CSV; Locust logs on the side. Matches the text.
- **Figure 2 (p. 5), log lines by type and service.** Square-root y-axis, scale 1e8. DEBUG dominates (client about 3.5e8 lines, key far lower around 0.25e8). Client also has about 3.4e8 stack-trace lines. INFO is mostly token. WARN near zero. Meaning: logs are very verbose DEBUG output; much of the "2 billion lines" is debug and stack-trace noise, and service volumes are very uneven.
- **Table 3 (p. 6), stage-1 pooled log AD.** Unsupervised F1* all 0.661-0.674. This is the F1 you get by labelling everything as anomalous on a 50/50 set (they derive 0.667, p. 5). So these F1 values mean "no skill". Unsupervised AUC-ROC 0.416-0.580, which is near coin flip (0.5); OOV on words is 0.416, below chance. DecisionTree F1 0.700-0.731, AUC 0.726-0.731: some signal, about 0.06 F1 above the trivial baseline. LogisticRegression F1 0.467-0.508 with sd up to 0.125: unstable and below trivial. Representation choice changes little (about 0.03).
- **Table 4 (p. 9), stage-2 per (error, service) DecisionTree F1.** Column means: client 0.951, code 0.476, key 0.353, refresh 0.545, service 0.842, token 0.980, user 0.663. Token's minimum is 0.935, so token logs alone separate every error test from correct tests. Bold cells sit on the "owning" service of each error (client errors on client, user errors on user, token CRUD errors on refresh), which says the error leaves a trace in the service that handles it. Code-service F1 drops to 0.000 for some errors (invalid_code_verifier_format_PKCE_400, access_token_auth_header_error_401), which is worse than trivial; with 100 test sequences and one run, this is likely high-variance noise. Single run, no sd, so differences of a few points are not meaningful.

## Key findings to cite (with page numbers)

- 1740 runs, 54 tests each (1 correct + 53 error), about 540 GB uncompressed (p. 4).
- About 657,000 log files and over two billion log lines; over 45.5 million metric files, 485 metrics (pp. 1, 4).
- No fault injection: no host/hardware, network or disk faults; anomalies are erroneous API calls only (p. 4).
- Traces have one span each and are mostly empty; not analysed (pp. 4, 6).
- Pooled-service unsupervised log AD is near random: AUC-ROC 0.416-0.580 (p. 6).
- Per-service DecisionTree: token logs mean F1 0.980, key logs mean F1 0.353 (p. 9).
- PCA: top 3 of 172 components explain more than 99% of metric variance; top features are memory and disk byte counters (p. 6).

## Quotable sentences

> "We did not attempt fault injection, such as hardware/host anomalies, network delays or slow disk usage, but instead focused on the anomalies that occur in the system due to erroneous API usage in this work." (p. 4)

> "in the case of LightOAuth2, we only obtained a significant amount of logs and metrics." (p. 2)

> "However, in our current dataset, each trace currently contains only a single span." (p. 4)

> "the results in the first stage suggest that simple concatenation of the services is not a good approach for detecting errors in the dataset." (p. 5)

> "we expect the impact of test case selection to remain light on most performance metrics as the system under study manages to handle the errors gracefully." (p. 6)

> "How to determine the root cause when a single error causes anomalies on multiple services?" (p. 6)

## Methodology weaknesses and things glossed over

- **Label confound by test length.** The correct test runs 60 s; each error test runs 10 s (pp. 3-4). Every "correct" log file covers six times more traffic than an "error" file. A DecisionTree on word counts can separate classes by volume alone. The token explanation on p. 6 (flow breaks early) may be true, but plain file length explains it too, and the paper does not control for it. They even note on p. 4 that file size can be a predictor. This makes Table 4 look much stronger than real error detection.
- **Error tests are mostly correct traffic.** Each error test mixes all correct tasks plus one error task at equal weight (pp. 4, 7). So "anomaly" is a small share of requests in the window, and the label is per window, not per request. Unsupervised near-random results are then not surprising.
- **Not a performance or RCA dataset.** No resource, network or code faults (p. 4). The "root cause" is the bad request itself, known from Locust logs. Little use for performance RCA.
- **Metrics are host-wide only** (node exporter; p. 7). With one host running all containers, per-service attribution is impossible.
- **PCA likely dominated by scale.** Top-3 components explain over 99% and top features are all byte counters (p. 6). If features were not standardized (not stated), PCA simply picks the largest-magnitude series, i.e. memory and disk bytes. The analysis also does not link components to labels. Which run the 172 timestamps come from is not stated.
- **Small, single-shot evaluation.** Stage 2 uses 200 sequences per cell, one random split, no repeats (p. 5). Cells at 0.000 and 1.000 are likely noisy.
- **Possible split leakage.** Correct and error tests from the same run share deployment, time and DB state; the random 50/50 split at sequence level can put the pair on both sides (p. 5). Not discussed.
- **Threshold optimizer uses labels** for unsupervised F1 (p. 5). Clearly marked with an asterisk, so fair, but F1* is an upper bound.
- **"Production" claim is soft.** The system was archived during collection (p. 3), runs in its default compose on one university server (p. 7), with synthetic Locust load at uniform weights.
- **Trace argument is weak.** Saying manual OpenTelemetry work "would not represent the actual approach ... adopted in the Industry" (p. 7) is questionable; instrumentation is standard practice.
- **Time window not fully consistent.** "July-August 2024" (p. 4) vs. 1740 hourly runs (about 72 days) and listing timestamps of 28 June 2024 (p. 10).
- **Hourly runs over months on a shared server** bring background-load drift ("university downtime", p. 7). They frame it as realism; it is also an uncontrolled confound for metrics.

## Open questions the paper leaves

- Does per-service log AD still work when correct and error windows have the same length and request count? Our work: not directly (we do not use LO2), but our runs have fixed-length windows per condition, which is the control we should state.
- Do host metrics carry any signal for API errors at all? They expect not (p. 6). Our work: our faults are performance faults, where metrics do move; we can contrast.
- How to pick the right service log when the error is unknown (p. 6)? Our selector picks a blueprint when the problem is unknown, which is the RCA-side analogue of this question.
- How to find the root cause when one error spreads to several services (p. 6)? Our blueprints localise cause with kernel evidence (e.g. scheduling, cgroup, futex) rather than log content.
- Would kernel-level data distinguish API-error traffic? Untested; we could cheaply test that only if we had such a family. We do not, so no.

## How we can use it

- **Related-work sentence (draft):** "Recent public microservice datasets add more modalities and more runs, but none include kernel traces. LO2 (Bakhtin et al., 2025) collects logs and host metrics over 1740 runs of the Light-OAuth2 system, yet its anomalies are erroneous API calls rather than injected faults, and its distributed traces contain only single spans."
- **Dataset comparison row (for our dataset table):**

  | | LO2 (Bakhtin et al., 2025) | Ours |
  | --- | --- | --- |
  | Systems | 1 (Light-OAuth2, 7 services + MySQL) (p. 2) | Sock Shop, Train Ticket, small controlled programs |
  | Modalities | logs, host metrics; traces single-span and mostly empty (p. 4) | kernel traces (LTTng) plus metrics, logs, distributed traces |
  | Kernel traces | no | yes |
  | Anomaly kind | 53 API-error classes from negative tests, no fault injection (pp. 3-4) | 79 labelled performance problems (injected faults and controlled programs) |
  | Runs | 1740 runs x 54 tests (p. 4) | 1079 labelled runs |
  | Size | about 540 GB raw (p. 4) | to fill from our inventory |
  | Task | anomaly detection (binary) (p. 3 Table 1) | RCA with blueprints, selector, agent |
  | Per-container metrics | no, host-wide only (p. 7) | to state from our collection setup |

  Our run count is smaller than LO2's; the honest framing is "fewer runs, many more fault types, and the only one with kernel traces". Do not compete on raw size.
- **Method to borrow:** (1) Their Table 1 layout (dataset, system, modality ticks, anomaly type, injection method, goal) is a clean template for our comparison table. (2) FAIR + two-record Zenodo release (data + replication) and a community-issues repo (p. 7). (3) Per-modality "what we could not collect and why" honesty, like their trace section; we should do the same for our known gaps (e.g. UST trace gap, missing lock tracepoints).
- **Compare with our results:** Their finding that logs only work per-service and only when you already know the error type (p. 5) supports our design where the blueprint names which signal to look at. Their metrics probably carry no signal for their labels (p. 6), which is the opposite of performance faults; our modality story should say anomaly kind decides which modality helps.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer could say "public datasets like LO2 are larger." Answer: LO2 has one system, no faults and no kernel data; size counts test windows, not distinct problems. A reviewer could also raise the LO2-style confound against us: if fault runs and baseline runs differ in duration or load, a tool could separate them by volume. We should state that fault and baseline windows have the same length and load profile, and that our tools judge mechanisms, not volume. (No PLAN.md ids given to me; map later.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: direct link. LO2 is a microservice logs+metrics dataset; it belongs in our dataset comparison and supports the claim that no public microservice dataset includes kernel traces (its own Table 1, p. 3, has none).
- Kernel tracing: no kernel data; only a link by absence. Their host metrics (memory and disk byte counters from node exporter, p. 6) are coarse summaries of what kernel traces see in detail.
- Agentic RCA: no direct link. No LLM, no agent, no runbooks or SOPs. Their only encoded expert knowledge is a hand-written Locust negative-test suite (p. 3).

## To verify

- Proceedings page range for the PROMISE '25 paper (not printed in this copy).
- Exact collection window: "July-August 2024" (p. 4) vs. listing timestamps 2024-06-28 (p. 10) vs. 1740 hourly runs.
- Whether metric features were standardized before PCA, and which run(s) the 172 timestamps come from (not stated, p. 6).
- Current Zenodo version of the dataset (10.5281/zenodo.14257989) and whether a later version added per-service metrics or proper traces (they plan updates, p. 7).
- Our own dataset size in GB for the comparison row.

## Terms

- Light-OAuth2: an open-source set of microservices from networknt that implement the OAuth2.0 login and authorization protocol.
- OAuth2.0: a standard protocol that lets an app get a token to access an API on behalf of a user, without handling the user's password directly.
- PKCE: an extension to OAuth2.0 that adds a one-time secret (code challenge and verifier) to stop stolen authorization codes from being used.
- Negative testing: sending deliberately wrong requests to a system to check how it handles errors.
- Locust: an open-source Python load-testing tool that sends scripted requests ("tasks") to web APIs.
- Prometheus node exporter: an agent that exposes host-level metrics (CPU, memory, disk, network) for the Prometheus monitoring system.
- Jaeger: an open-source distributed-tracing system that records spans of requests as they pass through services.
- Span: one timed operation inside a distributed trace; a trace is a tree of spans.
- LogLead: an open-source tool for loading logs and benchmarking log anomaly detection models.
- AUC-ROC: a score from 0 to 1 that shows how well a model ranks anomalies above normal cases over all thresholds; 0.5 is random.
- F1-score: the balance (harmonic mean) of precision and recall; on a 50/50 set, flagging everything gives about 0.667.
- PCA (Principal Component Analysis): a method that finds a few combined directions that explain most of the variation in many variables.
- FAIR principles: guidelines that data should be Findable, Accessible, Interoperable and Re-usable.
- Out-of-Vocabulary (OOV) detector: an anomaly detector that flags log sequences containing words never seen in normal training data.
