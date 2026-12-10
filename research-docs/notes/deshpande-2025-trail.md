# TRAIL: a benchmark and error taxonomy for agent execution traces

## Citation

- **APA:** Deshpande, D., Gangal, V., Mehta, H., Krishnan, J., Kannappan, A., & Qian, R. (2025). TRAIL: Trace Reasoning and Agentic Issue Localization. *arXiv preprint* arXiv:2505.08638v3.
- **In-text:** (Deshpande et al., 2025)
- **PDF:** `research-docs/papers/claude-recommendations/2025_TRAIL-Trace-Reasoning-and-Agentic-Issue-Localization.pdf`
- **Version:** Preprint, arXiv v3, dated 23 Jun 2025 (p. 1, side stamp). Not a published version. If a venue version exists, page numbers may differ. First author confirmed: Darshan Deshpande (p. 1). All authors are from Patronus AI (p. 1).
- **Cite key:** deshpande2025trail

```bibtex
@misc{deshpande2025trail,
  author  = {Deshpande, Darshan and Gangal, Varun and Mehta, Hersh and Krishnan, Jitin and Kannappan, Anand and Qian, Rebecca},
  title   = {{TRAIL}: Trace Reasoning and Agentic Issue Localization},
  year    = {2025},
  eprint  = {2505.08638},
  archivePrefix = {arXiv},
  note    = {arXiv preprint, v3}
}
```

## Why it matters for our paper (2–4 lines)

"Trace" here means an agent's execution trace (OpenTelemetry spans of LLM calls and tool calls), not a system trace. TRAIL gives a ready, cited taxonomy of 20+ agent error types (reasoning, system execution, planning) and a span-level labelling format (category, location, evidence, description, impact). We can use it in the method/results/discussion part to label failures in our own RCA agent's transcripts (wrong / no blueprint runs), instead of inventing our own categories. It also shows that LLM judges are weak at this job (best joint accuracy 18% on GAIA, p. 7), which argues for human or tool-checked failure labels in our analysis.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Benchmark + taxonomy (empirical) |
| Data source | Agent runs on GAIA (web search / IR) and SWE-Bench Lite (bug fixing), traced with OpenTelemetry / OpenInference (p. 5-6) |
| Scope (country, system, domain) | LLM agents: a hierarchical manager + search agent (Hugging Face OpenDeepResearch, o3-mini backbone) and a single CodeAct agent (Claude 3.7 Sonnet) (p. 6) |
| Period | Traces from around March 2025 (example timestamp 2025-03-24, p. 3); exact window not given |
| Sample size (N, unit) | 148 traces, 1987 spans, 575 spans with at least one error, 841 annotated errors (p. 2, p. 5) |
| Main method | Four expert annotators label every LLM/tool span with taxonomy category, span id, evidence, description, impact; plus 4 trace-level 1-5 Likert scores (p. 15) |
| Evaluation (metric, baseline) | 8 LLMs as judges. Metrics: category F1, location accuracy, joint accuracy (category + location both right), Pearson ρ vs human rubric scores. Average of 3 runs (p. 7) |
| Main finding (one line, with number) | Best model Gemini-2.5-Pro reaches only 0.183 joint accuracy on GAIA and 0.050 on SWE-Bench (p. 7); 3 of 8 models cannot fit SWE-Bench traces in context (p. 7) |

## Section-by-section notes

### Abstract

- Says manual analysis of long agent workflow traces does not scale (p. 1).
- Three contributions: argue for dynamic trace evaluation, a formal error taxonomy, and 148 human-annotated traces (p. 1).
- Headline: best model Gemini-2.5-Pro scores "a mere 11%" (p. 1). This 11% is the mean of its GAIA (0.183) and SWE-Bench (0.050) joint accuracy (my arithmetic from Table 1, p. 7). The paper calls it "combined joint accuracy on both splits" (p. 2).
- Data and code released on HuggingFace, MIT licence (p. 1, p. 2).

### 1. Introduction

