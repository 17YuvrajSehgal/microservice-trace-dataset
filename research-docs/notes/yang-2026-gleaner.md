# Gleaner: online trace sampler that uses logs, alarms and diversity

## Citation

- **APA:** Yang, Y., Fang, A., Zhang, S., & He, P. (2026). Gleaner: A semantically-rich and efficient online sampler for microservice diagnostics. *arXiv preprint* arXiv:2604.16810v1 [cs.SE].
- **In-text:** (Yang et al., 2026)
- **PDF:** `research-docs/papers/claude-recommendations/2026_Gleaner-A-Semantically-Rich-and-Efficient-Online-Sampler-for-Microserv.pdf`
- **Version:** Preprint (arXiv v1, 18 Apr 2026, stamp on p. 1). The PDF still has ACM template placeholders: "2018", "Conference acronym 'XX", "Woodstock, NY", DOI "XXXXXXX" and placeholder CCS concepts (p. 1). So venue, year of publication and DOI are not known. Page numbers may differ in any published version.
- **Cite key:** yang2026gleaner

```bibtex
@misc{yang2026gleaner,
  author        = {Yang, Yifan and Fang, Aoyang and Zhang, Songhan and He, Pinjia},
  title         = {Gleaner: A Semantically-Rich and Efficient Online Sampler for Microservice Diagnostics},
  year          = {2026},
  eprint        = {2604.16810},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note          = {arXiv preprint, v1}
}
```

First author and year confirmed: Yifan Yang, arXiv 2026 (p. 1). File name `yang-2026-gleaner.md` is correct.

## Why it matters for our paper (2–4 lines)

Gleaner asks "which data does RCA actually need?" and answers with a strong claim: a 1% curated sample of traces gives some RCA tools *higher* accuracy than all traces (p. 14). That matters for us in two ways. First, it is related work for the "how much data, which data" question behind always-on kernel tracing (discussion, threats). Second, it supports a point we can make about our blueprint tools: reducing raw data to a small, targeted piece of evidence can help diagnosis, not only save cost. It uses app traces + logs only. No kernel data. No expert procedures beyond hand-set weights.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (online tail-based trace sampler) + new dataset |
| Data source | Dataset A: own Train-Ticket fault injections with ChaosMesh (traces + logs). Dataset B: public TracePicker traces from 5 systems (traces only) (p. 9) |
| Scope (country, system, domain) | Microservice benchmarks: Train-Ticket, Media, Online Boutique, Sock Shop, Social Network (p. 9) |
| Period | Not stated |
| Sample size (N, unit) | Dataset A: 161 fault cases, 16 fault types, 1,474,537 traces, 285,059 trace patterns, 24 entry APIs (p. 9). Dataset B: 22,000 to 43,472 traces per system (p. 9) |
| Main method | Each trace becomes a set of event pairs (EPS) from span start/end, log templates, error and slow markers; anomaly score; alarm-driven budget per entry API; greedy DPP for a diverse, anomalous subset (pp. 5-8) |
| Evaluation (metric, baseline) | Coverage (API, path, pattern), Shannon entropy, proportion rare/anomaly, RCA Accuracy@1/3 with MicroRCA, Nezha, ShapleyIQ; runtime, benefit-cost ratio. Baselines: Random, Sieve, Sifter, TraStrainer (+ w/o metrics), TracePicker (pp. 9-10) |
| Main finding (one line, with number) | 0.74 ms per trace; at 1% sampling, Nezha AC@1 0.19 and ShapleyIQ AC@1 0.56 versus 0.11 and 0.41 with all traces (pp. 14-15) |

## Section-by-section notes

### Abstract

- Problem: distributed tracing makes too much data, so teams sample. Good tail-based samplers model traces as graphs. That is too slow for online use (p. 1).
- Idea: treat a trace as a "bag of edges" plus log meaning. Use set operations, not graph algorithms (p. 1).
- Claims: 0.74 ms per trace. Trace Pattern Coverage up to +128.7%, Shannon entropy up to +32.9% over baselines. At 1% sampling, RCA accuracy +42% to +107% over the next-best sampler. RCA on the sample beats RCA on all data (p. 1).
- Framing: sampling as "signal enhancement", not only data reduction (p. 1).

