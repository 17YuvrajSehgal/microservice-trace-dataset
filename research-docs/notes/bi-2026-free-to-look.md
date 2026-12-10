# Free to Look, Free to Reason: Simple LLM Harnesses Outdiagnose Hand-Crafted RCA Agents

## Citation

- **APA:** Bi, T., Zhang, X., Li, J., Wang, P., & Ma, M. (2026). Free to look, free to reason: Simple LLM harnesses outdiagnose hand-crafted root cause analysis agents. *arXiv preprint* arXiv:2610.35767v1 [cs.AI].
- **In-text:** (Bi et al., 2026)
- **PDF:** `research-docs/papers/round1/Bi_2026_FreeToLook.pdf`
- **Version:** preprint (arXiv v1, dated 26 Oct 2026, p. 1). No venue is printed. The layout is the ACM two-column template, so it may be under review at an ACM venue. Page numbers may differ in a published version.
- **Cite key:** bi2026freetolook

```bibtex
@misc{bi2026freetolook,
  author        = {Bi, Tingzhu and Zhang, Xun and Li, Jinglin and Wang, Ping and Ma, Meng},
  title         = {Free to Look, Free to Reason: Simple {LLM} Harnesses Outdiagnose Hand-Crafted Root Cause Analysis Agents},
  year          = {2026},
  eprint        = {2610.35767},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  note          = {Preprint, v1}
}
```

Affiliations: Peking University (Bi, Zhang, Wang, Ma) and Beijing University of Posts and Telecommunications (Li) (p. 1).

## Why it matters for our paper (2–4 lines)

This is the most direct threat to our blueprint claim. It says: on 90 validated microservice cases, a general harness (Codex, a SQL agent, even one LLM call) beats every published hand-crafted RCA agent (SOPs, fixed stages, role agents) by 12 to 24+ points of top-1 accuracy, on every model tested (pp. 1, 4, 10). A reviewer will ask: "Why do you need 74 hand-written blueprints? Did you compare against Codex/Claude Code on the raw trace?" We must answer it in the method, evaluation and discussion sections, with a matched free-harness baseline on our kernel-trace data.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical comparison + new benchmark (RCAtlas) |
| Data source | 8 public RCA datasets (10 suites): AIOps 2022, AIOps 2025, ITBench-SRE, LEMMA-RCA, OpenRCA 1.0, OpenRCA 2.0, RCA-100, RCAEval RE1–3 (Table 1, p. 4) |
| Scope (country, system, domain) | Microservices on Kubernetes: Online Boutique, Sock Shop, TrainTicket, OTel Demo, Hotel, TiDB, Book-Info, EKS platform, bank, telecom, market (Table 1, p. 4) |
| Period | Paper Oct 2026; models are all 2026 releases (p. 8) |
| Sample size (N, unit) | 90 cases (RCAtlas-Core), from 348 eligible after screening 542 of 2,359 released cases (pp. 3, 4) |
| Main method | Run 3 "simple harnesses", 5 published LLM RCA agents, 7 non-LLM methods on the same cases; 6 models; 3 reasoning-effort levels; one scorer (pp. 3–4) |
| Evaluation (metric, baseline) | PR@1 (top answer is a root cause) and RR (a rank score); random-guess floor; best non-LLM method (NSigma) as a usability threshold; paired bootstrap for significance (pp. 3, 7, 10) |
| Main finding (one line, with number) | Simple harnesses PR@1 65–77% vs published LLM agents 16–53% vs non-LLM 6–39% (random 5.5%), averaged over three mid-tier models (p. 4, Table 3 p. 6) |

## Section-by-section notes

### Abstract (p. 1)

- Published LLM RCA agents hand-craft the investigation with "standard operating procedures, fixed stages and role agents" (p. 1). Each is tested on its own data against few baselines.
- They compare three harnesses that "prescribe none of the model's calls" (p. 1): one call over an evidence package, a SQL agent, and the Codex coding agent.
- Against five published LLM agents and statistical/causal methods, on RCAtlas (90 cases, 8 datasets), across six models and three effort levels.
- Results: simple harnesses PR@1 65–77% on three mid-tier models; published agents 16–53%; non-LLM 6–39% (p. 1).
- Published agents fix "from a tenth to all of their model calls in the program" (p. 1).
- Stronger model → mainly more reliability. Multi-turn harness → mainly more aptitude (solves more cases at least once). More reasoning effort → "a few points at most" of accuracy, up to 7x the time (p. 1).
- All Pareto-optimal runs (cost or time) above the best non-LLM method use a simple harness (p. 1).

### 1. Introduction (p. 1)

- Defines a **harness**: "the program around a model that feeds it data and carries out its actions" (p. 1).
- Claim: published agents decide "much of what is read and when" in the program (p. 1). Each is evaluated on one to three systems, often the authors' own data.
- Open question they target: "Whether hand-crafting still pays off as models and harnesses improve" (p. 1).
- Rule for fairness: they change a method "only where it cannot run on our data or has an implementation error" (p. 1).
- Contributions: RCAtlas (90 cases), field-wide evaluation, mechanism analyses (case study, prescribed-call ratio, effect of model, effort, multi-turn), cost/time Pareto advice (p. 1).

### 2. Related Work (pp. 1–2)

- Non-LLM RCA: statistical deviation (NSigma, BARO, ε-Diagnosis), causal (CIRCA, RCD, DyCause, FaultInsight), graph propagation (MicroRCA, MicroRank), multi-source fusion (TORAI) (p. 2).
- LLM RCA agents and how each fixes the investigation (p. 2):
  - FoA (Flow-of-Action): SOPs the agent must follow.
  - RCA-Agent (from OpenRCA): a controller that never sees data + an executor that writes code.
  - RCAgent: observation management with expert sub-agents.
  - mABC: voting among role agents.
  - RCLAgent-V2: one agent per trace span.
  - LATS-RCA: tree search with self-reflection.
  - DecompRCA: program-side retrieval, then one LLM reranking call.
