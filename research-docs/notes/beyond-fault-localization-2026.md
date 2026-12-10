# Beyond Fault Localization: trajectory-level study of LLM agents for microservice RCA (P-062)

## Citation

- **APA:** Lu, Q., Fang, A., Xu, J., Shang, J., Zhang, S., Yang, Y., Yan, X., & He, P. (2026). Beyond fault localization: A trajectory-level study of LLM agents for microservice root cause analysis. *arXiv preprint* arXiv:2608.21310v1 [cs.SE].
- **In-text:** (Lu et al., 2026)
- **PDF:** `research-docs/papers/blueprint-references/misc/Beyond Fault Localization - A Trajectory-Level Study of LLM Agents for Microservice RCA.pdf`
- **Version:** preprint (arXiv v1, dated 21 Aug 2026, p. 1). Not peer-reviewed as printed. If a published version appears, page numbers and numbers may differ.
- **Cite key:** lu2026beyond

```bibtex
@misc{lu2026beyond,
  author        = {Lu, Qisheng and Fang, Aoyang and Xu, Junjielong and Shang, Jin'ao and Zhang, Songhan and Yang, Yifan and Yan, Xiaochuan and He, Pinjia},
  title         = {Beyond Fault Localization: A Trajectory-Level Study of {LLM} Agents for Microservice Root Cause Analysis},
  year          = {2026},
  eprint        = {2608.21310},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note          = {arXiv preprint, v1, 21 Aug 2026}
}
```

Affiliations (p. 1): The Chinese University of Hong Kong, Shenzhen; one author from Xi'an Jiaotong University. Pinjia He and Aoyang Fang are co-corresponding authors. Same group as RCABench and OpenRCA.

## Why it matters for our paper (2–4 lines)

This is the closest published study of *how* LLM RCA agents reason, not only whether the final answer is right. It gives us a ready vocabulary for analysing our agent runs (navigation, evidence use, intent, a failure taxonomy) and a defense (DIAGGUARD) whose "Verifier self-audit" checks look a lot like our blueprint decision rules. It belongs in related work (agent evaluation), method (trajectory metrics we can add), and discussion/threats (a strong general agent already gets 79–90% without any expert procedure). Its held-out results also show agents fail badly on faults below the service tier (node, disk I/O), which is the gap kernel traces fill.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study + small method (DIAGGUARD) |
| Data source | RCABench (TrainTicket, 500 of 1,430 cases, random sample) for RQ1–RQ3; AIOps Challenge 2025 (400 incidents, 10 core services, e-commerce) for RQ4–RQ5 (p. 3) |
| Scope (country, system, domain) | Microservice RCA; metrics, logs, distributed traces queried by SQL; no kernel data |
| Period | Model prices as of 2026-02-15 (p. 3); paper Aug 2026 |
| Sample size (N, unit) | 3,500 trajectories = 7 framework-model arms x 500 cases (p. 3-4); 92,501 SQL actions intent-labelled (p. 5); 154 failed trajectories hand-coded (p. 5); 400 held-out incidents x 5 runs for DIAGGUARD (p. 10-11) |
| Main method | Annotate service-level fault propagation graphs; normalise trajectories into thought-action-result rounds; label each round's navigation and evidence use against the graph; label each SQL with one of 11 SRE intents (LLM judge); open-code failures into a taxonomy; build Grounder + Verifier around the agent |
| Evaluation (metric, baseline) | Acc@1, pass@k, Node F1 and Edge F1 of the agent's self-reported propagation graph, Acc@1 by causal-chain depth, rounds, ktok, $; six frameworks (ThinkDepth.ai, AIQ, TaskWeaver, Claude Code, OpenRCA, mABC); DIAGGUARD vs bare ThinkDepth.ai baseline plus ablation |
| Main finding (one line, with number) | Final accuracy hides poor process: even correct runs reconstruct propagation edges only partially (correct-run Edge F1 never above 0.67, p. 7); failures cluster into omit / misread / ungrounded; DIAGGUARD raises held-out Acc@1 from 43.5% to 52.5% (p. 10-11) |

## Section-by-section notes

### Abstract

- Argues RCA evaluation only checks the "endpoint" (right service or not). This says nothing about the evidence or the propagation route, both of which an on-call SRE needs before acting (p. 1).
- Treats RCA as an observable process. Evaluates 3,500 trajectories against manually curated service-level fault-propagation paths (p. 1).
- Claims: correct localisation can come with a wrong propagation path; good runs stay on the "fault-impact surface", act on evidence, and widen their query types as they go deeper; bad runs drift, ignore decisive evidence, or loop in shallow queries (p. 1).
- Three failure kinds: evidence omitted, evidence misread, unsupported inference replaces evidence (p. 1).
- DIAGGUARD (grounding before localisation, verification after) raises Acc@1 from 43.5% to 52.5% on a held-out model, benchmark and topology (p. 1).