### 1. Introduction

- Trace volume can be terabytes per day (cites Dapper) (p. 1).
- Head-based random sampling decides before the request ends. It keeps common healthy traces and drops rare ones. Tail-based sampling waits for the full trace (p. 2).
- Gap they claim: tail samplers look at span-level data (call structure, status). They ignore events inside a span, such as error logs or retries. A trace can look fine at span level but have an ERROR log (p. 2).
- Log-aware samplers exist (iTCRL) but use heterogeneous GNNs that need training and are too slow online (p. 2).
- So the trade-off: fast samplers are blind to semantics; semantic samplers are too slow (p. 2).
- Contributions (p. 3): (1) a joint trace+log representation; (2) a dataset of 161 fault cases, 1.4M+ traces, 517 distinct call paths; (3) "the first practical and scalable online sampler that jointly leverages traces and logs"; (4) evidence that a sampler can raise RCA accuracy.
- Note: contribution 3 says "industrial-scale dataset" (p. 3), but the data are open-source benchmarks. The threats section admits industrial validation is still needed (p. 17).

### 2. Background and Motivation

- 2.1: Path distribution is long-tailed. In Train-Ticket, the top 24.3% of paths make 82.3% of traces (p. 3). So random sampling mostly keeps repeats.
- 2.2: The "semantic gap". Figure 1 example: a queryForTravel trace with status OK and 47 ms latency, but its root span has two ERROR logs (price config parse failure) and a WARN about fallback pricing (p. 4). A span-only sampler would drop it.
- Table 1 compares 8 prior samplers on data used and capabilities. Only iTCRL and Gleaner use log events. iTCRL, TraceCRL and STEAM need offline training. TraStrainer uses metrics (p. 4).
- This example is a hand-made illustration. The paper does not measure how often such "looks normal but has error log" traces happen in their data.

### 3. Methodology

- 3.1 Framework (Fig. 2, p. 5): three stages. Trace Encoder, then Quota Allocator, then DPP Selector. Output goes to backend storage.
- 3.2 Trace Encoder (pp. 5-7):
  - Each span becomes a fixed-order event sequence: span start, logs ordered by time, error/slow markers, span end (pp. 6-7). Consecutive pairs (bigrams) go into a set. Parent end is linked to child start (Algorithm 1, p. 6).
  - Log messages become event IDs through Drain templates. This avoids an explosion of distinct IDs from variable fields (p. 6).
  - Span events get IDs from service_name + span_name (p. 6).
  - A "trace pattern" is defined as one unique EPS (p. 5). This definition is later used as an evaluation metric.
  - Anomaly score (Eq. 1, p. 6): weighted sum per span of error status (weight 5), WARN log count (weight 1), ERROR log count (weight 2), plus a latency term if end-to-end latency > 1.2 × the p90 of that entry API's history.
  - They say changing the weights leaves coverage and entropy "completely unchanged", with under 1% change in capture rate (p. 6). No table or figure backs this.
  - The set form removes duplicate pairs from parallel fan-out calls (p. 7). It also ignores broken parent links, which helps with partial traces (p. 7).
- 3.3 Quota Allocator (pp. 7-8):
  - Group traces by root span (entry API). Figure 3 says groups are internally similar, path similarity often above 0.9 (p. 8).
  - A time-based buffer keeps recent traces as the "normal period". When an external alarm fires, incoming traces form the "abnormal period" (p. 7).
  - Layer 1: if traffic (QPM) drops during the alarm, the total budget is scaled up. Budget is split between normal and abnormal periods by relative QPM (p. 7).
  - Layer 2: normal period budget is split evenly over groups. In the abnormal period, alarmed APIs get up to 3× the average quota, capped at e.g. 50% of the period budget (p. 8).
  - The scaling factor and "significant drop" threshold are not given.
- 3.4 DPP Selector (p. 8):
  - DPP kernel: anomaly score on the diagonal, EPS Jaccard similarity off the diagonal. Greedy fast DPP (Chen et al. 2018).
  - Two speed tricks: early stop because groups are very similar, and a global LRU cache of pairwise similarities with a 91.8% hit rate (p. 8).
  - The threshold epsilon and the cache size are not given.

### 4. Evaluation

