# Where Root Cause Analysis Fails: A Retrieval-Reranking Decomposition

## Citation

- **APA:** Muhammad, H. M., Pham, L., Barrière, L., Shetty, S., Pulga, L., & Salim, F. D. (2026). Where root cause analysis fails: A retrieval-reranking decomposition. *40th Conference on Neural Information Processing Systems (NeurIPS 2026), Track on Evaluations and Datasets*. arXiv:2609.36686v2. (pages and DOI: to verify)
- **In-text:** (Muhammad et al., 2026)
- **PDF:** `research-docs/papers/round1/Muhammad_2026_WhereRCAFails.pdf`
- **Version:** arXiv preprint v2, dated 17 Nov 2026 (p. 1, side stamp). The footer says NeurIPS 2026 Track on Evaluations and Datasets (p. 1). Page numbers in the proceedings version may differ. Code: https://github.com/cruiseresearchgroup/DecompRCA (p. 1).
- **Cite key:** muhammad2026where

```bibtex
@inproceedings{muhammad2026where,
  author    = {Muhammad, Hada Melino and Pham, Luan and Barri{\`e}re, Laure and Shetty, Sachin and Pulga, Leonardo and Salim, Flora D.},
  title     = {Where Root Cause Analysis Fails: A Retrieval-Reranking Decomposition},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS 2026), Track on Evaluations and Datasets},
  year      = {2026},
  pages     = {},
  doi       = {},
  note      = {arXiv:2609.36686v2. Pages and DOI to verify}
}
```

## Why it matters for our paper (2-4 lines)

It gives a clean, citable way to split one end-to-end RCA accuracy into two errors: "the right answer never entered the shortlist" (retrieval) and "it was in the shortlist but ranked wrong" (reranking). That maps directly onto our selector (picks the blueprint) and our agent+blueprint (reaches the verdict). Use it in the method (evaluation design), results (error split table), and discussion. It also shows a "pinned retrieval" control that is the same idea as our "agent with correct blueprint" condition.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical evaluation / audit + a small two-stage method used as a validation tool |
| Data source | 4 public benchmarks: WADI, SWaT, LBNL HVAC (industrial CPS), RCAEval RE1 (Online Boutique, Sock Shop, Train Ticket) (p. 6, 16) |
| Scope (country, system, domain) | Water distribution, water treatment, building HVAC, microservices. Metrics (sensor / service time series) only |
| Period | Not stated as a time period; uses published benchmark data |
| Sample size (N, unit) | Fault scenarios: WADI 14, SWaT 36, HVAC 48, RE1-OB/SS/TT 125 each (p. 6) |
| Main method | Retriever (3 signals: deviation magnitude, earliest onset, discrete state change; K=15) + single-call listwise LLM reranker (gpt-oss-120b), optional natural-language domain document D (p. 6, 15) |
| Evaluation (metric, baseline) | top@1/3/5, Avg@5, plus new Retrieval@K and Rerank@k. Baselines: BARO, RCD, epsilon-Diagnosis, CIRCA/PageRank/RandomWalk on PC/FCI graphs (p. 7) |
| Main finding (one line, with number) | Magnitude-only retrieval holds the true cause in a K=15 shortlist only 35-64% of the time on CPS but 98-100% on microservices; with retrieval pinned, the LLM+DK beats the best same-pool baseline by +6.7 to +18.1 pp (p. 7, 10) |

## Section-by-section notes

### Abstract

- Claim: top@k "conflates two failure modes": retrieval failure (true cause never considered) and reranking failure (considered but ranked too low) (p. 1).
- On industrial CPS, the statistical baseline that scores every sensor mis-ranks the true cause 79-100% of the time (p. 1).
- Graph-based methods never clearly beat the best statistical baseline (p. 1).
- On microservice benchmarks, retrieval is "nearly solved (98-100%)" (p. 1).
- Their two-stage pipeline matches or beats the best baseline top@1 on all 6 suites, by up to +12 points; with retrieval guaranteed plus a system-description document, it leads by +7 to +18 points (p. 1).

### 1. Introduction

- Benchmarks "pre-package" the diagnostic context: known injection time, fixed windows, preprocessing chosen for the method (p. 1).
- Microservice faults like CPU overload make the faulty service's own metric rise a lot. So retrieval is easy by construction (p. 1).
- In CPS, faults act through actuators, setpoints and control loops. The cause can be in a faulty state while its own signal does not rise. The system is detected through its effects (p. 2).
- Key idea: every RCA pipeline has, at least implicitly, a retriever (builds candidate set C) and a reranker (orders C). Retrieval@K is a hard ceiling on any reranker (p. 2).
- Two methods with the same top@1 can need "categorically different fixes" (p. 2).
- Four contributions: the decomposition and two metrics; a measured retrieval gap (35-64% vs 98-100%); independent fixes for both stages; a design implication that anomaly detection and RCA must be co-designed (p. 2).
- They say the pipeline is "meant to validate the decomposition, not to serve as a proposed end system" (p. 2).

