# Xpert: KQL query recommendation for incident management with LLMs

## Citation

- **APA:** Jiang, Y., Zhang, C., He, S., Yang, Z., Ma, M., Qin, S., Kang, Y., Dang, Y., Rajmohan, S., Lin, Q., & Zhang, D. (2023). Xpert: Empowering incident management with query recommendations via large language models. *arXiv preprint* arXiv:2312.11988v1 [cs.SE].
- **In-text:** (Jiang et al., 2023)
- **PDF:** `research-docs/papers/sources/xpert-2023/paper.pdf`
- **Version:** Preprint (arXiv:2312.11988v1, dated 19 Dec 2023, p. 1). The PDF has no venue line. If a published version exists, its page numbers may differ from the ones here.
- **Cite key:** jiang2023xpert

```bibtex
@article{jiang2023xpert,
  author  = {Jiang, Yuxuan and Zhang, Chaoyun and He, Shilin and Yang, Zhihao and Ma, Minghua and Qin, Si and Kang, Yu and Dang, Yingnong and Rajmohan, Saravan and Lin, Qingwei and Zhang, Dongmei},
  title   = {Xpert: Empowering Incident Management with Query Recommendations via Large Language Models},
  journal = {arXiv preprint arXiv:2312.11988},
  year    = {2023},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

Xpert is the clearest industry example of "expert knowledge = the data query an engineer runs first". It learns that knowledge implicitly from about 200k historical (incident, KQL query) pairs and has an LLM write a new query. Our blueprints make the knowledge explicit: a written procedure plus a trace tool that returns a verdict. Use it in related work (LLMs for incident management, knowledge encoding) and in the discussion (why we do not need a history of past incidents, and how to evaluate tool calls).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study + method + tool (industry, deployed) |
| Data source | Microsoft incident management system: incident tickets (title, summary, discussion) and the KQL queries engineers posted in them |
| Scope (country, system, domain) | Microsoft cloud services; incident triage and diagnosis |
| Period | Empirical study: Jan 2021 to Nov 2022 (p. 3). Pilot: about one month (p. 10) |
| Sample size (N, unit) | Study: 346,508 incidents, 712,222 KQL queries, top-30 services (p. 3). Evaluation: top-10 services, 197,666 train/retrieval + 3,000 test instances (p. 8). Pilot size not given |
| Main method | Embed incident text, retrieve similar past incidents of the same service from a Faiss vector DB, put them with their queries in an 8k-token few-shot prompt, GPT-3.5/GPT-4 writes template + full query, AST-based validator and LLM rectifier fix invalid queries |
| Evaluation (metric, baseline) | BLEU, METEOR, new Xcore metric, TableAcc, Identicality (exact match), Validity; baselines fine-tuned Bart, T5, CodeT5, CodeT5+ (220M) |
| Main finding (one line, with number) | Xpert (GPT-4) full-query exact match 29.18% vs 16.13% for fine-tuned CodeT5+ (p. 8); 17.69% vs 2.62% in the online pilot (p. 9) |

## Section-by-section notes

### Abstract
- On-call engineers (OCEs) write DSL queries (KQL) over telemetry to resolve incidents. Writing them is slow and hard (p. 1).
- Paper gives an empirical study of KQL use, the Xpert framework (historical incidents + LLM), and a new metric Xcore. Claims to be the first study of its kind and deployed in production (p. 1).

### 1. Introduction
- OCEs rely on logs, time series and traces stored in databases. They write DSL queries to pull the right data (p. 1).
- Hard because they must pick the right database, table, columns and operators. Common practice is to copy queries from troubleshooting guides (TSGs), but TSGs can be poorly organized or missing (p. 1). This is the same problem our blueprints address (knowledge that lives in documents or in heads).
- Three study findings: few queries per incident; queries are simple; queries have a long tail of templates and change much over time (pp. 1-2).
- Uses LLM few-shot learning to avoid fine-tuning and to adapt online (p. 2).
- Five contributions: study, Xpert, Xcore, offline evaluation, deployment (p. 2).

### 2. Background
- 2.1: Incident = ticket with title and summary, written by engineers or by monitors. OCEs run KQL queries on service telemetry to find scope and cause (p. 2).
- 2.2: KQL is Microsoft's query language over databases/tables/columns; teams store traces, logs, metrics in it (p. 2). A **template** is a query with concrete values replaced by typed placeholders (Fig. 1, p. 3).
- 2.3: Goal is lower time to mitigate (TTM). Two levels of output: template (skeleton) and full query (all values filled). Reason: the incident text may not contain every value, so the OCE fills the rest (p. 3).

### 3. Empirical study
- Data: 346,508 tickets, severity 0-3, top-30 services, Jan 2021 to Nov 2022, over 60% of all incidents, 712,222 queries. Only tickets with at least one KQL query were kept (p. 3). This filter means the study says nothing about incidents solved without queries.
- RQ1 frequency (Fig. 2, p. 3): over half of incidents have one query; over 90% of discussions have one query. So they target only the **first** query.
- Table 1 (p. 3): "query reaction time" from ticket creation to first query, in normalized units. Overall mean 3,197, median 216. High severity (0-2) is faster than severity 3 (median 49-130 vs 839). The P90/P95/P99 columns go down (11, 6, 2), so they must mean "90/95/99% of incidents are above this value", not the usual percentile. The text confirms: "95% of incidents have a query reaction time greater than 6 units" (p. 3). Unusual notation, not explained.
- RQ2 complexity (Fig. 3, p. 4): token count long-tailed, mean 111.90, median 63. Most queries are short.
- RQ3 diversity (Fig. 4, p. 4): top 5% of tables cover 80.9% of queries; top 5% of templates cover 46.1%. Templates shared across services below 4.75%. So knowledge is service-specific; retrieval is limited to the same service.
- Drift (Fig. 5, p. 4): each month, on average over 60% of queries use templates not seen in earlier months, even within a service (my reading of the figure: mean line about 0.5-0.65, wide std band about 0.2-0.9).

### 4. The design of Xpert
- 4.1 overview (Fig. 6, p. 6): data processor, embedding + vector DB search, prompt constructor, LLM, post-processor (validator + rectifier), OCE. The true query an OCE writes "based on our recommendations" goes back into the vector DB (p. 5).
- 4.2.1 inputs: metadata, title, summary, discussion (which includes system logs and engineer chat). Discussion is cut to 5 time units after creation, chosen so the window ends before the first query in at least 95% of incidents (p. 5). This is a leakage guard: the model should not see the answer query.
- 4.2.2 pre-processing: remove repeated text, clip long context (p. 5). Clip length not given.
- 4.3.1 retrieval: embedding model into 1,536-dim vectors, Faiss, cosine top-K, only within same service (p. 5). They cite SGPT [44] but the implementation uses OpenAI "GPT Ada Embedding" (p. 8). 1,536 dims matches Ada, so the citation looks wrong.
- 4.3.2 prompt (Fig. 7, p. 6): instruction + K retrieved (context, query) pairs + target context. Greedy fill up to 8k tokens; OpenAI API (p. 6).
- 4.4 post-processor (p. 6): validator uses the KQL compiler AST and data flow to test executability. Rectifier step 1 strips stray tokens; step 2 re-prompts the LLM with context, examples, the bad query, the error message and parts of the KQL handbook. This is a generate, check, repair loop.

### 5. Evaluation with Xcore
- Motivation: BLEU/METEOR measure word overlap only; CodeBLEU must be tailored per language; execution-based metrics are not possible because the data at incident time is often not reproducible (p. 6).
- 5.2 Syntax and semantic check V (binary): built-in syntax checker plus static type/data-flow inference. Fig. 8 (p. 7) shows a type conflict (StartTime used as datetime, then as string) and a column used after `summarize` drops it. The authors admit passing queries can still fail at runtime (p. 7).
- 5.3 Sub-component matching S: Spider-style F1 over operand sets such as (colA, where, >, 20); order-free (p. 7).
- 5.4 Output-schema matching O: infer output columns, data source and return type by data flow; F1 on columns plus binary accuracy for source and type (p. 7). How the F1 and the two binary parts are merged into one O is not stated.
- 5.5 Xcore = alpha V + beta S + gamma O with equal weights, range 0-1 (p. 7). No check against human ratings.

### 6. Offline evaluation
- RQ1 effectiveness, RQ2 post-processor, RQ3 Xcore vs NLP metrics (p. 8).
- 6.1.1 data: top-10 services, 197,666 train/val (baselines) or retrieval (LLM), 3,000 test. Test incidents are strictly later in time than training ones. One-shot offline run, no online DB updates (p. 8).
- 6.1.2 baselines: Bart, T5, CodeT5, CodeT5+ (base/220M), all fine-tuned (p. 8). No retrieval-only baseline (for example: return the nearest neighbour's query), and no zero-shot LLM.
- 6.1.4: fine-tuning on 2 A100s; Xpert is 1,929 lines C# + 2,694 lines Python (p. 8).
- 6.2 results: see Table 2 below. Average 7.41, median 6 examples fit in the prompt (p. 9).
- 6.3 post-processor: GPT-4 raw output had 71 invalid templates and 161 invalid queries (out of 3,000 each); 36 (50.70%) and 91 (56.52%) were fixed (p. 9).
- 6.4 Xcore vs BLEU/METEOR: Fig. 9 and Fig. 10 (p. 9).

### 7. Production impact
- About one month, one "representative service", GPT-4, DB updated after each incident ("Online Xpert"). Compared with CodeT5+ fine-tuned weekly ("Online CodeT5+") and frozen versions of both (p. 10).
- Average response time about 5 s (p. 10). No token or dollar cost.
- Number of pilot incidents not reported.

### 8. Discussion
- 8.1.1 success (Fig. 11, p. 10): the LLM copies region, deployment ID, operation name and time window from the ticket into the right slots; output identical to the OCE's query.
- 8.1.2 failure (Fig. 12, p. 10): ground truth needs TIMESTAMP and activityId not in the ticket, so it cannot be predicted. Xpert gives a different but plausible query on another table.
- 8.2.1 internal validity (pp. 10-11): fixed API and model versions, temperature and top_p = 0, but outputs still varied for the same request. Query extraction from free text used hand-made domain rules, iterated, invalid queries removed. Also says they chose high-severity incidents of top services "starting from the year 2022" (p. 10), which does not match the Jan 2021 start in Section 3 (p. 3) or the severity 0-3 range.
- 8.2.2 external validity (p. 11): claims easy transfer to SQL and other services; not tested.

### 9. Related work
- DSL generation: text-to-SQL (PICARD, S2SQL, ChatGPT zero-shot) (p. 11).
- LLMs for SE/incidents: Ahmed et al. root cause + mitigation with GPT; RCACopilot (uses troubleshooting guides + chain of thought); outage summarization by Jin et al. (p. 11).

### 10. Conclusion and 11. Data availability
- Restates contributions (p. 11). Data is confidential and not released (p. 11). No code release either.

## Tables and figures explained

- **Fig. 1 (p. 3, image viewed):** a 7-line query on VMNodeMeta with a leftouter join, and its template with {timespan}, {string}, {int} placeholders.
- **Fig. 2 (p. 3, image viewed):** about 57% of incidents have 1 query, about 20% have 2; about 92% of discussions have 1 query. So "the first query" covers the common case, but roughly 4 in 10 incidents need more than one query, and Xpert only addresses the first.
- **Table 1 (p. 3):** see Section 3. Key meaning: the gap between ticket and first query is long in normalized units, so a recommendation at ticket time could save the OCE real time. But time units are hidden, so we cannot tell if this is minutes or hours.
- **Fig. 3 (p. 4, image viewed):** density peak near 40-50 tokens, median 63, mean 111.90. The long tail means some queries are much longer than typical.
- **Fig. 4 (p. 4, image viewed):** table coverage climbs from 80.9% at 5% to near 99% at 50%; template coverage from 46.1% to about 77%. Tables are reused much more than full query shapes.
- **Fig. 5 (p. 4, image viewed):** novel-template ratio stays about 0.5-0.65 for 22 months, with a std band from about 0.2 to 0.9. Drift is high and also varies a lot between services.
- **Fig. 6, Fig. 7 (p. 6, images viewed):** architecture and prompt layout, as described above.
- **Fig. 8 (p. 7, viewed in text):** semantic check example.
- **Table 2 (p. 8, image viewed):** main offline result, scores in percent.
  - Full query, Xpert GPT-4 vs best baseline CodeT5+: Xcore 64.2 vs 60.75 (+3.5 points), TableAcc 57.56 vs 55.53 (+2.0), Identicality 29.18 vs 16.13 (+13.1, about 1.8x), Validity 86.34 vs 80.37 (+6.0).
  - Template: Xcore 62.40 vs 61.38 (+1.0 only), TableAcc 48.81 vs 48.58 (+0.2 only), Identicality 35.46 vs 20.00.
  - Meaning: the only large gain is exact match. On structural quality (Xcore) and picking the right table, a 220M fine-tuned model is almost as good as GPT-4. Xpert GPT-3.5 is below CodeT5+ on template METEOR, Xcore and TableAcc. With one test split, no repeats and no confidence intervals, gaps of 0.2-1 points are not clearly real.
  - Even the best system picks the right table only 57.56% of the time and writes the exact query 29.18% of the time. So 7 in 10 suggestions still need editing.
  - Bart template BLEU 2.91 with Validity 75.23 is odd and not discussed.
- **Table 3 (p. 9, image viewed):** only the invalid subset (71 templates, 161 queries). Before values for Validity and Identicality are 0 by construction. Xcore rises 11.63 to 35.99 (templates) and 11.19 to 35.93 (queries). But full-query BLEU drops 30.52 to 27.88 and METEOR 47.77 to 46.14; the text says the post-processor "significantly improves the quality ... across various metrics" and skips these drops. Overall effect on all 3,000: 91 fixed queries is about 3% of the test set.
- **Fig. 9 (p. 9, image viewed):** on all samples Xcore has a big peak at 100 and a cluster near 30-40; BLEU has a peak near 0-10. For samples with Xcore < 30, BLEU and METEOR are spread over 0-100. Meaning: lexical scores do not flag broken queries. It shows Xcore differs from BLEU, not that Xcore is correct.
- **Fig. 10 (p. 9, image viewed):** generated query with wrong table (JobErrors vs Errors), flipped `<`/`>=` and `!=`/`==`, invalid `=`, different summarize. BLEU 75.67, METEOR 87.02, Xcore 3.54. One hand-picked example.
- **Table 4 (p. 9, image viewed):** pilot. Full query: Xpert online Xcore 72.96 and Identicality 17.69 vs CodeT5+ online 65.43 and 2.62. Online vs offline Xpert: Identicality 11.14 to 17.69 (full), 14.19 to 18.12 (template). But template Xcore: CodeT5+ is higher than Xpert both offline (58.5 vs 55.63) and online (58.79 vs 58.74). The text says Xpert "significantly outperform[s] CodeT5+ in terms of Xcore and Identicality" (p. 10), which is not true for template Xcore. Also CodeT5+ Identicality is exactly the same online and offline (10.04, 2.62), so weekly fine-tuning changed nothing on exact match; not discussed.
- **Fig. 11, Fig. 12 (p. 10, images viewed):** success and failure cases above.

## Key findings to cite (with page numbers)

- 346,508 incidents and 712,222 KQL queries from the top-30 services, Jan 2021 to Nov 2022 (p. 3).
- Over half of incidents have one KQL query; over 90% of discussions have one (p. 3).
- Median query length 63 tokens, mean 111.90 (p. 4).
- Top 5% of tables cover 80.9% of queries; top 5% of templates cover 46.1% (p. 4).
- Less than 4.75% of templates are shared across services (p. 4).
- Over 60% of monthly queries use templates not seen before, even within one service (p. 4).
- Xpert GPT-4 full-query Identicality 29.18% vs 16.13% for fine-tuned CodeT5+; Xcore 64.2 vs 60.75 (p. 8).
- Mean 7.41 and median 6 retrieved examples fit in the 8k prompt (p. 9).
- Post-processor fixed 50.70% of invalid templates and 56.52% of invalid queries (p. 9).
- Online pilot: full-query Identicality 17.69% (Xpert) vs 2.62% (CodeT5+); response about 5 s (pp. 9-10).
- Temperature and top_p = 0 still gave different answers for the same request (p. 10).

## Quotable sentences

> "engineers often resort to finding suitable queries in existing troubleshooting guides (TSGs) to expedite the process" (p. 1)

> "this approach relies heavily on the documentation ability of engineering teams, and OCEs may struggle to find the relevant queries if the TSGs are poorly organized or non-existent." (p. 1)

> "query templates are rarely shared between services, with the percentage of shared templates being lower than 4.75%." (p. 4)

> "Despite these configurations, we observed occasional differences in the LLM response even for the same request." (p. 10)

> "crucial information, such as TIMESTAMP and activityId, is absent from the incident context, rendering it impossible to predict these elements accurately." (p. 10)

## Methodology weaknesses and things glossed over

- **Ground truth is "the first query an OCE wrote", not "the right query".** Nobody checks that the query helped find the cause. TTM is named as the goal (p. 3) but never measured. A query can match the OCE's and still be useless, or differ and be better.
- **Online ground truth may be anchored on Xpert's own output.** The true queries are "crafted by OCE based on our recommendations" (p. 5). If OCEs copy the suggestion, online Identicality is inflated. Table 4's online gain may partly measure this. Not discussed.
- **Xcore is not validated.** No human rating study, equal weights chosen by assertion (p. 7), only one example (Fig. 10). How O merges F1 and two binary parts is not specified.
- **No repeats, no confidence intervals, no significance tests**, even though the authors saw non-deterministic outputs at temperature 0 (p. 10). Several gaps in Table 2 are under 1 point.
- **Missing baselines:** no nearest-neighbour copy baseline (return the most similar past incident's query) and no zero-shot LLM. Given 46.1% template coverage by the top 5% and strong service isolation, a simple retrieval baseline may do well. So we cannot tell how much the LLM adds over retrieval.
- **Text overclaims Tables 3 and 4** (BLEU/METEOR drops after post-processing; CodeT5+ higher template Xcore in pilot).
- **Pilot is small and vague:** one service, about one month, N not given (p. 10).
- **Dataset description is inconsistent:** top-30 services 2021-2022 (p. 3) vs top-10 for evaluation (p. 8) vs "high severity ... starting from the year 2022" (p. 10).
- **Query extraction by hand-made rules** from free text, with no reported precision/recall (p. 11).
- **Leakage guard depends on a 5-unit window** that covers 95% of incidents; for the other ~5% the discussion may already contain the answer query (p. 5). Retrieval DB vs test overlap (near-duplicate tickets from the same monitor) is not checked.
- **No cost reported** (tokens, dollars per incident), only 5 s latency.
- **Not reproducible:** data confidential, no code (p. 11). Embedding citation [44] does not match the Ada model used (pp. 5, 8). Table 1 percentile notation is non-standard.
- The tool recommends a query; it does not run it, read results, or reach a diagnosis. It is one step of RCA, not RCA.

## Open questions the paper leaves

- Does a recommended query actually shorten time to mitigate? — Not with our data (we have no human OCEs), but our end-to-end agent runs measure whether the selected tool leads to the right root cause, which is the closer outcome.
- How much does the LLM add over plain retrieval of the nearest past query? — We can ask the same of our selector (does it beat a simple nearest-blueprint or keyword baseline?). We should include such a baseline.
- What happens for a new incident type with no history? — Our blueprints are written once from the mechanism, so they work without past incidents. Our held-out test set and the industry case speak to this.
- Is Xcore aligned with what engineers find useful? — Open; we do not use Xcore.
- How to handle the 40%+ of incidents needing more than one query? — Our agent runs multi-step procedures, so it covers the multi-query case by design.

## How we can use it

- **Related-work sentence (draft):** "Xpert (Jiang et al., 2023) encodes on-call expertise implicitly, by retrieving past incidents of the same service and having an LLM write the first KQL telemetry query; it needs about 200k historical incident-query pairs and stops before diagnosis. Our blueprints instead state the diagnosis procedure explicitly and pair it with kernel-trace tools that return a verdict, so they apply to problems with no incident history."
- **How expert knowledge is encoded, theirs vs ours:**
  - Xpert: knowledge = (incident text, first query) pairs mined from tickets; implicit, service-specific (< 4.75% shared, p. 4), drifting (> 60% new templates per month, p. 4); refreshed by adding new pairs to a vector DB. The output is "what data to pull", with no decision rule and no verdict.
  - Ours: knowledge = written blueprint (root cause, mechanism, signal, decision rule, procedure, evidence, limits) plus a fixed analysis tool. The tool is closer to a "template" in Xpert's sense (fixed skeleton), and the agent fills in arguments (process, time window), like Xpert's "full query". Our tools also interpret the result (verdict line); Xpert's queries do not.
  - Their failure case (Fig. 12) shows the limit of pure text-to-query: if a value is not in the ticket, it cannot be guessed. Our tools read the trace directly and so do not depend on the ticket text.
- **Data/modality:** Xpert works on ticket text as input and KQL over logs, metrics and app traces as output (p. 2). No kernel traces. Ours: LTTng kernel traces as the main evidence.
- **Method to borrow:**
  - The generate, validate, repair loop (AST check then LLM fix with the error message, p. 6) is a good pattern for our agent's tool calls (check arguments before running a tool; on error, feed the message back).
  - Xcore's idea of structural evaluation: we could score agent tool calls by (valid call?, right tool?, right arguments?) instead of free-text similarity.
  - Strict time-based split (test after train, p. 8) as a leakage example; our frozen dev/test protocol is stronger (held-out problems, not only later runs).
  - Report the same "fit" statistic: how many blueprints/tools cover most runs (like their top-K coverage, Fig. 4).
- **Compare with our results:** their best exact match is 29.18% offline and 17.69% online (pp. 8-9); table accuracy 57.56%. These are "suggestion quality" numbers, not RCA accuracy, so do not compare directly with our root-cause accuracy. We can say that query/tool choice alone is a weak link in prior work and that our tools-only sweep measures the tool step separately.
- **Reviewer threats this paper raises against us:**
  - "Expert knowledge is service-specific and drifts" (p. 4): are our blueprints tied to Sock Shop/Train Ticket? Answer with cross-app results, controlled programs and the industry case.
  - "Why hand-write blueprints when they can be mined from incident history?" Answer: no history for new problems; kernel-level root causes rarely appear in tickets; blueprints carry a decision rule, not only a data pull.
  - "Is your evaluation leak-free?" Xpert uses time split; we must show our held-out set and that blueprint authors did not tune on test runs.
  - "Non-determinism": they saw it at temperature 0 (p. 10); we should report repeats.
  - "Cost": they report only latency; we report cost, which is a strength.
- **Weakness or reviewer comment of ours it helps fix:** To verify against PLAN.md ids (none checked in this reading).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: Xpert is about getting the right telemetry slice (logs, metrics, traces in Kusto) at incident start. This is the data-retrieval step that our blueprint tools perform on kernel traces.
- Agentic RCA: Xpert is a single-shot LLM + retrieval system, not an agent. It does not run the query or reason about results. Our agent goes further (runs tools, reads verdicts, decides).
- Kernel tracing: no direct link. The paper never uses kernel or OS-level data.

## To verify

- Whether a peer-reviewed version exists (venue, pages, DOI). The PDF only shows the arXiv id 2312.11988v1 (p. 1). Do not cite a venue until checked.
- PLAN.md weakness ids that this paper supports.
- Exact embedding model (citation [44] is SGPT, text says GPT Ada Embedding) (pp. 5, 8).

## Terms

- KQL (Kusto Query Language): Microsoft's query language for searching large tables of logs, metrics and traces.
- DSL (domain-specific language): a small language made for one kind of task, like SQL for databases or PromQL for Prometheus.
- OCE (on-call engineer): the engineer on duty who must respond when an incident ticket arrives.
- TSG (troubleshooting guide): a team document with steps and queries to diagnose known problems.
- TTM (time to mitigate): time from incident start until its impact is stopped.
- Query template: a query with concrete values (times, names, numbers) replaced by typed placeholders.
- In-context learning (ICL) / few-shot prompting: giving an LLM a few solved examples inside the prompt instead of training it.
- Vector database (Faiss): a store of embedding vectors that can quickly find the most similar items.
- Embedding: a list of numbers that represents a text so that similar texts get close vectors.
- Cosine similarity: a score of how close two vectors point in the same direction.
- AST (abstract syntax tree): a tree form of code that a compiler builds to check structure and meaning.
- Static analysis: checking code by reading it, without running it.
- BLEU / METEOR: scores that count word overlap between generated text and a reference text.
- Xcore: the paper's metric for a query, the average of validity, sub-component F1 and output-schema match.
- F1 score: one number that balances precision (how much of the output is right) and recall (how much of the answer is found).
- Identicality: share of generated queries that are exactly the same as the engineer's query.
- Data drift: when the data a system sees changes over time, so old examples fit less well.
- CodeT5 / CodeT5+: small (220M parameter) open models for code, here fine-tuned as baselines.
