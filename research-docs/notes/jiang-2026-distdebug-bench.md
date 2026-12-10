# DistDebug-Bench: can LLM agents diagnose bugs in distributed systems?

## Citation

- **APA:** Jiang, Y., Liu, C., Rose, J., Miller, M., Thavamani, R., Wu, J., Huang, Y., Xu, J., & Huang, P. (2026). DistDebug-Bench: Can LLM agents diagnose bugs in distributed systems? *40th Conference on Neural Information Processing Systems (NeurIPS 2026), Track on Evaluations and Datasets*. arXiv:2611.03523v2.
- **In-text:** (Jiang et al., 2026)
- **PDF:** `research-docs/papers/round1/Jiang_2026_DistDebugBench.pdf`
- **Version:** arXiv preprint v2, dated 7 Nov 2026 (p. 1, side stamp). The footer says NeurIPS 2026, Evaluations and Datasets track (p. 1). Proceedings page numbers and DOI are not printed. Page numbers below are from the arXiv PDF and may differ in the proceedings version.
- **Cite key:** jiang2026distdebugbench

```bibtex
@inproceedings{jiang2026distdebugbench,
  author    = {Jiang, Yuxuan and Liu, Chenglin and Rose, John and Miller, Mason and Thavamani, Ruthesh and Wu, Juntao and Huang, Yinwei and Xu, Jiahao and Huang, Peng},
  title     = {{DistDebug-Bench}: Can {LLM} Agents Diagnose Bugs in Distributed Systems?},
  booktitle = {40th Conference on Neural Information Processing Systems (NeurIPS 2026), Track on Evaluations and Datasets},
  year      = {2026},
  pages     = {},
  doi       = {},
  note      = {arXiv:2611.03523v2}
}
```

First author and year confirmed from p. 1: Yuxuan Jiang, 2026. All authors are University of Michigan; three marked "work done while at the University of Michigan" (p. 1).

## Why it matters for our paper (2–4 lines)

It is the most careful recent study of **run-to-run nondeterminism** of LLM diagnosis agents. Every bug runs 3 times, it counts "flaky bugs", and it shows flakiness is worst when evidence is weak. This is the direct template for our repeat-run plan and for the "evaluation design" part of our method section. It also gives a reviewer a ready argument: "one run per problem hides brittle behaviour". Its finding that agents lack a cheap correctness check (p. 10) is a direct motivation for our blueprints with tools that print a verdict line. Use it in related work (agent RCA benchmarks), method (repeats, bootstrap CIs, leakage guard) and discussion.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Benchmark + empirical evaluation (dataset paper) |
| Data source | Public issue reports + fixing commits from 11 open-source distributed systems (p. 1, p. 25) |
| Scope (country, system, domain) | Elasticsearch, etcd, HBase, HDFS, Ignite, Ignite 3, Kafka, Kubernetes, Ray, TiKV, ZooKeeper; 5 languages (p. 1, p. 25) |
| Period | Historical issues; dates of the issues not given. Model runs in 2026 |
| Sample size (N, unit) | 120 incidents, 219 gold code blocks (p. 4, p. 17); 17 main configurations x 120 bugs x 3 attempts = 6,120 scored attempts (p. 26) |
| Main method | Agent gets issue report + artifacts (logs, stack traces) + pre-fix repo; must output JSON list of root-cause code blocks; scored against human labels (p. 3–4, p. 21) |
| Evaluation (metric, baseline) | Coverage and precision at file / function / line / block level; "mention" coverage; flaky-bug count and within-bug std; tokens and calls; 95% bug-level bootstrap CIs; paired differences vs GPT-5.2-Codex (p. 6, p. 22–24) |
| Main finding (one line, with number) | Best agent (GPT-6 Astra, Mini-SWE-Agent) reaches 86.1% file coverage but 72.6% block coverage; even it is flaky on 14/120 bugs, and GPT-5.5 is flaky on 29% of no-stack opaque bugs (p. 6–8) |

## Section-by-section notes

### Abstract

- 120 real bugs from 11 distributed systems, 5 languages, 10 failure patterns (p. 1). Note: "10 failure patterns" is not explained later; Table 6 lists 7 root-cause types (p. 18).
- Two named gaps: "tunnel vision" from lack of explicit reasoning structure, and nondeterminism from inconsistent tool-use scope (p. 1).
- Benchmark, evaluator, agent traces and a leaderboard are public (p. 1).

### 1. Introduction

- Argues existing code benchmarks score **patches**, which mixes up diagnosis and repair. "A patch may suppress a symptom without addressing the root cause" (p. 1).
- Distributed systems are hard: huge code, cross-module interaction, noisy and incomplete evidence, gray failures (p. 1–2).
- Task: from incident report + evidence + pre-fix repo, name the source blocks that explain the failure (p. 2).
- Hardness stats: 46% need multiple blocks, 24% span multiple files, 68% of reports do not mention the gold method, 63% have no usable internal stack trace (p. 2).
- Headline: agents reach the right component but not the causal lines. A leading solution gives flaky diagnoses on 19% of incidents, rising to 29% on no-stack opaque reports (p. 2). (The 19%/29% are GPT-5.5 numbers, see p. 7–8.)

### 2. Related Work

