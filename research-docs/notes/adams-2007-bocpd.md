# Bayesian Online Changepoint Detection (BOCPD)

## Citation

- **APA:** Adams, R. P., & MacKay, D. J. C. (2007). Bayesian Online Changepoint Detection. *arXiv preprint* arXiv:0710.3742v1 [stat.ML]. https://arxiv.org/abs/0710.3742
- **In-text:** (Adams & MacKay, 2007)
- **PDF:** `research-docs/papers/claude-recommendations/2007_Bayesian-Online-Changepoint-Detection-BOCPD.pdf`
- **Version:** arXiv preprint, v1, dated 19 Oct 2007 (p. 1, side stamp). The PDF says nothing about a journal or conference. It is usually cited as an arXiv technical report. Page numbers here are the arXiv PDF pages (1-7).
- **Cite key:** adams2007bocpd

```bibtex
@misc{adams2007bocpd,
  author        = {Adams, Ryan Prescott and MacKay, David J. C.},
  title         = {Bayesian Online Changepoint Detection},
  year          = {2007},
  eprint        = {0710.3742},
  archivePrefix = {arXiv},
  primaryClass  = {stat.ML}
}
```

First author and year confirmed from the PDF: Ryan Prescott Adams, Cavendish Laboratory, Cambridge; arXiv stamp 19 Oct 2007 (p. 1).

## Why it matters for our paper (2–4 lines)

BOCPD is the detection step inside BARO (Pham et al., 2024), our main metric baseline. BARO runs a multivariate BOCPD on latency and error metrics and takes the first changepoint as the failure start. When we describe BARO in the related work or baseline section, we should explain BOCPD in one or two sentences and name its assumptions. Those assumptions explain where a metric-only baseline can fail on the problems our kernel-trace blueprints target.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (statistics / machine learning), short 5-page paper plus references |
| Data source | Three public example series: well-log nuclear magnetic response, Dow Jones daily returns 1972-75, coal mine disasters 1851-1962 (p. 4-5) |
| Scope (country, system, domain) | General time series. No computer-systems data. |
| Period | Not applicable (examples cover 1851-1962, 1972-75) |
| Sample size (N, unit) | Well-log: 4050 measurements (p. 4), 1100 shown in Fig. 2. Dow Jones: about 3 years of business days (p. 4). Coal: weekly bins, about 5800 weeks shown in Fig. 4 (p. 6) |
| Main method | Recursive (message-passing) computation of the posterior over the "run length", the time since the last changepoint, using a hazard function and a conjugate exponential-family model per segment (p. 2-3, Algorithm 1) |
| Evaluation (metric, baseline) | None. No accuracy metric, no baseline, no ground truth. Only visual plots of three examples. |
| Main finding (one line, with number) | Exact online inference of the current run length is possible with cost linear in data seen so far per step, or constant on average (about E[r]) if tail mass below a threshold such as 10^-4 is pruned (p. 4) |

## Section-by-section notes

### Abstract (p. 1)
- A changepoint is an abrupt change in the parameters that generate the data (p. 1).
- Older Bayesian work mostly did offline (retrospective) segmentation. Frequentist methods already had online versions (p. 1).
- Their case: parameters before and after a changepoint are independent. They derive an online algorithm for exact inference of the most recent changepoint (p. 1).
- Key object: the probability distribution of the current "run" length, computed by a simple message-passing algorithm (p. 1).
- Modular: the changepoint part and the data model are separate, so it can be used with many data types. Shown on three real data sets (p. 1).

### 1. Introduction (p. 1)
- Uses: process control, EEG, DNA segmentation, econometrics, disease data (p. 1).
- Goal is "causal predictive filtering": predict the next unseen point using only past data (p. 1). Not finding all changepoints after the fact.
- Model assumptions (p. 1):
  - The series splits into non-overlapping segments ("product partitions"). The borders are changepoints.
  - Inside one segment, points are i.i.d. from P(x | η_ρ).
  - The parameters η_ρ of different segments are i.i.d. too (so a new segment forgets the old one).
  - A prior P_gap(g) gives the distribution of segment length.
- r_t is the run length at time t: how many points since the last changepoint. x_t^(r) are the points in the current run (p. 1).

### 1 figure: Figure 1 (p. 2)
- (a) toy data with three segments of length 4, 6, and open. (b) r_t climbs by one each step and drops to 0 at a changepoint. (c) the "trellis": at each step every run-length hypothesis either grows by one (solid line) or falls to zero (dotted line). Viewed as image.

