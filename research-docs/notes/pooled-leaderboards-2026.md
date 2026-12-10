# Pooled Leaderboards Hide System-Specific Winners (RCA benchmark reporting audit)

## Citation

- **APA:** Hu, L., Liu, T., & Fu, Y. (2026). Pooled leaderboards hide system-specific winners: A reporting-protocol audit of offline root-cause analysis benchmarks. *arXiv preprint* arXiv:2606.29159v1.
- **In-text:** (Hu et al., 2026)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2026_Pooled-Leaderboards-Hide-System-Specific-Winners-A-Reporting-Protocol.pdf`
- **Version:** Preprint (arXiv:2606.29159v1 [cs.AI], 28 Jun 2026, p. 1; page footer says "Preprint."). Not peer reviewed as far as the PDF shows. The artifact link is an anonymous 4open.science link (p. 17), so it was likely prepared for a double-blind venue. Page numbers may differ in any published version.
- **Cite key:** hu2026pooled

```bibtex
@misc{hu2026pooled,
  author  = {Hu, Lining and Liu, Ting and Fu, Yuzhuo},
  title   = {Pooled Leaderboards Hide System-Specific Winners: A Reporting-Protocol Audit of Offline Root-Cause Analysis Benchmarks},
  year    = {2026},
  eprint  = {2606.29159},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  note    = {Preprint, v1}
}
```

## Why it matters for our paper (2–4 lines)

It gives a ready argument and a ready protocol for reporting our results per environment (Sock Shop, Train Ticket, v4 controlled programs) and not only as one pooled number. It shows that in RCA benchmarks the "winner" flips between subsystems, including on Sock Shop and Train Ticket. Use it in the evaluation method (how we report) and in threats to validity (a reviewer may ask whether our pooled scores hide per-environment losses).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical audit / evaluation-methodology paper, with a small tool (320-line audit module) |
| Data source | Three public offline RCA benchmarks: OpenRCA, RCAEval, PetShop (p. 1, p. 4) |
| Scope (country, system, domain) | Microservice RCA on metrics (KPI time series). 11 subsystems: OpenRCA Bank, Market-1, Market-2, Telecom; RCAEval Online-Boutique, Sock-Shop, Train-Ticket; PetShop High-Traffic, Low-Traffic, Temporal-1, Temporal-2 (p. 4) |
| Period | Public benchmark releases as of 2026 (exact release versions not given) |
| Sample size (N, unit) | 778 matched scoring units (fault cases) across 11 subsystems; per-subsystem n ranges from 8 to 136 (p. 12) |
| Main method | Paired per-subsystem effects, random-effects meta-analysis (Paule-Mandel tau², HKSJ CI, IntHout prediction interval), leave-one-system-out (LOSO) selection regret, case-level method-by-system interaction tests (fractional logit LRT) (p. 5) |
| Evaluation (metric, baseline) | acc@1 (top-1 accuracy; partial credit on OpenRCA). Methods: BARO, CD-1min adapter, max-|Z|, alert-count. CIRCA and a causal-guided adapter only as diagnostics (p. 4-5) |
| Main finding (one line, with number) | All 6 method pairs change sign across subsystems; every 95% prediction interval crosses zero; pooled LOSO choice picks the worse method on up to 5 of 11 subsystems, with regret up to 24.8 pp on RCAEval/Sock-Shop (p. 1) |

## Section-by-section notes

### Abstract

- RCA benchmarks rank methods by one pooled top-1 accuracy over many subsystems. Engineers then read the pooled winner as "best for my system". The paper tests whether that reading holds (p. 1).
- 3 benchmark families, 11 subsystems, 778 matched scoring units. Four methods have full coverage: BARO, CD-1min adapter, max-|Z|, alert-count (p. 1).
- All six pairs show effects of both signs. Every 95% prediction interval crosses zero. Interaction tests reject exchangeability in 5 of 6 pairs. LOSO selection picks the lower-scoring method on up to 5 of 11 held-out subsystems. Regret reaches 24.8 pp on RCAEval / Sock-Shop (p. 1).
- They release a 320-line audit module that takes a matched score table and recomputes the checks (p. 1).

### 1. Introduction

- Core idea: an "estimand mismatch". The pooled score answers "how good on average across the suite". An engineer asks "which method for my service graph, telemetry and fault mix". These agree only when method differences are stable across subsystems (p. 1).
- They say the pooled score is still a correct suite average. It just does not answer the per-subsystem question (p. 1).
- Full-coverage rule: a method is only compared if it has a score on all 778 cases, so missing cases cannot drive the comparison (p. 1).
- Figure 1 (p. 2): BARO loses pooled to max-|Z| (0.246 vs 0.365) but wins on Bank, High-Traffic, Online-Boutique. BARO wins pooled against alert-count (0.246 vs 0.224) but loses on Market-1, Telecom, Sock-Shop, Train-Ticket. The two sets of "reversal" subsystems do not overlap. Their argument: if a fixed group of hard systems caused this, the same names would repeat (p. 2).

### 2. Related Work

- Draws from ML benchmark critiques: Bowman and Dahl 2021, BIG-bench (Srivastava et al. 2023), CheckList, "benchmark lottery" (Dehghani et al. 2021), HELM (p. 3).
- RCA methods and benchmarks: BARO (Bayesian online change-point on KPIs), CIRCA (causal graph), RCAEval (packages eight methods), OpenRCA (LLM-agent RCA suite with partial credit), PetShop (four traffic scenarios). Their headline reporting is "typically pooled across systems" (p. 3).
- Closed-loop agent benchmarks (AIOpsLab, ITBench, Cloud-OpsBench, LEMMA-RCA) are out of scope (p. 3).
- Difference from Fang et al. (FSE 2026): that paper shows a simple rule-based heuristic (SimpleRCA) nearly matches state of the art, i.e. benchmarks are too easy. This paper holds difficulty fixed and asks if pooled reporting supports per-subsystem choice (p. 3).
- Meta-analysis tools: Cochran's Q, DerSimonian-Laird, Paule-Mandel tau², Hartung-Knapp / Sidik-Jonkman small-sample CI, IntHout prediction interval, Papke-Wooldridge fractional logit for partial credit. The PM + HKSJ + IntHout combo is chosen as conservative for k < 25; they have k = 11 (p. 3).

### 3. Benchmark Landscape and Audit Scope

- The audit needs matched per-case scoring: same fault case, same subsystem, same ground truth, scored under every method (p. 3).
- Four modes of RCA evaluation (p. 3-4):
  - (a) standardized offline benchmarks with matched scoring: OpenRCA, RCAEval, PetShop. Only this mode is audited.
  - (b) ad-hoc single-system testbeds (Sock Shop, Online Boutique, Train Ticket) used outside a standard harness.
  - (c) AIOps Challenge family with year-specific protocols.
  - (d) closed-loop agentic benchmarks (AIOpsLab, ITBench, Cloud-OpsBench, LEMMA-RCA).
- Claims apply only to mode (a) at current releases (p. 4).
- Note for us: our own evaluation is closest to (b) by their labels (our own testbeds), but it has matched per-case scoring across conditions, which is what their audit needs.

### 4. Audit Protocol

#### 4.1 Methods and comparators (p. 4)

- BARO: reference implementation as packaged in RCAEval.
- CD-1min: the authors' own deterministic adapter on their OpenRCA pipeline. Resample to 1 min, z-score each metric over the case window, keep metrics whose percent change and |Z| pass fixed thresholds, rank services by the largest percent change. Same rule on all benchmarks, no tuning.
- max-|Z|: z-score each metric against the pre-injection interval [0, t0), pick the metric with the largest |Z| in the post-injection window [t0, t1], map it to a service. No tuning.
- alert-count: count metrics per service with post-injection |Z| > 3; pick the service with the most alerts; alphabetical tie-break.
- The two simple rules are "reporting probes", not new RCA algorithms (p. 4).
- Scoring: OpenRCA keeps partial credit acc@1 in {0, 1/4, 1/3, 1/2, 2/3, 3/4, 1}; RCAEval and PetShop use strict 0/1 (p. 4).

#### Full-coverage inclusion criterion (p. 4-5, Table 1)

- Only methods with outputs on all 11 subsystems and all 778 cases enter. Rule applied before reading any pairwise result (p. 5).
- CIRCA fails (timeouts, "modal-output collapse" off its native benchmark). The causal-guided adapter is only tested in a limited way outside OpenRCA (p. 5).

#### Diagnostics and estimands (p. 5)

- Per-subsystem paired effect: Delta_s = mean over cases of (score_A minus score_B) on subsystem s.
- Sampling variance v_s = Var(d)/n_s; 95% paired-bootstrap CI with 5,000 resamples, seed 42.
- Random-effects meta-analysis with PM tau², HKSJ CI, and 95% prediction interval Delta_RE ± t_{k-2, 0.975} sqrt(tau² + SE²).
- LOSO regret: pool over ten systems, pick the pooled winner, score that choice on the held-out system. Regret = best on held-out minus chosen on held-out.
- Interaction test: likelihood-ratio test of fractional-logit models with and without method-by-system terms, cluster-robust SE by case ID.
- They say these are reported alongside pooled accuracy, not as replacements (p. 5).

#### Robustness and reproducibility (p. 5)

- LOSO, leave-one-family-out, leave-2-systems-out, mean/median/n-weighted/trimmed pooling, fractional-logit variants, PetShop label canonicalization, PetShop temporal removal, CD-1min threshold sweeps.
- Seed 42 everywhere. Artifact has per-case score CSVs, scripts, the audit module, and a verification harness that maps each printed number to its source file.

### 5. Results

#### 5.1 All full-coverage pairs show subsystem-level reversals (p. 6-7)

- Every pair has at least one positive and one negative subsystem effect (Figure 2, Table 2).
- I² ranges from 67.0% to 92.7%. Every 95% PI includes zero (p. 7).
- Strongest: BARO vs CD-1min, I² 92.7%, PI [-54.9, +41.6] pp, 4/11 LOSO reversals (p. 7).
- Simplest pair max-|Z| vs alert-count still has both signs and one reversal (p. 7). My check: that "both signs" rests on one cell, Bank at -0.5 pp, which is a near-tie (see weaknesses).

#### 5.2 Pooled selection incurs subsystem-level regret (p. 7-8)

- vs max-|Z|: reversals on OpenRCA/Bank, PetShop/High-Traffic, RCAEval/Online-Boutique. Mean regret 1.15 pp, worst 7.69 pp on High-Traffic (p. 8).
- vs alert-count: reversals on Market-1, Telecom, Sock-Shop, Train-Ticket. Mean regret 3.10 pp, worst 24.80 pp on Sock-Shop (p. 8).
- Across all six pairs, at least one reversal each, up to 5/11 for max-|Z| vs CD-1min (p. 8).
- They state these are counts in the audited sample, not a population reversal rate (p. 8). Good honest framing.

#### 5.3 Interaction tests (p. 8)

- Four-method omnibus method-by-system LRT = 114.36, df 30, p < 10^-10. Method-by-family LRT = 36.98, df 6, p = 1.78 × 10^-6.
- 5 of 6 pairwise tests significant at 0.05. The exception, max-|Z| vs CD-1min (p = 0.067), still has both signs and 5/11 LOSO reversals.

#### 5.4 Within-OpenRCA checks (p. 8)

- To rule out "it is only protocol differences between benchmark families", they look inside OpenRCA alone. Three pairs flip sign between {Bank, Telecom} and {Market-1, Market-2} (Table 9).
- A difficulty proxy (per-case mean anomalous_metric_count, with method interactions) absorbs about 61% of the residual LRT (143.85 to 56.63), but the remainder is still significant (p = 4.5 × 10^-7). So part of "system identity" is really "how many metrics went anomalous", but not all.

#### 5.5 Robustness and boundary diagnostics (p. 8)

- Deleting one system, one family, two systems, or changing the pooling rule all leave large heterogeneity and PIs crossing zero for the BARO-centered pairs.
- LOFO is treated as a boundary analysis because there are only 3 families (p. 8).
- CIRCA collapse is documented separately (Appendix F).

### 6. Discussion, Limitations, and Recommendations (p. 8-9)

- Interpretation: pooled accuracy is a valid suite average; the problem is the inference readers draw from it (p. 8).
- They note an independent audit (Fang et al. 2026) reports comparable absolute BARO Top-1 numbers on a related RCAEval release, as a sanity check of their BARO scores (p. 9).
- Main limitation (their words, "structural"): 11 subsystems sit in 3 families, so the effective independent units are closer to 3 than 11. LOFO keeps I² ≥ 61.7% but this is well below full-suite values. The 3 families are a convenience sample (p. 9).
- Comparators are narrow: max-|Z| and alert-count scan all metric columns, while published methods may filter metrics or candidate sets (p. 9).
- Score scale mixes partial credit and strict 0/1; signs are meaningful, magnitudes are not comparable across families (p. 9).
- Recommendations (p. 9): report per-subsystem Delta_s with paired-bootstrap CIs next to any pooled number, plus Q, I², tau², and a 95% PI. A state-of-the-art claim should say whether the ranking is stable, otherwise phrase it as "best-performing on X of Y audited subsystems". Readers should treat a pooled number as a benchmark-level average only.

### 7. Conclusion (p. 9)

- Restates findings. Future work: apply the audit to closed-loop agentic benchmarks once they expose matched per-case outputs (p. 9).

### Appendix A: Per-system audit ledger (p. 12, Table 4)

- Gives n, per-method acc@1, Delta_s with CIs, and LOSO pooled vs actual per subsystem. Key rows listed under Tables below.

### Appendix B: Interaction-test variants (p. 12, Table 5)

- For BARO vs max-|Z|: fractional GLM LRT 37.18 (df 10, p 5.3 × 10^-5), Firth penalized p 2.1 × 10^-5, L2-regularized LRT 35.79, dropping the quasi-separated cell LRT 38.31. For BARO vs alert-count: LRT 54.51, p 3.9 × 10^-8. All reject at p < 10^-3 (p. 12). So the result does not depend on how separation is handled.

### Appendix C: Four-method interaction tests (p. 13, Table 6)

- Pairwise LRTs: BARO vs CD-1min 66.55 (p 2.04 × 10^-10), max-|Z| vs alert-count 26.27 (p 0.003), alert-count vs CD-1min 28.03 (p 0.002), max-|Z| vs CD-1min 17.35 (p 0.067, n.s.) (p. 13).

### Appendix D: Inclusion ledger (p. 13, Table 7)

- CIRCA: RCAEval Train-Ticket did not finish; PetShop temporal subsystems did not finish. Causal-guided adapter: only limited tests outside OpenRCA (p. 13).

### Appendix E: LOSO regret side by side (p. 14, Table 8)

- Reversal rate 3/11 = 27.27% (vs max-|Z|) and 4/11 = 36.36% (vs alert-count) (p. 14).

### Appendix F: CIRCA collapse (p. 13, Figure 4 p. 15)

- CIRCA outputs one modal answer for ≥95% of cases on 9 of 11 non-native subsystems. A schema-repair adapter for OpenRCA's double-underscore metric names drops modal frequency to 15-25% (figure shows 9.7-25.0%), but acc@1 stays at 5-13% (p. 13, p. 15).
- Only non-collapsed off-OpenRCA result: its native RCAEval/Online-Boutique, modal 50.4%, acc@1 25.6%. Train-Ticket PC skeleton step had an ETA over 13 days (p. 13).
- Lesson: a method can "fail" on a new system because of parsing of metric names, not because of the algorithm.

### Appendix G: Within-OpenRCA reversals (p. 14, Table 9 p. 16)

- Panel A: e.g., BARO vs causal-guided +3.2 on Bank, -10.4 on Market-1, -8.7 on Market-2 (p. 16).
- Panel B: Y vs X (structure × method) LRT 17.92, df 3, p 4.6 × 10^-4: method effects depend on difficulty. Z vs Y residual 56.63, df 14, p 4.5 × 10^-7 (p. 16). Caption says about 60% explained, 40% "residual system identity" (p. 16).

### Appendix H: Metric-column schema notes (p. 14)

- OpenRCA uses `<component>__<metric_group>_<...>`, RCAEval `<service>_<metric>`, PetShop dotted Prometheus names. The audited CIRCA assumes single underscores (p. 14).

### Appendix I: Forest-plot data (p. 14)

- Only in the artifact; not shown in the paper. So no forest plot appears in the PDF.

### Appendix J: Robustness checks (p. 14-15)

- LOSO: I² in [0.822, 0.890] (max-|Z|) and [0.770, 0.866] (alert-count), PI includes zero in 11/11 (p. 14).
- LOFO: I² in [0.617, 0.918] and [0.609, 0.899]; PI includes zero in 4/4 (p. 15).
- LKSO k = 2: 55 sub-samples, none drop I² below "substantial" or move PI off zero (p. 15).
- Alternative pooling rules keep the same reversal sets (p. 15).
- Case-level bootstrap: for every reversal subsystem, the probability that the actual winner stays the winner under resampling exceeds 0.85 (p. 15-16).
- Table 10 (p. 16): at family level, BARO-centered pairs have 0/3 LOFO reversals. Between-family share of variance ranges 16.8% to 83.2%. So for the BARO pairs most variation is within families, not between them.
- Table 11 (p. 16): removing PetShop temporal systems or canonicalizing labels keeps both signs and PIs on zero for CD-1min pairs. CD-1min threshold sweeps change macro acc@1 only from 31.5 to 34.5 on 7 systems.

### Appendix K: Within-OpenRCA 3-method exploratory (p. 16-17)

- Omnibus 6-df test p = 0.25 on 335 cases (not significant). Post-hoc follow-ups reject at 0.05. They label these post-hoc and exclude them from claims (p. 17). Honest, but it shows that within one family with few cases the signal is weak.

### Appendix L: Alert-count threshold sensitivity (p. 17)

- Thresholds 2.5, 3, 3.5 give the same reversal set. On OpenRCA Delta_s is identical across thresholds; on PetShop and RCAEval shifts are 0.8 to 11.6 pp, mostly from RCAEval/Sock-Shop (p. 17).
- Legacy zbase on OpenRCA agrees in sign with max-|Z| on 3 of 4 subsystems, disagrees on Bank ("the 10.3 pp divergence noted in Section 5.5") (p. 17). Section 5.5 does not mention this number; dangling reference.

### Appendix M: Formal comparator definitions (p. 17)

- Same as 4.1 with notation. Both comparators are about 40 lines of code (p. 17).

### Appendix N: Reproduction package (p. 17-18)

- Anonymous artifact link; audit module, comparators, per-case CSVs, verification harness. Python 3.12, statsmodels 0.14. Full audit runs in about two CPU-minutes on a four-core laptop, no GPU (p. 18). Apache 2.0. Only derived per-case score CSVs are redistributed (p. 18).

## Tables and figures explained

All four figures were viewed as rendered page images (pages 2, 6, 7, 15). Tables were read from extracted text (Tables 2, 3 also seen in images).

- **Figure 1 (p. 2).** Left: pooled top-1, max-|Z| 0.365 vs BARO 0.246 (n = 778); BARO 0.246 vs alert-count 0.224. Right: per-subsystem Delta (BARO minus comparator). Biggest bars are on RCAEval Sock-Shop (-34.4 vs max-|Z|, -24.8 vs alert-count) and Train-Ticket (-30.4 vs max-|Z|). Meaning: an 11.9 pp pooled gap and a 2.2 pp pooled gap both hide per-system swings of up to about 30 pp. The 2.2 pp BARO "win" over alert-count is mostly carried by Online-Boutique (+29.6) and PetShop. I checked: weighting Table 4 accuracies by n reproduces 0.246 and 0.365.
- **Figure 2 (p. 6).** 6 pairs × 11 subsystems heatmap of Delta_s, asterisk = bootstrap CI excludes zero; |Delta| < 5 shown near white. Strongest cells: BARO vs CD-1min on Sock-Shop -51.2*; max-|Z| vs alert-count on Temporal-1 +37.5 (n = 8, no asterisk). Meaning: the large effects cluster on RCAEval columns. Many PetShop cells are large but have no asterisk because n = 8 or 26.
- **Table 2 (p. 6).** Sign counts, I², 95% PI. I² 67% to 93% means most of the spread in Delta_s across systems is real between-system difference, not sampling noise. A PI like [-38.1, +19.9] pp for BARO vs max-|Z| means on a new subsystem the gap could plausibly be anywhere from BARO 38 pp worse to 20 pp better. Exception to read carefully: max-|Z| vs alert-count, 10/1/0, PI [-9.6, +35.3]: max-|Z| is almost always better; the single negative is -0.5 pp.
- **Figure 3 (p. 7) and Table 3 (p. 7).** LOSO regret bars. Panel A max 7.69 (High-Traffic), Panel B max 24.80 (Sock-Shop). Table 3 mean regret 0.04 to 4.72 pp, max 0.49 to 24.80 pp. Meaning: on average the cost of trusting the pooled winner is small (a few pp), but the worst case on one system is large. For the max-|Z| vs alert-count pair the cost is basically zero (0.04 mean, 0.49 max).
- **Table 4 (p. 12).** Per-system n and acc@1. Examples: RCAEval Sock-Shop n = 125, BARO 0.200, max-|Z| 0.544, alert-count 0.448. Train-Ticket n = 125, BARO 0.160, max-|Z| 0.464. Online-Boutique BARO 0.728, max-|Z| 0.712. PetShop Temporal-1/2 n = 8 each. Meaning: a 40-line z-score rule beats BARO by 34 pp on Sock Shop. Also absolute accuracy on OpenRCA is very low for all methods (4-23%).
- **Tables 5, 6 (p. 12-13).** Interaction tests robust to model choice. Read as: "method × system interaction exists", not as effect sizes.
- **Table 8 (p. 14).** Per-system LOSO choice and regret; source of the disjoint reversal sets.
- **Figure 4 (p. 15).** CIRCA modal frequency 100% on 10 of 10 run non-native cells pre-adapter (Online-Boutique 50.4%); after the adapter on OpenRCA modal frequency 9.7-25.0% and acc@1 5.0-12.9%. Meaning: CIRCA is not a usable comparator off its home benchmark in this setup.
- **Table 9 (p. 16).** Within-OpenRCA flips and the 61% absorption by anomalous-metric count.
- **Table 10 (p. 16).** LOFO; BARO pairs have 0/3 family-level reversals, CD-1min pairs 2/3.
- **Table 11 (p. 16).** CD-1min robustness; macro acc@1 31.5-34.5 across five threshold configs on 7 systems.

## Key findings to cite (with page numbers)

- On 11 subsystems and 778 matched cases, every one of 6 method pairs has subsystem effects of both signs, and every random-effects 95% PI crosses zero (p. 1, p. 6).
- I² ranges from 67.0% to 92.7% across the six pairs (p. 7).
- Pooled leave-one-system-out selection picks the lower-scoring method on up to 5 of 11 held-out subsystems (p. 1, p. 8).
- Worst-case regret is 24.80 pp on RCAEval / Sock-Shop (BARO vs alert-count) (p. 7, p. 14).
- On RCAEval Sock-Shop, BARO scores 0.200 acc@1 while max-|Z| scores 0.544 (p. 12).
- Method-by-system interaction LRT = 114.36, df = 30, p < 10^-10 (p. 8).
- A difficulty proxy (anomalous-metric count) explains about 61% of within-OpenRCA system heterogeneity; the rest stays significant (p. 8, p. 16).
- The two BARO comparisons have disjoint sets of reversal subsystems, so reversals are not caused by a fixed group of hard systems (p. 2, p. 14).

## Quotable sentences

> "When method differences vary by subsystem, the pooled score is still a correct suite average—but it no longer tells an engineer which method to pick for one subsystem." (p. 1)

> "Benchmark users and reviewers should read a single pooled number as a benchmark-level average, not as evidence for subsystem-level method superiority." (p. 9)

> "A pooled state-of-the-art claim should also state whether the ranking is stable across audited subsystems; when it is not, the claim should be qualified with subsystem-level information, such as 'best-performing on X of Y audited subsystems.'" (p. 9)

> "11 audited subsystems cluster within 3 benchmark families, so the effective independent-unit count is closer to three than to eleven." (p. 9)

## Methodology weaknesses and things glossed over

- **Weak "both signs" claims.** The rule "every pair has both signs" counts any sign. For max-|Z| vs alert-count, the only negative is -0.5 pp on Bank, a near-tie that their own figure shades white (p. 6). Its LOSO regret is 0.49 pp (p. 14). A threshold (e.g. |Delta| ≥ 5 pp, or CI excluding zero) would be fairer. The headline "all six pairs reverse" is softer than it sounds.
- **Tiny subsystems.** PetShop Temporal-1 and Temporal-2 have n = 8 each (p. 12). A single case moves acc@1 by 12.5 pp. Several "reversals" and large Deltas rest on these.
- **Effective k ≈ 3.** The authors admit it (p. 9), but the I² and PI are still computed with k = 11 as if independent. The prediction intervals assume subsystems are exchangeable draws, which they are not.
- **Weak methods only.** The audited set has one published method (BARO) plus the authors' own adapter and two 40-line heuristics. No LLM-agent method and no strong causal method meet the coverage rule. The paper is about RCA leaderboards, yet it does not audit any actual leaderboard entries from OpenRCA (which is an LLM-agent benchmark). Whether strong methods also flip is not shown.
- **Low absolute accuracy.** On OpenRCA all methods are at 4-23% acc@1 (p. 12). Flips between two near-failing methods are less interesting for practice.
- **Oracle injection time.** max-|Z| and alert-count use the known injection time t0 to set baseline and window (p. 4, p. 17). Fine for a probe, but the comparators get information a deployed method would not have. They say the same window is used by all methods (p. 17), but not how BARO uses it.
- **Mixed score scales.** Partial credit on OpenRCA and 0/1 elsewhere enter one meta-analysis (p. 9). They say only signs are comparable, but I² and PIs pool magnitudes anyway.
- **Regret direction only.** LOSO only asks which of two methods to pick. It does not ask whether a per-system choice from small n would itself be stable; selecting per system from 8 cases could do worse than pooled. Case-level bootstrap > 0.85 (p. 15-16) covers this partly, only for the reversal subsystems.
- **Dangling reference.** Appendix L cites "the 10.3 pp divergence noted in Section 5.5" (p. 17), but Section 5.5 has no such number. Appendix K is titled "(F6-C)", an internal label (p. 16). Minor signs of a rushed draft.
- **Release versions not given.** No exact version or commit of OpenRCA, RCAEval, PetShop is named in the PDF; "current public releases" (p. 4) will drift.
- **CIRCA exclusion.** CIRCA fails mainly because of metric-name parsing and timeouts (p. 13). This is an adapter problem, so its exclusion is fair, but it also shows how fragile cross-benchmark comparisons are.

## Open questions the paper leaves

- Do LLM-agent RCA methods also flip rankings across systems? — Yes, we could partly answer: we have the same agent under correct / wrong / no blueprint and the selector, on matched runs across Sock Shop, Train Ticket and v4 programs.
- Does the instability hold for closed-loop agentic benchmarks? (p. 9) — Not directly; our setup is offline on recorded traces.
- What system properties explain the flips beyond anomalous-metric count? — We could test whether problem family (CPU, I/O, lock, network) explains more than environment, since we have per-problem labels.
- How many cases per subsystem are needed before per-system choice beats pooled choice? — Not answered; our per-problem run counts are also small, so we share the issue.
- Do kernel-trace modalities show the same heterogeneity as metrics? — Not addressed; only metrics are used. Our data is kernel traces.

## How we can use it

- **Related-work sentence (draft):** "Pooled RCA accuracy can hide system-specific winners: on three public benchmarks, method rankings reversed across subsystems for every audited pair, with up to 24.8 pp regret on Sock Shop when the pooled winner was applied to a held-out system (Hu et al., 2026). We therefore report every result per environment as well as pooled."
- **Method to borrow:**
  - Report per-environment (Sock Shop, Train Ticket, v4 per language) paired deltas with paired-bootstrap 95% CIs next to every pooled number (e.g. agent with blueprint minus agent without; model A minus model B; selector vs oracle blueprint).
  - Phrase claims as "better on X of Y environments / problem families".
  - LOSO regret over environments or over problem families: pick the winning condition from the others, check it on the held-out one.
  - Full-coverage rule: only compare conditions that have a score on every run in the test set. Drop or flag runs where a condition timed out, so missing cases do not drive comparisons.
  - Their audit module (Apache 2.0) could be run on our per-run score table if the artifact is reachable.
  - Caution: with only 2-3 environments a random-effects PI is meaningless (they warn k ≈ 3 is already weak, p. 9). Use per-environment tables and per-problem-family units instead; problems (79) give a larger k.
- **Compare with our results:** they show simple z-score rules beat BARO on RCAEval Sock-Shop (0.544 vs 0.200) and Train-Ticket (0.464 vs 0.160) (p. 12). This supports our tools-only sweep as a strong, honest baseline: simple rule-based checks are not weak on these apps. Their data is metrics only; ours is kernel traces, so numbers are not directly comparable.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer could say "your pooled accuracy over 79 problems is driven by the v4 controlled programs (easy) and hides weaker Sock Shop / Train Ticket results". This paper is the citation for why we report per environment and LOSO across environments. PLAN.md ids: to verify (not checked in this reading).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on evaluation reporting for RCA on Sock Shop and Train Ticket, the same two apps we use. It shows these two systems are where method rankings flip the most (largest Deltas and the 24.8 pp regret, p. 7, p. 12).
- Modality: metrics (KPI time series) only. No kernel traces, logs or app traces are used. No expert-knowledge encoding (no SOPs, runbooks or blueprints); it is purely about how scores are reported.
- Agentic RCA: closed-loop agentic benchmarks are explicitly out of scope (p. 4); they name it as future work (p. 9). Our offline agent evaluation with matched runs fits their protocol's input requirements, so we could be one of the first to apply this audit to an LLM-agent RCA method.

## To verify

- Publication venue (if any) beyond arXiv v1; the PDF only says "Preprint."
- Whether the anonymous artifact (https://anonymous.4open.science/r/rca-leaderboard-audit-artifact-1FC2, p. 17) is still reachable and contains the 320-line module.
- Exact release versions of OpenRCA, RCAEval and PetShop used (not stated in the PDF).
- The "10.3 pp divergence" cited in Appendix L (p. 17) does not appear in Section 5.5.
- Which PLAN.md reviewer/threat ids this maps to.

## Terms

- Pooled score: one number averaged over all cases from all systems in a benchmark.
- Subsystem: one application or scenario inside a benchmark (e.g. Sock Shop inside RCAEval).
- acc@1 (top-1 accuracy): share of cases where the method's first-ranked root cause is correct.
- Partial credit scoring: a case can score a fraction (e.g. 1/2) when the answer is partly right, as in OpenRCA.
- Matched scoring unit: one fault case scored under every compared method, so methods are compared on identical cases.
- Paired effect (Delta_s): the average per-case score difference between two methods on one subsystem.
- Paired bootstrap CI: a confidence interval made by resampling cases with replacement, keeping both methods' scores for each case together.
- Random-effects meta-analysis: a way to combine per-system effects that assumes the true effect itself differs between systems.
- tau² (tau squared): the estimated variance of the true effect across systems.
- I²: the share of observed spread across systems that is real difference and not sampling noise (0-100%).
- Cochran's Q: a test of whether effects differ across systems more than chance allows.
- Prediction interval (PI): the range where the effect on a new, unseen system would likely fall; wider than a confidence interval.
- Paule-Mandel estimator: an iterative method to estimate tau², preferred when there are few systems.
- Hartung-Knapp-Sidik-Jonkman (HKSJ): a correction that widens the confidence interval when few systems are combined.
- Leave-one-system-out (LOSO) regret: pick the winner using all other systems, then measure how much worse that pick is on the held-out system than its best method.
- Selection reversal: a held-out system where the pooled pick is not the better method there.
- Exchangeability: the assumption that method differences are the same across systems, so systems can be swapped without changing conclusions.
- Method-by-system interaction test: a statistical test of whether the gap between methods depends on the system.
- Fractional logit (Papke-Wooldridge): a regression model for outcomes between 0 and 1, used here for partial-credit scores.
- Likelihood-ratio test (LRT): compares how well two nested models fit to decide if the extra terms matter.
- Full-coverage inclusion criterion: a method is compared only if it produced a score on every case.
- Modal-output collapse: a method outputs the same answer for almost every case, a sign it is broken on that data.
- BARO: an RCA method that finds change points in metrics with a Bayesian online change-point model.
- CIRCA: an RCA method that builds a causal graph of metrics and tests hypotheses on it.
- max-|Z| comparator: a simple rule that blames the service owning the metric with the largest z-score after the fault starts.
- Alert-count comparator: a simple rule that blames the service with the most metrics above |z| > 3 after the fault starts.
- Leave-one-family-out (LOFO): repeat the analysis after removing a whole benchmark family to see if results depend on it.