### I. Introduction

- Fig. 1 (p. 1): a made-up but typical trajectory. The agent ranks services by error count, hypothesises the top one, reaches the true root-cause service at steps 37–40 but never inspects its metrics, then reports the affected service. Outcome metrics (Acc@k, MRR, MAP) only see "wrong".
- Key argument (p. 2): causal graphs in prior RCA are statistically inferred dependencies, not the route this specific fault took. Agent-trace studies (e.g., Bouzenia and Pradel) lack a domain ground truth. So the missing piece is a per-incident propagation path.
- RCABench gives root-cause labels only, not paths (p. 2). Different agents also log differently, so trajectories need normalising.
- Two questions: characterisation (RQ1 outcome and cost, RQ2 navigation and intent, RQ3 why wrong) and intervention (RQ4 does DIAGGUARD help, RQ5 which part helps) (p. 2).
- Trajectory analysis (RQ2–RQ3) only covers the four frameworks whose tool calls are SQL against a shared store (p. 2).
- Contributions: annotated propagation-path dataset, trajectory framework, 3,500-trajectory study, failure-derived intervention (p. 2). They promise to release the paths, pipeline, codebook and prompts (p. 2). Not released at the time of the preprint as far as the PDF shows.

### II. Related Work

- A. Traditional RCA: statistical correlation, graph-based propagation, causal inference, multimodal learning. All return a ranking, not a reasoning process (p. 3).
- B. LLM RCA: "workflow" (one-pass prompt over preprocessed telemetry; e.g., RCACopilot-style, COCA) vs "agentic" (multi-turn tool calls; mABC, OpenRCA; others add SOP-derived tools, self-consistency, memory, SRE-role agents [35]–[39], incl. Flow-of-Action, RCAgent, STRATUS). Fine-tuned RCA models (ThinkFL, FoundRoot) are out of scope (p. 3). Claim: all are judged only on outcome.
- C. Advanced agents: deep-research agents (DeepResearch Bench; AIQ, TaskWeaver, ThinkDepth.ai) and Claude Code, repurposed for RCA under one harness (p. 3).
- D. Trajectory analysis: visual debugging tools, trajectory mining for optimisation, failure attribution in multi-agent systems. Three concurrent RCA-agent studies: Riddell et al. (FORGE 2026, "Stalled, biased, and confused"), Kim et al. (single OpenRCA architecture across models), STAR (post-hoc repair of failing stages) (p. 3). Theirs differs by multiple frameworks, raw telemetry, path ground truth, and a preventive intervention.

### III. Study Setup

- A. Six frameworks (p. 3): ThinkDepth.ai (deep research, self-balancing ReAct loop), AIQ (requery-and-refine ReAct), TaskWeaver (code-first plan executor), Claude Code (commercial coding agent), OpenRCA (RCA-specific loop), mABC (two-stage multi-agent with "blockchain-inspired" consensus).
- B. Models and prices per 1M input/output tokens as of 2026-02-15 (p. 3): qwen3.5-plus $0.115/$0.688; claude-sonnet-4.6 $3/$15; doubao-seed-2.0-pro $0.44/$2.22.
- C. Benchmarks (p. 3): RCABench (hierarchical service-to-code fault labels; 500 of 1,430 cases, simple random sample without replacement) and AIOps 2025 (400 incidents, 10 core services).
- Design (p. 3-4): horizontal comparison of six frameworks on Qwen, plus ThinkDepth.ai on Sonnet = 7 arms. DIAGGUARD built on ThinkDepth.ai and validated on AIOps 2025 with Seed 2.0 Pro ("held-out setting").
- Note: Claude Code is run with a Qwen backbone (Table II, p. 7). The paper does not explain how.

### IV. Characterization Methodology

- A.a Propagation-path annotation (p. 4): from injection metadata (target service, fault window), pre/post traces, metrics, logs and the static TrainTicket call graph, they build G* = (V*, E*). Nodes = fault-affected services. Each directed edge is a propagation step via a service call or shared physical resource, backed by abnormal spans, metric shifts or log signatures in the fault window.
- A.b Trajectory collection (p. 4): each run gives thought-action-result triples. A final "compression prompt" makes the agent report a root-cause service and a self-reported propagation graph G = (V, E). Edges "need not be query-verified" (p. 4).
- B. Metrics (p. 4-5):
  - Rounds T = [τ1..τn], τi = (thought, action, result). Four frameworks issue SQL over a shared telemetry interface; mABC and OpenRCA keep their native data access.
  - Budget: rds = effective rounds (rounds with at least one tool call), ktok = mean input+output tokens in thousands, $ = tokens at list price.
  - Acc@1 (eq. 1): correct if the predicted service is in the ground-truth root-cause set (one or two services).
  - pass@k (eq. 2): fraction of incidents where at least one of k runs is correct. Only for repeated configs (DIAGGUARD).
  - Node F1 (eq. 3) and Edge F1 (eq. 4) between G and G*. Node F1 = service-set recovery; Edge F1 = directed-link recovery (p. 4-5).
  - Rounds and F1 split by correct / incorrect (p. 5).
  - Causal-chain depth d* = shortest path from root cause to the SLO-alarming service in G* (p. 5).
