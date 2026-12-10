# HERO: Hypothesis-Centered RCA for Microservice Incidents

## Citation

- **APA:** Lyu, J., Yi, J., Liang, S., Chen, P., & Pan, L. (2026). HERO: Hypothesis-Centered Root-Cause Analysis for Microservice Incidents. In *Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (ASE '26)*, Munich, Germany (pp. 2703–2715). ACM. https://doi.org/10.1145/3832783.3837509
- **In-text:** (Lyu et al., 2026)
- **PDF:** `research-docs/papers/round1/Lyu_2026_HERO.pdf`
- **Version:** Published (ACM camera-ready, CC BY-NC-ND, "Received 2026-03-26; accepted 2026-06-18", p. 13). Page numbers below are PDF pages 1-13. The printed proceedings page = 2702 + PDF page (PDF p. 1 = printed 2703).
- **Cite key:** lyu2026hero

```bibtex
@inproceedings{lyu2026hero,
  author    = {Jiewei Lyu and Junquan Yi and Shu Liang and Pengfei Chen and Long Pan},
  title     = {HERO: Hypothesis-Centered Root-Cause Analysis for Microservice Incidents},
  booktitle = {Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering (ASE '26)},
  year      = {2026},
  pages     = {2703--2715},
  publisher = {ACM},
  address   = {Munich, Germany},
  doi       = {10.1145/3832783.3837509}
}
```

## Why it matters for our paper (2–4 lines)

This is the clearest published counter-position to our blueprints. It argues that SOP/workflow agents fail because SOPs cover few incidents (9.09% "effective coverage", p. 3), and that free agents fail by locking onto the first plausible story. Its answer is light "hypothesis cards" plus explicit tracking of competing causes and choosing the check that best separates them. We must cite it in related work and in the discussion (coverage threat, and how our decision rule plus "weigh 2-3 explanations" is a form of hypothesis testing).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (LLM multi-agent RCA framework) + industrial case |
| Data source | OpenRCA benchmark (metrics, logs, traces; Bank, Telecom, Market subsets); 60 private incidents from "CompanyT" (Tencent, by author affiliations); a 7-day pilot of 355 production incidents; one month of live deployment (170 incidents) |
| Scope (country, system, domain) | Cloud microservices; China (Tencent + Sun Yat-sen University) |
| Period | Not stated for any dataset. Pilot = 7 days; deployment = "latest month" (p. 11) |
| Sample size (N, unit) | OpenRCA: 335 cases (my count from the percentages: Bank 136, Telecom 51, Market 148; only 148 is stated, p. 8); CompanyT 60 incidents; pilot 355 incidents; deployment 170 (125 SRE-confirmed) |
| Main method | Retrieve top-3 hypothesis cards -> Dempster-Shafer belief state over candidate causes -> LLM planner asks questions that separate leading hypotheses -> metric/log/trace subagents answer -> LLM evaluator turns answers into (+/-/0, strength) evidence -> PCR6 fusion -> stop at BetP >= 0.8 and gap >= 0.2 |
| Evaluation (metric, baseline) | COR (fully correct), PAR (partly correct), SR (element-level score) from OpenRCA; Actions, Time, Score/Act. Baselines: ReAct, SRE-ReAct, RCACopilot, mABC, RCAgent; non-LLM MicroRCA, MicroRank, MicroScope, Nezha. Backbones GPT-4o, DeepSeek-V3, GPT-5.5 |
| Main finding (one line, with number) | OpenRCA DeepSeek-V3: SR 79.77 vs 56.57 for best baseline SRE-ReAct (+23.20) with 4.72 vs 5.76 actions (p. 9); CompanyT SR 85.00 vs 66.94 for RCACopilot (p. 8) |

## Section-by-section notes

### Abstract

- Two kinds of current LLM RCA agents: workflow-based ones "constrained by incomplete Standard Operating Procedure (SOP) coverage", and open-ended ones that are "brittle when multiple plausible root-cause hypotheses are consistent with the observed evidence" (p. 1).
- HERO = "controlled discrimination among competing hypotheses" via three parts: bounded hypothesis space, explicit belief state, ambiguity-guided evidence collection (p. 1).
- Headline: OpenRCA DeepSeek-V3 SR 79.77, +23.20 over strongest ReAct-style baseline, 1.04 fewer actions; industrial SR 85.00 (p. 1).

### 1. Introduction

- Engineers diagnose by moving across signals "until they can confirm a root-cause explanation and rule out competing hypotheses" (p. 1).
- Workflow-based diagnosis (troubleshooting guides, action flows; cites RCACopilot, LLexus, Flow-of-Action) works only when procedures exist and are ready to run. "In our production setting, execution-ready SOP coverage remains limited even for common incident scenarios" so workflows "cannot serve as the default mechanism" (p. 2).
- Open-ended agents (RCAgent, mABC) gain coverage but have a "diagnosis-control problem" (p. 2).
- Diagnostic ambiguity: several causes fit the same evidence. A 7-day pilot says more than 60% of incidents are ambiguous (p. 2). Timeouts, latency spikes, error messages can come from config, host, dependency, network or propagated faults (p. 2).
- Their key claim: when the state is a free-text history, the agent does not track which hypotheses are still alive. It follows "local salience and narrative coherence" and either stops at an underdetermined answer or keeps exploring nearby evidence instead of the check that separates alternatives (p. 2).
- Figure 1 (seen as image, p. 1): left, an open-ended agent walks deep down one branch ("Depth search reinforces narrative", "High salience, low discrimination") and misses the goal on a sibling branch. Right, HERO shrinks a circle of candidates over Round 1-3 and lands on the goal. It is a concept picture, not data.
- Three contributions: the formulation, the framework, the evaluation (p. 2).

### 2. Background and Motivation

**2.1 Observations from practice.**
- Finding 1: "SOP Coverage Is Rare and Does Not Generalize to Previously Unseen Faults" (p. 2). Evidence: they "audited 33 business lines and found that only a minority had established SOPs, each typically covering only one or two well-known incident scenarios, yielding an effective coverage of 9.09%" (p. 3). Note: 9.09% = 3/33 exactly. So this number most likely counts business lines that have any SOP, not the share of incidents an SOP would cover. The paper does not define "effective coverage". Supporting citations are other empirical studies (Ghosh 2022, Li 2022, Schlette 2024 on security playbooks, Flash 2024) (p. 3).
- Important nuance they add: lack of SOPs "does not imply an absence of operational knowledge". Tickets and postmortems hold "symptom–cause associations and verification experience, but in a descriptive rather than directly executable form" (p. 3). So they still use expert knowledge, only at a lighter grain.
- Finding 2: "Diagnostic Ambiguity Is Pervasive" (p. 3). An incident is labelled ambiguous "when diagnostic tool outputs contain unresolved multi-cause signals or cross-tool inconsistencies" (p. 3). Who labelled, how, and with what agreement is not said.
- Figure 2 (seen as image, p. 3): daily bars of total vs ambiguous incidents over 7 days. Day rates: 82.6% (19/23), 65.3% (49/75), 75.7% (28/37), 47.4% (9/19), 46.3% (31/67), 57.9% (33/57), 62.3% (48/77). Overall donut: N=355, 61.1% ambiguous, 38.9% not. Meaning: the rate swings from 46% to 83% day to day, so "more than 60%" is an average over a noisy, small, one-week sample.
- Summary: workflows = strong control, low coverage; open agents = coverage, weak control (p. 3).

**2.2 Motivating example.** Redis connection timeout. Candidates: network anomaly, Redis performance, Redis-proxy node failure, misconfiguration (p. 3). A ReAct agent sees high NIC traffic and many connections and builds a network story ("salience-following"). The "decisive check" is the per-node timeout distribution: timeouts on one proxy rule out the network (p. 3). "The failure is therefore not insufficient search, but premature commitment under ambiguity" (p. 3).

**2.3 Design challenges.**
- C1: stay bounded without a full workflow; the prior should be "learnable from lightweight operational artifacts such as incident tickets, postmortem summaries" (p. 3).
- C2: represent state explicitly: which hypotheses are viable, weakened, unresolved (p. 3-4).
- C3: choose the next step by "its expected ability to distinguish among the leading alternatives" (p. 4).

### 3. Methodology

**3.1 Overview.** Algorithm 1 (p. 4): retrieve top-K cards, build candidate set Θ, init belief; loop up to Tmax: get leading hypotheses, plan a few questions, check termination, run questions through modality subagents, extract evidence per answer, fuse, update. Input incident = alert + initial context (services, window, recent changes, observability summaries). Tools query metrics, logs, traces, topology (p. 4). Output = root cause + trajectory.
- Figure 3 (seen as image, p. 5): Incident context -> retrieve hypo cards H1-H3 -> diagnosis state bars per hypothesis that grow or shrink by round -> planner writes "ambiguity" questions about {H1,H2,H3}, then {H1,H2} -> Metric/Log/Trace subagents -> Evaluator emits signed evidence like "E1 + {H1,H2}", "E3 - {H3}" -> back to state; round 3 ends with root cause + trajectory.

**3.2 Hypothesis-space instantiation.** A versioned card library. Each card = one "plausible and verifiable root-cause hypothesis together with its typical evidence signatures, representative examples, and verification clues". "Unlike SOPs, hypothesis cards do not prescribe step order or branching logic" (p. 4). Built offline from historical incidents: filter by confidence, rewrite into incident cards, normalize causes into a "Unified Type schema", group into cards (p. 4-5). Figure 4 (seen as image, p. 5): Data standardization -> Type unification (matching types go to Unified Card; mismatched ones go to human review and may become a new type) -> clustering into Hypo Cards (cause type, cause phrase, typical actions). So a human is in the loop for new types.
- For OpenRCA, the card taxonomy comes "directly from that benchmark-normalized space" (p. 5).
- Retrieval picks which hypotheses to compare, "but not in what order they should be checked" (p. 5).
- Open set: a fallback "other" class when no card is supported (p. 5).

**3.3 State-guided evidence acquisition.** Belief = a Dempster-Shafer basic belief assignment over subsets of Θ; mass on Θ = "explicit ignorance" (p. 5). Pignistic transform BetP (Eq. 1) splits subset mass equally, giving one score per hypothesis for ranking, planning and stopping (p. 5).
- 3.3.1: the LLM planner proposes questions q = (H+, H−, τ): two groups of hypotheses the question should separate, plus the best modality (p. 5-6).
- 3.3.2: a batch of ready questions per round, limited by resources and dependencies, run by modality subagents (p. 6). "an explicit question layer between diagnosis state and tool execution" (p. 6).

**3.4 Structured evidence and belief update.**
- 3.4.1: an LLM evaluator outputs (affected subset, polarity +1/−1/0, strength c in [0,1], rationale) (p. 6). So the strengths are LLM-judged numbers, not measured.
- 3.4.2 (Eq. 2): support puts mass c on the subset, weakening puts mass c on its complement, rest on Θ (p. 6).
- 3.4.3: fuse with PCR6 (a conflict-keeping rule) and recompute BetP (p. 6).
- 3.4.4: stop when BetP(top1) >= τconf and BetP(top1) − BetP(top2) >= τgap, or planner says "no_new_task" (p. 6).

### 4. Evaluation

RQ1 accuracy, RQ2 quality vs cost, RQ3 robustness to ambiguity, RQ4 ablation (p. 6).

**4.1 Setup.**
- Datasets: OpenRCA; plus 60 CompanyT incidents (software bugs, resource exhaustion, network faults, other), gold labels from accepted post-incident reports; "chronological cutoff" so evaluation incidents are not in the card library (p. 7).
- Baselines (p. 7): RCACopilot ("weak-SOP" with predefined handlers), ReAct, SRE-ReAct (their own ReAct with phase guidance: scoping, candidates, verification, synthesis), mABC, RCAgent; non-LLM Nezha, MicroRCA, MicroScope, MicroRank.
- Backbones: GPT-4o, DeepSeek-V3, GPT-5.5 for RQ1; DeepSeek-V3 for RQ2-4 (p. 7).
- Metrics (Eq. 3, p. 7): COR = share of cases with all required elements right; PAR = share with at least one right; SR = matched elements / required elements. Actions = tool calls per case; Time; Score/Act = SR/Actions.
- Ambiguity proxy: "the number of candidate root-cause types associated with its triggering alert", buckets 1-2, 3-5, 6-10; ΔCOR (Eq. 4) and ΔAct (Eq. 5) between top and bottom bucket (p. 7). They warn ΔCOR must be read with COR(6-10) (p. 7).
- HypoLib for OpenRCA (p. 7): taxonomy = OpenRCA's fault types; content distilled by "an LLM-as-SRE" from at most three cases per (dataset, fault type) group taken from the AIOps Challenge source data after removing OpenRCA cases, "together with benchmark-level knowledge from the official RCA-Agent prompts". Frozen before evaluation.
- Fairness: "All agentic methods use the same tool interfaces, observability sources, interaction budget, and case-specific HypoCards retrieved for Hero" (p. 7). So baselines also see the cards; HERO differs only in how it reasons over them (p. 7-8).
- Parameters: top-k = 3 "based on pilot runs", τconf = 0.8, τgap = 0.2, max 15 rounds (p. 8). Pilot data not described.

**4.2 RQ1.** Non-LLM methods SR below 23% on OpenRCA, partly because 30-minute windows and because they only output a component, not time and reason (p. 8). HERO best everywhere. Margins over best baseline (overall OpenRCA): GPT-4o +18.81 COR / +17.31 PAR / +18.27 SR; DeepSeek-V3 +24.18 / +22.39 / +23.20 (p. 8). GPT-5.5: 74.93 / 91.94 / 83.78 (p. 8). Table 1 is one run per configuration; only HERO+GPT-5.5 on Market was repeated 3 times (Table 2): COR 61.03 ± 3.04, PAR 90.09 ± 1.68, SR 76.01 ± 1.38 (p. 8-9). CompanyT: 81.67 / 88.33 / 85.00, +20.00 / +16.66 / +18.06 over RCACopilot; run on the company's internal DeepSeek-V3 for privacy (p. 9). They call it "preliminary industrial validation" (p. 9).

**4.3 RQ2.** Table 3 (p. 9): HERO 4.72 actions, 124.13 s, Score/Act 0.17, vs SRE-ReAct 5.76 actions, 120.17 s, 0.10. RCAgent slowest at 318.79 s because of self-consistency voting (p. 9). Figure 5 (seen as image, p. 9): HERO's actions rise Bank 3.87 -> Telecom 4.53 -> Market 5.56; ReAct and SRE-ReAct drop on Market (4.58, 4.76); RCAgent ~8-8.8; RCACopilot 10.32/8.84/12.00; mABC 12.4-13.2 (p. 9). Table 4: on Market HERO uses +0.80 actions vs SRE-ReAct for +27.03 COR (p. 9-10).

**4.4 RQ3.** Table 5 (p. 10): HERO COR 75.86 / 68.06 / 58.14 across buckets, ΔCOR −17.72, ΔAct +2.45. SRE-ReAct 55.17 / 43.73 / 32.56. mABC has a positive ΔCOR (+2.57) but only 23.26 in the hard bucket, which the authors correctly say is not robustness (p. 10). HERO is the only LLM method besides RCACopilot that spends more actions on harder cases.

**4.5 RQ4 ablation.** Table 6 (p. 10): full 67.46 COR; w/o HInit 45.37 (−22.09); w/o BState 42.69 with fewest actions 4.23 (stops early); w/o SEU (direct LLM scoring of hypotheses) 39.40, the worst (p. 10). Their reading: cards keep candidate quality, belief state prevents early cheap stops, structured evidence beats direct LLM scoring (p. 10).

**4.6 Case study.** Same Redis case. HERO keeps network and server-side hypotheses alive and asks a node-level timeout concentration question; all timeouts on one Redis node (p. 10-11). Figure 6 (seen as image, p. 11): a tree from "Redis Connection Timeout Alerts" to four branches (Network, Performance, Redis Proxy, Configuration), each with check questions; the red path "Redis Proxy -> All anomalies on same node -> Root cause node IP1:PORT1". Note: this tree looks a lot like a troubleshooting guide; it is a picture of the explored space, not of a learned procedure.
- Deployment numbers: "The evolved 13-type HypoLib attained 95.1% coverage over historical incidents during offline construction. In the latest month of deployment, only 1 of 170 live incidents was assigned to other. Among these incidents, 125 had SRE-confirmed root causes, and Hero achieved 86.4% accuracy on this confirmed subset" (p. 11). 86.4% of 125 = 108 incidents. No baseline was run in deployment.

### 5. Related Work

- Workflow-based RCA (RCACopilot, LLexus, Flow-of-Action, MicroRCA-Agent): strong control when knowledge is "explicit, stable, and execution-ready", but depends on "availability, coverage, and freshness" (p. 11).
- Open-ended and hypothesis-driven RCA. Closest: SpecRCA (hypothesize-then-verify, ICSE-NIER 2026). Difference: SpecRCA makes incident-specific hypotheses and verifies them in parallel as "verification units"; HERO reuses hypotheses from incident memory as "the control state" across rounds (p. 11).

### 6. Threats to Validity

- Internal: baseline adaptation; non-LLM baselines do not produce all OpenRCA fields (p. 11).
- External: ambiguity proxy; not all recent RCA variants compared; CompanyT is 60 incidents, "not evidence of universal industrial generality"; no formal inter-rater agreement on labels (p. 11).

### 7. Conclusion and data availability

- Restates gains; "ablations confirming that the gains come from the coordinated design" (p. 11).
- Code "will be released" under Tencent BlueKing GitHub (p. 11). Not released at time of the paper. Industrial data private.

## Tables and figures explained

- **Figure 2 (p. 3).** 217 of 355 incidents ambiguous (61.1%). Seven daily samples of 19-77 incidents. The label is the authors' judgement of tool outputs. It supports "ambiguity is common", but not a precise rate.
- **Table 1 (p. 8).** OpenRCA case counts (derived by me from the percentages, not stated except Market): Bank 136, Telecom 51, Market 148, total 335. So one Telecom case = 1.96 points and one Market case = 0.68 points. The biggest gaps: GPT-5.5 Telecom COR 90.20 vs best baseline 54.90 (+35 points, about 18 cases); DeepSeek-V3 Market COR 56.08 vs 29.05 (+27, 40 cases). On CompanyT (60 incidents) 81.67 vs 61.67 COR = 49 vs 37 incidents, a 12-incident difference from one run. Note the backbone effect: ReAct jumps from 20.90 COR (DeepSeek-V3) to 48.66 (GPT-5.5), while HERO moves from 67.46 to 74.93. So the scaffold matters most for weaker models; with GPT-5.5 the gap to the best baseline (SRE-ReAct 57.01) shrinks to about 18 points.
- **Table 2 (p. 9).** HERO's own COR moves 7.4 points between runs (57.43 to 64.86). Many per-subset margins in Table 1 are larger than this, but some (e.g., GPT-5.5 Bank HERO 83.82 vs mABC 77.21, 6.6 points) are inside the noise of one run. Baselines got no repeats.
- **Table 3 (p. 9).** HERO uses ~1 fewer tool call than SRE-ReAct and about the same wall time. Score/Act 0.17 vs 0.10 mostly reflects higher SR. No token count or dollar cost is reported, even though HERO adds planner and evaluator LLM calls per round that are not "actions".
- **Figure 5 / Table 4 (p. 9).** Per-subset action counts. HERO spends more actions on the harder Market subset; the simple ReAct baselines spend fewer. "COR gain per extra action" (33.90) is a ratio of small differences (0.80 actions) and should not be read as a stable rate.
- **Table 5 (p. 10).** Bucket sizes (derived from percentages): low ≈ 29 cases, mid ≈ 263, high ≈ 43. So the low and high buckets are small; one case in the low bucket = 3.4 points. HERO still loses 17.7 COR points from low to high ambiguity, so it reduces but does not remove the ambiguity problem.
- **Table 6 (p. 10).** All three parts matter, each ablation costs 22-28 COR points. Odd detail: w/o BState shows COR(6-10) 16.28 and ΔCOR −28.55, which are exactly RCAgent's numbers in Table 5; w/o HInit's COR(6-10) 32.56 equals SRE-ReAct's. Could be coincidence with small buckets (7/43 and 14/43), or a copy error. To verify. Also unclear what "w/o HInit" means when all methods are said to get the retrieved cards.
- **Figure 6 (p. 11).** Case tree; illustrative only.

## Key findings to cite (with page numbers)

- Audit of 33 business lines: SOP "effective coverage of 9.09%" (p. 3).
- 61.1% of 355 production incidents in a 7-day pilot judged diagnostically ambiguous (p. 3, Fig. 2).
- OpenRCA DeepSeek-V3: HERO COR/PAR/SR 67.46/92.54/79.77 vs best baseline SRE-ReAct 43.28/70.15/56.57 (p. 8, Table 1).
- OpenRCA GPT-5.5: HERO 74.93/91.94/83.78 vs SRE-ReAct 57.01/74.93/66.60 (p. 8).
- CompanyT (60 incidents): HERO 81.67/88.33/85.00 vs RCACopilot 61.67/71.67/66.94 (p. 8-9).
- HERO 4.72 actions/case vs 5.76 for SRE-ReAct; 124.13 s vs 120.17 s (p. 9, Table 3).
- Run-to-run SD of COR 3.04 points over 3 runs (p. 9, Table 2).
- COR in most ambiguous bucket 58.14 vs 32.56 for SRE-ReAct (p. 10, Table 5).
- Replacing structured evidence with direct LLM scoring drops COR from 67.46 to 39.40 (p. 10, Table 6).
- Deployment: 13 hypothesis types, 95.1% historical coverage, 1/170 incidents "other", 86.4% accuracy on 125 confirmed (p. 11).

## Quotable sentences

> "Existing large language model (LLM)-based RCA agents either rely heavily on predefined workflows, whose effectiveness is constrained by incomplete Standard Operating Procedure (SOP) coverage, or adopt open-ended diagnosis, which remains brittle when multiple plausible root-cause hypotheses are consistent with the observed evidence." (p. 1)

> "Workflow-based diagnosis therefore cannot serve as the default mechanism for practical microservice RCA." (p. 2)

> "Importantly, the scarcity of execution-ready SOPs does not imply an absence of operational knowledge." (p. 3)

> "The failure is therefore not insufficient search, but premature commitment under ambiguity." (p. 3)

> "Unlike SOPs, hypothesis cards do not prescribe step order or branching logic; they provide only the minimal structure needed to determine which plausible causes are worth distinguishing." (p. 4)

> "This shows that hypotheses must be updated through structured evidence rather than scored directly." (p. 10)

## Methodology weaknesses and things glossed over

- **The SOP-coverage claim is not tested by experiment.** 9.09% comes from an internal audit with no definition of "effective coverage"; it equals 3/33 business lines, so it may measure "lines with any SOP", not the share of incidents an SOP would solve (p. 3). No experiment compares an agent with good SOPs against HERO on cases where SOPs exist. RCACopilot is the only "workflow" baseline and is called "weak-SOP" (p. 7). So the paper shows HERO beats a weak workflow system, not that workflows are worse when they exist.
- **HERO itself depends on a curated taxonomy.** In deployment it is 13 cause types with human review of new types (p. 5, p. 11). That is a coverage assumption too, just at a coarser grain. 95.1% coverage with 13 coarse types is easy to reach; the coverage that matters is whether the cards carry the right discriminating check. Not measured.
- **OpenRCA cards share the label space.** Card taxonomy = OpenRCA's fault types, plus knowledge from "the official RCA-Agent prompts" (p. 5, p. 7). The candidate set is close to the answer space. They excluded OpenRCA cases from card building, which is good, but the AIOps Challenge source data is from the same systems, so system-specific patterns can carry over.
- **Fair comparison is partly fair.** Baselines get the same retrieved cards (p. 7), good. But SRE-ReAct is the authors' own baseline; prompts for baselines are not shown.
- **One run per config**, 3 repeats only for HERO on one subset with one model (p. 8-9). No significance tests. Some per-subset gaps are within HERO's own run-to-run spread.
- **Belief numbers are LLM guesses.** Polarity and strength c come from an LLM evaluator (p. 6). Dempster-Shafer math on top gives a formal look, but the inputs are not calibrated. Thresholds 0.8/0.2 and top-k=3 were tuned "based on pilot runs" on unstated data (p. 8); possible tuning on the test set.
- **No token or money cost.** Only tool calls and seconds (p. 9). Planner and evaluator calls are hidden cost.
- **Ambiguity proxy is undefined in detail.** "candidate root-cause types associated with its triggering alert" (p. 7): who made this mapping? Buckets at the ends are small (≈29 and ≈43 cases, derived).
- **Pilot labelling of ambiguity** has no method, annotators or agreement (p. 3).
- **Industrial evaluation**: 60 incidents, one run, no inter-rater agreement (p. 11); deployment month has no baseline comparison (p. 11).
- **Possible table copy issue** in Table 6 vs Table 5 (see above).
- **Code not yet released** (p. 11); no artefact to check.
- **Modalities**: metrics, logs, traces, topology, recent changes only. No kernel or OS-level data, so "decisive checks" are limited to what these show.

## Open questions the paper leaves

- When a good SOP/blueprint exists, does hypothesis control still help, or does it waste actions? — Yes, our correct-blueprint vs no-blueprint runs answer part of this; a HERO-like mode over our blueprints would answer the rest.
- How does HERO fail when the true cause is outside the top-3 cards? Only "1 of 170 to other" is reported, no accuracy on those cases. — Our wrong-blueprint condition is the direct analogue; we measure it.
- Are LLM-assigned evidence strengths calibrated? — Our decision-rule tools give deterministic verdicts, so we could compare tool verdict vs LLM-judged strength.
- Does the advantage hold with fine-grained causes (mechanisms, not 13 coarse types)? — Our 79 problems are finer-grained; partly answerable.
- Would kernel-level evidence reduce ambiguity at the source (e.g., run-queue vs network wait)? — Yes, this is our angle.
- Variance across runs for baselines. — Our protocol with repeats can show this for our own setup.

## How we can use it

**How our blueprints relate to hypothesis testing (requested analysis).**
- HERO's card = one cause type + evidence signatures + verification clues, no step order (p. 4). Our blueprint = one root cause + mechanism + signal + a decision rule shipped as a tool with a verdict line + procedure + evidence + limits. So a blueprint is a card plus an executable discriminating test plus an ordered procedure. It is richer and more expensive to write.
- HERO's selector analogue is top-k=3 card retrieval (p. 8). Our selector picks one blueprint. HERO keeps three alive; we commit to one early unless the agent's "weigh 2-3 explanations" judgement kicks in. That is exactly the "premature commitment" risk they describe, moved one level up: to the selector.
- HERO's diagnostic question (H+, H−, modality) (p. 5-6) is what our decision rule already is, but fixed in advance: our verdict tool tests "this cause vs its usual look-alikes" with a deterministic rule. Their evaluator gives a soft LLM score; our tool gives a hard verdict from data. Their own ablation says LLM direct scoring is the weakest variant (p. 10), which supports using measured tests over LLM judgement.
- Our "weigh 2-3 explanations" step is an informal belief state, held in the LLM's text. HERO's argument (C2, p. 3-4) is that this is fragile. A reviewer can say our agent has the same free-text weakness.
- Where we are stronger: the blueprint's decision rule is a real hypothesis test on kernel data, written and checked by experts on our runs. Where HERO is stronger: it does not need one blueprint per problem, and it handles unknown types with an "other" class.

**Threats a reviewer could raise against us, based on this paper.**
- "Blueprints are SOPs; SOP coverage in practice is ~9% (Lyu et al.)." Our answer must be numbers: the selector's accuracy, the agent with no blueprint and with a wrong blueprint, and the cost of writing a blueprint. Also point out that HERO also needs a curated type library and a human-reviewed taxonomy.
- "74 blueprints for 79 problems, so you evaluated near-full coverage." HERO's whole point is the low-coverage case. We should report what happens on problems that have no blueprint (held-out families), if we have them.
- "Your selector commits to one hypothesis." Consider top-k selection or a fallback.
- "Single runs / no variance" — HERO did this too, but we should not.

- **Related-work sentence (draft):** Lyu et al. (2026) argue that SOP-driven agents are limited by sparse SOP coverage and that open-ended agents commit too early under ambiguous evidence; their HERO keeps a small set of candidate causes from past incidents, tracks belief over them, and asks the question that best separates the leading ones. Our blueprints take the opposite trade-off: each carries an expert-written, executable decision rule over kernel traces, and we measure directly what happens when the blueprint is wrong or missing.
- **Method to borrow:** (1) Top-k blueprint candidates from the selector, then run each candidate's decision-rule tool as the "discriminating question" and pick by verdicts; this is HERO's loop with deterministic tests. (2) An explicit "other / none fits" outcome. (3) Their metrics: COR/PAR-like partial credit, Actions, Score/Act, ΔAct by difficulty. (4) An ablation "free-text weighing vs explicit candidate list". (5) Report ambiguity-stratified accuracy (e.g., by number of look-alike problems for a symptom).
- **Compare with our results:** Not directly comparable (OpenRCA vs our kernel-trace runs). We can compare the shape: HERO's gain over ReAct is largest with the weakest backbone (DeepSeek-V3: +46.56 COR, p. 9) and smaller with GPT-5.5 (+26.27 COR vs ReAct, p. 8). Check whether our blueprint gain also shrinks with stronger models.
- **Weakness or reviewer comment of ours it helps fix:** IDs from PLAN.md not known to me. To map: "SOP coverage / generality" threat; "selector commits too early" threat; "repeats and variance" threat.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. It is a competing design for how expert knowledge enters an RCA agent (light cards + belief control vs our full blueprints with tools).
- Observability data: uses metrics, logs, traces via modality subagents. No kernel traces. Their motivating example (network vs one bad Redis proxy node) is the kind of ambiguity kernel data can split early (per-host socket waits, retransmits, run-queue delay), which is an argument for our modality.
- Performance analysis: incidents include latency spikes and timeouts; same problem class as ours.

## To verify

- OpenRCA per-subset case counts (Bank 136, Telecom 51) and Table 5 bucket sizes (≈29/263/43) are my derivations from the percentages, not stated in the paper.
- Whether Table 6 rows w/o BState and w/o HInit really share numbers with RCAgent and SRE-ReAct in Table 5, or this is a copy error.
- Whether "effective coverage 9.09%" means 3 of 33 business lines (my reading) or something else.
- That "CompanyT" is Tencent: inferred from author affiliations and the Tencent BlueKing repo; the paper does not say it.
- Code release at https://github.com/TencentBlueKing (promised, p. 11).
- Our PLAN.md reviewer IDs for the threats above.
- Whether our selector has a "none fits" output (affects the comparison with HERO's "other" class).

## Terms

- Hypothesis card: a short record of one possible root cause with its typical evidence and how to verify it, without step order.
- Diagnostic ambiguity: the state where the evidence so far fits several root causes equally well.
- Salience-following: continuing to collect evidence for the explanation that looks most obvious, instead of testing alternatives.
- Basic belief assignment (BBA): a Dempster-Shafer way to spread belief over sets of hypotheses, including "don't know yet" (the whole set).
- Pignistic transformation (BetP): a rule that turns set-level belief into one score per hypothesis by splitting each set's belief equally among its members.
- PCR6: a rule for combining several pieces of belief evidence that keeps track of where they conflict.
- OpenRCA: a public benchmark (ICLR 2025) of RCA cases with metrics, logs and traces from Bank, Telecom and Market systems, scored on component, time and reason.
- COR / PAR / SR: OpenRCA scores; fully correct cases, cases with at least one correct element, and share of all required elements matched.
- ReAct: the standard agent loop of thought, tool action, observation.
- Score/Act: SR divided by number of tool calls; diagnosis quality per tool call.
- SOP (Standard Operating Procedure): a written, step-by-step procedure engineers follow to handle a known incident type.