- 4.1 Setup (pp. 9-10):
  - Dataset A: Train-Ticket, 161 ChaosMesh fault cases. Table 3 (p. 9): App (CPU/mem, code) 46, Network (delays, loss, partitions) 39, HTTP (request delays, aborts, tamper) 58, Container kills 18. Sum is 161.
  - Dataset B: TracePicker public data, traces only, so they run "Gleaner w/o Logs w/o Alarms" (p. 9).
  - Hardware: AMD EPYC 9754, 2 cores per sampler (p. 10). Baselines from public code or rebuilt from papers after contacting authors (p. 10). Metrics computed per fault case, then averaged (p. 10).
  - Not stated: how alarms were produced for Dataset A, how long each case is, load pattern, and what the RCA ground truth level is (service? pod?).
- 4.2 Metrics (p. 10): API coverage, path coverage, trace pattern coverage (EPS-based), Shannon entropy, proportion anomaly, proportion rare, Accuracy@k, runtime per trace, actual sampling rate, and Benefit-Cost Ratio = unique patterns found / traces sampled (Eq. 2).
- 4.3 RQ1 sampling quality (pp. 10-11): see Fig. 4 and Fig. 5 below. At ≤1%, TracePicker is slightly better on path and API coverage (p. 10). On Sock Shop (Dataset B), the root-span grouping gives little because the workload has "a single front-end entry point" (p. 11).
- 4.4 RQ2 ablation (pp. 11-13): Table 5 lists 9 variants. Group 1 changes inputs and representation (w/o logs, w/o alarms, both, WL graph kernel). Group 2 changes strategy (pure diversity, pure anomaly, w/o anomaly, w/o diversity).
  - WL kernel gets lower pattern coverage (32.8% vs 39.9%) and is 8.4× slower (p. 12).
  - Removing alarms lowers proportion anomaly but slightly raises entropy and coverage, because budget spreads more evenly (pp. 12-13).
  - Pure Anomaly: API coverage at 1% falls to 0.18 versus Random 0.70 (p. 13).
- 4.5 RQ3 RCA (pp. 14-15): three RCA tools, MicroRCA, Nezha, ShapleyIQ. Aggregated metrics (p90 latency, error count) are given to the tools "for fair comparison" (p. 14).
  - They tried "over 10 additional RCA algorithms" (p. 14). MicroRCA was insensitive to sampling. DiagFusion and Eadro got under 10% accuracy no matter the data volume (p. 14). So only 3 tools are reported, and MicroRCA is treated as a "stability baseline".
  - Explanation per tool (p. 15): ShapleyIQ needs a healthy baseline for each endpoint, which grouping guarantees. Nezha needs data that are both diverse and anomaly-biased.
- 4.6 RQ4 efficiency (pp. 15-16): Table 8 at 5% target. Non-deterministic samplers were not forced to the budget (p. 15). Python prototype peak memory about 1.3 GB for 88,266 spans in one run (p. 16).

### 5. Discussion

- 5.1 Applicability (p. 16): best with many business entry points and rich in-span events. Advice: root spans should match business entry points, and trace-log correlation should be kept. With one entry point (Sock Shop) or no logs and alarms, it falls back to a structural diversity sampler.
- 5.2 Threats (pp. 16-17):
  - Construct: six intrinsic metrics plus RCA accuracy. Several learning-based RCA tools failed, "likely due to domain shift"; they cite their own RCA benchmark paper (Fang et al. 2025) (p. 16).
  - EPS is lossy on purpose. Only the sampling decision uses it; the stored trace is complete (pp. 16-17).
  - Drain can over-merge or split templates; they say template stability matters more than exact parsing (p. 17).
  - Internal: they kept default RCA settings, but made "engineering optimizations" to run at scale, "especially for Nezha" (p. 17).
  - External: benchmarks are cleaner than production. Real alarms can be noisy, delayed or wrong; logs incomplete; traces broken (p. 17). Quota caps limit damage from bad alarms. Industrial validation is "necessary before making stronger claims" (p. 17).

### 6. Related Work