- Code-generation and repo-context benchmarks (HumanEval, MBPP, LiveCodeBench, RepoBench) do not measure diagnosis (p. 2).
- Bug/repair datasets (Defects4J, BugsInPy, DebugBench...) use a test suite or fixed version as oracle; diagnosis not scored (p. 2).
- SWE-bench family: scores patches; dominated by single-process projects; needs a test suite, which biases curation toward bugs with tests (p. 3).
- **Operational benchmarks** (AIOpsLab, ITBench, SREGym, OpenRCA, RCAEval, PetShop): work on telemetry (metrics, traces, logs), "coarse-grained localization" of faulty service/machine/resource (p. 3). DistDebug-Bench calls itself complementary: "last-mile" source-level debugging (p. 3).
- For us: they place telemetry-based RCA (our side) as coarse. We do something in between: we use kernel traces to reach a mechanism-level cause (e.g., CPU throttling, lock contention), not just "which service". Worth stating that difference.

### 3. Benchmark

#### 3.1 Task Workflow (p. 3–4)
- Figure 1 (viewed): benchmark instance -> prompt -> coding agent in a sandbox with pre-fix codebase, artifacts, **no internet** -> JSON schema validator (agent retries on invalid JSON) -> canonicalization of function names -> accuracy report. A **leakage guard** scans reasoning trace and tool I/O for the bug ID (p. 3).
- Leakage controls: anonymized directory names, removed commits after the snapshot. For GPT-5.4, flagged attempts dropped from 102/360 to 4/360 after removing future commits (p. 4).
- Closed-book probe on 66 reports: function coverage 17.1% with issue ID, 21.1% without, 46.7% with repo access (p. 4). Meaning: knowing the ID does not help, so memorized answers are not the main driver.

#### 3.2 Bug Selection (p. 4)
- Three rules: real production failure (closed, fixed, concrete failure); evidence diagnosable without revealing the answer; fix local enough to label. Fixes >100 changed source lines are excluded unless the causal span is clearly separable (p. 4).
- Issue-thread comments that reveal the root cause are removed (p. 4).

#### 3.3 Root-Cause Labeling (p. 4)
- Annotators derive the minimal pre-fix span from the fixing change. Label = file, function, start/end line (p. 4).
- Exclude tests, refactors, defensive hardening, cleanup (p. 4).
- Three independent annotators, then reconciled (p. 4).
- Extra metadata (code anchors, crash-to-fix distance, evidence signals, root-cause type) used only for breakdowns, never shown to agents (p. 4).
- Gold labels are fully human; an LLM-assisted pipeline exists but is not used for gold (p. 4–5).

#### 3.4 Benchmark Characteristics (p. 5)
- Figure 2 (viewed): 96/120 reports have code IDs, 37 prior analysis, 28 stack traces, 28 causal cues, 22 issue refs, 20 logs, 7 artifacts. Localization difficulty: 83/120 no exact method, 75/120 no stack trace, 26 cross-component, 13 co-located, 6 adjacent (p. 5).
- Text: in 82/120 (68.3%) the gold method does not appear (p. 5). Figure says 83/120. Small inconsistency.
- 219 gold blocks, 45.8% multi-block, nearly a quarter multi-file, median block four lines (p. 5). Figure 2 panel A says 218 blocks, 54 (45%) multi-block, 28 (23%) cross-file, median lines 5 (p. 5). See weaknesses.
- Meaning: the input is a short text report, often with a few logs. It is **not** a telemetry-rich setting like ours. Only 20/120 have logs and 7/120 have any attached artifact.

### 4. Evaluation

#### 4.1 Evaluation Setup (p. 5–6)
- Two axes: model and harness. 13 models on Mini-SWE-Agent; GPT-5.2-Codex and o4-mini also on Codex CLI and OpenCode; 17 configurations total (p. 5–6).
- Exploratory extras (DeepSeek V4 Pro, Qwen3.6 Max, Qwen3-Coder-Next) on non-uniform subsets, kept out of the leaderboard (p. 6).
- Reasoning effort medium where possible; MiMo uses provider default; Claude Opus 5.5 at API default (medium), 16,000-token output limit, prompt caching (p. 6).
- **Repeats:** 3 attempts per bug/config, averaged within bug, then averaged equally over 120 bugs (p. 6). 95% bug-level bootstrap CIs and paired comparisons (p. 6, App. D.1).
- **Metrics:** coverage + precision at file, function, line, block. Block coverage is primary (less sensitive to exact line boundaries). Mention coverage = does the text explanation name gold functions even when the blocks are wrong (p. 6).
- **Nondeterminism metrics:** within-bug std of block coverage across attempts; a bug is "flaky" if its block-coverage spread across attempts exceeds 0.2 (p. 6).
- **Metric validity:** score-blinded audit of 20 zero-coverage GPT-5.4 diagnoses: 16 wrong or incomplete, 4 reconstructed the mechanism but blamed a different intervention point (p. 6). Benchmark-wide, two AI reviewers estimate 4.5% (95% CI 1.6–8.3%) of missed blocks were actually correct; counting them adds 2.3 points (p. 6). Repair pilot: high-coverage diagnoses led a repair agent to edit the gold block in 50.0% of attempts vs 11.1% with no diagnosis and 0% with low-coverage diagnosis (p. 6).

