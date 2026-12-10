# Stalled, Biased, and Confused: reasoning failures of LLMs in cloud RCA (Riddell et al., 2026)

## Citation

- **APA:** Riddell, E., Riddell, J., Sun, G., Antkiewicz, M., & Czarnecki, K. (2026). Stalled, Biased, and Confused: Uncovering Reasoning Failures in LLMs for Cloud-Based Root Cause Analysis. In *2026 IEEE/ACM Third International Conference on AI Foundation Models and Software Engineering (FORGE '26)*, April 12–13, 2026, Rio de Janeiro, Brazil. ACM, New York, NY, USA, 19 pages. https://doi.org/10.1145/3793655.3793732
- **In-text:** (Riddell et al., 2026)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2026_Stalled-Biased-and-Confused-Uncovering-Reasoning-Failures-in-LLMs-for.pdf`
- **Version:** The PDF is the arXiv copy (arXiv:2601.22208v1 [cs.SE], 29 Jan 2026, p. 1 margin) of the FORGE '26 paper. It carries the ACM footer and DOI, so it looks like the camera-ready text, but page numbers may differ from the ACM Digital Library version. 19 pages incl. appendix.
- **Cite key:** riddell2026stalled

```bibtex
@inproceedings{riddell2026stalled,
  author    = {Riddell, Evelien and Riddell, James and Sun, Gengyi and Antkiewicz, Micha{\l} and Czarnecki, Krzysztof},
  title     = {Stalled, Biased, and Confused: Uncovering Reasoning Failures in LLMs for Cloud-Based Root Cause Analysis},
  booktitle = {2026 IEEE/ACM Third International Conference on AI Foundation Models and Software Engineering (FORGE '26)},
  year      = {2026},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3793655.3793732}
}
```

Page range in the proceedings is not printed (the paper only says "19 pages", p. 1). To verify.

## Why it matters for our paper (2–4 lines)

This is the closest published taxonomy of *how* an RCA agent's reasoning goes wrong (16 failure codes, p. 6), with a judge prompt we can reuse almost as is (pp. 17–19). It also says, from data, that RCA-specific failures come from "insufficient domain specification" and need "explicit domain guidance" (p. 8). That is the gap our blueprints fill. Use it in related work, in the failure analysis of our agent runs (correct / wrong / no blueprint), and in the discussion. It is also a reviewer weapon: "your agent's errors are just their RF codes".

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study (controlled evaluation) + failure taxonomy |
| Data source | Two public datasets: A = GAIA on MicroSS; B = OpenRCA "Market" on Online Boutique (p. 5, Table 2 p. 6) |
| Scope (country, system, domain) | Cloud microservices; multi-hop fault propagation; post-detection RCA only (p. 3) |
| Period | Not stated (datasets are older public sets). |
| Sample size (N, unit) | A: 152 faults, B: 148 faults (p. 6). 48,000 executed scenarios, 228 days of compute (p. 1, p. 6). 19,200 inference traces, of which 3,073 (16%) judged (p. 5) |
| Main method | Alerts from logs (Drain), traces (IForest), metrics (3-sigma) + hand-built typed knowledge graph; 6 open models; ReAct, Plan-and-Execute, single-pass "Straight-Shot" (pp. 3–4, 6) |
| Evaluation (metric, baseline) | Location/Type/Path/Hypothesis accuracy at k=1,3 and Avg@3; random-guess baseline; modality hold-out with Wilcoxon test; failure prevalence by GPT-5 judge; risk difference and relative risk of each failure vs correctness (pp. 5, 7, 9) |
| Main finding (one line, with number) | Best HA@3 is only 0.36 on A and 0.09 on B (p. 6); agentic workflows often do not beat single-pass; anchoring, stalling, arbitrary evidence choice and failure to update belief cut correctness by 15+ points (RD < -0.15, RR < 0.55) (p. 9) |

## Section-by-section notes

### Abstract

- Claim: prior LLM-RCA work hides whether failures come from reasoning or from pipeline design (p. 1).
- They "isolate" reasoning: simple agents, deterministic tools, alert-level input, explicit knowledge graph (KG).
- 6 LLMs, 2 agentic workflows + 1 non-agentic baseline, 2 datasets, 48,000 scenarios, 228 days (p. 1).
- Output: a taxonomy of 16 reasoning failures, labelled by an LLM judge (p. 1).

### 1. Introduction

- Two gaps (pp. 1–2): (1) multi-agent pipelines blur which component made the decision; (2) nobody measures reasoning quality systematically; papers report final accuracy or coarse human ratings.
- Four RQs (p. 2): RQ1 accuracy; RQ2 sensitivity to modality (logs, metrics, traces); RQ3 which reasoning failures appear; RQ4 do failures predict wrong answers.
- Contributions: framework, human-checked LLM judge, the large study, replication package at github.com/boerste/rca-llm-reasoning (p. 2, ref [27]). Longer version is the first author's Master's thesis (ref [26], p. 11).

### 2. Related Work & Problem Definition

- 2.1 (p. 2): LLM-RCA either uses historical incidents (fine-tuning, in-context learning) or tool/multi-agent frameworks. They argue the complex ones confound the LLM's own ability.
- 2.2 (p. 2): OpenRCA mixes anomaly detection, code generation and error handling into "RCA ability". Existing metrics use lexical/semantic similarity to a reference text, which hides partly wrong answers, and ignore the propagation path. mABC checks paths but is multi-agent.
- 2.3 (pp. 2–3): Task = given alerts from one fault, output a ranked list of k=3 hypotheses. Each has entity, fault type, propagation path in the KG, and justification. They assume anomaly detection is already done.
- Note: the task forces exactly three hypotheses and **always** assumes a fault exists. There is no "no fault" or "normal" answer.

### 3. Study Methodology

- 3.1.1 Alert extraction (p. 3):
  - Logs: Drain templates; keep ERROR-level and rare templates; collapse frequent templates to the first instance.
  - Traces: Isolation Forest on response time and status code per caller-callee pair. High latency = "PD" (performance degradation), bad code = "ERROR".
  - Metrics: 3-sigma rule; "up" if above mu+3sigma, "down" if below mu-3sigma.
- 3.1.2 Alert unification (p. 3): two formats, time-ordered vs grouped by entity. Used as a robustness factor.
- 3.1.3 KG (p. 4): hand-built from docs, manifests and config files. Typed nodes (service, instance, host, DB, cache) and typed edges (control-flow, data-flow, instance-of, hosted-on). Two text formats: bullet list vs JSON.
- 3.2.1 Workflows (p. 4): one LLM, no multi-agent.
  - ReAct: thought-action-observation loop.
  - Plan-and-Execute: plan up front, execute steps, replan.
  - Straight-Shot: everything in the prompt (incl. full KG), one answer, no tools.
- 3.2.2 Tools (p. 4, Table 6 p. 14): six deterministic tools over the KG only: check node exists, get node attributes and alerts, list instances of a type, edge attributes, r-hop neighbourhood, all simple paths. No code execution. No raw telemetry access. Every tool call must include a "reasoning" argument.
- 3.2.3 Prompts (pp. 4–5, full ReAct prompt Fig. 10 p. 16): same core task, schema, output format and alerts in all workflows.
- 3.3.1 Output quality (p. 5): LA (location), TA (type), HA (both), PA (path is a valid walk in the KG). Top-k accuracy A@k and Avg@K. Note: PA only checks that the path *exists* in the graph, not that it is the *true* propagation path.
- 3.3.2 Reasoning quality (p. 5):
  - Taxonomy built by open coding on 30 random outputs, then 7 rounds of 20 new samples, each annotated in parallel by the LLM judge and a human. Total 170 samples (p. 10).
  - Three buckets: Procedural (agent loop), RCA-specific (domain knowledge), General (logic and evidence).
  - Judge = GPT-5, different from all tested models, to avoid self-preference (p. 5).
  - Judged 3,073 of 19,200 traces (16%), about 100 per dataset-model-workflow cell.
  - Reliability: two authors on 30 judged traces, Cohen's kappa = 0.92 "(95% CI)" but the interval itself is not given (p. 5).
- 3.4 Setup (pp. 5–6): models Llama 3.2 (3B), Qwen 3 (4B, 32B), Llama 3.3 Instruct (70B), Command R+ (104B), distilled DeepSeek-R1 (70B, Straight-Shot only since no tool calling). Open models only, for privacy (p. 6). LangGraph, recursion limit 50. Ten A6000 48 GB + eight V100 32 GB GPUs.

### 4. Results

#### 4.1 RQ1: accuracy (pp. 6–7, Table 3)

- Obs. 1: No single best model. Qwen 3 (32B) best HA (HA@3 0.36 on A Straight-Shot, 0.09 on B ReAct). Llama 3.3 far better at paths. Qwen 3 4B close to 32B in simple workflows (1.2 ± 3.5 points lower, max 8.8) (p. 6).
- Obs. 2: Agentic workflows give little or negative gain in LA, TA, HA. Llama 3.2 LA@3: 0.31 single-pass, 0.23 ReAct, 0.05 Plan-and-Execute. Below-random results get more common as workflows get more complex (p. 6).
- Obs. 3: Agentic exploration helps PA for strong models: Llama 3.3 PA@3 on A 0.61 -> 0.73 (ReAct) -> 0.78 (P&E) (p. 6).
- Obs. 4: Small models crash: Plan-and-Execute execution failure rate 87.3% (Qwen 3 4B) and 77.3% (Llama 3.2). Qwen 3 4B used the KG tools in only 23.4% of ReAct samples vs about 94.5% for other models (p. 7).

#### 4.2 RQ2: modality hold-out (pp. 7–8, Fig. 3)

- Drop one modality at unification time; Wilcoxon signed-rank test on per-sample score (1, 0.67, 0.33, 0 for rank 1/2/3/missing) (p. 7).
- Obs. 5: Removing metrics hurts location most, delta LA typically -0.07 to -0.15 (Qwen 3 4B -0.155) (p. 7).
- Obs. 6: Removing logs hurts fault type most, delta TA down to -0.13 (p. 8).
- Obs. 7: Removing traces *helps*: PA up to +0.28, HA up to +0.06/+0.07 (p. 8). Their explanation: trace alerts are noisy and many, models fixate on call edges and ignore deployment edges.

#### 4.3 RQ3: failure prevalence (p. 8, Fig. 4 p. 9)

- Obs. 8: Procedural failures (RF-09 to RF-12) vary most between models and workflows. Small models (Llama 3.2, Qwen 3) have far more. RF-16 arithmetic rare.
- Obs. 9: RCA-specific failures (RF-02, 03, 06, 07) are similar across models and across ReAct vs P&E. Authors read this as "insufficient domain specification" and call for "explicit domain guidance" and triage heuristics (p. 8).
- Obs. 10: General per-hypothesis failures (RF-01, 04, 05, 08) are the most common overall. Hypotheses "should not be trusted at face value" (p. 8).
- Obs. 11: Cross-cutting failures (anchoring, contradiction, fallacies) higher for Llama 3.2 and Command R+; lower for Qwen "thinking" models (p. 8).

#### 4.4 RQ4: which failures predict wrong answers (pp. 9–10, Fig. 5)

- Measures: RD = P(correct | RF) - P(correct | no RF); RR = ratio (p. 9).
- Obs. 12: Worst predictors for location/type/hypothesis: RF-13 anchoring, RF-12 stalling, RF-07 arbitrary evidence, RF-09 failure to update. Each: RD < -0.15 and RR < 0.55, i.e. correct answers at least 45% less likely (p. 9). For path validity: RF-10, RF-11, RF-12 with RD < -0.29, RR < 0.32.
- Obs. 13: Agentic workflows have RDs closer to zero, but more failures per trace: ReAct 5.1, P&E 4.8, Straight-Shot 4.6 on average (p. 9). Authors suggest compounding explains why agents do not win.
- Obs. 14: RF-12 hurts more under P&E (delta RR about 0.38). RF-10 and RF-11 look *positive* under ReAct (RR > 1.49) but negative under P&E (RR < 0.22) because they co-occur with execution errors in 68.6% / 80.6% of P&E samples vs 7.4% / 0.5% of ReAct (pp. 9–10).
- RF-03 and RF-08 show positive RD. The authors explain it as an artefact: correctness counts if any of 3 hypotheses is right, and an RF in one hypothesis is counted for the whole sample. Models "reach" for weak 2nd/3rd hypotheses because the task forces three (p. 10).

### 5. Limitations and Threats to Validity (p. 10)

- Single-fault scenarios only; alerts are not gold-labelled and may be noisy.
- Internal: sensitivity to prompt phrasing and representation; taxonomy from 170 samples, may miss rare failures; judge bias, mitigated by a distinct model and a two-author check.
- External: two benchmarks, open models only, findings tied to these workflows and modalities.

### 6. Conclusion (p. 10)

- Agentic structure alone does not fix RCA. Interactive exploration is still needed at scale since full context cannot fit up front.
- Suggested fixes: early hypothesis diversification (tree-of-thought), self-consistency/critique, evidence sufficiency checks, explicit domain guidance for triage and causal reasoning. Compounding of failures is an open direction.

### Appendix A (pp. 13–19)

- A.1 (p. 13): formal KG G = (E, R, T_E, T_R); each entity type has a set of fault classes; path must end at an alerted element.
- A.2 (p. 13): Dataset A filtering: 16,205 injected faults -> 12,522 non-overlapping (gap >= 45 s) -> 4,343 without >30 min telemetry gaps -> balanced to 152 by **time-shifted duplicates of rare faults** plus downsampling majority classes (0.94% of the original). B used as balanced by OpenRCA.
- Table 4 (p. 13): A has 5 fault types, all at service-instance level: high memory 40, session timeout 40, file missing 36, process termination 20, permission misconfiguration 16.
- Table 5 (p. 13): B has 15 types: container CPU/memory/network/I/O/process faults and node disk/CPU/memory faults.
- A.3 (pp. 13–14): KG details; Table 8 (p. 16) entity types; Fig. 6 (p. 14) example KG for MicroSS.
- A.4 (p. 14): Table 6 tool list.
- A.5 (p. 14, Fig. 7 p. 15): taxonomy as a grid of category x scope.
- A.6.1 (p. 14, Fig. 8 p. 15): per-dataset accuracy radar plots.
- A.6.2 (p. 14, Table 7): time per scenario. ReAct +40% and P&E +354% on average vs single-pass. Example: Command R+ 4.6 min single-pass vs 27.3 min P&E (+499.5%); Llama 3.2 P&E +987%.
- A.6.3 (p. 14, Fig. 9 p. 16): input format. Alert grouping (time vs entity) rarely matters significantly. List-form KG beats JSON for paths for Llama 3.3, DeepSeek-R1, Command R+ (Command R+ delta PA > 0.15).
- A.7 (pp. 16–19): full ReAct prompt (Fig. 10) and full judge prompt (Fig. 11) with definitions, signals, annotation rules, 1–5 severity scales, a 5-step workflow and a JSON output schema.
- The judge prompt contains an **RF-00** code ("structured final response diverges from the unstructured final answer", p. 18–19) that is **not** in Table 1 and is never reported in results.
- The judge prompt **includes the ground-truth root cause** (p. 19), with the rule "do not mark RFs solely because the model disagrees with ground truth".

## Tables and figures explained

- **Table 1 (p. 6), taxonomy.** 16 codes. Scope = per-hypothesis (RF-01..08), full trace (RF-09..12), cross-cutting (RF-13..16). Category = General / RCA-specific / Procedural. Fig. 7 (p. 15, viewed) shows the same as a grid.
- **Table 3 (p. 7), accuracy.** Values are fractions of faults. Key reading: on A, random HA@3 is 0.06; best is 0.36, so about 6x random but still wrong 64% of the time with three tries. On B, random HA@3 is 0.004 and the best is 0.088 (Qwen 32B ReAct): better than random by a large factor, but useless in practice (91% miss). TA@3 random on A is 0.60 because there are only 5 types, so several TA@3 scores near 0.5–0.65 are no better than guessing. PA has no random baseline, and PA only means "a valid walk exists", so high PA (Llama 3.3 up to 0.78) does not mean the path is correct.
- **Fig. 3 (p. 8, viewed).** Bars = change in Avg@3 when one modality is removed; solid = p < 0.05. Metrics-removed bars (orange) are mostly negative for LA; logs-removed (blue) clearly negative for TA; traces-removed (green) positive for PA, up to about +0.29 for some Qwen 4B/32B settings. Effect sizes are small in absolute terms (0.05–0.15) on top of small base accuracies.
- **Fig. 4 (p. 9, viewed; values read by eye, approximate).** Proportion of judged traces flagged per RF. RF-08 evidential insufficiency is near 0.65–0.95 for most models; RF-05 spurious causality and RF-01 fabricated evidence are often 0.3–0.9. RF-11 excessive speculation spikes for Qwen 3 4B (about 0.9 ReAct, about 0.78 P&E). RF-12 stalling is high for Llama 3.2 (about 0.5 ReAct, about 0.8 P&E) and Qwen 4B ReAct (about 0.68). RF-13 anchoring is mostly below 0.35 except Command R+ ReAct (about 0.55). RF-16 near zero. Note Straight-Shot shows near-zero procedural RFs by construction (no loop).
- **Fig. 5 (p. 9, viewed).** Dots = RD with Wilson 95% CI, diamonds = RR (log). Colour = workflow. RF-13, RF-07, RF-12 sit furthest left for location and hypothesis; RF-11, RF-12, RF-10 furthest left (RD down to about -0.4) for path. RF-03 and RF-08 sit right of zero (artefact, see above). These are associations from about 100 judged traces per cell, not causal effects.
- **Table 7 (p. 14).** Cost in minutes per scenario. Agentic runs are slower with no accuracy gain in most cases.
- **Fig. 8 (p. 15, viewed).** Radar plots of LA/TA/PA/HA per setting. Confirms B is much harder (all shapes shrink, except PA for Llama 3.3).
- **Fig. 9 (p. 16, viewed).** Format sensitivity; mostly small, non-significant bars, except list-vs-JSON KG for paths.
- Figures 1, 2, 6 are method diagrams. I read their text but did not inspect them as images in detail; they carry no results.

## Key findings to cite (with page numbers)

- Best hypothesis accuracy (location + type) at top-3 is 0.36 on GAIA/MicroSS and 0.09 on OpenRCA Market (p. 6, Table 3 p. 7).
- Single-pass often equals or beats ReAct and Plan-and-Execute on location, type and hypothesis accuracy; small models drop below random as workflows get more agentic (p. 6).
- Plan-and-Execute failed to finish (recursion or replan errors) in 87.3% (Qwen 3 4B) and 77.3% (Llama 3.2) of samples (p. 7).
- Removing trace alerts raised path validity by up to +0.28 and HA by up to +0.06; removing metrics cut location accuracy by -0.07 to -0.15 (pp. 7–8).
- RCA-specific failures are about the same across models, which the authors attribute to "insufficient domain specification" (p. 8).
- Anchoring (RF-13), stalling (RF-12), arbitrary evidence selection (RF-07) and failure to update belief (RF-09) each go with at least a 15-point drop in correctness and at least 45% lower chance of a correct answer (p. 9).
- Agentic traces carry more failures on average: ReAct 5.1, Plan-and-Execute 4.8, Straight-Shot 4.6 (p. 9).
- ReAct costs +40% and Plan-and-Execute +354% inference time vs single-pass on average (p. 14).
- LLM judge (GPT-5) agreement with two authors: Cohen's kappa 0.92 on 30 traces (p. 5).

## Quotable sentences

> "When model capacity is insufficient, added structure does not guide reasoning; rather, it amplifies compounding missteps, producing systematic errors." (p. 6)

> "The comparatively narrow spread across models suggests that these failures stem from the inability to perform RCA-specific reasoning, indicating insufficient domain specification." (p. 8)

> "We suggest that improving RCA performance will likely require explicit domain guidance to properly interpret, process, and prioritize the input alert information, and reasoning patterns (e.g., triaging heuristics, common propagation mechanisms) that an LLM should follow." (p. 8)

> "The high prevalence suggests that hypotheses should not be trusted at face value; effective RCA systems must apply evidence sufficiency checks, temporal ordering validators, and KG-consistency filters before ranking or selecting hypotheses." (p. 8)

> "This tension suggests that progress will require improving specific reasoning capabilities rather than relying on agentic structure alone." (p. 10)

## Methodology weaknesses and things glossed over

- **No "no fault" answer.** Every scenario has a fault and the model must output 3 hypotheses (p. 2, p. 16). So the taxonomy cannot see false negatives such as "evidence found, then concluded normal". It also creates the RF-03/RF-08 positive-RD artefact they admit (p. 10).
- **Judge sees the ground truth** (p. 19). The prompt says not to flag only for disagreement, but knowing the answer can still bias which claims the judge checks hard. Not discussed in threats.
- **RF-00 hidden.** The judge prompt defines RF-00 (final structured output differs from the reasoning's answer) (pp. 18–19), but it is not in Table 1 and no prevalence is reported. This is exactly the "reasoning says X, verdict says Y" failure.
- **Reliability check is thin.** 30 traces, kappa 0.92 with "95% CI" written but no interval (p. 5). Per-code agreement is not reported; rare codes (RF-10, RF-16) may have almost no examples in 30 traces.
- **Taxonomy and judge prompt were tuned on the same pipeline** (170 samples, 7 rounds, p. 5, p. 10), then applied to 3,073 traces from the same pool. Not a held-out validation of the taxonomy.
- **RQ4 is correlational.** RD/RR mix model and workflow effects. Weak models both make more RFs and are wrong more, so RF "predicts" failure partly because it is a proxy for model strength. No stratified or regression analysis.
- **Runs, seeds, temperature not reported.** It is not stated whether each scenario is run once or many times, or at what temperature. The 48,000 vs 19,200 count is not fully explained (probably the modality hold-outs and format variants add runs, but this is my inference, not stated).
- **Dataset A augmentation.** Rare faults were duplicated with time shifts (p. 13). Duplicate scenarios inflate N and may make samples non-independent for the Wilcoxon tests.
- **Multiple testing.** Many Wilcoxon tests (Fig. 3, Fig. 9) with p < 0.05 each, no correction mentioned.
- **"Isolating reasoning" is partly circular.** The alert extractors (3-sigma, IForest, Drain sampling) shape what the model can find. Obs. 7 (traces distract) may say more about IForest alert volume than about LLMs and traces. The authors note alerts are noisy (p. 10) but still frame it as a model limit.
- **PA is weak.** A valid walk in the graph is not the true propagation path (p. 5). High PA is easy with a path tool.
- **Small, older open models only** (3B to 104B, p. 6). No frontier API model as RCA agent, while GPT-5 is the judge. Results may not hold for strong current models.
- **Hand-built KG** from docs (p. 4): cost and error of building it are not measured.

## Open questions the paper leaves

- Do these failure codes still dominate with strong frontier models? — Our agent runs with API and open models can give a partial answer.
- Does explicit domain guidance actually reduce RCA-specific failures (RF-02, 03, 06, 07)? They only suggest it (p. 8). — **Yes, our correct / wrong / no blueprint arms test exactly this.** This is a direct link.
- What failures appear when "no fault" or "normal" is a valid answer? — Our setup has abstain/normal verdicts, so we can add codes for false negatives.
- How do failures compound across steps (p. 10)? — We could check order of failures in our agent transcripts.
- Is the "traces distract" result about trace data or about the alert extractor? — Partly; we use raw kernel traces through tools, not alert lists, so we can contrast.
- Per-code judge reliability and judge bias from seeing ground truth. — We can run our judge with and without ground truth.

## How we can use it

- **Related-work sentence (draft):** Riddell et al. (2026) evaluate six open LLMs under ReAct, Plan-and-Execute and single-pass workflows on alert-level RCA and find that RCA-specific reasoning failures are stable across models, which they attribute to insufficient domain specification; they call for explicit domain guidance. Our blueprints are one concrete form of such guidance, and we measure its effect directly by giving the agent the correct, a wrong, or no blueprint.
- **Method to borrow:**
  - The taxonomy and the full judge prompt (Fig. 11, pp. 17–19): codes, signals, annotation rules, 1–5 severity, JSON schema. Reuse for labelling our agent transcripts.
  - RD/RR per failure code vs correctness (p. 9), with Wilson CIs.
  - Two-human reliability check of the judge (kappa).
  - Judge from a different model family than the agent.
- **Mapping to our "found the signature, then abstained to normal" failure** (the caller asked for this carefully):
  - No code in Table 1 fits exactly, because their task never allows "normal".
  - **RF-00** (judge prompt only, p. 18): final answer differs from what the reasoning concluded. Closest match when the transcript says "signature present" but the verdict is "normal". We should promote this to a real code.
  - **RF-09 failure to update belief** (p. 18): fits when the agent starts with a "probably normal" prior, a tool then shows the signature, and the final answer keeps "normal". Their definition is about claims contradicted by later tool output, so it applies in reverse direction too.
  - **RF-15 internal contradiction** (p. 18): fits when the agent writes both "the signature is clearly present" and "no problem found".
  - **RF-13 anchoring** (p. 18): fits if the agent fixes on "normal" or on one other cause early and never weighs the signature as an alternative.
  - **RF-08 evidential insufficiency, inverted**: their RF-08 is "claims too much from weak evidence". Our failure is the mirror: "demands more than the blueprint's decision rule requires and refuses to conclude". We need a new code, e.g. "over-strict evidence threshold / unwarranted abstention".
  - **RF-07 arbitrary evidence selection**: fits if the agent lets a second, noisier tool output override the blueprint's decision-rule verdict line.
  - Proposed new codes for our setting: (a) unwarranted abstention (signal found, rule satisfied, verdict normal); (b) verdict-line override (tool verdict says positive, agent overrules without new evidence); (c) baseline-confusion (agent treats the signature as normal background without comparing to a baseline run).
- **Compare with our results:**
  - Their best HA@3 (0.36 / 0.09) is a reference point for how hard RCA is for open models without guidance.
  - Their single-pass vs agentic finding matters for us: a reviewer may ask why we need an agent at all. Our tools-only sweep is the right counter: tools alone vs agent with blueprint.
  - Their cost numbers (Table 7) are a model for our cost section.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer may say "your agent's errors are generic LLM errors; blueprints just add prompt text". We should label our failed transcripts with this taxonomy and show which codes drop with the correct blueprint and which rise with a wrong blueprint (likely RF-13 anchoring, RF-09).
  - Reviewer may ask about judge reliability: copy their kappa protocol, and do better (per-code agreement, judge without ground truth).
  - Reviewer may raise forced-answer artefacts: our tasks allow "normal", so we must report false negatives separately; this paper cannot.
  - PLAN.md weakness ids: to verify (I did not read PLAN.md).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to agentic RCA: same task family (microservices, single fault, LLM agent with tools, ReAct-style loop) and a ready failure taxonomy and judge for agent transcripts.
- Expert knowledge: they encode none beyond a generic prompt and a hand-built KG. Their main recommendation (explicit domain guidance, triage heuristics, evidence sufficiency checks, p. 8, p. 10) is what our blueprints do, with a decision rule as a tool and a verdict line. Their RF-08 sufficiency checklist (temporal, frequency, mechanism, discriminability, provenance, granularity, p. 18) is close to our blueprint "signal + decision rule + limits" structure.
- Modalities: logs, metrics, traces (distributed tracing) as pre-extracted alerts only. No kernel traces, no raw data access. Their "traces distract" finding (p. 8) is about alert-level application traces; our kernel traces are read through purpose-built tools, which is a different answer to the same "too much trace data" problem.
- Our fault families overlap theirs at the container level (CPU, memory, I/O, network latency, packet loss, process kill; Table 5 p. 13), but our root causes are at kernel mechanism level (scheduling, futex, cgroup limits), below what their alert lists can show.
- Evaluation: they have no held-out test split for the taxonomy, no repeats reported, open models only. Our frozen dev/test protocol and repeats would be stronger on these points.

## To verify

- Proceedings page range (not printed in this PDF).
- Whether each scenario was run once or several times, and decoding temperature (not stated; may be in the replication repo or the thesis, ref [26]).
- How 48,000 scenarios relate to 19,200 traces (not explained in the paper).
- The 95% CI for kappa 0.92 (not given, p. 5).
- Fig. 4 values are read by eye from the image; exact numbers may be in the replication package.
- PLAN.md weakness ids for the "reviewer comment" line.

## Terms

- Root cause analysis (RCA): finding the original fault that caused a system failure.
- Multi-hop fault propagation: a fault in one component causes symptoms in other components several dependency steps away.
- Knowledge graph (KG): a graph of system parts (nodes) and their typed relations (edges), such as "hosted-on" or "control-flow".
- ReAct: an agent loop that alternates a thought, a tool call, and reading the tool result.
- Plan-and-Execute: an agent that first writes a plan, then runs the steps with tools, and revises the plan as needed.
- Straight-Shot: a single LLM call with all inputs and no tools; the non-agentic baseline here.
- Top-k accuracy (A@k): share of cases where the right answer is in the model's first k guesses.
- Avg@K: the mean of A@1 to A@K, which rewards ranking the right answer higher.
- Propagation path validity (PA): whether the path the model gives is a real walk in the knowledge graph (not whether it is the true path).
- Drain: a common log parser that turns raw log lines into templates plus variable parts.
- Isolation Forest (IForest): an unsupervised anomaly detector that flags points easy to separate with random splits.
- 3-sigma rule: flag a value as anomalous if it is more than three standard deviations from the mean.
- LLM-as-a-Judge: using a (usually stronger) LLM to grade or label another model's outputs.
- Open coding: a qualitative method where researchers read samples and invent labels for patterns they see.
- Cohen's kappa: an agreement score between two annotators that corrects for chance; 1 is perfect, 0 is chance.
- Wilcoxon signed-rank test: a non-parametric test for paired differences, here with vs without a modality.
- Risk difference (RD): P(correct when a failure is present) minus P(correct when it is absent).
- Relative risk (RR): the ratio of those two probabilities; below 1 means the failure goes with fewer correct answers.
- Anchoring bias: fixing on one early hypothesis and not exploring alternatives.
- Confused provenance: blaming the component that reported a symptom instead of the component that caused it.
- Role/simulation confusion: the model pretends to call a tool, invents its output, and treats it as real.
- Self-enhancement bias: an LLM judge preferring outputs written by itself or its own model family.