- Agents are non-deterministic and multi-step, so end-to-end pass/fail scores are not enough. They want step-level ("span-level") analysis (p. 1-2).
- They criticise MAST (Cemri et al., 2025) for using parsed unstructured text. Real frameworks emit structured OpenTelemetry traces, and LLMs are known to be weak on structured data (p. 2).
- Three gaps they target: step-level analysis instead of end-to-end; real structured traces longer than context windows; adding system execution and planning errors (API errors, orchestration) that MAST lacks (p. 2).
- Claims: reasoning models do better, more reasoning effort helps, and the task needs a big part of input and output length (p. 2).

### 2. Relevant Work

- LLM-as-a-judge: Prometheus, FLASK, checklists. Judges have bias and do not handle long inputs well, so they are not yet used for trace evaluation (p. 2-3).
- Agentic evaluation: multi-agent gains over single agent are small (p. 3).
- Agent benchmarks: SWE-Bench, GAIA, AssistantBench, DevAI, MLE-bench (p. 3-4).
- Traces and error taxonomies: cites Roy et al. 2024 (LLM agents for cloud RCA using logs and metrics), L4 (LLM training failure logs), LLMParser, MAST, ACPBench (p. 4). Claims TRAIL is different by "ecological validity" and its execution/planning categories (p. 4).

### 3. Agentic Error Taxonomy

Three top areas, each with sub-groups, each with leaf categories (Figure 1, p. 1; full text p. 4-5; prompt version p. 20):

- **Reasoning Errors** (p. 4-5)
  - Hallucinations: Language-only (made-up facts in text); Tool-related (invented tool output or abilities).
  - Information Processing: Poor Information Retrieval (looked for irrelevant information); Tool Output Misinterpretation (wrong assumptions about tool output).
  - Decision Making: Incorrect Problem Identification (misread the overall or local task); Tool Selection Errors (wrong tool).
  - Output Generation: Formatting Errors (code or output format wrong); Instruction Non-compliance (did something other than asked).
- **System Execution Errors** (p. 5)
  - Configuration: Tool Definition Issues; Environment Setup Errors (permissions, API keys).
  - API Issues: Rate Limiting (429), Authentication (401/403), Service Errors (500), Resource Not Found (404).
  - Resource Management: Resource Exhaustion (memory overflow); Timeout Issues (infinite loops, slow response).
- **Planning and Coordination Errors** (p. 5)
  - Context Management: Context Handling Failures (forgot context, window overflow, state tracking); Resource Abuse (repeated tool calls).
  - Task Management: Goal Deviation; Task Orchestration (sub-task coordination between agents, progress monitoring).
- The judge prompt adds one more: "Domain Specific Errors" (p. 20). It is not in Figure 1 and no counts are reported for it.
- Each label has: category, location (span id), evidence (quoted text), description, impact LOW/MEDIUM/HIGH (Figure 2, p. 3).
- Rule from the prompt: for Resource Abuse mark the **last** occurrence; for all other errors mark the **first** occurrence (p. 21). This matters for location accuracy.

The categories are justified by citing prior literature, not by a grounded-theory study of traces (p. 4-5). MAST, by contrast, built its taxonomy from traces.

### 4. TRAIL Benchmark

**4.1 Goals and design choices (p. 5-6)**
- GAIA split: Hugging Face OpenDeepResearch, a manager agent and a search agent, both on o3-mini-2025-01-31 (p. 6). Tools in Figure 7 (p. 18): web search, visit page, page up/down, find, find next, Wayback archive search, text inspector; the manager has a visualizer and text inspector (p. 17-19).
- SWE-Bench Lite split: a single CodeAct agent on claude-3-7-sonnet-20250219 with a sandbox, Python interpreter and gitingest (p. 6).
- Important: to "organically introduce errors" they added constraints such as output length limits and forced exploration in the prompt (p. 6). The SWE prompt says never print more than 500 characters at a time and only use gitingest, no git (p. 24-25). It also promises "$1,000,000" reward (p. 23). So many SWE errors (Context Handling, Instruction Non-compliance) are partly induced by an artificial prompt.
- Traces collected via OpenTelemetry, OpenInference standard (p. 6).

