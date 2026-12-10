# E4: agentic RCA with "constrained creativity" (a typed DSL of troubleshooting operators)

## Citation

- **APA:** Sinha, S., Harsh, V., Prakash, B. A., Sekar, V., & Zhang, H. (2026). *Agentic RCA for Internet-scale services using constrained creativity* (arXiv:2610.08622v1). arXiv.
- **In-text:** (Sinha et al., 2026)
- **PDF:** `research-docs/papers/round1/Sinha_2026_E4.pdf`
- **Version:** Preprint. arXiv:2610.08622v1 [cs.NI], 6 Oct 2026 (p. 1, side stamp). No venue is printed. Page numbers may differ in any later published version.
- **Cite key:** sinha2026e4

```bibtex
@misc{sinha2026e4,
  author  = {Sinha, Sayan and Harsh, Vipul and Prakash, B. Aditya and Sekar, Vyas and Zhang, Hui},
  title   = {Agentic RCA for Internet-Scale Services Using Constrained Creativity},
  year    = {2026},
  eprint  = {2610.08622},
  archivePrefix = {arXiv},
  primaryClass  = {cs.NI},
  doi     = {}
}
```

Affiliations (p. 1): Georgia Tech, Carnegie Mellon University, Conviva. Conviva is a video/app analytics company, so the "large analytics provider" in the pilot (p. 11) is most likely the authors' own employer. To verify.

## Why it matters for our paper (2-4 lines)

This is the closest "middle-ground" design to our blueprints. The agent is not allowed to write free code. It may only (1) pick a fixed playbook, (2) compose a new DAG from a fixed library of typed operators, or (3) as a last step, write new operators that must pass a verifier and an admission gate (pp. 4-7). Their playbook ≈ our blueprint, their operator ≈ our blueprint tool, Stage 1 playbook pick ≈ our selector. The big difference: in E4 the LLM never sees the data (p. 7), so cost is very low. Use in: related work (expert knowledge encoding, harness design), method (why constrain the agent), cost discussion, and threats (reviewers may ask why our blueprints are prose plus tools and not a typed DSL).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + system (prototype), with benchmark evaluation and a small pilot |
| Data source | OpenRCA (Market-CB1, Bank, Telecom), ORCA-bench (OpenTelemetry Astronomy Shop), and their own DeathStarBench Social Network extension "DSB" with simulated clients; plus 6 production incidents (pp. 8, 11, 18) |
| Scope (country, system, domain) | Internet-scale services: client-side cohorts, session events, backend microservices (metrics, logs, distributed traces). No kernel traces |
| Period | Benchmarks as released; pilot incidents "sampled over two weeks" (p. 11) |
| Sample size (N, unit) | Evaluated: 64 DSB cases, 20 Market-CB1, 30 Bank, 20 Telecom incidents, 15 ORCA-bench windows incl. 2 controls (p. 18); pilot 6 incidents (p. 11) |
| Main method | LLM (Gemini-3.1-Pro) composes a loop-free, typed dataflow DAG over a library of 19 starter operators + 11 playbooks; verifier checks it; Ray engine runs it locally; 3 stages of increasing freedom (pp. 5-8) |
| Evaluation (metric, baseline) | Accuracy@3,i (true cause in top 3 in at least one of i attempts), Recall@5,i for ORCA-bench; total cost in US$. Baselines: LLM-only, RCA-Agent (OpenRCA), Terminus-2 (Harbor harness), all same LLM (pp. 8-10) |
| Main finding (one line, with number) | E4 scores 0.65-0.91 vs at most 0.80 for the best baseline per dataset, and is 5.4x cheaper on average than the cheapest baseline (up to 12.1x on DSB) (pp. 9-10) |

## Section-by-section notes

### Abstract

- Four requirements for an RCA system: expressive, cost efficient, explainable, low effort (p. 1).
- Claim: existing agentic and framework approaches fail at least one of them (p. 1).
- E4 gives the agent "a restricted DSL to generate its response via simple loop-free data flow programs" (p. 1).
- Headline: "up to 62% better accuracy" and "up to 12x reduced cost" (p. 1). Note "up to" in both: these are best-case datasets (DSB), not averages.

### 1. Introduction

- Setting: providers watch KPIs (page load time, latency, buffering). KPI drops are "the norm, not the exception" (p. 1).
- Prior work in three families: signature/ML algorithms, frameworks for writing hypotheses, LLM agents (p. 1).
- LLM agents: expressive but "prone to inaccuracies, hallucinations, and unverified logic", and costly in steps/tokens (p. 2).
- Core idea builds on their own earlier "constrained creativity" paradigm [56] (p. 2). Domain experts give operators and DAG playbooks; the agent may still create new operators when the library is not enough (p. 2).
- Three challenges (p. 2): bootstrap the operator library for a new deployment; resolve an incident efficiently and explainably (progressive stages, not "spray-and-pray" parallel agents); evolve the library (admit new operators only if they help).
- Results previewed: up to 62% more accurate than the strongest baseline on top-3, 5.4x cheaper on average, up to 12x (p. 2). Also claims it works with lower-reasoning models and gets better with analyst hints (p. 2).
- Figure 1 (p. 1): E4 at about 82% average accuracy and about $0.3 per incident; Terminus-2 about 63% at about $2.25; RCA-Agent about 50% at about $2.15; LLM-only about 34% at about $1.55 (values read from the scatter plot). The caption says "across four datasets" while the paper evaluates five. Unclear which four.

