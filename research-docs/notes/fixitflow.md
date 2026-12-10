# FixItFlow: LLM-generated troubleshooting guides from cloud incidents (short preprint, weak evaluation)

## Citation

- **APA:** Unnikrishnan, S., Walia, J. S., Goel, D., & Ghosh, S. (2026). *FixItFlow: Automated Troubleshooting Guide Generation from Cloud Incidents* (arXiv:2607.13035v1) [Preprint]. arXiv.
- **In-text:** (Unnikrishnan et al., 2026)
- **PDF:** `research-docs/papers/blueprint-references/misc/FixItFlow - Automated Troubleshooting Guide Generation from Cloud Incidents.pdf`
- **Version:** Preprint, arXiv v1, cs.CL. The arXiv stamp on p. 1 reads "arXiv:2607.13035v1 [cs.CL] 3 May 2026". The PDF uses an ACM-style layout but prints no venue, no DOI and no ACM reference line. If a published version appears, page numbers may differ. 7 pages, including references.
- **Cite key:** unnikrishnan2026fixitflow

```bibtex
@misc{unnikrishnan2026fixitflow,
  author        = {Unnikrishnan, Srihari and Walia, Jaskaran Singh and Goel, Drishti and Ghosh, Supriyo},
  title         = {FixItFlow: Automated Troubleshooting Guide Generation from Cloud Incidents},
  year          = {2026},
  eprint        = {2607.13035},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  note          = {Preprint, v1}
}
```

Affiliations as printed (p. 1): Unnikrishnan and Walia are at Microsoft Research, Goel at University of Illinois Urbana-Champaign, and Ghosh at "Inception".

## Why it matters for our paper (2–4 lines)

FixItFlow is a second Microsoft-linked system (after TSGen) that has an LLM write troubleshooting guides (TSGs) from past incident tickets. It belongs in related work on how expert knowledge is encoded, and in the discussion of the question "could blueprints be generated instead of hand-written?". Its own numbers argue for our approach. Engineers rated the factual accuracy of its guides only 2.92/5. None of 13 engineers would adopt a guide. The NPS is -100 (p. 6). So a guide built only by copying ticket text is not enough. Our blueprints have a tested, executable decision rule. FixItFlow's guides have none.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + short industrial user study (preprint) |
| Data source | Microsoft incident-management records: incident metadata, engineer discussion threads, mitigation summaries (p. 2–3) |
| Scope (country, system, domain) | Microsoft cloud services; Sev1/Sev2 incidents for the motivation study (p. 2) |
| Period | Not stated |
| Sample size (N, unit) | 26 engineers completed the survey (p. 5–6); 13 answered the adoption item (p. 6). Number of incidents, teams or generated TSGs: not stated |
| Main method | LLM pipeline: incremental ingestion, three-pass text cleaning, few-shot comment classification, per-incident summarisation, LLM-guided scenario clustering, TSG synthesis into Symptom / Diagnosis / Mitigation. "Anti-hallucination" means prompt rules that require commands to be copied word for word from engineer comments (pp. 2–5) |
| Evaluation (metric, baseline) | 6-item Likert survey (mean, Top-2 Box, 95% CI), Utility Index, NPS; two short interview quotes. No baseline is shown, although the text claims one (p. 6) |
| Main finding (one line, with number) | Clarity 3.46/5 with 61.5% positive, but completeness 2.62, satisfaction 2.58, adoption 0% (n=13), NPS -100 (p. 6). The claimed 2.3x faster mitigation has no data behind it in the paper (pp. 1, 6) |

## Section-by-section notes

### Abstract
- Problem: writing TSGs by hand is slow, so coverage is incomplete and documents go stale (p. 1).
- FixItFlow "extracts diagnostic patterns from engineer actions, synthesizes structured guides with verified commands, and enforces strict validation to prevent fabricated content" (p. 1).
- Headline numbers: 26 engineers; 61.5% positive ratings for clarity; "a 2.3x reduction in mitigation time for incidents with associated guides" (p. 1).
- The 2.3x figure is about incidents that have *any* linked TSG, not FixItFlow guides. The abstract places it next to the FixItFlow results, so a reader may think FixItFlow caused it. It did not, as far as the paper shows.