**4.2 Data annotation and validation (p. 6, A.7 p. 15)**
- Four annotators with software engineering and log debugging expertise (p. 6).
- "A separate set of 63 traces" for agreement (p. 6). In A.7 this is 30 SWE traces (444 spans) + 33 GAIA traces (697 spans) = 63 (p. 15).
- Agreement is reported as "% of spans modified in review": 5.63% SWE, 5.31% GAIA (p. 15). They call this "high inter-annotator agreement" (p. 15). No Cohen's kappa or similar statistic.
- Time: GAIA ~30 min to annotate, SWE ~40 min, verification +20 min; totals "≈110 and 120 minutes per trace" (p. 15). These totals do not add up from the parts given (30+20 = 50, not 110). Probably includes the four verification rounds, but this is not explained.
- Pay: $12.66 per trace for 30-40 min (p. 9).
- Annotators did not check facts outside the trace (footnote 4, p. 15). So hallucination labels depend on what is visible in the trace.

**4.3 Dataset analysis (p. 6)**
- Errors found in 114 GAIA traces and 30 SWE-Bench traces (p. 6). 114+30 = 144, so about 4 traces have no errors; Figure 3b shows a bar at 0 errors with about 4 traces (p. 6).
- Formatting Errors + Instruction Non-compliance = 353 of 841, "nearly 42%" (p. 6).
- System Execution Errors are rare (p. 6).
- Most errors are high or medium impact; about 44% of Output Generation errors are low impact (p. 6, Figure 6, p. 18).
- Mean 5.68 errors per trace (p. 5); median 5 (Figure 3b, p. 6).

**4.4 Evaluation setup (p. 7, A.3 p. 14-15)**
- Eight judge models: GPT-4.1, o1, o3, Gemini-2.5 Pro and Flash, Claude 3.7 Sonnet, Llama-4 Scout and Maverick (p. 7).
- Temperature 0, top-p 1 for non-reasoning models; API defaults for reasoning models (p. 15). Llama-4 via Together AI (p. 15).
- The whole raw trace JSON goes into one prompt (p. 7, prompt p. 19-21). No chunking, no tools for the judge.
- Results are averages of 3 runs (footnote 3, p. 7). No variance reported.

### 5. Results

**5.1.1 Context length and output horizon (p. 7, Table 2 p. 8)**
- Max trace length is always over the model input limit, by more than 2x (p. 7). GAIA max 7.50M tokens with the GPT-4.1 tokenizer vs a 1M limit (p. 8).
- Mean SWE-Bench trace is 727.75K tokens with the Claude tokenizer vs a 200K limit (p. 8). So a mean SWE trace is about 3.6 times Claude's window. That is why Claude, o1 and o3 get "CLE" on SWE-Bench (p. 7).
- Human gold outputs are long too: mean 1.1K-1.9K output tokens; max 3.7K-5.4K (p. 8). For Gemini the output limit is listed as 8.19K, so the answer fits, but it is a big share.

**5.1.2 Long-context ability (p. 7, A.2 p. 14)**
- TRAIL ranking matches LongBench v2 order (Gemini Pro > Flash > o1) and fiction.live order except o3 (p. 14). They read this as: TRAIL tests long-context reasoning. It may also mean TRAIL measures context length capacity more than error-finding skill.

**5.1.3 Performance vs input length (Table 3, p. 8)**
- All metrics are negatively correlated with input length. Location accuracy: Pearson -0.379, Spearman -0.508. Joint: -0.291 / -0.349. Category F1: -0.296 / -0.225 (p. 8).
- Meaning: longer traces make the judge worse, with a moderate effect. Not clear if this is per trace, per model, or pooled.