### 2. Background and Motivation

**2.1 Scenarios and requirements (pp. 2-3).**
- Setting: an RCA assistant that runs next to an alerting system. Input is an alert with the KPI anomaly and the baseline/anomalous windows. Output is a ranked list of hypotheses with evidence. Analyst hints are optional (p. 2).
- Three incidents "inspired by true stories" and re-created in their simulator (p. 2):
  - Login failure: a region's cohort had high variance long before the alert. A plain distribution-shift test missed it and gave false leads. Needs second-order or frequency features (pp. 2-3).
  - Checkout error: a policy change blocked coupons for "buy now pay later". Only an event-sequence pattern (coupon then PayLater) explains it (p. 3).
  - Latency: one backend service was flapping. Ranking by average response time missed it. Coefficient of variation would have found it (p. 3).
- These motivate: expressive (many hypothesis types), efficient (no brute force), explainable (no black-box answer or long notebook), low effort (no Pandas/SQL by hand, analyst can steer) (p. 3).

**2.2 Related work (pp. 3-4).**
- Table 1 (p. 4) puts each class on the four requirements. Specialized algorithms (Sage, Murphy) and frameworks (SQL, ExplainIt!, MoCE) are efficient and explainable but not expressive and high effort. Workflow-guided agents (LLexus, StepFly) are explainable and low effort but not expressive and not efficient. Coding agents (Terminus-2, RCA-Agent) are expressive and low effort but not efficient and not explainable. E4 ticks all four. This table is the authors' own judgement, not measured.
- They cite "Why do AI agents systematically fail at cloud RCA" [37] for agents chasing dead ends (p. 4).

### 3. Design Overview

**3.1 High-level idea (pp. 4-5).**
- Any RCA analysis is a data analysis program: telemetry + KPI in, ranked leads out (p. 4).
- Figure 4 (p. 4) is a spectrum: (1) fixed playbooks, (2) flexible playbooks with fixed operators + DSL, (3) flexible playbooks + new operators, fixed DSL, (4) arbitrary code. Left = more explainable, right = more expressive. E4 stays in (1)-(3) and only moves right when the previous level fails.
- They place others on this spectrum: RCAgent and OpenRCA's agent near "expressive"; Flow-of-Action in the middle (SOP-guided with some procedure generation); LLexus and StepFly at the "explainable" end, where "the procedure is fixed in advance" (p. 4).
- The DSL = a vocabulary of callable operator APIs plus a fixed grammar that forces calls to form a DAG (p. 5). They say the structure keeps token and execution costs low (p. 5).
- "Relation to harness engineering": constrained creativity can be the base of an RCA harness (p. 5).

**3.2 System overview (pp. 5-6).**
- DAG grammar borrowed from their earlier MoCE work [26] (p. 5).
- Three stages (Figure 5, p. 5):
  1. Bootstrap, once per deployment. The LLM gets starter operators, example playbooks, the telemetry schema, a task description, optional hints. It writes extra operators and playbooks. "The LLM sees the schema but never the deployment's telemetry" (p. 5). Playbooks are verified and run on synthetic data built from the schema.
  2. Runtime adaptation, per incident. Pick a playbook or compose a new DAG. Verifier checks operators exist, types match, graph is acyclic (p. 5).
  3. Evolution, only when stage 2 fails. LLM gets the failed history and proposes new operators. The new library is admitted "only if it lets the escalated incident be served" and is then reused for later incidents (p. 6).

### 4. Detailed design

**4.1 Bootstrapping (p. 6).**
- Example of a bootstrap-made operator: rank services by failed spans that have no failed child, to tell error origin from propagated errors (p. 6).
- Starter operator kinds (p. 6):
  - Candidate generation: cohorts by attribute (region, device version), event sequences, backend performance metrics.
  - Candidate scoring: statistical tests vs a baseline; "Bayesian models, such as decision tree" with MLE (calling a decision tree "Bayesian" is odd wording).
  - Summarizers: weighted-majority ensemble; weight readjustment to down-weight upstream services that are only symptoms.
- The DAG lets several algorithms share the same intermediate result (p. 6).
- Agent only sees each operator's functional signature. The heavy work (complex SQL, stateful stream computation, Aho-Corasick for event patterns) is hidden inside operators. They claim this "boosts its serving accuracy and context usage" (p. 6).