### 1. Introduction
- TSGs are step-by-step documents for diagnosing and resolving incidents (p. 1).
- Microsoft scale: "over 50,000 TSGs used by more than 60,000 practitioners every month" (p. 1, citing AutoTSG [15]).
- Internal study of TSG complaints: missing information 32.24%, broken links 13.32%, incorrect instructions 11.21%. Together these are "over half of all user complaints" (p. 1). The study's size and method are not given.
- Four contributions: (i) a pipeline that builds TSGs from raw incidents without existing documents; (ii) preprocessing to filter and normalise incident artefacts; (iii) schema constraints and validation for completeness and grounding; (iv) an evaluation with domain experts (p. 1).

### 2. Background
- Standard incident-management story: detection, triage, diagnosis, mitigation. Delayed detection, misrouting and cross-service dependencies make RCA hard (p. 1).
- Prior TSG automation: retrieval of existing guides by text similarity [11, DeepRmd-style], AutoTSG turning guides into executable workflows [15], mining tickets and post-incident reviews [14] (pp. 1–2).
- LLMs are used for RCA recommendation, outage summarisation and routing; RAG, chain-of-thought and fine-tuning are common (p. 2).
- Claims a "schema and validation layer that enforces grounding, link integrity, cross-section consistency, and anti-hallucination before generation" (p. 2). Link integrity and cross-section consistency are never described again in the method.
- TSGen (Xiao et al., 2026), the closest prior work, is not cited.

### 3. Motivation
- Says it runs "an empirical study to examine the impact of TSGs on Time to Mitigate (TTM)" and that Microsoft data "can offer statistical support" (p. 2).
- 3.1: TTM = time from detection to resolution. Only Sev1 and Sev2 incidents are used, because they go straight to on-call engineers. Lower-severity and auto-mitigated incidents are excluded (p. 2).
- 3.2: TSG coverage. Teams starting out build guides from scratch; keeping them up to date is costly. "Many incidents do have associated TSGs, there is still room to broaden their reach" (p. 2).
- **No numbers, tables or figures appear in this section.** The 2.3x TTM claim (abstract, conclusion) must come from this study, but the sample size, time window, comparison method and test are not reported. It is a correlation between "has a linked TSG" and TTM. It does not control for incident type, team, or how familiar the incident is. Recurring, well-known incidents are both more likely to have a TSG and quicker to fix.

### 4. FixItFlow: Methodology
- Four-stage pipeline: extraction, preprocessing, semantic analysis, guide synthesis. Algorithm 1 lists 10 steps: delta query, three-pass clean, batch, per-batch summary with anti-hallucination protocol, aggregate within the token limit, synthesise a three-tier TSG, validate against sources (p. 2).
- 4.1.1 Incremental ingestion: a checkpoint timestamp; only new incidents are processed. An incident must be resolved and have **at least six engineer comments** (p. 2).
- 4.1.2 Collection can be filtered by team owner and by alert/monitor source. Each incident contributes metadata (severity, time, recurrence), diagnosis threads, and the mitigation summary if present (pp. 2–3).
- 4.2.1 Cleaning: (1) strip HTML but keep code blocks and commands; (2) drop bot messages and comments shorter than 25 characters; (3) remove duplicate incidents and merge related threads. This cuts data volume by "35 to 40 percent" (p. 3). The claim that it keeps "all engineer-written technical content" is not measured. A 25-character cutoff will drop short but useful comments such as a bare command.
- 4.3.1 The LLM plays an "expert Site Reliability Engineer". It has 13 content categories, filters that keep only human contributions, and grounding rules (p. 3).
- 4.3.2 Grounding: every command, query or step "must be an exact character-level match to content present in engineer comments". No paraphrasing and no completing partial commands (p. 3). The paper never says whether this is checked by code (for example a string search) or only requested in the prompt. Section 5 shows it only as prompt text.
- 4.4 Token budget: **100,000 tokens** (about 75,000 words). When over budget, shorter comments go first so that more distinct incidents fit (p. 3). This choice favours short comments. Long, detailed diagnosis comments are the ones most likely to be cut.
- 4.5 Output: a fixed three-part TSG. Symptom (signals, detection, impact), Diagnosis (ordered steps with exact tools and commands), Mitigation (resolution, verification, prevention) (p. 3).