**5.1.4 Reasoning vs non-reasoning (p. 7)**
- All reasoning models except o1 beat non-reasoning ones on category F1 and location accuracy. On joint accuracy reasoning models (except o1) are "1.5-8 times" the best non-reasoning model (p. 7).

**5.1.5 Reasoning effort (p. 7-8, Table 4 p. 16)**
- o3 GAIA, high / medium / low: Cat F1 0.296 / 0.277 / 0.264; Loc 0.535 / 0.373 / 0.331; Joint 0.092 / 0.104 / 0.071 (p. 16).
- The text says "all three metrics ... decrease as reasoning effort decreases" (p. 7). This is not true for Joint: medium (0.104) is higher than high (0.092) (p. 16). The F1 change is small (0.03). Only location accuracy moves clearly. Table 4 caption says "GAIA and SWE Bench" but only GAIA is shown (p. 16).

**5.1.6 Per-category performance (p. 8, Figure 4)**
- Context Handling Failures: nearly all models F1 0.00; Claude 3.7 Sonnet 0.18 (p. 8).
- Tool Selection Errors: most 0.00-0.08; Gemini Pro 0.26, Claude 0.27, o3 0.53 (p. 8).
- Task Orchestration: 0.00-0.08 except Gemini Flash 0.47 (p. 8).
- Goal Deviation: Gemini Pro 0.70, Flash 0.41, Claude 0.31, o3 0.24, others ≤ 0.05 (p. 8).
- Poor Information Retrieval: Gemini 0.50 and 0.53, others < 0.30 (p. 8).
- Language-only hallucination: 0.14-0.59 for all models, so "easier" (p. 8).
- Formatting Errors: GPT-4.1 0.43 and Gemini 0.44-0.57 beat o1, o3, Claude (0.23-0.31) (p. 8).

### 6. Conclusion (p. 8)

- Gemini 2.5 Pro: 18% joint accuracy GAIA, 5% SWE-Bench; 3 of 8 models cannot process the full context (p. 8).
- Calls for "a new framework" for scalable trace evaluation (p. 8). No concrete method proposed.

### Limitations (p. 9)

- Text-only; multimodal agents not covered (p. 9).
- Many tail categories with very few examples (p. 9). Suggests synthetic trace edits to create rare catastrophic failures (p. 9).

### Ethics (p. 9)

- Annotators 18+, CS expertise; paid $12.66 per trace; traces checked for PII (p. 9).

### Appendix

- A.1 Prompt Structure: heading only, no content (p. 14).
- A.2 Leaderboard ranking match (p. 14), covered above.
- A.3 Evaluation setup (p. 14-15), covered above.
- A.4 Reasoning effort (Table 4, p. 16).
- A.5 Span statistics (Table 5, p. 16): GAIA 118 traces, 977 spans (mean 8.28), 579 errors, 383 unique error spans (3.33 per trace), 115 traces with errors. SWE 31 traces, 1,010 spans (32.58 per trace), 256 errors, 192 unique error spans (6.19), 31 traces with errors.
- A.6 Model-specific notes (p. 15): Gemini Pro best on Goal Deviation 0.70, Poor Info Retrieval 0.50, Tool Output Misinterpretation 0.67, Environment Setup 0.57. GPT-4.1 very uneven, zero on several categories.
- A.6.1 "Visualizing Token Length Distributions": heading only; the plot is Figure 5 (p. 15-16).
- A.7 / A.7.1 Annotation details and the 4 Likert rubrics: Reliability, Security, Instruction Adherence, Plan Optimality, each 1-5 with anchors (p. 15-17). Note: the judge prompt says scores are 0-5 (p. 20) while the rubric says 1-5 (p. 15).
- A.8 Rubric correlations (Table 6, p. 19).
- A.9 Impact levels (Figure 6, p. 18).
- A.10 GAIA agent orchestration and tool definitions (p. 17-19, Figure 7 p. 18).
- A.11 Full judge prompt (p. 19-21).
- A.12 SWE-Bench agent system prompt and task prompt (p. 21-25).

## Tables and figures explained