### 2. Related Work

- Single-signal scorers (BARO, epsilon-Diagnosis, FaaSRCA, KPIRoot+, MicroHECL, TORAI, PRISM): none forms an explicit candidate set, so top@k merges both stages (p. 2-3).
- TraceDiag prunes a 500-node trace to about 11 candidates and keeps 92.9% of true causes, "in effect a Retrieval@11 of 0.929" without the matching Rerank@k (p. 3).
- Causal graph methods (CIRCA, CausalRCA, RUN, CHASE, REASON, RCD, Cloud Atlas): the learned graph is itself a retriever. 1 - Retrieval@K counts causes lost in graph learning (p. 3).
- LLM-based RCA: agent systems (D-Bot, RCLAgent, AMER-RCL) have an exploration policy that is "a de facto candidate set" whose coverage is never measured. "Logging what the agent examines would give its Retrieval@K" (p. 3). This is directly relevant to us.
- KAT pairs a kernel-trace anomaly detector with a fine-tuned 14B analyzer; its detector is an explicit retrieval stage never scored separately (p. 3). Kernel-trace link.
- SpecRCA (draft hypotheses, then verify) maps onto Retrieval@K (drafter) and Rerank@k (verifier) but reports one accuracy (p. 3).
- Listwise LLM reranking from IR (RankGPT-style, FIRST, Rank-R1, Rank-K, AcuRank). Three reasons LLMs fit: context-dependent weighting of evidence, can read natural-language domain knowledge, one call per fault (p. 3-4).
- PetShop: methods strong on one benchmark fail on another. LEMMA-RCA: worse on OT data, blamed on "dataset complexity". The authors say their decomposition explains it (p. 4).

### 3. Problem Formulation

- p metrics, baseline window X_B, fault window X_F, split at detection time t_det, optional domain document D. Output: a permutation of the metrics (p. 4-5).
- They call out the hidden assumption: the window is assumed to expose the cause. "Current benchmarks thus evaluate how well a method ranks within a window prepared for it, not whether that window exposes the cause" (p. 5).

### 4. Decomposition of Root Cause Analysis

- Ideal case: an oracle detector sees true onset times tau(s_i). The cause is the earliest one, Eq. 1. No reranking needed (p. 5).
- Practical case: we only see detection times t_det(s_i) = tau(s_i) + delta_i, with per-sensor lag. Detection order need not match true order, Eq. 2. A cause that does not rise may never be flagged (p. 5).
- Prior methods commit to a score phi and implicitly define C = top-K(phi). Statistical methods have C = all sensors: zero retrieval failure by construction, but mis-ranking (p. 5).
- Graph methods: one missing edge on the causal path can drop the cause from C, Eq. 3 (p. 5).
- With m* in C guaranteed, the reranker maximises F(s_i | X_F, X_B, D), Eq. 4. Design principle: retrieval maximises 1[m* in C]; reranking maximises 1[predicted = m* | m* in C] (p. 5-6).

### 5. A Two-Stage Remedy

- Stage 1 signals (p. 6, details p. 15):
  - phi_mag: max signed RobustScaler z-score in the fault window, scaler fit on baseline.
  - phi_ons: first time |z| >= 1.5 (mean/std z), earliest first. Ties keep column order.
  - phi_stc: a discrete sensor (<= 5 unique values) whose mode changes, ranked by first departure.
  - K split evenly (5+5+5 at K=15), union, deduplicated, |C| <= K.
- They say the 3 signals are "illustrative, not a fixed prescription" (p. 6).
- Stage 2: one evidence line per candidate (z-score, onset offset, before/after means, absolute and relative shift), all in one prompt; returns a JSON ranked list plus reasoning (p. 6, 15). The reasoning field is not scored (p. 16).
- Unsupervised, no labelled traces, one configuration for all datasets (p. 6).

### 6. Experimental Setup