#### 4.2 Main Evaluation Results (p. 6–9)
- Table 1 (viewed): see table section below.
- **Finding 1** (p. 6–8): agents struggle when the report does not name the code. Best config reaches 95.0% block coverage on local/adjacent method-named bugs and 94.8% on no-stack method-named bugs, but only 65.6% on the 42 no-stack opaque bugs. 12 of 17 configs stay below 40% on the 7 cross-component opaque bugs (p. 7–8). GPT-5.2-Codex: 82.8% no-stack method-named vs 44.9% no-stack opaque vs 14.3% cross-component opaque (p. 8). The gap for GPT-6 Astra is 29.2 points (p. 8). Opaque reports are 50 of 120 bugs (p. 8).
- **Finding 2 (nondeterminism)** (p. 8): "Repeated attempts on the same bug can produce different diagnoses, so a single successful run can hide brittle behavior." Flaky counts: GPT-6 Astra 14, Opus 5.5 19, GPT-5.5 23, GPT-5.4 23, GPT-5.2-Codex 19, Kimi 33, DeepSeek V4 Flash 36, MiMo Pro 22, MiMo 27, HY3 36 (p. 8). For GPT-5.5: no-stack opaque cell 12/42 flaky (29%), mean within-bug std 9.7 points; no-stack method-named only 2/16 (12%), std 3.7 points. GPT-5.2: 11/42 (26%) vs 1/16 (6%) (p. 8). Meaning: weak evidence creates "brittle search trajectories", not just uniformly harder cases.
- **Finding 3** (p. 8): newer models trade coverage for precision. GPT-5.5 vs GPT-5.2-Codex: block coverage 59.5% -> 70.0%, no-stack opaque +17.2 points, but blocks per diagnosis 2.3 -> 3.6 and block precision 45.5% -> 37.3% (p. 8). Tokens do not track coverage: MiMo Pro 2.6M tokens/run for 62.0%; Kimi 2.8M tokens for 62.0% and 33 flaky bugs; DeepSeek V4 Flash matches GPT-5.2-Codex coverage with 3.5x tokens; Gemini 3.5 Flash has the highest precision, 54.5%, but 50.8% coverage (p. 8).
- **Finding 4** (p. 8–9): harness changes the shape of the answer. GPT-5.2-Codex: Mini-SWE 59.5% cov / 45.5% prec / 2.3 blocks; Codex CLI 49.9% / 52.7% / 1.6; OpenCode 51.4% / 49.3% / 1.8 (p. 8–9). All harnesses still fail on opaque reports.

#### 4.3 Failure Modes and Design Implications (p. 9–10)
- **Failure Mode 1: tool-call nondeterminism drives diagnosis nondeterminism** (p. 9). Small differences in search keywords, directory, first file opened send attempts into different subsystems. Example ZooKeeper-3769: successful runs grep the log for "Exception" and find a BufferUnderflowException; failed runs look at specific lines or election logs (p. 9). ZooKeeper-2845: agents narrow to /server/quorum and never see ZooKeeperServer.java (p. 9).
  - **Design Implication 1:** tooling that infers intent and augments context (static analysis returns related classes, call paths) so semantically similar commands give similar evidence (p. 9).
- **Failure Mode 2: agents rarely revise the first hypothesis** (p. 9). "Late recovery" = final diagnosis files not among the first two inspected source files. Only 26/124 parseable runs (21.0%): 7/21 Mini-SWE, 19/103 OpenCode. Only 9/80 (11.25%) successful runs are late recoveries (p. 9).
  - **Design Implication 2:** keep a separate context per hypothesis; prune invalidated hypotheses; more than compaction or sub-agents (p. 10).
- **Failure Mode 3: no reliable self-correction signal before finalizing** (p. 10). Agents cannot cheaply test whether a region is the true cause; they give up on testing because they try to reproduce the whole incident. "bug diagnosis does not inherently lack correctness signals" (p. 10); exceptions, crash sites, logs, docs need consistent cross-checking.
  - **Design Implication 3:** inject correctness signals, or use an evaluator sub-agent that checks the diagnosis explains the whole causal chain (p. 10).

### 5. Conclusion and Future Work (p. 10)
- Agents reach relevant regions, miss precise causal location, worst with no code reference or stack trace. Calls for adaptive context construction, hypothesis-aware context management, and correctness checks (p. 10).
- No separate limitations section in the main body; limitations are in App. A.6, D.1, G (p. 35).

### 6. Acknowledgements (p. 10)
- Funded by NAIRR Pilot with **OpenAI API credits**, Jetstream2, CloudBank, NSF (p. 10). Worth noting: most evaluated models are OpenAI models, and OpenAI credits paid for the runs. Not a sign of bias by itself, but the model mix leans OpenAI (7 of 13 Mini-SWE models).

### Appendix A. Benchmark Details

- **A.1 Artifact layout** (p. 15): per bug `report.json` (issue text + flags), `blocks.json` (gold), `artifact_dir/`. Labels are file/function/start/end line in pre-fix checkout.
- **A.2 ZooKeeper-2845 example** (p. 15–16, Fig. 4 and 5 viewed): report talks about leader election and quorum; gold is `ZooKeeperServer.shutdown` keeping stale ZKDatabase across restart. Fig. 5 gold label shows two blocks: `ZooKeeperServer.shutdown` lines 528–562 and `QuorumPeer.getLastLoggedZxid` lines 926–931 (p. 16). But A.1 and E.6 give the shutdown block as lines 555–558 (p. 15, p. 28). Inconsistent.
- **A.3 Curation** (p. 16–17): automatic filters, fix-level filtering, manual audit. Table 2: ZooKeeper attrition 4,789 issues -> 99 automatic candidates -> 50 manually inspected -> 18 released (p. 17). So about 36% of inspected candidates survived for ZooKeeper.
- **A.4 Classification axes** (p. 17): Table 3: method-named 38, file/class-named 32, opaque 50. Table 4: co-located 13, adjacent 6, cross-component 26, no stack 75. The 3x3 grid: 42 no-stack opaque, 16 no-stack method, 17 no-stack file/class, 7/12/7 cross-component, 1/10/8 local/adjacent (p. 17).
- **A.5 Label structure** (p. 17–18): 219 blocks, 55 (45.8%) multi-block, 29 (24.2%) multi-file, median four lines (p. 17–18). Table 6 root-cause types: Logic 56, Concurrency 28, Error handling 26, **Performance 4**, Resource leak 3, Communication 2, Dependency 1 (p. 18). Annotation agreement only on 51/120 incidents that kept pre-adjudication sheets: file α = 0.919, function α = 0.866, block coverage 0.861, F1 0.848 under a five-line tolerance (p. 18). The other 69 were resolved by discussion with no record (p. 18).
- **A.6 Threats to validity** (p. 18–19): label validity (fix may have many valid locations; they label the causal chain, not every fix point); evaluation sensitivity (alternative intervention points get low score; mention coverage partly covers this); leakage (pretraining exposure cannot be ruled out; guard only catches explicit ID matches); selection bias (only labelable, local fixes; config changes and broad refactors excluded, so "code-level diagnosis for labelable distributed-system bugs rather than all incident-response work", p. 19).