**4.2 Serving via progressive stages (pp. 6-7).**
- Stage 1, fixed playbook: pick one and set its hyperparameters (p. 7).
- Stage 2, flexible playbook, fixed operators: compose a new DAG and choose operator hyperparameters (p. 7).
- Verifier rules (p. 7): no hallucinated operators; type safety; acyclic; candidate generators feed only scorers or other generators; no unused operator; exactly one answer.
- Runtime engine: schedules SQL, ML inference, stateful filters across a cluster, caches node results by a recursive hash of inputs, reuses them across attempts and for failure recovery (p. 7).
- Key point: "at no stage does the LLM interact with data directly" (p. 7). Two claimed gains: low token cost and data stays inside the enterprise (p. 7).

**4.3 Evolving operators (p. 7).**
- Seen as joint optimisation of program P and library L (Appendix D).
- The LLM first explains the gap (why earlier tries failed), then proposes operators. Serving reruns. New operators are kept "if they produced the true root cause (decided via user feedback)" (p. 7).
- Example: no operator produced candidates by request endpoint. Evolution wrote two operators (endpoint candidates; failure-rate scorer using Wasserstein-2 distance between windows). Library went from 19 to 21 operators. The top lead then was a single region with 74% login failure (p. 7).

### 5. Implementation (pp. 7-8)

- About 7.5K lines of Python. Runs on one MacBook Pro M3 Pro, 12 cores, 18 GB (p. 7). Ray 2.49 runs branches in parallel and caches outputs (p. 8).
- Programs are JSON: each node names an operator and inputs (p. 8).
- Operator admission: checks Python syntax, signatures, return annotations, scans the AST for banned I/O and dynamic code (p. 8).
- LLM: Gemini-3.1-Pro via Vertex AI for all experiments; only operators run locally (p. 8).
- Binary analyst feedback decides if a diagnosis is accepted; otherwise move to next stage within the attempt budget (p. 8).
- The "digest" the LLM gets: baseline vs anomalous aggregates (row counts, per-entity failure rates, latency p50/p90/p99), with caps on group count, buckets and string length (p. 8).
- Bootstrap tests playbooks on synthetic telemetry with five fault types: cohort failure, cohort duration, latency, CPU stress, primary URL failure (p. 8). These overlap heavily with DSB's fault types (see weaknesses).
- No hard-coded thresholds in operators. Every threshold is a parameter with a default, or "auto", which the engine estimates from the baseline window. A checker ("OVer", never defined) rejects operators with hard-coded thresholds (p. 8).
- Starter library: 19 operators (7 generators, 10 scorers, 2 summarizers) and 11 example playbooks (p. 8). Table 2 (p. 8) lists the families: loaders/aggregators; candidates by client cohort, backend metrics, event patterns, URL services; scoring by differential diagnosis (t-test, permutation), MLE decision tree, flow model (weighted sum of URL metrics), event pattern (Aho-Corasick); weight readjustment and ensemble.

### 6. Evaluation

**6.1 Setup (pp. 8-10).**
- Datasets (Table 3, p. 8): DSB 64 incidents, 479±251 MB per incident; Market-CB1 70, 224±37 MB; Bank 136, 83±56 MB; Telecom 51, 107±3 MB; ORCA-bench 36, 221±50 MB. MB are compact JSON inputs. Table 3 counts the full corpora, but Appendix A (p. 18) says sizes cover only 20 Market-CB1, 30 Bank, 20 Telecom incidents and 15 ORCA-bench windows. Section 6.2 confirms "the 70 incidents in Market-CB1, Bank, and Telecom" (p. 10) = 20+30+20. So the evaluation uses subsets. How the subsets were picked is not stated.
- ORCA-bench windows built from frontend KPI anomalies, without using fault-injection times (p. 8).
- Baselines (pp. 8-9): LLM-only reads raw telemetry with OpenRCA balanced sampling; RCA-Agent (controller + code executor in a persistent Python interpreter); Terminus-2 (interactive Bash shell, Harbor harness). All get the same trigger and windows, same JSON output schema, same LLM (p. 9).
- E4 variants: stage 1 only (i=1), stages 1+2 (i=2), full (i=3) (p. 9).
- Footnote 3 (p. 9): DSB was built by the authors, "there is a potential confounder where the workload influences design of the starter operators". Starter operators were kept unchanged for the open benchmarks.
- Metric: Accuracy@k,i = fraction of incidents where the true cause is in the top k leads in at least one of up to i attempts (p. 9). Accuracy@3,3 for DSB and OpenRCA; Recall@5,3 for ORCA-bench (best fraction of labelled causes in the top 5 over up to 3 tries, averaged over windows) (p. 10). On retry, systems are told to give a different ranked list (p. 10). Baselines just repeat their workflow; E4 moves to the next stage (p. 10).
- Cost = LLM inference + system cost (p. 10).

