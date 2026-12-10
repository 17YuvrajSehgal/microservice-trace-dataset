# MicroCause: localizing the root-cause metric inside one microservice

## Citation

- **APA:** Meng, Y., Zhang, S., Sun, Y., Zhang, R., Hu, Z., Zhang, Y., Jia, C., Wang, Z., & Pei, D. (2020). Localizing failure root causes in a microservice through causality inference. In *2020 IEEE/ACM 28th International Symposium on Quality of Service (IWQoS)*. IEEE. (pages and DOI: to verify)
- **In-text:** (Meng et al., 2020)
- **PDF:** `research-docs/papers/claude-recommendations/Localizing_Failure_Root_Causes_in_a_Microservice_through_Causality_Inference.pdf`
- **Version:** Published IEEE version (IEEE Xplore download, ISBN line 978-1-7281-6887-6/20, p. 1). The PDF pages are numbered 1 to 10. Proceedings page numbers are not printed, so the page numbers in these notes are the PDF's own 1-10.
- **Cite key:** meng2020microcause

```bibtex
@inproceedings{meng2020microcause,
  author    = {Meng, Yuan and Zhang, Shenglin and Sun, Yongqian and Zhang, Ruru and Hu, Zhilong and Zhang, Yiyin and Jia, Chenyang and Wang, Zhaogang and Pei, Dan},
  title     = {Localizing Failure Root Causes in a Microservice through Causality Inference},
  booktitle = {2020 IEEE/ACM 28th International Symposium on Quality of Service (IWQoS)},
  year      = {2020},
  publisher = {IEEE},
  pages     = {},
  doi       = {}
}
```

Name, first author and year confirmed: the method is called **MicroCause**, first author **Yuan Meng** (Tsinghua), year **2020**, venue IWQoS (p. 1). Corresponding author is Shenglin Zhang (p. 1). Alibaba co-authors (p. 1).

## Why it matters for our paper (2-4 lines)

MicroCause is a classic, non-LLM metric-level RCA method and a standard baseline name in later RCA papers (RCAEval etc.). It answers "which metric inside one service is the root cause", using only metrics plus a hand-made priority table. It belongs in our related work (classic causal-graph + random-walk RCA) and is a candidate baseline. Its hand-made "metric priority levels" (p. 7-8) are a small, hidden piece of expert knowledge, which we can contrast with our explicit blueprints.

## At a glance

| Item | Detail |
| --- | --- |
| Type | method |
| Data source | 86 real failure tickets from a large online shopping platform (Alibaba authors), 64 metrics + 4 KPIs per microservice (p. 7) |
| Scope (country, system, domain) | Production e-commerce microservices, more than 400 microservices monitored (p. 7) |
| Period | Sep 2019 to Jan 2020 (p. 7); the intro says "three months" (p. 2), which does not match |
| Sample size (N, unit) | 86 failure tickets (p. 7); each ticket = one microservice, one anomalous KPI, one timestamp (p. 3) |
| Main method | PCTS (PCMCI-style lagged causal graph over metrics) + TCORW (partial-correlation random walk + SPOT anomaly degree + 3-level metric priority + anomaly-time ordering) (p. 5-7) |
| Evaluation (metric, baseline) | AC@1, AC@2, AC@5, Avg@5; baselines: anomaly time order, TON18/MonitorRank random walk, CloudRanger, Microscope (p. 7-8) |
| Main finding (one line, with number) | AC@5 = 98.7% and AC@1 = 46.7% vs best baseline AC@5 69.6% (CloudRanger) and AC@1 34.7% (TON18/MonitorRank) (p. 8, Table III) |

## Section-by-section notes

### Abstract