### Appendix B. LLM-Assisted Collection Pipeline (p. 19–20)
- Table 8 (12-bug subset, 22 gold blocks): LLM-assisted labels 15 predicted, recall 54.5%, precision 73.3%, F1 62.6%; non-LLM extraction 52 predicted, recall 77.3%, precision 34.6%, F1 47.8% (p. 20). Meaning: an LLM cannot replace human labelers yet. 12 bugs is tiny.
- Note: deciding whether a bug is diagnosable is "essentially asking LLM agents to diagnose the bug itself" (p. 20), so curation cannot be automated without circularity.

### Appendix C. Prompts and Output Contract (p. 20–21)
- Shared constraints: diagnose, do not patch; do not edit files; prefer light static analysis; output valid JSON; three valid diagnoses per bug/config (p. 20).
- Mini-SWE prompt tells the agent to validate `diagnosis.json` with a provided validator before finishing (p. 21).
- Schema: `buggy_blocks` with file, function, start/end line, contribution, optional patch; plus `bug_cause_description` (p. 21). Patch is not scored.
- Codex CLI/OpenCode prompt wording differs from Mini-SWE ("You are auditing a historical bug report...") (p. 21). So harness comparison also changes the prompt, not only the harness.

### Appendix D. Coverage Metric Sensitivity
- Figure 6 (viewed, p. 22): line coverage by category; same pattern as block coverage, lower absolute values.
- Figure 7 (viewed, p. 23): GPT-5.2 -> GPT-5.4 line coverage deltas per cell: +10 pp no-stack method (77->87), +11 pp no-stack opaque (35->45), but -14 pp cross-component file/class (37->24, n=7) (p. 23). Gains are not uniform.
- **D.1 Aggregation** (p. 22–23): mean of 3 attempts per bug, then mean over bugs. Bootstrap: 10,000 replicates over bug IDs, PCG64 seed 2026, percentile CIs. Important: these CIs capture which bugs are sampled, **not** rerun variability, which is reported separately (p. 22). Paired differences resample the same bug IDs (p. 22–23). Not corrected for multiple comparisons (p. 23).
- Pairing matters: GPT-5.5 and GPT-5.2-Codex individual CIs overlap, but the paired gain of 10.50 points has CI [6.34, 15.12] (p. 23).
- Table 9 (p. 23): CIs for all metrics; widths about ±7 points for block coverage at n=120.
- Table 10 (p. 24): paired block-coverage differences vs GPT-5.2-Codex: GPT-6 Astra +13.13 [+7.43, +19.35]; Opus 5.5 +12.32; GPT-5.5 +10.50; GPT-5.4 +7.04; GPT-5.3-Codex +3.74 [+0.50, +7.36]; MiMo Pro, Kimi, MiMo, DS Flash, HY3 CIs cross zero; Gemini -8.71; o4-mini -17.38. GPT-5.5 vs GPT-5.4 +3.46 [-0.04, +7.24] (crosses zero). Mini-SWE beats Codex CLI by +9.63 and OpenCode by +8.09 with GPT-5.2-Codex (p. 24).
- **D.2 Leave-one-system-out** (p. 25): GPT-5.4 per-system block coverage ranges from 40.0% (HBase, n=5, CI 13.3–73.3) to 81.7% (Kubernetes). Removing any one system changes overall block coverage by at most 2.1 points; file–block gap stays 13.1–15.3 points (p. 25). Meaning: no one system drives the result. But per-system n is small (3 to 21).
- **D.3 Attempt selection** (p. 26): sort attempts by run ID, keep first three with valid JSON and completed scores; failed attempts do not take a slot; selection does not depend on score; empty-but-valid predictions stay in. 120 x 17 x 3 = 6,120 attempts. A selection manifest records skipped and unused attempts (p. 26). How many attempts were skipped is not reported.