**6.2 End-to-end (p. 10).**
- E4 matches or beats every baseline on every dataset (p. 10). Largest gain: +34.7 points on DSB, 62% relative (p. 10). Strongest baselines: 0.60 RCA-Agent on Market-CB1; 0.70 and 0.80 Terminus-2 on Bank and Telecom (p. 10).
- Cost: lowest on every dataset, 5.4x cheaper on average and 12.1x on DSB vs the cheapest baseline per dataset (p. 10). E4 has higher system cost, but saves more on LLM cost (p. 10).
- Stage contributions on the 70 OpenRCA incidents: 32 (45.7%) needed Stage 2, 19 (27.1%) went to Stage 3. Stage 1 solved 38, Stage 2 added 13, Stage 3 added 6 (p. 10). So 57/70 solved. Stage 2 adds 41.6% relative on average over Stage 1; Stage 3 adds 7% over Stage 2 (17% on Bank) (p. 10).
- DSB per type: E4 is 1.22x Terminus-2 on client faults and 2.47x on backend faults (p. 10).

**6.3 Illustrative examples (pp. 10-11).**
- Market-CB1, Stage 1: metric-shift playbook found excessive read I/O on a shipping-service instance (p. 11).
- Market-CB1, Stage 2: new DAG combining span latency, trace-flow attribution and component metrics found frontend network latency (p. 11). This is Figure 10.
- Bank, Stage 3: earlier analyses ranked metric deviations without checking if they tracked the KPI. A new operator weights anomaly scores by temporal correlation with the KPI, and found the right application server (p. 11).

**6.4 Ablation (p. 11).**
- Only starter operators (no LLM-made operators): 0.91 → 0.72 on DSB (p. 11).
- No admission gate: 0.66 (p. 11).
- Terminus-2 given the starter operators in context: 0.56 → 0.70, still below 0.91 (p. 11).
- Low reasoning: 0.28, 0.53, 0.60 for i = 1, 2, 3; ends 33.3% below full E4 (p. 11). Which model or setting "low reasoning" means is not stated.
- Noise (confounding activity, decoy spikes, timing jitter): E4 drops 5% from low to high; Terminus-2 drops 80%. Medium noise: E4 0.91, Terminus-2 0.69 (p. 11).

**6.5 Pilot (pp. 11-12).**
- 6 incidents from three production media-streaming services (p. 11). Ground truth set by hand from concentrated app-store complaints (p. 11).
- 5 of 6 correct: 3 without hints, 2 with analyst hints. Correct cohort ranked first in 3, second in 2 (p. 11).
- Examples: third-party ad endpoint blocking add-to-cart; coupon then EMI installment option causing crashes (pp. 11-12).

### 7. Other related work (p. 12)

- Observability systems and anomaly detection are orthogonal. Agents for other ops tasks (network management) are orthogonal. Agent optimisation (prompt optimisation, GEPA, budget-aware tool use) is future work (p. 12).

### 8. Discussion (p. 12)

- They admit generic agents may "eventually outperform specialized harnesses in RCA accuracy" (p. 12). Their LLM-only baseline on DSB went from 8% (Gemini-3-Pro) to 28% (Gemini-3.1-Pro), but is still about 12x more expensive than E4 (p. 12). Argument: even with better LLMs, cost, explainability and effort still need a structured harness.
- Data safety: the LLM sees only the incident description, operator catalogue and schema (p. 12).
- Future: continuous learning, test-time training, other ops tasks (gray failures, network, storage), anomaly detection (p. 12).

### 9. Conclusion and Ethics (p. 12)

- Restates claims. Ethics: pilot data from an analytics provider's customer, no PII (p. 12).

### Appendix A: Datasets (p. 18)

- Market-CB1: traces, service and proxy logs, service/container/node/mesh metrics; faults include service failures, network, CPU, memory, storage (p. 18).
- Bank: app servers, DBs, caches; faults include resource saturation, network delay/loss, JVM failures (p. 18).
- Telecom: faults include CPU stress, network delay/loss, DB connection limits, DB shutdowns (p. 18).
- ORCA-bench: Astronomy Shop (OpenTelemetry demo), six days of metrics/logs/traces; KPIs are frontend error rate and p99 latency; faults may co-occur (p. 18). 36 fault episodes across 13 scenarios (p. 18).
- Raw sizes: 42.9, 11.9, 26.4, 17.7, 25.7 GB for DSB, Market-CB1, Bank, Telecom, ORCA-bench (p. 18).

### Appendix B: DSB construction (pp. 18-19)

- Simulated client sessions on DeathStarBench Social Network. 22 cases with 1,200 sessions, 42 with 4,800 (p. 18). Jaeger traces; per-container CPU/memory/disk exported as spans via Zipkin endpoint (p. 18).
- Client faults: cohort failures (HTTP 503 with 30-80% probability), cohort duration (+1-5 s), URL faults, second-session latency, event-sequence failures (pp. 18-19).
- Backend faults: tc netem latency (persistent or intermittent), stress-ng CPU/memory/disk, plus background decoys on other containers (p. 19).
- Case counts: 10 persistent latency, 4 intermittent latency, 6 each for CPU, memory, disk; client side 4 cohort duration, 4 cohort failure, 6 each for primary URL, backup URL, second session, event sequence (p. 19). So many per-type bars in Figure 7 rest on 4-6 cases.

