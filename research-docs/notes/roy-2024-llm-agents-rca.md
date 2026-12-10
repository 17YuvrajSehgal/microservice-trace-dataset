# Exploring LLM-based Agents for Root Cause Analysis (Roy et al., 2024)

## Citation

- **APA:** Roy, D., Zhang, X., Bhave, R., Bansal, C., Las-Casas, P., Fonseca, R., & Rajmohan, S. (2024). Exploring LLM-based Agents for Root Cause Analysis. *arXiv preprint* arXiv:2403.04123v1 [cs.SE].
- **In-text:** (Roy et al., 2024)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2024_Exploring-LLM-based-Agents-for-Root-Cause-Analysis.pdf`
- **Version:** Preprint, arXiv v1, 7 Mar 2024 (p. 1, side stamp). The PDF still has the ACM template placeholders ("Conference'17, July 2017, Washington, DC, USA", DOI "XXXXXXX.XXXXXXX", p. 1). So no real venue is printed. A later published version may exist (possibly an FSE 2024 companion/industry paper; to verify). Page numbers below are the arXiv PDF pages and may differ from any published version.
- **Cite key:** roy2024llmagentsrca

```bibtex
@misc{roy2024llmagentsrca,
  author  = {Roy, Devjeet and Zhang, Xuchao and Bhave, Rashi and Bansal, Chetan and Las-Casas, Pedro and Fonseca, Rodrigo and Rajmohan, Saravan},
  title   = {Exploring LLM-based Agents for Root Cause Analysis},
  year    = {2024},
  eprint  = {2403.04123},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {arXiv preprint, v1}
}
```

## Why it matters for our paper (2–4 lines)

This is one of the first papers to put a tool-using LLM agent (ReAct) on RCA. Its case study shows the agent only works when it reads the team's runbooks (KBAs), which is close to our blueprint idea. But its main evaluation uses only incident text (no metrics, logs, traces) and scores answers with BLEU/ROUGE. Use it in related work (agents for RCA, runbook-guided agents) and in discussion (why we evaluate on real telemetry with labelled ground truth, not text similarity).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study + small qualitative industry case study |
| Data source | Microsoft internal incident portal, incidents 01/01/2020 to 09/30/2021 (p. 5) |
| Scope (country, system, domain) | Microsoft cloud services; case study with "Azure Fundamental Team" (p. 8) |
| Period | Incidents 2020-01-01 to 2021-09-30 (p. 5); case study over 4 weeks (p. 8) |
| Sample size (N, unit) | 107,000 incidents: 102,000 train (retrieval corpus), 2,000 eval, 3,000 test; 100 eval and 500 test sampled (p. 5). 100 predictions per model hand-labelled (97 counted in Table 3) (p. 6, p. 7). Case study: "a small set of incidents", count not given (p. 8) |
| Main method | Zero-shot ReAct agent (GPT-4-8k planner, LangChain, max 20 steps) with retrieval tools over past incidents; case study adds DB query, KBA Q/A, KBA planning and human-interaction tools (pp. 4-5, 9) |
| Evaluation (metric, baseline) | C-BLEU, S-BLEU, ROUGE-L, METEOR, BERTScore against the written root cause; manual coding of 100 predictions per model; baselines RAG (RB, k=3/6/10), zero-shot CoT, IR-CoT (pp. 5-6) |
| Main finding (one line, with number) | ReAct is about as correct as the baselines (35% vs 39%) but hallucinates far less (4% vs 12% CoT, 40% RAG) (p. 7) |

## Section-by-section notes

### Abstract
- Prior LLM RCA work cannot collect new diagnostic data (logs, metrics, databases). They test a ReAct agent with retrieval tools on out-of-distribution production incidents at "a large IT corporation" (p. 1).
- Claims: ReAct is "competitive" with retrieval and reasoning baselines with "highly increased factual accuracy"; adding discussion comments does not help much; a case study with a Microsoft team gives the agent real diagnostic tools (p. 1).

### 1. Introduction
- RCA is the most labour- and skill-heavy part of incident management; engineers may need years on a team to do it well (p. 2).
- Prior work: Ahmed et al. fine-tune LLMs using only incident title and description; RCACopilot (Chen et al.) uses hand-built handlers per incident type and predicts a root cause *category*, not a specific cause (p. 2).
- Gap they name: the first thing a real on-call engineer (OCE) does is collect new diagnostic data that is not in the report. Prior LLMs cannot do this (p. 2).
- Challenges for agents: confidential, out-of-distribution data; fine-tuning is costly; writing whole few-shot reasoning trajectories is hard; RCA tools (logs, traces, monitoring) need special query languages and side facts such as which database to query (p. 2).
- Two questions: can agents do RCA without fine-tuning, and what are the practical issues (p. 2).
- Five contributions, including "the first empirical study" of ReAct for RCA on real incidents (p. 2).

### 2. Background and Related Work
- 2.1: incident life cycle = detection, triage, diagnosis, mitigation (p. 2).
- 2.2: RCA needs three things: symptoms in the report, extra diagnostic data, and domain expertise (what to collect, how, and domain knowledge) (p. 3). Figure 1 shows an example incident (text box) resolved by reading the service's logs (p. 3).
- 2.3: Automated RCA: ML/DL on event data, anomaly detection, troubleshooting guide (TSG) mining and quality work (AutoTSG etc.) (p. 3). They keep Ahmed et al.'s task (incident report in, specific root cause out) but drop fine-tuning (p. 3).
- 2.4: Augmented LMs (retrieval, code interpreters, search) and agents (p. 3-4).

### 3. LLM-based Agents for RCA
- ReAct chosen because RCA mixes sequential decisions and knowledge QA, interleaving adapts to new information, and it can be extended with reflection and memory (p. 4).
- 3.1: Thought, Action, Observation loop; LangChain; the main LLM is called the "planner"; max 20 iterations "due to time and resource constraints" (p. 4).
- 3.2: Zero-shot prompt. They tried to write few-shot examples but found it "extremely challenging" to write reasoning traces grounded in title and description only that reach the right root cause (p. 4).
- 3.3: No simulated RCA environment exists. Hard to build because OCEs do not record every diagnostic step, teams use different services, and the environment must support many plausible trajectories, not only the best one (p. 4). So RQ1/RQ2 use a restricted setting with no special tools, called a "lower bound" (p. 4).
- 3.4 Tools (general setting): (a) Incident Details: QA tool over the raw incident description, which sometimes holds logs and stack traces (pp. 4-5). (b) Historical Incidents in two variants: "ReAct BR" returns retrieved documents directly (SentenceTransformer only); "S+Q" is search then question-answer by a second LLM over the retrieved incidents. k=3 per query, overall budget of 10 documents "for parity" (p. 5).

### 4. Research Questions
- RQ1: effectiveness with a general toolkit vs non-tool baselines (p. 5).
- RQ2: do discussion comments of past incidents help? Comments are added to retrieved incidents *after* retrieval so they do not change what is retrieved (p. 5).
- RQ3: effectiveness with a team's specialised tools, via an in-person case study with a chat interface (p. 5).

### 5. Methodology
- 5.1 Dataset: 107,000 incidents split 102,000 / 2,000 / 3,000; randomly sampled 100 eval and 500 test "to reduce costs" (p. 5). Inputs are title and description only. gpt-3.5-turbo summarises descriptions, root causes and (for RQ2) chunked discussions. The authors admit summaries are hard to evaluate and were tuned by qualitative checks and end-to-end RCA scores (p. 5).
- 5.2 Base LLMs: GPT-4-8k for everything except summarisation (gpt-3.5-turbo) (p. 5).
- 5.3 Retrievers: dense all-mpnet-base-v2 with MMR; sparse BM25 (p. 5).
- 5.4 Baselines, all with retrieval budget k=10: RB (RAG with retrieved incidents as few-shot examples), zero-shot CoT ("Let's think step by step"), IR-CoT (retrieve after each reasoning step) (p. 6).
- 5.5 Metrics: C-BLEU, S-BLEU, METEOR, ROUGE-L (lexical), BERTScore (semantic) (p. 6).
- 5.6 Qualitative analysis: two authors code 100 predictions for three models (300 annotations), iterative, disagreements resolved by discussion; scheme (Table 1) adapted from the ReAct paper after a 20-prediction pilot (p. 6). Key split: Correct-Precise / Imprecise / Hallucination, and Incorrect-Hallucination / Insufficient Evidence / Other / Reasoning Error / Retrieval Error (p. 6). "Other" often comes from sparse reports with links the models cannot open (p. 6).

### 6. RQ1 and RQ2 Results
- 6.1 RQ1, automatic metrics (Table 2, p. 6): more retrieved incidents help RB on lexical metrics; CoT has best C-BLEU (6.31) but the authors say differences are "well within the margin of error for C-BLEU" (p. 7). RB k=10 best on other lexical metrics. BERTScore spread is under 0.01 across all models (they write "< 1") (p. 7).
- ReAct retrieved a mean of only 4 unique past incidents with about 2 lookups per incident, because the tool is stateless and returns duplicates (p. 7). So ReAct effectively saw far fewer examples than RB k=10.
- Qualitative (Table 3, p. 7): CoT and RB 39% correct, ReAct S+Q BM25 35%. 28/97 solved by all three. ReAct alone solves 4, where it filtered out lexically similar but semantically different past incidents. CoT and RB solve 8 and 9 that ReAct misses; 2 of those are ReAct reasoning errors, the rest mostly "Insufficient Evidence" (p. 7).
- ReAct has trouble keeping the prompt format in long trajectories (p. 7). Many "Other" errors are generic predictions (e.g. a vague config issue) (p. 7).
- RQ1 takeaway: correctness 35% vs 39%, hallucinations 4% vs 12% (CoT) vs 40% (RB) (p. 7).
- 6.2 RQ2 (Table 4, p. 8): adding discussions gives mixed changes, all about 1 point or less, which they say human annotators would not notice (p. 8). A 20-prediction qualitative check found no meaningful change (p. 8).
- Their three guesses why: (1) comments report the *result* of diagnostic steps that models cannot repeat without the same tools; (2) the target report lacks the symptoms the comments talk about, especially symptoms found only by troubleshooting; (3) threads are full of admin noise; only length heuristics were used to filter (p. 8).

### 7. Practical Implementation of RCA Agent: A Case Study
- 7.1: 4 weeks with the Azure Fundamental Team, mainly unstructured discussions; identify their diagnostic services, build tools iteratively, then demo on "a small set of incidents" in a chat UI (p. 8).
- 7.2 KBAs: internal knowledge base articles say how to diagnose and mitigate incident types and include example DB queries. Many incidents are auto-tagged with a KBA; others need the OCE to search for one. Both cases are covered (p. 8).
- 7.3 Tools (p. 9):
  - Database Query Tool: a Query Execution Engine (agent writes the query in a custom SQL-like language, plus cluster and DB name) and a Pandas DataFrame Query Engine (an LLM with a Python interpreter answers questions over the returned table).
  - KBA Q/A Tool: vector store over 14 KBA documents; if the incident has its own KBA, that KBA is used directly.
  - KBA Planning Tool: same as Q/A, but having it as a separate action pushes the agent to make a high-level plan first. Added because ReAct's eager thought/action interleaving sometimes started troubleshooting without a plan.
  - Human Interaction Tool: the agent can ask the OCE for data (e.g. reproduce the error, log into a device, missing cluster address); the UI lets OCEs interrupt, check tool calls and give feedback.
- 7.4.1: Team keeps many KBAs; with a KBA, new engineers can handle simple incidents; complex ones need "> 1.5 years" of experience (p. 9).
- 7.4.2 Simple incident (Figure 3, "SettingDrift", empty description, p. 8): two outcomes. Case 1 (no tenants, false positive) the agent "is able to correctly identify ... consistently" by reading the KBA, adapting its sample query and reading the table (p. 10). First query attempts sometimes fail, but error messages fed back let it fix them (p. 10). Case 2 needs an extra row-filtering step; the agent "is unable to resolve this error consistently"; engineers fixed it through the human-in-the-loop features (p. 10).
- Complex incidents needing several KBAs: the agent made a plausible plan but executed only "one or two diagnostic steps before reaching the iteration limit (20)", because sample queries and cluster addresses sit in different KBAs (p. 10).
- 7.5 Learnings (p. 10): KBAs are critical (they hold both domain knowledge and environment facts like DB addresses); tool use in RCA is not trivial and error messages must be surfaced; long workflows need multi-trial learning (reflection, memory); humans are needed for trust and guardrails, and could supervise an agent while it builds an experience store instead of fine-tuning.

### 8. Threats to Validity
- Internal Microsoft data may not generalise; 500-sample test subset for budget; manual annotation threat mitigated by prior criteria and discussion rounds (pp. 10-11). Short section; does not discuss metric validity, LLM randomness, or the case study's size.

### 9. Conclusion & Future Work
- Claim "first empirical evaluation of LLM agents for RCA" (p. 11). Main future direction: a simulated RCA environment to replace static datasets (p. 11).

## Tables and figures explained

All figures and tables were viewed as page images (pp. 4, 6, 7, 8); Figure 1 (p. 3) is a text box and was read from the text layer.

- **Figure 1 (p. 3):** an example incident: title with ticket ID and severity, and a customer description with error strings. Shows how little a report holds.
- **Figure 2 (p. 4):** one ReAct trajectory: Thought, Action `incident_details`, Observation, then Final Answer "likely a failure in the <task-name> task ... Manual validation may be required". Shows the format only, not a scored result.
- **Table 1 (p. 6):** the coding scheme (see 5.6).
- **Table 2 (p. 6):** test-set lexical and semantic scores. All C-BLEU values are between 3.91 and 6.31 out of 100, so the outputs share very few n-grams with the reference. BERTScore ranges 0.857 to 0.866, a spread of 0.009. In practice no model is separated from another. ReAct is lowest on ROUGE-L and METEOR (about 17.4 and 18.6-19.2 vs 20.30 and 24.11 for RB k=10), which partly reflects ReAct saying "not enough evidence" more often (short, non-matching text), not necessarily worse diagnosis.
- **Table 3 (p. 7):** manual labels. Totals per model are 97, not 100 (38+59, 38+59, 34+63). Correct: RB 38, CoT 38, ReAct 34 (39%, 39%, 35%). Hallucinations overall: RB 10+29=39 (40%), CoT 1+11=12 (12%), ReAct 0+4=4 (4%). Insufficient Evidence: RB 11, CoT 19, ReAct 39. So ReAct's lower hallucination rate comes mostly from abstaining: it trades 4 points of accuracy for 35 fewer hallucinations than RB. A difference of 4 correct answers out of 97 is well inside sampling noise; no test is reported.
- **Table 4 (p. 8):** same metrics after adding discussions, with arrows vs Table 2. All changes are small: RB C-BLEU +0.68, METEOR -0.30; CoT ROUGE-L -1.11, METEOR -0.70; ReAct BR METEOR +0.81, ROUGE-L +0.35; ReAct S+Q BM25 METEOR +0.24. BERTScore moves by at most 0.004. Meaning: no real effect.
- **Figure 3 (p. 8):** the case-study incident: "[SettingDrift] Enable ... AppliancePathCreation is drifted", empty description. Shows that some incidents cannot be diagnosed from text at all.

## Key findings to cite (with page numbers)

- Zero-shot ReAct with GPT-4 reaches 35% manually judged correct RCA vs 39% for RAG and CoT on 97 labelled Microsoft incidents (p. 7).
- Hallucination rate: 4% ReAct vs 12% CoT vs 40% RAG (k=10) (p. 7).
- 39 of ReAct's 63 wrong answers were "Insufficient Evidence" (abstentions) (p. 7).
- Automatic metrics barely separate models: BERTScore 0.857-0.866 (p. 6).
- Discussion comments of past incidents do not clearly help (changes about 1 point or less) (p. 8).
- In the case study, the agent with KBA tools consistently solved the simple false-positive case, failed to be consistent on the case needing an extra filter step, and on multi-KBA incidents completed only 1-2 steps before the 20-step limit (p. 10).
- Complex incidents at the team need more than 1.5 years of experience (p. 9).

## Quotable sentences

> "for any incident, one of the first steps performed by OCEs is collection of novel diagnostic data that is not present in the incident report." (p. 2)

> "Even though this incident is relatively straightforward for OCEs, it is not possible to identify whether it is a false alarm or not based only on the incident report." (pp. 9-10)

> "KBAs are critical to real world RCA." (p. 10)

> "it was only ever able to successfully execute one or two diagnostic steps before reaching the iteration limit (20)." (p. 10)

> "One of the most promising directions for future work is the construction of a simulated RCA environment." (p. 11)

## Methodology weaknesses and things glossed over

- **Text-similarity metrics for RCA.** BLEU/ROUGE/METEOR/BERTScore against a free-text root cause cannot tell right from wrong; the authors admit this (p. 6), yet Table 2 and Table 4 carry RQ1 and RQ2.
- **The agent never touches telemetry in RQ1/RQ2.** Its "tools" are retrieval over past incident text and QA over the same description. So RQ1 tests a different kind of RAG, not an agent collecting diagnostic data, which is the paper's own motivation (p. 2, p. 4).
- **Unequal retrieval.** RB k=10 puts 10 past incidents in context; ReAct saw on average 4 unique incidents (p. 7). The "parity" budget (p. 5) is not parity in practice.
- **Small, noisy manual evaluation.** 100 predictions per model; tables total 97 with no explanation (p. 7). Which split (eval or test) the 100 came from is not stated. Two annotators, no agreement statistic (e.g. Cohen's kappa), no significance tests for 35% vs 39%.
- **Inconsistent numbers in text.** "< 1%" hallucination among correct answers for CoT, but Table 3 shows 1/38 = 2.6% (p. 7). "66%" of ReAct's wrong answers are Insufficient Evidence, but 39/63 = 62% (p. 7). Text says "ReAct S+Q BM25" while Table 3 says "ReAct-BM25" (p. 7). ROUGE-L change for ReAct BR given as +0.1, table gives +0.35 (p. 8).
- **Abstention counted as wrong but rewarded as "low hallucination".** The key claim (fewer hallucinations) is largely produced by the agent saying it lacks evidence. No calibrated view (e.g. accuracy when it answers) is given. Computed from Table 3: ReAct answered 97-39=58 times and was right 34 of them (59%); CoT answered 78 and was right 38 (49%). The paper does not report this.
- **Single run, no settings.** No temperature, no seeds, no repeats; LLM randomness is not discussed.
- **Possible leakage / split.** The 102k/2k/3k split is not described as time-based (p. 5). Near-duplicate incidents from the same period can sit in the retrieval corpus, which helps RAG. Not discussed.
- **Summarised references.** gpt-3.5 summarises root causes (p. 5); if references are summaries, the metric compares to an LLM-produced text. Not clear.
- **Case study has no numbers.** "Small set of incidents", count, success rate, time saved and number of engineers are not given (pp. 8-10). Only one engineer quote. Tools were built iteratively on the same incidents that were demoed, so there is no held-out evaluation.
- **No cost or latency** for GPT-4 agent runs, despite sampling 500 test incidents "to reduce costs" (p. 5).
- **Threats section is thin** (pp. 10-11): ignores metric validity, model randomness, and case-study generalisation.

## Open questions the paper leaves

- How well does an agent do when it can actually query real telemetry over many incidents with known ground truth? Our work answers this: agent on LTTng kernel traces over 1079 labelled runs with a held-out test set.
- Does a structured, per-problem procedure (KBA) help more than free retrieval, and what happens when the wrong procedure is given? Our correct / wrong / no blueprint ablation answers this directly.
- How to pick the right KBA when none is tagged (they note OCEs spend time searching, p. 8)? Our selector addresses this.
- Would multi-trial reflection or memory fix long workflows (p. 10)? Not tested by us; could be future work.
- How to evaluate RCA answers without text similarity? We use labelled root causes and a verdict line, so correctness is checkable.
- How to build a simulated RCA environment (p. 11)? Our fault-injected Sock Shop / Train Ticket runs are a kind of replayable environment (recorded, not live).

## How we can use it

- **Related-work sentence (draft):** "Roy et al. (2024) evaluated a zero-shot ReAct agent on Microsoft incidents and found that, without access to telemetry, it was no more accurate than retrieval baselines; in a small case study it only succeeded when guided by the team's knowledge base articles. We give the agent such a written procedure for each problem type (a blueprint) together with tools over kernel traces, and measure its effect on a labelled, held-out set."
- **Method to borrow:** (1) The Table 1 coding scheme, especially separating Insufficient Evidence and Hallucination, for our failure analysis of agent answers. (2) The idea of a separate "planning" tool that forces a plan before acting (p. 9); our blueprint "procedure" section plays this role. (3) Feeding tool error messages back to the agent (p. 10). (4) Human-interaction tool idea for the RCA Studio product.
- **Compare with our results:** They report 35% correct from text only and qualitative success with KBAs. We can report correctness with and without blueprint on real traces. Also report abstention and "accuracy when answering", which they omit.
- **Weakness or reviewer comment of ours it helps fix:** Reviewer may ask "isn't a blueprint just a KBA/TSG?" Answer: yes in spirit; this paper shows KBAs are critical but never measures their effect or the effect of a wrong one; we do, and our blueprints add a decision-rule tool with a verdict line. A reviewer could also raise against us their points that (a) runbook-guided agents need hand-written procedures per problem type (cost of writing 74 blueprints), and (b) results from one organisation/setting may not generalise (we have two apps + controlled programs + one industry case). No PLAN.md IDs were given to me; to map.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. ReAct agent, tools, step limit, planning tool, human in the loop.
- Expert knowledge encoding: direct link. KBAs = runbooks with diagnosis steps and example queries (p. 8); their agent depends on them, the same bet as our blueprints. Difference: their KBAs are free-text docs retrieved by a vector store; ours are structured (root cause, mechanism, signal, decision rule as a tool, procedure, limits) and come with their own analysis tools.
- Observability data: weak. RQ1/RQ2 use incident text only; the case study queries a database of operational records. No metrics, logs, distributed traces or kernel traces are analysed in a systematic way. No kernel tracing link.
- Evaluation: their lack of a simulated environment (p. 4, p. 11) is exactly what our labelled fault-injection runs give.

## To verify

- Whether a peer-reviewed version exists (possibly FSE 2024 Companion / industry track) and its venue, pages, DOI. The arXiv PDF prints only template placeholders.
- Whether the 100 hand-labelled predictions came from the eval or test split, and why only 97 appear in Table 3.
- Whether the reference root causes used for metrics were the gpt-3.5 summaries.

## Terms

- ReAct: an agent method where the LLM alternates a written "thought", a tool call ("action") and the tool's result ("observation") until it answers.
- On-call engineer (OCE): the engineer responsible for handling incidents during their shift.
- Knowledge base article (KBA): an internal document, like a runbook, that says how to diagnose and fix a type of incident.
- Troubleshooting guide (TSG): another name for a written step-by-step guide to diagnose an incident type.
- Retrieval-augmented generation (RAG): the model first fetches related documents and puts them in its prompt before answering.
- Chain of Thought (CoT): prompting the model to reason step by step before giving an answer.
- IR-CoT: chain of thought where each reasoning step triggers a new document search.
- BM25: a classic keyword-based search scoring method.
- Dense retriever: search that compares text by learned vector embeddings instead of keywords.
- Max Marginal Relevance (MMR): a search re-ranking that balances relevance with diversity of results.
- BLEU / ROUGE-L / METEOR: scores that count word or phrase overlap between a generated text and a reference text.
- BERTScore: a score of meaning similarity between two texts using BERT embeddings.
- Hallucination: a model output that states facts that are false or not supported by the input.
- Zero-shot: the model gets instructions but no worked examples in the prompt.
- Planner: in this paper, the main LLM that runs the ReAct loop and decides which tool to call.
- Human-in-the-loop: a design where a person can give data to, correct or stop the agent during its run.