### Appendix E. Failure-Mode Trace Details
- **E.1** (p. 26): each run stores diagnosis, scores, session stats (cost, tokens, timing, calls), full trajectory. All 6,120 released on Hugging Face; `paper/reproduce.py` rebuilds Table 1 and Figs 2–3.
- **E.2** (p. 26): late-recovery proxy, see 4.3. They admit it "does not prove that the agent reasoned by backtracking" (p. 26).
- **E.3 Tool-call nondeterminism scan** (p. 27): Table 14: the first five shell commands differ across the 3 attempts on 120/120 bugs for all three GPT models; the first source file read differs on 29/120 (GPT-5.4), 27/120 (5.3-Codex), 32/120 (5.2-Codex) bugs (p. 27). Meaning: command-level divergence is universal (and mostly harmless); about a quarter of bugs start reading a different file, which is the divergence that matters.
- **E.4** (p. 27): Table 15 same-model contrasts. ZK-3769 HY3: grep for election states -> 0 block coverage; grep for ERROR/Exception/WorkerReceiver -> correct. ZK-2845 GPT-5.3-Codex: one run deepens sync hypothesis; other adds clear/shutdown queries and finds the gold block (p. 27).
- **E.5 Attempt-level headroom** (p. 28): Table 16: best-of-3 vs mean-of-3 block coverage: GPT-6 Astra 72.6 -> 76.5 (+3.8, 16 bugs better); Opus 5.5 71.8 -> 78.4 (+6.5, 21 bugs); GPT-5.5 70.0 -> 76.7 (+6.7, 25); GPT-5.4 66.6 -> 73.7 (+7.1, 25); GPT-5.3-Codex 63.2 -> 69.8 (+6.5, 26); GPT-5.2-Codex 59.5 -> 64.3 (+4.8, 21) (p. 28). For GPT-5.5, 16 bugs are fully covered in at least one attempt but not all three (p. 28). Meaning: about 4–7 points of coverage are lost to inconsistency, not inability. This is an oracle; not deployable.
- **E.6** (p. 28): ZK-2845 early scope lock-in.
- **E.7** (p. 28): three harness requirements: adaptive context, hypotheses kept as separate state, whole-causal-chain correctness checks.

### Appendix F. Exploratory Subset Experiments (p. 29–30)
- Table 17 and Fig. 8 (viewed, p. 29): each extra model vs GPT-5.2-Codex on its own completed subset. DeepSeek V4 Pro 67 bugs: +5.6 pp, flaky +8, 2.5x tokens. Qwen3-Coder-Next 55 bugs: +1.0 pp, coverage std +12.8, flaky +18, 7.7x tokens. Qwen3.6 Max Mini-SWE 35 bugs: +6.4 pp, flaky +10, 1.9x tokens. Qwen3.6 Max OpenCode 63 bugs: -4.0 pp, 0.9x tokens (p. 29).
- Fig. 8: per-bug deltas are large in both directions (many bugs at ±25 to ±100 pp) with a middle band of zeros. Meaning: the small mean delta hides big per-bug swings, consistent with high variance.
- Fig. 9 (viewed, p. 30): category deltas; tiny n per cell; descriptive only. Fig. 10 (viewed, p. 30): shared 35-bug and 55-bug sets; block coverage all roughly 55–65%; Qwen3-Coder-Next uses about 4.4M tokens/run vs about 0.6M for GPT-5.2.
- Why subsets are incomplete is not explained (cost? failures? rate limits?).

### Appendix G. Evaluator Validity and Contamination
- **G.1 Score-blinded audit** (p. 31): Table 18 on 20 zero-coverage GPT-5.4 diagnoses: 4 complete chain at different point, 9 incorrect hypothesis, 2 missing decisive link, 5 superficial (p. 31). Only zero-score outputs sampled, so not a benchmark-wide rate.
- **Benchmark-wide false negatives** (p. 31): stratified sample of 92 out of 3,134 incomplete attempts (60 zero, 32 partial), 178 missed blocks. Two **AI reviewers** (Claude Opus 5.5 and GPT-6 Astra, high effort, read-only source, with the historical fix). Agreement 87% but Cohen's κ = 0.36 (fair). Table 19: both agree 4.5% [1.6, 8.3] false negatives (+2.3 points coverage); Opus alone 5.6%; GPT-6 Astra alone 16.3% [10.0, 23.9] (+7.2 points) (p. 31). Meaning: the judge choice changes the estimate by more than 3x. κ = 0.36 is low. The "conservative" estimate is the AND of two weak judges.
- **Repair pilot** (p. 32): Table 20, two 10-bug sets, 30 attempts per row. High set: no diagnosis 56.7% block touch, $1.44; with high-coverage diagnosis 60.0%, $1.02. Low set: no diagnosis 6.7%; with low-coverage diagnosis 0.0% (p. 32). Table 21, 6 within-bug cases x 3 attempts: block touch none 11.1% (2/18), low 0.0% (0/18), high 50.0% (9/18); calls -22.7%, cost -33.7% vs none (p. 32). One author judged patches (p. 32). Meaning: a good diagnosis helps repair and saves money; a bad one is worse than none. Very small (6 bugs).
- **G.2 Contamination** (p. 32–34):
  - Early runs (without guard) showed agents searching git history for future fixing commits and using the issue ID in workspace paths (p. 32). Table 22: GPT-5.4 flagged 102/360 (28.3%) before cleanup, 4/360 (1.1%) after; GPT-5.5 4 (1.1%); GPT-6 Astra 3 (0.8%); Opus 5.5 0 (0.0%) (p. 33). Flagged attempts discarded and rerun until 3 clean.
  - Codex CLI and OpenCode prompt templates **included the issue identifier**; 34 of 1,440 attempts searched with it; none found fix info; those scored lower (p. 33).
  - Issue age vs block coverage: GPT-5.4 r = −0.027, ρ = −0.041; across 13 configs r from −0.112 to 0.062 (p. 33, Table 23). Coverage negatively related to time-to-resolution (r = −0.239) (p. 33). Meaning: older/more public bugs are not easier, a soft sign against memorization.
  - Closed-book (Table 24, 66 bugs, 198 attempts per variant): repo-assisted 76.0 file / 46.7 function / 58.3 block; closed-book identifiable 43.9 / 17.1; anonymous 42.7 / 21.1; ID only 0 / 0 (p. 34). Report-to-ID probe recovers 0/360 IDs (p. 34). Meaning: the model cannot recall the bug from its ID; repo exploration is needed. But closed-book still gets 43% file coverage from report clues and project knowledge.