### 2. Recursive run length estimation (p. 2)
- Predictive distribution of the next point = sum over run lengths of [prediction given that run length] x [posterior of that run length] (Eq. 1, p. 2).
- The joint P(r_t, x_1:t) is computed recursively from the previous step (Eq. 3, p. 2). Two pieces are needed: (1) the prior P(r_t | r_t-1); (2) the predictive probability of the new point given only the data in the current run.
- Plain meaning: keep a list of "how long ago did the last change happen?" guesses with probabilities. Each new point updates every guess: guesses that predicted it well gain weight.

### 2.1 The changepoint prior (p. 2)
- P(r_t | r_t-1) has only two non-zero outcomes: grow (r_t = r_t-1 + 1) with probability 1 - H, or reset (r_t = 0) with probability H (Eq. 4, p. 2). This is what makes it cheap.
- H is the hazard function: chance that a segment ends now, given it lasted this long (Eq. 5, p. 2).
- If the gap prior is geometric with timescale λ, the hazard is constant, H = 1/λ ("memoryless") (p. 2). All three experiments use this (p. 4).

### 2.2 Boundary conditions (p. 3)
- Two starts: (1) a change happened just before the first point, so P(r_0 = 0) = 1; (2) we see a recent slice of a longer process, so the initial run length follows the normalized survival function (Eq. 6-7, p. 3).

### 2.3 Conjugate-exponential models (p. 3)
- If the data model is an exponential family with a conjugate prior, each run-length hypothesis is summarized by a few sufficient statistics (ν, χ) that update by simple addition (Eq. 8-13, p. 3).
- The predictive for each run length is then closed-form (for example a Student-t for a Gaussian with unknown mean/variance). The paper only treats this exact case. For non-conjugate models it points to approximations (Snelson & Ghahramani) but does not do them (p. 3).
- Algorithm 1 (p. 3), plain version:
  1. Start with run length 0 and prior hyperparameters.
  2. Get new point x_t.
  3. For each run-length guess, compute how likely x_t is (predictive probability π).
  4. Growth: each guess moves to r+1 with weight old x π x (1 - H).
  5. Changepoint: all guesses send weight old x π x H into r = 0.
  6-7. Normalize to get P(r_t | x_1:t).
  8. Update sufficient statistics for each guess; r = 0 resets to prior.
  9. Predict next point as a weighted mix.
- A footnote-style remark: tail run lengths with tiny mass can be cut (p. 3).

### 2.4 Computational cost (p. 4)
- Per step, time and memory are linear in the number of points seen so far (p. 4). So full cost over T points is O(T^2).
- Pruning run lengths whose total tail mass is below a threshold "say 10^-4" gives constant average cost of order E[r], the expected run length; worst case still linear (p. 4).

### 3. Experimental results (p. 4)
- Three demonstrations, all with a discrete exponential (geometric) gap prior (p. 4).

### 3.1 Well-log data (p. 4)
- 4050 nuclear magnetic response measurements from drilling a well. Changes in mean reflect rock layers (p. 4).
- Univariate Gaussian model, prior μ = 1.15 x 10^5, σ = 1 x 10^4; λ_gap = 250 (p. 4).
- Claim: drops to zero run length match the abrupt mean changes; predictive variance grows right after a changepoint, because few points are in the new run (p. 4). No numbers given.

### 3.2 1972-75 Dow Jones returns (p. 4-5)
- Daily returns R_t = p_t / p_t-1 - 1 from July 3, 1972 to June 30, 1975 (Eq. 14, p. 4).
- Model: zero-mean Gaussian with piecewise-constant variance; gamma prior on inverse variance, a = 1, b = 10^-4; λ_gap = 250 (p. 5).
- Three historical events marked on the plot (p. 5). They do not claim the detector found these as ground truth; they only mark them.

### 3.3 Coal mine disaster data (p. 5)
- Dates of coal-mine explosions killing 10 or more, 1851-1962 (p. 5). Modelled as a Poisson process by week, gamma prior a = b = 1, λ_gap = 1000 (p. 5).
- The 1887 Coal Mines Regulations Act (weeks 1868-1920) is marked (p. 5).

### 4. Discussion (p. 5)
- Contribution: a predictive, online view of Bayesian changepoint detection, with an exact way to compute the run-length posterior (p. 5).
- Modularity: changepoint code and model code are separate, so a "pluggable" design is possible (p. 5).
- No limitations or future work section.

