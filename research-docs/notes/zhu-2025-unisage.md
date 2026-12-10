# UniSage: post-analysis-aware sampling of traces and logs

## Citation

- **APA:** Zhu, Z., Jiang, Z., Yang, T., & He, P. (2025). UniSage: A unified and post-analysis-aware sampling framework for microservice system. *arXiv preprint* arXiv:2509.26336 (v2, 4 Feb 2026).
- **In-text:** (Zhu et al., 2025)
- **PDF:** `research-docs/papers/claude-recommendations/2025_UniSage-A-Unified-and-Post-Analysis-Aware-Sampling-for-Microservices.pdf`
- **Version:** Preprint. arXiv:2509.26336v2 [cs.SE], 4 Feb 2026 (p. 1). It is set in the ACM journal template, but the venue fields are placeholders ("1, 1 (February 2026)", DOI "10.1145/nnnnnnn.nnnnnnn", p. 1). So no published venue yet. Page numbers may differ from any final version. The ACM reference line on p. 1 says 2026; arXiv v1 is from Sept 2025 (id 2509), so we use 2025 to match the file name.
- **Cite key:** zhu2025unisage

```bibtex
@misc{zhu2025unisage,
  author  = {Zhu, Zhouruixing and Jiang, Zhihan and Yang, Tianyi and He, Pinjia},
  title   = {UniSage: A Unified and Post-Analysis-Aware Sampling Framework for Microservice System},
  year    = {2025},
  eprint  = {2509.26336},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {v2, 4 Feb 2026}
}
```

## Why it matters for our paper (2–4 lines)

It argues that you should analyse the full data stream first (cheap anomaly detection, then RCA) and only then decide what to keep. This is the same question we face with always-on kernel tracing: what part of a huge LTTng trace does RCA actually need? Useful for the discussion (deployment cost, data volume) and related work on "what data RCA needs". It uses metrics, logs and app traces only; no kernel data and no LLM.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (sampling framework) with empirical evaluation |
| Data source | Public multi-modal RCA datasets: Train Ticket and Online Boutique (from the Nezha dataset [20]), AIOps Challenge 2021 (AIOps21) (p. 11-12) |
| Scope (country, system, domain) | Microservice observability; traces + logs sampled, metrics used only for analysis |
| Period | Not stated for data collection |
| Sample size (N, unit) | 33 + 56 + 159 = 248 fault cases; 7,049 / 297,936 / 168,432 traces; 0.202M / 3.908M / 5.3M logs (Table 2, p. 12). Only 7 fault types in total (p. 18) |
| Main method | k-sigma (logs, traces) and PCA reconstruction error (metrics) anomaly detection; statistical feature profiling + service scoring for RCA; then dual-pillar sampling: edge-case sampler (topology + latency/template rarity) and analysis-guided sampler (RCA service scores + trace-log propagation), multiplied together (p. 7-11) |
| Evaluation (metric, baseline) | Coverage of labelled traces/logs vs Uniform, Sieve, Sifter, TraStrainer; RCA AC@1/AC@3/MRR with MicroRank, TraceRCA, TraceAnomaly as downstream RCA; ablations; runtime (p. 12-17) |
| Main finding (one line, with number) | At 2.5% sampling, 71% trace coverage and 96.25% log coverage vs 42.9% and 1.95% for the best baselines (p. 1) |

## Section-by-section notes

### Abstract
- Problem: current samplers decide what to keep before anyone knows if it matters ("sample-before-analysis"), so diagnostic context gets lost (p. 1).
- UniSage scans the full stream with light anomaly detection and RCA, then samples. Two pillars: analysis-guided sampler (keep data near detected anomalies) and edge-case sampler (keep rare behaviour) (p. 1).
- Headline: at 2.5% rate, 71% of critical traces and 96.25% of relevant logs kept, vs 42.9% and 1.95% for the best existing methods (p. 1). A 20-minute multi-modal block takes about 10 s to process (p. 1).
- Check of the headline (my arithmetic from Tables 3 and 5): 71% is the mean over the three datasets at 2.5% (0.417, 0.713, 1.0). 96.25% is the mean of TT 0.982 and Boutique 0.943 log coverage. The 1.95% log baseline is Uniform (0.002 and 0.037), because no other log sampler is compared. So the log comparison is against random sampling only.