### NeurIPS checklist (p. 35–41)
- Claims, limitations (pointing to appendices), reproducibility, open code/data, stats (10,000 bootstrap, seed 2026) all answered Yes (p. 35–38).
- Compute: dominant cost is API inference; reported as calls and tokens; no dollar total for the main sweep (p. 38). Total cost of 6,120 runs is not given.
- LLM usage declared; gold labels human-only (p. 41).

## Tables and figures explained

- **Figure 1 (p. 3, viewed):** the pipeline. Key design points for us: no internet, JSON schema validator with retry, canonicalized function names, leakage guard on reasoning + tool I/O.
- **Figure 2 (p. 5, viewed):** dataset characterization. Most reports have code identifiers (96/120) but few have logs (20/120) or artifacts (7/120). So the "evidence" is mostly text. 75/120 have no stack trace.
- **Table 1 (p. 7, viewed):** main results. Read it as a funnel: file coverage (~65–86%) > block (~35–73%) > function/line (~25–62%). The 10–20 point file-to-block gap is the "reach the component but miss the lines" story. Flaky bugs range from 14 (12%) to 36 (30%). Effort varies 20x: GPT-6 Astra 130K tokens and 9 calls per run vs Kimi 2.8M tokens and 66 calls, for lower coverage. Best block coverage 72.6% means on average about 3 of every 4 gold blocks are reached; block precision 46% means more than half of named blocks are wrong.
- **Figure 3 (p. 7, viewed):** 3x3 grid of block coverage by evidence. Clear drop from "Exact method" column (bars mostly 0.6–0.95) to "Opaque" column (bars mostly 0.1–0.6). Cross-component opaque (n=7) is the worst; most bars are below 0.4 and CIs are wide. The single-bug cell is meaningless.
- **Table 9 (p. 23, viewed):** CIs for all metrics. Width ±6–8 points at n=120. Many adjacent configurations overlap; only paired tests separate them.
- **Table 10 (p. 24):** paired deltas. Clear winners over GPT-5.2-Codex: Astra, Opus 5.5, GPT-5.5, GPT-5.4, GPT-5.3-Codex. Middle pack (MiMo, Kimi, DS Flash, HY3) is not separable from the baseline.
- **Tables 11–12 (p. 25):** system robustness. HBase 40% and HDFS 52.7% vs Kubernetes 81.7% shows big between-system difficulty, but with n=5–21 per system.
- **Table 14 (p. 27):** first-file divergence ~25% of bugs across repeats.
- **Table 16 (p. 28):** best-of-3 minus mean-of-3 = 3.8 to 7.1 points. This is the price of nondeterminism in this setup.
- **Table 17, Figs 8–10 (p. 29–30, viewed):** extra models on partial subsets; descriptive only.
- **Tables 18–19 (p. 31):** evaluator validity; false-negative rate depends heavily on which AI judge.
- **Tables 20–21 (p. 32):** repair pilot; tiny but direction is clear.
- **Tables 22–24 (p. 33–34):** contamination controls.

## Key findings to cite (with page numbers)

- Best configuration: GPT-6 Astra on Mini-SWE-Agent, 86.1% file, 58.2% line, 72.6% block coverage (p. 6).
- 3 attempts per bug/config; flaky = block-coverage spread > 0.2 across attempts (p. 6).
- GPT-6 Astra flaky on 14/120 bugs; DeepSeek V4 Flash and HY3 on 36/120 (p. 7–8).
- GPT-5.5: 12/42 (29%) no-stack opaque bugs flaky with mean within-bug std 9.7 points, vs 2/16 (12%) and 3.7 points for no-stack method-named (p. 8).
- First source file read differs across the three repeats on 27–32 of 120 bugs (p. 27).
- Best-of-3 beats mean-of-3 by 3.8–7.1 block-coverage points (p. 28).
- Only 21.0% of parseable runs show late recovery; only 11.25% of successful runs (p. 9).
- Weak-evidence gap: GPT-6 Astra 94.8% on no-stack method-named vs 65.6% on no-stack opaque, a 29.2-point gap (p. 8).
- More tokens do not buy more coverage: Kimi K2.6 2.8M tokens/run for 62.0% vs GPT-6 Astra 130K for 72.6% (p. 7).
- Removing future commits cut leakage flags for GPT-5.4 from 28.3% to 1.1% of attempts (p. 33).
- A low-coverage diagnosis is worse than none for repair: gold-block touch 6.7% -> 0.0% (p. 32).
- Telemetry RCA benchmarks (OpenRCA, RCAEval, PetShop, AIOpsLab) described as "coarse-grained localization" (p. 3).

## Quotable sentences

> "Repeated attempts on the same bug can produce different diagnoses, so a single successful run can hide brittle behavior." (p. 8)

> "Non-determinism further compounds the problem: even a leading solution produces flaky diagnoses on 19% of incidents, rising to 29% on no-stack opaque reports." (p. 2)

> "Subtle differences in command choice can move runs into different evidence scopes" (p. 9)