- Standards: OpenTracing/Jaeger, OpenTelemetry trace-log correlation and an OTel proposal on using in-span events for sampling (p. 17).
- Samplers: PEACH (clustering), Sieve (RRCF), Sifter (prediction error), TraStrainer (metrics), TracePicker (two-phase optimisation) (pp. 17-18). GNN samplers STEAM, TraceCRL, iTCRL need offline training (p. 18).
- They do not compare with STEAM directly. They argue indirectly: TracePicker beat STEAM, Gleaner beats TracePicker (p. 18).
- Other volume approaches: TraceZip (lossless compression), Mint (keep all requests by separating common templates and variable parts), Hindsight (retroactive sampling: log everything locally, pull a trace only after an anomaly is detected) (p. 18).

### 7. Conclusion and 8. Data Availability

- Restates claims. Dataset: 161 fault cases, 1.4M+ traces, "125K events" (p. 18). This "125K events" number appears only here and is not explained.
- Code at github.com/OperationsPAI/Gleaner; dataset on Zenodo, DOI 10.5281/zenodo.19637628 (refs [41], [42], pp. 18, 20-21).

### Appendices

- None. Pages 18-21 are references.

## Tables and figures explained

- **Fig. 1 (p. 4), seen as image.** An illustration, not data. Root span OK, 47 ms, but ERROR "Failed to parse priceConfig" and WARN "Using fallback pricing". Point: status and latency can hide a real failure.
- **Table 1 (p. 4), seen.** Capability matrix. Gleaner is the only row with log events, anomaly-aware, intra-span aware, and online. This is the authors' own scoring of prior work.
- **Fig. 2 (p. 5), seen.** Pipeline diagram. Shows Normal / Buffer / Alarm columns of traces feeding the DPP selector.
- **Fig. 3 (p. 8), seen.** For 6 Train-Ticket APIs. (a) Request count versus share of unique paths/patterns. users/id, login and verify have about 780 requests each but few patterns; travelPlan/minStation has very few requests (~60) but ~10% of paths. Meaning: a few rare APIs hold much of the diversity. (b) Within-API path similarity is near 1.0 for 4 APIs, about 0.63 for trips/left, about 0.88 for travelPlan/minStation. So "often exceeding 0.9" (p. 7) is true for most but not all groups shown. Only 6 of 24 APIs are shown.
- **Table 3 and Table 4 (p. 9), seen.** Dataset sizes. Note Dataset A has 285,059 patterns in 1.47M traces: about one new pattern per 5 traces. This is because log templates and slow/error markers are part of the pattern. Table 4 lists Sock Shop with 8 entry APIs and Social Network with 1. This clashes with the text that Sock Shop is "dominated by a single front-end entry point" (p. 11). Maybe one entry dominates by volume; the paper does not say.
- **Fig. 4 (p. 11), seen.** Dataset A, sampling rates 0.1% to 10%.
  - API coverage: Gleaner and TracePicker reach about 1.0 at 1%. Others about 0.7 at 1%.
  - Path coverage: at 1%, TracePicker about 0.94, Gleaner about 0.81. They meet near 0.97 from 5%.
  - Trace Pattern Coverage at 10%: Gleaner about 0.40, TracePicker about 0.36, others about 0.18-0.22. So "+11.6%" is versus TracePicker and "+128.7%" versus the weakest baseline. In absolute terms Gleaner keeps 40% of EPS patterns at 10% sampling.
  - Shannon entropy at 10%: Gleaner about 8.8, TracePicker about 8.6, Random about 6.6.
  - Proportion Rare: Gleaner 0.992 at 0.1% (p. 11), falling to about 0.6 at 10%. TracePicker rises from about 0.28 to about 0.68; TracePicker is higher from 2.5% upward in the plot. The text only reports the 0.1% point ("3.5× higher than TracePicker").
  - Proportion Anomaly: Gleaner peaks about 0.235 at 1%, falls to about 0.10 at 10%. TracePicker about 0.05-0.07. Others about 0.01-0.03. "2.1~8.3× improvement" (p. 11). Note: at 0.1%, Gleaner (about 0.06) and TracePicker are close.
  - Meaning: Gleaner's largest gains are on metrics that use its own EPS and anomaly notion (pattern coverage, proportion anomaly). On the representation-neutral metrics (API and path coverage) it is about equal to TracePicker.