### Acknowledgements and references (p. 5-7)
- Funded by the Gates Cambridge Trust (p. 5). 26 references; key prior work: Page's CUSUM [22, 23], Lorden [19], Barry & Hartigan product partitions [3, 4], Fearnhead & Clifford [12] (p. 6-7). Read in full.

## Tables and figures explained

No tables. Four figures, all viewed as images.

- **Fig. 1 (p. 2):** concept only. Shows that run length is a sawtooth: climbs, resets at changes. The trellis shows why the cost is linear per step: each node has only two outgoing edges.
- **Fig. 2 (p. 4), well-log:** top: data in grey with predictive mean (solid) and 1-σ band (dotted), time 1600-2700. The mean tracks the level shifts (about 1.35 -> 1.15 -> 1.28 -> 1.2 -> 1.35 -> 1.2 -> 1.28 -> 1.15, x 10^5). The dotted band spikes right at each shift, which is the "more uncertain after a reset" effect. Bottom: run-length posterior on a log color scale (10^-5 to 1). Clear dark diagonal lines that reset to 0 at each visible shift (about t = 1690, 1870, 2050, 2400, 2460, 2530, 2590). Meaning: on clean step changes in mean, the posterior is sharp and agrees with the eye. Note around t = 2400 there is a faint grey cloud at run lengths 100-230: some leftover doubt. Also a faint second line within the 1700-1870 segment, so the method is not always fully certain even on easy data.
- **Fig. 3 (p. 5), Dow Jones:** top: returns with predictive volatility band. The band widens around late 1973 (OPEC embargo) and again mid-1974. Bottom: run-length posterior is much more diffuse than in Fig. 2. Early 1973 has broad grey mass across 0-500 (high uncertainty, no clear change). A clear reset appears near the OPEC date (late 1973) and another around mid-1974 near Nixon's resignation. Meaning: for variance changes in noisy data, detection is fuzzy and delayed; the posterior often spreads over many run lengths. Matching with news events is a visual story, not a test.
- **Fig. 4 (p. 6), coal mines:** top: cumulative accidents (0 to about 185), slope falls after about week 2000. Bottom: one main diagonal starting at week 0 fades around week 2400-2500, and a new strong diagonal starting near week 1900-2000 takes over. Meaning: the method finds the rate drop near the 1887 Act, but it becomes confident only hundreds of weeks later (the posterior keeps the old run alive until about week 2500). This shows detection delay when the change is small relative to the data rate. Faint extra resets appear later (around weeks 4800-5700).

## Key findings to cite (with page numbers)

- Run-length prior has only two outcomes, grow or reset, which makes exact inference cheap (p. 2, Eq. 4).
- Constant hazard H = 1/λ when the gap prior is geometric; all experiments use this (p. 2, p. 4).
- Per-step cost linear in data seen; pruning tail mass below about 10^-4 gives average cost of order E[r] (p. 4).
- Hyperparameters used: well-log λ_gap = 250; Dow Jones λ_gap = 250, gamma a = 1, b = 10^-4; coal λ_gap = 1000, gamma a = b = 1 (p. 4-5).
- Only exact conjugate-exponential models are treated (p. 3).

## Quotable sentences

> "we derive an online algorithm for exact inference of the most recent changepoint." (p. 1)

> "We compute the probability distribution of the length of the current “run,” or time since the last changepoint, using a simple message-passing algorithm." (p. 1)

> "the run length either continues to grow and rt = rt−1 +1 or a changepoint occurs and rt = 0." (p. 2)

> "This modularity allows changepoint-detection code to use an object-oriented, “pluggable” type architecture." (p. 5)

## Methodology weaknesses and things glossed over

