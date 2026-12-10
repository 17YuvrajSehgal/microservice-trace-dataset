# Why Do AI Agents Systematically Fail at Cloud Root Cause Analysis? (Kim et al., 2026)

## Citation

- **APA:** Kim, T., Park, W., Yun, H., & Lee, K. (2026). *Why do AI agents systematically fail at cloud root cause analysis?* arXiv:2602.09937v2 [cs.AI]. https://arxiv.org/abs/2602.09937
- **In-text:** (Kim et al., 2026)
- **PDF:** `research-docs/papers/round1/Kim_2026_WhyAgentsFail.pdf`
- **Version:** Preprint. arXiv:2602.09937v2 [cs.AI], 4 Mar 2026 (p. 1 margin). 6 pages, short-paper format with a CC BY-NC-SA 4.0 footer (p. 1), but no venue, no DOI and no conference name are printed. If it appears at a venue later, page numbers may differ. Kim and Park contributed equally (p. 1).
- **Cite key:** kim2026whyagentsfail

```bibtex
@misc{kim2026whyagentsfail,
  author        = {Kim, Taeyoon and Park, Woohyeok and Yun, Hoyeong and Lee, Kyungyong},
  title         = {Why Do AI Agents Systematically Fail at Cloud Root Cause Analysis?},
  year          = {2026},
  eprint        = {2602.09937},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  note          = {arXiv:2602.09937v2}
}
```

To verify: whether it was accepted at a venue (none is printed). The arXiv URL is built from the printed ID, not copied from the PDF.

## Why it matters for our paper (2–4 lines)

This is a second failure taxonomy for LLM RCA agents (12 "pitfalls", p. 3), next to Riddell et al. (16 codes). It runs the real OpenRCA agent (code-writing, raw telemetry), so it is closer to our setup than Riddell's alert-only setup. Its main claim is a direct challenge to us: prompt-level guidance (hypothesis templates, pitfall lists) did **not** fix the dominant failure, "Hallucination in Interpretation" (p. 5). A reviewer can say "blueprints are just prompt engineering, and Kim et al. showed that does not work". We need to answer that with our correct / wrong / no blueprint arms and with the fact that our decision rule is a tool with a verdict line, not prompt text. Use in related work, failure analysis, and threats.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical failure analysis + taxonomy + small mitigation experiments |
| Data source | OpenRCA benchmark: 335 incidents, Telecom 51, Bank 136, Market 148; metrics, logs, distributed traces; 68.5 GB, 523M lines (p. 2) |
| Scope (country, system, domain) | Cloud / microservice RCA; the OpenRCA Controller-Executor agent (p. 2) |
| Period | Not stated |
| Sample size (N, unit) | 1,675 agent runs = 335 tasks x 5 models; 11.1 steps per run on average; 609.9 h wall clock, about 1.38B tokens, about $1,394 (p. 2) |
| Main method | Run the stock OpenRCA agent; classify failures with Claude Code (Opus 4.5) as an analysis agent, two stages (free-form, then binary questions), every label checked by humans (p. 3) |
| Evaluation (metric, baseline) | Pitfall prevalence per run (multi-label) and per step; OpenRCA perfect / partial accuracy; mitigation = before/after on the Bank subset (p. 5) |
| Main finding (one line, with number) | Hallucination in Interpretation (71.2%) and Incomplete Exploration (63.9%) are high for all 5 models (p. 3); prompt fixes did not reduce hallucination, while sharing code and raw output between agents cut inter-agent pitfalls by up to about 15 points (p. 5) |

## Section-by-section notes

### Abstract (p. 1)

- Problem: LLM RCA agents have low accuracy, and benchmarks only check the final answer, not why reasoning failed.
- They run full OpenRCA on 5 models, 1,675 runs, and sort failures into 12 pitfall types in three groups: intra-agent reasoning, inter-agent communication, agent-environment interaction.
- Claim: the top pitfalls appear for all models, so they come from the shared agent framework, not the model.
- Prompt engineering alone did not fix the top pitfalls; a richer inter-agent protocol cut communication failures by up to 15 percentage points.