- Cross-microservice RCA (which service is broken) is well studied. RCA *inside* one microservice (which metric explains the failure) is, they claim, not studied (p. 1).
- MicroCause = PCTS (path condition time series) + TCORW (temporal cause oriented random walk) (p. 1).
- 86 real failure tickets from "a top tier global online shopping service". AC@5 = 98.7%, "greatly higher (by 33.4%) than the best baseline method" (p. 1).
- Note: 33.4 points is 98.7 minus 65.3 (TON18/MonitorRank). But the best baseline on AC@5 in Table III is CloudRanger at 69.6%, so the gap to the best is 29.1 points (p. 8). The abstract number picks a weaker baseline.

### I. Introduction

- Example: a "discount coupon" microservice with upstream callers, downstream calls (inventory, middlewares, database) and a deployment environment (container/VM) (p. 1, Fig. 1).
- Three types of root-cause component: upstream, downstream, deployment environment (p. 1).
- Indicators: KPIs (user-facing, e.g. Web RT) and metrics (upstream QPS, downstream RT, CPU of container) (p. 1).
- Key assumption, in italics: "the root cause of a microservice failure can be denoted by an anomalous metric" (p. 2). So the answer is a metric name, not a mechanism or a fix.
- Usual RCA recipe: build a dependency graph, then random walk on it (p. 2). Two challenges listed (the text says "three major challenges" but lists two, p. 2):
  1. PC-style causal discovery assumes iid samples, so it ignores propagation delay.
  2. Correlation-based random walk assumes "more correlated with the KPI = more likely root cause", which fails here.
- Contributions: PCTS, TCORW, MicroCause, evaluation on 86 tickets (p. 2).

### II. Preliminaries

- A. Microservice architecture: order-placing call graph example (p. 2, Fig. 3).
- B. Problem statement (p. 3):
  - Failure = user-visible loss of function. Anomaly = deviation from normal. An anomaly does not always cause failure (load balancing, self-recovery).
  - KPI anomaly means failure. Metric anomaly is a candidate cause.
  - Fig. 4: a metric dips at 02:34 and 13:34 but the KPI spikes only at 13:34. Only 13:34 is a failure (p. 3).
  - Failure ticket = {microservice ID, KPI, timestamp} (p. 3). So the method is triggered by a known anomalous KPI and time. It does not do detection of the failure itself.
  - Problem: given one ticket, output top-N metrics most likely to be the root cause (p. 3).
- C. PC algorithm: 4 steps (full graph, conditional independence tests at level alpha, v-structures, orient the rest) (p. 3). They call PC "path condition" in the intro (p. 4). PC is actually named after Peter Spirtes and Clark Glymour, which the paper itself says on p. 3. Small naming error.
- D. Random walk baseline (from MonitorRank/TON18/CloudRanger): forward step weight = correlation with the abnormal node; backward step weighted by rho; self step if neighbours are less correlated; normalise rows; most-visited node = root cause (p. 4).

### III. Challenges and design overview

- Challenge 1, Fig. 5: Web QPS anomaly at 17:16 causes Web RT anomaly at 17:17 and Middleware consumer QPS at 17:18. PC on per-timestamp samples only sees same-time links, so misses this (p. 4).
- Challenge 2, Fig. 6: Web RT (spike) correlates with Middleware1 consumer RT (also a spike) but not with the true root cause Web QPS (a level shift). So correlation favours metrics of the same shape, not the cause (p. 4).
- Design (p. 5, Fig. 7): when a KPI anomaly fires, take the last **4 hours** of the microservice's indicators ("based on the empirical failure propagation time"). Run causal graph learning and anomaly detection in parallel, then TCORW gives top-N.
- Fig. 7 example output: Web QPS rank 1 (anomaly 17:17, degree 10.62, Level 1, 270 visits), JVM YGC Time rank 2 (17:17, 18.35, Level 2, 75 visits), Middleware1 RT rank 3 (17:18, 2.40, Level 3, 180 visits) (p. 5). The text says Middleware1 RT got 182 visits (p. 6); the figure says 180. Tiny mismatch.

### IV. Methodology