### 5. Prompt-Driven LLM Architecture
- 5.1.1 Summarisation prompt: persona "Senior Site Reliability Engineer", goals "BE COMPREHENSIVE / BE ACCURATE / BE ACTIONABLE" (p. 3).
- 5.1.2 Called "the central innovation of this work": a "zero-hallucination verification protocol" inside the prompt (p. 4). The rules: the exact text must be found in past comments; copy "CHARACTER-BY-CHARACTER"; if no command is shown, describe the action without one, e.g. "Engineer restarted service (command not provided)" (p. 4).
- The paper says this "transforms the LLM from a probabilistic text generator into a precision-controlled retrieval system" (p. 4). This is a strong claim. Prompt instructions do not guarantee compliance, and no hallucination rate is measured.
- 5.2.1 Output spec: Symptom 2–3 paragraphs, Diagnosis 3–4 paragraphs, Mitigation 2–3 paragraphs (p. 4). The guide is prose paragraphs, not branching steps.
- 5.2.2 Thirteen extraction categories: investigation steps, literal commands, diagnostic reasoning, tool usage, error analysis, service dependencies, timeline, escalation, configuration reviews, workarounds/fixes, validation steps, root-cause analysis, prevention (p. 4).
- 5.3 Every prompt has five parts: role, task, context bounds, output format, validation rules (pp. 4–5). Code-block tags: kusto, shell, text, json (p. 5). So the data is Kusto/KQL queries and shell commands from tickets. These are logs and metrics queries, not traces.
- Validation checklist (p. 5): items such as "Every command copy-pasted from source?", "NO INVENTED COMMANDS", "KUSTO QUERY ACCURACY: All queries copied CHARACTER-BY-CHARACTER?". This is a checklist the LLM is asked to follow. It is not an external checker.
- 5.4.1 Four stages: (1) comment classification by few-shot prompting; (2) parallel per-incident summarisation; (3) scenario aggregation, where an LLM judges similarity and clusters incidents; (4) TSG synthesis (p. 5). How clusters are formed, how many there are, or how a cluster maps to one TSG is not specified.
- 5.4.2 Engineering details: semaphore rate limiting, dynamic batching, exponential backoff with jitter (p. 5).
- 5.4.3 Quality layers: context preservation by truncation, hallucination prevention, checklist output validation (p. 5).
- The LLM model is never named for FixItFlow itself. GPT-4o is mentioned only as the "basic" comparison in Section 6 (p. 6).

### 6. Evaluation
- Two parts: a survey form sent to "multiple on-call engineers", of whom 26 completed it, and interviews (pp. 5–6).
- Not reported: how many TSGs were generated, how many each engineer rated, which teams or services, whether the engineers were the owners of the incidents, the Likert scale anchors, or how the CI was computed.
- Text after Table 2: "FixItFlow consistently produces higher-quality TSGs compared to using basic GPT-4o without any special instructions or processing" (p. 6). **No GPT-4o numbers exist anywhere in the paper.** Tables 1 and 2 report only FixItFlow. This claim is unsupported as printed.
- 6.1 Interviews: two engineer boxes. Engineer 1 found it useful but had adoption concerns and asked to align headings with team templates; status "Accepted". Engineer 2 preferred "v0.2 TSG", citing missing mitigation steps; status "In pipeline" (p. 6). "v0.2" is never explained (an earlier FixItFlow version? the existing human TSG?).
- 6.2 Summary: clarity 3.46/5 with 61.5% "easy to read"; logic and factual accuracy each 42.3% positive, which the authors read as "most guides follow a coherent diagnostic sequence and contain technically accurate content" (p. 6). 42.3% is less than half, so "most" is wrong by their own numbers.

### 7. Conclusion
- Restates the pipeline. "In our evaluation on production incidents, TSG-linked cases showed approximately 2.3 times faster mitigation" (p. 6). Says FixItFlow "improves coverage and reduces authoring effort" (pp. 6–7). Neither coverage nor authoring effort is measured.
- Future work: better alignment with team templates and incident-management tools (p. 7).
- No limitations or threats-to-validity section.

### References
- 18 references (p. 7). Most are Microsoft incident-management papers (Ahmed et al. ICSE 2023, RCACopilot EuroSys 2024, AutoTSG FSE 2022, DeepRmd-style TSG recommendation FSE 2020, Xpert ICSE 2024). TSGen is absent.

## Tables and figures explained