- 6.1: datasets and counts as above. RCAEval scored at service level, CPS at metric level (p. 6).
- 6.2: baselines use published defaults from RCAEval, dataset-specific patch sizes (p. 7). LLM: gpt-oss-120b, n=3 runs at T=1.0, mean and std; no-DK and with-DK; K=15 (p. 7).
- 6.3 metrics (p. 7), the core of this paper:
  - top@k: 1 if any ground-truth cause is in the first k, averaged over scenarios.
  - Retrieval@K: fraction of scenarios whose cause is in C.
  - Rerank@k: among those, fraction where the cause is in the first k.
  - "By construction, top@k = Retrieval@K x Rerank@k".
  - Retrieval failure = 1 - Retrieval@K. Reranking failure = Retrieval@K - top@k.
  - For a single-ranking method: C = its first K items, so Retrieval@K = top@K and Rerank@k = top@k / top@K.

### 7. Results

**7.1 Retrieval failure (p. 7-8).**
- Microservices: magnitude alone gives Retrieval@15 of 0.98-1.00 (p. 7).
- CPS: magnitude alone gives 0.35-0.64. In 43 of the 53 misses the cause's own signal does not rise: it switches state, drops, or stays flat (p. 7).
- HVAC onset lift 0.354 -> 0.646 (+29 pp) is an artifact of tie order; ranked by deviation size it is 0.31 (p. 7-8). The authors disclose this themselves.
- SWaT: state change gives the biggest lift, 0.44 -> 0.61 at K=10 (p. 8).
- On microservices, adding signals never raises and often lowers Retrieval@K, since it displaces magnitude items (p. 8).
- Three regimes from Figure 2: amplitude-suppressed (HVAC), rank-displaced (WADI, SWaT), magnitude-dominant (RCAEval) (p. 8).

**7.2 Reranking failure (p. 8).**
- Microservices: retrieval failure 0.00-0.09, Rerank@1 0.72-0.90. The bottleneck is reranking.
- CPS: retrieval failure 33-38%, Rerank@1 0.24-0.52. Both stages fail.
- BARO scores every sensor (Retrieval = 1 except two unobservable causes), yet top@1 on CPS is at most 0.214: it fails almost entirely at reranking.

**7.3 Addressing each failure mode (p. 8-9).**
- No-DK LLM matches or beats all baselines at top@1 everywhere: up to +12 pp on WADI, +9 pp on RE1-TT (p. 8).
- No graph method beats the best statistical baseline on CPS. Graph construction filters drop the cause in 1/14 WADI, 2/36 SWaT, 12/48 HVAC scenarios (p. 9).
- Graphs on <=15-node pools that surely contain the cause still do not clearly win on CPS, but lift CIRCA on RE1-OB 0.576 -> 0.720 (p. 9).
- DK effect is mixed end to end: HVAC +12.5 pp, SWaT -6.5 pp, WADI -2.4 pp (noise) but +9.5/+11.9 pp at top@3/top@5; microservices +1.3, +7.2, +3.2 pp (p. 9).

**7.4 Controlled comparisons and robustness (p. 9-10).**
- Same-candidate controls: reorder the LLM's exact K=15 list by each single signal and by Borda fusion. Best rule changes by dataset; the HVAC winner (state change) scores 0.000 on RE1-TT. LLM beats or ties every rule on 5 of 6; on HVAC it wins only with DK (0.326 vs 0.250) (p. 9).
- Retrieval-controlled pools: true cause forced into every pool, all nine baselines re-run on the same pools. LLM never worse, one tie (HVAC 0.188 = RCD). With DK it leads by +6.7 to +18.1 pp (p. 9-10).
- All-candidates pool hurts the LLM on WADI (0.410 -> 0.385) and SWaT (0.229 -> 0.210), helps on HVAC and RE1-TT (p. 10).
- Most useful finding for us: on SWaT, DK helps exactly the causes the retriever misses (0/33 -> 6/33 scenario-runs ranked first when pinned), but end to end those score zero anyway, so only DK's cost on retrieved causes shows (24/72 -> 22/72). "A component's value can thus be invisible, or even appear negative, under top@k alone" (p. 10).
- Robustness summary: Llama-3.3-70B also beats baselines on microservices but is below best baseline on SWaT; de-identification shifts top@1 by a few points; t_det shifted by +-5 min costs SWaT retrieval 17-22 pp (p. 10).

### 8. Conclusion

- Restates findings (p. 10). Limitations they list: small CPS sets, only water and building domains, multi-cause attacks scored as solved if any one cause is ranked, SWaT gains need t_det within 5 min, "the retriever's settings were fixed on the same benchmarks", DK not ingested adaptively, LLM nondeterministic (p. 10).
- Deployment advice: show a short ranked list, show per-candidate evidence, keep a human in the loop, beware automation bias (p. 10).

### Appendix A. Reproducibility (p. 15-16)