### 1. Introduction
- Motivation: data volume. Alibaba generates about 20 PB of traces a day (p. 2). Most data is normal and repetitive; rare edge cases and failures matter most (p. 2).
- Metrics are low-dimensional and aggregated, so "typically do not require sampling" (p. 2). Logs are costly but log sampling "has not yet been systematically explored" (p. 2).
- Head sampling (Jaeger, Zipkin) uses low random rates such as 0.1% and misses problem traces; tail sampling decides at trace end (p. 2).
- Three challenges for analysing before sampling: efficiency, accuracy, coverage (p. 3). Answer: RCA only runs when anomaly is detected and uses statistics, not trained models (p. 3).
- Claims RCA AC@1 improves by 42.45% over the best baseline on average (p. 3). I could not reproduce this from Table 4 (0.424 vs 0.302 is +40.4%; vs the mean of the three TraStrainer rows, 0.276, it is +53.6%). To verify how it was computed.

### 2. Background and Motivation
- 2.1 Observability: three pillars; traces as span DAGs; logs often carry traceID (p. 4).
- 2.2 Motivation 1: siloed sampling. A trace showing a latency spike may be kept while the WARN/INFO log that explains it (e.g., pool exhausted, frequent GC) is dropped (p. 5, Fig. 3 p. 4). Motivation 2: invert the order to break the storage vs diagnosis trade-off (p. 5).
- 2.3 Problem formulation: data split into a construction phase X_C (historical normal data) and an observation phase X_O (streaming). Output: anomaly flag y, ranked services R, sampling probabilities P for traces and logs (p. 5). When y = 0 only the edge-case sampler acts (p. 5).

### 3. Methodology
- 3.1 Overview (Fig. 4, p. 6): data fusion and correlation, multi-modal anomaly analysis, dual-pillar sampling.
- 3.2.1 Pre-processing (p. 6-7): traces encoded two ways. Duration encoder: span records (traceID, spanID, name, service, start, duration). Topology encoder: unique root-to-leaf call paths per trace. Logs parsed with Drain into templates with level. Metrics aggregated per service into 1-minute vectors.
- 3.2.2 Cross-modal correlation (p. 7): assumes logs carry traceID (OpenTelemetry). If not available, cross-modal propagation is turned off and the rest still runs.
- 3.3.1 Anomaly detection, per modality (p. 7-8):
  - Logs: weighted ERROR/WARN rate per service, w = 0.8 toward errors; flag if above mean + k·σ (p. 7).
  - Traces: k-sigma on span duration per service (p. 7).
  - Metrics: PCA reconstruction error above a threshold ρ (p. 8).
  - The value of k and ρ are not given anywhere I could find.
  - They justify simple methods with a claim that "simple statistical methods often outperform more complex models" [36], a preprint from the same group (p. 7).
- 3.3.2 RCA (p. 8-9): Feature profiler turns each modality into deviation tuples (Table 1, p. 8): metric (distribution overlap + mean shift, weight 0.8), trace (max relative span latency increase), log (relative increase of ERROR template frequency). Service score φ_s sums, per modality, the share of features on that service times a rank-discounted sum of deviations (p. 9). Output: ranked service list.
- 3.4.1 Edge-case sampler, always on (p. 9-10):
  - Topological bias: 1 minus best Jaccard similarity of the trace's call path to normal reference paths (p. 10).
  - Behavioural bias: max span z-score in the trace; for logs, −log of template probability in the normal phase (unseen templates maximally rare) (p. 10).
  - Both squashed into [0,1) with a scaled sigmoid (Eq. 1, p. 10).
- 3.4.2 Analysis-guided sampler, only when anomaly found (p. 10-11): trace probability from the max φ_s of services on its path; log probability from its service's φ_s. Then trace-to-log and log-to-trace propagation (Eq. 2-3, p. 11) with weights w_t, w_l in (0,1]; their values are not reported.
- 3.4.3 Composite: p = p_e if normal; p = p_e · p_a if anomalous (p. 11). The paper does not explain how this probability is turned into a fixed budget (e.g., 2.5%). Fig. 5 shows a "sampling rate" input to the composite sampler (p. 9), but the mechanism is not written down.