- **Fig. 5 (p. 12), seen.** Dataset B, Trace Pattern Coverage only. At 10% my reading: Train-Ticket Gleaner about 0.35 vs others ≤0.26; Media about 0.74 vs about 0.18; Online Boutique about 0.67 vs TracePicker about 0.30; Sock Shop about 0.79 vs TracePicker about 0.86 (TracePicker wins at 7.5% and 10%); Social Network about 0.90 vs about 0.38. Mean for Gleaner about 0.69, which matches the 0.689 in the text (p. 11). But the text says Gleaner beats TracePicker "by 0.088" on average. From the plot, TracePicker's mean looks closer to 0.38, so the gap looks like about 0.3. I cannot match the 0.088. To verify. Also: Social Network has 1 entry API (Table 4) and Gleaner does best there, which is hard to square with "grouping is the key advantage".
  - Also note: pattern coverage here is still EPS-based, just without logs.
- **Table 5 (p. 12), seen.** Lists ablation variants. Clear and complete.
- **Fig. 6 (p. 13), seen.** Group 1 ablation. API coverage is the same for all Gleaner variants. Pattern coverage at 10%: Gleaner and w/o Alarms about 0.40, WL Kernel about 0.33. Proportion anomaly at 1%: Gleaner about 0.235; w/o Logs about 0.12; w/o Alarms about 0.08. So alarms roughly triple the share of anomalous traces. Logs roughly double it.
- **Fig. 7 (p. 13), seen.** Group 2 ablation. Pure Anomaly: API coverage low (about 0.18 at 1%, 0.78 at 10%), but highest proportion anomaly at 0.1%. Pure Diversity: proportion anomaly near 0 (about 0.01-0.03), almost the same as Random. w/o Anomaly and w/o Diversity look close to the full model on most panels.
- **Table 6 (p. 14), seen.** RCA Accuracy on 161 cases. Each 0.01 is about 1.6 cases.
  - MicroRCA: every sampler is 0.38-0.45 AC@1 and 0.44-0.50 AC@3. Unsampled 0.45 / 0.50. Sampling barely matters.
  - Nezha AC@1 at 1%: Gleaner 0.19, best baseline Sieve 0.11, Random 0.06, Unsampled 0.11. So about 31 cases versus about 18. Nezha AC@3 at 1%: Gleaner 0.45, best baseline TraStrainer w/o M 0.26, Unsampled 0.27.
  - ShapleyIQ AC@1 at 1%: Gleaner 0.56, Sieve 0.27, Unsampled 0.41. AC@3 at 1%: Gleaner 0.64, TracePicker 0.45, Unsampled 0.57.
  - Odd pattern: Gleaner gets *worse* from 1% to 10% on Nezha (AC@1 0.19 to 0.14, AC@3 0.45 to 0.35) and ShapleyIQ (0.56 to 0.52). More data lowers accuracy. This fits a "dilution" story: at 1% the sample is heavily alarm-weighted; at 10% normal traces fill it.
  - At 10% the ShapleyIQ gap mostly closes: Sieve AC@3 0.60 vs Gleaner 0.61.
  - Arithmetic check: the text says "+107% for Nezha (AC@1: 0.19 vs. 0.11)" and "+42% for Nezha (AC@3: 0.45 vs. 0.26)" (p. 14). But 0.19/0.11 = 1.73 (+73%), and 0.45/0.26 = 1.73 (+73%). Only ShapleyIQ 0.56/0.27 = +107% is right. The same section says 0.19 vs 0.11 is "+72.7%" when compared to Unsampled. So the abstract's "42%-107%" range seems to contain errors. Report these numbers from the table, not from the text.