- Exact scorer formulas, prompt text, and evidence line format (example line: `3. carts_cpu | z-score=4.2 | +2s | before=0.080 -> after=0.310 (Delta=+0.230, +287.5%)`) (p. 15).
- The evidence line does not say which scorer selected the candidate (p. 15).
- The user prompt says candidates are "ranked by deviation", but they are actually in retrieval order (p. 16). A small mismatch in the prompt.
- "The prompt was fixed before evaluation and was not iterated against test outcomes" (p. 16).
- Groq API, T=1.0, max_tokens 4096, no seed, 1 call per scenario, n=3. Names outside C are dropped, missing candidates appended in retrieval order (p. 16).
- DK documents drafted from public documentation, never name a scenario's cause, not tuned on test outcomes, released (p. 16). Drafted with Anthropic's Claude (p. 17).

### Appendix B. Datasets (p. 16)

- t_det = labelled attack start (WADI, SWaT), injection time (RCAEval), or first occupied row of the fault day (HVAC). On three datasets this equals true onset: "the best case for any detector" (p. 16).
- Two unobservable causes (WADI attack 13 setpoint filtered out; SWaT attack 4 MV504 not recorded) stay as misses for all methods (p. 16).
- WADI/SWaT: 1 Hz, 30-min baseline before the attack. HVAC: baseline is a different day (so weather differs too); fault active from 00:00 but t_det at 07:00, about 7 h late (p. 16).
- RCAEval RE1: 1 s sampling, about 6-min windows each side, follows RCAEval protocol, reproduces BARO's published numbers (p. 16).

### Appendix C. Baselines (p. 16-17)

- RCD and epsilon-Diagnosis via PyRCA, unseeded single runs except HVAC. PC/FCI via causal-learn (alpha 0.05, Fisher-z), with 10 / 5 / 120 min windows. PageRank and RandomWalk only rank graph nodes; a missing cause is a miss. PYTHONHASHSEED=0 for CIRCA ties (p. 16-17).

### Appendix D. Licenses (p. 17)

- Datasets: iTrust request (WADI, SWaT), CC-BY-4.0 (HVAC), MIT (RCAEval). Models via Groq.

### Appendix E. Full grids and saturation curves (p. 17-18)

- Figure 2 and Tables 5-6 (see below).

### Appendix F. HVAC LLM scoring (p. 19)

- HVAC LLM runs actually use pools with a reserved spot for the cause (retriever finds it in 30 of 48, inserted in 18). End-to-end HVAC rows count those 18 as misses (p. 19). So the HVAC end-to-end LLM number was not produced by a pure end-to-end run.

### Appendix G. Controlled comparisons (p. 19-20)

- Checks: Retrieval@15 of the shown lists reproduces Table 1; ordering by magnitude reproduces BARO's published top@1 on RCAEval (p. 19).
- Inserted cause replaces the last candidate at a seeded random position. The LLM is position sensitive: on HVAC the inserted cause is ranked first in 5/27 (no-DK) and 7/27 (with-DK) scenario-runs when placed in the top five, and 0/27 otherwise (p. 19).
- If those position-helped hits are counted as misses, HVAC no-DK drops 0.188 -> 0.153 (below RCD 0.188); HVAC with-DK 0.326 -> 0.278; RE1-TT 0.688/0.741 -> 0.675/0.725; SWaT with-DK 0.267 -> 0.248 (p. 19). With-DK leads remain.
- Random-pool stress test (cause + K-1 random sensors): baselines beat the LLM on RE1-TT (BARO 0.912 vs 0.885), SWaT (CIRCA-FCI 0.400 vs 0.362), RE1-SS (BARO 0.928 vs 0.744). On RCAEval the random pool keeps only one metric of the faulty service, leaving little supporting evidence (p. 19).

### Appendix H. Backbone, temperature, memorisation, cost (p. 21-22)

- Llama-3.3-70B: beats best baseline on 3 microservice suites, ties on WADI, below on SWaT, not run on HVAC (p. 21).
- Temperature on WADI: top@1 0.308 (T=2) to 0.410 (T=1); results vary even at T=0 (p. 21).
- De-identification: renamed sensors and rewrote DK docs; top@1 moves by a few points either way. Anon DK helps at least as much as real DK on 4 of 6 (p. 21). This argues against memorised benchmark names.
- Cost: about 0.8k input and 1.2k output tokens per no-DK call at K=15; one call per scenario per run (p. 21). Only logged for the WADI temperature runs.

### Appendix I. Detection-timestamp sensitivity (p. 23-24)

- Shift t_det, recompute Retrieval@15. RCAEval: at most 3.2 pp change at +-1/+-2 min. SWaT: -22.2 pp (-5 min), -16.7 pp (+5 min). HVAC: -27.1 / -12.5 pp. WADI 0.0 / -12.5 pp (p. 24). HVAC and WADI changes depend on tie order (p. 23).