### Appendix C: DSL grammar (pp. 19-20)

- DSL D = (G, O): fixed grammar G, changing operator vocabulary O (p. 19).
- A program is a straight-line list of named bindings ending in one answer. Programs are pure: read only telemetry, the two windows, earlier bindings (p. 19).
- Binding types: data (load, aggregate over one window), candidates, scored; the answer consumes all unconsumed scored names. Every candidate set must be scored (p. 19).
- Types: Telemetry, Aggregate, CandidateSet, ScoredCandidates, RankedAnswer. Parameters can be "auto" (estimated from baseline) (p. 19).
- Figure 10 (p. 21): a 15-operator Stage 2 DAG for a Market-CB1 incident (p. 20).

### Appendix D: Evolution as joint optimisation (p. 20)

- Objective: choose library L to minimise the chance the analyst rejects the answer, over the incident distribution (p. 20). Updates are greedy: once a change is admitted it is not revisited (p. 20).

### Appendix E: Default settings (Table 4, p. 20)

- Max 40 nodes per program; 1 attempt per stage; 2 compile-time repairs per attempt; feedback "Satisfied" to accept; 5 leads kept; 19 operators retained with eviction; max 3 new operators per evolution call; temperature 0.1; 65,535 output tokens max; 8,000 thinking tokens per call; 8 largest groups per aggregation; 500 time buckets; 200 characters per string; 300 synthetic sessions per test case; event pattern length max 3 (p. 20).

## Tables and figures explained

- **Table 1 (p. 4):** qualitative tick/cross table. Not data. E4 gives itself four ticks. Treat as positioning only.
- **Figure 4 (p. 4):** nested boxes of the expressivity-explainability spectrum. Useful vocabulary for placing our blueprints (our agent with blueprint sits roughly between their levels 1 and 2, see below).
- **Figure 5 (p. 5):** bootstrap → serve (compose DAG, verify, execute) → evolve loop. Viewed as image.
- **Table 2 (p. 8):** starter operator families. All are statistical / tabular. Nothing at OS or kernel level; backend "conditions" are only CPU, memory, disk metrics.
- **Table 3 (p. 8):** corpus sizes. Read together with Appendix A: the evaluation used smaller subsets for three of five datasets.
- **Figure 6a (p. 9), accuracy (viewed as image).** Values (LLM-only / RCA-Agent / Terminus-2 / E4 stage1 / E4 1+2 / E4 full):
  - DSB: .28 / .20 / .56 / .69 / .88 / .91
  - Market-CB1: .44 / .60 / .45 / .50 / .60 / .65
  - Bank: .35 / .60 / .70 / .67 / .77 / .90
  - Telecom: .30 / .60 / .80 / .40 / .80 / .85
  - ORCA-bench (Recall@5): .50 / .45 / .69 / .53 / .77 / .77
  - What it means: with 20 incidents per OpenRCA dataset, 0.05 = one incident. On Market-CB1 E4 beats RCA-Agent by one incident (13 vs 12 of 20). On Telecom E4 beats Terminus-2 by one incident (17 vs 16 of 20). Only DSB (+0.35) and Bank (+0.20, i.e. 27 vs 21 of 30) show large gaps. The DSB gap is on the authors' own dataset. Also, E4 Stage 1 alone (one attempt) beats all three-attempt baselines only on DSB; on Telecom Stage 1 alone (.40) is half of Terminus-2 (.80). So the fixed playbooks alone are weak on independent benchmarks; the gain needs Stage 2 composition.
  - DSB values like .91 or .69 are not k/64 for any whole k (58.2, 44.2). So DSB numbers are averaged over something (repeats or noise levels?) that the paper does not describe.