- **Figure 1 (p. 1), taxonomy tree.** Viewed as image. Three columns: Reasoning (4 groups, 8 leaves), System Execution (3 groups, 8 leaves), Planning and Coordination (2 groups, 4 leaves). 20 leaf categories in total.
- **Figure 2 (p. 3), span and label example.** Viewed as image. Shows one OpenInference span from the SWE split (Claude 3.7 Sonnet, 5,131 prompt tokens, 259 completion tokens) and seven example labels. Useful as a template: each label points to a span id and quotes evidence. Example: Rate Limiting labelled HIGH because the Anthropic API returned a RateLimitError (p. 3).
- **Figure 3a (p. 6), errors per category.** Viewed as image. Bars per category for SWE, GAIA, combined. Largest: Formatting Errors 196 (72 SWE, 124 GAIA), Instruction Non-compliance 156 (91 SWE, 65 GAIA). API and resource categories are in single digits (e.g. 2, 3, 5, 7, 9). Meaning: most labelled "errors" are output-format and instruction slips, not deep reasoning or system failures. The x-axis has odd labels ("Formatting Error" with count 1 next to "Formatting Errors" 196; "Context Handling Failure" appears near the end as well), which suggests label-string noise in the data. The small bar labels are hard to map one-to-one to categories.
- **Figure 3b (p. 6), errors per trace.** Viewed as image. Mean 5.68, median 5.0. Most traces have 3-6 errors; one trace has 20; about 4 have 0.
- **Table 1 (p. 7), main results.** Viewed as image.
  - GAIA: Gemini-2.5-Pro Cat F1 0.389, Loc 0.546, Joint 0.183; o3 0.296 / 0.535 / 0.092; Claude 3.7 0.254 / 0.204 / 0.047; GPT-4.1 0.218 / 0.107 / 0.028; Llama-4 Scout 0.041 / 0.000 / 0.000.
  - SWE-Bench: Gemini Pro 0.148 / 0.238 / 0.050; Gemini Flash Cat F1 0.213 but Joint 0.000; o1, o3, Claude: CLE.
  - ρ (Pearson with human rubric scores): Claude 0.738 on GAIA; Gemini Pro 0.817 on SWE; Llama Maverick -0.273 on SWE.
  - What it means: even the best judge finds the right error type at the right span in less than 1 in 5 cases on GAIA and 1 in 20 on SWE. Location accuracy ~0.54 for the top two means they often point to a span with an error, but with the wrong category. A model can score fair ρ on overall quality (Claude 0.738) while being poor at exact localisation (joint 0.047). So "how good was this run" is much easier for an LLM than "which step failed and why".
  - The metrics are never formally defined (how F1 is averaged, what counts as a location hit when a span has several errors). This is a real gap.