The paper has no figures. Algorithm 1 (p. 2) is the only diagram-like element. The prompt boxes on pp. 3–5 are text and are covered above. I viewed p. 6 (both tables) as an image. I also viewed p. 2 to confirm Section 3 has no chart.

**Table 1: per-item satisfaction (p. 6).** The scale is 1–5 for the first five items. The text says "3.46/5" (p. 6). Top-2 Box means the share of 4s and 5s. The 95% CI is on that share.

| Item | N | Mean | Top-2 Box | 95% CI |
| --- | --- | --- | --- | --- |
| Clarity | 26 | 3.46 | 61.5% | 42.5–77.6 |
| Logical flow | 26 | 3.08 | 42.3% | 25.5–61.1 |
| Factual accuracy | 26 | 2.92 | 42.3% | 25.5–61.1 |
| Completeness | 26 | 2.62 | 23.1% | 11.0–42.1 |
| Overall satisfaction | 26 | 2.58 | 19.2% | 8.5–37.9 |
| Would adopt (with minor edits) | 13 | 0.23 | 0.0% | 0.0–22.8 |

What it means:
- Only clarity is clearly above the scale midpoint of 3. Factual accuracy (2.92), completeness (2.62) and satisfaction (2.58) are all **below the midpoint**. Engineers found the guides easy to read but not complete and not trusted.
- With n=26, the CIs are wide. The clarity interval (42.5–77.6) overlaps the logic and accuracy intervals, so the paper cannot claim clarity is clearly better than the rest.
- Factual accuracy at 42.3% positive means about 15 of 26 engineers did *not* rate the guides as accurate. Yet the guides were supposed to be "strictly grounded". So the copy-only rule does not make a guide correct. Copied commands can be right while the problem, root cause or ordering is wrong.
- The adoption item has a mean of 0.23 and 0% Top-2 Box. A mean of 0.23 cannot come from a 1–5 scale, so this item likely uses a different scale (perhaps 0/1 yes/no). The paper does not say. Only 13 of 26 answered it. Either way, **no respondent chose to adopt a generated TSG**. The upper CI bound is 22.8%.

**Table 2: key metrics (n=26) (p. 6).**
- Utility Index: mean 2.74, median 2.8, Top-2 Box 23.1%. It is not defined. It is probably an average of the Likert items.
- **NPS = -100.0**, NPS n = 26. Net Promoter Score is % promoters minus % detractors. -100 is the lowest possible value: **every one of the 26 respondents was a detractor** and none was a promoter. Table 1 has no "would you recommend" item, so it is unclear what question the NPS came from.
- The authors write that "From the results in Table 2, we can draw several important conclusions. FixItFlow consistently produces higher-quality TSGs compared to using basic GPT-4o" (p. 6). Table 2 contains nothing about GPT-4o. On the reported numbers, the honest reading of Table 2 is that the generated TSGs were not accepted.

**The 2.3x mitigation time claim (pp. 1, 6).** It has no table, figure, sample size, or test. It compares TTM of incidents with versus without an associated TSG (Section 3, p. 2). It is not a measure of FixItFlow's guides.

## Key findings to cite (with page numbers)

- Microsoft: over 50,000 TSGs, more than 60,000 practitioners per month (p. 1, citing [15]).
- Top TSG complaints: missing information 32.24%, broken links 13.32%, incorrect instructions 11.21% (p. 1).
- Eligible incidents need at least six engineer comments; comments under 25 characters are dropped; cleaning removes 35–40% of volume (pp. 2–3).
- Token budget 100,000; shorter comments are prioritised (p. 3).
- Commands must be an exact character-level match to engineer comments (p. 3).
- Clarity 3.46/5 (61.5% Top-2), factual accuracy 2.92 (42.3%), completeness 2.62 (23.1%), satisfaction 2.58 (19.2%), adoption 0% (n=13), NPS -100 (p. 6).
- Incidents with linked TSGs: about 2.3x faster mitigation; no data shown (pp. 1, 6).

## Quotable sentences

> "Every command, query, or procedural step included in the generated Troubleshooting Guide (TSG) must be an exact character-level match to content present in engineer comments." (p. 3)

> "In essence, this transforms the LLM from a probabilistic text generator into a precision-controlled retrieval system." (p. 4)

> "ACCEPTABLE: "Engineer restarted service (command not provided)" [CORRECT]" (p. 4)