**A. Failure causal graph learning (PCTS)** (p. 5)
- They cannot get a call graph from system tools, because nodes here are metrics, not APIs or VMs.
- Built on "improved PC" of Runge et al. 2019 [10]. This is PCMCI (the paper does not use that name). Each time point of each series is a node. Max lag tau_max. Candidate parents of I^i_t are all indicators at lags 1..tau_max (plus same-time ones if instantaneous causality is assumed). Conditional independence tests at alpha_IPC remove parents.
- Then collapse: if any lagged edge I^j_{t-tau} to I^i_t exists, add edge j to i in the metric-level graph G_FCG (p. 5).
- Not stated: the value of tau_max, alpha_IPC, which CI test (partial correlation? the text does not say), the sampling interval of the metrics, or whether the graph can have cycles after collapsing.

**B. Anomaly detection** (p. 6)
- SPOT (extreme value theory threshold) on each metric. Table I fixes the direction: QPS and memory metrics get both high and low thresholds; success rates get only a low threshold; all others only high (p. 6).
- Anomaly degree eta_max = max over anomalous points of |value - threshold| / threshold (Eq. 2, p. 6). This is a relative exceedance.
- Assumption: the root-cause metric becomes anomalous some time before the failure (p. 6).

**C. TCORW** (p. 6-7)
- Step 1, cause-oriented random walk: same walk as Section II-D, but edge weights use **partial correlation** with the anomalous KPI v_ak, conditioning on the parents of v_ak (minus the candidate) and the parents of the candidate (Eq. 3-5). Reason: remove confounders. Pearson correlation inside. Walk N_rw steps from v_ak and count visits. Example: 1000 steps, Web QPS 270 visits, Middleware1 RT 182, JVM YGC 75 (p. 6).
- Step 2, score gamma_i = lambda * normalised visits + (1 - lambda) * normalised anomaly degree (Eq. 7, p. 7).
- Step 3, rank with Algorithm 1 (p. 7): split metrics into 3 priority levels (Table II). In each level, rank by gamma and keep the **top 2**. Then sort these up to 6 metrics by anomaly start time (earliest first).
- The priority levels are domain knowledge: upstream QPS = Level 1; JVM, system and downstream QPS = Level 2; downstream RT and success rate = Level 3 (p. 8, Table II). "Normally the high level metrics (e.g. Level 1) impact the low level metrics" (p. 7).
- Odd detail: the text says high-level metrics have higher priority, but Algorithm 1's final order is by anomaly time only, not by level. Level only decides who gets into the list of 6. For ticket X, Web QPS and JVM YGC both start at 17:17; the paper says Web QPS wins "because QPS of Web is at Level 1" (p. 7), but Algorithm 1 as written has no tie-break rule.
- Step 4 is announced ("four steps", p. 6) but only three steps are described.

### V. Experiment

**A. Setup** (p. 7)
- Hundreds of microservices; more than 400 monitored; 86 tickets, Sep 2019 to Jan 2020; each checked by a professional operator to get the root cause.
- Each microservice has 64 metrics and 4 KPIs (Web RT, Middleware1 Provider RT, Middleware2 Receive RT, Middleware3 Receive RT). Table II lists the metrics.
- Metrics: AC@k (Eq. 8) = share of the true root-cause set found in the top k, divided by min(k, |root-cause set|), averaged over cases. Avg@k = mean of AC@1..AC@k (Eq. 9) (p. 7).
- Baselines (p. 7-8): (1) Anomaly Time Order: rank metrics by anomaly start time. (2) TON18 + MonitorRank (one row): their random walk (RW-1), but with the PCTS graph since no call graph exists. (3) CloudRanger: PC graph + second-order random walk (RW-2). (4) Microscope: PC graph + Pearson correlation ranking of anomalous parents.

**B. Overall performance** (p. 8, Table III)
- MicroCause 46.7 / 62.7 / 98.7 / 69.7 (AC@1 / AC@2 / AC@5 / Avg@5).
- Text: +12.0 points AC@1 and +14.7 AC@2 over TON18/MonitorRank; "at least 29.1%" on AC@5; Avg@5 "more than 40% relative improvement" over second place (69.7 vs 48.2 is 1.45x) (p. 8).