- C.1 Behaviour view (p. 5): each round is reduced to one "primary service", chosen lexicographically by (i) distance to nearest root cause along G* (off-path gets a large penalty), (ii) unvisited before visited, (iii) higher visit count. On-path if any candidate is on G*.
  - Navigation transitions between consecutive rounds: 10 types in 5 families (Fig. 3, p. 6): Advance (Step, Dive), Lateral (Branch, Reprobe), Return (Rejoin, Retrace), Regress (Ascend, Backtrack), Off-Path (Stray, Wander).
  - Evidence utilisation (p. 5): compare round i+1's action services with the on-path subset of round i's result services. Four labels: utilized (cites a concrete fact), partial (loose reference), ignored, no_data (result empty) (Fig. 3, p. 6).
- C.2 Intent view (p. 5): each SQL action gets one of 11 intents (Table I) plus six tag axes derived deterministically from SQL text. An LLM classifier (claude-opus-4.8) labels 92,501 SQL actions, anchored on SQL and returned evidence rather than the agent's narrative. Summaries: intent distribution and intent n-grams (to find loops).
- D. Failure coding (p. 5): for each fault type, they write down the "expected evidence" (typed queries that would confirm the surface services and dependencies) using the intent/tag vocabulary. A failed run is read as a shortfall against this. Three families: OMIT (reachable but never queried), MIS (retrieved but misread or scoped to the wrong dependency), GEN (reasoning failure not tied to one evidence unit). Codebook from open coding by two authors; Opus 4.8 assists retrieval; every code checked by hand. 154 failed trajectories (50 Sonnet, 104 Qwen) coded independently by two authors (p. 5).
  - The 104 Qwen failures equal 500 - 396 correct for ThinkDepth.ai-Qwen (Fig. 5a, p. 9). So the taxonomy is built only from the two ThinkDepth.ai arms, not from AIQ, TaskWeaver or Claude Code.
