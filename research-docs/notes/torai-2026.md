# TORAI: multi-source RCA when some services have no traces ("blind spots")

## Citation

- **APA:** Pham, L., Ha, H., Zhang, X., & Zhang, H. (2026). TORAI: Multi-source Root Cause Analysis for Blind Spots in Microservice Service Call Graph. *Proceedings of the ACM on Software Engineering*, 3(FSE), Article FSE130, 23 pages. https://doi.org/10.1145/3808137
- **In-text:** (Pham et al., 2026)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2026_TORAI-Multi-source-Root-Cause-Analysis-for-Blind-Spots-in-Microservice.pdf`
- **Version:** arXiv copy (arXiv:2604.13522v2, 18 Apr 2026, p. 1) in the final ACM layout of the accepted FSE 2026 paper ("Received 2026-02-16; accepted 2026-03-24", p. 23). Page numbers below are the PDF pages 1-23, which match the printed FSE130:1 to FSE130:23. The ACM Digital Library version may differ slightly.
- **Cite key:** pham2026torai

```bibtex
@article{pham2026torai,
  author  = {Pham, Luan and Ha, Huong and Zhang, Xiuzhen and Zhang, Hongyu},
  title   = {{TORAI}: Multi-source Root Cause Analysis for Blind Spots in Microservice Service Call Graph},
  journal = {Proceedings of the ACM on Software Engineering},
  year    = {2026},
  volume  = {3},
  number  = {FSE},
  pages   = {FSE130:1--FSE130:23},
  doi     = {10.1145/3808137}
}
```

## Why it matters for our paper (2-4 lines)

TORAI is a recent FSE paper with the same basic message as ours: the usual telemetry leaves gaps ("blind spots"), and RCA must still work when it does. Their gap is services that have no distributed traces. Our gap is a level lower: causes in the kernel that metrics, logs and traces cannot show. It belongs in related work and the motivation. It also gives us a strong, cheap, unsupervised baseline that is open source (RCAEval) and already runs on Sock Shop and Train Ticket. A reviewer could ask why we did not run it.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method plus empirical evaluation |
| Data source | Own fault-injection runs on Online Boutique, Sock Shop and Train Ticket (Kubernetes, 5 worker nodes), plus 10 real failures from "a major Internet service provider" (p. 10, 17) |
| Scope (country, system, domain) | Microservice systems. Metrics, logs and app traces only. No kernel data |
| Period | Benchmark: 10 min normal, then fault (p. 10). Real-world data: 15 days from May 31, 2020 (p. 17) |
| Sample size (N, unit) | 270 benchmark failure cases (90 per system = 5 services x 6 faults x 3 repeats) plus 10 real failures (p. 3, 10-11, 17) |
| Main method | Unsupervised pipeline: z-score severity per source, GMM clustering of services, causal discovery (Psi-PC, as in RCD) inside each cluster, rank merge, then a median/IQR test for the fine-grained indicator (p. 5-9) |
| Evaluation (metric, baseline) | AC@1, AC@3, Avg@5. Nine baselines: PDiagnose, HeMiRCA, CausalRCA, MicroCause, RCD, CIRCA, BARO, MicroRank, TraceRCA. 5 repeats, ANOVA and t-tests (p. 11) |
| Main finding (one line, with number) | Coarse-grained Avg@5 of 0.93 (Online Boutique), 0.94 (Sock Shop, no traces at all), 0.89 (Train Ticket), against the best baseline at 0.81, 0.90 and 0.81 (p. 13-14) |

## Section-by-section notes

### Abstract
- Existing multi-source RCA builds a service call graph from traces. It assumes every service is traced. Services without traces (compiled software, unsupported services) are called "blind spots" (p. 1).
- TORAI does not use the call graph. It scores anomaly severity from whatever data exists, clusters services, runs causal analysis per cluster, merges rankings and uses a hypothesis test for fine-grained root causes (p. 1).
- Claims: beats baselines "remarkably" with blind spots, and the root cause is in the top-3 for all real-world failures (p. 1).

### 1. Introduction
- Three data types: metrics, logs, traces. Traces need code changes for distributed tracing (p. 1-2).
- Fig. 1 (p. 2): Online Boutique call graph where some services have no traces. A simple picture, not a result.
- Three limits of prior multi-source RCA (p. 2): (1) assume full trace coverage, (2) supervised, need many labels, (3) intrusive, e.g. Nezha needs a trace_id in every log line.
- Their goal (boxed, p. 2): no call graph from traces, unsupervised, no new code changes.
- Evaluation: 270 failure cases from 3 systems plus 10 real incidents, 9 baselines (p. 3). Real-world: "100% accuracy in ranking the root cause within the top three" (p. 3).

### 2. Background
- **2.1 Terms (p. 3):** failure = a service cannot do its job; fault = the root cause (CPU overload, memory leak, network loss); anomaly = the observable symptom. Coarse-grained root cause = the service. Fine-grained root cause = the indicator (a specific metric, log or trace).
- **2.2 Problem (p. 3):** per service, metrics, logs and traces "if available". Given the detection time t_A, use data before it as normal and data after it as failure. Output: ranked services plus ranked indicators.
- **2.3.1 Blind spots (p. 4):** defines blind spots as services "not detected by the traces but that should be". Cites: systems with up to 1,500 services; engineers spend hours instrumenting tens of lines; TraceWeaver says eBPF is "insufficient to solve the tracing challenge" because header propagation is not guaranteed; an industry blog (Odigos) says blind spots stay common even with eBPF tracing. They say metrics and logs are "relatively easy to collect" without code changes (p. 4).
- **2.3.2 (p. 4):** supervised methods need labels; systems change; new faults appear; labeling is costly.
- **2.3.3 (p. 4-5):** tight integration (Nezha, Eadro, DiagFusion) breaks with blind spots, since metrics and logs of untraced services have no place on the graph. Other methods drop traces or logs entirely.
- **2.3.4 (p. 5):** they do not rebuild the call graph. They cite a NeurIPS 2025 theory paper [39] that ranking by anomaly scores is causally justified, and their own ASE 2024 study [45] that call-graph or causal-graph reconstruction is often weak for RCA.

### 3. TORAI method
- **3.1 Transform data (p. 5-6):** metrics = four golden signals (traffic, saturation, latency, errors). Logs: parse with Drain, count each template per time bin (they ignore log meaning on purpose). Traces: latency and status code per operation turned into time series; no call graph built.
- **3.2 SeverityScorer (p. 6-7):** for every series, mean and std from the normal period; per point z-score |x - mu|/sigma; severity = max over the failure window. Per service: metric severity = sum over its metric series; trace severity = sum; log severity = max over templates (because template counts vary a lot). A missing source gets 0. So a service with no traces simply has a 0 in that slot.
- **3.3 SymptomCluster (p. 7):** Gaussian Mixture Model on the 3-number severity vectors of all services. Number of clusters picked by lowest BIC, trying "all possible values". Clusters ranked by mean severity. Soft clustering lets a weak service sit in several clusters.
- **3.4 CausalRanker (p. 7-8):** inside each cluster, random chunks of time series, Psi-PC causal discovery for interventional targets, recursive merge until one chunk. Ranked by independence test scores. This is the RCD method [25] applied per cluster. Fig. 3 (p. 7) is a toy causal graph (Service 1 CPU causes ErrLog and TraceLat).
- **3.5 RankAggregation (p. 8-9):** cluster order first, then causal order inside. Algorithm 1 (p. 9) is a plain concatenation. They admit: when the root cause shows weak anomalies (e.g., a code defect seen only downstream), TORAI ranks the affected services at the top and the operator must "trace back" from there (p. 9).
- **3.6 FineGrainer (p. 9):** per indicator, median and IQR from the normal period; score = max |x - med|/IQR in the failure window. Median/IQR chosen because a late detection time puts failure points into the "normal" window (Fig. 4, p. 9). This is the same test as their earlier method BARO [44] (p. 12 describes BARO as "median and IQR").

### 4. Experimental results
- **RQs (p. 10):** RQ1 coarse-grained, RQ2 fine-grained, RQ3 time, RQ4 ablation, RQ5 real-world.
- **4.1 Datasets (p. 10-11):** Table 1 (p. 10): Online Boutique 11 services, 77 metrics, 33±9 log templates, 17 trace operations; Sock Shop 11 services, 74 metrics, 67±53 templates, no traces; Train Ticket 64 services, 376 metrics, 163±44 templates, 148.3±26 trace operations. 6 faults each, 90 cases each. Load 40-50 req/s. Metrics via Prometheus + cAdvisor + Istio; logs via Vector + Loki into Elasticsearch; traces via Jaeger (p. 10). Faults: CPU, MEM, DISK, SOCKET via stress-ng; DELAY and LOSS via tc. Five target services per system (Sock Shop: user, catalogue, orders, payment, carts) (p. 10). 3 repeats per fault and service (p. 11).
  - Default blind spots: Online Boutique 7 of 11 traced (4 blind), Sock Shop not traced at all, Train Ticket 27 of 64 traced (37 blind) (p. 11).
- **4.2 Metrics (p. 11):** AC@k = share of cases with the true root cause in the top k. Avg@k = mean of AC@1..AC@k. T1/T3/A5 = AC@1, AC@3, Avg@5. Servers with 8 CPUs and 16 GB. Every experiment repeated 5 times, mean reported. One-way ANOVA plus pairwise t-tests, p < 0.05.
- **4.3 Baselines (p. 11-12):** nine methods. Public code with default settings, "verified" by reproducing the original numbers; PDiagnose re-implemented (no public code). Eadro, DiagFusion, Nezha etc. left out because they need labels or trace_id in logs (p. 12). Four baselines (CausalRCA, MicroCause, RCD, BARO) are metric-only and need no traces.
- **4.4 RQ1 coarse-grained (p. 12-14):** see tables below. Claims: best on all three systems; works on Sock Shop with no traces where PDiagnose and HeMiRCA cannot run; on Train Ticket A5 0.89 vs best CausalRCA 0.43, CIRCA 0.46, RCD 0.64 (p. 14). Per fault on Train Ticket A5: CPU 0.83, MEM 1, DISK 1, SOCKET 0.93, DELAY 0.66, LOSS 0.92 (p. 14).
- **4.5 RQ2 fine-grained (p. 14-15):** ground truth indicator = the indicator linked to the injection, e.g. CPU hog in order service means "order-cpu" (p. 14). Baselines get their best data-source setup (p. 15).
- **4.6 RQ3 efficiency (p. 16):** TORAI 12.9 s, 15.63 s, 20.59 s per case. BARO 0.01 s. CausalRCA 179 s on Online Boutique and over the 2-hour limit on Train Ticket (text says 20,200 s, p. 16).
- **4.7 RQ4 ablation (p. 16-17):** each part alone vs full TORAI. Note the ablation is not "remove one part"; it is "use one part alone".
- **4.8 RQ5 real world (p. 17-18):** production system of a major Internet provider, more than 50 million users; components OSB (Oracle Service Bus), service, DB, Docker, OS. Only metrics and traces (no logs, for confidentiality). 10 failures, root cause confirmed by engineers. Container: 10 metrics; host: 50 metric types; Oracle DB: 47 metrics; over 169,000 traces; 15 days from May 31, 2020; each fault 5 minutes; 5 fault types: CPU exhaustion, network delay, packet loss, container network error, database failure (p. 17). Table 10 (p. 17) only shows example rows.
- **4.9 Blind-spot sensitivity (p. 18-19):** remove traces from 0% to 100% of instrumented services, 10% steps, on Online Boutique and Train Ticket.
- **4.10 Code-level fault (p. 19):** one injected "incorrect parameter value" bug in Online Boutique cartservice. FineGrainer ranks the stack-trace log template as the indicator because its normal median is 0 (Fig. 7, Fig. 8). One case, no baselines.

### 5. Threats to validity (p. 20)
- Internal: reused public baseline code, replicated results, 5 repeats.
- Construct: standard metrics.
- External: standard benchmark systems.
- Assumption: root-cause indicators show distribution changes. They say they do not assume the root cause has the highest raw anomaly score.
- Conclusion: fault types may not represent all faults; they say these are "representative" because many earlier papers use them.

### 6. Conclusion and 7. Data availability (p. 20)
- Restates the contribution. Code is in RCAEval (github.com/phamquiluan/rcaeval) and on Figshare; datasets on Figshare (doi 10.6084/m9.figshare.31925976.v1, p. 22).
- No future-work section beyond one line about other systems such as distributed databases (p. 20).

## Tables and figures explained

All tables and figures with results were viewed as page images (pages 6, 9, 13-16, 18-19).

- **Table 2, Online Boutique coarse-grained (p. 13).** TORAI with metrics+logs+traces: T1 0.83, T3 0.95, A5 0.93. Best baselines: BARO metric+log 0.69/0.82/0.81, RCD all-sources 0.63/0.80/0.79, CIRCA metric-only 0.67/0.89/0.85. Meaning: TORAI puts the right service first in 83% of cases, about 14-16 points more than the best baselines at top-1. At top-3 the gap is small (0.95 vs 0.89 for CIRCA metric-only). Log-only and trace-only baselines are weak (many A5 below 0.5), so the metrics carry most of the signal. TORAI's weak spot is DELAY (A5 0.76).
- **Table 3, Sock Shop coarse-grained, no traces (p. 13).** TORAI metric+log: 0.84/0.96/0.94. CIRCA metric-only: 0.74/0.92/0.90. BARO metric-only: 0.07/0.96/0.76. Meaning: on Sock Shop the gap at top-3 to a metric-only method (CIRCA) is only 4 points. BARO almost never ranks the true service first (0.07) but nearly always in the top 3 (0.96). That pattern suggests a systematic tie or ordering problem (e.g., the front-end always ranked first), not a lack of signal. The paper does not explain it.
- **Table 4, Train Ticket coarse-grained (p. 14).** TORAI all sources: 0.77/0.92/0.89; metric+log: 0.74/0.84/0.83. Best baselines: BARO 0.69/0.82/0.81, TraceRCA trace-only 0.66/0.79/0.77, PDiagnose 0.48/0.70/0.67. Note: the text says TORAI wins by a "large margin" over CausalRCA (0.43), CIRCA (0.46), RCD (0.64) (p. 12, 14), but the closest baseline is BARO at 0.81 A5, only 8 points behind. **Every BARO row in Table 4 (Metric, Log, Trace, Metric+Log, Metric+Log+Trace) is digit-for-digit the same as the BARO rows in Table 2 for Online Boutique.** Two different systems (11 vs 64 services) giving identical 21-number rows five times is very unlikely. This looks like a copy error in the table. I flag it; I cannot tell which numbers are right.
- **Tables 5-7, fine-grained (p. 15).** TORAI average A5: 0.68 (OB), 0.69 (SS), 0.68 (TT). Second best: CIRCA 0.55 (OB), CIRCA 0.67 (SS), BARO 0.54 (TT). Meaning: finding the exact indicator is much harder than finding the service (about 0.68 vs 0.9). On Sock Shop, CIRCA is within 2 points of TORAI, and CIRCA's average T3 (0.69) is higher than TORAI's (0.68). SOCKET faults are nearly invisible at the indicator level for every method (TORAI T1 = 0 on OB and SS, 0.07 on TT). The text says BARO is "the second-best method" on OB with 0.39 (p. 15), but Table 5 shows CIRCA at 0.55 A5 and 0.38 T1. The text is wrong or refers to a different number.
- **Table 8, time per case in seconds (p. 16).** TORAI 12.9 / 15.63 / 20.59. BARO 0.01. RCD 3.91 / 2.96 / 20.87. MicroCause up to 3935.85. Meaning: TORAI is fine for online use, but it is about 1000-2000 times slower than BARO, which is close to it in accuracy.
- **Table 9, ablation (p. 16).** SeverityScorer alone (just the mean z-score per service) on OB all sources: 0.82/0.94/0.92 vs full TORAI 0.83/0.95/0.93. On Sock Shop: 0.80/0.95/0.93 vs 0.84/0.96/0.94. On TT: 0.71/0.87/0.85 vs 0.77/0.92/0.89. Meaning: a simple z-score ranking gets almost all of TORAI's accuracy. The clustering and causal steps add 1 point (OB), 1-4 points (SS) and 4-6 points (TT). CausalRanker alone is poor on TT (T1 0.10). The FineGrainer-alone row is 0.69/0.82/0.81 for OB and TT, in both data settings; this equals BARO metric+log on OB, which fits FineGrainer being BARO's test. No significance test is reported for the ablation.
- **Table 11, real world (p. 18).** TORAI AC@1 0.60, AC@3 1.00, AC@5 1.00, Avg@5 0.88. BARO 0.70 / 0.90 / 0.90 / 0.82. PDiagnose 0.60 / 0.80 / 0.80 / 0.74. With 10 cases each 0.10 is one failure. So BARO gets one more case right at top-1; TORAI gets one more right at top-3. This is not evidence that TORAI is better; the sample is too small.
- **Fig. 4 (p. 9).** Illustration of why median/IQR is robust when the detection time is late: CPU mean/std vs median/IQR before and after. Toy numbers (mu 0.05 vs 1.29), not a result.
- **Fig. 6 (p. 18), blind-spot sensitivity.** OB: AC@1 roughly 0.64-0.89, AC@3 above 0.82, with 100% blind spots at 0.80 AC@1 and 0.95 AC@3. TT: Avg@5 from 0.89 at 0% to 0.716 at 70%, then up again at 100% (AC@1 0.74, AC@3 0.84) (p. 18-19). Meaning: traces add little. On TT, partial traces are worse than no traces. So "blind spots" here barely matter for TORAI because metrics and logs carry the signal. One random draw per level, no error bars.
- **Fig. 8 (p. 19).** Stack-trace log count is 0 before the fault and about 5-15 per bin after; normal log count stays around 60-90. Shows why median/IQR flags it (IQR of a zero series is 0; the paper does not say how a divide by zero is handled).

## Key findings to cite (with page numbers)

- Coarse-grained Avg@5: 0.93 (Online Boutique), 0.94 (Sock Shop, no traces), 0.89 (Train Ticket) (p. 13-14).
- Sock Shop has no traces by default; Train Ticket has 37 of 64 services untraced; Online Boutique 4 of 11 (p. 11).
- With 100% blind spots on Online Boutique, TORAI still gets 0.80 AC@1 and 0.95 AC@3 (p. 18).
- Fine-grained Avg@5 about 0.68-0.69 on all three systems (p. 15).
- 12.9-20.59 s per case; BARO 0.01 s (p. 16).
- Real world: AC@3 1.00 on 10 failures, but AC@1 0.60 vs BARO 0.70 (p. 18).
- A simple severity z-score alone reaches 0.92 Avg@5 on Online Boutique vs 0.93 for full TORAI (p. 16).

## Quotable sentences

> "Existing multi-source root cause analysis (RCA) methods for microservice systems assume all services have traces to construct a service call graph. However, this assumption is not practical as microservice systems evolve rapidly and may contain blackbox services without traces, such as compiled software or unsupported services." (p. 1)

> "In this paper, we refer to services or components not detected by the traces but that should be as blind spots." (p. 4)

> "TraceWeaver [16] explicitly acknowledges that eBPF is “insufficient to solve the tracing challenge” as “there is no guarantee that the application will propagate these headers to related outgoing backend requests.”" (p. 4)

> "In cases where the root cause does not exhibit strong anomalies (e.g., a code defect that only manifests in downstream services), TORAI ranks the affected services at the top." (p. 9)

> "TORAI can diagnose other fault types (e.g., code-level faults [18]) as long as the issues manifest symptoms in telemetry data." (p. 19)

## Methodology weaknesses and things glossed over

- **Blind spot is narrow.** A "blind spot" here only means "no traces". Every service still has container metrics (cAdvisor, Istio) and logs (p. 10). So the paper tests missing traces, not missing visibility. A fault that no metric, log or trace shows is out of scope by design ("as long as the issues manifest symptoms in telemetry data", p. 19).
- **Easy fault set.** All six faults are stress-ng or tc injections (p. 10). Each one moves its own resource metric directly (CPU hog moves CPU). The fine-grained ground truth is that same metric ("order-cpu", p. 14). This makes the task close to "find the metric that moved most". No locks, scheduling, I/O wait inside the app, GC, or config faults.
- **Likely copy error in Table 4.** All five BARO row groups for Train Ticket equal the Online Boutique ones (p. 13-14). This affects the main Train Ticket comparison, because BARO is the strongest baseline there.
- **Text and tables disagree.** "BARO, the second-best method ... 0.39" on Online Boutique fine-grained (p. 15) while CIRCA has 0.55 in Table 5. "TORAI outperforms all baselines in fine-grained RCA" (p. 15) while CIRCA's Sock Shop average T3 is higher (Table 6). The Train Ticket "large margin" text (p. 14) names weak baselines and skips BARO at 0.81.
- **The method's added value is small.** SeverityScorer alone is within 1-6 points of TORAI (Table 9, p. 16). No ablation removes a single step (e.g., TORAI without clustering). No significance test on the ablation.
- **Anomaly detection is not described.** The whole method depends on the detection time t_A and window T (p. 3, 6), but the paper does not say which detector sets t_A in the experiments, or how long T is. If t_A is the known injection time, the evaluation is easier than real use.
- **"Five repeats" may mean little.** Experiments are repeated 5 times and averaged (p. 11), but no standard deviation is shown. Only the 3 data repeats per fault are real independent runs. The t-tests over 15 cases per cell (5 services x 3 repeats) have low power.
- **Real-world set is tiny.** 10 failures, metrics and traces only, from 2020 (p. 17). Differences between methods are one case each (Table 11, p. 18). The dates and OSB components suggest a known public AIOps challenge dataset, but the paper does not name it (to verify).
- **No LLM or agent baselines** and no comparison with knowledge-based diagnosis (runbooks, SOPs). Supervised methods are excluded with the reason that labels are "unavailable to us" (p. 12), although they inject faults and therefore have labels.
- **Sensitivity study** uses one random removal per level and no error bars (p. 18). The rise at 100% on Train Ticket is explained by "noise" from partial traces, which also means trace handling can hurt.
- **Code-level fault** is one case, no baselines, and the fault produces exception logs, so it is the easy kind (p. 19). Zero-IQR handling for that series is not explained.
- **Author overlap.** The same group built BARO, RCAEval and the "how far are we" study used to justify design choices [44, 45, 47]. FineGrainer reuses BARO's test. Not wrong, but the baseline set and benchmark both come from the same team.

## Open questions the paper leaves

- What happens when the cause leaves no trace in metrics, logs or traces (e.g., lock contention, CPU throttling with flat utilisation, scheduler delay, page cache effects)? Our work can answer this: we have problems built so that upper-layer data is weak, and kernel traces.
- Does the "find the most-moved metric" approach still work when the fault does not map to one resource metric? Our 79 problems include many such cases; running TORAI/BARO from RCAEval on our metrics would measure it.
- Can the method explain the mechanism (why the CPU went up), not just name the indicator? Our blueprints produce a mechanism and evidence, so we can show what TORAI's output lacks.
- How sensitive is TORAI to the detection time and window? Not tested. We could test with our known fault start times.
- Which numbers in Table 4 are correct for BARO on Train Ticket? Only the authors can answer.

## How we can use it

- **Related-work sentence (draft):** "Recent multi-source RCA methods handle services that lack distributed traces by scoring metric and log anomalies without a call graph (Pham et al., 2026). They still assume the fault shows up in metrics, logs or traces. We target faults where it does not, and read the cause from kernel traces."
- **Method to borrow:**
  - Their blind-spot framing ("components not detected by the traces but that should be", p. 4) is a clean way to state our gap one layer down: kernel blind spots of the whole observability stack.
  - The sensitivity design (remove a modality from 0% to 100% of services, p. 18) is a simple template for our modality ablation (e.g., remove kernel data, or remove app traces).
  - The z-score severity score (SeverityScorer) is a cheap, strong first-stage filter. We could compare our selector against "rank services by z-score" as a trivial baseline.
- **Compare with our results:**
  - Run TORAI and BARO (RCAEval is public) on our Sock Shop and Train Ticket metrics and logs, for the same runs the agent sees. Report per problem family. If they do well on CPU/MEM-type problems and fail on kernel-only problems, that is direct support for our claim. If they do well everywhere, we must say clearly what our method adds (mechanism, evidence, unknown-problem selection).
  - Their AC@k service ranking is a different output from our verdict on a root cause type. We should explain the mapping if we report against them.
  - Their cost: 13-21 s per case on CPU, no LLM (p. 16). Our cost section should state agent time and dollars next to this.
- **Expert knowledge:** TORAI encodes no expert knowledge. All logic is generic statistics plus causal discovery. Our blueprints encode problem-specific diagnosis steps. This is a clear contrast for the discussion: they gain generality but stop at "which metric moved"; we gain mechanism but need a blueprint per problem.
- **Weakness or reviewer comment of ours it helps fix:** (no PLAN.md ids given to me; to map by the main agent)
  - Reviewer threat: "Simple unsupervised metric methods already reach Avg@5 near 0.9 on Sock Shop and Train Ticket. Why use kernel traces and an LLM?" We need the TORAI/BARO baseline run on our data to answer.
  - Reviewer threat: "Your faults are injected, like theirs." We should show our problems are less direct than stress-ng/tc and the ground truth is not just "the metric we stressed".

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct conceptual link: the blind-spot idea. TORAI shows that missing one telemetry layer (traces) hurts graph-based RCA, and fixes it by leaning on the other layers. Our argument is the next step: some causes are invisible in all three upper layers, and only kernel traces show them.
- The paper quotes TraceWeaver that eBPF "is insufficient to solve the tracing challenge" (p. 4). That is about building request traces with eBPF, not about kernel-level diagnosis. We should not let a reviewer use that quote against kernel tracing; it is a different use.
- Same benchmark apps as ours (Sock Shop, Train Ticket), so a side-by-side baseline is practical.
- No kernel data, no LLM, no agents in the paper.

## To verify

- Whether the real-world dataset (p. 17) is the public 2020 AIOps challenge dataset; the paper does not name it.
- The BARO rows in Table 4 vs Table 2 (identical numbers): check the ACM DL version or the replication package.
- Which anomaly detector sets t_A in the benchmark experiments, and the window length T. Not stated in the paper; check the RCAEval code.
- Whether the ACM DL version has page or table changes compared with this arXiv v2 copy.

## Terms

- Blind spot: a service or component that should appear in distributed traces but does not, because it was never instrumented.
- Service call graph: a graph of which service calls which, usually built from distributed traces.
- Coarse-grained root cause: the service where the fault is.
- Fine-grained root cause (root cause indicator): the specific metric, log template or trace operation that points at the fault inside that service.
- AC@k: the share of failure cases where the true root cause is in the method's top k answers.
- Avg@k: the mean of AC@1 to AC@k; one number that rewards ranking the cause high.
- Four golden signals: traffic, saturation, latency and errors, the standard SRE monitoring set.
- Drain: a log parser that turns raw log lines into templates by removing variable parts.
- Gaussian Mixture Model (GMM): a clustering method that models data as a mix of several bell-shaped groups and can give soft (probabilistic) membership.
- Bayesian Information Criterion (BIC): a score used to choose the number of clusters by balancing fit against model size.
- Psi-PC: a causal discovery algorithm that finds which variables were directly changed by an intervention (here, the fault).
- Interventional target: in causal discovery, the variable directly changed by an outside action; here, the root cause.
- Median and IQR test: comparing new values to the normal median, scaled by the interquartile range, which is less disturbed by outliers than mean and standard deviation.
- Unsupervised RCA: root cause analysis that needs no labelled past failures to train.
- stress-ng / tc: Linux tools used to inject CPU, memory, disk and socket stress (stress-ng) and network delay or loss (tc).