- **Figure 6b (p. 9), cost per full evaluated dataset in US$ (viewed as image).** LLM-only / RCA-Agent / Terminus-2 / E4: DSB 139 / 199 / 207 / 11; Market-CB1 72 / 81 / 78 / 14; Bank 78 / 124 / 148 / 17; Telecom 15 / 26 / 26 / 6; ORCA-bench 28 / 40 / 42 / 11. Baseline cost is mostly input tokens (blue) and thinking (light orange). E4 has a visible grey "system" slice on Telecom and ORCA-bench (about $2). Rough per-incident cost if I divide by the evaluated counts (64, 20, 30, 20, 15): E4 about $0.17, $0.70, $0.57, $0.30, $0.73; Terminus-2 about $3.2, $3.9, $4.9, $1.3, $2.8. This is my own division; the paper does not give per-incident numbers except the Figure 1 scatter (about $0.3 for E4). The ratio is large because baselines push raw telemetry through the LLM while E4 sends only schema, operator catalogue and compact digests.
- **Figure 7 (p. 10), DSB by fault type (viewed as image).** Terminus-2 vs E4 full: memory stress .13 vs .91; disk stress 1.00 vs .93; CPU stress .50 vs .90; network latency .20 vs .87; flapping latency .00 vs .91; cohort duration .50 vs .95; cohort failure 1.00 vs 1.00; second session 1.00 vs 1.00; event pattern .00 vs .61; primary URL 1.00 vs .95; backup URL 1.00 vs 1.00. Meaning: Terminus-2 already solves 5 of 11 types perfectly; E4 is slightly worse on disk stress and primary URL. E4's win is concentrated on backend resource/latency faults and flapping. Event pattern stays at .61 in all E4 stages, so evolution did not help there. Each bar rests on 4-10 cases (Appendix B), so one case moves a bar by 0.1 to 0.25.
- **Figure 8 (p. 11), ablation on DSB (viewed as image).** Full .91, starter-only .72, no admission gate .66, Terminus-2 raw .56, Terminus-2 with starter operators in context .70. Meaning: giving the free agent the same operators closes about 40% of the gap (0.14 of 0.35). The rest is credited to structured composition plus evolution. Note "no admission gate" is worse than "starter only": letting unvetted LLM operators in hurts more than not making any.
- **Figure 9a (p. 11):** high vs low reasoning across stages: .69/.88/.91 vs .28/.53/.60. Low-reasoning model loses a lot at Stage 1 (playbook pick). Viewed as image.
- **Figure 9b (p. 11):** noise. E4 1.00 / .91 / .95 (low/medium/high); Terminus-2 1.00 / .69 / .20. E4 is not monotone (high > medium), which hints at small-sample noise. Terminus-2 at medium (.69) does not match its main DSB value (.56) even though E4 at medium (.91) matches its main value. Not explained.
- **Figure 10 (p. 21):** a real 15-node Stage 2 DAG: load spans → baseline/incident aggregates by service → service candidates → tree-model and statistical-test latency scorers + trace-flow attribution → attach metric evidence → fault-type labels → combine and rank → "frontend-1: container network latency". Good concrete example of what an "explainable" output looks like. Viewed as image.

## Key findings to cite (with page numbers)

- E4 achieves 65-91% accuracy across the benchmarks vs at most 56% for baselines per the figure caption (p. 9); but per-dataset the best baseline reaches 0.80 (Terminus-2, Telecom) (p. 10). The caption's "≤56%" seems to refer to DSB only or an average; it is not true per dataset.
- Largest gain +34.7 points on DSB (62% relative) (p. 10).
- Cost 5.4x lower on average, 12.1x on DSB, vs the cheapest baseline per dataset (p. 10); 8.1x vs Terminus-2 on average (p. 9).
- Of 70 OpenRCA incidents: Stage 1 solved 38, Stage 2 +13, Stage 3 +6 (p. 10).
- Starter operators in Terminus-2's context: 0.56 → 0.70; full E4 0.91 (p. 11).
- Without admission gate: 0.91 → 0.66 (p. 11).
- Noise low→high: E4 −5%, Terminus-2 −80% (p. 11).
- Pilot: 5/6 production incidents, 2 of them needed analyst hints (p. 11).
- LLM-only on DSB rose from 8% to 28% with a newer Gemini model (p. 12).

## Quotable sentences

> "Instead of allowing an LLM agent to write arbitrary code or generate arbitrary responses, we provide the agent a restricted DSL to generate its response via simple loop-free data flow programs." (p. 1)

> "Note that at no stage does the LLM interact with data directly." (p. 7)

> "The LLM sees the schema but never the deployment's telemetry." (p. 5)

> "Since the DSB dataset was constructed by us, there is a potential confounder where the workload influences design of the starter operators." (p. 9, footnote 3)

> "...consider it plausible that generic agents will eventually outperform specialized harnesses in RCA accuracy." (p. 12)

> "At the explainability end are works that only execute human-authored troubleshooting guides, such as LLexus [39] and StepFly [43], where the procedure is fixed in advance and the agent's role is limited to carrying out its steps." (p. 4)

## Methodology weaknesses and things glossed over