> "Our core insight is that bug diagnosis does not inherently lack correctness signals. Rather, signals such as raised exceptions, crash sites, logs, and documentation require consistent evaluation and cross-checking before they become useful." (p. 10)

> "Model scaling can improve exploration, but it is not a substitute for reliable diagnosis control." (p. 8)

> "They typically operate over telemetry data and focus on coarse-grained localization." (p. 3)

> "These intervals ... capture sensitivity to which bugs are sampled, not rerun variability on a fixed bug, which we report separately as within-bug standard deviations and flaky-bug counts." (p. 22)

## Methodology weaknesses and things glossed over

- **Only 3 repeats.** A spread threshold of 0.2 on 3 samples is a crude flakiness test. With 3 runs, a bug that fails 1 in 10 times will often look stable. The flaky rates are likely underestimates. No justification for 3 or for 0.2.
- **Within-bug variance mixes two sources.** API sampling randomness and provider-side nondeterminism are not separated; temperature/seed settings are not reported (only "reasoning effort medium", p. 6). We cannot tell how much flakiness is sampling vs tool path.
- **"Flaky" ignores the direction.** A bug at 0/0/0.3 and a bug at 1/1/0.7 both count. The paper does not report how often the majority answer is correct.
- **Inconsistent dataset numbers.** 218 vs 219 gold blocks, 54 (45%) vs 55 (45.8%) multi-block, 28 (23%) vs 29 (24.2%) cross-file, median 5 vs 4 lines, 82 vs 83 "no exact method" (p. 2, p. 5, p. 17–18). ZK-2845 gold span 528–562 (Fig. 5, p. 16) vs 555–558 (p. 15, p. 28). GPT-5.3-Codex block 63.2 (Table 1) vs 63.3 (Table 9). Small, but for a benchmark paper it signals the release may differ from the paper.
- **Late-recovery proxy uses only 124 runs** out of 6,120, from Mini-SWE (21) and OpenCode (103), "parseable" ones (p. 26–27). Which runs and why they are parseable is not explained. Codex CLI is not included. The 21% number may not represent the main sweep.
- **Annotator agreement only on 51/120 incidents** (p. 18). The other 69 have no record. Selection of the 51 is not explained.
- **AI reviewers as judges with κ = 0.36** (p. 31). The false-negative estimate swings from 4.5% to 16.3% by judge. One reviewer (GPT-6 Astra) is also an evaluated model.
- **Harness comparison changes the prompt too.** Codex CLI/OpenCode prompts differ in wording and include the issue identifier (p. 21, p. 33). So "harness effect" is harness + prompt.
- **Attempt skipping not quantified.** Failed/invalid attempts do not take a slot (p. 26). If one model fails often on hard bugs and is retried until it gives valid JSON, that hides a reliability cost. Number of skipped attempts is not reported in the paper (only in the manifest).
- **Exploratory subsets not explained** (p. 29). Why models completed only 35–67 bugs is not said; incomplete runs could correlate with bug difficulty.
- **No cost in dollars for the main sweep.** Tokens are reported, but prompt caching (Opus only, p. 6) makes tokens not comparable as cost.
- **Performance bugs are 4/120** (p. 18). The benchmark says almost nothing about performance diagnosis, which is our area.
- **Evidence is mostly text.** Only 20 reports have logs and 7 have artifacts (p. 5). "Noisy multi-source evidence" is claimed but rarely present. No metrics, traces or kernel data.
- **Ground truth = historical fix.** They admit valid alternatives get zero (p. 19). Mention coverage helps, but its exact matching rule for function names in free text is not described.
- **Multiple comparisons not corrected** (p. 23), and they say so.
- **No held-out split.** It is a pure test benchmark; no tuning happens, so this is fine for them, but the harness designs they recommend are not tested on it.

## Open questions the paper leaves

- How many repeats are needed for a stable flakiness estimate? Does flakiness rise with 5 or 10 runs? — Our repeat-run plan can answer this for our setting by running more than 3 repeats on a subset and showing how the flaky rate changes with k.
- Does giving the agent a structured procedure (explicit reasoning structure) reduce flakiness? The abstract blames "a lack of explicit reasoning structure" (p. 1) but never tests a structured procedure. — **Yes, our work can answer this directly:** agent with correct blueprint vs no blueprint, repeated runs, compare flaky rates.
- Do deterministic analysis tools with a verdict line (a cheap correctness check) reduce tool-call nondeterminism? Design Implications 1 and 3 propose this but do not test it (p. 9–10). — Our blueprints' tools are exactly that; we can measure it.
- Is flakiness from sampling or from tool path? Same-seed / temperature-0 runs would separate them. — We could run a temperature-0 control on our local Qwen.
- How do agents do when the evidence is rich telemetry instead of a short report? — Our kernel-trace setting is the opposite end: lots of evidence, no text report.
- Would hypothesis-separated context (Design Implication 2) help? Not tested.

## How we can use it

