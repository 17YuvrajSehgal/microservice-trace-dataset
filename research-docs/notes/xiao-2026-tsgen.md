# TSGen: LLM-generated troubleshooting guides from past incidents

## Citation

- **APA:** Xiao, Y., Zhang, H., Genkin, D., Zhang, C., Wang, R., Bansal, C., Ranganathan, B., Rajmohan, S., & Ma, M. (2026). TSGen: Automated Troubleshooting Guide Generation. In *34th ACM International Conference on the Foundations of Software Engineering (FSE Companion '26)*, July 5–9, 2026, Montreal, QC, Canada (pp. 666–677). ACM. https://doi.org/10.1145/3803437.3805239
- **In-text:** (Xiao et al., 2026)
- **PDF:** `research-docs/papers/round1/Xiao_2026_TSGen.pdf`
- **Version:** Published (ACM, FSE Companion '26, CC-BY 4.0). Page numbers below are the proceedings page numbers printed on each page (666–677). PDF page = proceedings page minus 665 (e.g. p. 673 = PDF page 8).
- **Cite key:** xiao2026tsgen

```bibtex
@inproceedings{xiao2026tsgen,
  author    = {Xiao, Yi and Zhang, Hongyu and Genkin, Daniel and Zhang, Chaoyun and Wang, Rujia and Bansal, Chetan and Ranganathan, Bhala and Rajmohan, Saravan and Ma, Minghua},
  title     = {TSGen: Automated Troubleshooting Guide Generation},
  booktitle = {Companion Proceedings of the 34th ACM International Conference on the Foundations of Software Engineering (FSE Companion '26)},
  year      = {2026},
  pages     = {666--677},
  publisher = {ACM},
  address   = {Montreal, QC, Canada},
  doi       = {10.1145/3803437.3805239}
}
```

The ACM reference line on p. 666 prints the venue as "34th ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (FSE Companion '26)". The exact booktitle wording above is my normalisation; see "To verify".

## Why it matters for our paper (2–4 lines)

This is the strongest direct challenge to "why hand-write blueprints?". TSGen shows an LLM can write a structured troubleshooting guide (symptoms, root causes, mitigation, a decision DAG) from past incident tickets, and Microsoft engineers rated it above the human-written guides. It belongs in related work (knowledge encoding for incident response) and in the discussion (could blueprints be generated?). Our answer: TSGen needs thousands of text tickets with human discussion; for kernel-trace problems there are no such tickets, and a blueprint's core is an executable decision rule checked on labelled traces, which TSGen never tests.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + industrial empirical study + deployment report (FSE Companion, industry-style) |
| Data source | Microsoft incident-management system: incident tickets (metadata, summary, timestamped human discussion logs) |
| Scope (country, system, domain) | Microsoft cloud services; deployment on the team that hosts LLM inference endpoints |
| Period | Empirical study: "several months" (p. 668); evaluation: "the most recent year" (p. 672). Exact dates not given |
| Sample size (N, unit) | Study: ~80 services, ~50,000 monitors (p. 668). Evaluation: >20,000 incidents over ~30 monitors (p. 672). Deployment: 53 TSGs reviewed (p. 675) |
| Main method | Rule + LLM filtering of ticket logs (with TF-IDF/DBSCAN label cache), Ward clustering to pick k=12 medoid incidents, LLM distillation to a fixed template, one-shot LLM generation of TSG + DAG, iterative LLM update with a single-path validator |
| Evaluation (metric, baseline) | LLM-judged step coverage and order consistency vs test incidents; Sentence-BERT retrieval (Top-1, Hit@3, MRR); 1–5 OCE ratings; deployment acceptance rate. Baselines: rule-based template, GPT-4o summary, ReAct agent, existing human TSG |
| Main finding (one line, with number) | Coverage 0.548 vs 0.455 (ReAct) and 0.235 (human TSG); OCE mean rating ≈4.3 vs ≈3.3 human and ≈2 ReAct; 38/53 TSGs accepted in deployment (pp. 673–675) |

## Section-by-section notes

### Abstract
- TSGen builds TSGs from historical incident reports with LLMs in three stages: filter and classify, distill core incidents, organise into a DAG of root causes and resolutions (p. 666).
- Headline: 54.8% incident coverage, about 3× higher retrieval accuracy than baselines; engineers rate the generated TSGs "significantly higher than human-crafted ones" (p. 666). No significance test is reported later, so "significantly" is informal.

### 1. Introduction
- TSGs codify diagnostic steps, mitigation and best practice; they lower Time-to-Mitigate (TTM) (p. 666).
- Many LLM incident tools (triage, RCA, query generation, TSG execution such as Nissist and FLASH) assume a good TSG already exists. Often it does not (p. 666).
- Problems named: many monitors have no TSG; existing TSGs are sparse notes, miss implicit knowledge, and go stale (p. 667).
- Key claim: the knowledge to write TSGs is already in incident tickets, but it is noisy and scattered (p. 667). Microsoft's database spans more than five years (p. 667).
- Hallucination control is "grounded in evidence observed across multiple historical incidents" (p. 667). This is a design intent, not a measured property.
- Contributions: first automated structured-TSG generation from incidents; the pipeline; a "hybrid evaluation" (automatic + human); Microsoft deployment (p. 667).
- Future: add code search and team docs as sources (p. 667).

### 2. Background
- 2.1: standard incident flow (detect, ticket, OCE/SRE, diagnosis, mitigation). Engineers write findings and hypotheses in the ticket (pp. 667–668).
- 2.2: a TSG is a sequence of steps with diagnostic commands, expected outcomes and follow-up actions (p. 668). Figure 2 shows a real TSG (viewed as image): Description / Possible Root Cause / Prerequisites, then numbered steps with branch exits ("Stop if it is a false alert", "Pause the deployment rollout", "Transfer to the Partner Team"), then Past occurrences / Related issues / Resources.
- 2.3: code summarization and commit-message generation make short outputs, not multi-step procedures. AIOps knowledge mining (SoftNER, neural entity extraction, LLM RCA) yields isolated entities, not followable documents (p. 668).

### 3. Empirical Investigation
- Data: ~80 services, ~50,000 monitors, several months; kept machine-raised, higher-severity incidents, dropped auto-resolved and noise (pp. 668–669).
- Observation 1 (Table 1, p. 669): incidents without a TSG take longer to mitigate in 4 of 5 services (1.5× to 4.4×). Service B is 0.9×, so there the no-TSG incidents were faster. The authors do not discuss this. Between 28% and 67% of critical incidents have no TSG.
- This is correlation only. Monitors that have TSGs may be older, better understood, or have simpler failures. No control for incident type.
- Observation 2: about 40% of important incidents have no TSG, and they are concentrated in few monitors (p. 669). They rank monitors by ComplexityVolume = Complexity_Score × incidents without TSG, where Complexity_Score = 0.5 × (5 − ExpectedSev)/5 + 0.5 × NormalizedTTM (Eqs. 1–2, p. 669). Weights 0.5/0.5 are not justified.
- Table 2: top 5 monitors cover 82% of incidents without TSGs (p. 669). Odd given ~50,000 monitors; probably after their filtering, but the base is not stated.
- Observation 3 (Table 3): ticket logs mix useful types (symptoms, root cause, troubleshooting, mitigation) with noise (system updates, acks, long templated auto-enrichment) (p. 669). Based on manual inspection; no counts.

### 4. TSGen: Automated TSG Generation
- Scope unit is a monitor or an on-call team (p. 670). One TSG per monitor.
- 4.1.1 Collection: per incident take metadata, optional summary, and the timestamped discussion log (p. 670).
- 4.1.2 Filtering: (a) rules: severity above a threshold and at least one human-written log (p. 670). (b) LLM labels each log line as symptom, root cause, troubleshooting step, mitigation, enrichment, or irrelevant, and drops chit-chat (p. 670). Cost control (Algorithm 1): TF-IDF + DBSCAN (default parameters) clusters log lines; a local cache reuses a label within a cluster; a persistent cache stores labelled cluster centres across monitors (p. 670). So one LLM label can be copied to many lines. Label accuracy is never measured.
- 4.2.1 Sampling: TF-IDF of whole incident text, Ward hierarchical clustering, cut at k = 12, take each cluster's medoid (pp. 670–671). k = 12 is "empirically" chosen to fit context; no sensitivity study. Medoids favour typical incidents, so rare failure modes can be missed (the authors admit stale-incident risk on p. 675).
- 4.2.2 Distillation: LLM rewrites each sampled incident into a fixed template: Incident Title, Basic Information, Workflow (chronological actionable lines) (p. 671).
- 4.3.1 One-shot generation: LLM builds a decision tree and a TSG, each branch anchored to an incident symptom; then a DAG is extracted (nodes = actions or branch points; edges = sequential, conditional, escalation, mitigation) (p. 671).
- 4.3.2 Iterative updating (Algorithm 2, p. 671): new incident goes through the same filter/distill; an LLM decides if it is a new pattern; new-pattern incidents are grouped by proposed DAG change and the richest one is picked; then a batch update with a validator that allows only one path to be added or changed per cycle. This limits drift, but it also limits how fast a guide can absorb several new failure modes at once.
- Which LLM is used for TSGen itself is never stated clearly. Cost section uses GPT-4o pricing (p. 674); threats section says "e.g., GPT-4" (p. 675).

### 5. Experimental Design
- RQ1 effectiveness, RQ2 ablation, RQ3 OCE perception (p. 672).
- 5.1 Data: >20,000 incidents, ~30 monitors, most recent year. Per monitor, chronological 60/20/20 train/validation/test. All methods see train+validation (80%), test on the last 20% (p. 672). This is a proper temporal hold-out, good practice.
- Each monitor also has a human-written TSG used as a reference and a "pseudo-baseline" (p. 672).
- 5.2 Baselines (p. 672): GPT-4o direct summarisation; a ReAct agent that queries the incident DB and writes step by step, with domain prompts; rule-based clustering + keyword template. All get the same training data. No baseline gets the TSGen filtering or distillation, so the comparison mixes "pipeline" and "same LLM with less preprocessing".
- 5.3.1 Matching rate (p. 672): an LLM extracts steps T from the TSG and checks each effective discussion item of the test incident against T (full or partial match). Coverage = (full × 1 + partial × 0.5) / total_steps (Eq. 3). Order Consistency = agreement of relative order of matched pairs.
  - The formula divides by TSG steps, but the matching runs over discussion items. So it is unclear if this is "share of TSG steps used" (precision-like) or "share of incident steps covered" (recall-like). This matters: a long TSG is punished under one reading and helped under the other.
  - The judge is an LLM; model, prompt and agreement with humans are not reported.
- 5.3.2 RAG retrieval (pp. 672–673): one vector store with the guides from all methods, Sentence-BERT embeddings. Query = title + first discussion (early triage) or title + all discussions (post-incident). Metrics: Top-1 accuracy, Hit@3, MRR.
- 5.3.3 Human evaluation (p. 673): OCEs rate 1–5 on factual accuracy, completeness, coherence, clarity, aggregated to one score. Number of raters, number of guides, blinding and inter-rater agreement are not reported.
- 5.3.4 Deployment metric: Acceptance Rate = share of generated TSGs accepted and published after review (p. 673).

### 6. Experimental Results
- 6.1 RQ1 (Table 4, p. 673): TSGen best on every metric. Coverage 0.548 vs ReAct 0.455, GPT-4o 0.417, rule-based 0.354, human TSG 0.235. Retrieval Top-1 0.476 vs ≤0.178 for others ("approximately 3×", p. 673).
- The authors claim the structured format helps newcomers (p. 673). This is not measured.
- 6.2 RQ2 ablation (Table 5, p. 673):
  - w/o LLM filtering: coverage 0.278 (−49.3%). Filtering is the biggest single factor for coverage.
  - w/o distillation: 0.523 (−4.6%). Small effect.
  - w/o structured generation (free-form TSG): coverage 0.491 (−10.4%), retrieval 0.031 (−91.2%).
  - Caching: about 11.5× faster and 95% fewer tokens than batch-labelling every discussion (p. 673).
- 6.2.3 Iterative updating (Figure 4, p. 674): validation set split into 4 chronological chunks, versions V0–V4 tested on the same held-out test set. Coverage 42.3% (V0) → 47.8% → 47.6% → about 52% → 53.3% (V4), +26% relative (p. 674).
- 6.3 RQ3 (Figure 5, p. 674): TSGen mean ≈4.3, human TSG ≈3.3, ReAct lower; some OCEs said ReAct steps were "misleading or entirely fabricated" (p. 674).

### 7. Discussion
- 7.1 Cost (p. 674): 146.88 s per TSG, 78,115 input and 8,149 output tokens, $0.28 per TSG at GPT-4o prices; a backlog of 918 incidents per TSG on average. Pricing is list price, not the internal cost; LLM labelling of filter steps across 918 incidents is presumably inside these totals but this is not stated.
- 7.2 Business impact (p. 675): deployed to the team that hosts LLM inference endpoints. 38 of 53 TSGs accepted (71.7%). The team's quoted statement says "an observed 80% success rate" (p. 675); the two numbers do not match and "success" is not defined. Output quality "depends on the quality of human discussions and the underlying model" (p. 675).
- 7.3 TSG as Agent Skills (p. 675): Symptom and Root Cause sections become the skill description (semantic index); Mitigation queries/scripts/CLI become the executable payload; JSON/YAML; vision of self-healing. No implementation or evaluation.
- 7.4 Threats (p. 675): single provider (Microsoft); depends on the LLM, hallucination risk "largely" mitigated by DAG validation (not measured); automatic metrics are proxies and lean on LLM judges; text only, metrics and traces are future work; medoid sampling may pick outdated incidents.

### 8. Conclusion
- Restates results (p. 675). Future work: connect to TSG execution frameworks for end-to-end agent workflows; add logs, metrics and diagnostic images (p. 675).
- Generality claim: other organisations can adapt by changing filter rules and distillation prompts (p. 675). Untested.

### Acknowledgments and References
- Funded by NSFC grants 62572081 and 92582110 (p. 675). References pp. 676–677. Note [29] and [30] are the same paper listed twice. Useful related refs for us: AutoTSG [25], Nissist [3], FLASH [41], AIOpsLab [4], LLM RCA for cloud incidents [5], in-context RCA with GPT-4 [40].

## Tables and figures explained

- **Figure 1 (p. 668, viewed):** ticket from monitor or customer goes to SRE / AI agent who use a TSG (Descriptions, Symptoms, Root Causes) for Triage → RCA → Mitigation. Context only.
- **Figure 2 (p. 668, viewed):** a real Microsoft TSG. Mostly a linear checklist with side exits. Useful because it shows what a "human TSG" looks like: no thresholds, no data checks with a verdict, mainly routing and actions ("Load CFV and logs", "End calls with 5xx?").
- **Table 1 (p. 669, from text):** share of critical incidents with/without TSG and TTM ratio. Ratios 1.5×, 0.9×, 3.0×, 4.4×, 2.4×. Read as "incidents with no TSG took N times longer". Correlational; Service B goes the other way.
- **Table 2 (p. 669, from text):** top 5 monitors by ComplexityVolume hold 38%, 56%, 68%, 76%, 82% cumulative of no-TSG incidents. Means one guide for the top monitor would touch over a third of unguided incidents.
- **Table 3 (p. 669, from text):** examples of log content types. Qualitative.
- **Figure 3 (p. 671, viewed):** pipeline: Collection & Parsing → Rule + LLM filtering → Hierarchizing & Sampling → Distillation (shows a distilled incident with DeployRing, Region, numbered summary) → One-shot Generation / Iterative Updating → TSG used by SRE and AI agent.
- **Table 4 (p. 673, viewed):**
  - Coverage 0.548 means, on test incidents, about half the steps are matched (with partial matches at half weight). Human TSGs reach only 0.235, so the existing guides cover less than a quarter. ReAct is the closest automatic rival at 0.455, so the pipeline gain over a good agent is about 9 points.
  - Order consistency is 0.92–0.94 for every method. It does not separate methods, so it adds little.
  - Retrieval accuracy: the five Top-1 values in each column add up to 1.00 (0.178 + 0.173 + 0.162 + 0.012 + 0.476 = 1.001; second column 1.001). So all five methods' guides sit in one pool and Top-1 is a share of "wins": for 47.6% of test incidents, TSGen's guide was the nearest text. This is not "how often the right guide is found among many monitors". The "3× higher retrieval accuracy" is a relative win share against the other guides for the same monitor (my reading from the sums; the paper does not say this).
  - Human TSG at 0.012 Top-1 and 0.081 Hit@3 means it almost never ranks in the top 3 of 5. This says the human text is least similar to incident text, not that it is useless. TSGen's guides are built from distilled incident text, so they are naturally closest in embedding space. The metric rewards that design.
  - First-discussion vs all-discussions queries give nearly identical numbers (0.476 vs 0.482), so the query type hardly matters.
- **Table 5 (p. 673, viewed):** the TSGen row shows Retrieval Accuracy 0.354 and MRR 0.619, but Table 4 shows 0.476 and 0.708 for the same system and metric (†). Not explained. Likely the ablation pool contains different competitors (the ablation variants), which fits the "win share" reading, but the paper does not say. The "w/o Generation" retrieval drop to 0.031 is then a loss in the competition against near-identical variants, not an absolute collapse.
- **Figure 4 (p. 674, viewed):** bar chart of test coverage per version. V0 ≈42%, V1 ≈48%, V2 ≈47.6%, V3 ≈52%, V4 ≈53%. Gain of 11 points from four update rounds. Note V0 here (42.3%) is lower than the final 54.8% in Table 4, and V4 (53.3%) is also a bit lower than 54.8%. Unexplained; maybe a different monitor subset or run. Single run, no error bars.
- **Figure 5 (p. 674, viewed):** violin plot of 1–5 ratings. TSGen: range 3–5, median 4, mean ≈4.3. Human TSG: range 1–5, median 4, mean ≈3.3, wide. ReAct: range 1–4, median 2, mean ≈2.1. So TSGen never got a score below 3; human guides have the same median but a long low tail. The difference is in the worst cases, not the typical case. Counts per method are not shown.

## Key findings to cite (with page numbers)

- TSGen coverage 0.548 vs ReAct 0.455, GPT-4o 0.417, rule-based 0.354, human-written TSG 0.235 (p. 673, Table 4).
- Retrieval Top-1 0.476 vs 0.162–0.178 for automatic baselines and 0.012 for human TSGs (p. 673, Table 4).
- Removing LLM-based log filtering cuts coverage by 49.3% (0.548 → 0.278) (p. 673, Table 5).
- Label caching: ~11.5× faster, 95% fewer tokens (p. 673).
- Iterative updates raise test coverage from 42.3% (V0) to 53.3% (V4), +26% relative (p. 674).
- OCE ratings: TSGen mean ≈4.3, human TSG ≈3.3; ReAct guides contained fabricated steps (p. 674).
- $0.28 and 146.88 s per TSG; 78,115 input / 8,149 output tokens; 918 incidents per TSG on average (p. 674).
- 38 of 53 generated TSGs accepted after review in deployment (p. 675).
- Critical incidents without a TSG took up to 4.4× longer to mitigate (Service D) (p. 669, Table 1).
- Top 5 monitors hold 82% of incidents that lack a TSG (p. 669, Table 2).
- Evaluation: >20,000 incidents, ~30 monitors, chronological 60/20/20 split (p. 672).

## Quotable sentences

> "these approaches operate on a critical assumption: that a high-quality, up-to-date TSG already exists for the incident at hand. In practice, this assumption often does not hold" (p. 666)

> "existing TSGs are frequently unstructured documents that resemble sparse notes rather than formal procedures, omitting crucial implicit knowledge" (p. 667)

> "TSGs generated by ReAct exhibit more severe hallucination issues, as some OCEs noted that certain steps were misleading or entirely fabricated." (p. 674)

> "the output quality depends on the quality of human discussions and the underlying model" (p. 675)

> "Our automated metrics (step matching, retrieval accuracy) are proxies for guide quality. Despite their diversity, they heavily rely on LLM-based evaluations." (p. 675)

> "TSGen currently relies only on text; integrating multi-modal signals like metrics and traces remains future work." (p. 675)

## Methodology weaknesses and things glossed over

- **Guides are never executed.** No experiment shows that following a TSGen guide finds the right root cause or lowers TTM. All metrics are text overlap, text similarity, or opinion. The deployment gives acceptance, not outcome.
- **LLM-as-judge for coverage** with no reported model, prompt, or agreement with human labels. If the judge is the same model family as the generator, it may favour its own style.
- **Coverage formula is ambiguous** (Eq. 3 divides by TSG steps, matching is over discussion items, p. 672). Precision vs recall reading changes how longer guides score.
- **Retrieval metric is a competition among methods**, not an absolute measure (Top-1 values sum to 1.00 in Table 4). It rewards text closest to incident discussions, which is what TSGen's distillation produces. The human TSG's near-zero score is mostly a style effect.
- **Table 4 vs Table 5 mismatch** for TSGen (retrieval 0.476 vs 0.354; MRR 0.708 vs 0.619), and Figure 4 V4 (53.3%) vs Table 4 (54.8%). Not explained.
- **Human evaluation is thin:** no number of raters or guides, no blinding stated, no inter-rater agreement, no statistical test, yet the abstract says "significantly higher" (p. 666).
- **Acceptance 38/53 (71.7%) vs quoted "80% success rate"** (p. 675). Two different numbers, undefined "success".
- **Single run, no variance.** LLM outputs are random; no repeats or confidence intervals anywhere.
- **Generator LLM not named clearly** (GPT-4o pricing on p. 674, "e.g., GPT-4" on p. 675). Hard to reproduce. No code or data released (expected for Microsoft data, but prompts could be shared).
- **Baselines lack the preprocessing.** GPT-4o and ReAct get raw incidents; we cannot tell how much is the pipeline vs simply cleaner input. The ablation partly answers this (filtering is the big part).
- **Hyperparameters unjustified:** k = 12 clusters, DBSCAN default parameters, Complexity_Score 0.5/0.5 weights, severity threshold. No sensitivity analysis.
- **Human TSG is both ground truth reference and baseline** (p. 672), but it is admitted to be outdated. Coverage is measured against test incidents, which is fair, but the human TSG was not written from the same recent year of data. That gives the generated guides a recency advantage.
- **Empirical study is correlational** (Table 1) and Service B (0.9×) contradicts the claim without comment.
- **"Grounded in evidence across multiple incidents" and "validator mitigates hallucination"** are design claims; no hallucination rate is measured.
- **Text only.** Telemetry checks in a guide (queries, thresholds) are copied from what engineers typed; nothing confirms they are right.

## Open questions the paper leaves

- Does following a generated TSG improve diagnosis accuracy or TTM? Our work can answer a version of this: we run an agent with correct / wrong / no blueprint and measure RCA accuracy on labelled runs.
- How often do generated guides contain wrong steps (hallucination rate), measured objectively? Could be tested with labelled faults, as we do.
- What happens when there is no ticket history (new monitor, new failure class, or low-level kernel problems that engineers rarely discuss in text)? Our setting is exactly that; we could argue blueprints are needed where TSGen has no input.
- Can a generated guide carry a precise decision rule (threshold on a measured signal), or only steps and routing? Open; our blueprints' decision-rule tools are the counter-example to test.
- How sensitive is quality to the generator LLM? Not tested. We test model sensitivity in our cost/model runs.
- Would an LLM given our labelled runs (instead of tickets) generate blueprints as good as hand-written ones? A natural ablation for us: "generated blueprint" vs "hand-written blueprint".

## How we can use it

- **Related-work sentence (draft):** "Xiao et al. (2026) generate troubleshooting guides from historical incident tickets with an LLM pipeline and report that on-call engineers rate them above existing human guides; however, the guides are evaluated by text coverage, retrieval similarity and ratings, not by executing them, and the approach needs large volumes of human incident discussion. Our blueprints instead encode executable decision rules over kernel traces and are evaluated by the diagnosis accuracy they produce on labelled runs."
- **Method to borrow:**
  - Chronological train/validation/test split per problem family (p. 672) supports our frozen dev/test protocol; cite as precedent.
  - The ablation layout (remove filtering, distillation, structure) mirrors our "blueprint sections" ablation idea.
  - The "TSG as Agent Skill" mapping (symptom = description/index, mitigation = executable payload, p. 675) is close to our blueprint + tool + selector design. We can say we implement and evaluate what they propose as future work, with the selector playing the "semantic index" role.
  - Reporting cost per generated artifact ($0.28, 146.88 s) is a model for reporting our blueprint authoring cost and agent run cost.
- **Compare with our results:** their human TSGs score 0.235 coverage and 3.3/5. If a reviewer cites this to say "LLM-generated guides beat human ones", we can contrast with our wrong-blueprint and no-blueprint conditions, which measure effect on actual diagnosis. Also their ReAct agent fabricated steps (p. 674), a concrete example of why we ground every blueprint rule in measured evidence.
- **Weakness or reviewer comment of ours it helps fix:** The likely reviewer question "Why not generate the blueprints automatically from past incidents?" (no PLAN.md id given to me; to map). Answers: (1) no ticket corpus exists for kernel-trace problems; (2) TSGen's own authors say quality depends on the quality of human discussions (p. 675); (3) TSGen never checks that a guide's steps are correct on data; (4) TSGen is text-only and lists traces as future work (p. 675). It also raises a threat against us: a reviewer may ask us to compare hand-written blueprints with LLM-generated ones. Consider a small experiment: generate blueprints from our dev runs with an LLM and score them on test.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Encoding expert knowledge: TSGen is about the same artifact class as our blueprints (structured diagnosis procedures). Their TSG = symptoms, root causes, steps, decision DAG; ours = root cause, mechanism, signal, decision rule as an executable tool with a verdict, procedure, evidence and limits. The key difference is that ours carry a tested decision rule on trace data; theirs carry routing and actions mined from human chat.
- Data modality: TSGen uses only ticket text. No metrics, logs-as-data, app traces, or kernel traces (p. 675). No link to kernel tracing itself.
- Agentic RCA: they position TSGs as inputs for agents and as Agent Skills (p. 675), and they compare against a ReAct agent. This supports our framing that an agent works better with a procedure, and that procedures must be checked to avoid fabricated steps.
- Evaluation: they have temporal hold-out but no repeats, no executed outcome, LLM-judged coverage. Our protocol (held-out test set, ground-truth labels, correct/wrong/no blueprint) is stronger on the outcome side and we can say so.

## To verify

- Exact booktitle wording for FSE Companion '26 in ACM DL (p. 666 prints "34th ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (FSE Companion '26)"; the page header says "FSE Companion '26").
- Whether Table 4 retrieval Top-1 really is a share-of-wins among all five methods (my inference from the column sums of 1.001), and why Table 5's TSGen row differs from Table 4.
- Which LLM TSGen uses for generation and for the LLM judge.
- Whether "38 out of 53 accepted" and "80% success rate" (p. 675) refer to different sets.

## Terms

- Troubleshooting guide (TSG): a document that tells on-call engineers how to diagnose and fix a known kind of incident, step by step.
- On-call engineer (OCE) / Site reliability engineer (SRE): the person who responds to live incidents and restores service.
- Designated Responsible Individual (DRI): Microsoft's name for the engineer who owns an incident.
- Monitor: an automatic alert rule; at Microsoft each monitor usually has at most one TSG.
- Time-to-Mitigate (TTM): time from incident start until service impact is stopped.
- Incident ticket: the record of an incident, including metadata and the engineers' timestamped discussion.
- Distillation (in TSGen): rewriting an incident into a short fixed template that keeps only useful lines.
- Medoid: the member of a cluster with the smallest average distance to the others; a real example that represents the cluster.
- Ward hierarchical clustering: a clustering method that merges groups in a way that keeps within-group variance small, giving a tree you can cut into k groups.
- DBSCAN: a clustering method that groups points that sit close together and leaves scattered points as noise.
- TF-IDF: a way to turn text into word-weight vectors where rare, distinctive words count more.
- Directed acyclic graph (DAG): a graph of steps with arrows and no loops; here it encodes the order and branches of a guide.
- ReAct: an LLM agent pattern that alternates reasoning and tool actions.
- Sentence-BERT: a model that turns sentences into vectors so similar meanings are close together.
- Hit@3: share of queries where the correct item is in the top 3 results.
- Mean Reciprocal Rank (MRR): average of 1/rank of the correct item; 1.0 means always first.
- LLM-as-judge: using an LLM to score or compare outputs instead of a human.
- Agent Skill: a packaged capability (description plus script or function) that an AI agent can find and run.