**C. Causal graph learning** (p. 8, Table IV)
- Replace PCTS by plain PC (alpha = 0.05), keep TCORW: 44.9 / 59.0 / 93.6 / 67.4.
- The text says "AC@1 and AC@3" but the table has AC@2 (p. 8). Typo.
- Case study Fig. 8: PC graph splits in two, Web RT has no path to Web QPS, so the walker cannot reach the true cause (p. 8).

**D. TCORW** (p. 9, Table V)
- With PCTS fixed: RW-1 34.7 / 48.0 / 65.3 / 48.2; RW-2 29.3 / 46.7 / 62.7 / 46.3.
- The text closes with "the performance will be reduced remarkably if we use PC to replace PCTS (e.g., more than 30% performance drop in AC@5), which proves the effectiveness of the proposed TCORW" (p. 9). This sentence mixes up the two ablations. The 30-point drop is from replacing TCORW by RW-1 (98.7 to 65.3), not from replacing PCTS by PC (that drop was 5.1 points, Table IV).

**E. Parameters** (p. 9, Fig. 9)
- lambda from 0 to 1: best at 0.1. From 0.1 to 0.7 the numbers barely move; AC@5 stays above 90%. Robust for lambda below 0.8 (p. 9).
- rho from 0 to 1: no effect when rho > 0 (p. 9).
- These were tuned and reported on the same 86 tickets. No held-out set.

### VI. Related work (p. 9-10)

- All prior work localizes across microservices, where call relationships exist. Inside one microservice there is no call graph between metrics (p. 9).
- Table VI: TON18 (OpenStack APIs + random walk), MonitorRank (Hadoop tools + random walk), CloudRanger (PC + second-order random walk), Microscope (PC + Pearson correlation), MicroCause (PCTS + TCORW). MicroCause is labelled "Inter-microservice" in the table, which should read "intra" (p. 9).
- Relationship learning: system-tool based (MonitorRank, TON18 with PreciseTracer) vs data-analysis based (Bayesian network [23], ARX invariants [24], PC [9]) (p. 9).
- Root-cause inference: random walk and second-order random walk "neither fully utilize the temporal information ... nor leverage the priority information of metrics" (p. 10).

### VII. Conclusion (p. 10)

- First work on RCA inside a microservice; PCTS might help other time-series RCA problems. No limitations section, no threats-to-validity section, no future-work list.

### VIII. Acknowledgement and references (p. 10)

- Funding from Chinese national programs. 24 references. Nothing else of note.

## Tables and figures explained

All figures and tables were viewed as page images (pages 1-5, 8, 9) or read as extracted text where they are pure text (Table I, Algorithm 1 on p. 6-7).

- **Fig. 2 (p. 2)** PCTS graph for ticket X: Web QPS points to almost everything (Mem, Load, CPU, GC-T, MC1-QPS, Thread, W-RT). It is a nice picture, but it is one hand-picked case.
- **Fig. 4 (p. 3)** Shows that a metric anomaly without a KPI anomaly is not a failure. Conceptual only.
- **Fig. 6 (p. 4)** Web RT and Middleware1 consumer RT both spike near 22:45; Web QPS shows repeated level shifts earlier and around 22:45. This is the visual argument that shape similarity drives correlation. It also shows Web QPS was anomalous several times before 22:45 without failures, which hints that "first anomalous" is noisy.
- **Fig. 7 (p. 5)** Pipeline with ticket X numbers (see Section III above).
- **Table III (p. 8)** Main result. What the numbers mean:
  - AC@1 46.7% means the top answer is right in fewer than half the tickets. So as a "single answer" tool it is weak; its value is in a short list.
  - AC@5 98.7% looks near perfect, but Algorithm 1 returns at most 6 metrics (top 2 of each of 3 levels). So AC@5 means "the true cause is in 5 of 6 shortlisted metrics". The real filter is the priority table plus anomaly ranking.
  - Anomaly Time Order alone gets AC@5 43.0%, so "earliest anomalous metric" is a weak rule on this data.
  - Microscope is worst (29.3% AC@5), probably because it is built for service-level, not metric-level, RCA.