### Appendix J. Graph methods under other setups (p. 24-25)

- Graphs on pinned pools: still trail on CPS (p. 24).
- Global graphs from multi-day normal data: CPS best 0.214 (WADI), 0.083 (SWaT), 0.083 (HVAC). RE1-TT not run "to bound compute" (p. 24).
- Decomposition of graph failure: cause is a graph node in 71.4% (WADI), 86.1% (SWaT) but ranked first in at most 21.4% and 8.3% (p. 24). So graph failure is mostly reranking.
- RCAEval global graphs learned from concatenated baselines; joins "may introduce spurious edges" (p. 24).
- Hypothesis: CPS feedback loops and redundant sensors clash with DAG-based causal discovery at any sample size (p. 24).

### NeurIPS checklist (p. 26-33)

- Repeats claims and limitations. Compute: retriever and baselines on a CPU-only Apple Silicon laptop, minutes per dataset; FCI on RE1-TT about 2 min per fit, a few hours per suite (p. 29). No statistical significance tests beyond mean +- std over n=3 (p. 29). No new datasets released (p. 32).

## Tables and figures explained

- **Figure 1 (p. 4), viewed as image.** Diagram. Left: prior methods with "Propagation Amplification Failure" (a downstream metric has the biggest bar) and "Graph Quality Bottleneck". Middle: three retrieval signals feed candidate set C with "Retrieval@K: m* in C". Right: LLM reranker with optional domain document outputs a permutation. No numbers.
- **Table 1 (p. 7), viewed.** Retrieval@K when one budget K is shared across signals. CPS at K=15: WADI 0.64 (mag) / 0.64 (+stc); SWaT 0.53 -> 0.67; HVAC 0.35 -> 0.63. Microservices 0.98-1.00 with mag alone; +stc lowers RE1-TT to 0.91 at K=15 and 0.74 at K=5. Meaning: on CPS a third of causes never reach the reranker; on microservices the shortlist almost always has the cause, so all the remaining error is ranking. Note WADI n=14, so one scenario = 7.1 pp; many cells differ by one or two scenarios.
- **Table 2 (p. 8), viewed.** The headline decomposition. Example WADI: Retrieval@15 0.64, LLM top@1 0.333, so retrieval failure 0.36, reranking failure 0.31, Rerank@1 = 0.333/0.64 = 0.52. RE1-SS: retrieval failure 0.00, reranking failure 0.13, Rerank@1 0.87. RE1-TT: 0.09 / 0.26 / 0.72. Meaning: the same top@1 can hide very different failure shapes. On microservices, improving the retriever buys almost nothing; improve the ranker.
- **Table 3 (p. 9), viewed.** End-to-end top@1. LLM no-DK vs best baseline: WADI 0.333 vs 0.214 (+11.9 pp, about 1.7 of 14 scenarios); SWaT 0.213 vs 0.194 (+1.9 pp, under one scenario); HVAC 0.153 vs 0.146 (+0.7 pp); RE1-OB 0.875 vs 0.784 (+9.1 pp); RE1-SS 0.872 vs 0.856 (+1.6 pp, inside the 0.024 std); RE1-TT 0.653 vs 0.560 (+9.3 pp). So "matches or exceeds" is true, but on 3 of 6 suites the margin is within noise. Graph methods are weak everywhere (PageRank and RandomWalk near 0 on CPS).
- **Table 4 (p. 10), viewed.** Retrieval pinned to 1. Mean best baseline 0.483, LLM no-DK 0.543, LLM with-DK 0.598 (+11.6 pp). This is the cleanest measure of the reranker alone. All-candidates pool, no-DK: mean 0.577 vs 0.463.
- **Figure 2 (p. 18), viewed as image.** Retrieval@K vs K (0-50), each signal with its own full budget. Microservices: blue (magnitude) curve is at about 0.8-0.9 already at K=1 and hits 1.0 by K=5-10; state change stays near 0 (RE1-OB at 0, RE1-SS about 0.15, RE1-TT about 0.04). CPS: HVAC magnitude climbs slowly to about 0.6 at K=50 while onset jumps to about 0.67 by K=10; SWaT onset reaches about 0.8 by K=20, magnitude about 0.86 only at K=40; state change flattens near 0.42-0.43 on WADI and SWaT and 0.25 on HVAC. Meaning: which signal works is a property of the system.
- **Tables 5-6 (p. 18), viewed.** Full top@1/3/5/Avg@5. With DK, top@5 WADI 0.500 vs BARO 0.357; RE1-SS top@5 hits 1.000 for BARO and LLM alike. At top@5 BARO beats LLM no-DK on RE1-OB (0.976 vs 0.968) and RE1-TT (0.952 vs 0.912): the LLM gain is mostly at rank 1.
- **Tables 7-9 (p. 20), read as text.** Same-candidate controls (see 7.4). Key: stc-on-C is 0.000 top@1 on RE1-TT; on HVAC stc-on-C 0.250 beats no-DK LLM 0.188.
- **Tables 10-11 (p. 20), read as text.** Per-baseline pinned grids. CIRCA gains most from pinning on microservices (RE1-OB 0.576 -> 0.720).
- **Tables 12-14 (p. 22), read as text.** Backbone, temperature, de-identification controls (see Appendix H).
- **Table 15 (p. 24), read as text.** t_det sensitivity (see Appendix I).
- **Table 16 (p. 25), read as text.** Global-graph top@1; all at or below 0.214 on CPS.