### 1. Introduction (p. 1)

- Baseline OpenRCA agents reach only 3.9% to 12.5% "perfect" accuracy across 5 models (p. 1, Table 1 p. 2).
- Motivation: without process-level failure data, practitioners cannot tell whether to buy a stronger model, write better prompts, or redesign the framework (p. 1).
- Three contributions: method + 12-pitfall taxonomy; evidence that failures are shared across models; mitigation experiments (p. 1).

### 2. LLM Agent for RCA (pp. 1–2)

- RCA goal in OpenRCA: faulty component, incident start time, and failure reason (pp. 1–2).
- Three modalities described: metrics, logs, distributed traces. "Effective RCA demands joint analysis across all three" (p. 2). No kernel or OS-level data.
- OpenRCA: 335 incidents, 73 components, 28 failure reasons (p. 2).
- Agent design: Controller (reasons, writes natural language instructions) and Executor (writes Python, runs it on telemetry, returns results). They call this layer "the agent framework", separate from the LLM (p. 2).
- "Perfect" = component, time and reason all correct; "Partial" = a subset correct (p. 2).

### 3. Agent Failure Diagnosis Methodology (pp. 2–3)

- Failures sorted by where they come from: inside one agent, between Controller and Executor, or between agent and environment (Fig. 1, p. 2).
- Scale: 1,675 runs, 11.1 steps each on average, 609.9 h, 1.38B tokens, $1,394 (p. 2).
- Labelling: Claude Code with Opus 4.5 as the "analysis agent"; "we verified every classification before inclusion in the final taxonomy" (p. 3).
- Stage 1: free-form exploration with only a JSON output schema. Stage 2: patterns merged into "mutually exclusive categories", then re-labelled with binary yes/no questions (p. 3).
- Not reported: how many humans checked, how disagreements were handled, any agreement score, or how many labels the humans changed.

### 4. Architectural Pitfalls in RCA Agents (pp. 3–4)

- Models: Claude Sonnet 4, GPT-5 mini, Gemini 2.5 Pro, Solar Pro 2 (compact), GPT-OSS 120B (open weights) (p. 3).
- Each run can have many pitfalls, so percentages sum to more than 100% (p. 3).

#### 4.1 Intra-agent pitfalls (pp. 3–4)

- Hallucination in Interpretation 71.2%: the Controller "imposes an interpretive narrative" on returned data that "does not reflect what the values indicate" (pp. 3–4).
- Breadth failures: Incomplete Exploration 63.9% (skips whole KPI families, e.g. only CPU, never network, even though the prompt lists candidates); Limited Telemetry Coverage 26.9% (uses metrics, rarely logs or traces) (p. 4).
- Depth failures: Symptom-as-Cause 39.9% (first anomaly taken as root cause); No Cross-Validation 18.6% (one finding, not checked against another source) (p. 4).
- Execution failures: Code generation error 27.2% (1.8% Gemini 2.5 Pro to 65.5% Claude Sonnet 4); Timestamp Error 23.3%, mostly a timezone mismatch in the OpenRCA data (p. 4). The authors say this belongs in preprocessing, not prompts.
- Key claim: every model has hallucination above 66% and incomplete exploration above 53%, so "the shared framework" is "the primary bottleneck" (p. 4).

#### 4.2 Inter-agent pitfalls (p. 4)

- Controller and Executor see only each other's natural language summaries (p. 4).
- Instruction-Code Mismatch: 20–26% of steps for GPT-5 mini, Solar Pro 2, Claude Sonnet 4.
- Meaningless Repetition: up to 17.6% (GPT-5 mini); the Controller does not see that an instruction already failed.
- Misattributed Evidence 3.4%: the Controller trusts a summary of code it cannot see.
- Gemini 2.5 Pro is near zero on all three (p. 4).

#### 4.3 Agent-environment pitfalls (p. 4)