> "Teams in the early stages of TSG adoption often start from scratch, spending considerable time mining historical incidents and organizing their collective tribal knowledge into structured guides." (p. 2)

> "In our evaluation on production incidents, TSG-linked cases showed approximately 2.3 times faster mitigation." (p. 6)

## Methodology weaknesses and things glossed over

- **The 2.3x claim is not backed by any data in the paper.** No N, period, test or controls (pp. 1–2, 6). It is a correlation with confounds: recurring, well-understood incidents are both more likely to have a TSG and faster to fix. It does not involve FixItFlow guides at all, yet the abstract places it beside FixItFlow's results.
- **The GPT-4o comparison is claimed but not shown** (p. 6). No baseline numbers exist. There is also no comparison against human-written TSGs, unlike TSGen.
- **Results spin.** The abstract reports the best item (clarity 61.5%) and leaves out 0% adoption and NPS -100 (pp. 1, 6). Section 6.2 calls 42.3% "most" (p. 6).
- **"Zero-hallucination" is only a prompt instruction.** No programmatic string-match check is described, and no hallucination rate is measured (pp. 3–5). Algorithm 1 step 9 "Verify all technical content against sources" (p. 2) is never shown as code.
- **Grounding is not the same as correctness.** Copying a command that an engineer typed during a wrong hypothesis puts a dead-end step into the guide. Nothing filters for commands that actually led to the fix. The low accuracy score (2.92) fits this.
- **Survey design not reported.** How many TSGs, which services, whether raters owned the incidents, scale anchors, CI method, the scale for the adoption item, and the source of NPS are all missing (pp. 5–6). Half the respondents skipped the adoption question (n=13).
- **Scenario clustering is a black box.** "LLM-guided similarity assessments" (p. 5) with no algorithm, no number of clusters, and no check of cluster quality.
- **Truncation bias.** Shorter comments are kept first under the 100k budget (p. 3), so long diagnostic comments are the first to go.
- **No limitations section, no model name, no cost, no runtime, no code or data release.** Nothing can be reproduced.
- Background promises "link integrity" and "cross-section consistency" checks (p. 2) that never appear in the method.
- The arXiv ID 2607 suggests a July 2026 posting, but the stamp says "3 May 2026" (p. 1). See "To verify".

## Open questions the paper leaves

- Do FixItFlow guides reduce TTM when engineers actually use them? Not tested. Our work cannot answer this directly. Our agent-with-blueprint versus agent-without-blueprint runs are a controlled version of the same question for an LLM consumer.
- How often does the LLM break the copy-only rule? Not measured. We could answer this for our own pipeline if we ever generated blueprint drafts, by string-matching the tool calls they cite.
- Can a guide built only from ticket text carry a decision rule (a threshold, a test) and not just a list of commands? FixItFlow's prose format suggests no. Our blueprints' verdict-line tools are exactly this. We can show the rules are executable and scored on labelled runs.
- What happens for problems where no tickets with six or more human comments exist, e.g. new kernel-level failure types? FixItFlow cannot generate anything. Our controlled-program problems are this case.
- Why did engineers rate accuracy low even though commands were copied? Was it wrong root causes, wrong order, or stale commands? Not analysed.

## How we can use it

- **Related-work sentence (draft):** "Recent systems generate troubleshooting guides automatically from past incident tickets (Xiao et al., 2026; Unnikrishnan et al., 2026). FixItFlow restricts every command in a generated guide to text copied from engineer comments. Even so, engineers rated factual accuracy at 2.92 out of 5, and none of 13 respondents would adopt a generated guide (Unnikrishnan et al., 2026). Our blueprints differ in that each one carries an executable decision rule that is checked against labelled kernel traces."
- **Method to borrow:** (1) The rule "if the source shows no command, describe the action and write 'command not provided'" (p. 4) is a cheap guard for any LLM step that drafts or edits a blueprint. (2) The Symptom / Diagnosis / Mitigation split maps onto our signal / procedure / mechanism sections, which helps when we explain blueprints to TSG-familiar reviewers. (3) Reporting Top-2 Box with 95% CI is a reasonable format if we run a small practitioner rating of blueprints.
- **Compare with our results:** FixItFlow evaluates only with a 26-person opinion survey. It has no ground truth, no held-out set, no repeats and no task accuracy. Our evaluation scores the agent's diagnosis against labelled root causes on a frozen held-out test set, with correct / wrong / no-blueprint conditions. This contrast is a strength we can state plainly.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why hand-write 74 blueprints when TSGen/FixItFlow generate guides automatically?". FixItFlow is evidence for our answer. Generated guides from tickets were not adopted (0%, NPS -100, p. 6), they depend on rich human ticket discussion that does not exist for kernel-trace problems, and they contain no testable decision rule. TSGen reports much better ratings, so we should cite both and not overstate. (No PLAN.md IDs checked; to map later.)