- **Table 7 (p. 14), seen.** RCA ablation. The full Gleaner is not always best: w/o Anomaly has ShapleyIQ AC@1 0.57 and AC@3 0.65 at 1%, above Gleaner's 0.56 and 0.64. w/o Logs ShapleyIQ AC@3 at 10% is 0.62 vs 0.61. For Nezha AC@1 at 1%, removing logs drops 0.19 to 0.13 (about 10 cases). Pure Anomaly (0.03) and Pure Diversity (0.05) fall below Random (0.06) for Nezha AC@1 at 1%.
- **Table 8 (p. 15), seen.** At 5% target. Runtime per trace: Gleaner 0.741 ms, TracePicker 1.008, Sieve 0.629, Sifter 1.220, TraStrainer 69.857, Random 0.008, WL Kernel 6.251. Benefit-cost ratio: Gleaner 0.81, TracePicker 0.76, WL 0.73, Random 0.41. Actual rate: Sifter 94.3% (18.86× over budget), TraStrainer w/o M 72.0%, Sieve 33.2%. Meaning: the "accuracy" comparison in Table 6 used normalised budgets (p. 10), but out of the box several baselines do not respect a budget at all. 0.741 ms per trace on 2 cores means about 1,350 traces/s per sampler instance; the paper does not state a throughput target or test a real stream.

## Key findings to cite (with page numbers)

- In Train-Ticket, the top 24.3% of paths account for 82.3% of traces (p. 3).
- Gleaner processes a trace in 0.741 ms at a 5% target rate, versus 1.008 ms for TracePicker and 69.857 ms for TraStrainer (p. 15).
- At 1% sampling, ShapleyIQ AC@1 is 0.56 with Gleaner's sample versus 0.41 with all traces; Nezha AC@1 is 0.19 versus 0.11 (p. 14).
- MicroRCA accuracy is almost the same for every sampler and for all data (0.45 AC@1) (p. 14).
- DiagFusion and Eadro got under 10% accuracy on the dataset regardless of data volume (p. 14).
- Replacing EPS with a WL graph kernel drops pattern coverage from 39.9% to 32.8% and is 8.4× slower (p. 12).
- Similarity cache hit rate 91.8% (p. 8).
- Python prototype peak memory about 1.3 GB for 88,266 spans (p. 16).
- Dataset A: 161 fault cases, 16 fault types, 1,474,537 traces (pp. 3, 9).

## Quotable sentences

> "explicit graph structures are unnecessary for high-fidelity trace grouping" (p. 1)

> "This result reframes intelligent sampling from a data reduction technique to a powerful signal enhancement paradigm for automated operations." (p. 1)

> "A sampler that is blind to this information might discard a trace that appears structurally normal (e.g., low latency, success status) but contains a critical error log, silently dropping the most vital signal for root cause analysis (RCA)." (p. 2)

> "An effective online sampler should mimic an SRE's focus during an incident." (p. 8)

> "Nevertheless, validation on industrial workloads remains necessary before making stronger claims about deployment-wide impact." (p. 17)

## Methodology weaknesses and things glossed over

- **Where do the alarms come from?** The allocator depends on "external alarms" naming the alerted APIs (p. 7). For Dataset A the paper never says how alarms were made. If they were derived from the injection schedule or the known faulty API, the sampler gets label information that a real system would not have. That would inflate both Proportion Anomaly and RCA accuracy. This is the biggest open risk.
- **"Better than all data" may be an artifact.** The gain over Unsampled appears for Nezha and ShapleyIQ, both of which contrast normal and abnormal data. An alarm-weighted 1% sample changes the normal/abnormal ratio the tool sees. Accuracy then falls as the sample grows to 10% (p. 14). This suggests the tools are sensitive to class balance, not that the sample holds "more signal". Also Nezha was modified with "engineering optimizations" to run at scale (p. 17), and the unsampled run is the one most affected by scale.
- **RCA tool selection after seeing results.** Over 10 RCA algorithms were tried; 3 reported (p. 14). Tools that failed were dropped. One of the three (MicroRCA) is insensitive to sampling. So the RCA claim rests on two tools.
- **Circular metrics.** "Trace pattern" is defined as a unique EPS (p. 5), which is Gleaner's own representation. Trace Pattern Coverage and Benefit-Cost Ratio therefore reward the sampler that optimises EPS diversity. On neutral metrics (API, path coverage) Gleaner roughly ties TracePicker (Fig. 4).
- **Arithmetic errors in headline numbers.** "+107% for Nezha AC@1 (0.19 vs 0.11)" and "+42% for Nezha AC@3 (0.45 vs 0.26)" do not match the table values (both are about +73%) (p. 14). The Dataset B "outperforming TracePicker by 0.088" does not match my reading of Fig. 5 (p. 11).
- **No variance or significance.** Numbers are averages over 161 cases, one run each (p. 10). Random is stochastic, but no seeds or repeats are reported. With 161 cases, 0.11 vs 0.19 is about 13 cases; no confidence intervals.
- **Hyperparameter robustness claimed without data.** Weight changes leave metrics "completely unchanged" (p. 6). No table. Other knobs (3× boost, 50% cap, QPM scaling factor, DPP epsilon, buffer length, batch size) are not studied.
- **Inconsistency on Sock Shop.** Table 4 gives Sock Shop 8 entry APIs and Social Network 1 (p. 9), but the text explains Sock Shop's weaker result by a single entry point (p. 11), and Gleaner does best on single-entry Social Network.
- **Not truly online-tested.** Runtime is per-trace on replayed data in a Python prototype (pp. 15-16). No streaming throughput, end-to-end latency of the buffer, or memory under sustained load.
- **"Industrial-scale" wording** (p. 3) for a benchmark dataset; threats section admits it is not industrial (p. 17).
- **RCA granularity and ground truth are not defined** (service, pod, operation?). Fault types are listed only at family level (Table 3).
- **No direct comparison with iTCRL or STEAM**, the closest log-aware and learned samplers; the argument is indirect (p. 18).
- **Proportion Rare is reported only at 0.1%** in the text (p. 11), where Gleaner wins; from 2.5% up TracePicker looks higher in Fig. 4.