- **Table IV (p. 8)** PCTS vs PC: 46.7 vs 44.9 AC@1, 98.7 vs 93.6 AC@5. With 86 tickets, a 1.8-point AC@1 gap is about 1-2 tickets. So the causal-graph novelty adds very little; no significance test.
- **Table V (p. 9)** TCORW vs older walks, all on PCTS: the gap is large (98.7 vs 65.3 AC@5). The "TON18/MonitorRank" row in Table III is exactly the "w/RW-1" row in Table V, so that baseline is really "our graph + their walk".
- **Fig. 9 (p. 9), read from the image:** in panel (a), at lambda = 0 (no random walk at all: only anomaly degree + priority + time) AC@5 is about 0.97 and Avg@5 about 0.70. At lambda = 1 (only random-walk visits) AC@5 drops to about 0.85. So the random walk, and with it the causal graph, adds at most a couple of points over a graph-free ranking of SPOT anomaly degree inside the priority levels. The authors do not discuss this. Panel (b): flat lines across rho from 0 to 1 (about 0.98 AC@5, 0.70 Avg@5, 0.62 AC@2, 0.46 AC@1). The y-axis runs to 1.2/1.3, which is above the possible maximum of 1.
- **Table VI (p. 9)** Related-work summary (see above).

## Key findings to cite (with page numbers)

- MicroCause AC@1 46.7%, AC@2 62.7%, AC@5 98.7%, Avg@5 69.7% on 86 production tickets (p. 8, Table III).
- Best baselines: TON18/MonitorRank walk AC@1 34.7%; CloudRanger AC@5 69.6%; anomaly time order AC@5 43.0% (p. 8, Table III).
- Lagged causal discovery (PCTS) over plain PC: AC@5 98.7% vs 93.6% (p. 8, Table IV).
- Input window is 4 hours before the failure (p. 5); 64 metrics and 4 KPIs per microservice (p. 7).
- Domain priority levels (upstream = 1, self + downstream QPS = 2, downstream RT/success = 3) are part of the ranking (p. 7-8, Table II, Algorithm 1).

## Quotable sentences

> "Consequently, the root cause of a microservice failure can be denoted by an anomalous metric." (p. 2)

> "Here we classify the metrics into three levels ... Normally the high level metrics (e.g. Level 1) impact the low level metrics (e.g. Level 2). Therefore, the high level metrics have a higher priority to be considered as the root cause." (p. 7)

> "Current random walk algorithm, which is based on the assumption that, an abnormal metric more correlated with an anomalous KPI is more likely to be the root cause, is not always true in our scenario." (p. 2)

## Methodology weaknesses and things glossed over