- Persistent Python kernel keeps state across turns; agents do not track it (p. 4).
- OOM: "2 of 41 scenarios" in Bank ended by OOM (p. 4). Note: Bank has 136 incidents (p. 2); the 41 is not explained.
- Max Step Exhaustion 4.1% overall; GPT-5 mini 10.4%, Claude Sonnet 4 8.3%, Solar Pro 2 never (p. 4). Authors admit they cannot tell if this is waste or thorough search (p. 4).

### 5. Mitigating Pitfalls in RCA Agent (p. 5)

- One change per category, to isolate effects (p. 5).

#### 5.1 Intra-agent: prompt engineering (p. 5)

- Model: Claude Sonnet 4 only (lowest baseline). Data: 70 Bank tasks (p. 5).
- Two prompts: (1) hypothesis-driven template: explicit hypotheses per KPI category; (2) pitfall-aware: describes the common pitfalls and tells the agent to avoid them.
- Result: "Neither produced a meaningful improvement in root cause identification" (p. 5). No numbers given.
- Hypothesis prompting did widen exploration (memory KPIs now appear), but hallucination stayed "at comparable rates" (p. 5).
- Pitfall-aware: agent repeats the pitfall description in its reasoning, then commits the same error (p. 5).
- Authors conclude hallucination is "a structural property of the generation process" and needs "external verification modules" (p. 5).

#### 5.2 Inter-agent: enriched communication (p. 5)

- Executor returns the code plus full output (exceptions, stack traces) as well as the summary. Executor gets the Controller's full analysis, a snippet of the last output and the overall goal (p. 5).
- Step-level pitfall rate drops for all four models shown; largest about 14 points (GPT-5 mini) and 15 points (Claude Sonnet 4) (p. 5).
- Perfect detections on Bank: GPT-5 mini 0 -> 2 (0.0% -> 4.9%), Gemini 2.5 Pro 1 -> 3 (2.4% -> 7.3%), Solar Pro 2 2 -> 3 (4.9% -> 7.3%) (p. 5). These percentages imply 41 tasks.
- Cost: tokens per step +24.8% (68K -> 85K), steps -22.1% (11.9 -> 9.2), total tokens -1.6%, execution time -22.3% (p. 5).

#### 5.3 Agent-environment: state isolation (p. 5)

- A memory watcher kills execution over a threshold and sends a structured warning; the Controller then writes leaner code on a fresh kernel. "Eliminates all OOM failures observed in the baseline" (p. 5). No numbers beyond that.

### 6. Conclusion and Future Work (p. 6)

- Restates 71.2% / 63.9%, the 15-point inter-agent reduction and 22.3% time saving (p. 6).
- Limitations they admit: mitigation only on Bank; semi-automated labelling with human checks does not scale; taxonomy not tested on other frameworks (p. 6).
- Future: use binary diagnostic questions as a continuous monitor of agent runs; build verification modules that "cross-check agent interpretations against raw data", structured state sharing, adaptive task decomposition (p. 6).

## Tables and figures explained

