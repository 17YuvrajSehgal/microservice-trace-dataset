# OpenRCA: Can Large Language Models Locate the Root Cause of Software Failures?

## Citation

- **APA:** Xu, J., Zhang, Q., Zhong, Z., He, S., Zhang, C., Lin, Q., Pei, D., He, P., Zhang, D., & Zhang, Q. (2025). OpenRCA: Can large language models locate the root cause of software failures? *International Conference on Learning Representations (ICLR 2025)*. (DOI / URL: to verify)
- **In-text:** (Xu et al., 2025)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/13411_OpenRCA_Can_Large_Langua.pdf`
- **Version:** Published conference paper. Every page header says "Published as a conference paper at ICLR 2025" (p. 1). ICLR has no proceedings page numbers, so page numbers below are PDF pages 1-29. The file name ("13411_...") suggests it is the OpenReview camera-ready (to verify).
- **Cite key:** xu2025openrca

```bibtex
@inproceedings{xu2025openrca,
  author    = {Xu, Junjielong and Zhang, Qinan and Zhong, Zhiqing and He, Shilin and Zhang, Chaoyun and Lin, Qingwei and Pei, Dan and He, Pinjia and Zhang, Dongmei and Zhang, Qi},
  title     = {{OpenRCA}: Can Large Language Models Locate the Root Cause of Software Failures?},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2025},
  url       = {}
}
```

## Why it matters for our paper (2–4 lines)

OpenRCA is the most cited public benchmark for LLM-based RCA. It is the obvious "related work" and "why not evaluate on OpenRCA?" reference. Its RCA-agent (controller + Python code executor) is the closest baseline design to our agent, but it carries only two generic rules of diagnosis, no per-problem expert procedure. Its very low scores (11.34% best, p. 1) are a strong motivation for encoding expert knowledge as blueprints. It uses metrics, logs and app traces only. No kernel traces. Used in: intro (motivation), related work, discussion (why our numbers are not comparable to theirs).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Benchmark (dataset + evaluation framework) + a baseline agent |
| Data source | Three systems from the AIOps Challenge series (Telecom, Bank, Market), re-cleaned (p. 4) |
| Scope (country, system, domain) | Distributed enterprise software: telecom database system, banking system, online market (microservice, Kubernetes-style pods/nodes) (p. 14) |
| Period | Failures from 2021-2022 (example dates March 2021 and March 2022, pp. 2, 4, 9) |
| Sample size (N, unit) | 335 failure cases, 68.5 GB telemetry, 523M lines (p. 4, Table 1) |
| Main method | LLM given a natural-language query + telemetry; output JSON with root cause component / time / reason. Three methods: balanced sampling, oracle sampling (both long prompts, about 100K tokens), RCA-agent (controller + code executor) (pp. 5-6) |
| Evaluation (metric, baseline) | Strict accuracy: 1 if all required elements are right, else 0. Also "Partial" (at least one element right). 6 LLMs. Random-guess per element in App. D (pp. 3, 7, 29) |
| Main finding (one line, with number) | Best result is Claude 3.5 + RCA-agent at 11.34% fully correct; no method solves any 3-element ("Hard") query (pp. 7, 8) |

## Section-by-section notes

### Abstract
- Benchmark: 335 failures, three enterprise systems, over 68 GB of logs, metrics, traces (p. 1).
- Task: given a failure query and telemetry, find the root cause. Needs understanding of dependencies and reasoning over long, mixed data (p. 1).
- Headline: best model, Claude 3.5 with their RCA-agent, solves only 11.34% of cases (p. 1).

### 1. Introduction
- Motivation: LLM work in software engineering focuses on code generation; post-deployment work (on-call, incidents) is ignored (p. 1).
- Prior RCA uses causal discovery, dependency graphs, neural networks; still hard because of system complexity and heterogeneous data (p. 1).
- Claude 3.5 gets 5.37% with oracle telemetry, 3.88% with balanced sampling (p. 2).
- RCA-agent moves data analysis into Python so the model does not have to read raw telemetry. Claude 3.5 reaches 11.34% (p. 2).

### 2. OpenRCA
**2.1 Preliminaries.** A root cause = originating component + start time + failure reason. Failures spread through service calls and shared hosts (p. 2). Telemetry = metrics (KPI time series), traces (call graphs), logs (text with levels) (p. 3).

**2.2 Features.** Claims: real-world failures (not synthetic), goal-driven task, large heterogeneous data, broad LLM assessment, updatable to avoid contamination (p. 3). Failure patterns: CPU/memory/network at container/node/service level (Table 5, p. 14).

**2.3 Task formulation.** Seven tasks = every non-empty subset of {component, time, reason} (p. 3). Scoring: 1 point only if all required elements match, else 0. To avoid text-matching problems, all possible components and reasons are listed in the prompt (p. 3). So the task is a multiple-choice selection, not free-text diagnosis.

**2.4 Dataset construction (Fig. 3, p. 4).**
- Stage 1, system selection: dropped systems without root-cause labels or with metrics only. Kept 3 systems, 1,753 failure records (p. 4).
- Stage 2, balancing: datasets differed up to 100-fold in size, so larger ones were downsampled. 412 records left (p. 4). How they chose which records to drop is not described.
- Stage 3, calibration: names unified; three engineers checked that each label is visible in telemetry. Removed if no root cause visible, telemetry missing, or telemetry disagrees with the label. 335 records left (p. 4). Text says "each containing about 20GB" (p. 4); this means each of the three datasets, per Table 1.
- Stage 4, query synthesis (p. 5): one of 7 goals chosen at random per record, plus the 30-minute window and the number of failures, fed to GPT-4 to write the query, then checked by humans. Note: the query gives the number of failures, which is a hint real on-call engineers do not get.

### 3. RCA-agent
- Problem: telemetry is too large for context; chunking is costly and loses the global view; sampling loses information; telemetry is mostly numbers and IDs that LLMs handle poorly (p. 5).
- Design (Fig. 4, p. 5): Controller (plans, reads results, decides next step) + Executor (LLM writes Python, stateful IPython kernel runs it). Executor retries using the error stack.
- The only domain guidance: workflow "anomaly detection -> fault identification -> root cause localization" and analysis order "metric -> trace -> log" (p. 5). The directory structure and data schema are injected into the prompt.
- Limit, stated by authors: success depends on the model's ability to recover from code errors (p. 6).

### 4. Experimental setup
**4.1 Sampling-based methods (p. 6).**
- All telemetry downsampled to one value per minute (first value in each minute). Time answers then count as correct within one minute.
- Oracle sampling: only the "golden" KPIs that engineers marked as useful during construction. Cuts KPIs 95%, from 1263 to 53 (p. 6). Authors admit this is unrealistic; it is an upper bound for sampling.
- Balanced sampling: stratified random pick of one KPI type per metric file until 53 KPIs. Run 3 times, median reported, "low variation of 1%" (p. 6).
- Both prompts are about 100K tokens (GPT-4o tokenizer) (p. 6).

**4.2 Models.** Six models with 128K+ context: Claude 3.5 Sonnet, GPT-4o, Gemini 1.5 Pro, Mistral Large 2, Command R+, Llama 3.1 Instruct (70B) (p. 6, p. 25 Table 7).

### 5. Experimental result
- Proprietary models beat open models; agent beats sampling; oracle beats balanced (p. 6). The last point is not uniform (see Table 2 notes).
- Accuracy follows system complexity: Telecom (smallest, fewest root-cause types, no fault tolerance) is easiest (p. 7, Fig. 5).
- More required elements = much lower accuracy. Hard (3-element) queries: 0.00 for every model and method (p. 7, Table 3).
- Reasoning length: about half of runs finish within 10 steps; accuracy is higher above 10 steps. Authors call models "lazy" (p. 8, Fig. 6). Claude's few runs under 5 steps reach about 20% accuracy because those were the simplest cases (p. 8).
- Error tolerance: Gemini is best with sampling but worst as an agent. In runs with failed code executions, Gemini drops 68.4%, Claude and GPT about 16-18% (p. 8, Table 4).

### 6. Case study (Fig. 7, pp. 8-9)
- Bank case, query asks only for the component. Agent: P95 thresholds on all KPIs, filters isolated spikes, finds Mysql01, Mysql02, Tomcat01, uses traces (Tomcat01 self-calls at the end of the most common chain), then logs, concludes Tomcat01 with "network packet loss" (p. 8).
- Ground truth reason is "network latency" (p. 9, Fig. 7). The reason is wrong but is "ignored" because the query only asked for the component. So the showcase case is only half right. The paper calls it "correct" (p. 8).

### 7. Related work
- LLMs in SE mostly cover coding, testing, logging, debugging. Post-deployment LLM work (Ahmed et al. 2023 ICSE; Chen et al. 2024 EuroSys RCACopilot) uses LLMs as summarizers, on proprietary data with manual evaluation (p. 9).
- Classic RCA goals depend on the data: metrics -> component or reason; logs -> relevant log lines; traces -> faulty operation. Existing multi-source datasets (Li et al. 2022c, Eadro, Nezha) each have a single goal (p. 9).

### 8. Discussion
- Limitations (p. 9): (1) only distributed systems, no monoliths; (2) queries are synthetic, not real reports; (3) the agent needs strong error tolerance.
- Conclusion (p. 10): benchmark exposes current limits of LLMs for post-deployment tasks.
- Ethics (p. 10): data CC BY-NC 4.0 from AIOps Challenge; the agent should not run in production without safety assessment.

### Appendix A. Benchmark details
- Table 5 (p. 14): Telecom = os/pod/db components, cpu/net/db faults, trace + metric only (no logs). Bank = pods, cpu/mem/io/net/jvm faults, all three types. Market = node/pod/service, cpu/mem/io/net/process faults, all three types.
- A.2 systems (p. 14): Telecom has 22 VMs, 8 pods, 13 DB services, 12 Redis; 5 failure causes. Bank has 14 pods, 6 services, with replicas (fault tolerance); 8 causes. Market has 6 nodes, 40 pods, 10 services, 4 pods per service; 15 causes; all pods of a service failing = service-level failure. All timestamps are UTC+8 (p. 14).
- A.3 telemetry (pp. 14-17): all CSV. Metrics = (timestamp, cmdb_id, kpi_name, value). Traces = (timestamp, cmdb_id, parent_id, span_id, trace_id, duration). Logs = (log_id, timestamp, cmdb_id, log_name, value); the examples are JVM GC (CMS) logs. Metrics are at minute-level granularity in the example (p. 15).
- A.4 (p. 17): explains the goal-driven idea, e.g. an engineer who only wants to move traffic needs only the component.
- A.5 calibration (pp. 17-18): three SREs with 3+ years of RCA experience. Took telemetry of the root-cause component 30 min before and after the labelled time; plotted type-related KPIs (CPU, memory, network, disk); anomaly = outside mean ± 3 std. If those KPIs show nothing, they used golden signals (rr, sr, mrt) plus logs and traces. Records removed if the root-cause component itself shows no clear anomaly, or if the labelled time is not the first point of the anomaly. Disagreement on 8 of 412 cases (under 2%), resolved by discussion (p. 17).
- A.6 (pp. 19-20): GPT-4o query-synthesis prompt and the 7 task specs. Input in every task = time range + number of failures.
- A.7 (p. 21): answer JSON format. Extra fields not asked for are ignored. Candidate lists of components and reasons are in every prompt.

### Appendix B. RCA-agent details
- B.1 (p. 22): claims scalability, clarity, efficiency, and "Generalizability: RCA-agent does not require domain-specific knowledge beyond its telemetry schema" (p. 22).
- B.2 (pp. 22-23): Controller prompt: follow "preprocess -> anomaly detection -> fault identification -> root cause localization"; no code in controller output; JSON with analysis / completed / instruction; atomic instructions. Executor prompt: write Python for an IPython kernel, reuse variables. Summary prompt forces the final answer to come from the candidate lists. Prompts are truncated with "..." in the paper, so the full rules are not shown.
- B.3 (pp. 23-24): background prompt = data schema + possible reasons + possible components. Also given to the sampling methods.

### Appendix C. Experimental setup
- C.1 (p. 25): No RAG, because telemetry has no natural retrieval keys. No chain-of-thought, because CoT scored lower (Table 6). Open models via Mistral, Cohere, Together.AI APIs. Because of tokenizer differences, they removed interdependent KPIs for open models while keeping the KPI count. Llama 3.1 70B used because 405B did not support 128K on Together.AI (p. 25).
- C.2 (pp. 26-27): sampling prompts. They contain a strong heuristic: "the component at the downstream end of the call chain being the root cause component" and "Typically, the number of failures occurring within half an hour does not exceed three" (p. 26).
- C.3 (pp. 27-29): CoT case. GPT-4o with CoT blames "frontend" because it has the largest latency; without CoT it correctly says productcatalogservice. Authors think CoT makes the model fix on the first obvious anomaly.

### Appendix D. Supplementary analysis (p. 29)
- Random-guess accuracy per element: reason 11.06%, component 4.92%, time 3.33% (1/30, 30-minute window).
- Delta over random (Table 8): reason is the hardest element (smallest gain). Claude agent: reason +8.61, component +13.08, time +10.90 points. Llama agent is below random on all three (-3.53, -1.57, -0.82).

## Tables and figures explained

All figures and tables with results were viewed as page images (pp. 2, 4, 7, 8, 9, 18).

- **Table 1 (p. 4).** Telecom 51 cases, 15 components, 5 reasons, 17.6 GB. Bank 136 cases, 14 components, 8 reasons, 26.4 GB. Market 148 cases, 44 components, 15 reasons, 24.5 GB. Total 335 cases, 73 components, 28 reasons, 68.5 GB, 523M lines. Meaning: per case this is about 200 MB of telemetry, far beyond any context window. Market has the largest answer space (44 x 15), so it is the hardest multiple-choice problem.
- **Figure 2 (p. 4).** Donut chart of bytes per data type split by dataset. Traces: Telecom 38.4%, Bank 49.4%, Market 12.1%. Metrics: Telecom 21.1%, Bank 15.4%, Market 63.4%. Logs: Telecom 0.0%, Bank 17.8%, Market 82.2%. (My reading of the rings from the image; the labels are small.) Meaning: the three systems have very different modality mixes; Telecom has no logs at all.
- **Figure 3 (p. 4).** Funnel 1,753 -> 412 -> 335 -> 335 records. 81% of records removed in total; most by balancing (1,753 -> 412), then 77 (19% of 412) by calibration.
- **Table 2 (p. 7).** Strict accuracy (Correct) and Partial, in %.
  - Balanced: Claude 3.88, GPT-4o 3.28, Gemini 6.27, Mistral 3.58, Command R+ 4.18, Llama 2.99.
  - Oracle: Claude 5.37, GPT-4o 6.27, Gemini 7.16, Mistral 4.48, Command R+ 4.78, Llama 3.88.
  - RCA-agent: Claude 11.34, GPT-4o 8.96, Gemini 2.69, Llama 3.28; Mistral and Command R+ not run ("budget constraints").
  - Meaning: 11.34% of 335 is about 38 cases. 3.88% is about 13 cases. Differences of one point are about 3 cases, so most gaps between models in the sampling columns are a handful of cases and likely within noise (no confidence intervals). The agent roughly doubles Claude (5.37 -> 11.34) and helps GPT (6.27 -> 8.96), but hurts Gemini (7.16 -> 2.69) and Llama (3.88 -> 3.28). So "agent beats sampling" is true for only two of four models. Partial scores barely change for Claude with the agent (17.61 -> 17.31), so the agent mostly turns partly right answers into fully right ones rather than finding new ones.
- **Figure 5 (p. 7).** Per-system accuracy for Claude, GPT-4o, Llama. Telecom highest in oracle and agent (Claude agent about 16% on Telecom, about 14-15% on Bank, about 4% on Market; GPT-4o oracle about 15.5% on Telecom; values read from bars). In balanced sampling Telecom is not clearly highest for Claude (Bank about 6% vs Telecom about 4%), so the claim "all models achieve higher accuracy on Telecom" (p. 7) does not hold in every panel. Telecom has only 51 cases, so one case is 2 points.
- **Table 3 (p. 7).** Easy / Mid / Hard accuracy. Claude agent 16.78 / 9.09 / 0.00; GPT agent 13.42 / 6.99 / 0.00; Llama agent 6.71 / 0.70 / 0.00. Oracle rows similar but lower. Meaning: even on 1-element tasks the best model is right about 1 in 6 times. Hard tasks are never solved. Strict all-or-nothing scoring makes multi-element tasks multiply the error rates.
- **Figure 6 (p. 8).** Left: share of runs by number of reasoning steps; about 50-54% of runs in the 6-10 bucket, very few in 1-5. Right: accuracy for 1-10 vs 11-25 steps; Claude about 10.5% -> 12.3%, GPT about 8.7% -> 9.6%, Llama about 3.2% -> 3.4%. Meaning: the gain from longer reasoning is small (1-2 points), and it is correlation, not cause. Harder cases might simply take more steps, or easy cases might be short. The "lazy" claim is a hypothesis, not tested.
- **Table 4 (p. 8).** Accuracy on runs that had at least one failed code execution: Claude 9.31 (drop 17.90%), GPT 7.56 (15.63%), Gemini 0.85 (68.40%), Llama 3.18 (18.04%). The drop is a relative change versus Table 2. Checks: Claude (11.34-9.31)/11.34 = 17.9%, GPT (8.96-7.56)/8.96 = 15.6%, Gemini 68.4%; all match. Llama (3.28-3.18)/3.28 = 3.0%, not 18.04%. The Llama number in the table looks wrong. Also, the text swaps Claude and GPT ("Claude and GPT exhibit only minimal declines of 15.6% and 17.9%", p. 8).
- **Figure 7 (p. 9).** Case study; see Section 6 notes. Predicted reason "network packet loss" vs ground truth "network latency".
- **Figures 10-12 (p. 18).** Calibration plots: a KPI around the labelled time with percentile and 3-std lines. Fig. 10 and 12 kept (spike starts at the labelled time). Fig. 11 removed (spike starts later than the label). Meaning: the label check is visual and KPI-based. Records where the cause is not visible in metrics of the root-cause component were dropped, so the benchmark is biased toward faults that show up clearly in metrics.
- **Table 6 (p. 25).** GPT-4o, 3 tries: Original vs CoT. Balanced median 3.58 vs 2.99; Oracle median 6.27 vs 5.37. The gap is 0.6-0.9 points, about 2-3 cases out of 335. Note: the median of balanced Original is 3.58, but Table 2 reports GPT-4o balanced as 3.28. Inconsistent.
- **Table 7 (p. 25).** Model checkpoints, e.g. claude-3-5-sonnet-20240620, gpt-4o-20240513, gemini-1.5-pro-exp-0801.
- **Table 8 (p. 29).** Per-element partial accuracy and delta over random; see Appendix D notes.

## Key findings to cite (with page numbers)

- OpenRCA has 335 failure cases from three enterprise systems with 68.5 GB telemetry (523M lines) (p. 4, Table 1).
- Best result: Claude 3.5 Sonnet with RCA-agent, 11.34% fully correct (p. 7, Table 2).
- With oracle-selected KPIs and long-context prompting, the best model reaches only 7.16% (Gemini) (p. 7, Table 2).
- No model or method solves any query that requires all three elements (component, time, reason) (p. 7, Table 3).
- Failure reason is the hardest element; gains over random guessing are smallest for reason (p. 29, Table 8).
- Agent performance depends on recovering from code errors; Gemini loses 68.4% of its accuracy on runs with failed executions (p. 8, Table 4).
- Engineers agreed on label validity for all but 8 of 412 cases (p. 17).
- Chain-of-thought prompting lowered accuracy slightly for GPT-4o (p. 25, Table 6).

## Quotable sentences

> "Even with the specially designed RCA-agent, the best-performing model, Claude 3.5, solved only 11.34% failure cases." (p. 1)

> "RCA-agent does not require domain-specific knowledge beyond its telemetry schema. Instead, it only follows two general guidelines of root cause diagnosis." (p. 22)

> "To avoid evaluation errors caused by differences in textual expressions from LLM generation and ground truth, all possible failure reasons and originating components are provided in the prompt beforehand." (p. 3)

> "we hypothesize that current LLMs might be “lazy” in reasoning." (p. 8)

> "enhancing the scalability of language models for handling massive telemetry necessitates stronger error tolerance during reasoning." (p. 8)

## Methodology weaknesses and things glossed over

- **Single run for the agent, no variance reported.** Only balanced sampling was repeated 3 times (p. 6). The agent results, the headline numbers, appear to be one run each. With 335 cases, 1 point is about 3 cases, so many model comparisons are inside noise. No confidence intervals anywhere.
- **Multiple-choice, not open diagnosis.** All candidate components and reasons are in the prompt (p. 3, p. 21). The number of failures is also given in the query (p. 5). This makes the task easier than real RCA and the "reason" is a label pick, not an explanation of mechanism.
- **Showcase case is half wrong.** The Fig. 7 case predicts "packet loss" while the truth is "latency" (p. 9). It counts as correct only because the query asked for the component.
- **Arithmetic errors.** Table 4 Llama drop (18.04%) does not match its own numbers (about 3%). Text swaps Claude/GPT drops (p. 8). Table 6 GPT-4o balanced median (3.58) differs from Table 2 (3.28) (pp. 7, 25).
- **"Agent beats sampling" is overstated.** True for Claude and GPT, false for Gemini and Llama (p. 7).
- **Calibration bias.** Cases kept only if the root-cause component shows a clear metric anomaly starting at the labelled time (p. 17). Faults that are only visible in logs, traces or below the metric level were removed. The benchmark is therefore metric-friendly by construction.
- **Oracle KPIs come from the same engineers who validated labels** (p. 6). That is fine as an upper bound, but it is leaked ground truth.
- **Balancing step is vague.** 1,753 -> 412 by "downsampling" with no rule given (p. 4). Which failure types were dropped could change difficulty.
- **Random baseline may be wrong.** Random guess for components uses unique labelled components (15, 14, 44) (p. 29), but the candidate list in the prompt may be larger (Telecom has 22 OSes + 8 pods + 13 DBs as possible components, p. 14). Also the 1-minute time tolerance is stated for sampling methods; it is not clear whether the agent gets the same tolerance (p. 6, p. 25).
- **No cost or token reporting.** No tokens, dollars, time per case, or number of steps cost, even though "budget constraints" stopped two models (p. 7).
- **Prompts are truncated** with "..." (pp. 19, 22-23); the full rules live only in the code repo.
- **Data contamination not checked.** AIOps Challenge data has been public since 2018-2022; models may have seen it. Only a promise to update the benchmark (p. 3).
- **"Lazy reasoning" is a correlation** from Fig. 6 with small gaps (p. 8); no controlled test (e.g. forcing more steps).
- **No classic RCA baseline** (e.g. MicroRank, Nezha, Eadro) is run, so we do not know whether LLMs beat non-LLM methods on this benchmark.

## Open questions the paper leaves

- Does giving the agent expert, problem-specific procedures (SOPs, runbooks) close the gap from 11%? — Yes, our blueprint vs no-blueprint ablation answers this directly for our problem set.
- Which modality matters most for which fault type? Not tested; no modality ablation. — Our dataset has per-modality data incl. kernel traces; we can speak to it.
- Can the agent explain the mechanism, not only pick a label? — Our blueprints have a mechanism and evidence section; we could score evidence, not just the label.
- How stable are agent results across repeated runs? — We can report repeats and variance.
- Do faults below the metric level (scheduling, locks, I/O waits) become solvable with kernel traces? — Core to our work.
- How do classic RCA methods score on OpenRCA? — Not for us.

## How we can use it

- **Related-work sentence (draft):** "OpenRCA (Xu et al., 2025) benchmarks LLMs on 335 failures from three enterprise systems using metrics, logs and traces; even with a code-executing agent, the best model solves only 11.34% of cases. Its agent follows two generic diagnosis rules and no problem-specific procedure. We instead give the agent written, per-problem blueprints and use kernel traces."
- **Method to borrow:**
  - Controller / executor split with a stateful Python kernel is close to our tool-based agent; cite as the prior design.
  - Element-wise scoring with a random-guess delta (App. D, p. 29) is a cheap, honest way to show we beat chance. We can compute random baselines for our blueprint selector (1 / number of blueprints) and for root-cause labels.
  - Report Correct and Partial separately.
  - Label calibration by three engineers with disagreement rate (8/412) is a model for how we report our label checks.
  - Check whether failed tool calls hurt accuracy (Table 4 style analysis) in our agent logs.
- **Compare with our results:** Not directly comparable: different systems, different data (no kernel traces in OpenRCA), different task (they ask component/time/reason; we ask root-cause class and mechanism). We should say so plainly. Their "no knowledge" agent is the analogue of our "no blueprint" condition.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer: "Why not evaluate on OpenRCA?" Answer: OpenRCA has no kernel traces, so our blueprints' signals do not exist there. We could still run our generic agent (no blueprint) on OpenRCA as a sanity check, but this would be a separate experiment.
  - Reviewer: "Your candidate list makes the task easy." OpenRCA also gives candidate lists (p. 3); but we should still report how many candidates the agent sees and a random baseline.
  - Reviewer: "One run per case?" OpenRCA did not repeat agent runs; we should do better (repeats, variance).
  - Reviewer: "Blueprints leak the answer." The OpenRCA oracle-KPI setting is the same kind of leak and they label it an upper bound (p. 6). Our wrong-blueprint and selector conditions address this; we should frame correct-blueprint results as an upper bound in the same way.
  - Reviewer: "Your fault labels are injected, not real." OpenRCA's are from AIOps challenges (also largely injected faults in testbeds, to verify); our industry case covers real incidents.
  - Cost: OpenRCA reports none. We report cost; that is a plus.
  (No PLAN.md ids given in the brief; add ids later.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct. RCA-agent is a code-executing LLM agent for RCA over observability data, the same family as our agent.
- Observability data: metrics, logs, app traces (spans) only. No kernel traces, no syscalls, no scheduler events.
- Expert knowledge: almost none. Two generic rules (workflow order and modality order) plus a data schema (pp. 5, 22). This is exactly the gap blueprints fill.
- Performance faults: many OpenRCA reasons are performance faults (CPU load, disk read I/O, network latency, JVM, memory) (p. 14). The calibration kept only faults visible in coarse metrics (p. 17). Kernel tracing could explain the mechanism behind those same faults, e.g. which threads wait on disk.

## To verify

- DOI or OpenReview URL for the ICLR 2025 version (not printed in the PDF).
- Whether the PDF is the final camera-ready (file name 13411 looks like an OpenReview number).
- Whether AIOps Challenge failures are injected in testbeds or real production incidents. The paper says "real-world software systems" (p. 4) but does not say how failures arose.
- Whether the RCA-agent time answer also gets the 1-minute tolerance.
- The GitHub link (footnote 1, p. 2, says "available at GitHub" with no URL in the text).
- Figure 2 and Figure 5/6 values were read from small chart labels and bars; treat as approximate.

## Terms

- Root cause analysis (RCA): finding which part of a system failed first, when, and why, after a failure is seen.
- Telemetry: data a running system emits about itself, here metrics, logs and traces.
- KPI (key performance indicator): one measured quantity over time, such as CPU percent or response time.
- Golden KPIs / golden signals: the few metrics experts consider most useful, such as request rate (rr), success rate (sr), mean response time (mrt).
- Oracle sampling: giving the model only the metrics that experts already know are relevant; an unrealistic upper bound.
- Balanced (stratified) sampling: picking metrics at random but evenly from each metric file.
- Goal-driven task: the query asks for a chosen subset of component, time and reason.
- Strict accuracy (Correct): a case counts only if every requested element is right.
- Partial accuracy: a case counts if at least one requested element is right.
- Controller / Executor: two LLM roles; the controller plans and reads results, the executor writes and runs Python code.
- ReAct: an agent pattern that alternates a reasoning step and an action step.
- Stateful IPython kernel: a Python session that keeps variables between code runs.
- Chain-of-thought (CoT): prompting the model to write its reasoning step by step before answering.
- Data contamination: a model may have seen benchmark data during training, which inflates scores.
- AIOps Challenge: a yearly Chinese competition (since 2018) that releases operations data with labelled failures.
- Fault tolerance (replicas): running a service on several pods so others take over when one fails; it hides failures and makes RCA harder.
- cmdb_id: the component identifier used in the OpenRCA CSV files.