- General harnesses: Codex, Claude Code. A prior paper (OpsHarness, ref [12]) already found a general harness without RCA design beats purpose-built agents on OpenRCA and RCAEval; OpsHarness then adds a self-evolving layer that learns from labelled past incidents (p. 2). This paper tests harnesses *without* such a layer.
- Benchmarks: RCAEval, OpenRCA, LEMMA-RCA, AIOps challenge, RCA-100, ITBench, a fault-propagation-aware TrainTicket benchmark. Each covers 1–3 systems; audits show "simple rules or telemetry-free priors reach high scores on some of them" (p. 2).
- Wider context: a fixed localise–repair–validate pipeline (Agentless) competed with SWE agents at low cost; multi-turn splitting hurts LLM reliability (Laban et al.); long input hurts; Sutton's "Bitter Lesson" (p. 2). Note: the Agentless citation actually supports fixed pipelines, which cuts against their own thesis. They do not discuss this tension.

### 3. Background and Problem (pp. 2–3)

- Systems: microservices on Kubernetes. Entities: services, pods, containers, nodes, databases, middleware, operations (p. 2).
- Four telemetry kinds: metrics, traces (spans), logs, Kubernetes events. Plus an inventory of entities and relations (calls, deployment, placement) (p. 2). **No kernel traces, no syscall or scheduler data.**
- Task: given flagged period, a clean before-period, the inventory and telemetry, return a ranked list of root-cause **entities** (p. 2). The task is localization only: *which* service/pod/node. It does **not** ask for the fault type or mechanism.
- Labels: one root-cause entity per case (three cases have two), at service, pod or node level (p. 2).
- Scoring: answers are mapped upward to the label level (a pod of cart counts as cart), duplicates dropped, first five kept (p. 3).
- Metrics (p. 3):
  - PR@1 = share of cases whose first answer is a root cause.
  - RR = per root cause, 1 / (1 + max(0, rank − t)), averaged; with two root causes, "A, B" and "B, A" both score 1.
  - No answer = 0.
- They skip PR@k for k > 1 because methods return different list lengths (simple harnesses 1–5, RCA-Agent and mABC always 1, DecompRCA about 14, non-LLM full ranking) (p. 3).
- Difficulty: exact random-guess hit rate, median 3.45% over the core set (p. 3). So a random pick is right about 1 in 29 times.

### 4. The RCAtlas Benchmark (p. 3, Table 1 p. 4)

- 8 public datasets, 10 suites, 9 systems (p. 3). Faults from chaos tools, challenge organisers, or drills on managed Kubernetes.
- Converted to one format; injection-tool traces (pods, log lines) removed so no case "reveals its answer" (p. 3).
- Screening: 2,359 released; 542 screened; 348 pass eight exclusion rules (p. 3). Top reasons: unclean before-period (69), no evidence (56) (p. 3). Full list in App. C.1.
- One exclusion rule: "if neither a judge model nor an automatic check finds evidence of the fault in the telemetry" (p. 3). See weaknesses: this filters toward cases an LLM can see evidence for.
- Core set: 90 cases, 23 scenarios, ten fault classes. Root cause is a service in 59, pod in 20, node in 11 (p. 3). Rows per case 37k to 5.6M; random hit rate 0.25% to 16.7% (p. 3).
- Availability: case list and code at a ufile.io link; converted data (about 11 GB) and an extended ~500-case set are only "planned" (p. 3). The SOP files for FoA are in the released code (p. 3, p. 5).

### 5. Methods Under Test (pp. 3–4, Table 2 p. 4)

Every method gets the same inputs: flagged period, inventory, telemetry. Returns a ranked list; first five scored (p. 3).

**How "free" is defined.** A simple harness "prescribe[s] none of the model's calls" (p. 1). That is, the program never forces a model call at a fixed point; the model decides what to read and how to compute. Formalised as prescribed-call ratio = 0 (Section 6.3).

Simple harnesses (p. 3):
- **One-shot:** one call over an evidence package built by rules (inventory, metric series that moved as raw samples, per-minute trace stats, log templates, events). Up to five candidates, no tools. Details in App. C.2. Note: what the model *reads* is chosen by the program here; only the reasoning is free (p. 5).
- **SQL agent:** one ReAct loop over raw files with DuckDB, modelled on the OpenRCA 2.0 reference agent. Tools: list files, read schema, run SQL, submit. At most 100 calls (p. 3).
- **Codex:** Codex CLI in the case folder, task statement and six rules: read only this folder; no network or installs; do not modify data; "do not try to identify the source dataset"; always write a final report; one hour at most (p. 3). Model writes its own shell and Python.

Published LLM agents (pp. 3–4):
- From released code (with fixes): RCA-Agent, mABC.
- **Reimplemented by these authors from papers** (no released code): FoA, RCAgent, DecompRCA. Their DecompRCA reproduces the original paper's numbers on RCAEval RE1 (p. 3). No such reproduction check is reported for FoA or RCAgent.
- The reimplemented agents share one set of data tools over raw files (p. 3).
- Excluded: RCLAgent-V2 (about USD 0.9 and up to an hour per case), LATS-RCA (released search strips tools), EviRCA and MicroRCA-Agent (need a per-system adapter), and all supervised methods (need a labelled training split) (p. 4).