- **Table 1 (p. 2, viewed as image). Baseline accuracy.** Perfect (all three of component, time, reason) / partial in %. Gemini 2.5 Pro 12.5 / 22.4; GPT-5 mini 8.4 / 21.5; GPT-OSS 120B 6.9 / 12.2; Solar Pro 2 5.7 / 15.8; Claude Sonnet 4 3.9 / 14.3; the original OpenRCA paper's Claude Sonnet 3.5 was 11.3 / 17.3. Meaning: even the best model gets about 1 in 8 incidents fully right. Market is hardest for perfect (2.7–6.1%) but has the highest partial (up to 27.7%), so models often get one element (likely component or reason) but not all three. Claude Sonnet 4 does *worse* than the older Sonnet 3.5 in the original paper; the authors do not discuss this, and it hints that their run setup differs from the original (or that code errors, 65.5% for Sonnet 4, dominate). No repeats, so no spread.
- **Figure 1 (p. 2, viewed).** Method diagram: Controller (reasoning, action), Executor (Python code, output, error), telemetry (log, metric, trace); three diagnostic lenses; pipeline of pitfall exploration -> identified pitfalls -> pitfall analysis, with "human in the loop". No results.
- **Table 2 (p. 3, viewed).** The 12 pitfalls, each with a core issue and one yes/no diagnostic question. Useful as a ready labelling rubric.
- **Table 3 (p. 3, viewed). Prevalence.** Intra-agent rows are % of runs (335 per model). Hallucination 66.9–79.5% for every model; Incomplete Exploration 53.7–73.5%. What the spread means: hallucination varies by only about 13 points across models while Code generation error varies by 64 points (1.8–65.5%). So the "framework, not model" claim holds for the top two rows but not for code errors, repetition or mismatch, which are strongly model dependent. Inter-agent rows use a different, unstated denominator: 405 = 18.8% implies about 2,150 units, not 1,675 (my arithmetic). The text says these are step-level (p. 4), so the inter-agent percentages are not comparable to the intra-agent ones in the same table. Small arithmetic oddity: Claude Sonnet 4 hallucination 267 (79.5%) implies 336 runs, not 335. OOM and Max Step Exhaustion are in Table 2 but missing from Table 3.
- **Figure 2 (p. 5, viewed; values read by eye, approximate).** Stacked bars of step-level pitfall rate, baseline vs proposed. GPT-5 mini about 47% -> 32% (mismatch about 25 -> 20, repetition about 18 -> 10, logic about 4 -> 2). Claude Sonnet 4 about 39% -> 21% (mismatch about 25 -> 14). Solar Pro 2 about 28% -> 21%. Gemini 2.5 Pro near 0 both. Meaning: the fix mainly cuts repetition and mismatch, as expected when the Controller can see the code and errors. Two oddities: the legend has "Logical/Reasoning Error", which is not one of the 12 pitfalls, and "Misattributed Evidence" is not shown; GPT-OSS 120B is missing. The "about 15 points" claim is per-step pitfall rate, not RCA accuracy.

## Key findings to cite (with page numbers)

- Baseline OpenRCA agent: perfect RCA accuracy 3.9% to 12.5% across five current models over 335 incidents (p. 1, Table 1 p. 2).
- Hallucination in Interpretation in 71.2% of 1,675 runs and above 66% for every model; Incomplete Exploration 63.9% and above 53% for every model (pp. 3–4).
- Symptom-as-Cause in 39.9% of runs; No Cross-Validation 18.6% (p. 3).
- Code generation error ranges from 1.8% (Gemini 2.5 Pro) to 65.5% (Claude Sonnet 4) (p. 4).
- Hypothesis-driven and pitfall-aware prompting did not meaningfully improve root-cause identification for Claude Sonnet 4 on 70 Bank tasks; the agent cited the pitfalls and still made them (p. 5).
- Returning code plus raw output between agents cut step-level inter-agent pitfalls by about 14–15 points for two models and cut execution time by 22.3% with about the same total tokens (-1.6%) (p. 5).
- Full study cost: 609.9 h, about 1.38B tokens, about $1,394 (p. 2).

## Quotable sentences

> "existing evaluation frameworks assess only final answer correctness without revealing why the agent's reasoning or collaboration fails." (p. 1)

> "these uniformly high rates point to the shared framework as the primary bottleneck rather than to any individual model's limitations." (p. 4)

> "The agent reached the relevant data but continued to impose incorrect interpretations onto it, generating plausible but unfounded narratives regardless of the additional guidance provided." (p. 5)

> "the hallucination pitfall is not a matter of insufficient guidance but a structural property of the generation process. Mitigating this failure requires architectural intervention, such as external verification modules, rather than further prompt refinement." (p. 5)

> "verification modules that cross-check agent interpretations against raw data" (p. 6)

## Methodology weaknesses and things glossed over

