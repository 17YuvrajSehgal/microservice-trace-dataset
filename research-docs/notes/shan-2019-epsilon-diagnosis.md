# ϵ-Diagnosis: unsupervised real-time diagnosis of small-window long-tail latency (JD.com)

## Citation

- **APA:** Shan, H., Chen, Y., Liu, H., Zhang, Y., Xiao, X., He, X., Li, M., & Ding, W. (2019). ϵ-Diagnosis: Unsupervised and Real-time Diagnosis of Small-window Long-tail Latency in Large-scale Microservice Platforms. In *Proceedings of the 2019 World Wide Web Conference (WWW '19)*, May 13–17, 2019, San Francisco, CA, USA (pp. 3215–3222). ACM. https://doi.org/10.1145/3308558.3313653
- **In-text:** (Shan et al., 2019)
- **PDF:** `research-docs/papers/claude-recommendations/3308558.3313653.pdf`
- **Version:** Published version (ACM, CC-BY 4.0, 8 pages). The PDF pages 1–8 carry printed proceedings page numbers 3215–3222. In these notes "p. X" is the PDF page; printed page = 3214 + X.
- **Cite key:** shan2019epsilon

First author confirmed: Huasong Shan, JD.com (p. 1).

```bibtex
@inproceedings{shan2019epsilon,
  author    = {Shan, Huasong and Chen, Yuan and Liu, Haifeng and Zhang, Yunpeng and Xiao, Xiao and He, Xiaofeng and Li, Min and Ding, Wei},
  title     = {$\epsilon$-Diagnosis: Unsupervised and Real-time Diagnosis of Small-window Long-tail Latency in Large-scale Microservice Platforms},
  booktitle = {Proceedings of the 2019 World Wide Web Conference (WWW '19)},
  year      = {2019},
  pages     = {3215--3222},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3308558.3313653}
}
```

## Why it matters for our paper (2–4 lines)

A classic, very cheap, unsupervised metric-RCA method: compare each metric's "abnormal window" with a "normal window" using a two-sample test, keep the metrics that changed. It is a standard baseline in later microservice RCA papers (e.g. it appears in RCA benchmarks). For us it belongs in related work (statistical metric RCA, no expert knowledge) and is a good candidate for a **cheap non-LLM baseline** on our runs, because we know the fault window and have per-container metrics.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + deployed system (short industry paper) |
| Data source | JD.com production microservice platform (Kubernetes containers) |
| Scope (country, system, domain) | JD.com e-commerce web services, China; container metrics + log-derived app metrics |
| Period | Fig. 1 covers Jul–Sep 2018 (service count); Fig. 4 covers about three days in late Oct 2018 (p. 2, p. 5) |
| Sample size (N, unit) | 4 applications (Small/Medium/Big/Super) with 15/55/99/260 containers, 13 metrics per container, 2/3/12/17 labelled root-cause metrics (Table 1, p. 2). Number of incidents per app not stated (seems one alarm window each). |
| Main method | Per container, per metric: two-sample hypothesis test between abnormal sample (alarm window) and normal sample; test statistic is an "energy distance correlation"; p-value by permutation/bootstrap; keep metric if P < α (Alg. 1, p. 3–4) |
| Evaluation (metric, baseline) | Recall vs α, % of metrics kept at 100% recall, precision; baselines Pearson, k-NN two-sample test, MST two-sample test (p. 5–6); runtime per app (p. 5) |
| Main finding (one line, with number) | Energy reaches 100% recall at α = 0.05 (KNN 0.1, MST 0.2, Pearson 0.5) and keeps about 10% of metrics, with precision 72–79% (p. 5–6, Table 2) |

## Section-by-section notes

### Abstract
- Defines a "new" problem: small-window long-tail latency (SWLT), tail latency computed over a 1-minute or 1-second window (p. 1).
- Claims SWLT hits few containers and "sharply shifts" between containers over time (p. 1).
- Method: two-sample test + ϵ-statistics to find root-cause metrics "from millions of metrics" (p. 1).
- Claims it finds "all the actual root-causes at runtime" and beats other time-series distance methods (p. 1).

### 1. Introduction
- Tail latency (TP99) is the SLO that matters; Google wants TP99 in tens of ms for web search (p. 1).
- E-commerce firms compute TP99 per 1 minute or even per 1 second; large windows hide spikes (p. 1).
- Two challenges: scale (about 26k–29k web services, Fig. 1; "million level" metrics) and that ML/DL RCA needs heavy training and suits daily/seasonal anomalies, not second-scale heavy-tailed latency (p. 1–2).
- Required properties: low compute cost, high recall, real-time output (p. 2).
- Contributions: the SWLT problem; the ϵ-Diagnosis algorithm; a deployed system; result "reduce the candidate problem metrics to about 10%" (p. 2).

### 2. Small-window tail latency
- **Datasets.** Tens of thousands of services; 90% of apps run on fewer than 100 containers (p. 2). They pick 4 apps of different sizes (Table 1). They "manually verify the problematic containers and root-cause metrics" (p. 2), so ground truth is human labelling. 13 metric types per container (CPU, memory, disk I/O, ...), 1-minute resolution (p. 2).
- **Observations.** Fig. 2a: only 1 problematic container most of the time for Small/Medium/Big; Super up to 5 at the same time (p. 2). Small's TP99 jumps from a few ms to about 2.5 s (p. 2; the plot peaks near 3.5 s for one container, see figure notes).
- COV (std/mean) per container: COV > 1 means high variance. High-variance containers: Super 24, Big 12, Medium 18, Small 7 (p. 2).
- **Goals.** (1) fast, cheap diagnosis at runtime; (2) shrink the metric space "while guaranteeing not to miss any actual root-cause" (p. 2). So the design goal is recall first, precision second. This is a triage/filter tool, not a pinpointing tool.

### 3. ϵ-Diagnosis SWLT
- **Core assumption:** root-cause metrics in the problematic container change significantly between abnormal and normal periods (p. 3). RCA = find the changed metrics.
- **Detection:** plain threshold rule set by the admin, e.g. TP99 over 1 minute > 2000 ms raises an alarm. An "alarm window" (e.g. 15 min) suppresses repeated alarms and only the first is reported (p. 3).
- **Two samples:** a "snapshot" keeps app-layer metrics (throughput, QPS, concurrent load, response time, error-log count, log count, DB connections, parsed from Apache/Tomcat/MySQL logs) and infra metrics (CPU, memory, disk, network per container) (p. 3). Abnormal sample S_A = metrics in the alarm window. Normal sample S_N = metrics "during the normal period from the snapshot" (p. 3). How the normal period is chosen (length, offset, same time of day) is not stated.
- **Test:** H0: S_A = S_N vs Ha: S_A ≠ S_N; p-value by permutation test or bootstrap; reject if P < α (Eq. 1–2, p. 3). They write "if the confidence level is 99% and it is a two-sided test, the confidence threshold (α) is 0.05" (p. 3). This is a statistics mistake: a two-sided test at 99% confidence uses α = 0.01 total (or 0.005 per tail); α = 0.05 corresponds to 95%.
- **Algorithm 1** (p. 4): loop over N containers and M metrics; compute ρ(S_A, S_N) and P; if P < α, add the metric and the container to the candidate lists. Output: unranked set of candidate metrics and containers. No multiple-testing correction across N×M tests.
- **α trade-off:** low α misses root causes, high α adds false positives; α chosen empirically; auto-tuning is future work (p. 4).
- **ϵ-statistics:** chosen because energy statistics suit heavy-tailed, high-variance data at low cost [42] (p. 4). Eq. 3 defines ρ²(S_A, S_N) = cov²(S_A,S_N) / sqrt(σ²(S_A)σ²(S_N)), and 0 if a variance is 0 (p. 4). Claimed properties: distribution-free, scale-equivariant, rotation-invariant (p. 4).
  - Problem: Eq. 3 is written with ordinary covariance and standard deviation. As printed it is basically squared Pearson correlation, not energy distance. True distance correlation uses distance covariance (dCov). Also, distance correlation measures dependence between *paired* samples (needs equal length, matched in time), while the two-sample energy distance test measures whether two *distributions* differ. The paper mixes these two ideas. What was actually implemented is not clear.
- **System (Fig. 3, p. 4):** data layer (agents on Kubernetes, Apache Thrift with gzip, compression about 1/23) → Kafka → Flink computation layer (compute tail latency, detect SWLT, run ϵ-Diagnosis). Alarms in MySQL, time series in ClickHouse (p. 4).

### 4. Evaluations
#### 4.1 Operational data in real production
- Monitoring cluster about 300 containers, watching about 30,000 web services (p. 4).
- Fig. 4: about 30,000 long-tail alarms per hour, peak about 50,000, over three days. Diagnosis requests 8.3/s average, peak 13.9/s (p. 5).
- **Execution time** (Fig. 5, p. 5): on a quad-core i7 2.8 GHz, 16 GB laptop-class container. Small < 1 s; Medium and Big similar (about 4.5 s) because Big's alarm window is smaller (30 → 10 min) despite more containers; Super about 11 s. 80% of apps are small, so 10 containers serve all diagnosis requests (p. 5).
  - Meaning: cost scales with containers × metrics × window length × permutation count. 11 s for 260 containers × 13 metrics = 3,380 tests, so about 3 ms per test including permutations. Cheap. Number of permutations not stated.

#### 4.2 Performance of algorithms
- **Method:** α swept over [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5], mapped by the authors to confidence levels [99%, 98%, 96%, 90%, 80%, 60%, 40%, 20%, 0%] "(two-sides test)" (p. 5). The mapping is again odd (they use confidence = 1 − 2α). Fig. 6 axis shows 0.025, the text says 0.02.
- **Baselines:** Pearson correlation (Eq. 4), k-NN two-sample test [16, 26], MST (Friedman–Rafsky) two-sample test [15] (p. 5). All are "time-series similarity" tests. No baseline from other RCA families (graph-based, causal, ML).
- **Results:** Energy hits 100% recall at α = 0.05; KNN at 0.1; MST at 0.2; Pearson only at 0.5, so Pearson is dropped (p. 5–6).
- At each method's 100%-recall α, Energy keeps about 10% of metrics (Fig. 7) and has the best precision (Table 2) (p. 6). The authors say this is "since it uses the smallest α" (p. 6). That is honest: the advantage is mostly that Energy gives smaller p-values overall.
- **Fig. 8 (p. 6):** eight hand-picked patterns (Flat-UP, Flat-Down, Same-UP, Shift-UP, Similar-Gap 1/2, Fluctuation 1/2) with p-values per method. Energy is "more sensitive" on all. It also flags "Fluctuation 2" (P = 0.211, would pass at α = 0.5 only, so under α = 0.05 it is not flagged; the text calls it a false-positive risk). Pearson misses "Flat-UP" (P = 0.903), a common root-cause shape (p. 6).

### 5. Related work
- Rule/signature approaches (fingerprints [2, 6, 11]) and request-flow tracing (Dapper, X-Trace, Pinpoint, Pivot Tracing, ...) need a fault knowledge base or call graph; hard with tens of thousands of invocation graphs (p. 6).
- "Compared to rule based root-cause analysis, we do not need any operational knowledges and the training process" (p. 6).
- Closest prior: Luo et al. KDD 2014 [26] also frames incident diagnosis as a two-sample problem with a k-NN statistic. Draco [23] for chronic problems, Donut/VAE [46] for seasonal KPIs (p. 6).
- Claim: "no current root-cause analysis algorithm can scale to such granularity" (p. 6).

### 6. Conclusions
- Restates SWLT, the algorithm, deployment, and that it beats other time-series distance methods in finding all root-cause metrics "with highest confidence level" (p. 6–7). No limitations section, no threats to validity. Only future work named: auto-tuning α (p. 4).

### References
- 49 references (p. 7–8). Includes the authors' JCallGraph tracing paper [20] and tail-attack papers [37, 38, 47].

## Tables and figures explained

- **Fig. 1 (p. 2):** weekly count of web services, 26,306 (Jul 15, 2018) to 29,285 (Sep 30, 2018). About 11% growth in 11 weeks. Shows scale, not results.
- **Table 1 (p. 2):** the whole labelled evaluation set. Small: 2 bad of 15 containers, 2 root-cause metrics of 195. Medium: 2/55, 3 of 715. Big: 7/99, 12 of 1,287. Super: 13/260, 17 of 3,380. Alarm windows 15/30/10/5 min. Meaning: total labelled root-cause metrics = 34. With 1-minute data, an alarm window of 5 minutes means the abnormal sample has only 5 points per metric. Permutation tests on 5 vs N points have very coarse p-values.
- **Fig. 2a (p. 3):** TP99 per container over time (x-axis in minutes, 0–25 Small, 0–60 Medium, 0–18 Big, 0–9 Super). Small: peaks up to about 3.5 s in one container, about 2.4 s in another. Medium: one container about 16 s at the start. Super's TP99 stays under about 230 ms. Meaning: spikes are short and isolated to a few containers.
- **Fig. 2b (p. 3):** COV bars per container, red line at 1. Many containers exceed 1 in every app. Meaning: the latency series are spiky, which motivates a distribution-free test.
- **Fig. 3 (p. 4):** architecture diagram (Kubernetes → Kafka → Flink). No numbers.
- **Fig. 4 (p. 5):** hourly long-tail alarm counts, roughly 15k–48k per hour across about 3 days (Oct 27–30, 2018 from the axis labels). Meaning: alarms are very frequent, so the diagnosis must be cheap. It also says the threshold detector fires constantly; how many of these alarms are real incidents is not discussed.
- **Fig. 5 (p. 5):** runtime, read from the bars: Small about 0.9 s, Medium about 4.5 s, Big about 4.6 s, Super about 11.2 s.
- **Fig. 6 (p. 5):** recall vs α (pooled over all four datasets). Read from the plot: at α = 0.005 Energy is about 30%, others about 5–12%; at 0.025 Energy about 82%; Energy 100% at 0.05; KNN 100% at 0.1; MST 100% at 0.2; Pearson rises slowly and reaches 100% only at 0.5. With only 34 root-cause metrics in total, each step of recall is about 3 percentage points (1 metric).
- **Fig. 7 (p. 5):** % of metrics kept at each method's 100%-recall α. Read from bars: Energy about 9 / 11 / 13 / 14% (Small/Medium/Big/Super); KNN about 22 / 27 / 26 / 38%; MST about 25 / 29 / 31 / 46%. Meaning: Energy leaves the operator about 2–3× fewer metrics to inspect. For Super, 14% of 3,380 is still about 470 metrics, for 17 true ones.
- **Table 2 (p. 6):** precision. Energy 79 / 72 / 76 / 72%; KNN 76 / 67 / 65 / 62%; MST 62 / 59 / 67 / 66%. Energy is best by 3–14 points. **These numbers do not fit Fig. 7.** If Energy keeps about 9% of 195 Small metrics (about 18) and only 2 are true root causes, metric-level precision would be about 11%, not 79%. So "precision" must be computed some other way (maybe per container, or on a different denominator). The paper does not define it.
- **Fig. 8 (p. 6):** 8 example pattern pairs (red vs green lines, from real infra metrics like load_1_min, memory_ram_used, disk, net_IO_in, cpu_prct_used) with p-values. Energy: Flat-UP 0.043, Flat-Down 0, Same-UP 0.061, Shift-UP 0.047, Similar-Gap 1 0.031, Similar-Gap 2 0.001, Fluctuation 1 0, Fluctuation 2 0.211. Pearson: Flat-UP 0.903, Shift-UP 0.924, Fluctuation 2 0.901. Note Same-UP at 0.061 would be missed at α = 0.05 by Energy, while KNN gives 0.033. So Energy is not "more sensitive ... for all of the cases" (p. 6) as claimed; on Same-UP KNN is lower. Hand-picked examples, not a systematic test.

## Key findings to cite (with page numbers)

- SWLT hits only a few containers: usually 1 for Small/Medium/Big, up to 5 at once for Super (p. 2).
- Energy-based test reaches 100% recall at α = 0.05; KNN needs 0.1, MST 0.2, Pearson 0.5 (p. 5).
- At 100% recall, Energy keeps about 10% of metrics (Fig. 7, p. 5–6).
- Precision: Energy 72–79%, KNN 62–76%, MST 59–67% (Table 2, p. 6).
- Runtime under 1 s for a 15-container app, about 11 s for 260 containers on a 4-core i7 (Fig. 5, p. 5).
- In production: about 30,000 long-tail alarms per hour (peak 50,000), 8.3 diagnosis requests/s (peak 13.9) (p. 5).

## Quotable sentences

> "We assume that once the long response time occurs, root-cause metrics in the problematic container might significantly change between the abnormal and normal periods." (p. 3)

> "Compared to rule based root-cause analysis, we do not need any operational knowledges and the training process." (p. 6)

> "the algorithm can significantly reduce the problem space (metrics) while guaranteeing not to miss any actual root-cause." (p. 2)

> "We leave the auto-tuning of α as our future work." (p. 4)

## Methodology weaknesses and things glossed over

- **Tiny labelled evaluation.** 4 apps, 34 root-cause metrics in total, and seemingly one alarm window each (Table 1, p. 2). No repeats, no confidence intervals. One metric changes recall by about 3 points.
- **α tuned on the test data.** The "best" α is picked by sweeping on the same 4 datasets used to report results (p. 5). No held-out set. The headline "100% recall at α = 0.05" is an in-sample number.
- **Comparison favours Energy by design.** Each method is compared at its own 100%-recall α. Energy wins because its p-values are smaller in general; the authors admit this (p. 6). A rank-based comparison (AUC, top-k) would be fairer.
- **The statistic is not clearly defined.** Eq. 3 is written with ordinary cov and σ, which is Pearson-like, not energy distance (p. 4). Distance correlation (dependence of paired samples) is confused with the energy two-sample test (equal distributions). Number of permutations unknown. Hard to reproduce exactly.
- **Statistics errors.** "99% confidence, two-sided → α = 0.05" (p. 3) and the α-to-confidence table (p. 5) are wrong. No multiple-testing correction over thousands of tests; at α = 0.05 about 5% of unchanged metrics pass by chance, which alone explains part of the "about 10% kept".
- **Precision is undefined and inconsistent with Fig. 7** (see Table 2 notes). This is the most serious reporting gap.
- **Normal-window choice not described** (p. 3). Results depend strongly on it (load changes, daily cycles).
- **Very short samples.** 1-minute resolution and 5–30 minute alarm windows mean 5–30 points per abnormal sample (Table 1, p. 2). The paper says it targets 1-second windows, but all metrics are 1-minute.
- **Output is an unranked set of changed metrics, not a root cause.** A changed metric is often a symptom (CPU rises because traffic rises). There is no causal step, no ranking, no mechanism.
- **Ground truth is manual** ("manually verify", p. 2) with no description of how or by whom; no inter-rater check.
- **No baselines from other RCA families** (graph-based, causal discovery, ML). "No current root-cause analysis algorithm can scale to such granularity" (p. 2, p. 6) is asserted, not tested.
- **Per-container testing ignores call dependencies.** A downstream container's fault shows up upstream too; Alg. 1 would flag both.
- **No limitations or threats section.** The deployment numbers (Fig. 4) show the system runs, not that its answers were correct in production.

## Open questions the paper leaves

- How accurate is ϵ-Diagnosis on a larger, controlled, labelled set with known root causes? — **Yes, our 1079 labelled runs with exact fault windows can answer this.**
- Does it localise the right container, and does it help find the mechanism (CPU throttling vs lock contention vs I/O)? — Our labels include container and mechanism, so we can measure both.
- How to choose the normal window and α without test-set tuning? — We can fix them on the dev split and report on the held-out test split.
- Does the method work on kernel-derived signals (run-queue wait, futex wait, syscall latency per container) and not only on coarse resource metrics? — We can build such series from LTTng and test it.
- How much do the false positives (about 1 in 10 metrics flagged) cost an operator? — Partly; we can count flagged-but-irrelevant metrics per run.

## How we can use it

- **Related-work sentence (draft):** "Statistical metric-based RCA methods such as ϵ-Diagnosis (Shan et al., 2019) compare each metric's distribution in an anomalous window with a normal window and report the metrics that changed. They need no expert knowledge and no training, but they return a set of changed metrics, not a diagnosed mechanism, and changed metrics are often symptoms rather than causes."
- **Method to borrow (as a cheap baseline, yes it can run on our data):**
  - Inputs we already have per run: the fault window (ground truth from `$FAULT_STATE_DIR` / run metadata), a pre-fault baseline window, and per-container metrics (Prometheus/cAdvisor CPU, memory, disk, network, throttling). We can also add kernel-derived per-container series from LTTng (sched_switch wait time, futex wait, syscall latency, I/O counts) at 1 s resolution, which is closer to the paper's "1-second" goal than its own 1-minute data.
  - Test: two-sample energy distance with permutation p-value (`scipy.stats.energy_distance` + a simple permutation loop, or the `dcor` package's `energy_test`). Fix α = 0.05 and the normal window on the dev split. Add Benjamini–Hochberg as a variant.
  - Scoring: rank metrics by p-value (ties by energy distance) to get AC@k / top-k for the root-cause container and resource. Map metric families to our problem categories (e.g. cpu_throttled → CPU cap family) to get a crude "mechanism" accuracy. Cost: seconds of CPU per run, zero LLM tokens; a strong contrast for our cost table.
  - Expected weakness to show: it should do well on resource faults that move a container metric (CPU cap, memory pressure, disk) and poorly on faults with no metric shift or with propagation (lock contention, deadlock, DNS delay, event-loop block), and it cannot name the mechanism. That contrast is exactly what blueprints add.
- **Compare with our results:** report its container-level and metric-level hit rate per problem family next to the tools-only sweep and the agent. Their in-sample "100% recall, about 10% kept" (p. 5–6) is a claim we can test out of sample.
- **Weakness or reviewer comment of ours it helps fix:** answers the likely reviewer question "would a cheap statistical method do just as well as an LLM agent with blueprints?" A non-LLM baseline like this one is needed. (No PLAN.md ids checked; see To verify.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Data: metrics only (container CPU, memory, disk, network at 1-minute resolution, plus log-derived app counters like QPS and error-log counts) (p. 2–3). No kernel traces, no distributed traces.
- Expert knowledge: explicitly none; the paper presents "no operational knowledge" as a strength over rule-based diagnosis (p. 6). Our position is the opposite: written blueprints encode the expert's mechanism and decision rule. This paper is a clean example of the "knowledge-free statistical" end of the spectrum we should place ourselves against.
- Evaluation style: in-sample α tuning, 4 incidents, manual labels, no held-out set. Our frozen dev/test protocol directly addresses these gaps; we can say so when citing it.
- Reviewer threat against us: "a 2019 method answers in under a second with no LLM; why pay for an agent?" We should answer with the baseline numbers above (accuracy per family and mechanism naming), not only with argument.
- Kernel tracing link: the energy two-sample test can be run on kernel-derived per-container latency distributions (e.g. run-queue wait per thread) from LTTng; this would be a fair "statistical on kernel data" baseline.

## To verify

- Whether the deployed implementation used distance correlation, energy distance, or Pearson as printed in Eq. 3 (p. 4) — not resolvable from the paper.
- How "precision" in Table 2 was computed (p. 6).
- Exact number of incidents (alarm windows) per dataset; Table 1 suggests one each.
- Values read from bar/line charts (Fig. 5, 6, 7) are visual estimates.
- PLAN.md reviewer-comment ids that this baseline addresses were not checked.

## Terms

- Tail latency (TP99): the response time that 99% of requests beat; it measures the slowest 1% of requests.
- SLO (service-level objective): a target the service promises, such as "TP99 under 200 ms".
- Small-window long-tail latency (SWLT): the paper's name for TP99 spikes computed over very short windows (1 minute or 1 second).
- Alarm window: a period after an alarm during which repeat alarms of the same type are suppressed; the paper uses it as the abnormal sample.
- Two-sample test: a statistical test that asks whether two sets of numbers come from the same distribution.
- Permutation test: a way to get a p-value by shuffling the labels of the two samples many times and seeing how often the shuffled result is as extreme as the real one.
- p-value: the chance of seeing a difference this large if the two samples really came from the same distribution; small means "likely different".
- Confidence threshold (α): the p-value cutoff below which the paper calls a metric changed.
- Energy distance / ϵ-statistics: a distance between two distributions based on average pairwise distances between points; zero only if the distributions are equal.
- Distance correlation: a measure of dependence between two paired variables that also catches non-linear relations.
- Coefficient of variation (COV): standard deviation divided by mean; above 1 means very spiky data.
- MST two-sample test (Friedman–Rafsky): builds a minimum spanning tree over pooled points and counts edges that link the two samples; few such edges means the samples differ.
- k-NN two-sample test: checks whether each point's nearest neighbours mostly come from its own sample; if so, the samples differ.
- Multiple-testing correction: adjusting p-values when running many tests so that chance "hits" do not pile up (e.g. Benjamini–Hochberg).