- **Shortlist of 6 makes AC@5 easy.** Algorithm 1 keeps top 2 per level, 3 levels (p. 7). AC@5 = 98.7% is "found in 5 of 6". The fair headline is AC@1 = 46.7%.
- **The priority table may do most of the work.** Fig. 9(a) shows lambda = 0 (no random walk) still gives about 0.97 AC@5. No ablation removes the priority levels or the time ordering. The claimed novelties (PCTS, partial-correlation walk) are not shown to be the source of the gain.
- **Baselines did not get the priority table.** The big gap in Table V (98.7 vs 65.3) compares full TCORW (with expert priority + anomaly degree + time) against plain walks. That mixes "better walk" with "extra domain knowledge".
- **Hyper-parameters tuned on the test set.** lambda = 0.1 picked as "best" on the same 86 tickets (p. 9). No train/test split, no cross-validation, no repeats.
- **Missing settings.** tau_max, alpha_IPC, the CI test, sample interval, N_rw (only the 1000-step example), SPOT parameters: not given. Hard to reproduce. No code or data release mentioned.
- **Denominators look inconsistent (my inference, to verify).** 46.7/62.7/98.7% match 35/47/74 out of 75, not out of 86. CloudRanger's 19.0/32.9/69.6% fit 15/26/55 out of 79; Microscope's fit about 79 to 82 cases. If true, different methods were scored on different subsets of tickets (e.g. some runs failed). The paper does not say. Multi-root-cause tickets could also explain fractions, but the paper never says how many tickets have more than one root cause.
- **Ground truth** is operator judgement on each ticket (p. 7). No inter-rater check, no detail on how the root-cause metric was chosen. Labels may favour "upstream QPS" type answers that the priority table also favours.
- **Ticket selection** not described: how 86 were chosen from 400+ services over 5 months, and the mix of root-cause types (QPS surge vs GC vs CPU) is not reported. If most tickets are traffic surges, Level 1 priority wins by default.
- **Abstract overclaims** the gap (33.4 points vs the best AC@5 baseline is 29.1) (p. 1 vs p. 8).
- **Text errors**: "three challenges" but two listed (p. 2), "four steps" but three (p. 6), AC@3 vs AC@2 (p. 8), PC-vs-TCORW sentence mixed up (p. 9), "Inter" for "intra" (p. 9), "three months" vs Sep-Jan (p. 2 vs p. 7), visits 180 vs 182 (p. 5 vs p. 6).
- **No cost or runtime numbers.** PCMCI over 68 series and a 4-hour window can be slow; not reported.
- **The output is a metric name.** It does not say why (mechanism) or what to do (repair). "Web QPS" as the answer is close to "traffic went up", which is an explanation for operators only with extra context.

## Open questions the paper leaves

- How much of the result comes from the 3-level priority table vs the causal graph? Our work can speak to this: our blueprints make the expert knowledge explicit, and our agent-with-no-blueprint vs with-blueprint runs measure its effect directly.
- Does it hold on injected faults with known ground truth (not operator-labelled tickets)? Our 1079 labelled runs could test it.
- Does it hold for faults that do not show up in standard metrics (lock contention, scheduling delay, futex waits)? Our kernel-trace problems are exactly this; metric-only RCA should fail there. We could show this.
- How sensitive is it to the 4-hour window and to the metric sampling rate? Our runs are short (minutes), so we would test the short-window case.
- Can the priority table transfer to another system (Sock Shop, Train Ticket, bare-metal line cards)? Not answered.

## How we can use it