- E. Reliability (p. 5-6): propagation graphs: one author did all 500; second author did 100 random; matched on 93%. Intent labels: two authors judged 1,000 stratified classifier labels, agreed on 99% (Cohen's κ = 0.83); classifier correct on 97% against consensus. Failure codes: identical code sets on 144 of 154 (93.5%) (p. 6).

### V. Characterization Results

- A. RQ1 effectiveness and cost (Table II, p. 7).
  - Open-ended adaptive agents lead: ThinkDepth.ai 79.2%, AIQ 77.6%, Claude Code 79.6% Acc@1. TaskWeaver 65.2% (fixed plan), OpenRCA 46.6% (commits as soon as it can), mABC 42.6% (no iteration) (p. 7).
  - None of the top three were built for RCA (p. 7).
  - Sonnet ThinkDepth.ai: 90.0%, +10.8 pp over Qwen. Top-band frameworks differ by only 2.0 pp; model swap is over 5x that. "Finding 1": backbone model is the dominant lever among top frameworks (p. 7).
  - Depth: every Qwen framework drops from d*=2 to d*=5 (Claude Code 89.5→57.1%, AIQ 86.8→42.9%). Sonnet stays flat 85.7–96.8% (p. 7).
  - Reconstruction: correct-run Node F1 rises from 0.49 (mABC) to 0.83 (ThinkDepth.ai); correct-run Edge F1 from 0.15 to 0.66. Correct-run Edge F1 never above 0.67. Sonnet vs Qwen barely moves it (Node 0.82 vs 0.83, Edge 0.67 vs 0.66) despite +10.8 pp Acc@1 (p. 7).
  - From correct to incorrect runs, Node F1 drops 16–32%, Edge F1 drops 43–67% (p. 7). Failed runs still spot anomalous services but do not chain them. "Finding 2".
  - Budget: top band 45–54 effective rounds, over 1,500 ktok, about $0.2 per case; constrained agents under 700 ktok and at most $0.09. Sonnet uses fewer rounds than Qwen but costs $4.64 per case because of price (p. 7).
  - In every iterative arm, incorrect runs use more rounds than correct ones, by up to 11.4 rounds, and have lower F1. "Finding 3": budget does not predict quality (p. 7-8).
- B. RQ2 behaviour (p. 8; Fig. 5, p. 9). Excludes mABC and OpenRCA. Centres on the ThinkDepth.ai Qwen/Sonnet pair; claims other Qwen SQL frameworks look similar (no numbers shown).
  - Correct runs rely on Reprobe (re-query on-path services at same depth); incorrect runs have more Stray/Wander and Retrace (p. 8).
  - Sonnet acts on the previous result (utilized or partial) on 54.3% of rounds vs Qwen 24.9% (p. 8). "Finding 4".
  - Intent profile cosine similarity: Sonnet vs any Qwen arm 0.907–0.928; Qwen frameworks among themselves 0.947–0.989 (p. 8). So the model shapes strategy more than the framework does.
  - Sonnet pivots mid-trajectory to metric_enum, callgraph, resource_probe and network_flow. resource_probe appears in 82.8% of Sonnet trajectories vs 16.6% of Qwen (p. 8).
  - Per-fault accuracy Qwen vs Sonnet: RESOURCE 75% vs 94%, CODE (JVM) 66% vs 93%, NETWORK 82% vs 89%, HTTP 88% vs 87% (p. 8).
  - Shallow loops: trace-follow 5-gram 0.96 per Qwen trajectory vs ≤0.12 for Sonnet (p. 8). "Finding 5".
- C. RQ3 failure taxonomy (p. 8; Table III, p. 10).
  - GEN1 anchor lock, GEN2 fabricated out-of-schema cause, GEN3 giving up a channel after tool friction (p. 8).
  - Qwen fails mostly by omission; Sonnet mostly by misreading and fabrication (p. 8). "Finding 6".

### VI. Intervention and Validation

- Fig. 6 (p. 10): held-out AIOps 2025 incident. Disk-I/O fault on TiKV storage node tidb-tikv-0 shows only as downstream tail latency (product lookup ~10 ms → 14 s; p99 0.25 s → 10 s; disk write 15 → 105 Mbps). Baseline anchors on a chronically noisy Ad service (error rate 0.25% → 0.69%, marked "chronic noise") and never leaves the service tier. Baseline shows MIS2, OMIT1, OMIT3, OMIT5, OMIT6, GEN3 at once (p. 9).
- A. Design (p. 9-10): "Diagnostician" = ThinkDepth.ai adapted to AIOps 2025. Grounder (agentic grounding, after ReFoRCE) shows the agent what telemetry exists (distinct values, wider evidence). Verifier (inference-time verification) does a diagnostic-discipline self-audit and soundness check before commit. Both "answer-agnostic". Each check maps to a mined mode and was frozen before validation runs (p. 10).
- Verifier excerpt (p. 10) is a baseline-comparison rule from OMIT1: compare abnormal vs normal window for the same entity and metric; if the signal already exists in normal, it is chronic and cannot be the anchor.
- B. RQ4 (Table IV, p. 10-11): Acc@1 43.5→52.5% (+9.0), pass@3 56.9→67.1%, pass@5 62.3→73.0%. Gains in all nine fault types, from +1.0 (DNS) to +20.8 (I/O). Lower absolute accuracy than RCABench because half the fault types are below the service tier and raise no SLO, and the required granularity varies (service, pod or node) (p. 10). "Finding 7".
- RQ5 (Table V, p. 11): Grounder alone +4.5, Verifier alone +4.1, both +9.0. Authors read this as near-additive and complementary.

### VII. Threats to Validity

- External: one topology (TrainTicket) for RQ1–RQ3; partly mitigated by the held-out DIAGGUARD test (p. 11).
- Internal: residual implementation differences across frameworks and models (p. 11).
- Construct: labels rest on manual annotation, LLM classification and human review (p. 11).
- Conclusion: each RQ1–RQ3 config run once, no significance tests; "indicative" only. RQ4–RQ5 use 5 runs (p. 11).

### VIII. Conclusion

- Final-answer accuracy hides incomplete reconstruction; effective diagnosis is evidence-grounded and on-surface; failures form a small taxonomy; DIAGGUARD helps on held-out data (p. 11).
- Future work: turn trajectory labels into reinforcement-learning signals; harder, more production-like incidents (p. 11).

### References / appendices

- No appendix. References [1]–[62] (p. 11-13). Useful ones for us: Riddell et al. FORGE 2026 [52], Kim et al. 2026 [53], STAR 2026 [54], Flow-of-Action [35], STRATUS [39], RCABench [13], Bouzenia and Pradel trajectory study [7], ReFoRCE grounding [61], verification survey [62].

## Tables and figures explained

- **Fig. 1 (p. 1, viewed):** illustration only, no data. Shows the core claim: an agent can reach the right service and still answer wrong because it did not inspect the decisive metric.
- **Fig. 2 (p. 4, viewed):** pipeline overview. Phase 1: agents issue SQL over metrics/traces/logs; authors annotate paths. Phase 2: RQ1 (accuracy, Node/Edge F1, depth, cost), RQ2 (navigation, evidence use, intent distribution, intent n-grams), RQ3 (failure families).
- **Fig. 3 (p. 6, viewed):** label vocabulary. Panel D example: an agent wanders r6–r9 in the off-path band, then dives to the root cause at r11. Useful as a template for plotting our agent's path through a blueprint.
- **Table I (p. 6, viewed):** 11 intents in 5 families (Symptom, Topology, Resource, Liveness, Inventory) plus 6 tag axes (granularity, window, time, emission, resource_family, symptom_signal). The "window" axis (abnormal / normal / contrast) matters: a contrast query is how you avoid OMIT1.
- **Fig. 4 (p. 7, viewed):** one real SQL query on ts-order-service JVM memory/CPU/thread/DB-pool metrics labelled resource_probe with tags. Shows labels come from the SQL, not from what the agent says.
- **Table II (p. 7, viewed):** the main RQ1 table. What the numbers mean:
  - Acc@1 spread across frameworks on the same model is large (42.6 to 79.6, 37 pp). So agent design matters a lot at the low end. At the top it saturates (2 pp spread).
  - The model swap is +10.8 pp on one framework. This is one comparison on one framework, not a general law.
  - Edge F1 averages 0.09–0.64. Even the best run gets roughly two of three propagation edges right on correct cases. The 0.67 "ceiling" is for the agent's self-reported graph after a compression prompt, so it partly measures how well the agent writes a graph, not only how well it investigated.
  - Depth columns: Qwen ThinkDepth.ai loses 28 pp from d*=2 to d*=5; Sonnet does not. Depth-bin sizes are not given, so the d*=5 numbers may rest on few cases (57.1 and 42.9 suggest a bin of about 7 or 14 cases; I am not sure).
  - Cost: Sonnet ThinkDepth.ai costs $4.64 per case, about 22x the Qwen arm ($0.21) for +10.8 pp.
  - Rounds: incorrect > correct in every iterative arm (e.g., Claude Code 62.7 vs 51.3). This is a usable early-warning signal: a long run is more likely wrong.
- **Fig. 5a (p. 9, viewed):** bar shares. ThinkDepth.ai-Qwen: Reprobe about 68% correct vs 43% incorrect; utilized about 23% vs 15%; no_data about 20% vs 30%; ignored about 53% in both. ThinkDepth.ai-Sonnet: Reprobe about 74% vs 45%; Stray and Wander about 2–5% correct vs about 16% incorrect; utilized about 41% vs 18%; ignored about 31% vs 42%; no_data about 12% vs 25%. (Values read from the bar chart; approximate.) Meaning: for Qwen, ignoring evidence is common in both correct and incorrect runs, so "ignored" alone does not separate them for Qwen. Empty queries (no_data) do.
- **Fig. 5b (p. 9, viewed):** stream plot of intents over normalised progress. Sonnet: symptom_scan 23%, log_inspect 17%, trace_follow 9%, metric_dump 10%, resource_probe 13%, network_flow 6%, keyword_search 8%, callgraph 5%; median 25 moves. Qwen: symptom_scan 25%, log_inspect 22%, trace_follow 20%, metric_dump 11%, lifecycle_probe 5%, metric_enum 5%; median 34 moves. Meaning: Qwen spends a fifth of its moves following traces and almost none on targeted resource probes.
- **Table III (p. 10, viewed):** failure prevalence within each model's failure pool (n=50 Sonnet, n=104 Qwen; modes overlap).
  - Biggest Qwen modes: OMIT2 edge untested 68.3%, OMIT3 resource gap 63.5%, MIS3 semantics misread 61.5%, OMIT1 baseline gap 51.9%, MIS1 silence-as-health 44.2%.
  - Biggest Sonnet modes: MIS3 86.0%, GEN2 out-of-schema fabrication 82.0%, OMIT2 54.0%, MIS2 salience bias 42.0%.
  - Meaning: the stronger model gathers more but over-interprets and invents causes outside the fault schema. A stronger model does not remove failures; it moves them from "did not look" to "looked and over-reached".
  - Caution: percentages are of failures only. There is no matching rate for correct runs, so we cannot tell whether, say, OMIT2 is also common in correct runs (Edge F1 0.66 suggests it might be).
- **Fig. 6 (p. 10, viewed):** held-out case study. A storage-node disk fault visible to the agent only as service latency. The baseline picks a chronically noisy service.
- **Fig. 7 (p. 10, viewed):** architecture sketch. Agent query/observe loop; Grounder (distinct values, wider evidence); Verifier (discipline, soundness check). No internals beyond the one prompt excerpt.
- **Table IV (p. 11, viewed):** baseline vs DIAGGUARD on AIOps 2025, Seed 2.0 Pro, 5 runs. Acc@1 43.5±0.6 vs 52.5±1.1 (+9.0 pp, about 21% relative). The sd is small, so the gain is well above run-to-run noise. Per type: Node 4.1→19.5, I/O 2.1→22.9, Change 32.4→39.0, Network 78.1→88.2, Config 75.6→84.4, DNS 43.8→44.8, Pod 42.7→45.0, JVM 65.1→67.3, Stress 52.4→62.4. Meaning: the bare agent almost never localises node-level and disk-I/O faults (2–4%). Even with DIAGGUARD they stay near 20%. Below-the-service-tier faults remain the weak spot.
- **Table V (p. 11, viewed):** ablation. Baseline 14.1 rds, 176.8 ktok, $0.09. Verifier only (w/o Grounder): +4.1 pp at 343.8 ktok, $0.17 (about 2x cost). Grounder only (w/o Verifier): +4.5 pp at 212.1 ktok, $0.10. Full: +9.0 pp at 318.5 ktok, $0.16. Meaning: Grounder gives the most gain per dollar. The full stack costs about 1.8x the baseline. No cost-matched baseline (e.g., baseline with self-consistency at same token budget) is shown, and the baseline's own pass@3 (56.9%) already beats DIAGGUARD's Acc@1 (52.5%), so three cheap baseline runs at about $0.27 give a similar "at least one right" rate (but pass@k needs an oracle to pick the right run).

## Key findings to cite (with page numbers)

- Open-ended general agents (ThinkDepth.ai 79.2%, AIQ 77.6%, Claude Code 79.6%) beat RCA-specific ones (OpenRCA 46.6%, mABC 42.6%) on 500 RCABench cases with Qwen (p. 7).
- Swapping Qwen for Sonnet on ThinkDepth.ai gives 90.0% Acc@1 (+10.8 pp); top frameworks differ by only 2.0 pp (p. 7).
- Correct-run Edge F1 never exceeds 0.67; Node F1 drops 16–32% and Edge F1 43–67% from correct to incorrect runs (p. 7).
- Incorrect runs use more rounds than correct ones in every iterative arm, by up to 11.4 rounds (p. 7-8).
- Sonnet acts on the previous result on 54.3% of rounds vs 24.9% for Qwen (p. 8).
- resource_probe used in 82.8% of Sonnet vs 16.6% of Qwen trajectories (p. 8).
- Failure families: OMIT (6 modes), MIS (3), GEN (3); e.g., Qwen OMIT1 baseline gap 51.9%, Sonnet GEN2 fabrication 82.0% of failures (p. 10).
- DIAGGUARD: Acc@1 43.5→52.5%, pass@5 62.3→73.0% on AIOps 2025 with Seed 2.0 Pro (p. 10-11).
- Baseline Acc@1 on node faults 4.1% and I/O faults 2.1% (p. 11).
- Annotation reliability: 93% path agreement on 100 cases; intent κ = 0.83; failure codes 93.5% identical (p. 5-6).

## Quotable sentences

> "the same correct label can be supported by strong or weak evidence, and a wrong label is only useful for continuous improvement if its failed reasoning can be inspected" (p. 1)

> "causal graphs in prior work capture statistically inferred service dependencies, not the incident-specific route a fault actually traveled" (p. 2)

> "Reasoning budget varies across frameworks and backbone models but does not predict diagnostic quality: failed runs consume more rounds than successful ones" (p. 8)

> "Agent failures reduce to three evidence-handling modes: decisive evidence is never gathered, is gathered but misread, or is overridden by ungrounded reasoning." (p. 8)

> "half of its fault types lie below the service tier and raise no SLO, so the agent starts blind" (p. 10)

> "Each characterization configuration (RQ1–RQ3) is run once without significance testing, so its reported differences are indicative" (p. 11)

## Methodology weaknesses and things glossed over

- **One run per configuration for RQ1–RQ3, no significance tests** (p. 11). The 2.0 pp spread among top frameworks is likely inside run-to-run noise, so "backbone is the dominant lever" rests on one model pair on one framework.
- **The "propagation graph" is self-reported after a compression prompt, and its edges "need not be query-verified"** (p. 4). Edge F1 mixes investigation quality with the model's skill at writing a plausible graph. A model could guess edges from the TrainTicket call graph without evidence.
- **Ground truth is the authors' own annotation.** Agreement is a single % match on 100 of 500 cases (p. 5); "match" is not defined (exact graph? node set?). No chance-corrected measure.
- **Behaviour labels use the ground truth.** The primary-service rule ranks by distance to the true root cause (p. 5). So "on-path" analysis is hindsight. It cannot be used at run time and may make correct runs look more "on-path" by construction.
- **Failure taxonomy comes only from the two ThinkDepth.ai arms** (154 = 50 + 104 failures; p. 5, p. 9). It is not shown to hold for AIQ, TaskWeaver or Claude Code.
- **No control group for failure modes.** Prevalence is reported only within failures (p. 10). Without the same codes on correct runs we cannot say a mode causes failure.
- **Fault-type mapping to failure modes is not reported**; Table III has no per-fault breakdown.
- **LLM judge is from the same vendor as one studied model** (claude-opus-4.8 labels both Sonnet and Qwen trajectories, p. 5). Possible style bias; checked only by 1,000-label human sample (97% correct).
- **DIAGGUARD cost and fairness.** About 1.8x tokens of baseline (Table V, p. 11). No same-budget baseline (more rounds, self-consistency, or a generic "check your answer" prompt). So we cannot separate "taxonomy-derived checks" from "any extra verification".
- **Fig. 6 held-out incident used to illustrate the design** (p. 9). They say checks were frozen before validation runs (p. 10), but the paper does not say whether the AIOps 2025 data was looked at when writing Grounder/Verifier prompts. Possible design leakage; not addressed.
- **DIAGGUARD prompts are not printed in full** (only one excerpt, p. 10). Hard to reproduce until release.
- **No comparison against other RCA methods on AIOps 2025**; only against its own baseline.
- **Data contamination not discussed.** RCABench and TrainTicket are public; models may know the call graph and typical faults.
- **Depth-bin sizes not reported** (Table II, p. 7); d*=5 numbers may rest on very few cases.
- **"3,500 trajectories" overstates the trajectory analysis.** RQ2–RQ3 use only SQL frameworks and mainly the two ThinkDepth.ai arms (1,000 trajectories) (p. 8).
- **How Claude Code runs on a Qwen backbone is not described** (Table II, p. 7). Matters for the "general agents win" claim.
- **No kernel, OS or host data.** The weakest categories (node 4.1%, I/O 2.1% baseline, p. 11) are exactly where service-level telemetry is blind. The paper treats this as a property of the benchmark, not a data limit.

## Open questions the paper leaves

- Does the failure taxonomy hold for other frameworks and models? Our agent runs (correct / wrong / no blueprint, several models) could test it.
- Do the failure modes cause failure or just co-occur? Coding correct runs too would answer this. We could do this on our runs.
- Would a fixed expert procedure (a blueprint/SOP) prevent OMIT modes better than generic checks? Our correct-blueprint vs no-blueprint arms answer exactly this.
- Can trajectory signals (more rounds, no_data rate, off-path drift) predict a wrong answer at run time without ground truth? We could test "rounds and empty-result rate as wrong-answer predictors" on our logs.
- Would kernel-level data close the node and disk-I/O gap (4.1% and 2.1%)? Our kernel-trace blueprints for disk, CPU and scheduling faults speak to this directly.
- Does DIAGGUARD beat a cost-matched generic verifier? Open.

## How we can use it

- **Related-work sentence (draft):** "Lu et al. (2026) show that outcome metrics hide weak diagnostic processes: across 3,500 RCA trajectories, even correctly localised runs recover at most about two thirds of propagation edges, and failures reduce to omitted, misread or ungrounded evidence. They counter these failures with generic grounding and verification prompts; we instead encode fault-specific expert procedures as blueprints whose decision rules are executable tools over kernel traces."
- **Method to borrow:**
  - Report rounds, tokens and $ split by correct vs incorrect runs (Table II layout, p. 7). Check if our wrong runs are also longer.
  - Evidence-utilisation labels (utilized / partial / ignored / no_data, p. 5-6) on our agent's tool calls: does the agent cite the blueprint tool's verdict line in its next step?
  - Code our failed runs with OMIT / MIS / GEN (Table III). In the wrong-blueprint arm we expect GEN1 anchor lock (agent sticks to the given blueprint). That is a clean, citable result.
  - Repeated runs with mean±sd and pass@k (p. 4, p. 11). We should report sd over repeats, which RQ1–RQ3 of this paper lacks.
  - Intent tagging of tool calls with an LLM judge plus a human-checked sample with κ (p. 5-6).
  - An "abnormal vs normal window" check (OMIT1 / Verifier excerpt, p. 10) is already the kind of rule our blueprints carry; we can cite it as independent support that baseline comparison is a frequent failure point.
- **Compare with our results:**
  - Their best general agent is 79–90% Acc@1 on service-level TrainTicket faults (p. 7). We have Train Ticket too. A reviewer will ask: does a blueprint add anything over Claude Code or a deep-research agent with a strong model? We should include a strong no-blueprint baseline with a top model.
  - Their held-out node and I/O faults are 2–23% (p. 11). Our kernel-trace blueprints for host-level problems can be framed against this.
  - Their DIAGGUARD costs about $0.16 per incident (p. 11); report our cost per run in the same units.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given in the brief (to verify which ids apply). Threats it raises against us: (1) backbone model may matter more than the blueprint, so we need at least two models per arm; (2) one run per config is "indicative" only, so we need repeats; (3) process quality, not only final verdict, should be reported, or a reviewer can say our correct answers may rest on weak evidence; (4) a held-out set matters, and we have one (frozen dev/test protocol), which is stronger than their single held-out benchmark; (5) answer-agnostic guards vs fault-specific blueprints: we must argue why fault-specific knowledge is worth the authoring cost of 74 blueprints, given generic guards already give +9 pp.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to agentic RCA evaluation: the trajectory metrics and failure taxonomy apply to our agent runs as is.
- Their expert knowledge is generic: failure-mode-derived prompts (Grounder, Verifier), not per-fault procedures. Ours is per-problem blueprints with their own tools. Their "expected evidence per fault type" (p. 5) is close to a blueprint's signal and decision rule, but they use it only to grade failures, not to guide the agent.
- Data is metrics, logs and distributed traces via SQL. No kernel traces. Their worst categories (node faults 4.1%, disk I/O 2.1% baseline, p. 11) and the Fig. 6 case (TiKV disk fault seen only as service latency, p. 10) are the "below the service tier" blind spot that kernel tracing (block I/O, scheduler, syscalls) is designed to see. This is a good motivating citation for our kernel modality.
- OMIT1 baseline gap (no normal-window comparison) and MIS2 salience bias (loudest noisy service chosen) are classic performance-analysis errors; kernel-level baselines per run help here.

## To verify

- No DOI is printed in the PDF. An arXiv DOI (10.48550/arXiv.2608.21310) likely exists but is not on the paper; check before citing.
- Whether a peer-reviewed version exists (venue not stated in the PDF).
- Whether the annotated paths, codebook and DIAGGUARD prompts have been released (promised on p. 2).
- Bar-chart values for Fig. 5a were read from the image and are approximate.
- Which PLAN.md reviewer ids this paper helps with (not provided in the brief).

## Terms

- Acc@1: share of incidents where the agent's single top answer is the true root cause.
- pass@k: share of incidents where at least one of k independent runs gives the right answer.
- Node F1 / Edge F1: overlap scores between the agent's claimed set of affected services (nodes) or service-to-service propagation links (edges) and the ground-truth graph.
- Fault propagation path: the route a fault takes from the faulty service through dependent services to the service where users see the symptom.
- Fault-impact surface: all services and links on the ground-truth propagation paths of one incident.
- Causal-chain depth (d*): number of hops from the root cause to the alarming service; used as a difficulty measure.
- SLO-alarming service: the service whose service-level objective (e.g., latency or error target) is violated and raises the alert.
- Trajectory: the full record of an agent run, as thought, action (tool call) and result per round.
- Effective round (rds): a round in which the agent makes at least one tool call.
- ktok: thousands of tokens (input plus output) used per case.
- Evidence utilisation: whether the agent's next step acts on what the previous query returned (utilized, partial, ignored, no_data).
- Navigation transition: label for how the agent's focus moves between rounds relative to the root cause (e.g., Dive, Reprobe, Stray).
- Intent n-gram: a run of n consecutive query intents, used to find repetitive loops.
- LLM-as-judge: using a fixed LLM to label or grade other models' outputs, checked against a human sample.
- Cohen's kappa (κ): agreement between two annotators corrected for agreement expected by chance.
- Open coding: building a category scheme by reading examples and letting categories emerge, then refining until stable.
- Deep-research agent: a general LLM agent that plans many search/tool steps and writes a synthesised answer.
- ReAct: an agent loop that alternates reasoning text and tool actions.
- Grounding (agent): making the agent look at what data actually exists before it reasons.
- Inference-time verification: having the model or a checker audit its own answer before committing, without retraining.
- Salience bias: trusting the loudest or most visible signal as the cause even when it is just a victim.
- Anchor lock: keeping an early hypothesis even after contradicting evidence appears.
- RCABench: public microservice RCA benchmark on TrainTicket with injected faults and root-cause labels.
- TiKV: the distributed storage layer under the TiDB database; in Fig. 6 its disk fault is the root cause.