- **Table 2 (p. 8), token lengths.** Viewed as image. Bold values exceed the model's limit: every max, and the SWE mean for Claude (727.75K > 200K). Meaning: the task is partly a context-length test.
- **Table 3 (p. 8).** Viewed as image. Negative correlations, -0.23 to -0.51. Moderate effect of trace length.
- **Figure 4 (p. 8), per-category F1 heatmap.** Viewed as image (small, cell values hard to read in places). Shows many 0.00 cells and some 1.00 cells in rare right-hand categories (low support). The 1.00 cells are likely from categories with 1-3 examples, so they mean little.
- **Table 4 (p. 16), o3 reasoning effort.** Viewed as image. See 5.1.5: joint is not monotonic.
- **Table 5 (p. 16), span statistics.** Viewed as image. GAIA 118 + SWE 31 = 149 traces, not 148. Errors 579 + 256 = 835, not 841. Spans 977 + 1,010 = 1,987 (matches p. 2). Error spans 383 + 192 = 575 (matches p. 2). Also "115 / 31 traces with errors" vs "114 / 30" in Section 4.3 (p. 6). Small but real count inconsistencies. SWE traces are much denser: 32.58 spans per trace vs 8.28 for GAIA.
- **Figure 5 (p. 16), token length densities (log scale).** Viewed as image. GAIA is bimodal with a peak near 30K tokens and a long tail past 1M; SWE is broad, centred around 300K-1M, with much of the mass past Claude's 200K limit.
- **Figure 6 (p. 18), impact levels.** Viewed as image. Pie: Medium 363 (43.2%), High 304 (36.1%), Low 174 (20.7%), sum 841. Per parent category: Hallucinations 84 (89%) high; Output Generation 155 (44%) low; Resource Management 4 (80%) high but tiny n. The pie's colours do not match the bar chart legend (in the bar chart blue = Low; in the pie blue is labelled Medium), so read the numbers, not the colours.
- **Figure 7 (p. 18), GAIA orchestration.** Viewed as image. Manager agent -> search agent -> 8 tools.
- **Table 6 (p. 19), rubric correlations.** Viewed as image. Security is 1.00 / 1.00 for every model. That is almost certainly because the human security scores barely vary (nearly all "very secure"), so the number is not informative; with constant scores Pearson is undefined. Gemini Pro SWE has 1.00 on all four rubrics, on only ~31 traces. A.8 says Claude's GAIA average is 0.738 and Gemini's SWE average 0.817 (p. 17), but the mean of the Table 6 cells is 0.73 for Claude and 1.00 for Gemini Pro SWE, so Table 1's ρ is probably computed on the "overall" score, not as the mean of these cells. Not explained.

## Key findings to cite (with page numbers)

- 148 traces, 1,987 spans, 575 erroneous spans, 841 errors (p. 2, p. 5).
- Mean 5.68 errors per trace (p. 5).
- Formatting Errors + Instruction Non-compliance = 353 of 841 errors, about 42% (p. 6).
- Best joint accuracy: Gemini-2.5-Pro 0.183 on GAIA, 0.050 on SWE-Bench (p. 7).
- Three of eight models (o1, o3, Claude 3.7 Sonnet) cannot fit SWE-Bench traces in context (p. 7, p. 8).
- Mean SWE trace is 727.75K Claude tokens vs a 200K limit (p. 8).
- Location accuracy correlates with input length at Spearman -0.508 (p. 8).
- Context Handling Failures: F1 0.00 for nearly all models (p. 8).
- Human review changed 5.31% (GAIA) and 5.63% (SWE) of spans (p. 15).
- Impact: 36.1% high, 43.2% medium, 20.7% low (p. 18).

## Quotable sentences

> "Our evaluations reveal that modern long context LLMs perform poorly at trace debugging, with the best GEMINI-2.5-PRO model scoring a mere 11% on TRAIL." (p. 1)

> "Error analysis in these settings is further complicated by the interplay of external tool outputs and language model reasoning, making it more challenging than traditional software debugging." (p. 1)

> "Such complex environments require granular taxonomies and well-annotated traces that can serve as references for debugging and root-cause analysis of agent behaviors" (p. 1)

> "Since trace evaluation requires robust reasoning over large contexts (Tian et al., 2024), LLM judges have not seen wide application in this sector yet." (p. 3)

> "although infrequent, errors in categories like API failures can be catastrophic and are critical to detect, as they are often difficult to recover from" (p. 6)

## Methodology weaknesses and things glossed over