- **Learning from the test incidents.** Evolution admits operators "if they produced the true root cause (decided via user feedback)" (p. 7), and admitted operators are reused for later incidents (p. 6). In the benchmark runs the "user feedback" must come from ground truth, but the paper never says who gives it. So E4's library is tuned on the very incidents it is scored on, and incident order matters. Baselines get no such cross-incident memory. There is no held-out split. This is the biggest issue.
- **Escalation is oracle-gated.** Stage 2 and 3 only run when the analyst is "not satisfied" (p. 8). If that is decided from ground truth, then Accuracy@3,i measures "right in any of 3 tries, with a perfect judge saying when to try again". Baselines also get 3 tries, so the metric is symmetric, but E4's tries are smarter because they get "failed" history. Fine as a design, but readers should not read Accuracy@3,3 as top-3 accuracy of one run.
- **Own dataset gives the biggest win.** DSB was built by the authors, and the bootstrap synthetic faults (cohort failure, cohort duration, latency, CPU stress, primary URL; p. 8) match DSB's fault types (p. 19). The 62% and 12x headline numbers are both from DSB.
- **Subsets of benchmarks, selection not explained.** 20 of 70 Market-CB1, 30 of 136 Bank, 20 of 51 Telecom, 15 ORCA-bench windows (p. 18). With 20 incidents, the E4 vs best-baseline gap on Market-CB1 and Telecom is one incident each.
- **No repeats, no confidence intervals, no significance tests.** One LLM, temperature 0.1 (p. 20). DSB fractions are not whole-number fractions of 64, so some averaging was done but not described.
- **Inconsistent numbers.** Figure 1 says four datasets (p. 1) vs five evaluated. Terminus-2 at medium noise is 0.69 (p. 11) but 0.56 in the main DSB result (p. 9). Figure 6a caption "≤56% for baselines" conflicts with 0.80 for Terminus-2 on Telecom. Library cap is 19 operators (p. 20) yet an example grows it to 21 (p. 7) (eviction may explain it, not said). "OVer" is undefined (p. 8).
- **Explainability and effort are claimed, not measured.** No user study, no analyst rating of DAGs vs notebooks. Table 1 ticks are self-assigned (p. 4).
- **Baselines were not tuned.** LLM-only with raw sampled telemetry and generic coding agents are weak baselines for a cost comparison. No comparison with workflow-guided agents they cite (StepFly, Flow-of-Action, LLexus), which are the closest designs.
- **"Low reasoning" not specified** (p. 11): which model, which thinking budget.
- **Pilot is tiny and ground truth is soft.** 6 incidents, truth from app-store reviews, 2 of 5 successes needed hints (p. 11). Likely the authors' own company's customer.
- **System cost not detailed.** "System cost" is included (p. 10) but how compute is priced (laptop? cloud rates?) is not given.
- **Leaderboard-style accuracy only.** No measure of false leads, no check of whether the stated mechanism (e.g. "network latency") is right beyond the component label. Figure 10's top result names a fault type, but scoring rules for type vs component are not given.

## Open questions the paper leaves

- How much of E4's accuracy comes from library growth on test incidents? A run with a frozen library (no evolution carry-over) and a held-out split would answer this. Our frozen dev/test protocol is exactly this control, so our work can show the honest version.
- Does the "LLM never sees data" design work for kernel traces, where the signal is in event order, latency per syscall, scheduling, and not in tabular cohort aggregates? Our blueprints' tools also pre-digest traces into a verdict line, so we partially answer it.
- How does Stage 1 (pick a fixed playbook) scale with the number of playbooks? They have 11 (p. 8). We have 74 blueprints and a selector, so our selector results answer this.
- What happens with a wrong playbook? E4 escalates on failure but never measures harm from a wrong first choice. Our "wrong blueprint" condition measures this directly.
- Are evolved operators correct in general or only on the incident that admitted them? Not tested.
- Can explainability be measured (time to verify, analyst agreement)? Open.

## How we can use it

- **Related-work sentence (draft):** "E4 (Sinha et al., 2026) restricts an LLM agent to composing typed dataflow DAGs over a library of troubleshooting operators, escalating to new-operator synthesis only when fixed playbooks fail; like StepFly and Flow-of-Action it encodes expert procedures, but it targets client cohorts and backend metrics, and none of these systems use kernel traces." And: "E4 reports a 5.4x average cost reduction by never exposing telemetry to the LLM; our blueprint tools follow the same principle by reducing a kernel trace to a verdict line before the agent reasons."
- **Method to borrow:**
  - The spectrum in Figure 4 (fixed playbook → compose → new operators → free code) as a way to place our conditions: correct blueprint ≈ level 1, no blueprint with tools ≈ level 2-ish, free agent ≈ level 4.
  - The "operators in the free agent's context" ablation (Figure 8): give the no-blueprint agent our blueprint tools but not the procedure text. This separates "tools help" from "procedure helps". If we do not already have this condition, it is cheap and a reviewer may ask for it.
  - Cost broken down by input / thinking / output / system (Figure 6b). We should report the same split.
  - "Every threshold is a declared parameter, estimated from the baseline window" (p. 8). Our decision rules have thresholds; stating where each comes from would help against "tuned thresholds" critique.
