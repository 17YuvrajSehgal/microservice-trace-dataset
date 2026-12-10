# OpsHarness: a self-evolving harness that turns a general agent into an RCA expert

## Citation

- **APA:** Huang, H., Lyu, J., Jiang, Z., Liu, J., He, X., Zhang, T., Xiang, W., & Lyu, M. (2026). From general agents to RCA experts: A self-evolving harness for root cause analysis. *arXiv preprint* arXiv:2608.25661v1 [cs.SE].
- **In-text:** (Huang et al., 2026)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/self-evolving-rca-harness/paper.pdf`
- **Version:** Preprint (arXiv v1, dated 26 Aug 2026, p. 1). Not peer reviewed as far as the PDF shows. Page numbers are the 12 PDF pages and may differ in any published version.
- **Cite key:** huang2026opsharness

```bibtex
@misc{huang2026opsharness,
  author        = {Haiyu Huang and Jiewei Lyu and Zhihan Jiang and Jinyang Liu and Xiao He and Tieying Zhang and Wu Xiang and Michael Lyu},
  title         = {From General Agents to {RCA} Experts: A Self-Evolving Harness for Root Cause Analysis},
  year          = {2026},
  eprint        = {2608.25661},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note          = {Preprint, v1}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest prior work on how an RCA agent stores and reuses expert knowledge. OpsHarness puts expert knowledge outside the agent (like our blueprints), but it **mines** that knowledge automatically from past diagnoses, while we **write and verify** blueprints by hand with dedicated trace tools. It uses metrics, logs and app traces (OpenRCA, RCAEval incl. Sock Shop and Train Ticket), not kernel traces. Use it in related work, in the method (knowledge encoding, progressive disclosure vs our selector) and in discussion (a reviewer will ask "why not mine blueprints automatically?").

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (agent harness) + empirical evaluation |
| Data source | OpenRCA (335 cases, 3 enterprise systems), RCAEval (270 cases: Online Boutique, Sock Shop, Train Ticket), industrial "Company A" change-anomaly data (88 anomalies) (p. 7) |
| Scope (country, system, domain) | Microservice / cloud RCA; Company A = "a large commercial cloud service provider" (p. 3); authors from CUHK and ByteDance (p. 1) |
| Period | Not stated for the data. Models accessed mid-2026 (refs [40], [41], p. 12) |
| Sample size (N, unit) | 605 public cases; test = last 20% per sub-dataset in time order (p. 7-8); 88 industrial anomalies (p. 7) |
| Main method | Knowledge layers K0-K3 + "idea card" tool library on top of Codex / Claude Code / OpenCode; self-evolution from correct and wrong trajectories; dual-gate verification (pp. 4-7) |
| Evaluation (metric, baseline) | A@1, A@3, partial-credit Avg Score; tokens, time. Baselines: RCA-Agent, mABC, Direct general agent, ICL (3 retrieved rollouts), OpsHarness no-evolve, no-verify (p. 8) |
| Main finding (one line, with number) | Mean Final A@1 59.0% vs 36.1% for a bare general agent and 17.9% / 5.6% for RCA-Agent / mABC (p. 9) |

## Section-by-section notes

### Abstract

- Two ways SREs use LLMs for RCA today: use a general agent (Codex, Claude Code) or build a special RCA agent from scratch. Their study says the general agent now often wins (p. 1).
- The remaining gap is in the "harness", the layer outside the agent that gives it tools, knowledge and control logic (p. 1).
- OpsHarness: a data plane (layered knowledge + idea-card tools) and a control plane (setup, diagnose, evolve, verify) (p. 1).
- Headline: 59.0% top-1, +63.4% over a bare general agent, "4.02×" over baseline RCA agents (p. 1).
- Note: the abstract says the 59.0% is "across two public benchmarks and an industrial deployment" (p. 1), but in the body 59.0% is the public-benchmark mean only (p. 9). The industrial number is separate (0.74, p. 10).

### I. Introduction

- RCA locates the cause from metrics, logs and traces. An incident can take an on-call engineer tens of minutes to localize (p. 1).
- Older RCA: dependency graphs, causal inference, spectrum analysis. Newer LLM RCA agents build the whole loop (ReAct, code execution, planning) from scratch (p. 1).
- Claim: general agent frameworks are mature now, so rebuilding them is hard to beat. Bare Codex (GPT-5.5) answers 45% of OpenRCA vs 32% for OpenRCA's RCA-Agent (p. 1).
- Even so, Codex (GPT-5.5) averages only 51.2% on their test data (p. 1). Failure analysis says the cause is missing diagnostic expertise and system familiarity, "much like a broadly capable engineer newly joining a team" (p. 1).
- Two properties a harness should have: (1) sit outside the general agent and reuse it; (2) self-evolve, learning system-specific experience incident by incident (p. 2).
- Contributions: OpsHarness, "the first self-evolving external agent harness for RCA" (p. 2); evolution from positive and negative trajectories with dual-gate verification; experiments on two benchmarks + industry (p. 2).

### II. Background and Related Work

- LLM RCA work: RCAgent, RCA-Agent, mABC and Flow-of-Action (role agents "under SOPs"), RCACopilot, Xpert, in-context approaches (p. 2).
- Their critique: almost all build a specialized agent fitted to one system; they cannot use fast-improving general agents and "remain fixed frameworks that do not learn" (p. 2).
- Harness engineering: agent = model + harness (tools, context, memory, control loop, evaluation). Cites CoALA, harness surveys, SWE-agent's agent-computer interface, MemGPT, skill libraries (Voyager, ExpeL, Anthropic Agent Skills) (p. 2).
- They define an **external harness**: a task-specific layer that wraps a whole general agent. Examples in the Dev domain: Superpowers, oh-my-codex. They claim such layers are "largely missing" for Ops (p. 3).

### III. Motivation

**A. External harness is now the key (p. 3).**
- Four backbones (GPT-5.5, Claude Sonnet 4.6, GLM-5.2, DeepSeek-V4) x two benchmarks. Compare general agent (Codex or Claude Code) vs specialized (RCA-Agent, mABC) (p. 3).
- General agent overall top-1 averages 36.1% vs 17.9% RCA-Agent and 5.6% mABC (p. 3, Table I).
- On RCAEval the gap is widest: RCA-Agent (built for OpenRCA) drops to 5.1%, general agent 38.0% (p. 3).
- Reason given: RCA-Agent's failures come from weak general agent skills, e.g. brittle error recovery and "lazy" short reasoning chains (p. 3).
- Failure example: on an OpenRCA Telecom case the bare agent blamed a network-error counter on host os_022 (largest absolute jump, but chronically noisy). True cause: CPU saturation on container docker_003, a modest shift from a near-zero baseline (p. 3). They call this missing system-specific knowledge, not a model limit.
- Finding 1 / Implication 1: build an external harness around general agents (p. 3).

**B. Self-evolution is decisive (pp. 3-4).**
- Incidents recur: "36.2% of incidents with recorded troubleshooting guides occur at least twice" (p. 3, citing [44]).
- Company A case (Fig. 2, p. 4): SRE first blamed a DB connection-close fault (DB active sessions fell 391 to 52, connections rejected in about 40 ms). 30 minutes later the fix did not help. Real cause: CPU on an associated container went from 1.6% to 98%, causing a RemoteProcess latency spike (p. 4). Lessons recorded: the propagation chain, and the caveat that DB session counts fluctuate under load. Six days later the same SRE used the lesson on another service and solved it fast (p. 4).
- TSG evidence: Microsoft has over 4,000 TSGs; attaching the right TSG cut severity-2 time-to-mitigate from about 18 to 13 hours, but TSGs are written and run by hand (p. 4, citing AutoTSG [45]). Over 90% of 152 high-severity incidents were mitigated with such procedures (p. 4, [4]).
- Finding 2 / Implication 2: self-evolution must be a core harness capability (p. 4).

### IV. OpsHarness Design

**A. Overview (p. 4).** Data plane h = (K, T): knowledge store K and tool library T. Control plane: setup, diagnose, evolve, verify, plus an observability subsystem that records each run.

**B. Layered operational knowledge (pp. 4-5).**
- K0: general RCA knowledge, shipped in root files like AGENTS.md or CLAUDE.md, loaded every time (p. 4).
- K1: system profile (schema, on-disk layout, component inventory), built by setup, read fully at start. It "replaces a per-dataset adapter" (p. 4).
- K2 and K3 are mined. They form a directed graph G = (O, E, R): operations are nodes, an edge means "a sensible next move", rules are annotations (p. 4).
- K2 = workflow skeletons, i.e. paths in the graph (e.g. confirm front-end KPI window, localize top-down, separate cause from propagation) (p. 5).
- K3 = operations (e.g. "isolate container from node CPU", "pivot on the caller of a failed trace") and rules r = (condition, action/caveat, polarity +/-). Negative rules are anti-patterns (p. 5).
- **Progressive disclosure:** K0, K1 always loaded. K2 workflows have short summaries; the agent loads the summaries, picks one workflow, loads it fully, and that pulls in the relevant K3 items (p. 5). This is a soft selector inside the agent's context.

**C. Idea-card tool library (p. 5).**
- Tools are "idea cards": natural-language specs of an algorithm (idea, pseudocode, input/output, when to use, parameters). The agent writes the code at diagnosis time (p. 5).
- Reason: data layouts differ across systems and even windows, so a hard-coded script breaks; code written against the live schema is "more likely correct" (p. 5). No evidence is given for this choice.
- Menu first, then only the cards needed. At cold start, only placeholders; evolve turns recurring code from correct runs into new cards (p. 5).

**D. Diagnosis lifecycle (pp. 5-6).**
- Setup: user points at telemetry; it samples data, detects semantic columns, writes K1 and a profile YAML, "no per-dataset code" (p. 6).
- Diagnose: top-down, narrows when / where / why, cross-checks modalities ("metrics confirm, logs explain, and traces show the impact path"). Output: ranked list of (component, fault type, onset time) (p. 6).

### V. Self-Evolving in OpsHarness

**A. Trajectory mining (p. 6).** A diagnosis block between slash-command markers = one trajectory. A feedback hook asks the user for thumbs-up/down and the actual root cause. Label = (accuracy in {correct, partial, wrong}, cost). Positive set = correct, negative set = wrong. Partial runs are not in either set.

**B. Evidence mining and proposal synthesis (p. 6).**
- A proposal is a set of atomic edits: {add, update, delete} x {SKEL, OP, RULE, TOOL} (p. 6).
- From correct runs: recurring order becomes a skeleton; recurring move becomes an operation; recurring code becomes a tool card; recurring observation becomes a positive rule. Formally "add o when freq(o, D+) ≥ ρ", but this is "a criterion the evolver approximates by reasoning over the labeled batch" (p. 6). So the threshold is not really applied; the LLM decides.
- From wrong runs: find the divergence point (first step inconsistent with the true cause). Compare with a correct run of a similar incident; skipped moves become the fix. Recurring misleaders become negative rules (p. 6).

**C. Dual-gate verification (pp. 6-7).**
- Sandbox copy of the harness; apply the proposal there (p. 6).
- Inner gate on the source cases: accuracy must not drop, cost must not rise by more than max(5% of current cost, 1), and at least one must strictly improve (p. 7, eq. 9-10).
- Outer gate on a testbed B: non-regression only. B is resampled before each evolution by clustering accumulated cases by fault family and time, stratified, sized to the evolve window, disjoint from the mined cases. Cases stored as "truth-free task prompt with a privately held label" (p. 7).
- If a gate fails, the evolver refines using failing cases, up to three rounds, then discards (p. 7).

### VI. Evaluation

**A. Setup (pp. 7-8).**
- OpenRCA: 335 cases, Telecom, Bank, Market; 46 nodes, 68 containers, 176 service meshes, 28 root-cause categories (p. 7).
- RCAEval: 270 cases over Online Boutique, Sock Shop, Train Ticket; chaos-injected CPU, memory, network, disk, code faults; 97 entities, 87 microservices, metrics + logs + traces (p. 7).
- Industrial: Prometheus telemetry in a distributed log store; 773,340 data points; 88 confirmed anomalies in change windows; labels from SRE feedback plus raw logs (p. 7).
- Split: last 20% in time order = test; first 80% = warm-up (self-evolution, or the retrieval pool for ICL) (pp. 7-8).
- Backbones: GPT-5.5, Claude Sonnet 4.6, GLM-5.2, DeepSeek-V4. Claude Opus excluded as too expensive for production volume (p. 8).
- Six frameworks: RCA-Agent, mABC, Direct, ICL (three correct rollouts of most similar past queries), OpsHarness (no-evolve) = Day-0 substrate, OpsHarness (full). Claude Sonnet runs on Claude Code; the others on Codex (p. 8).
- Metrics: A@k (whole root-cause tuple in top-k), Avg Score (partial credit), tokens and time per case (p. 8).

**B. RQ1 effectiveness (pp. 8-9).**
- Mean Final A@1 over backbones: OpsHarness 59.0%, no-evolve 41.4%, ICL 38.4%, Direct 36.1%, RCA-Agent 17.9%, mABC 5.6% (p. 9).
- Decomposition: substrate +5.3 points (36.1 to 41.4), self-evolution +17.6 (to 59.0), total +22.9 points (p. 9).
- Substrate helps weak models most: DeepSeek-V4 Direct 20.3% to no-evolve 31.6%. On GPT-5.5 almost nothing (51.2 to 52.8) (p. 9).
- ICL barely helps (38.4 vs 36.1) and Avg Score drops slightly (67.0 vs 68.8). Their reading: raw examples are not distilled best practice (p. 9).

**C. RQ2 contribution of each design (p. 9).**
- Continuous mode over the **training** split; stream cut into 12 windows; one evolution per window; mean A@1 per window; all four backbones (p. 9).
- Full OpsHarness roughly doubles from first to last window (0.4 to 0.9 GPT-5.5, 0.5 to 0.9 GLM-5.2). Final-window mean 0.83 full vs 0.43 no-evolve (p. 9).
- No-verify rises then stalls or falls; final-window mean 0.33, below no-evolve. DeepSeek-V4 no-verify falls from 0.4 to 0.0 (p. 9).
- Example of overfitting: after repeated network-case failures the evolver up-weighted network anomalies; next window, CPU and memory cases that were correct became wrong (p. 9).
- 37% of proposals rejected by the gate; accepted ones need 1.7 attempts on average (p. 9).
- Table III, artifacts on "one system": 6 skeletons, 19 operations, 21 rules, 11 persisted tools (p. 9).

**D. RQ3 overhead (pp. 9-10).**
- Per case: OpsHarness ~106k tokens, 325 s; Direct 112k, 317 s; ICL 106k, 308 s. Specialized agents use 1.7x-2.7x the tokens and 2.3x-3.5x the time, "mostly because they retry and re-plan more" (pp. 9-10).
- Non-diagnosis stages per pass: setup 0.82M tokens / 412 s; evolve 0.75M / 184 s; verify 1.55M / 421 s. Verify is 49.8% of the token bill (p. 10).
- On-disk footprint ~228 KB: tools 106 KB, skills 95 KB, evolved knowledge 27 KB (p. 10).

**E. RQ4 industrial (p. 10).**
- Codex and OpenCode, three models each. Mean A@1 0.74 vs 0.24 for Direct, ~3x (p. 10).
- Open stack: OpenCode + GLM-5.2 0.73, + DeepSeek-V4 0.57 (vs 0.23 and 0.12 Direct) (p. 10).
- Case study over three days: setup on day 1; day 2 an entity-lookup failure, right cause (DB sync fault) only at rank 3; SRE gives one line of feedback; evolve within the hour; day 3 the same failure recurs and is ranked top-1 in under 2 minutes (p. 10).

### VII. Discussion

- System change: worst case falls back to cold start (41.4% vs 36.1% Direct) because K0 stays valid; re-run setup; stale rules get update/delete (p. 10). No experiment backs this; it is an argument.
- Failure cases: mostly first encounters with an unseen fault mode; the rest are "too tangled". They sampled the tangled ones and "over 75% are also undiagnosable by human operators" (p. 10). Sample size and procedure not given.

### VIII. Threats to Validity

- Non-determinism: they aggregate over four backbones, two agent frameworks and six sub-datasets "rather than single runs" (p. 10). This is not repetition; each cell is still one run.
- Leakage: memorization is ruled out because Direct only reaches 36.1% (pp. 10-11). Temporal split; a "guard script" blocks access to labels during diagnosis (p. 11).
- No external-validity or construct-validity discussion.

### IX. Conclusion

- Leverage moves "from building an agent to building the harness around one" (p. 11). Repeats 63.4% and 4.02x (p. 11).
- No future-work section. No code or artifact link is given anywhere in the PDF.

## Tables and figures explained

All figures and tables below were viewed as page images.

- **Fig. 1 (p. 1):** cartoon of a general agent "supercharged" by OpsHarness (skills, knowledge, observability, verification, self-evolve). No data.
- **Table I (p. 3):** top-1 of general vs specialized agents. GPT-5.5 Codex 51.2 overall vs RCA-Agent 16.8, mABC 9.4. DeepSeek-V4 is the one case where RCA-Agent beats Codex on OpenRCA (28.0 vs 20.2), but loses overall (14.9 vs 20.3). The numbers equal the Direct / RCA-Agent / mABC rows of Table II (e.g. 44.9 = mean of 54.5, 57.1, 23.2). So the "motivation study" is the same test-set run, not an independent experiment.
- **Fig. 2 (p. 4):** the Company A SRE story (DB session drop misleads; container CPU 1.6% to 98% is the cause; lesson reused on June 21). A narrative, one incident.
- **Fig. 3 (p. 5):** architecture. Data plane: K1 profile (schema, components, telemetry paths, time format, docs/SOP, tools), K0, K2, K3 operations, K3 rules; tool menu categories (anomaly detection, root-cause localization, log analysis, trace analysis, topology, utility) and an example card "Z-Score Anomaly Detection" (idea, input, output, cost low, when to use: single-metric spike). Control plane: four slash commands, observability (session ID, trajectory JSON), hooks (inject knowledge, ask feedback, check policy, trigger evolve), feedback.
- **Fig. 4 (p. 7):** the loop: trajectory mining (collect, denoise, build, label) -> evidence mining (positive patterns, negative anti-patterns -> proposals over operation, tools, skeleton, notes/rules) -> staged verification (sandbox, dual gate, apply or reject).
- **Table II (p. 8):** main result, 4 backbones x 6 frameworks x 6 sub-datasets, A@1 / A@3 / Avg.
  - Final A@1 per backbone for OpsHarness vs Direct: GPT-5.5 66.0 vs 51.2 (+14.8 points); Sonnet 4.6 55.7 vs 26.8 (+28.9); GLM-5.2 65.8 vs 46.2 (+19.6); DeepSeek-V4 48.4 vs 20.3 (+28.1).
  - Final A@1 is the unweighted mean of six sub-dataset A@1 values. My check: (72.7+64.2+37.1+72.2+77.8+72.2)/6 = 66.0 for GPT-5.5, matches.
  - Test sets are tiny. Telecom A@1 values are multiples of 9.1 (1/11), so about 11 test cases; RCAEval systems are mostly multiples of 5.6 (1/18), so about 18. One case on Telecom moves A@1 by 9 points. Some cells do not fit (DeepSeek-V4 OpsHarness Online Boutique 53.3 / 73.3 = x/15; Market values like 37.1 and 26.8 fit different denominators), so the per-cell N is unclear and may differ between methods.
  - Market is hardest for everyone (best A@1 42.9).
  - Gains of no-evolve over Direct are not uniform: GPT-5.5 Bank drops 57.1 to 46.4; DeepSeek-V4 Telecom 18.2 to 27.2 but Codex(ICL) on Telecom 36.4 is higher.
  - A@3 and Avg Score are near the ceiling on RCAEval for most general-agent rows (Avg 85-98), so RCAEval separates methods mainly at A@1.
- **Fig. 5 (p. 9):** per-window A@1 on the training stream, 12 windows, three variants, four panels. From the image: full OpsHarness ends near 0.9 (GPT-5.5), 0.8 (Sonnet), 0.7 (DeepSeek), 0.9 (GLM). No-verify ends near 0.5, 0.2, 0.0, 0.6. No-evolve ends near 0.4, 0.4, 0.2, 0.6. Curves are noisy (e.g. GPT-5.5 no-evolve dips to 0.1 at window 4). "Below even no-evolve" holds on average but not per panel: on GPT-5.5 no-verify (0.5) ends above no-evolve (0.4), on GLM they tie at 0.6. Values move in 0.1 steps, which hints at small windows; window size is not given. No error bars, one run.
- **Table III (p. 9):** artifacts evolved on "one system" (not named). Recall = fraction of test cases that load the artifact; "Precision" = fraction of correct cases in which it was recalled (p. 9). Skeletons: recall 91.7, precision 73.5; operations 82.5 / 84.3; rules 64.7 / 85.1; tools 61.0 / 77.2. The "precision" definition reads like P(recalled | correct), not the usual P(correct | recalled), so the name is confusing and the numbers do not show the artifacts cause correct answers.
- **Fig. 6 (p. 10):** cost per case, blue RCAEval, green OpenRCA. Time (s): OpsHarness 216/435, Direct 192/441, ICL 187/429, mABC 1062/1229, RCA-Agent 639/872. Tokens (K): OpsHarness 81/131, Direct 79/145, ICL 76/135, mABC 164/207, RCA-Agent 308/271. So OpsHarness is about the same as Direct: slightly more on RCAEval, slightly less on OpenRCA.
- **Fig. 7 (p. 10):** per-pass stage cost: tokens setup 26.2% (0.82M), evolve 24.0% (0.75M), verify 49.8% (1.55M); time 40.5% (412 s), 18.1% (184 s), 41.4% (421 s); storage tools 46.4% (106 KB), skills 41.5% (95 KB), evolved knowledge 12.0% (27 KB). Meaning: one evolve+verify cycle costs about 2.3M tokens, roughly 20 diagnoses at 106k each. With 12 cycles that is ~28M tokens of learning cost that the per-case numbers do not include.
- **Fig. 8 (p. 10):** industrial A@1, Direct vs OpsHarness. Codex: GPT-5.5 0.33 vs 0.88, GLM-5.2 0.24 vs 0.76, DeepSeek-V4 0.18 vs 0.60. OpenCode: 0.31 vs 0.87, 0.23 vs 0.73, 0.12 vs 0.57. Mean 0.24 vs 0.74. The split and test size for the 88 anomalies are not stated.

## Key findings to cite (with page numbers)

- Mean Final A@1 over four backbones: OpsHarness 59.0%, no-evolve 41.4%, ICL 38.4%, Direct 36.1%, RCA-Agent 17.9%, mABC 5.6% (p. 9).
- Self-evolution adds 17.6 points; the static substrate adds 5.3 points (p. 9).
- On the strongest backbone (GPT-5.5) the static harness adds little (51.2 to 52.8); the gain "comes almost entirely from self-evolution" (p. 9).
- Removing verification: final-window A@1 0.33 vs 0.43 no-evolve and 0.83 full (p. 9).
- 37% of proposals rejected; 1.7 attempts per accepted proposal (p. 9).
- Per-case cost ~106k tokens, 325 s, on par with Direct 112k, 317 s (p. 9).
- One evolution cycle: 0.75M tokens evolve + 1.55M verify (p. 10).
- Industrial: 0.74 vs 0.24 A@1 (p. 10).
- General agents beat from-scratch RCA agents on every backbone (36.1% vs 17.9% / 5.6%) (p. 3).
- "36.2% of incidents with recorded troubleshooting guides occur at least twice" (p. 3, from [44]).
- Arithmetic note: "4.02×" equals (59.0 − 11.75) / 11.75, where 11.75 is the mean of 17.9 and 5.6. So it is a 402% relative gain, i.e. about 5.0 times the accuracy. "63.4%" = 59.0 / 36.1 − 1. My own calculation, not stated in the paper.

## Quotable sentences

> "the key to effective LLM-based RCA lies in a well-built external harness" (p. 2)

> "A general agent behaves like a broadly capable engineer who is new to the team, in that it brings reasoning ability but lacks diagnostic expertise." (p. 3)

> "the artifacts defining SRE expertise—TSGs, diagnostic skills, and fault-propagation patterns—are learned from past incidents but largely maintained manually or in practitioners' heads." (p. 4)

> "A mined proposal is a hypothesis, not yet an improvement." (p. 6)

> "what compounds is mined experience, not raw recall of past cases." (p. 9)

> "With capable general agents, the leverage in LLM-based RCA moves from building an agent to building the harness around one." (p. 11)

## Methodology weaknesses and things glossed over

- **One run per cell, no variance.** They call aggregation over backbones and datasets a fix for non-determinism (p. 10). It is not. No repeats, no confidence intervals, no significance tests. With ~11-18 test cases per sub-dataset (inferred from Table II, p. 8), one case changes A@1 by 5-9 points.
- **Test-set sizes are not reported** and the denominators in Table II do not all match (p. 8). We cannot tell whether some runs failed or were dropped.
- **Perfect feedback assumed.** Evolution uses the true root cause from the user or ground truth (p. 6). In the benchmarks this is the dataset label. Real SRE feedback is late, partial or wrong; the effect of noisy feedback is not tested.
- **Unclear whether the harness keeps evolving during the test 20%.** The text says warm-up is for self-evolution (p. 7-8), and the industrial case evolves on-line (p. 10). Not stated for Table II.
- **RQ2 is measured on the training stream** (p. 9), with the outer-gate testbed also drawn from accumulated cases (p. 7). The learning curves are not held-out results.
- **"Each design contributes" is only partly tested.** Ablations remove evolution or verification. There is no ablation of K2 vs K3 vs tool cards, progressive disclosure, or idea cards vs persisted scripts. The idea-card argument (p. 5) has no experiment.
- **Table III is on one unnamed system** and uses a confusing "precision" (p. 9).
- **Leakage argument is weak.** "Direct reaches only 36.1%, so memorization cannot explain our gains" (pp. 10-11) does not exclude that K0 was written with knowledge of these public benchmarks. K0 content is not shown.
- **No code or artifact release** mentioned. K0 text, cards and prompts cannot be inspected.
- **The baselines are weak picks.** mABC scores 2.5-9.4% (p. 8), and RCA-Agent was built for OpenRCA only. Beating them by "4.02×" says little. The fair comparison is vs Direct and ICL.
- **Unequal frameworks.** Sonnet only on Claude Code; others on Codex (p. 8). The Sonnet result mixes model and framework.
- **Learning cost hidden in the headline.** Per-case cost excludes ~2.3M tokens per evolve+verify cycle (p. 10). "Amortize over many later diagnoses" is not quantified.
- **Abstract mixes the scopes** (59.0% presented as including industrial data, p. 1 vs p. 9).
- **Discussion claims without data:** graceful degradation under system change (p. 10) and "over 75% are also undiagnosable by human operators" (p. 10), sample size unknown.
- **Industrial evaluation details missing:** how many of the 88 anomalies were test cases, how Direct was set up, who labelled (p. 7, p. 10).
- **Data modality:** only metrics, logs and app traces. No discussion of mechanisms that these cannot see (scheduler, cgroup throttling, I/O wait), even though their own examples are CPU saturation cases (p. 3, p. 4).

## Open questions the paper leaves

- How much of the gain comes from the knowledge being correct vs merely present? They do not inject wrong knowledge. **We can answer this:** our wrong-blueprint condition measures harm from wrong expert knowledge.
- Is mined knowledge as good as expert-written knowledge? No comparison with hand-written TSGs/SOPs. **We can partly answer:** our blueprints are hand-written and verified; a mined-vs-written comparison on our data is possible future work.
- How does self-evolution behave with noisy or wrong feedback? Not tested. Our work does not answer this directly.
- Does progressive disclosure pick the right workflow? They never measure selection accuracy of K2. **We can answer this:** our selector is evaluated separately.
- Do idea cards (code written on the fly) beat persisted, tested tools? No experiment. **We can answer part:** our blueprint tools are persisted and tested in a tools-only sweep; CTF kernel traces have a fixed format, so their schema-drift argument is weaker for us.
- Does any of this transfer to kernel-level root causes (scheduling, cgroup limits, locks, I/O)? Not studied. **This is our space.**
- What is the variance across repeats? Unknown. We should report repeats to avoid the same critique.

## How we can use it

- **Related-work sentence (draft):** "OpsHarness (Huang et al., 2026) wraps a general coding agent with layered operational knowledge and tool cards that it mines from past diagnoses and admits only after a two-gate check; it works on metrics, logs and application traces. Our blueprints instead encode each problem type as a written, verified procedure with its own kernel-trace tools, so the knowledge is checked against labelled runs before the agent sees it."
- **Method to borrow:**
  - Their split of knowledge into always-loaded (K0/K1) and on-demand (K2/K3) parts is the same idea as our selector + one blueprint. We can cite it as support for loading only one blueprint.
  - Positive and negative rules (anti-patterns, p. 5) map to our "limits" and misleading-signal notes; we could make "what can mislead" an explicit blueprint field.
  - The dual gate (better on source, no regression on held-out) is a good model if we ever let the agent edit blueprints: any change must pass our dev set and not regress on others.
  - Report per-stage cost like Fig. 7 (setup / authoring / per-case).
- **Compare with our results:**
  - RCAEval includes Sock Shop and Train Ticket (p. 7) with chaos faults (CPU, memory, network, disk, code). Their A@1 on Sock Shop 50-78% and Train Ticket 61-89% for OpsHarness (p. 8) is a reference point, but from different data (no kernel traces, different faults), so only a loose comparison.
  - Their cost per case (~106k tokens, ~5 min, p. 9) is a reference for our cost section.
  - Their Fig. 2 and Telecom example are both container CPU saturation hidden behind noisy metrics (p. 3, p. 4). Our kernel traces show CPU throttling and run-queue waits directly; this is a concrete argument for the kernel modality.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer threat: "Why hand-write 74 blueprints if a harness can mine them?" Answer: their mined knowledge needs correct labels for every incident and many cycles (~2.3M tokens per cycle); ours is verified up-front on labelled runs, and kernel mechanisms need purpose-built tools, not z-score cards. We should still state the authoring cost of blueprints honestly.
  - Reviewer threat: "Bare general agents are strong now; is the blueprint gain real?" They show a static harness adds little on the strongest model (+1.6 points GPT-5.5, p. 9). We must show our no-blueprint condition with a strong model and report the gain per model.
  - Reviewer threat on evaluation: they use a temporal 80/20 split and one run per cell. Our frozen dev/test protocol and repeats are stronger; say so.
  - Leakage: their guard script blocking labels (p. 11) is a practice we should also document (the agent cannot read run labels or fault-state files).
  - No plan IDs (e.g. R1.2) are in the brief, so none are listed here.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Strong link to the agentic RCA part. It is the closest work on reusable expert knowledge for an RCA agent: layered knowledge, workflow skeletons, positive/negative rules, tool cards, progressive disclosure. Our blueprints are a hand-written, verified version of K2+K3+T for one problem type each.
- Observability data: metrics, logs and distributed traces only (p. 6, p. 7). No kernel traces.
- Kernel link is indirect: both of their motivating failures are container CPU saturation that metrics show weakly (p. 3, p. 4). Kernel scheduling and cgroup events would show this directly. This supports our modality choice, but the paper does not say this.
- Shares two apps with us (Sock Shop and Train Ticket, via RCAEval, p. 7).

## To verify

- DOI or published venue: none in the PDF. Check arXiv 2608.25661 for later versions or a venue.
- Author name "Michael Lyu" is printed this way (p. 1); likely Michael R. Lyu, but keep as printed until checked.
- Exact test-set size per sub-dataset (not reported; my estimates from Table II denominators, p. 8).
- Whether OpsHarness evolves during the test 20% in Table II (not stated).
- Whether code/artifacts are released (no link in the PDF).
- The cited stats (36.2% recurrence [44], Microsoft TSG 18 to 13 hours [45], >90% of 152 incidents [4]) come from other papers; check the originals before reusing.

## Terms

- Harness: the software layer around an LLM or agent that gives it tools, knowledge, memory and control logic for a task.
- External harness: a task-specific layer that wraps a whole general agent (e.g. Codex, Claude Code) instead of rebuilding the agent.
- Harness engineering: designing that surrounding layer as its own engineering problem.
- General-purpose agent: a ready agent framework (Claude Code, Codex, OpenCode) with built-in tool use, code execution and planning.
- Self-evolving harness: a harness that updates its own knowledge and tools from past diagnoses.
- Trajectory: the recorded sequence of steps and tool calls of one diagnosis run.
- Workflow skeleton: an ordered list of diagnosis steps that worked well before on a system (K2 in OpsHarness).
- Positive / negative rule: an if-then hint of what to do, or an anti-pattern of what not to trust.
- Idea card: a short text spec of an algorithm (idea, pseudocode, inputs, outputs, when to use) that the agent turns into code at run time.
- Progressive disclosure: loading only short summaries first and opening full knowledge only when needed, to save context.
- Dual-gate verification: a change is accepted only if it helps on the cases it came from and does not hurt on a separate held-out set.
- A@k (top-k accuracy): share of cases where the full correct root cause is in the agent's top k answers.
- ICL (in-context learning): putting a few solved examples into the prompt instead of training the model.
- TSG (troubleshooting guide): a written guide engineers follow to diagnose and fix a known kind of incident.
- Temporal split: using older cases for training and newer cases for testing, so no method sees the future.
- OpenRCA / RCAEval: public RCA benchmarks with labelled failure cases and telemetry (metrics, logs, traces).
- Backbone model: the LLM that powers the agent.