- **No quantitative evaluation.** No ground-truth changepoints, no precision/recall, no detection delay, no comparison with CUSUM or offline Bayesian methods. Evidence is three plots judged by eye (p. 4-6). Any claim "BOCPD is accurate" cannot be cited to this paper.
- **Hyperparameters picked by hand, not tuned or tested.** λ_gap (250, 1000) and prior values are given without reason or sensitivity study (p. 4-5). In practice BOCPD output depends a lot on the hazard and the prior scale. BARO inherits this and also reports no sensitivity for it.
- **Strong model assumptions.** Data inside a segment are i.i.d.; segments are independent of each other; changes are abrupt (p. 1). Real service metrics have autocorrelation, daily patterns, slow drifts, and bursty noise. These break i.i.d. and cause false changepoints or missed slow changes.
- **No rule for declaring a changepoint.** The method outputs a posterior over run length, not a yes/no alarm. How to turn it into a detected time (argmax drop, threshold on P(r = 0)) is left to the user. BARO had to choose its own rule.
- **Detection delay not discussed.** Fig. 4 shows the posterior keeps the old run alive for hundreds of weeks after the change (p. 6). This is not mentioned in the text.
- **Univariate only in the paper.** All three examples are 1-D. The multivariate version BARO uses comes from later work (Xuan & Murphy), not this paper.
- **Cost claim is soft.** O(T) per step without pruning; pruning gives average O(E[r]) but no timing is reported (p. 4). BARO's measured detection times of 30-173 s per case (see pham-2024-baro.md) show the cost is real at scale.

## Open questions the paper leaves

- How sensitive is detection to the hazard rate and prior? Could our work answer it? Partly: if we run BARO as a baseline, we can sweep the hazard and report how its detected start time moves on our 1079 runs.
- How to detect changes that are gradual (ramps, leaks) rather than abrupt? Our memory-leak and slow-degradation problems are a natural test. Yes, we could show where BOCPD-based BARO misses them.
- What happens with correlated, non-i.i.d. data? Our metrics at fine sampling are autocorrelated. Could be measured on our baseline runs (false changepoint rate on fault-free runs).
- Is the first changepoint the root-cause start? The paper does not claim this; BARO adds it. Our labelled injection times can test it directly.

## How we can use it

- **Related-work sentence (draft):** "BARO (Pham et al., 2024) detects the failure start with Bayesian online changepoint detection (Adams & MacKay, 2007), which tracks the probability of the time since the last abrupt change in a metric, assuming data inside each segment are independent and identically distributed."
- **Method to borrow:** Not as a core method. Possibly as one cheap tool inside a blueprint to find "when did this kernel-derived series (run-queue latency, futex wait time, syscall rate) shift", giving the agent a time window. A constant hazard plus a Gaussian model is a few dozen lines of code. Only worth it if a blueprint actually needs an onset time.
- **Compare with our results:** When we report BARO's numbers, explain its failure cases by BOCPD's assumptions: (1) abrupt change; (2) i.i.d. within segment; (3) change must appear in the latency/error series fed to it (BARO's own choice). Problems like noisy neighbour where "KPIs barely move", or slow leaks, violate these.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why does BARO do badly on problem X?" This paper gives the principled reason (model assumptions, hand-set hazard). Also supports fairness: we should state BARO's hazard and prior settings, since this paper shows they are free choices. No PLAN.md ids checked; to map later.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct only through BARO. BOCPD is the anomaly-onset step of our main metric baseline.
- Modality: generic 1-D time series; in BARO, metrics. Not traces, not kernel events.
- No expert knowledge is encoded, unlike our blueprints. The only "knowledge" is the hazard rate and the prior, set by hand.
- A possible kernel-trace link: kernel events can be binned into time series (sched_switch counts, wakeup latency, syscall error rate) and BOCPD could mark when they shift. This is our idea, not the paper's.

## To verify

- Whether a later peer-reviewed version exists (the PDF shows only arXiv v1). Cite as arXiv unless confirmed.
- BARO's exact hazard/prior settings for its BOCPD (check BARO code, not in this paper).

## Terms

- Changepoint: a time where the process that generates the data changes abruptly, for example a jump in mean or variance.
- Run length: the number of time steps since the last changepoint.
- Online detection: deciding as data arrive, using only past points, rather than looking at the whole series afterwards.
- Hazard function: the probability that the current segment ends now, given how long it has lasted.
- Geometric (discrete exponential) prior: a segment-length distribution where the chance of a change is the same at every step, so the hazard is a constant 1/λ.
- Conjugate prior: a prior that, after seeing data, gives a posterior of the same form, so updating is just adding to a few numbers.
- Sufficient statistics: a small set of summaries (like count, sum, sum of squares) that hold all the information the model needs from the data.
- Exponential family: a broad class of distributions (Gaussian, Poisson, gamma and others) that have sufficient statistics and conjugate priors.
- Predictive distribution: the probability of the next data point given the points seen so far.
- Message passing: computing probabilities step by step by passing values along a graph, here from each run-length guess at one step to the next step.
- i.i.d.: independent and identically distributed; each point is drawn from the same distribution with no dependence on the others.
- Survival function: the probability that a segment lasts longer than a given length.