- **Related-work sentence (draft):** "Classic RCA methods such as MicroCause (Meng et al., 2020) learn a lagged causal graph over a service's metrics and rank candidate root-cause metrics with a random walk, a hand-set metric priority, and anomaly timing; they output a metric name and rely only on monitoring metrics, while our blueprints encode the diagnosis procedure explicitly and work on kernel traces."
- **Method to borrow:**
  - The idea of ranking candidates by anomaly onset time and anomaly degree (SPOT) is a cheap, strong baseline component. "Anomaly Time Order" (p. 7) is a trivial baseline we could also report.
  - AC@k and Avg@k definitions (Eq. 8-9, p. 7) are the standard metrics in this line of work. If we report a ranked output anywhere (e.g. the selector's top-k blueprints), use them so reviewers can compare.
- **Could it run on our data as a baseline? Partly, yes, with work.**
  - Inputs needed: per-service metric time series + one anomalous KPI + failure time. We have Prometheus/cAdvisor metrics and latency for Sock Shop and Train Ticket runs, and fault start times in ground truth. So the metric-only version can run on our containerized runs.
  - The Table II priority levels are Alibaba-specific (JVM, middleware). We would need to write our own levels (upstream load, container resources, downstream latency). That is itself hand-written expert knowledge, which is a fair point to make in the paper.
  - Kernel traces: we could bin kernel events into time series (sched_switch counts, runqueue wait, syscall latency, futex waits, page faults per container) and feed them as extra "metrics". That gives a metric-level classic baseline on our modality.
  - Mismatch: MicroCause outputs a metric name; we score problem type / root cause. We would need a mapping from metric to problem (e.g. CPU throttling metric to svc_cpu_cap). This mapping must be fixed before scoring, or a reviewer will call it leakage.
  - Window: it uses 4 hours of history (p. 5). Our runs are minutes long, so PCMCI will have far fewer samples. Expect a weaker graph; report the window used.
  - Implementations: PCMCI exists in the `tigramite` package; SPOT has open implementations. I believe RCAEval and PyRCA include a MicroCause-style baseline, but I have not checked this (to verify).
  - Bare-metal / line-card case: no microservice KPI, so not directly applicable.
- **Compare with our results:** Their AC@1 of 46.7% on real tickets is a useful reference point for "how good a classic top-1 answer is". Our metric is different (blueprint verdict / root-cause match), so do not put the numbers in one table without saying so.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not a classic causal-RCA baseline?" Running MicroCause (metrics only, and metrics + binned kernel events) answers that. A reviewer may also say "your blueprints are just hand-written rules". MicroCause shows that classic methods also depend on hand-written knowledge (Table II priority, Table I detection direction), only hidden. Plan IDs: to fill in from PLAN.md (not read here).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: yes. Metric-only RCA inside a service, with JVM, system and middleware metrics (p. 8, Table II). No logs, no app traces, no kernel traces.
- Kernel tracing: no direct use. The "System" metrics (CPU, load, memory, swap, disk, net retransmit) are coarse kernel-derived counters; kernel traces would give finer cause signals behind them (e.g. why load rose).
- Agentic RCA: no LLM. But the method is a fixed pipeline with embedded expert rules (priority levels, detection direction). This is the classic counterpart to our blueprint-guided agent.
- Expert knowledge encoding: the 3-level metric priority (p. 7-8) and the per-metric SPOT direction (p. 6) are small, implicit rules. Our blueprints make this kind of knowledge explicit, per problem type, with a decision rule and evidence.

## To verify

- Proceedings page range and DOI (not printed in the PDF).
- Whether the per-method denominators really differ (75 / 78 / 79 / 82 cases fit the percentages better than 86). Could be multi-root-cause tickets instead. Not stated in the paper.
- Whether RCAEval / PyRCA ship a MicroCause implementation we could reuse.
- Whether a public code release exists (none mentioned in the paper).

## Terms

- KPI (key performance indicator): a user-facing measure, such as response time, whose anomaly means the service has failed.
- Metric (in this paper): any other monitored indicator, such as CPU use, JVM GC time or downstream QPS, that can be a root cause.
- Failure ticket: a record of one failure, given as {microservice, anomalous KPI, timestamp}.
- QPS: queries per second, a measure of request load.
- PC algorithm: a classic method that learns a causal graph from data by removing edges between variables that are conditionally independent.
- iid: "independent and identically distributed", the assumption that samples do not depend on each other, which is false for time series.
- PCMCI / "improved PC" (Runge et al. 2019): a PC-style causal discovery method for time series that tests lagged links between past and present values.
- PCTS: the paper's name for using lagged causal discovery and then collapsing time-point nodes into one node per metric.
- Propagation delay: the time between a cause metric going wrong and the effect showing up in another metric.
- Random walk (for RCA): a walker moves over a dependency graph with weighted steps; the node visited most often is taken as the root cause.
- Partial correlation: the correlation between two variables after removing the effect of other given variables.
- Confounder: a third variable that affects both of two variables and makes them look related.
- SPOT: an anomaly detector that sets thresholds from extreme value theory over past data.
- Extreme value theory: statistics about the rare, largest (or smallest) values of a distribution.
- AC@k: the share of cases where the true root cause appears in the method's top k answers.
- Avg@k: the average of AC@1 to AC@k, a single number for overall ranking quality.
- Second-order random walk: a random walk whose step probabilities depend on the previous edge, not just the current node (used by CloudRanger).
- Young / full garbage collection (YGC / FGC): JVM memory clean-up of short-lived objects only (young) or of the whole heap (full, usually slower).