Non-LLM (p. 4): NSigma, BARO, CIRCA, RCD, TORAI (from RCAEval), FaultInsight (authors' own earlier tool, ref [4], first author Bi), SimpleRCA (reimplemented). Random methods averaged over three runs.

Models and settings (p. 4):
- Setting 1: every LLM method on three mid-tier models: GPT-6 Luna, DeepSeek V4.1 Flash, Claude Haiku 5.5.
- Setting 2: simple harnesses on six models (adds GPT-6.1 Sol, GPT-6 Astra at xhigh, MiMo-V2.6-Pro).
- Setting 3: reasoning effort of Luna and Sol raised to xhigh and max.
- **Repeats:** only the simple harnesses on Luna, and SQL agent and Codex on Sol, are run three times. Published agents are one pass (p. 4). Tables give the mean over passes; Figures 1, 5 and Table 8 use the first pass.
- No generation parameters sent (no temperature); one hour per case (p. 4).

### 6. Experiments (p. 4)

Five RQs: RQ1 effectiveness; RQ2 mechanism (why simple wins; how much is prescribed); RQ3 capability and effort; RQ4 aptitude and stability; RQ5 cost-effectiveness (p. 4).

### 6.1 Overall effectiveness (RQ1) (pp. 4–5, Tables 3–5 p. 6)

- Three layers: simple harnesses 65–77%, published agents 16–53%, non-LLM 6–39%, random 5.5% (p. 4).
- Codex best overall. Even one-shot (weakest simple) leads the best published agent (FoA) by 12 points (p. 4).
- NSigma (38.9%) beats DecompRCA and mABC (p. 4).
- All LLM methods do worse on pod and node root causes than service; published agents lose most. Service → pod: Codex −9 points, FoA and RCAgent −31 to −38 (p. 4).
- NSigma is the only method better on pods than services (55.0% vs 33.9%), because resource faults show on the culprit's own metrics (p. 4).
- "More kinds of data do not make a case easier" (p. 4). The 17 cases with all four kinds are hardest for simple harnesses (52–71%). This is the only column where a published agent matches the best simple harness: FoA 70.6% = Codex 70.6% (p. 5).
- Metrics-only cases (10) are easiest for the SQL agent (95.6%) (p. 5).
- On each of Luna, Haiku, Flash, every simple harness beats every published agent; one-shot's 5.9-point lead on Luna is not significant (p. 5).
- Model tiers: simple harnesses 60–71% on Luna and Haiku, 74–87% on Flash, Sol, Astra. Tier jump at AA index 34.5 → 45.1. 12 of 13 cross-tier pairs differ significantly, 1 of 9 within-tier (p. 5).
- MiMo is an exception: upper-tier AA index (46.3) but lower-tier accuracy (58–74%), partly because it finished only 69–86 of 90 cases (p. 5).

### 6.2 Why simple harnesses win: a case study (RQ2) (pp. 5, 7; Figures 2–4)

- Core argument: the difference is "who decides what to look at and how to compute on it" (p. 5).
- FoA "can only choose among the steps of its built-in procedures, so when the matched procedure has no log step, it never sees the logs" (p. 5).
- Case rca100-main-0104 (RCA-100, OTel Demo): inventory Service selects no pods, so cart's calls are refused. Inventory raises no errors itself; its request count collapses; cart's errors rise; cart logs "Connection refused (inventory:9090)" (p. 5). All runs use Luna.
- One-shot: evidence item E27.2 shows the refusal log line growing from 43 to 609. All three passes rank inventory first (p. 5, Fig. 3).
- SQL agent: 31 queries in six logical steps; finds cart failing, finds 1,291 refusal log lines, confirms inventory requests fall from about 1,450/min to 109 then none; submits inventory. 22 model calls, 107 s (p. 5, Fig. 4).
- Codex: 7 commands. Command 3 compares every entity and metric before/during; cart error rate 0.017 → 0.325 ranks first and the refusal line is already in the output. Then zooms to the onset; submits inventory. 8 model calls, 57 s (p. 5, Fig. 4).
- FoA: fills fault description as "microservice incident", matches the generic SOP (score 0.915) whose steps never read logs; judge declares cart in round one; wrong. 11 model calls, 51 s (p. 5, Fig. 4).
- **Key admission:** "In the original paper the alert carries the fault type ('Network Issue' in its Figure 4), from which the SOP is chosen; we give every method only the anomalous period, because the fault type would reveal the answer" (p. 5). "Four of our 12 SOPs, written after the paper's examples, read logs, but none matched this case" (p. 5). So the SOPs were **written by the critics**, and FoA's SOP selector lost its main input.
- mABC walks down from the alert; inventory, three hops down, is never compared; stops at cart. "A method that walks the call chain and inspects only the calls a service receives cannot see a service that stops receiving them" (p. 5). 32 model calls, 631 s.
- NSigma/BARO keep the sign of the deviation, so a falling metric ranks low: inventory request count ranks second to last of 373 columns (p. 5).

### 6.3 How much of the investigation is prescribed (RQ2) (pp. 6–7, Table 6)

- Prescribed-call ratio ρ: share of model calls the program issues at fixed points rather than the model choosing them, averaged per case then over three models (Eq. 3, p. 6).
- Three kinds of call: main (the lead model's next turn), delegated (main model chooses to hand off), prescribed (program forces it whatever the model decides) (p. 6).
- Results: simple harnesses 0.00; mABC ≥ 0.10 (lower bound, logs do not say which role called); RCA-Agent 0.29; RCAgent 0.35; FoA 0.51; DecompRCA 1.00 (p. 6, Table 6 p. 7).
- **Within published agents, the ratio does not order accuracy** (RCA-Agent prescribes fewer than FoA yet is less accurate). "The clear divide is between harnesses that prescribe nothing and agents that prescribe something" (p. 6). This is a two-group contrast, not a dose-response. With only 5 agents, it is weak evidence of cause.
- Qualifications (p. 7): one-shot's single call is "main" while DecompRCA's single call is "prescribed"; one-shot's evidence is still rule-selected; call counts alone do not separate families (SQL agent 27 calls per case vs published 35–50).
- Table 6 extra: fixed stages read from code: FoA 8, RCAgent 4, RCA-Agent 4, mABC 3, DecompRCA 2, SQL agent 1 (p. 7).

### 6.4 Model capability and reasoning effort (RQ3) (p. 7, Figure 5 p. 8)

- Luna → Sol (stronger model): fewer calls, fewer entities queried (Codex 16% → 12%, SQL 21% → 12% of inventory), yet +14 to +18 points PR@1 (p. 7; Fig. 5 shows +17.8 Codex, +14.4 SQL).
- More effort (Luna medium → max; Sol medium → xhigh): more calls, more entities, only +2 to +4 points at 1.5–4x wall time (p. 7). Fig. 5 shows +3.3/+4.4 and +2.2/+2.2.
- Root cause "visited" (queried at least once) rises only 2–5 cases per hundred in every contrast; "the difference is what the model makes of it" (p. 7). "A larger budget buys exploration; a stronger model buys direction" (p. 7).
- Note: "RC visited" is already 89–99% for these harnesses (Fig. 5). So the free agents almost always look at the right entity; failures are in interpretation. That is exactly the step a validated verdict rule targets. Useful for us.

### 6.5 Aptitude and stability (RQ4) (p. 7, Figure 6 p. 8)

- Following Laban et al.: A (aptitude) = share solved in at least one of 3 passes; U (unreliability) = share solved in some but not all passes (Eq. 4, p. 7).
- Luna → Sol: A rises only 2–7 points, U falls from 32–36 to 7–8 (p. 7). So a stronger model mostly makes the agent consistent.
- On Luna, multi-turn agents solve 10–11 points more cases at least once than one-shot, with similar U (30–36). One-shot never solves 26% of cases in any pass vs 14–16% for the agents (p. 7).
- Single passes on weak models are noisy: Luna Codex passes 62%, 69%, 76%; SQL agent 66–71%; "a comparison between methods based on one pass of a weak model can flip" (p. 7). Sol passes differ by at most 4.5 points (p. 7).
- **This undercuts their own design**: published agents were run once (p. 4), yet Luna single-pass spread is 14 points. The bootstrap (App. B) is over cases, not over passes, so it does not cover run-to-run noise for the published agents.

### 6.6 Cost-effectiveness (RQ5) (pp. 7–8, Figure 1 p. 2)

- Usable = PR@1 above NSigma (38.9%), threshold "fixed in advance" (p. 8).
- Seven published-agent runs qualify (FoA, RCAgent, RCA-Agent, 43–63%), but every Pareto point uses a simple harness (p. 8).
- DecompRCA is cheapest and fastest but below threshold (24–29%) (p. 8).
- Practical picks: Luna + Codex 68.9% for under one cent per case; Flash + Codex 85.6% for about five cents; Sol + SQL agent 85.6% in 45 s; Sol xhigh + Codex 88.9% at about 26 cents and 277 s (p. 8).
- Pricing caveat: ChatGPT-login runs are priced at OpenRouter list price; time excludes network waits (p. 2, Table 8 p. 12).

### 7. Limitations (p. 8)

Five, as stated by the authors:
1. Codex is the only general coding harness; Claude Code may differ.
2. All models are from 2026; cannot say if ordering holds for weaker models that many prescribed workflows were designed for.
3. Budget excluded frontier models (named as Fable, Opus, Argon).
4. Conversion and reimplementation may differ from originals.
5. Single-case case study; the prescribed-call ratio "measures how much of an investigation is fixed, not that this fixing causes the lower accuracy; an ablation that lifts the prescriptions from one agent would test that directly" (p. 8). **They did not run that ablation.**

### 8. Conclusion (p. 8)

- A capable model given the data and left free "outdiagnoses agents whose investigation is hand-crafted" (p. 8).
- Practitioners should start from a simple harness; RCA agent designers should compare against such harnesses on shared validated cases (p. 8).
- **Important hedge:** "Our results do not show that domain knowledge is useless. They show that fixing it into the control flow hurts when a procedure does not fit the case" (p. 8). "Offering procedures to the model as optional guidance, rather than prescribing them, is a natural next step" (p. 8). This is close to what our blueprints do (if the agent can read the blueprint as guidance and still explore). It was not tested.

### Appendix A. Per-method walkthroughs (p. 10)

- FoA (Luna/Flash/Haiku = 54.4/58.9/46.7): runs one of twelve SOPs "written before any run after the examples in [25]" (p. 10). Without the fault type, Luna matches the generic "Microservice Issue" SOP in 69 of 90 cases; Flash in 33. Only four SOPs have a log step. FoA on Luna: 93% on application-code faults but 41% on resource saturation (p. 10). So FoA is strong when the matched SOP fits, weak when it does not. That is a "wrong blueprint" effect.
- RCAgent (54.4/50.0/43.3): 35% prescribed; Luna leaves 7 and Flash 19 cases unanswered within 30 steps (p. 10). Unanswered = 0, so the step cap costs it.
- RCA-Agent (32.2/63.3/34.4): released executor discards outputs above 16,384 tokens after two tries; costs Luna 16% of executor steps (p. 10). This is an implementation limit, not a design property, yet it was kept.
- DecompRCA (24.4/32.2/28.9): program's top-15 contains the root cause in only 57.8% of cases, which caps the rerank (p. 10).
- mABC (11.1/–/20.0): Luna declares cause undetermined in 42 of 89 cases, mostly in sources with few or no traces (p. 10).
- Non-LLM: on resource saturation (34 cases) NSigma 62%, close to one-shot on Luna (65%). On errors, outages, config faults, network breaks (33 cases) NSigma 15%, BARO 6% vs 67% for SQL agent and Codex on Luna (p. 10). Many sources have about 15 pre-fault samples, half constant; RCD misses the root cause in 71 of 89 cases (p. 10).

### Appendix B. Additional results and significance (pp. 10–11; Figures 7–8)

- Paired bootstrap over 90 cases (10,000 resamples, 95%): SQL agent and Codex beat the best published agent on every model by 14 to 24 points; one-shot only on Flash and Haiku (p. 10).
- With MiMo grouped by accuracy: 20 of 21 cross-tier vs 1 of 14 within-tier pairs differ (p. 10).
- Best published agent beats NSigma on Luna and Flash; mABC is significantly below NSigma (p. 10).
- Figure 7: Luna → Sol moves SQL agent from 30 to 25 actions and first root-cause query from step 17 to 14; Codex from step 5 to 3. More effort moves right (more actions) without moving down (no earlier hit); Luna max uses 52 actions and first hits later (step 22) (p. 10).
- Table 7 by source: simple harnesses lead on seven of eight sources. On RCA-100, FoA leads (72.2) even though Luna FoA used the generic SOP in 10 of 12 cases. NSigma reaches 57–60% on RCAEval, OpenRCA 1.0, LEMMA, and beats one-shot on OpenRCA 1.0 (57.1 vs 56.3). AIOps 2022 hardest (best 52.8) (p. 10).
- Cost (Table 8, p. 11): one-shot sends 235k–293k prompt tokens in one call. Agents use 90k to over 2M tokens, but 76–95% served from cache, so SQL agent on Luna costs USD 0.011 vs 0.052 for one-shot. Weaker models take more steps (Flash, MiMo 21–47 calls; Luna, Sol 7.5–20) (p. 11).
- Effort (Figure 8): raising effort above medium multiplies time 1.5–7x and changes RR by −2 to +7 points; Luna → Sol at medium raises RR 13–15 points (p. 11).

### Appendix C. Benchmark and method details (p. 11)

- Exclusion counts (rules overlap): contradictory labels 8, multiple faults 20, missing culprit/data 14, no evidence 56, incomplete data 38, multi-fault pre-filter 5, unclean before-period or nearby fault 69, fault late in window 37 (p. 11).
- RCAEval injects faults into only five services per system, so guessing among injected services hits 20% (p. 11). They score against the full inventory instead.
- C.1: Claude Sonnet 5.5 reviews labels, check results, row counts and the twelve most-changed series; ITBench-SRE uses automatic checks only. Sampling uses fixed tie-breaking and seed "before method runs" (p. 11). Good: case selection was fixed before results.
- C.2 One-shot evidence package: moved metrics chosen by a robust change score (median and MAD×1.4826; score ≥ 4 spreads plus ≥10% median shift or ≥20% departure); at most 120 series; per-minute trace stats including missing downstream spans; log templates for 30 most-changed entities (≤8 templates and ≤12 raw lines each); ≤60 event groups. Case study package: 136 items, about 75k tokens; no prompt truncated (p. 11). **Note: this rule-based package is itself hand-crafted domain knowledge** (what "moved" means, missing downstream spans). The one-shot is "free to reason" but not "free to look".
- C.3 Interface fixes: shared raw-data tools for FoA, RCAgent, mABC; full tool descriptions for FoA's code agent; UTC+8 for RCA-Agent; modules missing from mABC, a loop limit, a cut at "Observation", a format hint; resampling for TORAI; missing functions for FaultInsight. Setting differences: no temperatures; RCAgent's expert also reads metrics and traces (≤30 steps); mABC's alert on the entry service's requests. SQL agent differs from OpenRCA 2.0 reference in temperature, an optional think tool, answer format, and topology files in each case folder (p. 11).
- Hardest groups: on node-level faults agents mention the true node in 85–90% of runs but blame a pod or service on it (p. 11). Cases with all four data kinds have a median of 115k tokens (p. 11).

## Tables and figures explained

All figure and table pages were viewed as rendered images (pp. 2, 4–8, 10–12).

- **Figure 1 (p. 2):** PR@1 vs time per case (left) and cost per case (right), log scales. Dashed line at NSigma 38.9%. Simple harness points (circles, squares, triangles) cluster at 0.6–0.9; published agents (diamond, inverted triangle, plus, X) sit 0.25–0.65. Pareto points are all Sol/Flash/Luna/Haiku with Codex or SQL agent. Meaning: for any published-agent run, some simple harness is both more accurate and not slower/costlier. Only first pass of each run is plotted.
- **Table 1 (p. 4):** RCAtlas by source. 90 cases: all have metrics, 70 traces, 76 logs, 17 events. Levels 59/20/11. Median 629k rows, 29 effective candidates. RCAEval RE1–3 (incl. Sock Shop, TrainTicket) supplies 27 of 90 cases, the biggest share. LEMMA has 347 effective candidates (hardest to guess).
- **Table 2 (p. 4):** method list with source (original, fixed, reimplemented) and who decides model calls.
- **Table 3 (p. 6):** main results, LLM methods averaged over Luna, Flash, Haiku. Codex 77.2 / RR 80.6; SQL agent 72.8; one-shot 65.3; FoA 53.3; RCAgent 49.3; RCA-Agent 43.3; DecompRCA 28.5; mABC 15.6; NSigma 38.9; Random 5.5. Data-kind columns: metrics only (10), +traces (4), +logs (10), metrics+traces+logs (49), all four (17). Level columns: service/pod/node. **Caveat: Codex's 77.2 averages Luna and Flash only (Haiku not run); mABC's 15.6 averages Luna and Haiku only (Flash, the strongest of the three, not run).** So the means are over different model sets. Checking by hand: Codex = (68.9 + 85.6)/2 = 77.25. FoA on Luna+Flash only would be (54.4 + 58.9)/2 = 56.65, so the Codex–FoA gap is about 20 points either way. The headline survives, but the table is not like-for-like. Some columns are tiny (4 cases in metrics+traces), so a 25-point difference there is one case.
- **Table 4 (p. 6):** simple harnesses on six models ordered by AA index. Codex: Luna 68.9, Flash 85.6, MiMo 74.4, Sol 87.0, Astra 86.7. SQL: 68.5, 71.1 (Haiku), 78.9, 64.4, 84.1. One-shot: 60.4 to 82.2. Meaning: model tier moves accuracy by about 15 points; harness choice by about 5–10.
- **Table 5 (p. 6):** published agents on three models. Best single cell RCA-Agent on Flash 63.3, FoA on Flash 58.9. Compare Codex on Flash 85.6: about 22 points gap on the same model.
- **Figures 2–3 (p. 5):** case topology and the one-shot evidence item plus answer.
- **Figure 4 (p. 7):** four trajectories on the case. Shows where each method turns: SQL agent at step 14 (log search), Codex at command 3 (compare everything), FoA at judge step (wrong, cart), mABC at conclude (wrong, cart).
- **Table 6 (p. 7):** prescribed-call ratio; see Section 6.3 notes.
- **Figure 5 (p. 8):** density curves of cases along "fewer actions, earlier hit" vs "more actions, later hit", plus a table. Stronger model shifts left (+14 to +18 points); more effort shifts right (+2 to +4 points). RC visited is 89–99% throughout.
- **Figure 6 (p. 8):** aptitude/unreliability bars. Codex Luna A=84, U=32; Sol A=91, U=7. SQL Luna A=86, U=36; Sol A=88, U=8. One-shot Luna A=74, U=30. Meaning: on a weak model about a third of cases flip between passes.
- **Figure 7 (p. 10):** per-case scatter of tool actions vs step of first root-cause query; confirms Figure 5 per case.
- **Figure 8 (p. 11):** RR vs wall time as effort rises. Lines are nearly flat in RR while time grows; the Luna→Sol gap is a big vertical jump.
- **Table 7 (p. 12):** per-source PR@1. Codex 90.1 on RCAEval (27 cases, includes Sock Shop and TrainTicket); SQL agent 94.2 on RCAEval. FoA beats all on RCA-100 (72.2). NSigma 57.1 on OpenRCA 1.0, above one-shot 56.3. Sources with 5–6 cases give very noisy per-source numbers.
- **Table 8 (p. 12):** cost. Codex on Luna USD 0.009 per case, 69 s; Sol SQL agent 45 s, USD 0.083; Astra one-shot USD 3.56 (long-prompt tier). Flash and MiMo use about 2M+ prompt tokens per case with the agents but 90–95% cached. Meaning: caching makes multi-turn agents cheaper than one big call.

## Key findings to cite (with page numbers)

- Simple harnesses PR@1 65–77% vs published LLM agents 16–53% vs non-LLM 6–39%, random 5.5% (mean over three mid-tier models) (p. 4).
- Even one-shot beats the best published agent (FoA) by 12 points on average (p. 4).
- SQL agent and Codex beat the best published agent on every model by 14–24 points (paired bootstrap, 95%) (p. 10).
- Published agents fix 0.10 (lower bound) to 1.00 of their model calls in the program; simple harnesses 0.00 (p. 6).
- Prescribed-call ratio does not order accuracy among published agents (p. 6).
- FoA without the fault type falls back to the generic SOP in 69 of 90 cases on Luna (p. 10); FoA on Luna is 93% on application-code faults but 41% on resource saturation (p. 10).
- Service → pod accuracy drop: Codex 9 points, FoA and RCAgent 31–38 points (p. 4).
- Stronger model (Luna → Sol): +14 to +18 points PR@1 with fewer actions; more effort: +2 to +4 points at 1.5–4x wall time (p. 7).
- Unreliability on Luna 32–36% of cases, on Sol 7–8% (p. 7).
- Luna Codex single-pass PR@1 ranges 62–76% across three passes (p. 7).
- Luna + Codex 68.9% for under one cent per case; Sol xhigh + Codex 88.9% at about 26 cents and 277 s (p. 8).
- On resource saturation NSigma reaches 62%, close to one-shot on Luna at 65% (p. 10).
- On node faults agents mention the true node in 85–90% of runs but mostly blame a pod or service (p. 11).

## Quotable sentences

> "Published LLM RCA agents hand-craft the investigation with standard operating procedures, fixed stages, expert or role subagents and votes, so the program decides much of what is read and when" (p. 1)

> "Whether hand-crafting still pays off as models and harnesses improve is therefore unknown." (p. 1)

> "FoA can only choose among the steps of its built-in procedures, so when the matched procedure has no log step, it never sees the logs." (p. 5)

> "A larger budget buys exploration; a stronger model buys direction." (p. 7)

> "it measures how much of an investigation is fixed, not that this fixing causes the lower accuracy; an ablation that lifts the prescriptions from one agent would test that directly." (p. 8)

> "Our results do not show that domain knowledge is useless. They show that fixing it into the control flow hurts when a procedure does not fit the case" (p. 8)

> "Offering procedures to the model as optional guidance, rather than prescribing them, is a natural next step." (p. 8)

## Methodology weaknesses and things glossed over

- **The SOPs for FoA were written by the critics.** The 12 SOPs were "written after the paper's examples" (p. 5) by the authors of this study, "before any run" (p. 10). Only four have a log step. This tests the critics' SOPs, not expert SOPs. A weak SOP library guarantees a weak SOP agent.
- **FoA's SOP selector was starved of its input.** The original FoA picks the SOP from the fault type in the alert; here the fault type is withheld (p. 5). The model then matched the generic SOP in 69 of 90 cases on Luna (p. 10). This is a fair real-world setting (fault type is usually unknown), but it means the test is really "SOP agent with a broken selector". It conflates "procedures hurt" with "the wrong procedure was picked". Where the matched SOP fits (application-code faults), FoA reaches 93% (p. 10).
- **No ablation of the prescription itself.** The causal claim in the title ("free" causes better diagnosis) rests on one case study and a ratio that "does not order accuracy" among the published agents (p. 6). The authors admit this (p. 8). A same-model, same-tools comparison of one agent with and without its fixed flow is missing.
- **Three of five published agents are reimplementations** (FoA, RCAgent, DecompRCA) by the same team (p. 3). Only DecompRCA is checked against original numbers. Reimplementation bias tends to lower baselines.
- **Known implementation limits kept in.** RCA-Agent's executor drops outputs over 16,384 tokens, costing 16% of Luna's executor steps (p. 10). RCAgent's 30-step cap leaves 7–19 cases unanswered, scored 0 (p. 10). The simple harnesses got one hour and up to 100 calls (p. 3). Budgets are not matched.
- **Means over different model sets.** Codex skips Haiku; mABC skips Flash (Table 3, p. 6). The "family" averages are not like-for-like.
- **Repeats are uneven.** Published agents run once; simple harnesses on Luna and Sol run three times (p. 4). Yet they show a single Luna pass can swing 14 points (p. 7). The bootstrap resamples cases, not runs (p. 10).
- **Case screening favours look-and-find agents.** Cases are dropped if "neither a judge model nor an automatic check finds evidence of the fault in the telemetry" (p. 3); an LLM (Claude Sonnet 5.5) reviews the most-changed series (p. 11). This keeps cases with visible evidence, which is where free exploration shines.
- **Task is entity localization only.** PR@1 asks *which* service/pod/node, not *what* mechanism or fault type (p. 2). Hand-crafted procedures often exist to explain mechanism. The paper says nothing about whether free harnesses name the right mechanism.
- **Possible training-data contamination.** All datasets are public and older than the 2026 models. Codex is told "do not try to identify the source dataset" (p. 3), which shows the authors saw the risk, but contamination is not measured (for example with a fresh private dataset).
- **The "free" baselines are not free of domain design.** One-shot's evidence package uses a hand-tuned change score, top-120 series, log templating and missing-span stats (p. 11). The SQL agent is modelled on a tuned reference agent and gets topology files (p. 11). Codex's general design is itself heavily engineered by OpenAI. "Free" means "no RCA-specific control flow", not "no expert knowledge".
- **Small per-group cells.** 4 cases in metrics+traces, 5 in ITBench and LEMMA, 6 in AIOps 2022 (Tables 3, 7). Per-column differences there are one or two cases.
- **Cost accounting.** ChatGPT-login runs priced at OpenRouter list price; time excludes network waits (p. 2). Real costs may differ.
- **Reproducibility.** Code is on a temporary file host (ufile.io); converted data is only "planned" for release (p. 3).
- **Minor conflict of interest:** FaultInsight (a baseline) is by the first author's group (ref [4], p. 8). It scores low, so it does not inflate their claim.
- **The cited Agentless result supports fixed pipelines** (p. 2), but the paper does not discuss this counter-evidence.

## Open questions the paper leaves

- Does a procedure offered as *optional guidance* (readable, not forced) beat a free harness? They call it "a natural next step" (p. 8). **Our "agent with blueprint" condition can answer this directly**, if our agent is free to explore beyond the blueprint.
- Does a *correctly selected* procedure beat a free harness? Their data hint yes for fitting cases (FoA 93% on app-code faults, p. 10; FoA ties Codex on four-kind cases, p. 5). **Our correct/wrong/no blueprint ablation answers this.**
- Does the result hold on raw, very large, low-level data (kernel traces, millions of events per run) where a free agent must first learn the format and write parsers? Not tested. **Our data can answer it.**
- Does the result hold for mechanism-level diagnosis (why, not only where)? Not tested. **Our blueprints give mechanism verdicts; we can score both.**
- Does it hold with frontier models (Opus etc.) or with Claude Code? Not tested (p. 8). We can run Claude Code as the free harness.
- Would procedures help weak/small local models more than strong ones? They could not say (p. 8). Our local Qwen runs could speak to this.
- Is there a causal effect of prescription? Needs the ablation they name (p. 8).
- How much of the free harness win is pre-training memory of public datasets? Our private, newly collected traces avoid this.

## How we can use it

- **Related-work sentence (draft):** "Bi et al. (2026) show that on 90 validated microservice cases, general harnesses that leave the model free to choose what to read (Codex, a SQL agent) beat published SOP- and stage-based RCA agents by 14 to 24 points of top-1 accuracy, and argue that fixing procedures into the control flow hurts when the procedure does not fit the case. Their study covers metrics, logs, spans and Kubernetes events and scores entity localization only; it does not test procedures offered as optional guidance, procedures with validated decision tools, or kernel traces."
- **Method to borrow:**
  - Their prescribed-call ratio (Eq. 3, p. 6): report it for our agent to show where our design sits (likely low if blueprints are read, not forced).
  - Aptitude/unreliability over 3 passes (Eq. 4, p. 7): use it for our runs.
  - The "RC visited" vs "RC ranked first" split (Fig. 5, p. 8): show whether our tools help the *interpretation* step, which is where free agents fail.
  - Paired bootstrap over cases (p. 10) plus repeats per method.
  - A usability threshold fixed in advance and a cost/time Pareto plot (p. 8).
  - Their random-guess hit rate as difficulty floor (p. 3).
- **The exact baseline we need to answer it (all on our held-out test set, same model, same budget, ≥3 passes each):**
  1. **Free harness, raw trace:** Claude Code (and/or Codex CLI) in a folder with the run's raw LTTng CTF trace, `babeltrace2` installed, and the same run metadata our agent gets (time window, container/service inventory). Task prompt: find the root cause and mechanism. Same rules as theirs: read only this folder, no network, no installs, do not modify data, final report, same wall-time cap as our agent. **No blueprints, no blueprint tools, no selector.**
  2. **Free harness, pre-converted tables:** same as (1) but the trace is pre-converted to tables (e.g., Parquet/DuckDB of events) so the free agent is not penalised for CTF parsing. This is their SQL-agent analogue and removes the "they just could not parse it" excuse.
  3. **Free harness + blueprint library as optional reading:** the free harness of (1) plus all 74 blueprints and their tools in the folder, no forced flow. This is exactly the "optional guidance" next step they propose (p. 8). If it beats (1), we have shown knowledge helps when not forced.
  4. **Free harness + tools only:** (1) plus our per-problem tools, without the blueprint text. Separates the value of validated verdict tools from the value of the written procedure.
  5. Our full system (selector → blueprint → agent), and our correct / wrong / no-blueprint conditions.
  - Score all with the same rules: entity localization PR@1 (to compare with them) **and** mechanism/problem-type accuracy (our real task). Report cost, wall time, tokens, cache share, prescribed-call ratio, aptitude/unreliability, and the "visited vs ranked first" split.
  - Use at least one strong model (e.g., Sonnet/Opus class) and one weak/local model (Qwen), since their claim is model-dependent (pp. 5, 8).
- **Compare with our results:** if our blueprint agent beats condition (1)/(2), we can say the critique does not carry over to per-problem procedures with validated verdict tools on kernel traces. If it does not, we must reframe blueprints as guidance/tools rather than control flow. Either outcome is reportable.
- **Why their argument may not fully apply to us (to argue, but only after we measure):**
  - Their critique targets *forced control flow* (fixed steps that block reading data). Our verdict tools are deterministic analysis code validated on labelled runs; they add a calibrated decision rule, not a reading restriction. If our agent can still run its own queries, the FoA failure mode ("never sees the logs") does not occur by design.
  - Their failure mode is *wrong procedure selection* (generic SOP in 69 of 90 cases). We have an explicit selector and a measured wrong-blueprint condition. A reviewer will map our selector onto FoA's SOP matcher; our selector accuracy and wrong-blueprint numbers are the direct answer.
  - Their data is small and tabular (median 629k rows, p. 4; ~75–115k tokens for one-shot, p. 11). Kernel traces have millions of events per run (our gate run: 2.3M kernel events); free exploration costs may grow sharply. This must be measured, not assumed.
  - Their task is "where"; ours is "where and why". Not tested by them.
- **Weakness or reviewer comment of ours it helps fix:** pre-empts the reviewer question "did you compare against a general coding agent?" (PLAN.md ids: to verify; I did not open PLAN.md). Their FoA results also support our wrong-blueprint analysis: a mis-fit procedure is the danger, so selector accuracy is central.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to agentic RCA: this is the strongest published argument against hand-crafted RCA procedures, which our blueprints are a form of.
- Observability data: metrics, logs, distributed traces (spans), Kubernetes events only (p. 2). **No kernel traces, no LTTng, no syscalls, no scheduler events.** Sock Shop and TrainTicket appear only through RCAEval RE1–3 and OpenRCA 2.0 (Table 1, p. 4), with the four standard modalities.
- Their note that agents mention the true node in 85–90% of node-fault runs but blame a pod or service (p. 11) is a gap kernel-level evidence (CPU steal, scheduler latency, cgroup throttling) could close. Worth testing whether our blueprints fix this level confusion.
- Their finding that NSigma reaches 62% on resource saturation (p. 10) shows that resource faults are partly solvable by simple statistics; a reviewer may ask for a simple statistical baseline on our kernel features too.

## To verify

- Venue: none printed; only arXiv:2610.35767v1 [cs.AI], 26 Oct 2026 (p. 1). Check later for a published version and DOI. Do not cite a DOI until confirmed.
- Model names (GPT-6 Luna, GPT-6.1 Sol, GPT-6 Astra, Claude Haiku 5.5, DeepSeek V4.1 Flash, MiMo-V2.6-Pro) are copied as printed (p. 4); check exact names if citing.
- Whether the ufile.io code link is still live; whether the 11 GB converted data and the ~500-case extended set were released (p. 3).
- Reference [12] (OpsHarness, Huang et al., arXiv:2608.25661) makes a related claim (general harness beats purpose-built agents on OpenRCA and RCAEval) and adds learning from past incidents; read it too.
- PLAN.md reviewer ids for "How we can use it" were not checked.

## Terms

- Harness: the program around an LLM that feeds it data and carries out its actions (tool calls, code runs).
- Simple harness: a harness with no task-specific procedure; the model decides what to read and do next.
- Codex CLI: OpenAI's command-line coding agent; the model writes and runs its own shell and Python.
- ReAct loop: an agent pattern where the model alternates between thinking and calling a tool, then reads the result.
- DuckDB: a small in-process SQL database that can query files like CSV or Parquet directly.
- SOP (standard operating procedure): a fixed written list of diagnosis steps for one kind of incident.
- FoA (Flow-of-Action): a published RCA agent that picks an SOP and runs its steps with LLM agents.
- RCAtlas: the paper's benchmark of 90 validated cases pooled from eight public RCA datasets.
- PR@1: the share of cases where the method's first answer is a true root cause.
- RR (in this paper): a rank score per root cause, 1 divided by (1 + how far past the ideal position it was found).
- Prescribed-call ratio: the share of a method's model calls that the program forces at fixed points, rather than the model choosing them.
- Aptitude (A): the share of cases solved in at least one of several repeated runs.
- Unreliability (U): the share of cases solved in some repeated runs but not all.
- Reasoning effort: a model setting (medium, xhigh, max) that controls how long the model thinks before answering.
- AA index (Artificial Analysis Intelligence Index): a public score that ranks LLMs by general capability.
- Pareto-optimal: a run that no other run beats on both accuracy and cost (or time) at once.
- NSigma: a simple statistical RCA method that ranks metrics by how many standard deviations they moved.
- Random-guess hit rate: the chance that one entity picked at random from the inventory is a correct answer.
- Paired bootstrap: a significance test that resamples the same cases for two methods many times to see if their gap holds.
- Prompt caching: the provider reuses already-processed prompt tokens, which makes repeated long prompts much cheaper.
- MAD (median absolute deviation): a robust measure of spread that ignores outliers better than standard deviation.
