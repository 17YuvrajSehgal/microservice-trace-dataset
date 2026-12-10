# TN-AutoRCA: telecom alarm RCA benchmark (TN-RCA530) + self-improving code agent (Auto-RCA)

## Citation

- **APA:** Wu, K., Yu, Q., Mei, M., Liu, R., Wang, J., Zhang, K., Bao, Y., Wan, W., Ye, R., He, B., Liao, J., Du, Y., Yang, Z., Liu, K., Huang, L., Song, Z., Gao, Y., Tan, F., Yang, J., & Gu, N. (2025). TN-AutoRCA: Benchmark construction and agentic framework for self-improving alarm-based root cause analysis in telecommunication networks. *arXiv preprint* arXiv:2507.18190v2.
- **In-text:** (Wu et al., 2025)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2025_TN-AutoRCA-Benchmark-Construction-and-Agentic-Framework-for-Alarm-Base.pdf`
- **Version:** preprint. arXiv:2507.18190v2 [cs.CL], 28 Jul 2025 (p. 1, side stamp). The layout looks like an AAAI-style template, but no venue is printed. If a published version exists, page numbers may differ.
- **Cite key:** wu2025tnautorca

```bibtex
@misc{wu2025tnautorca,
  author  = {Wu, Keyu and Yu, Qianjin and Mei, Manlin and Liu, Ruiting and Wang, Jun and Zhang, Kailai and Bao, Yelun and Wan, Wenbo and Ye, Rui and He, Bin and Liao, Junfeng and Du, Yongsheng and Yang, Zhiguo and Liu, Kunlin and Huang, Lingjun and Song, Zhiwei and Gao, YanQin and Tan, Fang and Yang, Jin and Gu, Ninglun},
  title   = {TN-AutoRCA: Benchmark Construction and Agentic Framework for Self-Improving Alarm-Based Root Cause Analysis in Telecommunication Networks},
  year    = {2025},
  eprint  = {2507.18190},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  note    = {v2}
}
```

## Why it matters for our paper (2–4 lines)

An industry (ZTE + China Mobile) RCA paper where an agent loop **writes and repairs a Python diagnosis program** from aggregated failure cases. That program is the closest thing in the literature to our blueprint tools, but it is learned from labels, not written from expert knowledge. Its biggest flaw is the one our frozen dev/test protocol is built to avoid: the code is tuned and scored on the **same 530 scenarios**. Use it in related work (agentic RCA, encoded expert knowledge) and in the evaluation-design section as a contrast.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Benchmark + method (agentic code refinement) |
| Data source | Alarm data and network topology from operational telecom base stations (ZTE / China Mobile), built into knowledge graphs (p. 3) |
| Scope (country, system, domain) | China; 4G/5G radio access equipment (BBU, RRU, boards, ports); alarm-based RCA |
| Period | Not stated |
| Sample size (N, unit) | 530 fault scenarios; 29 "Simple", 501 "Difficult" (p. 5) |
| Main method | (1) Benchmark built backward from known root causes; difficulty graded by a "cycle consistency check". (2) Auto-RCA: evaluate-analyze-repair loop that rewrites a Python solution using failure patterns across all bad cases (p. 5-6) |
| Evaluation (metric, baseline) | Macro F1 over 530 scenarios, plus "Precision@1"/"Recall@1"; exact match on (cause description, equipment id) tuples. Baselines: 9 LLMs prompted directly (p. 6-7) |
| Main finding (one line, with number) | Direct LLMs reach at best 0.6254 mixed F1 (Qwen3-235B); Auto-RCA with Gemini-2.5-Pro reaches 0.9179 after round 1, from 0.5899 (p. 7-8) |

## Section-by-section notes

### Abstract
- Introduces TN-RCA530, called "the inaugural real-world, publicly accessible benchmark" for telecom alarm RCA, 530 scenarios from expert-validated knowledge graphs (p. 1).
- Best LLMs score F1 "below 70%" (p. 1).
- Auto-RCA: an "evaluate-analyze-repair" loop that finds common patterns across all failures and gives "contrastive feedback" so the LLM fixes systemic flaws in a code-based solution (p. 1).
- F1 goes from 58.99% (Gemini-2.5-Pro direct) to 91.79% (p. 1).
- Note: the abstract compares against Gemini's own direct score (0.5899), not the best direct baseline (0.6254, Qwen3-235B). The text on p. 8 does make the second comparison.

### Introduction (p. 1-2)
- Alarm RCA today depends on experts reading alarm logs; this is subjective and hard to standardize (p. 1).
- Figure 1 pipeline: real network prototype (RRU, BBU, core network) -> alarm data + resource topology data (JSON) -> a "RootCause Reasoning Graph" -> a prompt with three expert-written steps (find alarm nodes; for each TargetAlarm, traverse all paths to AlarmCause nodes; output per path) -> reasoning LLM / "Auto Agent" -> JSON answer with alarm title, cause description, equipment id, solution (p. 1). Viewed as image.
- Telecom alarm RCA is framed as "a multi-label classification problem over complex, graph-structured data" (p. 1-2).
- Two gaps: no real-world telecom benchmark (SWE-bench, OpenRCA cover general software; telecom has "alarm storms" and physical/logical layer dependencies from 5G/NFV), and unknown true LLM capability (p. 2).
- Direct LLM top F1 "only 58.99%" (p. 2). This contradicts Table 1, where the best direct mixed F1 is 0.6254. 58.99% is Gemini's number, not the top one.
- Contributions: the benchmark with "automated complexity grading"; Auto-RCA with contrastive feedback from "aggregate failure patterns"; 91.79% F1 (p. 2).

### Related Work (p. 2-3)
- KG-enhanced LLMs: grounding, KG-path alignment, LLM as policy over KG, KG reranking (p. 2).
- RCA: software RCA uses logs, metrics, traces (cites RCAEval, Roy et al. FSE 2024, OpenRCA). Telecom differs by "alarm floods", topology dependencies, real-time limits (p. 2).
- LLM agents for program repair: SWE-bench, MASAI (modular sub-agents). Self-Refine style self-correction fails on complex reasoning ("cognitive fixedness", Kamoi et al. 2024); external feedback is needed. ContrastRepair uses pairs of failing/passing tests. Auto-RCA claims to go further by analyzing failures across the whole benchmark (p. 2-3).
- LLMs for telecom: Telco LLMs; TAMO (tool-assisted multi-modal RCA agent). Message: grounding with tools or structured knowledge is needed (p. 3).
- No kernel tracing, no system-level performance data is discussed anywhere.

### Methodology: Benchmark construction (p. 3-4)
- Four principles: Veracity, Comprehensiveness, Verifiability, Complexity Discriminability (p. 3).
- **Veracity:** topology and alarms come "directly from operational telecommunication base stations"; alarms are "real signals generated during actual fault events" (p. 3).
- **Comprehensiveness:** "result-oriented": start from a list of known root causes (industry standards + expert knowledge), then work backward to the alarms they would produce through the topology (p. 3).
- **Verifiability:** because each case is built from a known root cause, the answer is "embedded in the data by design" (p. 3).
- **Complexity discriminability** via a "cycle consistency check" (p. 3-4):
  - Backward phase: root cause -> full alarm chain, using the topology graph and "expert-defined rules" (Eq. 1, p. 4).
  - Forward phase: from those alarms, build the input KG and apply "graph-based reasoning" to get candidate root causes (Eq. 2, p. 4).
  - Simple: exactly one inferred cause and it matches (|m| = 1). Difficult: |m| > 1, so the alarms plausibly point to several causes, including distractors (p. 4). Difficulty is "proportional to the number of plausible alternative root causes" (p. 4).
- Figure 2 (viewed): two small graphs; difficult case has the forward (red) path reach both the root cause (blue) and an intermediate cause (yellow); simple case has one path (p. 3).
- Glossed over: the "graph-based reasoning" used in the forward phase is not specified. How real alarms are matched to backward-built scenarios is not explained. So it is unclear how much of each scenario is real versus generated by the expert rules.

### Data Representation and Statistics (p. 4-5)
- Each scenario = `input.json` (the KG) + `label.json` (ground truth) (p. 4).
- Node types: Resource Topology nodes (BaseStation, BBU, Board e.g. VBPe5a, RRU, RiPort; with ldn and serial numbers), Alarm nodes `AlarmDetail` (title, code, severity, reportAlarmTime), Root Cause nodes `AlarmCause` (candidate causes linked to resources) (p. 4-5).
- Edges: `dependOn` (equipment hierarchy), `generate` (alarm -> equipment), `causedBy` (causal hypotheses alarm-alarm or cause-alarm) (p. 5).
- So the candidates are already in the input. The task is to choose among given candidate cause nodes, not to discover causes from raw data.
- Long-tail root cause distribution; "External power-down" dominates (p. 5, Fig. 3).
- 29 Simple + 501 Difficult = 94.5% difficult (p. 5).

### The Auto-RCA Agentic Framework (p. 5-6)
- Goal is not to improve the LLM but to refine "a programmatic, code-based solution by learning from its failures on the benchmark" (p. 5).
- Five modules (Fig. 4, viewed): Orchestrator (accept/reject by F1 change), Evaluator (runs code on "the entire TN-RCA530 benchmark", computes F1, collects Bad Cases), Bad Case Analyzer (finds the most common failure mode, e.g. "missing root cause" vs "extra root cause"), LLM Agent "Coder & Thinker" (builds a prompt from the failure report, representative bad cases and "pre-configured exploratory questions"), Sanitizer (cleans output into valid Python) (p. 5-6).
- Loop: Round 0 baseline on the benchmark -> failure analysis -> guided code generation -> re-evaluate; accept only if F1 improves -> repeat with fewer bad cases (p. 6).
- Glossed over: what the initial code is; whether the final Python program calls an LLM at run time or is pure rules; the exact prompts; the "exploratory questions". Fig. 4 title says "with Dynamic Tool Use" but no tools are described.

### Evaluation Framework and Metrics (p. 6)
- Each scenario's KG is sent to the model's API with structured instructions; JSON output with target alarms and, per alarm, cause description, equipment id, solution (p. 6).
- Root cause = tuple (cause description, equipment id). TP only on exact match. Precision = |P ∩ T| / |P|, Recall = |P ∩ T| / |T|, F1 harmonic mean; final score = macro-average F1 over 530 scenarios (p. 6).
- The "solution" field is requested but never scored.

### Experiments: setup (p. 6)
- RQ1: direct LLM performance. RQ2: does Auto-RCA improve it (p. 6).
- Metrics: macro F1, plus P@k and R@k with k = 1 (p. 6). "@1" is not defined for a set output; the formulas above have no ranking.
- Agent models need at least 64K context; "Each experimental run consists of five iterative optimization rounds, starting from the same initial code base" (p. 6). One run per model is implied; no repeats, seeds or variance reported.

### RQ1: direct LLM baselines (p. 6-7)
- See Table 1 below. Simple F1 = 0.8621 for six models; Difficult F1 0.50-0.60; Mixed best 0.6254 (p. 7).
- Authors explain Qwen's lead by the fault descriptions being "primarily in Chinese" (p. 7). This is a guess; no test supports it.
- Claim: "merely scaling models is insufficient" (p. 7). Weak support: Qwen3-4B 0.5144 vs Qwen3-235B 0.6254 shows scaling does help by about 0.11.

### RQ2: Auto-RCA (p. 7-8)
- Gemini-2.5-Pro: 0.5899 -> 0.9179 "in Round 1", the best of any model (p. 8).
- Score 0.0000 in Fig. 5 = rejected round (invalid code or worse F1) (p. 7-8).
- Gemini's lead is attributed to its 1M "Max Tokens" vs 64K for Claude-Sonnet-4 and Qwen3-235B (p. 8). This is a configuration confound, not a tested cause (see weaknesses).
- Best Gemini code by difficulty: Simple 0.9540, Difficult 0.9158, Mixed 0.9179; difficult recall 0.9763 > precision 0.8920, an "aggressive" strategy (p. 8).
- Summary claim: 0.9179 vs best baseline 0.6254 (p. 8).

### Conclusion (p. 8)
- Central insight: for complex domain reasoning, use LLMs as components inside agent frameworks "that iteratively refine verifiable solutions" (p. 8).
- Future work: harder benchmark; apply Auto-RCA to other graph problems (p. 8).
- No threats-to-validity or limitations section. No appendix. References p. 9-10.

## Tables and figures explained

All figures and both tables were viewed as page images.

**Figure 1 (p. 1):** pipeline diagram, described above. No numbers.

**Figure 2 (p. 3):** toy graphs for Simple vs Difficult. No numbers.

**Figure 3 (p. 4):** three donut charts (the caption wrongly says "bar"). Counts read from small legends, so treat as approximate:
- Alarms (target alarm types): DU cell out-of-service 408, LTE-TDD cell outage 99, LTE-FDD cell outage 22, RRU link broken 1. Sum = 530, so one target alarm type per scenario.
- Root causes: External power-down 344, Input power-off 209, Optical port link fault 34, Board being initialized 28, Board power-off due to overtemperature 13, Service channel 11, Optical module faulty 5, plus about 13 causes with 1-3 cases each. My sum is about 665 labels for 530 scenarios, so many scenarios have more than one true root cause.
- Meaning: two causes (power-down and power-off) cover about 553 of about 665 labels (around 83%). A solution that gets these two right scores well. The "long tail" is about 20 causes with very few cases; scoring on them is noisy.
- Difficulty: 29 simple, 501 difficult.

**Table 1 (p. 7): direct LLM baselines.** Columns P@1, R@1, F1@1 for Simple / Difficult / Mixed.
- Simple: six models have exactly 0.8621 on P, R and F1. 0.8621 = 25/29. So these models solve the same 25 simple cases and all fail the same 4. That pattern hints that the 4 cases may have label or format problems, not model weakness. Not discussed.
- Difficult: precision about 0.40-0.44, recall about 0.96-0.98. Models list nearly every candidate cause. With |m| > 1 candidates, listing all gives high recall and precision near 1/m. So "difficult" mostly measures whether the model prunes distractors.
- Mixed F1: 0.51 (Qwen3-4B) to 0.6254 (Qwen3-235B). The eight large models sit in a 0.59-0.63 band, a spread of 0.036.
- Internal check: Mixed should equal 29/530 x Simple + 501/530 x Difficult if it is a macro average over the same per-scenario scores. This holds for DeepSeek-R1 (0.5897). It fails for others: Gemini gives 0.598 expected vs 0.5899 reported; Qwen-QWQ 0.605 vs 0.6248; Qwen3-235B 0.619 vs 0.6254. Gemini's Mixed recall is 0.9134, but the weighted value of its Simple (0.8621) and Difficult (0.9658) recall is about 0.960. So Mixed seems to come from separate runs. If so, run-to-run noise is about 0.02, the same size as the gaps between models.

**Figure 5 (p. 7): F1 per round, 6 models, rounds 0-5.** Smoothed area curves (spline), one panel per model, with "Max Tokens" in each label (DeepSeek-R1 128K, Gemini 1M, Claude-3.5 200K, Claude-3.7 128K, Claude-Sonnet-4 64K, Qwen3-235B 64K). Best points (matching Table 2): DeepSeek round 5, Gemini round 1, Claude-3.5 round 4, Claude-3.7 round 2, Claude-Sonnet-4 round 5, Qwen3-235B round 2. Gemini has 0 in round 2, a rise in round 3 that is not a new best, and near 0 in rounds 4-5. Qwen3-235B has 0 in round 1.
- Meaning: most of Gemini's gain comes in one step, then the loop mostly fails. The smooth curves draw fake values between discrete rounds, and plotting rejected rounds as 0 makes the curves hard to read. The markpoint labels are too small to read; I took the values from Table 2.

**Table 2 (p. 8): best solution code per model, by difficulty.**
- Gemini: Mixed F1 0.9179 (P 0.8951, R 0.9767). Difficult precision jumps from 0.4311 to 0.8920. So the gain is almost all precision: the code learned to drop distractor candidates.
- DeepSeek-R1 0.8450, Claude-3.5 0.8262, Claude-3.7 0.7922.
- Claude-Sonnet-4 best = 0.6140 Mixed, slightly below its own direct baseline 0.6181 in Table 1. Qwen3-235B 0.6632 vs 0.6254 direct. So for 2 of 6 models the loop gives little or nothing.
- Internal problems: Qwen3-235B Mixed precision 0.6682 is lower than both its Simple (0.9109) and Difficult (0.6950); Mixed recall 0.6626 is lower than both 0.7839 and 0.6930. Claude-3.5 Mixed precision 0.8097 is lower than both 0.9234 and 0.8547. A macro average over the union cannot be below both parts. Either the Mixed column is a separate run or there is an error. Not explained.
- Note "Precision" and "Recall" being reported for code that the paper calls a "code-based solution" means the same exact-match metric is applied to the program's output.

## Key findings to cite (with page numbers)

- TN-RCA530 has 530 scenarios, 29 Simple and 501 Difficult (94.5%) (p. 5).
- Best direct LLM mixed F1 is 0.6254 (Qwen3-235B); Gemini-2.5-Pro direct is 0.5899 (p. 7, Table 1).
- On difficult scenarios direct LLMs have recall about 0.96-0.98 but precision only about 0.40-0.44 (p. 7, Table 1).
- Auto-RCA with Gemini-2.5-Pro reaches 0.9179 mixed F1 in round 1 of 5 (p. 8, Table 2).
- Auto-RCA gains differ a lot by model: Claude-Sonnet-4 0.6140 (no gain over 0.6181 direct), Qwen3-235B 0.6632 (p. 7-8, Tables 1-2).
- The Evaluator "runs the code against the entire TN-RCA530 benchmark" (p. 5), and the final score is also on all 530 scenarios (p. 6).

## Quotable sentences

> "telecommunication network alarm-based RCA is fundamentally a multi-label classification problem over complex, graph-structured data." (p. 1-2)

> "Instead of fixing bugs one by one, the framework analyzes patterns across all failure cases (Bad Cases) to identify the primary logical deficiencies in the current solution code." (p. 5)

> "It runs the code against the entire TN-RCA530 benchmark, calculates a precise F1-Score, and compiles all incorrect outputs into a set of Bad Cases for analysis." (p. 5)

> "This experiment does not measure an improvement in the LLM's underlying intelligence but rather the performance of the entire problem-solving system, which uses an LLM as a code-generating component." (p. 7-8)

> "Early approaches like Self-Refine ... have proven ineffective for complex reasoning tasks due to 'cognitive fixedness'" (p. 2-3)

## Methodology weaknesses and things glossed over

- **Tuned on the test set.** The code is repaired using bad cases from all 530 scenarios and the reported F1 is on the same 530 (p. 5-6). There is no train/test split, no held-out set, no cross-validation. 0.9179 is a training score. It says nothing about new scenarios. This is the single biggest issue.
- **Accept/reject also uses test labels.** The Orchestrator keeps a version only if F1 on the benchmark improves (p. 6). That is model selection on the test set.
- **No repeats.** One 5-round run per model (p. 6). LLM output is random; the Mixed-column mismatches in Table 1 suggest about 0.02 noise. No variance, seeds or confidence intervals.
- **Context-window claim is a confound.** Claude-Sonnet-4 and Qwen3-235B were run at 64K "Max Tokens" (p. 8, Fig. 5). That is a setup choice, not a tested factor. No ablation varies context size.
- **No ablation of the contrastive feedback.** There is no comparison against plain self-refine, or random bad cases, or a single-instance fix. So the "core innovation" (aggregate failure analysis) is not shown to be what helps.
- **Internally inconsistent tables.** Mixed values outside the Simple-Difficult range (Table 2, Qwen3-235B, Claude-3.5) and Mixed not equal to the weighted mean (Table 1) are not explained.
- **Abstract/intro numbers.** Intro says top direct F1 is 58.99% (p. 2); Table 1 says 0.6254. Abstract says "below 70%".
- **"Publicly accessible" without a link.** No URL, repo or license is given anywhere in the paper.
- **How "real" the data is.** Scenarios are built backward from known causes with expert rules (p. 3-4). The mix of real and rule-generated alarms is not described.
- **Candidates are given.** Cause nodes are already in the input graph (p. 5). The task is selection, not discovery from raw telemetry.
- **Exact-match tuples.** A correct cause with a slightly different description string counts as wrong. No mention of normalization.
- **"@1" undefined.** Outputs are sets, so P@1/R@1 do not have a clear ranking meaning (p. 6).
- **Unexplained 4 simple failures.** Six models fail the same 4 of 29 simple cases (0.8621 = 25/29). Possible label errors not checked.
- **Language confound.** Chinese descriptions are used to explain Qwen's lead (p. 7) with no test.
- **No cost.** No tokens, money, time per round, or number of LLM calls.
- **No limitations or threats section.**

## Open questions the paper leaves

- Does the evolved code generalize to unseen scenarios or new root-cause types? Our work can speak to this: our frozen dev/test protocol with a held-out test set is exactly what is missing here.
- Is aggregate-failure feedback better than per-case feedback? They do not test it. We could test a similar question: blueprints written from many runs vs one run.
- What does the final code look like, and can an engineer read and trust it? Our blueprints are readable by design; we can argue this point.
- How much of the gain is just learning the class prior (power-down / power-off dominate)? Unknown.
- Does context size really matter, or the model? Untested.
- How does this transfer from alarms + topology to raw telemetry (metrics, logs, kernel traces)? Not addressed. Our work uses raw kernel traces.

## How we can use it

- **Related-work sentence (draft):** "Wu et al. (2025) let an LLM agent repeatedly rewrite a Python diagnosis program for telecom alarm RCA, using failure patterns across a 530-scenario benchmark, and reach 0.92 F1. The program is learned from the benchmark labels and is scored on the same scenarios. Our blueprints instead encode the diagnosis procedure up front, and we score them on a held-out test set."
- **Method to borrow:**
  - The automatic difficulty grade (number of plausible alternative causes). We could grade our problems by how many blueprints' decision rules fire on a run, and report results per difficulty band.
  - Report precision and recall separately, not only accuracy. Their direct-LLM result (high recall, low precision) is a known LLM failure mode: listing every plausible cause. Check whether our agent without a blueprint does the same.
  - The aggregate "bad case analysis" idea is close to our agent-feedback loop for refining blueprints. If we describe that loop, we must say clearly that it uses dev runs only.
- **Compare with our results:** their direct-LLM vs agent gap (0.59-0.63 vs up to 0.92) is the same shape as our no-blueprint vs correct-blueprint comparison. But our comparison is on held-out data, theirs is not. Do not compare the numbers directly: different task (candidate selection on a KG vs diagnosis from raw kernel traces).
- **Expert knowledge encoding, theirs vs ours:**
  - Theirs: expert knowledge sits in (a) the backward rules that build scenarios, (b) the three-step prompt, (c) candidate cause nodes in the KG. The diagnosis logic itself is learned code, tuned to labels.
  - Ours: expert knowledge is the blueprint (root cause, mechanism, signal, decision rule, procedure, evidence, limits) plus purpose-built trace tools. Written and checked on data, then frozen before test.
- **Reviewer threats this paper suggests against us:**
  - "Your blueprints were tuned on the same runs you report." Answer with the frozen dev/test split and when each blueprint was frozen.
  - "Is your gain due to the model's context size or the blueprint?" Keep the same model and context in all conditions; say so.
  - "Single run per condition." Report repeats and variance.
  - "Long-tail class imbalance inflates scores." Report per-problem and macro results, not only pooled accuracy.
  - "Cost?" Report tokens and time; this paper does not, so we can do better.
- **Weakness or reviewer comment of ours it helps fix:** to verify against PLAN.md ids (not checked here).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. An industrial agent loop for RCA, with an LLM writing diagnosis code. Good contrast with our blueprint + tool design.
- Observability data: alarms + topology only. No metrics, logs, app traces or kernel traces.
- Kernel tracing / performance analysis: no direct link. Faults are hardware/power/optical faults in radio equipment, not performance problems.

## To verify

- Whether a peer-reviewed version exists (layout suggests AAAI-style; venue not printed).
- Whether TN-RCA530 is actually released, and where (no URL in the paper).
- Exact root-cause counts in Figure 3 (read from very small legend text).
- Exact round-by-round F1 values in Figure 5 (markpoint labels too small to read; best values taken from Table 2).
- PLAN.md reviewer-comment ids for the "How we can use it" section.

## Terms

- Alarm-based RCA: finding the root cause of a network fault from the alarms that devices raise.
- Alarm storm / alarm flood: a burst of many related alarms after one fault, which hides the real cause.
- BBU (Baseband Unit): the part of a mobile base station that does digital signal processing.
- RRU (Remote Radio Unit): the radio part of a base station, often mounted near the antenna and linked to the BBU by fiber.
- Knowledge graph (KG): a graph of entities (devices, alarms, causes) and typed links between them.
- Cycle consistency check: here, comparing the causes reached by going from alarms back to causes with the cause the scenario was built from, to grade difficulty.
- Result-oriented construction: building test cases by starting from a known root cause and deriving its symptoms, so the answer is known by design.
- Contrastive feedback: feedback that shows the model what separates failing cases from passing ones, to guide a fix.
- Self-Refine / self-correction: an LLM critiquing and fixing its own output without outside checks.
- Macro-averaged F1: compute F1 for each scenario, then take the plain average over scenarios.
- Multi-label classification: each case can have more than one correct label (here, more than one true root cause).
- Long-tail distribution: a few classes are very common and many classes are rare.
- Held-out test set: data kept apart and never used for tuning, so the final score shows generalization.