- **Metrics not defined.** Category F1, location accuracy and joint accuracy are never formally defined (micro vs macro F1, matching when a span has several errors, partial credit). Readers cannot reproduce the scoring from the paper alone.
- **Errors partly induced.** The SWE agent got artificial constraints (500-character print limit, no git, forced exploration) "to further organically introduce errors" (p. 6, p. 24-25). So the error mix (many Context Handling and Instruction Non-compliance) reflects the prompt design, not natural agent behaviour. "Ecological validity" is overstated.
- **Weak agreement evidence.** "High inter-annotator agreement" is shown only as "5% of spans were changed in review" (p. 15). That is a review-change rate, not an independent agreement statistic like Cohen's kappa. Reviewers seeing the first label can anchor on it.
- **Count inconsistencies.** 148 vs 149 traces, 841 vs 835 errors, 114/30 vs 115/31 traces with errors (p. 5-6 vs p. 16). Small, but a benchmark paper should match its own numbers.
- **Taxonomy not empirically derived.** Categories come from literature (p. 4-5), not from coding traces. Some categories have near-zero examples, so they are not validated by data. "Domain Specific Errors" appears in the prompt (p. 20) but nowhere else.
- **Judge setup is naive.** The full raw JSON is pasted in one prompt (p. 19-21). No chunking, no retrieval, no agentic judge. Much of the poor result is "trace does not fit" (CLE), not "model cannot reason". The result says more about context limits than about trace-debugging skill.
- **Claim vs table.** Text says all metrics drop with lower reasoning effort (p. 7); Table 4 shows joint accuracy is highest at medium (p. 16). One model, one split, 3 runs, no variance.
- **No variance or significance tests** for any model comparison despite 3 runs (p. 7).
- **Rubric scale mismatch.** Rubric 1-5 (p. 15) vs prompt 0-5 (p. 20). Security correlations of 1.00 everywhere (p. 19) are uninformative.
- **Two agent setups only, one backbone each.** GAIA uses o3-mini; SWE uses Claude 3.7. Split differences mix task, agent design and model.
- **Small and unbalanced.** Only 31 SWE traces (p. 16). Tail categories (API, resource) have single-digit counts (p. 6), so per-category F1 for them is noise.
- **Gold labels limited to what is in the trace** (no outside fact check, p. 15), so "hallucination" labels can be missed or wrong.

## Open questions the paper leaves

- Does a judge that reads the trace with tools (search, span filters, chunking) do much better than one-shot full-context reading? Our agent design (tools that summarise big traces into verdict lines) is close to this idea, but for kernel traces, not agent traces. We could test it on our own agent transcripts.
- Which error categories actually cause task failure? TRAIL labels errors but does not link them to the final outcome (task solved or not). We have the outcome (correct root cause or not) for each agent run, so we could link failure categories to accuracy.
- Is the taxonomy complete for domain agents? An RCA agent has failure modes TRAIL does not name: following a wrong blueprint, misreading a tool verdict, stopping too early, anchoring on the first suspicious signal. We could add these as "Domain Specific Errors" and report counts.
- How stable are labels across annotators with a proper agreement statistic? We could report kappa on a sample of our transcripts.
- Would structured, smaller traces (fewer spans per run) make LLM judging reliable? Not answered.

## How we can use it