### Comparison: FixItFlow vs TSGen vs our blueprints

| Aspect | FixItFlow (this paper) | TSGen (Xiao et al., 2026, see `xiao-2026-tsgen.md`) | Our blueprints |
| --- | --- | --- | --- |
| Source of knowledge | Engineer ticket comments, ≥6 per incident (p. 2) | Incident tickets, filtered and clustered; medoid incidents | Expert-written, then proven on our labelled traces |
| Structure | Symptom / Diagnosis / Mitigation prose paragraphs (pp. 3–4) | TSG text plus a DAG of root causes and resolutions | Root cause, mechanism, signal, decision rule with verdict line, procedure, evidence, limits |
| Executable part | Copied commands only (KQL, shell) | Diagnostic steps; no tested rule | Trace-analysis tools that output a verdict |
| Hallucination control | Prompt rule: copy commands character by character | Evidence across many incidents; a validator | Tools compute evidence from the trace; the agent reads the output |
| Data modality | Ticket text, Kusto/log queries | Ticket text | LTTng kernel traces (plus app data) |
| Evaluation | 26-engineer Likert survey; no baseline numbers | LLM-judged coverage vs test incidents; OCE ratings vs human TSGs; deployment acceptance 38/53 | Labelled runs, held-out test set, with/without/wrong blueprint, cost |
| Headline | Adoption 0% (n=13), NPS -100 (p. 6) | Coverage 0.548; rated above human TSGs | (ours) |

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Partial link. FixItFlow encodes incident knowledge for cloud RCA, which is the same goal as our blueprints. It works only on ticket text and the Kusto/shell commands that engineers typed. It uses no traces, kernel or otherwise.
- Its data requirement, resolved incidents with at least six human comments (p. 2), shows why ticket-mined guides cannot cover kernel-level performance problems. Those problems rarely have rich ticket histories with trace commands in them.
- It is not agentic. The output is a document for humans. No agent consumes the guide, and no RCA accuracy is measured.

## To verify

- Venue: none printed. The PDF uses an ACM layout but has no conference name or DOI. Check whether it was accepted somewhere (search the title).
- arXiv ID "2607.13035v1" with date "3 May 2026" (p. 1) look inconsistent (2607 = July 2026). Confirm the ID and date on arxiv.org before citing.
- Author affiliation "Inception" for Supriyo Ghosh (p. 1), as printed; the full organisation name is unknown.
- Which LLM FixItFlow uses (not stated).
- The scale of the adoption item and the question behind NPS (p. 6).

## Terms

- Troubleshooting Guide (TSG): a written step-by-step document that tells on-call engineers how to diagnose and fix a known type of incident.
- Time to Mitigate (TTM): the time from when an incident is detected until it is resolved or its impact is stopped.
- Sev1 / Sev2: the two highest incident severity levels, which page on-call engineers right away.
- On-call engineer (OCE): the engineer responsible for responding to incidents during a given shift.
- Site Reliability Engineer (SRE): an engineer who keeps production services reliable, often handling incidents.
- Kusto / KQL: Microsoft's query language for searching large log and telemetry stores.
- Grounding: requiring every fact an LLM outputs to come from a given source text, so it cannot invent content.
- Hallucination: when an LLM produces fluent text that is false or not supported by its input.
- Likert scale: a survey answer scale such as 1 (strongly disagree) to 5 (strongly agree).
- Top-2 Box: the percentage of survey answers in the two highest scale points (for example 4 or 5 of 5).
- Net Promoter Score (NPS): percentage of promoters minus percentage of detractors; ranges from -100 (everyone a detractor) to +100.
- Exponential backoff with jitter: retrying a failed request after waits that grow each time, with some randomness added so many clients do not retry at the same moment.
- Delta query: a query that fetches only records added or changed since the last run.