## Key findings to cite (with page numbers)

- top@k merges retrieval failure and reranking failure; they define Retrieval@K and Rerank@k with top@k = Retrieval@K x Rerank@k (p. 1, 7).
- Magnitude-only Retrieval@15 is 0.35-0.64 on CPS vs 0.98-1.00 on microservices (p. 7).
- In 43 of 53 CPS retrieval misses, the cause's own signal does not rise (p. 7).
- BARO mis-ranks the true cause 79-100% of the time on CPS even though it scores every sensor (p. 8).
- Rerank@1 of the LLM: 0.72-0.90 on microservices, 0.24-0.52 on CPS (p. 8).
- With retrieval pinned and DK, LLM leads the best same-pool baseline by +6.7 to +18.1 pp (p. 10).
- On SWaT, DK's benefit is on retrieval-missed causes (0/33 -> 6/33) and is invisible end to end (p. 10).
- LLM reranker is sensitive to where the true cause sits in the list (5/27 or 7/27 top-1 hits in top-five slots, 0/27 otherwise, HVAC) (p. 19).
- About 0.8k input and 1.2k output tokens per call (p. 21).
- On RCAEval (which includes Sock Shop and Train Ticket), shifting t_det by up to 2 min changes Retrieval@15 by at most 3.2 pp (p. 24).

## Quotable sentences

> "it conflates two failure modes, retrieval failure, where the true cause is never considered, and reranking failure, where it is considered but ranked too low." (p. 1)

> "no reranker can recover a candidate it was never shown, yet existing evaluation collapses both stages into a single score, making it impossible to determine which stage is responsible for failure." (p. 2)

> "a hypothesis the agent never generates is a retrieval failure indistinguishable from a mis-ranked hypothesis under top@k; logging what the agent examines would give its Retrieval@K." (p. 3)

> "Current benchmarks thus evaluate how well a method ranks within a window prepared for it, not whether that window exposes the cause." (p. 5)

> "A component's value can thus be invisible, or even appear negative, under top@k alone." (p. 10)

## Methodology weaknesses and things glossed over

- **Tiny CPS samples.** WADI n=14 (13 in pinned runs), one scenario = 7.1 pp. The "+12 pp" WADI headline is under 2 scenarios. No confidence intervals or tests, only std over n=3 LLM runs (p. 7, 29). The std only captures LLM sampling noise, not scenario sampling noise.
- **Many "wins" are within noise.** RE1-SS +1.6 pp with std 0.024; HVAC +0.7 pp; SWaT +1.9 pp (p. 9). "Matches or exceeds" is accurate, but "beats" is only clear on WADI, RE1-OB, RE1-TT.
- **No held-out split.** Retriever settings (signals, thresholds 1.5, <=5 unique values, K split) were fixed on the same benchmarks they report on (p. 10). They do say the prompt was not tuned on test outcomes (p. 16).
- **Product rule needs a condition.** top@k = Retrieval@K x Rerank@k holds only if the reranker can never rank something outside C. That is true for their pipeline and for "first K items" of a single ranking. It is not true for an agent that can escape the shortlist. They do not discuss this.
- **K choice changes the split.** For single-ranking methods Retrieval@K = top@K, so the split depends on K, and K is not linked to any real budget. BARO's retrieval is discussed at K = p (p. 8) while the LLM uses K=15: the two splits are not at the same K.
- **Position bias of the LLM.** The pinned-pool result depends on where the inserted cause lands; with the position-helped hits removed, HVAC no-DK falls below RCD (0.153 vs 0.188) (p. 19). The main text says "never worse" (p. 9) and moves this to the appendix.
- **HVAC end-to-end is not a real end-to-end run.** It reuses pinned pools and re-scores (p. 19). Fine in principle, but readers of Table 3 would not guess it.
- **Prompt says "ranked by deviation" but list is in retrieval order** (p. 16). Small, but it could mislead the model.
- **DK documents written with Claude** from public docs (p. 17). No independent check that they do not hint at known attack targets. They released them and ran a de-identified version, which helps.
- **Detection time is oracle on 3 of 4 datasets** (t_det = true injection/attack start, p. 16). Real detectors are late. Their own sensitivity test shows SWaT retrieval drops 17-22 pp with a 5-min error (p. 24).
- **Multi-cause attacks scored as solved if any one cause is ranked** (p. 10). Inflates CPS scores.
- **Metrics-only.** No logs, traces or kernel events. "Retrieval is solved on microservices" is a statement about RCAEval RE1 metric faults, which they themselves say inflate the root metric by construction (p. 1). It does not say retrieval is solved for subtle microservice faults.
- **Cost reported for only one subset** (WADI temperature runs, p. 21). No latency or dollar cost.
- **Small baselines set for the LLM family.** They compare the LLM reranker to non-LLM baselines only. No other LLM-RCA system (e.g., an agent) is run, although they discuss them at length (p. 3).