### 4. Experimental Evaluation
- RQs (p. 11): RQ1 retention, RQ2 paradigm vs sample-first, RQ3 ablation, RQ4 efficiency.
- 4.1 Datasets (p. 11-12, Table 2): Train Ticket (41 services), Online Boutique (11 services), AIOps21 (14 services, bank system). Labels: edge-case traces from Steam's criteria; anomaly traces from fault injection metadata (location, type, time). Each class about 2.5% of traces, so 5.0% trace label rate (2.5% for AIOps21). Logs: new or disappearing templates = edge cases; logs inside injection windows = fault-related; 1.0% label rate (p. 12). AIOps21 logs excluded because they are all INFO HTTP lines (p. 12).
- 4.2 Metrics (p. 12): Coverage = labelled items kept / all labelled items. RCA: AC@1, AC@3, MRR.
- 4.3 Baselines (p. 12-13): Uniform, Sieve (RRCF, structural outliers), Sifter (re-implemented, no public code, p. 18), TraStrainer (metric-aware). Logs only vs Uniform. RCA proxies: TraceAnomaly, TraceRCA, MicroRank. Variants: w/o A (this is "sample-before-analysis"), w/o E, w/o M, w/o L (p. 13).
- 4.4 RQ1 (p. 13-15): see tables below. Explanation offered: structure-based samplers (Sieve, Sifter) miss failures that are not structural outliers, especially on AIOps21; TraStrainer only sees metric anomalies (p. 14).
- 4.5 RQ2 (p. 15-16): UniSage reaches mean AC@1 0.424 vs 0.302 for TraStrainer + MicroRank (Table 4). UniSage w/o A (sample-first) still beats TraStrainer, e.g., 0.345 vs 0.302 AC@1 with MicroRank (p. 16).
- 4.6 RQ3 (p. 16): removing A or E leaves RCA unchanged "as sampling occurs post-RCA" but drops coverage. Removing metrics cuts AC@1 by 41% on TrainTicket and 13% on Boutique; removing logs cuts it by 34% on TrainTicket (p. 16).
- 4.7 RQ4 (p. 17): UniSage time includes RCA; baselines include only sampling plus uniform log sampling. Boutique 13.2 s vs Sieve 60.1 s and TraStrainer 20.7 s; AIOps21 10.1 s, about 4.4x and 2.5x faster than Sieve and TraStrainer. Breakdown: RCA 49%, trace sampling 47%, log sampling 4% (Fig. 8, p. 17).

### 5. Related Works
- Tracing foundations (X-Trace, Dapper, Canopy, Jaeger, Zipkin), head vs tail sampling (p. 17-18).
- Anomaly-aware sampling: TraStrainer (metric-guided, traces only) and Hindsight (retroactive sampling of edge cases, request-level traces only) (p. 18). UniSage claims to be the first to unify traces and logs with multi-modal signals and explicit statistical reasons for each decision (p. 18).

### 6. Discussion
- 6.1 Limitations (p. 18): tail sampling costs more than head sampling; hybrid head+tail left for future work. Simple detectors (k-sigma, PCA) chosen on purpose; stronger detectors are future work.
- 6.2 Threats (p. 18): Sifter re-implemented; only 7 fault types; AIOps21 has only 14 services; they claim runtime "scales linearly" with size, but no scaling experiment is shown beyond three datasets.

### 7. Conclusion
- Repeats the 2.5% result (71% traces, 96.25% logs) and 10 s per 20-minute block (p. 18-19).

### References
- Read pp. 19-21. Notable for us: Hindsight [57] (retroactive tracing), Mint [11] (all-request tracing by commonality/variability), TracePicker [19], Steam [3], LogReducer [16] (kernel-side log hotspot reduction, ICSE 2023), Fang et al. [36] (RCA benchmarks oversimplified).

## Tables and figures explained