- **Related-work sentence (draft):** "Jiang et al. (2026) evaluate 17 agent configurations on 120 real distributed-system bugs and find that even the best agent gives different diagnoses across three repeats on 12% of bugs, and up to 29% when the report gives weak evidence. They attribute this to divergent tool-call paths and the lack of a cheap correctness check. Our blueprints address both: a fixed procedure narrows the search path, and each decision rule is a tool with a verdict line."
- **Method to borrow:**
  - Repeats: at least 3 attempts per (problem, condition); average within problem, then across problems with equal weight (p. 6, p. 22).
  - Report flaky count (spread > 0.2, or for our binary verdict: "not all repeats agree") and mean within-problem std, **broken down by condition** (correct / wrong / no blueprint) and by evidence strength (p. 8).
  - Bug-level (here: problem-level) bootstrap with 10,000 replicates and a fixed seed; paired bootstrap by problem ID for condition comparisons (p. 22–23). State clearly that these CIs are not rerun variance.
  - Leave-one-group-out check (for us: leave one application or one problem family out) (p. 25).
  - Attempt selection rule fixed in advance: first k valid attempts by run ID, score-independent; record skipped attempts in a manifest (p. 26). Fits our frozen protocol.
  - Best-of-k vs mean-of-k "headroom" table (p. 28) to show how much is lost to inconsistency.
  - First-tool-call divergence scan over trajectories (p. 27): for us, did repeats call the same blueprint tools in the same order?
  - Leakage guard: scan reasoning and tool I/O for run IDs, problem labels, fault names in paths (p. 32–33). Our run directories contain the category/problem name (`runs/<category>/<problem>/...`), which is exactly the "workspace path exposes the issue ID" leak they found. We must anonymize paths given to the agent.
  - Score-blinded audit of a sample of wrong answers to check if the scorer is too strict (p. 31).
  - Report tokens and calls per run next to accuracy (p. 7).
- **Compare with our results:** Their best-model flaky rate (12–19%) is a reference number. If our agent with the correct blueprint shows a much lower disagreement rate across repeats, that is a clean, citable contrast. Their file-vs-block gap is like our "right family vs right mechanism" gap.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer can say "single runs of an LLM agent are not reliable; report repeats and variance" — this paper is the evidence for that demand and the template for answering it. Another: "your evaluation may leak the label through file paths" — their G.2 shows this really happens (28.3% flagged before cleanup). (No PLAN.md ids checked; to map.)
- **Threats a reviewer could raise against us based on it:**
  - Too few repeats, or no flakiness reporting per condition.
  - Leakage through directory names, run IDs, or problem names visible to the agent.
  - Our ground truth (injected fault label) is cleaner than theirs, but a reviewer may ask whether an agent could name a correct but different mechanism and be scored wrong; we should do a blinded audit of wrong answers.
  - Harness and prompt confounded; keep the prompt fixed across blueprint conditions.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Agentic RCA:** direct link. It studies LLM agents diagnosing root causes and measures their nondeterminism, the main concern of our repeat-run plan.
- **Expert knowledge encoding:** the paper does not encode expert knowledge at all. Agents get a plain prompt and shell tools. Its failure modes (tunnel vision, no correctness check, tool-path divergence) are exactly what our blueprints (procedure + decision-rule tools with verdict) aim to fix. It even says the gap comes from "a lack of explicit reasoning structure" (p. 1). This is a strong motivation citation for us.
- **Data/modality:** source code + text issue reports, sometimes logs and stack traces. No metrics, no distributed traces, no kernel traces. It calls telemetry-based RCA benchmarks "coarse-grained" (p. 3). We can position kernel-trace RCA as going below service-level localization to the mechanism, which is a different kind of "fine-grained" than their code-level one.
- **Performance:** only 4/120 bugs are performance bugs (p. 18). No direct link to performance tracing itself.

## To verify

- Proceedings pages and DOI for the NeurIPS 2026 version (not printed in the arXiv PDF).
- Exact title capitalisation in the proceedings.
- What the "10 failure patterns" in the abstract are (p. 1); Table 6 lists 7 root-cause types (p. 18).
- Whether the released benchmark has 218 or 219 gold blocks, and the correct ZK-2845 gold line range (p. 5, p. 15–17, p. 28).
- Number of skipped/invalid attempts per configuration (only in the released manifest, p. 26).
- Sampling temperature / seed for model calls (not stated).

## Terms

- Block coverage: share of the human-labelled root-cause code blocks that the agent's answer touches; the paper's main score.
- Block precision: share of the blocks the agent named that are actually part of the root cause.
- Mention coverage: whether the agent's text explanation names the correct functions, even if its structured block answer is wrong.
- Flaky bug: a bug where block coverage differs by more than 0.2 between the repeated attempts of the same configuration.
- Harness: the agent program around the model (tools, loop, prompt format), e.g. Mini-SWE-Agent, Codex CLI, OpenCode.
- Opaque report: an issue report that names no gold method, file or class.
- Cross-component: the first crash stack frame is in a different component than the code that holds the bug.
- Tunnel vision: the agent commits early to a plausible local explanation and does not go back to search elsewhere.
- Late recovery: a run whose final answer files were not among the first two source files it opened.
- Leakage guard: a scan of the agent's reasoning and tool inputs/outputs for the hidden bug ID, to catch it looking up the known fix.
- Closed-book probe: asking the model to diagnose without repository or tools, to test whether it remembers the answer from training.
- Bug-level bootstrap: resampling bugs with replacement many times to get a confidence interval for the average score.
- Paired bootstrap: resampling the per-bug score difference between two configurations, which gives tighter comparisons than separate intervals.
- Leave-one-system-out: recomputing the result with all bugs of one system removed, to check that no single system drives it.
- Best-of-k headroom: the gain from taking the best of k repeated attempts instead of their average; shows what is lost to inconsistency.
- Krippendorff's alpha: an agreement score between annotators; 1 means perfect agreement, 0 means chance level.
- Cohen's kappa: agreement between two raters corrected for chance; 0.36 is only fair agreement.
- Gray failure: a partial failure with unclear symptoms where the system looks healthy to some observers but not others.