## Open questions the paper leaves

- How are alarms generated in Dataset A, and what happens with realistic noisy or late alarms? — Our runs have labelled fault windows; we could test the effect of label-derived versus detector-derived triggers, but only for kernel-side capture, not for this sampler.
- Does the "sample beats full data" effect survive when the RCA tool is given a fixed normal/abnormal ratio? — Not with our current setup; our agent does not use sampled traces.
- Which fault types benefit from log-aware sampling and which do not? There is no per-fault-type breakdown. — Our per-problem blueprint results are per fault type, so we can report this kind of breakdown for kernel signals.
- Can the same idea work for kernel events, which are not per-request? — Our data could test a per-thread or per-syscall bigram set as a "pattern", but we have not done this.
- What is the cost of keeping a time-based buffer of full traces in memory at production rates? — No.

## How we can use it

- **Related-work sentence (draft):** "Trace samplers such as Gleaner (Yang et al., 2026) keep a small, anomaly-biased and diverse subset of request traces and logs, and report that RCA tools can be more accurate on a 1% sample than on all traces. Like these samplers, our blueprint tools reduce a large trace to a small piece of evidence, but they work on kernel events and are chosen per problem type rather than by a generic diversity score."
- **Method to borrow:**
  - The bigram-set idea for comparing executions: per thread, an ordered sequence of kernel events (syscall entry, sched switch, block, wakeup) turned into a set of pairs, with Jaccard similarity to a baseline window. Cheap and robust to interleaving. This is close to classic syscall n-gram work; cite that too if we use it.
  - The "keep a healthy baseline for every entry point" lesson (p. 15): any of our tools that compare a fault window to a normal window need both windows present. Worth stating as a requirement in the blueprint "signal" section.
  - Alarm-triggered capture: their alarm-driven quota is the request-trace version of an LTTng snapshot (flight-recorder) taken when an alert fires. Hindsight (p. 18) is the closer precedent for that.