- **Fig. 1 (p. 2), Fig. 2-3 (p. 3-4), Fig. 4 (p. 6):** concept figures. Fig. 1 is a Train Ticket trace of 69,032 ms where ts-food-service took 68,912 ms and logged an ERROR with the same traceID. Fig. 2 contrasts sample-then-analyse with analyse-then-sample.
- **Fig. 5 (p. 9, viewed as image):** the dual-pillar design. Left: four topology cases (normal DAG, extra span, missing span, changed path) and latency/log-frequency tables. Right: example service ranking, ts-food-service φ = 2.55 (log 0.95, trace 0.85, metric 0.75) vs next service 0.86. Illustrative example, not a result.
- **Table 1 (p. 8):** examples of deviation tuples, e.g., consign pod CPU 0.015 → 0.241 (deviation 381.3). This is the "explanation" output; it is a ranked list of numeric deviations, readable by an SRE.
- **Table 2 (p. 12):** dataset sizes. Note TrainTicket has only 7,049 traces over 33 cases, about 214 traces per case. A 1% budget there is about 2 traces per case. So coverage steps on TT are coarse.
- **Fig. 6 (p. 13, viewed as image):** trace coverage vs sampling rate (1-10%). UniSage is the top line on all three. TT: 0.839 at 5%, 0.975 at 10%; TraStrainer 0.615 at 10% (p. 13). Boutique at 1%: UniSage 0.372 vs TraStrainer 0.088 vs Sieve 0.052. AIOps21: UniSage 0.897 at 1% and 1.0 at 2.5%; TraStrainer 0.740 at 1% (p. 13). In the plot, Sieve, Sifter and Uniform stay under about 25% on all datasets even at 10%. Meaning: at budgets equal to the label rate, UniSage fills most of its budget with labelled items; the others mostly do not. The UniSage w/o A and w/o E curves sit between UniSage and TraStrainer, so each pillar alone is already better than the best baseline.
- **Table 3 (p. 14, viewed):** log coverage. At 1% budget: Uniform 0.002 (TT) / 0.021 (Boutique) vs UniSage 0.945 / 0.807. At 0.1%: UniSage 0.373 / 0.626. Since logs have only a 1% label rate, a 0.1% budget can at most hold 10% of labelled logs if everything kept were labelled. A 0.373 coverage at 0.1% budget is therefore above that ceiling, which is only possible if the "0.1%" budget is not a hard cap or the label count differs from 1%. I'm not sure which; flag it. Also w/o A on Boutique reaches 1.0 at 10% while w/o E is 0.920, so the edge-case pillar alone catches all labelled logs given enough budget. That is expected, because edge-case log labels (new/vanishing templates) are almost the same rule as the edge-case sampler (template rarity).
- **Fig. 7 (p. 14, viewed):** what fills the budget at budget = label rate. AIOps21 traces: UniSage 47.8% edge + 52.2% anomaly + 0% other; TraStrainer 47.2% / 43.8% / 9.0%; Uniform 96.5% other. TT traces: UniSage keeps 16.1% "Others"; Boutique 15.7%. Logs at 1%: UniSage TT 78.5% anomaly + 16.0% edge; Uniform 99.8% other (TT), 97.9% (Boutique). Meaning: precision of the kept set is high, so storage is mostly spent on labelled items.
- **Table 4 (p. 15):** mean RCA over three datasets. Uniform 0.051-0.075 AC@1; Sifter 0.066-0.110; Sieve 0.134-0.154; TraStrainer 0.260-0.302; UniSage w/o A 0.298-0.345; UniSage 0.424 AC@1, 0.622 AC@3, 0.561 MRR. Important: the UniSage row has no downstream RCA method listed. It equals the mean of UniSage's own RCA on full data from Table 5 ((0.545 + 0.411 + 0.315)/3 = 0.424). So this row is not "RCA on sampled data"; it is UniSage's multi-modal RCA run before sampling. The baselines are trace-only RCA run after sampling. The comparison mixes two things: having metrics+logs and having full data. The sampling rate used for Table 4 is not stated.
- **Table 5 (p. 16, viewed):** ablation. RCA columns are identical for UniSage, w/o A and w/o E (e.g., TT 0.545/0.606/0.620), confirming RCA is computed before sampling. w/o M on TT: AC@1 0.545 → 0.321 but AC@3 rises 0.606 → 0.696. w/o L on TT: AC@1 0.357 but AC@3 0.714 (marked ↑). On AIOps21 w/o L changes nothing (no usable logs). The column headers are mislabelled: the trace columns read "0.1%, 1.0%, 2.5%" and the log columns "1.0%, 2.5%, 5.0%", but the numbers match Fig. 6 at 1%, 2.5%, 5% for traces and Table 3 at 0.1%, 1%, 2.5% for logs. The text on p. 16 then calls 0.417 the "1.0%" trace value, which by Fig. 6 is 2.5%. Small editing errors, but they make the ablation hard to read. With 33 TT cases, AC@1 0.545 vs 0.321 is about 18 vs 11 correct cases.
- **Fig. 8 (p. 17, viewed):** runtime per case. Uniform 0.3-0.5 s; Sifter 8.0 / 0.6 / 7.6 s; Sieve 60.1 / 1.7 / 44.1 s; TraStrainer 20.7 / 0.8 / 25.6 s; UniSage 13.2 / 4.3 / 10.1 s (Boutique / TT / AIOps21). On small TT, UniSage is the slowest except none (4.3 s vs TraStrainer 0.8 s). Donut: RCA 49%, trace sampling 47%, log sampling 4%. Hardware is not reported.

## Key findings to cite (with page numbers)