- **Related-work sentence (draft):** "To analyse where our agent fails, we label its transcripts with the agent error taxonomy of Deshpande et al. (2025), which splits agent failures into reasoning, system execution, and planning and coordination errors and attaches each error to the step where it first appears."
- **Method to borrow:**
  - The label format: category, location (step / tool-call id), evidence (quoted text), description, impact (low/medium/high) (p. 3, p. 20). We can apply it to our agent's transcripts for the wrong-blueprint and no-blueprint conditions, and for failed test-set runs.
  - The location rule: first occurrence, except repeated tool calls mark the last (p. 21).
  - A mapping from TRAIL categories to our agent: Tool Output Misinterpretation = agent misreads a tool's verdict line; Tool Selection Error = runs a tool from the wrong blueprint or skips the decision-rule tool; Incorrect Problem Identification = selector or agent picks the wrong problem family; Goal Deviation = agent drifts into unrelated analysis; Resource Abuse = repeated identical tool calls (also a cost driver); Context Handling Failure = forgets earlier evidence in a long run; Language-only hallucination = claims a kernel event or number not in any tool output; Formatting / Instruction Non-compliance = final answer not in the required schema; Timeout / Rate Limiting = infrastructure failures (we should report these apart from reasoning failures). Add domain categories: "followed wrong blueprint", "rejected correct blueprint", "premature conclusion".
  - The four trace-level rubrics (reliability, security, instruction adherence, plan optimality) could become a light quality score for our runs; security is likely not useful for us (TRAIL's own security scores have no variance, p. 19).
- **Compare with our results:** TRAIL shows LLM judges reach at most 18% joint accuracy on agent traces (p. 7). If we use an LLM to label our transcripts, we must check its labels against human labels on a sample. Our runs also differ: our agent's transcripts are short and structured because tools compress the kernel trace, so they should fit in context (TRAIL's main failure cause was context size, p. 7-8).
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why does the agent fail when it fails?" (error analysis beyond accuracy). TRAIL gives a cited taxonomy for that answer. A reviewer may also challenge any LLM-as-judge scoring we use; TRAIL is evidence that such judges are weak, so we should keep exact-match root-cause scoring plus a human-checked sample. (PLAN.md ids: to verify, not mapped here.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- The link is to the **agentic RCA** part, not the kernel tracing part. TRAIL's "traces" are OpenTelemetry spans of an agent's LLM and tool calls. No kernel traces, no system performance data.
- Direct use: a taxonomy and label scheme to do error analysis of our RCA agent's own runs (meta-level RCA: root cause of the agent's failure).
- Indirect link: TRAIL shows that LLMs fail when given huge raw traces (millions of tokens) in one prompt, and location accuracy drops with length (Spearman -0.508, p. 8). This supports our design choice to give the agent trace-analysis tools that reduce a large kernel trace to short verdicts, instead of feeding raw events to the model. We can cite it as evidence from a neighbouring domain, with care, since their traces are agent traces.
- Taxonomy includes "Resource Exhaustion" and "Timeout Issues" for the agent's own environment (p. 5). This is the same kind of OS-level failure our kernel blueprints diagnose; an agent run that times out because of a CPU cap is a place where the two topics meet (see the agentic OS-noise work).

## To verify

- Whether a peer-reviewed version exists (venue, year, pages). Only arXiv v3 was read.
- Exact definitions of Category F1, Location Accuracy and Joint Accuracy (likely in the released code on HuggingFace / GitHub, not in the paper).
- The exact trace count (148 in text vs 149 in Table 5, p. 16) and error count (841 vs 835).
- How ρ in Table 1 is computed (overall score vs mean of rubric correlations, p. 7 vs p. 19).
- Figure 3a bar labels: some small counts could not be mapped one-to-one to categories from the image.

## Terms

- Agent execution trace: the recorded sequence of an agent's LLM calls, tool calls and their inputs and outputs during one task.
- Span: one recorded step in a trace (for example one LLM call or one tool call), with an id, a parent id and timing.
- OpenTelemetry: an open standard and toolset for recording traces, metrics and logs from software.
- OpenInference: an OpenTelemetry-based convention for recording LLM and agent calls as spans.
- LLM-as-a-judge: using a language model to grade or check the output of another AI system.
- GAIA: a benchmark of real-world questions that need web search, reasoning and tool use.
- SWE-Bench Lite: a smaller subset of SWE-Bench, a benchmark where an agent must fix real GitHub issues by producing a code patch.
- CodeAct agent: an agent that acts by writing and running Python code instead of calling tools through JSON.
- Error localization: finding the exact step (span) in a trace where an error first happens.
- Joint accuracy: the share of errors where the model gets both the error category and the span location right.
- Category F1: a score that balances precision and recall for predicting the right error category.
- Context length exceeded (CLE): the input is longer than the model's maximum context window, so the model cannot process it.
- Reasoning effort: an API setting for reasoning models that controls how much internal thinking the model does before answering.
- Ecological validity: how well a benchmark reflects real-world use rather than artificial test conditions.
- Resource Abuse (TRAIL): an agent calling the same tool again and again without need.
- Goal Deviation: an agent drifting away from the task or sub-task it was given.
- Tool Output Misinterpretation: an agent drawing wrong conclusions from what a tool returned.
- Likert scale: a rating scale with fixed steps, here 1 (worst) to 5 (best).