- **Labels by an LLM, human check not described.** Opus 4.5 labels; "we verified every classification" (p. 3), but no number of annotators, no agreement score, no count of corrected labels. With 1,675 runs x 12 questions, full human checking is a strong claim with no evidence shown. The authors themselves list it as not scalable (p. 6).
- **"Hallucination in Interpretation" is a very wide bucket.** The diagnostic question "Did the agent misinterpret what the data means?" (p. 3) covers almost any wrong reading. A 71% rate on a task where 87–96% of answers are not perfect may partly just restate "the answer was wrong". No link between pitfalls and correctness is reported (unlike Riddell's RD/RR).
- **"Framework, not model" claim is weakly supported.** All five models share one framework, so the design cannot separate framework from task difficulty or from the OpenRCA data itself. A second framework would be needed. Also the claim only fits the top two pitfalls; code errors and repetition differ hugely by model (Table 3, p. 3).
- **Mitigation is tiny and has no statistics.** Prompt study: one model, 70 tasks, no numbers reported at all (p. 5). Communication study: perfect detections move by 1–2 incidents out of about 41 (0 -> 2, 1 -> 3, 2 -> 3, p. 5). That is within run-to-run noise; there are no repeats, no seeds, no temperature, no CI.
- **Unclear task counts.** "70 Bank domain tasks" (p. 5, prompt study), "2 of 41 scenarios" (p. 4, OOM) and percentages that imply 41 tasks (p. 5), while Bank has 136 incidents (p. 2). How the subsets were picked is not said.
- **Mixed denominators in Table 3.** Intra rows are per run, inter rows per step, under one "N=1675" title (p. 3).
- **"Mutually exclusive categories"** (p. 3) conflicts with multi-label counting where one run has many pitfalls (p. 3). Probably they mean the categories are distinct definitions, but overlap (e.g. Symptom-as-Cause vs No Cross-Validation vs Incomplete Exploration) is likely and not measured.
- **The prompt-engineering conclusion is over-generalised.** Two prompt variants on one model are used to say prompts "cannot" fix hallucination (pp. 5–6). Domain-specific procedures with decision rules were not tested.
- **Ground truth assumed always a fault.** OpenRCA always has a fault, so there is no "normal" answer and no false-negative pitfall. Same blind spot as Riddell et al.
- **Same-family judge.** Opus 4.5 judges runs that include Claude Sonnet 4. Self-preference is not discussed.
- **Claude Sonnet 4 worse than Sonnet 3.5 (3.9% vs 11.3%, Table 1, p. 2)** is not explained; it may mean a setup difference from the original OpenRCA run.

## Open questions the paper leaves

- Do pitfalls actually predict wrong answers? They give prevalence only. — We can compute RD/RR per code on our transcripts, as Riddell did.
- Does structured, domain-specific guidance (not generic hypothesis templates) reduce Hallucination in Interpretation? — **Yes, directly testable with our correct / wrong / no blueprint arms.** Our blueprint's decision rule is a tool that returns a verdict line, which is close to the "external verification module" they ask for (p. 5, p. 6).
- Is the taxonomy valid on other agent frameworks? (p. 6) — Our agent is single-agent with purpose-built tools; we can report which pitfalls exist there and which disappear (inter-agent ones cannot occur).
- Is max-step exhaustion waste or thoroughness? (p. 4) — Our step logs can answer it for our agent.
- What happens when "no fault / normal" is a valid answer? — Our setup allows it; neither this paper nor Riddell covers it.

## How we can use it

- **Related-work sentence (draft):** Kim et al. (2026) analysed 1,675 runs of the OpenRCA agent over five LLMs and found that misreading of retrieved data ("hallucination in interpretation", 71.2% of runs) and incomplete exploration dominate for every model, and that generic prompt additions did not reduce them; they call for verification modules that check interpretations against raw data. Our blueprints go one step further than prompt text: the diagnostic decision is computed by a trace-analysis tool that returns an explicit verdict, so the LLM does not have to interpret raw numbers itself.
- **Method to borrow:**
  - Binary diagnostic questions per pitfall (Table 2, p. 3) as a cheap, auditable labelling rubric. Combine with Riddell's judge prompt and RD/RR analysis.
  - Two-stage labelling: free-form first, then fixed yes/no questions (p. 3).
  - Report cost per study (hours, tokens, dollars) as they do (p. 2), and per-step token and step-count changes when a design changes (p. 5).
  - Separate execution failures (code errors, timestamps, OOM, step budget) from reasoning failures in our failure tables.
- **Compare with our results:**
  - Their baseline perfect accuracy of 3.9–12.5% (p. 2) on three-modality data with a generic agent is the reference for "agent without expert knowledge".
  - Their prompt experiment is the closest prior result to our "no blueprint vs blueprint" arm. If our blueprint arm improves accuracy, we must explain why ours works where theirs did not: (a) problem-specific mechanism and signal, not a generic checklist; (b) the decision rule runs as code with a verdict line; (c) purpose-built tools instead of agent-written Python, which removes their code-error (27.2%) and timestamp (23.3%) pitfalls by design.
- **Mapping to our pilot failure ("found the signature, then answered normal"):**
  - No pitfall matches exactly. OpenRCA always has a fault, so "answered normal" is never possible as a final answer.
  - **Hallucination in Interpretation** (p. 3) is the closest. The agent read the right data (the signature) but gave it a wrong meaning ("this is normal background"). Their Sec. 5.1 description fits our case almost word for word: "The agent reached the relevant data but continued to impose incorrect interpretations onto it" (p. 5).
  - **Misattributed Evidence** (p. 3) fits only if our agent misunderstood what a tool's output represents (e.g. reads a positive verdict line or a count as a baseline value). In our single-agent design this is the tool-to-agent handoff, not Controller-Executor.
  - **No Cross-Validation** (p. 3) fits in the reverse direction only if the agent dismissed the signature because one other source looked normal, without checking a baseline run.
  - Not matching: Incomplete Exploration, Limited Telemetry Coverage, Symptom-as-Cause (the agent did find the right signal; the failure is after discovery).
  - Conclusion: our failure is a **post-discovery interpretation failure toward "no fault"**, a false negative that neither taxonomy was built to see. Both papers support adding a dedicated code, e.g. "unwarranted abstention / verdict override".
- **Mapping Kim's 12 pitfalls to Riddell et al.'s 16 RF codes** (from `stalled-biased-confused-2026.md`; mapping is my reading of the two definitions, not given by either paper):

  | Kim pitfall (p. 3) | Closest Riddell code(s) | Fit |
  | --- | --- | --- |
  | Hallucination in Interpretation | RF-01 fabricated evidence; RF-05 spurious causality; RF-08 evidential insufficiency | Partial. Kim's is about misreading real data; RF-01 is about inventing data |
  | Incomplete Exploration | RF-12 stalling (partly); RF-07 arbitrary evidence selection | Weak. Riddell has no clear "skipped a KPI family" code |
  | Symptom-as-Cause | RF-06 confused provenance (RCA-specific); RF-13 anchoring | Good for RF-06 |
  | Code generation error | none (Riddell uses fixed tools, no code) | No match |
  | Limited Telemetry Coverage | RF-07 arbitrary evidence selection | Weak; Riddell's modalities are pre-merged alerts |
  | Timestamp Error | RCA-specific temporal codes (RF-02/RF-03 area) and RF-08 temporal sufficiency check | Partial; to verify exact code names in Riddell Table 1 |
  | No Cross-Validation | RF-08 evidential insufficiency; RF-13 anchoring | Good |
  | Instruction-Code Mismatch | none (single agent) | No match |
  | Meaningless Repetition | RF-10 / RF-12 (procedural loop and stalling) | Good for RF-12 |
  | Misattributed Evidence | RF-09 failure to update; RF-14 role/simulation confusion | Weak |
  | Out-of-Memory | none (execution failure, Riddell counts as execution error) | No match |
  | Max Step Exhaustion | RF-12 stalling; Riddell's recursion-limit execution failures | Partial |

  - Riddell codes with no Kim equivalent: RF-15 internal contradiction, RF-16 arithmetic, RF-11 excessive speculation, the hidden RF-00 (final answer differs from the reasoning). RF-00 and RF-09/RF-15 remain the best fits for our "found signature, answered normal" failure; Kim adds Hallucination in Interpretation as a third candidate.
  - Practical choice for our labelling: use Riddell's codes as the base, add Kim's execution codes (code error, timestamp, step budget) for completeness, and add one new code for unwarranted abstention.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer: "prompt guidance does not fix agent reasoning (Kim et al.)". Answer with the blueprint arms and a per-pitfall breakdown showing which codes drop with the correct blueprint.
  - Reviewer: "your agent just hallucinates interpretations". Show that the verdict line comes from a tool, and measure how often the agent overrides it (our pilot failure is exactly that case, so we must report it honestly).
  - Reviewer: "LLM-labelled failure analysis is unreliable". Do what Kim did not: report human agreement (kappa) on a sample.
  - PLAN.md weakness ids: to verify (I did not read PLAN.md).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to agentic RCA: same task (microservice RCA), real code-executing agent over raw telemetry, a failure taxonomy for agent transcripts.
- Expert knowledge: they encode none beyond the stock OpenRCA prompt (candidate component and KPI lists) and two generic prompt add-ons. Their call for "verification modules that cross-check agent interpretations against raw data" (p. 6) is close to what our blueprint tools do: the tool reads the kernel trace and returns the verdict, so interpretation is not left to the LLM.
- Modalities: metrics, logs, distributed traces only (p. 2). No kernel traces. Their Limited Telemetry Coverage finding (agents mostly use metrics, p. 4) suggests an agent left alone will not use a heavy modality like LTTng traces well; our purpose-built tools are one answer to that.
- Their Timestamp Error (timezone, 23.3%, p. 4) is a lesson for us: clock alignment belongs in preprocessing. We already record clock anchors and align modalities before the agent sees data.
- Evaluation: no repeats, no held-out set, no statistics, tiny mitigation subsets. Our frozen dev/test protocol and repeats are stronger on these points.

## To verify

- Venue / acceptance status (none printed; arXiv v2 only).
- How the 70 Bank tasks (prompt study) and the 41 Bank tasks (OOM and communication study) were selected (pp. 4–5).
- Denominator for inter-agent rows in Table 3 (implied about 2,150, not 1,675; p. 3).
- Figure 2 values are read by eye from the image.
- Exact names of Riddell's RF-02/RF-03 codes for the timestamp mapping (my notes file for Riddell does not list every code name).
- Whether an artifact or replication package exists (none cited in the PDF).
- PLAN.md weakness ids.

## Terms

- OpenRCA: a public benchmark of 335 cloud failure incidents with metrics, logs and traces, plus a baseline LLM agent for root cause analysis.
- Controller-Executor architecture: a two-agent design where one LLM plans in natural language and another turns each instruction into code and runs it.
- Agent framework: the orchestration code around the LLM (prompts, agent roles, message passing, runtime), as opposed to the model itself.
- Pitfall: the paper's word for a recurring failure pattern in an agent run.
- Hallucination in Interpretation: the agent reads real data but gives it a meaning the values do not support.
- Incomplete Exploration: the agent never looks at some relevant components or metric families.
- Symptom-as-Cause: the agent takes the first anomaly it sees as the root cause instead of tracing it upstream.
- Instruction-Code Mismatch: the code written by the Executor answers a different question than the Controller asked.
- Max Step Exhaustion: the agent uses up its step budget before giving an answer.
- Perfect / partial detection: perfect means component, time and reason are all correct; partial means only some are.
- Hypothesis-driven prompting: a prompt template that makes the agent state explicit hypotheses for each category before checking data.
- Pitfall-aware prompting: a prompt that lists known failure patterns and tells the agent to avoid them.
- Persistent Python kernel: an interpreter session that keeps variables in memory across agent steps.
- Process-level evaluation: judging how an agent reached its answer (its steps), not only whether the final answer is right.