- At 2.5% sampling, UniSage keeps 71% of labelled traces and 96.25% of labelled logs vs 42.9% and 1.95% for the best baselines (p. 1, p. 19).
- On AIOps21, trace coverage 0.897 at 1% and 100% at 2.5%; TraStrainer 0.740 at 1% (p. 13).
- At budget = label rate on AIOps21, the kept traces are 52.2% anomaly-related, 47.8% edge-case, 0% other; Uniform keeps over 90% other (p. 15).
- Mean RCA AC@1 0.424 for UniSage vs 0.302 for TraStrainer + MicroRank (Table 4, p. 15).
- Removing metrics drops AC@1 by 41% on TrainTicket and 13% on Boutique; removing logs drops it by 34% on TrainTicket (p. 16).
- 13.2 s per case on Boutique vs 60.1 s Sieve, 20.7 s TraStrainer; RCA is 49% of UniSage runtime (p. 17).
- Only 7 fault types across the datasets (p. 18).

## Quotable sentences

> "current frameworks generally employ a sample-before-analysis strategy. This approach creates a fundamental trade-off: to save space, systems must discard data before knowing its diagnostic value" (p. 1)

> "The engineer is left with a clear symptom (the anomalous trace) but deprived of explanatory evidence (the related logs), breaking the diagnostic narrative and delaying resolution." (p. 5)

> "structural rarity often correlates weakly with actual system failures" (p. 14)

> "Removing either component leaves RCA metrics unchanged (as sampling occurs post-RCA)" (p. 16)

> "the diversity of fault types remains limited (7 in total)" (p. 18)

## Methodology weaknesses and things glossed over

- **RQ2 is not a fair test of sampling quality.** The UniSage row in Table 4 is UniSage's own multi-modal RCA on full, unsampled data (it matches Table 5 exactly). Baselines run trace-only RCA on sampled traces. So the gain mixes "more modalities" and "full data" with "better sampling". A fair test would run MicroRank/TraceRCA/TraceAnomaly on UniSage's sampled traces. That row is missing.
- **Labels are close to the sampler's own rules.** Edge-case log labels = new or vanishing templates (p. 12); the edge-case log sampler scores template rarity with unseen = maximally rare (p. 10). Anomaly labels = items in the injection window or at the fault location; the analysis sampler boosts data from top-ranked services during anomaly windows. High coverage is partly by construction.
- **No repeats or variance.** Sampling is random, but there are no seeds, repeated runs, or confidence intervals. With 33 TT cases, one case moves AC@1 by 3 points.
- **Missing parameters.** k for k-sigma, PCA threshold ρ and component count, w_t, w_l are not given. How the probability p is turned into a fixed budget is not explained (p. 11).
- **Possible budget inconsistency.** Log coverage 0.373 at a 0.1% budget with a 1% label rate is above the reachable maximum if the budget is a hard cap (Table 3, Table 2). Unclear.
- **Table 5 headers and the 42.45% claim do not match the numbers** (see above).
- **Only storage is saved, not collection.** All data must still be produced, shipped, and held for the analysis window (20-minute blocks, p. 1). The paper does not measure collection, network, or memory overhead, and does not discuss buffer size. "Production-ready" is claimed from offline replay only.
- **Thresholds trained on fault-free construction data.** Requires a clean normal period; drift is not tested.
- **Small fault space.** 7 fault types, 11-41 services; AIOps21 logs unusable (p. 12, p. 18). No hardware listed for timing (p. 17). No code link I could find; to verify.
- **Runtime comparison not symmetric.** On the small dataset UniSage (4.3 s) is slower than TraStrainer (0.8 s) and Sifter (0.6 s); the text frames only the large-dataset results (p. 17).

## Open questions the paper leaves

- Does a downstream RCA method do better on UniSage's sampled data than on baseline-sampled data, at equal budget? Not shown. Our work cannot answer this directly.
- What happens when the light detector misses the fault (false negative)? Then only p_e acts. How much RCA value is lost? Our frozen test set with faults whose metrics barely move (e.g., noisy neighbour) could show this kind of miss.
- Can post-analysis-aware retention apply to kernel traces, where volume is far larger (we see millions of events per run)? Our blueprints name the specific event types each diagnosis needs, which could define what to keep. Our data could test this.
- How long must the raw buffer be held before the decision, and what does that cost in memory? Relevant to LTTng snapshot/flight-recorder mode; we could measure it.
- Does the gain hold with more fault types (they have 7; we have 79 problems)? Our dataset could answer this for the modality-sampling question.

