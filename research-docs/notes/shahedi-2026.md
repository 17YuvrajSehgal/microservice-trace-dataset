# Discovering Performance Archetypes (critical-path clustering + regression detection)

## Citation

- **APA:** Shahedi, K., Li, H., Lamothe, M., & Khomh, F. (2026). Discovering performance archetypes: Critical-path-aware pattern analysis and regression detection. In *Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (ASE '26)*, Munich, Germany, October 12-16, 2026. ACM. https://doi.org/10.1145/3832783.3834426
- **In-text:** (Shahedi et al., 2026)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/shahedi-2026-performance-archetypes/paper.pdf`
- **Version:** arXiv preprint arXiv:2609.17179v1 [cs.PF], 15 Sep 2026 (p. 1), in the ASE '26 camera-ready layout (13 pages, "Received 2026-03-26; accepted 2026-06-18", p. 13). Page numbers here are the PDF pages 1-13. The page range in the ACM proceedings is not printed, so it may differ.
- **Cite key:** shahedi2026archetypes

```bibtex
@inproceedings{shahedi2026archetypes,
  author    = {Shahedi, Kaveh and Li, Heng and Lamothe, Maxime and Khomh, Foutse},
  title     = {Discovering Performance Archetypes: Critical-Path-Aware Pattern Analysis and Regression Detection},
  booktitle = {Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (ASE '26)},
  year      = {2026},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3832783.3834426}
}
```

## Why it matters for our paper (2-4 lines)

It is the closest "catalogue of performance patterns from LTTng kernel + user-space traces" paper at a top SE venue (ASE '26), from the Polytechnique Montréal tracing community. Its archetypes are found bottom-up by k-means and labelled afterwards. Our blueprints are written top-down per problem type, with a root cause and a decision rule, and are tested on labelled runs. Use it in related work (pattern catalogues from traces) and in the discussion, to answer the reviewer question "why hand-write blueprints when patterns can be discovered automatically?".

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical + method (clustering and anomaly detection), with a tool / replication package |
| Data source | Own traces: uftrace function entry/exit (user space) + LTTng 2.13 kernel events + srcML static metrics (p. 4, p. 7) |
| Scope (country, system, domain) | Six C/C++ command-line programs: SQLite, OpenSSL, Zstandard, FFmpeg, cURL, jq (p. 3-5). One machine, Intel i7-11700K (p. 7) |
| Period | Not stated. About 10 machine-days of collection, 350+ GB traces (p. 7) |
| Sample size (N, unit) | 500 inputs x 3 iterations x 6 apps = 9,000 executions; 79,789 critical paths (p. 5); 2,525 injected regression executions (p. 10) |
| Main method | Top-10 critical paths per execution, 33-D feature vector per path, k-means with k chosen by silhouette (k*=13); then a 4-signal weighted anomaly score for regression detection (p. 5-7) |
| Evaluation (metric, baseline) | RQ1: silhouette, Calinski-Harabasz, Davies-Bouldin, ARI vs Ward/HDBSCAN, iteration stability. RQ2: Precision, Recall, F1, AUC vs 7 baselines (p95 threshold, 3-sigma SPC, Isolation Forest, One-Class SVM, on path or resource features) (p. 7, 10) |
| Main finding (one line, with number) | 13 archetypes; 5 near-universal ones cover 56.4% of paths; regression detection F1 0.867 vs 0.540 for the best resource-only baseline (+60.4%) (p. 1, 10) |

## Section-by-section notes

### Abstract

- Claim: code structure alone cannot explain runtime behavior. They join static code features, dynamic (function) traces and kernel resource data (p. 1).
- Static complexity explains only 10.4% (rho squared) of the variance in critical-path time (p. 1).
- About 80,000 critical paths cluster into 13 "performance archetypes". Five are near-universal (in at least 5 of 6 apps), three are in all 6. Together they cover 56.4% of paths (p. 1).
- A multi-signal regression detector gets F1 0.867, a 60.4% improvement over resource-only methods (p. 1).

### 1. Introduction

- Static metrics cannot know loop counts, library call cost or call frequency; dynamic profiling usually looks at one signal (CPU time, call counts) (p. 1).
- Three challenges: find patterns that transfer across apps; detect regressions with several signals because single signals give many false positives; find which functions really matter (p. 1-2).
- RQ1: can critical paths be clustered into transferable archetypes? RQ2: does multi-signal triangulation improve regression detection? (p. 2)
- Four contributions: static-dynamic gap measurement (10.4%, 14.7% misaligned functions), archetype discovery (13), triangulated regression detection (F1 0.867), open-source pipeline (p. 2).

### 2. Related Works

- 2.1 Regression detection: SPC, then ML methods; industrial limits (no code cause, only architectural level, only unit tests) (p. 2). They cite HybridRCA [18] (critical-path-aware hybrid tracing for RCA in microservices, ICSME 2025) and say it needs code-change or source context, unlike their "diff-free, execution-level" setting (p. 2).
- Performance characterization work describes workloads (what users do), not internal behavior (how the system responds). APM tools (Datadog, New Relic, Dynatrace) work at service/endpoint level, no function-level pattern discovery (p. 2).
- Static-dynamic divide: they claim no prior work measured how badly static complexity predicts runtime criticality (p. 2).
- 2.2 Tracing: LTTng (<1% overhead claim, cited), uftrace, perf, eBPF. "Prior work has rarely leveraged synchronized multi-level traces" (p. 3).
- Critical path analysis came from parallel computing and distributed systems (Canopy at Uber). They say no work extracts function-level critical paths for cross-app pattern discovery (p. 3).
- Trace analysis tools (Trace Compass, Jaeger) are "visualization-focused"; they claim no prior work uses ML to extract recurring archetypes from multi-dimensional trace data (p. 3).

### 3. Methodology

- 3.1 Three views per execution: static code, dynamic function call graph, kernel resource events (CPU, memory, disk I/O). Performance = wall-clock time mainly; "performance variance" = rho squared of execution time (p. 3).
- 3.2 Critical path here = the root-to-leaf chain of calls with the most wall-clock time. Archetype = a cluster of critical paths with a typical structural, temporal and resource profile, e.g. "memory-intensive compression" (p. 3). They say an execution that moves from one archetype to another may signal a performance deviation (p. 3).
- 3.3 Subjects: six apps with very different sizes (95K to 1.3M LOC, Table 1, p. 5). 500 inputs each by "structured randomization" over documented parameters (codec, cipher, compression level, jq filter...). They chose not to steer inputs toward known hot paths, to avoid bias (p. 4). Each input run 3 times; 3 was picked after pilot runs showed low variance (p. 4).
- 3.4 Collection: srcML static metrics (LOC, cyclomatic complexity, loop nesting, number of calls, has-I/O flag); uftrace with `-g -finstrument-functions`; LTTng kernel events for sched switches/process lifecycle, page alloc/free, block I/O, syscalls, net device; malloc/free via LTTng's LD_PRELOAD UST helper (p. 4).
- 3.5 Critical path definition (p. 4): greedy descent from the thread root, always taking the callee with the longest wall-clock duration. This is NOT classical critical path analysis (no cross-thread dependency chain). For multi-threaded programs, paths are per thread; concurrency changes durations but not path structure (p. 5).
  - Algorithm 1: top-k paths by excluding one edge of the previous path at a time (p. 5). k=10; 11.3% of executions had fewer than 10 distinct paths, total 79,789 paths from 9,000 executions (p. 5).
  - Extraction is done in Trace Compass through TMLL (their own ML wrapper) (p. 5).
  - "Peak vs aggregate": a function called 1,000 times briefly will not be on the path if one longer call exists (p. 5).
  - Kernel events aggregated into 10 microsecond windows; each function gets the resource stats of the windows its interval overlaps. They argue 10 us is far below median function duration (hundreds of us) (p. 5).
- 3.6 Archetypes: 33-D vector per path: structural (6), temporal (6, incl. Gini of time across functions, bottleneck location), resource (9: mean, std, peak, growth of CPU/mem/I/O), transition (7: entropy of CPU/Mem/I/O-bound function-type transitions), phase (5) (p. 5-6). Note: 6+6+9+7+5 = 33. Standard scaling, k-means, k in [2, 15] by best average silhouette. Cap at 15 "for parsimony and interpretability" (p. 6). Universal = all 6 apps; near-universal = at least 5 (p. 6).
- 3.7 Regression detection (p. 6-7):
  - Three injected regression types at the entry of one function, by srcML AST edit: CPU bottleneck (repeated arithmetic), memory bloat (big allocation), I/O contention (repeated file writes) (Table 2, p. 6). Target functions are ones seen on a trace in baseline runs. One type per build.
  - Baseline models built from 70% of normal executions, split by input so all 3 iterations stay together (to prevent leakage) (p. 6).
  - Four scores, each in [0,1]: S_path (path length z-score + 1 - Jaccard of 2/3-gram function names + new bottleneck function flag, weights 1/3 each, Eq. 1); S_res (max z-score of CPU/mem/IO, Eq. 2); S_arch (chi-square distance of archetype frequency vs baseline); S_bounds (duration > p99, length > max, Eq. 3) (p. 6-7).
  - Final score = equal weights 0.25 each, threshold tau = 0.65, both "determined using only baseline training data" (p. 7).
  - Test = remaining 30% normal (for false positives) + regressed runs (for true positives). Baselines: p95 duration threshold, 3-sigma SPC, Isolation Forest, One-Class SVM (p. 7). PerfJIT and PEASS are not compared because they need code-change input (p. 7).
- 3.8 Automation: to add a new app you compile with `-finstrument-functions`, write a workload-generator subclass, run the pipeline (p. 7).

### 4. Results and Evaluation

- 4.1 Setup: i7-11700K, 16 GB RAM, NVMe; uftrace 0.18, LTTng 2.13; ~10 machine-days, >350 GB traces (p. 7).
- 4.2 Preliminary (static-dynamic gap): weighted static score (Eq. 5, weights from a vulnerability-prediction paper [54]) vs dynamic criticality score (Eq. 6: sum over executions of the function's time share on the critical path). Spearman because Shapiro-Wilk rejects normality (p. 7). Average rho = 0.259, rho squared 10.4% (Table 3, p. 7). 14.7% of functions are "misaligned": hidden bottlenecks 7.0% (low static, high dynamic) and misleading complexity 7.6% (p. 8). Example: one-line wrappers `curl_easy_perform`, `jv_dump` are among the most critical (p. 8). Misalignment highest in I/O-heavy SQLite (19.9%) and FFmpeg (14.4%), lowest in OpenSSL (4.6%) (p. 8).
- 4.3 RQ1: k*=13, silhouette 0.235, CH 11,396.0, DB 1.340 (p. 8). Ward at k=13 vs k-means ARI 0.571; HDBSCAN marks ~22% as noise, ARI 0.250 on the rest (p. 8). Labels came from reading 50 random paths per cluster (p. 8). A1, A6, A8 in all 6 apps; A0, A7 in 5; these five = 44,995 paths (56.4%) (p. 8). Depth does not predict duration: A3 depth 14.2 at 0.17 ms vs A1 depth 6.3 at 5.49 ms (32x) (p. 8). Each app has a "signature" (Figure 3). Diversity (share of the 13 archetypes present) from 0.31 (Zstd, cURL) to 0.54 (SQLite, OpenSSL, FFmpeg) (p. 9). Only A4 (jq), A11 (SQLite), A12 (FFmpeg) are single-app, 21.4% of paths (p. 9). Each near-universal archetype gets an optimization suggestion (flatten call chains, lazy init, batching/caching...) (p. 9). Iteration stability: only 43.4% of inputs have all 3 iterations in the same archetype; they say the other 56.6% reflect "genuine runtime non-determinism" (p. 9).
- 4.4 RQ2: F1 0.867, Precision 0.910, Recall 0.827, AUC 0.923; 2,089 of 2,525 regressions caught, 206 false positives (p. 10). Best resource-only baseline (One-Class SVM on resources) F1 0.540, so +60.4% (p. 10). Best CP-aware single-signal baseline: p95 threshold F1 0.697 (p. 10). Detection per manifestation: resource_spike 99.6%, new_function 97.9%, path_elongation 85.5%, duration_increase 79.1%, archetype_shift 53.3% (p. 10). Ablation (Figure 4): removing archetype signal gives F1 0.785 (-9.5%), bounds 0.789 (-8.9%), path 0.795 (-8.3%), resource 0.797 (-8.1%) (p. 10-11).

### 5. Threats to Validity

- External: only six C/C++ apps; claim the method is language-agnostic (JFR, async-profiler, py-spy) but untested; single Intel machine; random inputs may not match production (p. 11).
- Internal: synthetic injected regressions, one per build; system noise; single 70/30 split, no cross-validation; subjective manual labelling of archetypes (p. 11).
- Construct: the static score is one of many possible; k=10 and k*=13 discretize continuous behavior; quartile-based "misaligned" definition; peak-based paths miss many-short-call functions; no cache or branch-prediction features; "future work could validate archetypes against developer-identified bottlenecks" (p. 11).

### 6. Conclusions

- Runtime behavior is "more structured and transferable than commonly assumed" (p. 11). Future work: more languages and domains, microarchitectural signals, more hardware (p. 11).

### 7. Data Availability

- Replication package: https://github.com/mooselab/performance-archetypes (p. 11). Funded by NSERC ALLRP 597968-24 and FRQ (p. 11).

### Appendices

- None. Pages 12-13 are references only.

## Tables and figures explained

- **Figure 1 (p. 4, seen as image):** pipeline. Program -> diverse inputs + trace-ready compile -> app-level (uftrace) + kernel-level (LTTng) tracing -> UST/kernel aggregation, top-10 critical paths, static features -> preliminary rank analysis, RQ1 clustering, RQ2 injection and detection. Nothing quantitative.
- **Table 1 (p. 5):** apps, LOC (95K to 1.3M), average cyclomatic complexity (4.64 to 7.63), paths per app (8,969 to 15,000), average path length 8.4 to 14.7 functions. Zstd has fewer paths (8,969) because many runs produced under 10 distinct paths. The paths are short chains (about 10 functions), so each "path" is a small object.
- **Table 2 (p. 6):** the three injection types. All are crude, single-function, entry-point slowdowns. Magnitudes (how many iterations, how many MB, how many writes) are not given.
- **Table 3 (p. 7):** Spearman rho between static score and dynamic criticality. SQLite rho = -0.041 (p = 0.103, not significant, 0.2% explained); OpenSSL 0.543 (29.5%, only 108 functions); average 0.259 / 10.4%. Meaning: knowing a function is "complex" tells you almost nothing about whether it is on the hot path. Note that "10.4%" is the mean of rho squared per app, not a pooled number. OpenSSL is based on only 108 functions, so the per-app numbers rest on very different sample sizes.
- **Figure 2 (p. 8, seen as image):** silhouette vs k. All values are between about 0.195 and 0.235. k=13 is the highest at about 0.234, but k=14 and 15 are about 0.232 and k=9 about 0.229. The "best" k wins by a few thousandths. A silhouette near 0.23 means clusters overlap a lot (0.5+ is usually called good structure). So "13" is a weak choice, not a clear peak.
- **Figure 3 (p. 8, seen as image):** stacked bars per app. Each app is dominated by 2-3 archetypes: jq A4 74%; OpenSSL A3 65% + A0 23%; Zstd A6 49% + A1 43%; cURL A8 54% + A1 33% + A6 13%; FFmpeg A2 38% + A12 25% + A8 19%; SQLite A0 41% + A7 23% + A11 16%. Meaning: the clusters are partly "which app is this". For example, A3 "rapid library registration" is mostly OpenSSL. The "universal" claim counts an archetype as present even when it is a thin slice of the bar; the threshold for "present" is not stated.
- **Table 4 (p. 9):** the 13 archetypes with path counts, mean duration, mean depth, number of apps, memory trend, dominant resource. 10 of 13 have "CPU" as dominant resource; only A5/A9 add memory and A10 adds I/O (1.0% of paths). cURL is described as I/O-bound (p. 3), yet its main archetypes (A8, A1) are labelled CPU. So the kernel resource features add little to how archetypes separate. The labels ("lifecycle management", "library registration", "codec lifecycle") describe program phases, not performance problems.
- **Table 5 (p. 10):** detector designs. The resource-only baselines use only resource averages/peaks and no path features.
- **Table 6 (p. 10):** detection results. Their method F1 0.867 / AUC 0.923. Strong numbers to check: One-Class SVM (Resource) AUC 0.369 and One-Class SVM (CP) AUC 0.525 are at or below chance (0.5). An AUC below 0.5 usually means the score direction is flipped or the setup is broken. The "+60.4%" is relative to this baseline (0.867/0.540 = 1.605). Against the best simple CP baseline (p95 threshold, F1 0.697) the gain is about 24% relative. Statistical Control has the highest precision (0.939) but recall 0.323.
- **Figure 4 (p. 11, seen as image):** ablation. Removing any one of the four signals gives F1 between 0.785 and 0.797, all about 0.07-0.08 below 0.867. The four drops are nearly the same size and there are no error bars or repeated splits, so the ranking "archetype matters most" (0.785 vs 0.797) is within likely split noise.

## Key findings to cite (with page numbers)

- Static complexity explains on average 10.4% of variance in critical-path time (mean rho 0.259) over six C/C++ apps (p. 7, Table 3).
- 14.7% of functions are misaligned: 7.0% hidden bottlenecks, 7.6% misleading complexity (p. 8).
- 79,789 critical paths from 9,000 executions (p. 5); clustered into 13 archetypes, silhouette 0.235 (p. 8).
- Five near-universal archetypes cover 56.4% of paths; three archetypes appear in all six apps (p. 8).
- Only 43.4% of inputs keep the same archetype across all three repeated runs (p. 9).
- Regression detection F1 0.867, precision 0.910, recall 0.827, AUC 0.923; 2,089 of 2,525 caught, 206 false positives (p. 10).
- +60.4% F1 over best resource-only baseline (0.540) (p. 10).
- Archetype-shift manifestations detected only 53.3% of the time (p. 10).

## Quotable sentences

> "static complexity metrics explain only 10.4% of the variance (ρ2) in critical path execution time" (p. 1)

> "Each archetype represents a distinct mode of execution (e.g., “memory-intensive compression,” “fast initialization”) with specific resource profiles and optimization strategies." (p. 3)

> "Existing analysis remains visualization-focused; no prior work applies machine learning to automatically extract recurring performance archetypes from multi-dimensional trace data." (p. 3)

> "The moderate silhouette score reflects the continuous nature of performance behavior" (p. 8)

> "Resource-only baselines deliberately exclude path features to isolate the CP-awareness contribution, making the 60.4% gap a direct, controlled measure." (p. 10)

> "future work could validate archetypes against developer-identified bottlenecks." (p. 11)

## Methodology weaknesses and things glossed over

- **Archetypes are never checked against ground truth.** There is no labelled set of "true" behavior types. Validity rests on silhouette 0.235 (weak), ARI 0.571 vs Ward (moderate), and the authors reading 50 paths per cluster. They admit this in p. 11. Our blueprints are checked against injected, labelled problems, which is a stronger test.
- **The archetypes are execution phases, not performance problems.** "Library registration", "codec lifecycle", "schema resolution" say what the program is doing, not what is wrong. The paper calls them "performance archetypes" with "optimization strategies" (p. 9), but no strategy is tried or measured.
- **k=13 is a marginal pick.** Figure 2 shows k=13, 14, 15 within about 0.002 silhouette. The cap at 15 is a choice, and the best k sits near the cap.
- **"Universal" counts presence, not weight.** The threshold for an archetype to count as present in an app is not stated (p. 8-9). Figure 3 shows several archetypes only as thin slices.
- **Low iteration stability is explained away.** 56.6% of inputs land in different archetypes across 3 repeats of the same input (p. 9). The authors call this "genuine runtime non-determinism ... rather than methodology instability" with no test. It could just as well mean the cluster borders are noisy. Note that they also said 3 iterations were chosen because pilot variance was low (p. 4), which sits badly with this result.
- **Kernel data adds little to the archetype identity.** 10 of 13 archetypes have "CPU" as dominant resource (Table 4, p. 9), even for I/O-bound cURL. The kernel side (sched switches, block I/O) is reduced to per-10us aggregates. Off-CPU waiting (blocked in syscalls, waiting for wake-up) is not modelled as such.
- **The "critical path" is not the usual critical path.** It is a greedy longest-callee descent within one thread (p. 4-5). It ignores waits on other threads and wake-up chains, unlike the Trace Compass kernel critical path. In multi-threaded FFmpeg this can miss the real bottleneck.
- **Instrumentation overhead not measured.** `-finstrument-functions` with uftrace on every function can distort short functions (A3 averages 0.17 ms). LTTng's <1% overhead is cited, not measured (p. 3).
- **Regression injections are easy and close to the detector.** The slowdown is put at the entry of a function already seen on a trace (p. 6). The "new_function" and "path_elongation" signals are almost built to catch this. Injection sizes are not reported. Results are not broken down by injection type (CPU / memory / I/O), only by observed manifestation.
- **Number of regressed builds and test normals not given.** 2,525 regression executions, but how many functions were injected per app is not stated. The count of normal test executions is not given either. If it is 30% of 9,000 = 2,700, the false-positive rate would be about 7.6% (206/2,700). That is my calculation, not the paper's.
- **Weights and threshold "from baseline data only".** You cannot tune detection weights without regression examples. In practice they used equal weights (p. 7). How tau = 0.65 came from normal-only data is not explained.
- **Eq. 2 text is confused.** It says "exceeds its baseline 95th percentile (z-score > 3.0)" (p. 7). A p95 and z > 3 are different cut-offs.
- **Baseline setups look broken.** AUC 0.369 and 0.525 for One-Class SVMs (Table 6, p. 10) are at or under chance. The headline +60.4% is measured against this weakest kind of baseline. Hyperparameters were fixed (nu=0.1, contamination=0.1), not tuned.
- **Single split, no repeats, no confidence intervals.** Stated by the authors (p. 11). The ablation differences (0.785 vs 0.797) are too small to rank without repeats.
- **Leakage is handled only by input.** Splitting by input is good. But the k-means archetypes were fit on all paths from all executions (p. 6), including the test inputs, before the 70/30 split. So the archetype signal saw test data. The paper does not discuss this.
- **No cost or time to run the pipeline** is reported beyond 10 machine-days of collection.

## Open questions the paper leaves

- Do archetypes map to known root-cause types (lock contention, CPU throttling, I/O saturation)? Our labelled runs could test this: cluster our runs with a similar feature vector and measure ARI against our problem labels.
- Do archetypes hold for long-running services (microservices, JVM, containers) rather than short CLI runs? Our Sock Shop / Train Ticket traces are that setting.
- Does a regression detector that says "something changed" help a developer find the cause? Their attribution is only the manifestation type. Our blueprints give a root cause with evidence; we could compare on the same runs.
- How do results change with repeated splits, other hardware, and realistic (non-injected) regressions? Our industry case is one step toward real problems.
- Would a wait-aware (kernel critical path, wake-up chain) path change the archetypes? Our kernel-only traces with sched_wakeup could inform this.

## How we can use it

- **Related-work sentence (draft):** "Shahedi et al. (2026) cluster function-level critical paths from uftrace and LTTng traces of six C/C++ programs into 13 performance archetypes and use deviation from them to detect injected regressions (F1 0.867). Their archetypes are discovered without labels and describe execution phases; our blueprints instead encode, per problem type, a root cause, a mechanism and a decision rule, and are tested against labelled fault runs."
- **Method to borrow:**
  - Their leakage rule: keep all repeats of one input in the same split (p. 6). We should state the same for our runs (all runs of one problem/environment group stay on one side of dev/test, where the protocol allows).
  - The cross-paradigm clustering check (k-means vs Ward, ARI) as a cheap sanity check if we ever cluster our runs or selector features.
  - An ablation that removes one signal at a time (Figure 4), applied to our blueprint parts (decision rule tool vs procedure text) or to the selector's inputs.
  - An unsupervised "coverage check" of our catalogue: cluster per-run kernel-trace features over the 1079 runs and see if any cluster has no blueprint. This would answer "your catalogue is hand-picked" with data.
- **Compare with our results:** Their F1 0.867 is binary "regression or not" on injected slowdowns. Our numbers are per-problem diagnosis (which root cause), a harder task, so the numbers are not directly comparable. Say this explicitly if a reviewer puts them side by side.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me; to map. Threats it raises against us:
  - "Why hand-write 74 blueprints when patterns can be found automatically?" Answer: archetypes are phases, not causes; 10 of 13 are just "CPU" (Table 4, p. 9); they were never checked against true labels (p. 11).
  - "Your faults are synthetic." Same threat they list (p. 11). We have the industry case as partial answer.
  - "Single split, no repeats." They admit it; we should not repeat it (frozen protocol, held-out test, repeats).
  - "Labels chosen by authors." Their archetype labels come from the authors reading 50 paths (p. 8). Our blueprints are also written by us; we need to show they come from evidence on dev runs and are frozen before test.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on the kernel-tracing side: LTTng 2.13 kernel events (sched, page alloc, block I/O, syscalls, net) plus LTTng UST malloc/free, joined with uftrace, analyzed through Trace Compass and TMLL (p. 4-5). This is our tool family.
- Link to expert-knowledge encoding: the archetype table plus "optimization strategies" (p. 9) is a small, data-derived catalogue of patterns with advice. It is the unsupervised counterpart to our blueprint catalogue. Differences: (1) theirs is bottom-up from normal runs, ours top-down per fault type; (2) theirs gives a cluster id and a short label, ours gives root cause, mechanism, signal, decision-rule tool with a verdict line, procedure, limits; (3) theirs is validated by cluster metrics, ours by labelled runs with a held-out test set.
- Data modality: function-level user-space traces + kernel traces + static code, on single-process CLI programs. We use kernel traces of containerized microservices without function instrumentation. No metrics/logs/distributed traces in their study.
- No LLM or agent in the paper. No agentic-RCA link beyond the catalogue idea.
- It cites HybridRCA (Ekhlasi et al., ICSME 2025), a critical-path-aware RCA method for microservices, which we should also read and position against (p. 2, p. 12).

## To verify

- Page range of the paper in the ASE '26 proceedings (not printed in the PDF).
- Whether the published ACM version differs from arXiv v1 (2609.17179v1).
- Whether the replication package states the injection magnitudes and number of regressed builds.
- Whether the archetype k-means was fit before or after excluding test inputs (paper implies all paths, p. 6).

## Terms

- Performance archetype: a group of execution paths with similar structure, timing and resource use, found by clustering; the paper's name for a recurring behavior pattern.
- Critical path (this paper): the chain of function calls from the thread's entry point down to a leaf, picking at each level the callee that took the longest wall-clock time.
- Classical critical path analysis: the longest chain of dependent work across threads or tasks, including waits on other tasks; different from the greedy per-thread path used here.
- uftrace: a tool that records every function entry and exit in C/C++/Rust programs compiled with instrumentation flags.
- -finstrument-functions: a GCC/Clang flag that inserts a hook at the entry and exit of every function so a tracer can record calls.
- srcML: a tool that turns source code into XML so you can compute code metrics or edit the syntax tree.
- Cyclomatic complexity: a count of independent paths through a function's code; higher means more branches.
- Static-dynamic gap: the difference between how complex code looks in the source and how much time it really takes at run time.
- Spearman rank correlation (rho): a measure of how well two rankings agree, from -1 to 1; rho squared is read as the share of variance explained.
- k-means: a clustering method that splits points into k groups around k centre points.
- Silhouette score: a number from -1 to 1 saying how well each point fits its own cluster compared with the nearest other cluster; around 0.2 means clusters overlap a lot.
- Calinski-Harabasz / Davies-Bouldin index: two other cluster-quality scores; higher CH and lower DB mean better separated clusters.
- Adjusted Rand Index (ARI): how much two clusterings agree, corrected for chance; 0 = random, 1 = identical.
- HDBSCAN: a density-based clustering method that can label points as noise instead of forcing them into a cluster.
- Gini coefficient (here): a number saying whether a path's time is spread evenly over its functions or concentrated in a few.
- Jaccard similarity: the size of the overlap of two sets divided by the size of their union.
- Statistical process control (3-sigma): flag a value as abnormal if it is more than three standard deviations from the mean.
- Isolation Forest: an anomaly detector that flags points that are easy to separate from the rest with random splits.
- One-Class SVM: an anomaly detector that learns a boundary around normal data and flags points outside it.
- AUC-ROC: the chance a detector scores a random positive higher than a random negative; 0.5 is random guessing.
- Performance regression: a slowdown or higher resource use introduced by a code or configuration change.
- TMLL: the authors' Python ML wrapper around Trace Compass used to extract call trees and paths from traces.