- **Compare with our results:**
  - Modality: Gleaner uses app traces + logs; aggregated metrics go to RCA tools (p. 14). We use kernel traces. Their Fig. 1 case (OK status, normal latency, hidden error log) is the app-level twin of our cases where KPIs barely move but kernel scheduling or I/O shows the cause.
  - Expert knowledge: Gleaner encodes SRE practice only as fixed weights (error 5, ERROR log 2, WARN 1) and a 3× boost for alerted APIs (pp. 6, 8). No runbook, procedure or decision rule. Our blueprints encode the full procedure per problem. That is a clear difference to state.
  - Evaluation: 161 cases, one dataset generator, no held-out split (there is no training, so less needed), no repeats, tools dropped post hoc. Our frozen dev/test protocol with a held-out test set is stronger; we should still report repeats and confidence intervals, since this paper shows how easy it is to over-read a 0.08 accuracy gap on ~160 cases.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer threat: "Always-on full kernel tracing is too expensive; production systems sample." This paper confirms industry samples request traces heavily. Our answer must cover overhead and volume, and could point to snapshot/trigger modes. This paper does not help with kernel-trace volume directly.
  - Reviewer threat: "Your agent sees curated tool output, not raw data; is that fair?" This paper is evidence that curated data can improve RCA, which supports our design choice. Use with care given the weaknesses above.
  - Our evaluation uses Sock Shop and Train Ticket. This paper notes Sock Shop's request structure is simple (p. 11), a point reviewers may also raise against us. IDs from PLAN.md: to fill by main agent.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Data volume and selection: the paper's core problem (too much trace data, which part does RCA need) is the same one always-on kernel tracing faces, at much higher event rates. Gleaner works per request; kernel traces have no request boundary, so root-span grouping does not transfer directly. Per-thread or per-cgroup grouping would be the kernel analogue.
- Online cost budget: 0.74 ms per request trace on 2 cores (p. 15). Kernel traces produce millions of events per run (our gate run had 2.3M kernel events), so a per-event sampler at this cost is not feasible; selection would have to happen at window level (snapshots on alarm).
- Agentic RCA: no LLM or agent in this paper. The link is indirect: "smaller, curated evidence can beat raw data" is the same bet our tool-then-agent design makes.
- Microservice benchmarks: uses Train-Ticket and (via Dataset B) Sock Shop, the same two apps we use.

## To verify

- Venue, publication year and DOI: the PDF has ACM template placeholders (p. 1). Check arXiv 2604.16810 and later versions for a venue.
- The "+107% Nezha AC@1" and "+42% Nezha AC@3" numbers (p. 14) do not match Table 6. Check the next version.
- "Outperforming TracePicker by 0.088" average pattern coverage on Dataset B (p. 11) versus my reading of Fig. 5.
- Sock Shop entry count: 8 in Table 4 (p. 9) versus "single front-end entry point" (p. 11).
- How alarms were generated for Dataset A: check the GitHub repo (OperationsPAI/Gleaner) and the Zenodo dataset (10.5281/zenodo.19637628).
- "517 distinct call paths" (p. 3) and "125K events" (p. 18) are not explained in the evaluation.

## Terms

- Distributed trace: the record of one user request as it moves through many services, made of spans.
- Span: one timed unit of work inside a trace, such as one service handling one call, with a start, end and status.
- Root span: the first span of a trace; it names the entry API that received the request.
- Head-based sampling: deciding to keep or drop a trace at the start of the request, before knowing if it failed.
- Tail-based sampling: deciding to keep or drop a trace after the request finishes, so errors and latency can be used.
- Event-pair set (EPS): Gleaner's representation of a trace as a set of consecutive event pairs (span start, log template, error marker, span end, parent-to-child links).
- Bigram: a pair of two consecutive items in a sequence.
- Jaccard similarity: size of the overlap of two sets divided by the size of their union; 1 means identical sets.
- Drain: an online log parser that turns raw log lines into stable templates by removing variable parts.
- Determinantal Point Process (DPP): a probability model for picking a subset that is both high-quality and diverse; items that are similar to each other are unlikely to be picked together.
- Greedy DPP: a fast approximate method that adds the item with the largest gain one at a time.
- WL (Weisfeiler-Lehman) graph kernel: a method that compares graphs by repeatedly relabelling nodes with their neighbours' labels.
- QPM: queries per minute, the request rate.
- Trace pattern coverage: share of distinct trace patterns (here, distinct EPS) that remain after sampling.
- Shannon entropy (of a sample): how evenly the sampled traces spread across patterns; higher means less dominated by a few patterns.
- Accuracy@k (AC@k): share of fault cases where the true root cause is in the top k of the RCA tool's ranking.
- Benefit-cost ratio (in this paper): number of unique patterns found divided by number of traces sampled.
- ChaosMesh: a tool that injects faults (network delay, pod kill, CPU stress and more) into Kubernetes systems.
- Retroactive sampling (Hindsight): keep all data locally for a short time and collect a full trace only after an anomaly is noticed.
- LRU cache: a cache that throws out the least recently used item when it is full.