## How we can use it

- **Related-work sentence (draft):** "Zhu et al. (2025) show that deciding what telemetry to keep after a light anomaly detection and RCA pass retains far more fault-relevant traces and logs than sampling first (71% vs 42.9% of labelled traces at a 2.5% budget). Their pipeline covers metrics, logs and application traces; it does not consider kernel traces, whose volume and diagnostic value per event differ."
- **Method to borrow:**
  - The "analyse first, then keep" idea for kernel traces: run cheap detectors (or blueprint verdict tools) on a ring buffer and only persist the window and event groups that the triggered blueprint needs. This is LTTng snapshot mode plus a trigger.
  - Coverage + composition of kept data (Fig. 7 style) as a metric if we ever report which kernel events the blueprints actually read.
  - Explicit deviation tuples (Table 1) as an explanation format; compare with our verdict lines.
- **Compare with our results:**
  - Their modality ablation (metrics critical, logs useful) vs our finding of which problems need kernel traces. They have no kernel modality, so faults like lock contention, CPU throttling, or scheduling noise would show only as latency/metric symptoms in their setup.
  - Their RCA output is a service ranking (AC@k). Ours is root cause + mechanism. Different granularity; worth saying in related work.
- **Weakness or reviewer comment of ours it helps fix:**
  - A reviewer may ask: "Always-on kernel tracing is too expensive; how would this run in production?" This paper gives the pattern (light trigger, then targeted retention) and a reference for the storage argument. No PLAN.md ids known to me; to map.
  - A reviewer may ask why we did not compare with multi-modal RCA. Their own lesson (Table 4 conflates modality and data volume) warns us to keep modality and data amount separate in our ablations.
  - Their labelling-by-construction problem is a threat we should check in our own tools-only sweep: our verdict rules must not reuse the same rule that defines the label.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to the data-volume side of kernel tracing. The core claim, "decide retention after analysis", maps to LTTng flight-recorder/snapshot sessions with a trigger: keep everything in memory briefly, analyse, persist only what diagnosis needs. The paper does not cover kernel data, buffer cost, or tracing overhead.
- Link to "what data does RCA need": their ablation (p. 16) says metrics give first localization and logs separate fine-grained causes. Our blueprints state per problem which kernel signals decide the verdict, which is a finer answer to the same question.
- No LLM or agent. The RCA is a statistical service ranking, not an encoded expert procedure; there is no SOP/runbook/skill. So the link to agentic RCA is only that our agent could be the "analysis" step that guides retention.

## To verify

- Final venue and year (ACM journal template with placeholder DOI; arXiv v1 date in Sept 2025 inferred from id 2509).
- How the 42.45% AC@1 improvement on p. 3 was computed.
- Whether code or data is released (no link seen in the paper).
- Values of k (k-sigma), ρ, PCA components, w_t, w_l.
- How the composite probability is mapped to an exact budget, and the Table 3 coverage at 0.1% vs the 1% label rate.
- Sampling rate used for Table 4.

## Terms

- Head-based sampling: deciding to keep or drop a request's trace when the request starts, usually at random.
- Tail-based sampling: deciding to keep or drop a trace after the request ends, using the full trace.
- Sample-before-analysis: the usual order where data is thinned first and only the kept part is analysed.
- Post-analysis-aware sampling: analysing the full stream first (detect anomaly, rank root causes), then choosing what to keep.
- Edge case (trace/log): a rare but normal-looking behaviour, such as an unusual call path or a rarely seen log template.
- Coverage (sampling): the share of all labelled important items (edge cases and anomalies) that the sampler kept.
- Sampling budget / rate: the fraction of all traces or logs that may be kept.
- k-sigma rule: flag a value as anomalous when it is more than k standard deviations from the normal mean.
- PCA reconstruction error: how badly a data point is rebuilt from its main components; large error means unusual.
- Drain: a fast online log parser that turns raw log lines into templates with variable parts removed.
- Log template: the fixed text pattern of a log line with variable values replaced by placeholders.
- Jaccard similarity: size of the overlap of two sets divided by the size of their union.
- Call path: the chain of service calls from the first service to a leaf service in one trace.
- AC@k: share of fault cases where the true root cause is in the top k of the ranked list.
- MRR (mean reciprocal rank): average of 1 / rank of the first correct root cause.
- Trace-log correlation: linking log lines to the trace that produced them using a shared traceID.
- Snapshot / flight-recorder tracing: keeping recent trace data in an in-memory ring buffer and writing it to disk only when asked.