- **Compare with our results:**
  - Their Stage 1 (single playbook pick, one attempt) gets 0.40-0.69 (p. 9). That is their analogue of our selector + blueprint end to end. Our end-to-end number can be compared in kind, not in value (different data).
  - Their cost per incident is roughly $0.2-0.7 (my division of Figure 6b) vs $1.3-4.9 for Terminus-2. Our cost numbers should be framed against a free agent in the same way.
  - They report Accuracy@3 with 3 retries. Our metric is stricter if we score a single verdict; say so when comparing.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer: "Why prose blueprints and not a verified DSL?" Answer: our blueprint carries a decision rule implemented as a tool with a verdict line, which gives a similar check; but we should admit we have no static verifier of the agent's plan.
  - Reviewer: "Your blueprints are written by you for your faults" (same confounder E4 admits in footnote 3, p. 9). Our held-out test set and the industry case are the answer; E4 has neither held-out split nor independent operators, so we can be stronger here.
  - Reviewer: "Cost". E4 sets a bar of cents per incident. If our agent reads raw tool output in long loops, we should show our cost and why kernel-trace RCA needs more.

Comparison with our blueprints (the lead's request):

| Aspect | E4 | Our blueprints |
| --- | --- | --- |
| Expert knowledge form | Typed operators + DAG playbooks (code) | Written procedure (root cause, mechanism, signal, decision rule, procedure, evidence, limits) + per-problem tools |
| Who checks the plan | Static verifier (types, acyclic, no unused nodes) (p. 7) | Decision rule as a tool with a verdict line; no static plan verifier |
| Does LLM see data | Never; only schema, catalogue, digests (pp. 5, 7) | Sees tool outputs (summaries of kernel traces) |
| Choosing the procedure | LLM picks among 11 playbooks (Stage 1) | Separate selector among 74 blueprints |
| When procedure fails | Compose new DAG, then synthesize operators (admitted with ground-truth feedback) | Wrong / no blueprint conditions measured; no self-extension |
| Data | Client sessions, metrics, logs, app traces | Kernel traces (LTTng) of microservices and small programs |
| Held-out test | None | Frozen dev/test protocol |
| Cost | $6-17 per evaluated dataset, 5.4x cheaper than cheapest baseline (pp. 9-10) | To report in the same input/thinking/output/system split |

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. Same question we ask (how much structure to give the agent, and what it buys in accuracy and cost). Their answer: constrain to typed operators, escalate only when needed.
- Observability data: metrics, logs, distributed traces, client sessions. Backend faults include tc netem latency and stress-ng CPU/memory/disk (p. 19), which are the same injection tools as many of our faults, but they observe them only through container metrics and spans.
- Kernel tracing: no direct link. No kernel or OS-level traces. Their "flapping latency" and "memory stress" types are where kernel traces would add mechanism (why the latency), which their operators cannot see. This is a gap we can point to.

## To verify

- Venue: none printed; arXiv only. Check later if it appears at NSDI/SIGCOMM or similar.
- arXiv DOI (would be 10.48550/arXiv.2610.08622 by arXiv convention) is not printed in the PDF; confirm before adding to bibtex.
- That the "large analytics provider" is Conviva (inferred from affiliation, not stated).
- Who gives the binary "analyst feedback" during benchmark runs (oracle from ground truth?).
- How the OpenRCA and ORCA-bench subsets (20/30/20/15) were chosen.
- Why DSB accuracies are not whole fractions of 64 (repeats? averaged noise levels?).
- Figure 1 per-incident cost basis ("four datasets").

## Terms

- Constrained creativity: a design rule where the LLM may only create programs inside a fixed structure (here a typed DAG of operators), not free code.
- DSL (domain-specific language): a small programming language made for one task, here composing troubleshooting steps.
- Operator: one typed building block in E4 (load data, generate candidates, score them, summarise), hidden behind a function signature.
- Playbook: a ready-made DAG of operators for a known kind of incident, with parameters filled per incident.
- DAG (directed acyclic graph): a graph of steps where data flows one way and there are no loops.
- Verifier: a checker that rejects an agent's program if it uses unknown operators, mismatched types, cycles or unused nodes.
- Admission gate: the rule that a newly written operator is kept only if it helped solve the incident that triggered it.
- Accuracy@k,i: share of incidents where the true cause is in the top k answers in at least one of i attempts.
- Recall@5,i: for multi-cause windows, the best share of labelled causes found in the top 5 across i attempts, averaged over windows.
- Harness (agent harness): the software around an LLM that decides what it can call, how calls combine and what runs.
- Terminus-2: a general coding-agent harness that investigates through a Bash shell; used as baseline in ORCA-bench.
- Cohort: a group of clients sharing attribute values (region, ISP, OS, app version).
- Aho-Corasick: a fast string-matching algorithm that finds many patterns at once; here used to find event sequences in sessions.
- Wasserstein-2 distance: a measure of how far apart two distributions are, used to compare baseline and anomaly windows.
- Coefficient of variation: standard deviation divided by mean; high values signal an unstable (flapping) service.
- Flapping: a component that keeps switching between healthy and unhealthy states.
- DeathStarBench (DSB): an open-source microservice benchmark suite; here its Social Network app with simulated clients.
- ORCA-bench: an on-call RCA benchmark on the OpenTelemetry Astronomy Shop, with co-occurring faults.