## Open questions the paper leaves

- How to measure Retrieval@K for an agent that explores tools freely? They suggest logging what the agent examines (p. 3) but do not do it. We could: our agent's tool calls and the blueprints it reads are logged.
- What happens when the reranker can recover from a retrieval miss (e.g., the agent rejects the shortlist)? Their product formula breaks. Our "wrong blueprint" condition measures exactly this recovery.
- Does retrieval stay "solved" on microservices for faults that do not inflate the faulty service's own metric (lock contention, noisy neighbour, DNS delay, fd exhaustion)? Our kernel-trace problems include many of these. We can answer it.
- Does the reranker's position bias matter when the shortlist order comes from a confident upstream stage? Our selector shortlist could test this by shuffling.
- Are the gains stable with held-out tuning? They tune and test on the same data. Our frozen dev/test protocol can show this for our system.
- Is domain knowledge more useful when it is structured as a procedure (our blueprints) than as a free-text system description (their D)? Open; we could compare.

## How we can use it

- **Related-work sentence (draft):** Muhammad et al. (2026) show that top@k accuracy hides two separate failures, a candidate that is never retrieved and a candidate that is retrieved but mis-ranked, and propose Retrieval@K and Rerank@k to measure them apart. We apply the same split to agentic RCA: the selector is the retriever over blueprints, and the agent with the chosen blueprint is the reranker.
- **Method to borrow: the decomposition, mapped to our pipeline.**
  - Our "retriever" = the selector. Its candidate set C = the top-K blueprints it proposes (K=1 if it returns one).
  - Our "reranker" = the agent with the blueprint (plus the blueprint's tools), which gives the final root-cause verdict.
  - Define per run r, with true problem b*(r):
    - **Sel@K** = fraction of runs where b* is in the selector's top-K. (Their Retrieval@K.)
    - **Agent|oracle** = agent accuracy when given the correct blueprint. (Their pinned "retrieval-controlled" Table 4 setting. We already run this condition.)
    - **E2E** = end-to-end accuracy, selector then agent.
  - Error split: **selector failure = 1 - Sel@K**; **agent failure = Sel@K - E2E**; **Rerank-style rate = E2E / Sel@K** (accuracy given the right blueprint was selected).
  - Their product rule E2E = Sel@K x Agent|selected holds only if the agent cannot succeed when the selector is wrong. Our agent can (it can reject a wrong blueprint, or reach the right answer anyway). So add a third term: **recovery = P(correct | b* not selected)**, which we already estimate from the "wrong blueprint" and "no blueprint" conditions. Then E2E = Sel@K x P(correct | selected) + (1 - Sel@K) x recovery. Report all three numbers.
  - Also check the consistency: P(correct | selected, end to end) should be close to Agent|oracle. If it is lower, the selector is choosing the right blueprint on the hardest runs or passing misleading context; if higher, the selector succeeds mostly on easy runs. This is a cheap correlation check they do not do.
  - Report the split per problem family, like their per-dataset Table 2. It tells us where to spend effort (better selector vs better blueprint/tools).
- **Method to borrow: same-candidate and pinned controls.** (1) Pin the correct blueprint into the selector's shortlist and measure the agent (their Table 4). (2) Give simple rule-based rankers the same shortlist (e.g., pick by highest tool-verdict score) to show the agent adds value beyond a fixed rule (their Tables 7-9). (3) Shuffle the shortlist order to test position bias (their p. 19 finding).
- **Method to borrow: "invisible component" check.** Their SWaT DK result (p. 10) is a warning for us: a blueprint improvement can be invisible end to end if the selector rarely picks that blueprint. Always report blueprint value under pinned selection too.
- **Compare with our results:** They report Rerank@1 0.72-0.90 on RCAEval microservice metrics, including Sock Shop (RE1-SS) and Train Ticket (RE1-TT) (p. 8). Same applications as ours, different data (metrics only, RCAEval faults). We can contrast: our kernel-trace problems are closer to their CPS "quiet cause" regime, where the root's own signal does not rise.
- **Cost reference:** about 2k tokens per call, one call per scenario (p. 21). Our agent uses many tool calls; we should report per-run tokens in the same unit for contrast.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given in the brief (to verify). Directly helps the reviewer question "is a wrong answer the selector's fault or the blueprint's fault?" and "is the end-to-end number hiding a weak stage?".
- **Threats a reviewer could raise against us, based on this paper:**
  - "Your end-to-end accuracy conflates selector and agent errors." Fix: report the split above.
  - "Your controlled programs and injected faults pre-package the cause (known fault window, strong signal)." Their p. 1 and p. 5 argument applies to any injected-fault benchmark, ours included. We should state how our analysis window is chosen and whether the agent is told the fault time.
  - "Detection time is oracle." If our runs give the agent the injection time, say so and test sensitivity (their Table 15).
  - "Tuned on the test set." Our frozen dev/test protocol answers this; they lack it.
  - "LLM nondeterminism with few repeats." They use n=3; we should use at least that and report std.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: the paper explicitly says agent systems have an unmeasured candidate set and that logging what the agent examines would give Retrieval@K (p. 3). Our selector + blueprint design makes that candidate set explicit, so we can measure it. This is a real, direct link.
- Kernel tracing: they cite KAT, which pairs a kernel-trace anomaly detector (retrieval) with an LLM analyzer (reranking) and never scores the two apart (p. 3). The paper itself uses no kernel traces.
- Observability data: metrics only. Their "quiet cause" CPS regime (cause's own metric does not rise, p. 7) resembles our kernel-level problems (lock waits, scheduling delay, cgroup throttling), where service KPIs may not show the root. This is an argument for why kernel traces are needed, but it is our inference, not their claim.
- Sock Shop and Train Ticket appear in their benchmark (RCAEval RE1-SS, RE1-TT, p. 6). Same applications as ours.

## To verify

- Final proceedings page numbers and DOI (NeurIPS 2026 Evaluations and Datasets track).
- Whether "Barrière" is spelled with the grave accent in the final version (as printed on p. 1).
- PLAN.md weakness ids this helps with (not given in the brief).
- RCAEval RE1 fault types (the paper only says "e.g., CPU overload", p. 1); check the RCAEval paper before claiming anything about which fault types RE1 contains.

## Terms

- Root cause analysis (RCA): finding which component or metric started a failure.
- top@k: the share of cases where the true cause appears in the first k items of a method's ranked list.
- Avg@5: the mean of top@1 through top@5.
- Retrieval@K: the share of cases where the true cause is inside the candidate shortlist of size K.
- Rerank@k: among cases where the cause is in the shortlist, the share where it is ranked in the first k.
- Retrieval failure: the true cause never made it into the shortlist, so no ranker can find it.
- Reranking failure: the true cause was in the shortlist but was ranked too low.
- Listwise reranking: giving a model the whole short list at once and asking for an ordering, instead of scoring items one by one.
- Cyber-physical system (CPS): an industrial system where software controls physical equipment such as pumps, valves and air dampers.
- Actuator: a device that acts on the physical process, like a valve or pump, often with on/off states.
- Setpoint: the target value a control loop tries to hold.
- Detection timestamp (t_det): the time a fault is first detected; it splits the data into a baseline window and a fault window.
- Detection lag: the delay between when a component truly goes wrong and when its signal is flagged.
- RobustScaler z-score: a deviation score that uses the median and interquartile range, so outliers in the baseline affect it less.
- PC / FCI: standard algorithms that learn a causal graph from data using conditional independence tests.
- PageRank / random walk with restart: graph scoring methods that rank nodes by how often a walk over the graph visits them.
- CIRCA: an RCA method that tests each metric against a causal graph with regression-based hypothesis tests.
- BARO: a statistical RCA baseline that ranks metrics by robust (median/IQR) deviation from normal.
- Borda fusion: combining several rankings by adding up the rank positions each item gets.
- Domain-knowledge document (D): a short free-text description of the system's parts and how faults spread, given to the LLM.
- De-identification control: renaming sensors and documents so the model cannot rely on memorised benchmark names.
- Position bias: an LLM tends to prefer items based on where they appear in the list, not only on their content.
