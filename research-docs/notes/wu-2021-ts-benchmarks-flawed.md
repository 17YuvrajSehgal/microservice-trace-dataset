# Time series anomaly detection benchmarks are flawed (Wu & Keogh)

## Citation

- **APA:** Wu, R., & Keogh, E. J. (2021). Current time series anomaly detection benchmarks are flawed and are creating the illusion of progress. {Venue not printed on this PDF; to verify}.
- **In-text:** (Wu & Keogh, 2021)
- **PDF:** `research-docs/papers/claude-recommendations/2021_Current-Time-Series-Anomaly-Detection-Benchmarks-are-Flawed-and-are-Cr.pdf`
- **Version:** Preprint-style manuscript, 9 pages, IEEE journal template. No venue, volume, date or DOI is printed. The newest reference is dated June 2021 (ref [23], p. 9), so this copy is from mid-2021 or later. It is likely the arXiv version; a later journal version may have different page numbers. All page numbers below are for this PDF.
- **Cite key:** wu2021benchmarksflawed

```bibtex
@article{wu2021benchmarksflawed,
  author  = {Wu, Renjie and Keogh, Eamonn J.},
  title   = {Current Time Series Anomaly Detection Benchmarks are Flawed and are Creating the Illusion of Progress},
  journal = {},
  year    = {2021},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

This is the standard citation for "a benchmark can make a weak method look strong". It names four flaws: triviality, unrealistic anomaly density, mislabeled ground truth, run-to-failure bias. A reviewer can use each flaw against our 79 problems / 1079 runs. We should use it in the evaluation-design section and in threats to validity: show that our problems are not solvable by a trivial rule, that our labels are checked out-of-band, and that fault position in a run does not give the answer away.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Critical position paper + new benchmark (dataset contribution) |
| Data source | Public univariate/multivariate time-series benchmarks: Yahoo S5, Numenta (NAB), NASA (SMAP/MSL), OMNI/SMD (Pei's lab) |
| Scope (country, system, domain) | Time series anomaly detection in general (KPIs, server machines, spacecraft telemetry, taxi demand) |
| Period | Not applicable |
| Sample size (N, unit) | Systematic test only on Yahoo: 367 time series (p. 3). Other archives shown by hand-picked examples |
| Main method | Hand-written "one-liner" MATLAB rules + brute-force parameter search; visual inspection of labels |
| Evaluation (metric, baseline) | Share of series a one-liner can solve; no formal metric defined for "solved" |
| Main finding (one line, with number) | 316 of 367 Yahoo series (86.1%) are solved by a one-line rule (p. 3-4, Table 1) |

## Section-by-section notes

### Abstract

- Claim: most examples in popular benchmarks (Yahoo, Numenta, NASA, etc.) have one or more of four flaws, so many published comparisons "may be unreliable" and recent progress "may be illusionary" (p. 1).
- They introduce the UCR Time Series Anomaly Archive as a fix (p. 1).

### 1. Introduction

- Deep learning drove a wave of anomaly detection papers at KDD, ICDM, ICDE, SIGMOD, VLDB (p. 1).
- The four flaws are named: triviality, unrealistic anomaly density, mislabeled ground truth, run-to-failure bias (p. 1).
- Example target: Qiu et al.'s CNN+LSTM+VAE detector with about a dozen parameters, reporting accuracy above 0.90 on a Yahoo subset. They say much of this can be matched "with a single line of code" (p. 1).
- Mosquito analogy: if a one-liner got 100% on an image dataset, we would suspect a trick (file format, colour), not a great classifier. The fix is to remove the shortcut and re-run (p. 1-2).
- They say this is not an attack on the dataset creators (p. 2).

### 2. A taxonomy of benchmark flaws

#### 2.1 Related work

- Almost all papers test on Yahoo, Numenta, NASA or OMNI; some add private data, often without even a plot (p. 2).
- Private data blocks reproducibility and hides possible "unconscious cherry-picking" (p. 2).
- The community assumes doing well on a public benchmark is enough to call a method useful; they know of no work that questioned this (p. 2).

#### 2.2 Triviality

- Definition 1: a problem is trivial if one line of standard MATLAB with basic vectorized primitives (mean, max, std, diff) solves it; no kmeans, no custom functions (p. 2).
- They admit the definition is imperfect: nesting is allowed, "magic numbers" are tuned, and a human writes the rule (p. 2).
- OMNI/SMD machine-3-11, dimension 19: three different one-liners (diff > 0.1, value < 0.01, movstd > 0.1) all hit the label (Fig. 1, p. 3). They say they picked one of the harder of 38 dimensions and that most of the 28 problems in that archive are this easy (p. 3).
- Numenta art_increase_spike_density: movstd(AISD,5) > 10 solves it (Fig. 2, p. 3).
- NASA: about half the anomalies are values many orders of magnitude off; others are a signal going exactly constant, caught with diff(diff(TS)) == 0. Only "perhaps 10%" are mildly hard (p. 3).
- Yahoo: two general rule families (eq. 1, 2) built from diff, abs, movmean, movstd and an offset b, with four simplified forms (eq. 3 to 6) (p. 3).
- Brute-force search of k, c, b per series: 316 of 367 solved (86.1%) (p. 3, Table 1 p. 4).
- 193 of 367 are solved by a single threshold b alone (eq. 3 or 5) (p. 4).
- 86.1% "seems competitive" with published results on Yahoo; labeling errors mean this is close to the best possible (p. 4).

#### 2.3 Unrealistic anomaly density

- Three forms (p. 4):
  - Over half of some test series is one contiguous anomaly region (NASA D-2, M-1, M-2); about a dozen more have at least one third (p. 4).
  - Many anomaly regions in a short span (SMD machine-2-5 has 21) (p. 4).
  - Anomalies very close together; Fig. 3 shows two anomalies with one normal point between them (p. 4).
- Why it matters: real anomaly prior is near zero, so high density turns the task into classification; many algorithms are sensitive to priors (p. 4).
- Scoring gets confused: finding the first of ten repeated failures saves ten bad batches, finding the last saves one. Early-detection rewards (Numenta score) exist but are hard to read and rarely used (p. 4).
- Their proposal: exactly one anomaly per test series, told to the user. The algorithm returns the most likely location; scoring is binary and results aggregate to plain accuracy. Specificity should be tested separately (p. 4).

#### 2.4 Mislabeled ground truth

- All benchmarks seem to have both false positives and false negatives in labels; creators may have had out-of-band data, but many cases look unambiguous (p. 4).
- Yahoo A1-Real32: points A and B lie on the same flat line, A is labeled anomaly, B is not (Fig. 4, p. 4).
- Yahoo A1-Real46: dropout C labeled, near-identical dropout D at location 360 not labeled (Fig. 5, p. 5).
- Yahoo A1-Real47: anomaly F looks like about 48 other rounded bottoms; no statistic separates it (Fig. 6, p. 5).
- Yahoo A1Real13 and A1Real15 look like duplicates (p. 5).
- Yahoo A1-Real67: labels toggle anomaly/normal very fast after the system clearly changed at time 1,384; they propose one block label (Fig. 7, p. 5). Car-crash analogy: a tumbling car briefly upright is not "normal" (p. 5).
- Rapid toggling hurts because detectors place a score at the start, middle or end of a window, so a correct find just left or right of a label is counted wrong (p. 5).
- Numenta NY Taxi: 5 labels (marathon, Thanksgiving, Christmas, New Year, blizzard). The marathon dip is really daylight-saving time. At least seven more events are equally anomalous (Independence Day, Labor Day, MLK Day, Eric Garner grand-jury protests, a later march, Comic Con, Climate March) (Fig. 8, p. 5).
- Consequence: an algorithm scored as "zero true positives, many false positives" may actually have been very good (p. 5).
- NASA MSL G-1: one "frozen" region labeled; two other identical frozen regions not labeled (Fig. 9, p. 5-6).

#### 2.5 Run-to-failure bias

- In Yahoo (and NASA), anomalies sit near the end of the series (Fig. 10, p. 6).
- Cause: real systems often run until they fail, so there is no data after the last anomaly (p. 6).
- Effect: a naive rule "label the last point" has "an excellent chance of being correct" (p. 6). No number given for how good that naive rule actually is.

#### 2.6 Summary of benchmark flaws

- F1 = 1.0 should make us suspect error (labels are wrong). F1 = 0.9 can be matched by old methods (data is trivial). So "there is simply no level of performance that would suggest the utility of a proposed algorithm" (p. 6).
- Even a 20% average gain of C over D would not show C is better; on NY Taxi a perfect score means low sensitivity (p. 6).

### 3. Introducing the UCR Anomaly Archive

- Built to avoid the four flaws, except that a small fraction is still one-liner solvable, on purpose: a range from easy to very hard, and some real anomalies really are simple (e.g., AspenTech encodes missing data as -9999) (p. 6).
- Call for outside datasets (social media, hundreds of anomaly-detection groups) got zero contributions; data still spans medicine, sports, entomology, industry, space science, robotics (p. 6).
- One anomaly per test series; provenance and metadata per dataset in the archive (p. 6).
- File names encode train length and anomaly location, e.g. `UCR_Anomaly_BIDMC1_2500_5400_5600` = first 2,500 points are training, anomaly at 5,400-5,600 (p. 6).

#### 3.1 Natural anomalies confirmed out-of-band

- Pleth (blood pressure) signal; the subtle anomaly is confirmed by a parallel ECG showing the only PVC (abnormal heartbeat) (Fig. 11, p. 7).
- Small lag between electrical (ECG) and mechanical (pleth) signals; scoring has some "play" (p. 7).
- The ECG itself is not used as a benchmark because it is too easy. General method: use obvious out-of-band data to label subtle data (p. 7).

#### 3.2 Synthetic, but highly plausible anomalies

- Take anomaly-free data, insert one anomaly at a random place in a natural-looking way (p. 7).
- Gait example: a patient with an antalgic gait; one right-foot cycle replaced by the weaker left-foot cycle, shifted half a cycle (Fig. 12, p. 7).
- Natural variation (speed change at end of force plate) is present in both train and test so it is not a false anomaly (p. 7).
- Difficulty check: 9 of 10 volunteers found the anomaly by careful visual inspection (p. 7). This is their only check that problems are "not impossibly cryptic".

### 4. Recommendations

#### 4.1 Existing datasets should be abandoned

- Abandon Yahoo, Numenta, NASA, OMNI; discount papers that rely only on them, or re-evaluate (p. 7).

#### 4.2 Explain algorithms by their invariances

- Time series classification describes methods by invariances (amplitude, offset, occlusion, noise, trend, warping, scaling) (p. 7).
- Anomaly papers rarely say when a method works, e.g. with a wandering baseline (p. 7-8).
- Fig. 13: ECG with one PVC. Telemanom (LSTM, trained on first 3,000 points, authors' settings) and Discord (no training) both peak at the anomaly. With added Gaussian noise, Discord still peaks correctly, Telemanom peaks in the wrong place (p. 8).
- Plots summarize predictions at 12,000 locations, while F1 on these datasets often reflects only 2-3 locations (p. 8).

#### 4.3 Visualize the data and algorithm output

- Many papers plot zero example series. All four flaws are visible by just plotting; no one noted the NY Taxi issues before (p. 8).

#### 4.4 A possible issue with scoring functions

- Algorithms place peaks at different points of a window (Telemanom earlier than Discord in Fig. 13). Without "slop" in what counts as correct, scoring is biased against one output format (p. 8). Footnote: this is about output formatting, not earlier detection (p. 8).

#### 4.5 Revisit "deep learning is the answer"

- They know of no paper with "forceful reproducible evidence" that deep learning beats much simpler methods; Fig. 13 and Nakamura et al. (MERLIN) show old methods are competitive (p. 8).

### 5. Conclusions

- Common benchmarks are unsuitable; the UCR archive is "largely free" of the flaws (p. 9).
- Not the last word; a committee or workshop should draft rules for a crowdsourced benchmark (p. 9).

### Acknowledgment, references, bios

- 26 references; [18] is a supporting web page with a gallery of more one-liners; [23] is the archive zip (June 2021) (p. 9).

## Tables and figures explained

All figures and Table 1 were viewed as rendered page images (pages 3-8).

- **Fig. 1 (p. 3), SMD machine-3-11 dim 19.** Three coloured one-liner outputs (diff > 0.1, M19 < 0.01, movstd > 0.1) all fire at the same two spots as the red ground truth, near x≈27,000 and x≈29,000. Meaning: the "anomaly" is a raw value or variance break that any threshold finds. No model is needed.
- **Fig. 2 (p. 3), Numenta spike density.** Regular spikes; one place where spikes are denser. movstd(AISD,5) > 10 fires exactly at the labeled spot near x≈2,000. Meaning: a 5-point rolling std is enough.
- **Fig. 3 (p. 3), Yahoo A1-Real1.** One big spike near x≈1,215. R1 > 0.45 matches the label exactly, even the two-peak shape in the zoom (1,200-1,220). Meaning: a single fixed threshold reproduces the label point by point. It also shows the density issue: two anomalies with one normal point between.
- **Table 1 (p. 4), brute-force on Yahoo.** Solved share per subset: A1 44/67 (65.7%), A2 97/100 (97.0%), A3 98/100 (98.0%), A4 77/100 (77.0%); total 316/367 (86.1%). A1 is the real-traffic subset and is the hardest; A2-A4 are synthetic and almost fully trivial. Key caveat: k, c, b are searched per series with knowledge of the labels. So 86.1% is an oracle-tuned upper bound for the rule family, not a fair detector score. It still shows the label is reachable by a tiny rule, which is their point.
- **Fig. 4 (p. 4), A1-Real32.** Signal jumps to a flat line near 1,220-1,300. The pink label covers only the start (A, around 1,220-1,245); B, a few points later on the same flat line, is outside. A second pink region at ~1,290-1,315 covers a small dip. Meaning: whether a detector "hits" depends on which point of an unchanged segment it reports.
- **Fig. 5 (p. 5), A1-Real46.** Top: full series with labels; a level drop at ~870-960 and small spikes labeled. Bottom: overlay of two periods shows C (labeled) and D (not labeled) are almost the same dropout. Meaning: a detector that finds D is penalized as a false positive.
- **Fig. 6 (p. 5), A1-Real47.** Smooth periodic curve; E is a clear sharp dip, F is a rounded bottom like the others. Meaning: F is likely a label error; a correct detector misses it and loses recall.
- **Fig. 7 (p. 5), A1-Real67.** Top: original labels are four narrow pink bands after ~1,384. Bottom: proposed one blue block from ~1,384 to the end. Meaning: fragmented labels punish detectors for small offsets.
- **Fig. 8 (p. 5), NY Taxi + discord score.** Discord score peaks at many dates; only five (red) are labeled. Unlabeled peaks include Independence Day, Labor Day, Climate March, Comic Con, Daylight savings, Grand Jury Decision, BLM march, MLK Day. Meaning: a sensitive detector would get many "false positives" that are real events.
- **Fig. 9 (p. 6), NASA MSL G-1.** Three snippets; the labeled one (from 4,600) and two unlabeled ones (from 5,100 and 6,700) all show a short flat/frozen piece. The unlabeled ones are shorter freezes, so "essentially identical" is a bit generous, but the behaviour type is the same.
- **Fig. 10 (p. 6), position of rightmost Yahoo A1 anomaly.** Histogram over 0-100% of series length. Read from the image (approximate): the last bin near 100% holds about 30 series, the next about 15, the next about 9; a few small bins near 20-35% (about 5, 1, 2). Most mass is in the last ~15% of the series. Meaning: "predict the end" is a strong baseline. The authors do not compute its score.
- **Fig. 11 (p. 7), BIDMC1 pleth with parallel ECG.** Pink region 5,400-5,600 covers the PVC in the ECG and a distorted pleth beat. Meaning: label comes from an independent signal, not from the signal being tested.
- **Fig. 12 (p. 7), park3m gait.** Top: full series, red = training part (to ~60,000), green = test. Bottom: original right-foot cycles vs the induced series, where one cycle (pink) has a different double-hump shape. Meaning: a plausible, local shape anomaly; not a value or variance jump.
- **Fig. 13 (p. 8), Telemanom vs Discord.** Top: clean ECG, both scores peak at the red bar (~8,600). Bottom: with noise, Discord still peaks at the red bar (weaker), Telemanom's maximum moves to ~5,000 (labeled "Maximum value"). Meaning: one example of a noise-robustness difference. It is a single example, not a measured result.

## Key findings to cite (with page numbers)

- 316 of 367 Yahoo time series (86.1%) can be solved by a one-line rule (p. 3-4, Table 1).
- 193 of 367 Yahoo series are solved by a single magic threshold b (p. 4).
- Per subset: A1 65.7%, A2 97.0%, A3 98.0%, A4 77.0% (Table 1, p. 4).
- Perhaps 10% of NASA examples are mildly challenging; about half have anomalies many orders of magnitude off (p. 3).
- Some NASA test series have more than half their length labeled as one anomaly (D-2, M-1, M-2) (p. 4).
- SMD machine-2-5 has 21 separate anomalies in a short region (p. 4).
- NY Taxi has 5 labels but at least 7 more equally strong events (p. 5).
- Yahoo A1 anomalies cluster at the end of series (Fig. 10, p. 6).
- In the UCR archive, 9 of 10 volunteers found the synthetic gait anomaly visually (p. 7).
- A call for external datasets yielded zero contributions (p. 6).

## Quotable sentences

> "These flaws are triviality, unrealistic anomaly density, mislabeled ground truth and run-to-failure bias." (p. 1)

> "much of the results of this complex approach can be duplicated with a single line of code and a few minutes of effort." (p. 1)

> "A time series anomaly detection problem is trivial if it can be solved with a single line of standard library MATLAB code." (p. 2)

> "316 out of 367 (86.1%) can be easily solved with a one-liner." (p. 3)

> "A naïve algorithm that simply labels the last point as an anomaly has an excellent chance of being correct." (p. 6)

> "there is simply no level of performance that would suggest the utility of a proposed algorithm." (p. 6)

> "the use of private datasets will always be accompanied by the possibility of unconscious cherry-picking that the reader or the reviewer will never know about." (p. 2)

> "We used this general technique, of using obvious out-of-band data to annotate subtle data, to create many of our benchmark datasets." (p. 7)

## Methodology weaknesses and things glossed over

- **Per-series oracle tuning.** k, c, b are brute-forced per time series with access to the labels (p. 3). That is a label-fitted rule, not a detector. Its 86.1% is not comparable to a method with fixed parameters. The paper does say "magic numbers" would need to be learned (p. 2), but does not test a single rule with fixed parameters across all 367 series.
- **"Solved" is never defined.** No metric, tolerance window, or rule for partial overlap is given for Table 1. They say scoring "vagaries" make comparison hard (p. 4), yet still call 86.1% "competitive".
- **Only Yahoo is tested systematically.** Numenta, NASA and OMNI claims rest on picked examples and a web gallery (p. 3). "Majority" claims for those archives are not counted.
- **Label errors are judged by eye.** The authors admit creators may have had out-of-band data (p. 4). No inter-rater agreement, no count of how many labels are wrong.
- **Run-to-failure baseline not run.** They claim "label the last point" would do well (p. 6) but give no score.
- **One-anomaly-per-series trades realism.** It makes scoring simple (accuracy) but ignores false alarms ("specificity ... evaluated separately", p. 4), which are central in operations. It also tells the algorithm an anomaly exists.
- **New archive is not evaluated in this paper.** No baseline results, no one-liner test on the UCR archive itself, no count of how many are one-liner solvable ("a small fraction", p. 6). Difficulty check is 9/10 volunteers on one dataset (p. 7).
- **Fig. 13 is one example.** Used to argue about invariances and deep learning, but it is n = 1 with one noise level.
- **Synthetic insertion risk.** Inserted anomalies may have artifacts (splice edges) that a detector could exploit; not discussed.
- **Selection of authors' own method.** Discord (from the authors' group) is the favourable comparison in Fig. 13 and ref [19]; possible bias, not addressed.

## Open questions the paper leaves

- How hard is the UCR archive under the one-liner test? — Not answered here. For us: we can run our own "trivial baseline" test on our 79 problems.
- What does a fair, fixed-parameter trivial baseline score on each benchmark? — Our tools-only sweep is close to this idea; we can report it.
- How should multi-anomaly or long-lasting faults be scored? — Our runs have one injected fault window per run, which matches their "exactly one" advice; we can state this.
- How to measure label quality, not just show examples? — Our fault injection gives ground truth by construction, plus verification (cgroup readback, injection logs). We can report a verified-injection rate.
- Does deep learning beat simple methods for this task? — In our setting the question is "does an LLM agent add anything over the blueprint tool alone?". Our tools-only vs agent comparison answers that directly.

## How we can use it

- **Related-work sentence (draft):** Wu and Keogh (2021) showed that 86.1% of the Yahoo anomaly benchmark can be solved by a one-line threshold rule and that popular benchmarks also suffer from mislabels, unrealistic anomaly density and run-to-failure bias. We therefore report a trivial-baseline sweep and check our labels against out-of-band injection records.
- **Method to borrow:**
  - A "one-liner" or trivial-rule baseline per problem: for example, a single kernel-event count threshold (context switches, syscall latency, run-queue time) or a single metric threshold. If a trivial rule solves a problem, label it "easy" and report results with and without easy problems.
  - Out-of-band label confirmation: our fault-state files, cgroup readback and injection logs are the analogue of their parallel ECG (p. 7).
  - Plot the data: include per-problem example trace plots, so readers can see the signal.
  - Report tolerance ("slop") explicitly when scoring time location of a fault window (p. 8).
- **Compare with our results:** our tools-only sweep plays the role of their one-liner. If tools alone already reach near-perfect verdicts, a reviewer will say the agent adds little, just as they say deep learning adds little. We must show where the agent helps (selector, wrong-blueprint recovery, unknown problems, industry case), not only the tools' accuracy.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids known to me. Flaw-by-flaw mapping for our dataset and evaluation:

| Their flaw | Could our dataset/evaluation suffer from it? | What to do |
| --- | --- | --- |
| Triviality | **Yes, real risk.** Many injected faults (CPU cap, memory limit, netem delay) are large and visible in one kernel or metric counter. Blueprint decision rules are themselves near one-liners (a threshold verdict). A reviewer could say the problems are easy by design. | Run a trivial-rule baseline per problem (one counter, one threshold, fixed across runs). Report how many problems it solves. Include subtle-intensity runs. Argue that the harder task is picking the right blueprint (selector) and explaining the mechanism, not just detecting. |
| Unrealistic anomaly density | **Low.** One fault per run, and normal baselines exist. But a fault active for most of the run is like NASA's "half the series is anomaly". The class mix (79 problems, almost every run has a fault) makes RCA a classification task with near-zero "no fault" prior. | Report fault-window share of run length. Include no-fault runs in the selector test and report false-alarm rate (their "specificity, evaluated separately"). |
| Mislabeled ground truth | **Medium.** Labels come from injection, so a label can be wrong if the injection did not take effect, had a side effect, or the baseline was contaminated (CAMPAIGN-ISSUES lists contaminated baselines that were re-collected). Also, a fault may cause effects in a different component than labeled. | Report injection verification per run (cgroup readback, toxiproxy state). Exclude or flag unverified runs. Mention the re-collected contaminated baselines as a known, fixed label issue. |
| Run-to-failure bias | **Possible.** If faults are always injected at the same offset in each run (e.g. after a fixed warm-up and lasting until the end), "look at the end of the trace" is a free hint. For RCA (which cause) it matters less than for detection, but a tool can exploit time position. | Check and report injection start/end positions; vary them or state they are fixed and why it does not leak the cause. |
| Private data | **Partly.** The industry line-card case is private and anonymised. | Say so; keep it as a case study, not the main result. Public runs carry the main claims. |
| Scoring format bias (4.4) | **Possible** if we score fault-window localization. | State the tolerance window. |

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Indirect but real. The paper is about time-series anomaly detection on KPIs, server metrics and telemetry, which is the metric modality of observability data. The SMD/OMNI data are server-machine metrics (p. 3), close to the metrics in our dataset.
- Its main lesson transfers to any labeled observability benchmark, including ours built from kernel traces: check that labels are right, that the task is not trivial, and that a simple baseline is reported.
- No kernel tracing or agents in the paper.

## To verify

- Venue, volume, issue, pages and DOI: not printed on this PDF. Check whether a journal version exists (IEEE template suggests an IEEE journal) and use its page numbers if citing that version.
- Exact year of this version: reference [23] is dated June 2021 (p. 9); the file name says 2021.
- Fig. 10 bin counts are read from the image by eye; approximate only.
- Whether "solved" in Table 1 used a tolerance window: not stated (p. 3-4).

## Terms

- Time series anomaly detection: finding points or regions in a sequence of measurements that do not fit the usual pattern.
- Benchmark dataset: a shared, labeled dataset used by many papers to compare methods.
- One-liner: a single short line of code (here MATLAB) that solves a detection problem, used as a test of how easy the problem is.
- Triviality: a benchmark problem so easy that a one-liner solves it.
- Anomaly density: how much of a test series is labeled as anomaly; too high turns detection into classification.
- Run-to-failure bias: anomalies placed near the end of recordings because systems ran until they broke, so "predict the end" works well.
- Ground truth: the labels that say where the true anomalies are.
- Out-of-band data: a separate, independent signal (such as a parallel ECG) used to confirm a label.
- movmean / movstd: moving (rolling) mean and standard deviation over a window of k points.
- Magic number: a threshold tuned by hand or by search, with no stated reason.
- Discord: the subsequence of a time series that is most different from its nearest neighbour; a classic, training-free anomaly score.
- Telemanom: an LSTM-based anomaly detector from NASA (Hundman et al., 2018).
- Invariance: a change in the data (noise, scaling, offset, warping) that a method should ignore.
- F1 score: a single number combining precision and recall.
- Specificity: how well a method avoids false alarms on normal data.
- PVC (premature ventricular contraction): an early, abnormal heartbeat, used here as a real anomaly.
- Yahoo S5 / Numenta NAB / NASA SMAP-MSL / SMD (OMNI): the four popular public anomaly benchmarks the paper criticises.
- UCR Time Series Anomaly Archive: the authors' new benchmark with one anomaly per test series.
