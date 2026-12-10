# RCAgent: cloud RCA by a tool-augmented LLM agent (Alibaba, CIKM 2024)

## Citation

- **APA:** Wang, Z., Liu, Z., Zhang, Y., Zhong, A., Wang, J., Yin, F., Fan, L., Wu, L., & Wen, Q. (2024). RCAgent: Cloud root cause analysis by autonomous agents with tool-augmented large language models. In *Proceedings of the 33rd ACM International Conference on Information and Knowledge Management (CIKM '24)*. ACM. https://doi.org/10.1145/3627673.3680016
- **In-text:** (Wang et al., 2024)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2024_RCAgent-Cloud-Root-Cause-Analysis-by-Autonomous-Agents-with-Tool-Augme.pdf`
- **Version:** arXiv preprint arXiv:2310.16340v3 (2 Aug 2024), set in the CIKM '24 camera-ready format (p. 1). The page numbers below are the 1-9 of the PDF. Page numbers in the ACM proceedings will differ. The ACM reference on p. 1 gives no page range.
- **Cite key:** wang2024rcagent

```bibtex
@inproceedings{wang2024rcagent,
  author    = {Wang, Zefan and Liu, Zichuan and Zhang, Yingying and Zhong, Aoxiao and Wang, Jihong and Yin, Fengbin and Fan, Lunting and Wu, Lingfei and Wen, Qingsong},
  title     = {RCAgent: Cloud Root Cause Analysis by Autonomous Agents with Tool-Augmented Large Language Models},
  booktitle = {Proceedings of the 33rd ACM International Conference on Information and Knowledge Management (CIKM '24)},
  year      = {2024},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3627673.3680016}
}
```

## Why it matters for our paper (2-4 lines)

It is one of the first papers that puts a ReAct-style LLM agent with tools on real production RCA (Alibaba Flink jobs). It is a standard related-work citation for "agentic RCA" and for "small local model, privacy". It uses logs, a database and code, never kernel traces. Its expert knowledge (Flink Advisor rules) is used to make labels, not given to the agent as a procedure. So it is a clean contrast to our blueprints. Use in: intro, related work, and evaluation design (what not to do with metrics and leakage).

## At a glance

| Item | Detail |
| --- | --- |
| Type | method + industrial deployment report |
| Data source | Alibaba Cloud Real-time Compute Platform for Apache Flink: logs at three levels (platform, runtime, infrastructure) in SLS, a database of advisor service history, code repositories of advisor services (p. 5) |
| Scope (country, system, domain) | Alibaba Cloud, stream-processing (Flink) jobs that failed or did not start, China (p. 5) |
| Period | One month of history for the offline set (p. 5); first two weeks of deployment for the online OoD set (p. 6). Exact dates not given |
| Sample size (N, unit) | 15,616 anomalous jobs, filtered to ~5,000, reduced to 161 jobs offline (at most two per root cause) (p. 5). Online OoD set size not reported |
| Main method | Controller LLM agent (ReAct loop, zero-shot, JSON actions) + simple ID-based data tools + two LLM "expert agents" (code, logs) + observation snapshot keys (OBSK) + JSON repair (JsonRegen) + error handling + trajectory-level self-consistency (TSC). Model: Vicuna-13B-v1.5-16K on one A100 80 GB (p. 2-5) |
| Evaluation (metric, baseline) | Text-similarity metrics (METEOR, EmbScore, BLEURT, BARTScore, NUBIA), GPT-4 judge 0-10 (G-Correctness, G-Helpfulness), responsibility precision, SRE Likert 0-5 (H-Helpfulness). Baselines: ReAct on same model; online also XGBoost, fine-tuned T5, LLM summary (p. 5-7) |
| Main finding (one line, with number) | On 161 jobs, root-cause METEOR goes from 6.44 (ReAct) to 15.15 (RCAgent) and 16.49 with TSC; on the online OoD jobs SREs rate helpfulness 2.92/5 vs 1.36/5 for ReAct (p. 5, 7) |

## Section-by-section notes

### Abstract
- Says current LLM RCA methods rely on "manual workflow settings" and do not use the LLM's decision making and tool use (p. 1).
- RCAgent runs on an internally deployed model, not GPT, for privacy (p. 1).
- Claims "evident and consistent superiority over ReAct" on root cause, solution, evidence and responsibility, both for tasks covered and not covered by current rules (p. 1).
- Says it is integrated into the diagnosis workflow of Alibaba's Flink platform (p. 1).

### 1. Introduction
- Classic AIOps RCA suffers from poor data quality, distribution shift, costly labels and weak generalisation (p. 1).
- Earlier LLM RCA work: fine-tuned GPT for root-cause summaries [Ahmed et al. ICSE 2023; Jin et al.], few-shot RAG (RCACopilot, PACE-LM, Xpert). The authors' criticism: all use GPT and Microsoft scenarios, ignore privacy, and do not let the LLM collect data by itself (p. 1-2).
- Agent challenges they name: action validity and context length (p. 2).
- They claim no interactive environment existed on realistic production RCA problems (p. 2).
- Contributions: (1) first tool-augmented LLM agent for privacy-aware real cloud RCA; (2) a "bag of methods" (prompt framework, tools, stabilisation, aggregation); (3) real experiments on Alibaba jobs (p. 2).
- "Trajectory-level zero-shot": no example trajectories in the prompt (p. 2).

### 2. Challenge
- Privacy: production data cannot go to an external API, so a weaker local model must be used (p. 2).
- Context length: logs, code and query results are huge (p. 2).
- Action validity: less aligned models produce invalid actions more often (p. 2).

### 3. Methodology
- Controller agent = LLM with ReAct thought-action-observation loop. Prompt has three parts: framework rules, task requirements "with basic cloud knowledge", and tool documentation (p. 3). JSON is the action format. A tool named `finalize` ends the run (p. 3). Few-shot examples from original ReAct are dropped because of context length (p. 3).
- Expert agents = LLMs used as tools (p. 2-3). Figure 1 (p. 2) shows the loop: parsed action, error check, then either environment call or expert agent prompt, then real observation or error traceback, stored in memory.

#### 3.1 Observation Snapshot Key (OBSK)
- The controller sees only the head of each observation plus a hash ID. The full observation sits in a key-value store. If the agent puts the key in a later action, the tool receives the full content (p. 3). This avoids truncating or summarising data that a later tool (for example the log expert) needs.
- This is close to "pass by reference" for tool outputs.

#### 3.2 Tool Preparation
- 3.2.1 Information-gathering tools take only simple arguments like an entity ID. No SQL or log query API is exposed (p. 3). They deduplicate similar messages and drop anything below WARNING level (p. 3).
- 3.2.2 Analytical tools (expert agents), both zero-shot CoT (p. 3):
  - Code analysis tool (Figure 2, p. 3): given a class name, reads the file, asks the LLM which other classes to read, keeps a task queue, stops when no new classes or only external dependencies remain, then summarises. The example in Figure 2 is a Flink Advisor rule class (`JobConnectorSinkConnectionFailService`, a `RuleDecisionBase`) that checks for `SINK_CONN_ERROR` lifecycle events in the last 300000 ms (p. 3).
  - Log analysis tool (Algorithm 1, p. 4): split log into lines, embed each line, link lines up to 200 apart with weight = cosine similarity x exp(-distance), Louvain clustering, greedy overlap removal, giving chunks. Each chunk is analysed with retrieved in-context examples (RAG). The LLM must copy log lines as evidence. If the evidence cannot be fuzzy-matched (Levenshtein test) to the chunk, the analysis is thrown away. Then the kept analyses are summarised (p. 3-4).
- Note: exp(-d) with d in lines means the weight drops by e per line. At distance 5 the weight is under 1% of distance 0. So the "200 lines" window is almost meaningless in practice. The paper does not discuss this (p. 4).

#### 3.3 Stabilization
- JsonRegen: clean control characters before inference; if the JSON still does not parse, ask the LLM to convert it to YAML, then regenerate JSON, for several rounds (p. 4).
- Error handling: pre-defined error messages for (i) repeated call of a stateless tool with same arguments, (ii) trivial input to an expert agent, (iii) finalising too early "without thorough investigation" (p. 4). How "thorough" is judged is not defined.

#### 3.4 Self-Consistency Aggregation
- For text: either pick the sample whose embedding is closest to the mean (embedding vote), or ask an LLM to merge candidates (p. 4).
- TSC (Figure 3, p. 4): run greedy decoding; only when the agent reaches `finalize` do they branch and sample. Branches can take a few more steps before finalising. All branches are merged. Plain "SC" in the tables accepts only samples that finalise at the same step as greedy (p. 5).
- Rationale: full sampling from the start produces many invalid actions; sharing the greedy prefix acts as an implicit example (p. 4-5).

### 4. Experiment
- Platform handles 100 million records per second at peak (p. 5).
- 4.1 Model: Vicuna-13B-V1.5-16K, vLLM, single A100 SXM4 80 GB, greedy decoding by default; default Vicuna sampling for SC; embedding model GTE-LARGE; 10 samples for SC by default (p. 5).
- 4.2.1 Anomaly selection: 15,616 anomalous jobs (unrecoverable fail or no start within 6 minutes) over one month, filtered to ~5,000 with substantial logs. Labels come from the Flink Advisor knowledge base, "a large rule set distilled from experienced SREs' domain knowledge" (p. 5). Only jobs the rules successfully analysed are kept, then reduced to 161 with at most two jobs per identical root cause. Each label has root cause, solution, evidence, responsibility. An LLM summarises the Advisor output into these four items, then the SRE team proofreads (p. 5).
- They remove boilerplate like "The root cause of this anomaly is ..." from labels, because it inflates semantic scores (p. 5).
- 4.2.2 Data sources: logs (platform, runtime, infrastructure) in SLS; database with the history of advisor services; repositories with the code of advisor services (p. 5). Only data before detection time can be queried (p. 5). The log retrieval database for the expert agent is a history subset of Flink Advisor "with no overlap with the content used for labeling" (p. 5).
- 4.3 Metrics: METEOR, NUBIA (6-dim), BLEURT, BARTScore (F-score, CNNDM), EmbScore (cosine). LLM judge: gpt-4-0613 greedy, 0-10 for G-Correctness (root cause) and G-Helpfulness (solution) (p. 5).

### 5. Result
- 5.1 Effectiveness: RCAgent beats ReAct on all metrics, +8.71 METEOR root cause and +6.52 METEOR solution (p. 5). TSC (LLM) adds +3.51 METEOR, +4.50 BLEURT and "+2.28%" G-Helpfulness on solutions (p. 5). The G-Helpfulness gain is 5.48 to 5.69, so 0.21 points on a 0-10 scale. The text calls it a percent, which is confusing (p. 5).
- 5.2 Ablation (Tables 1-3):
  - Without LLM experts: root-cause METEOR gain over ReAct falls from +8.71 to +3.16 (p. 6). Biggest single loss.
  - Without JsonRegen: "loses a large proportion of its performance" (p. 6).
  - Without OBSK: -1.90 BLEURT, -0.69 G-Correctness on root cause (p. 6).
  - Without observation head (only key shown): -1.10 BLEURT (p. 6).
  - Summary instead of truncated head: -0.06 G-Correctness, small. They conclude truncated head helps more than summary, "except for BLEURT", where summary is actually higher (32.11 vs 31.57) (p. 5-6).
- 5.3 Stability (Table 4, p. 6): pass rate within 15 steps, trajectory length, invalid rate.
  - RCAgent 99.38% pass, 7.93% invalid; ReAct 86.33% pass, 22.82% invalid.
  - Nucleus sampling for the controller: 70.19% pass, 44.80% invalid. This motivates TSC.
  - Giving the agent raw SQL and SLS query tools with full schema in the prompt: pass rate 65.84% (-33.54 points), invalid rate 70.94% (text says 70.95%) (p. 6). Strong evidence that a 13B model needs simple, semantic tools.
- 5.4 Self-consistency (Figure 4, p. 6): 10 runs per setting, score on concatenated root cause + solution. All SC methods help; gains plateau near 20 samples; TSC best; LLM aggregation beats embedding vote and the gap grows with samples (p. 6).

### 6. Deployment
- RCAgent analyses all Out-of-Domain (OoD) jobs that existing automatic SRE tools cannot handle. Jobs it labels "platform responsibility" go to the Flink SRE team (p. 6).
- 6.1 OoD performance: first two weeks of deployment; OoD jobs are "semantically clustered", beyond current rules, and labelled by experienced SREs (p. 6). SREs give H-Helpfulness 0-5 on a Likert scale (p. 6).
  - Table 5 (p. 7): RCAgent+TSC H-Helpfulness 2.92, RCAgent 2.47, ReAct 1.36. Tukey HSD: with TSC t = 5.84, p = 0.001; without TSC t = 4.08, p = 0.001 vs ReAct (p. 7). Authors call 2.92 "moderate support" (p. 7).
  - Responsibility precision: RCAgent+TSC 82.06%, RCAgent 80.74%, XGBoost 77.65%, fine-tuned T5 77.85%, LLM summary 77.21%, ReAct 73.53% (p. 7).
  - Non-agent baselines got all job data, truncated to fit (p. 7). ReAct is worse than the non-agent methods; the authors blame agent instability (p. 7).
- 6.2 Computational scalability (Figure 5, p. 7): cost grows roughly linearly with data size (Pearson p < 0.05), and performance does not drop (Kruskal-Wallis p = 1.0) (p. 7).

### 7. Related Work
- 7.1 LLM agents: claims RCAgent is "the first work to introduce autonomous LLM agents to realistic cloud RCA tasks" (p. 7).
- 7.2 Tool-augmented LLMs: Toolformer, ToolLLM, etc. (p. 7).
- 7.3 Cloud RCA with LLMs: fine-tuning [2, 17] or in-context learning [10, 16]; these "are not aware of the workflow of cloud RCA, leaving them simply analytical tools" (p. 7).

### 8. Conclusion
- Repeats contributions; stresses internal deployment and the Flink platform use (p. 7). No limitations or future-work section in the paper.

### References (p. 8-9)
- Useful pointers for us: [2] Ahmed et al. ICSE 2023 (root cause and mitigation with LLMs), [10] RCACopilot (Chen et al. 2023), [16] Xpert, [17] Jin et al. 2023, [60] PACE, [61] CloudRCA (CIKM 2021, same group), [55] ReAct, [50] Self-Consistency, [26] AgentBench.

## Tables and figures explained

All figures and tables were viewed as page images (pages 2-7).

- **Figure 1 (p. 2): action cycle.** Memory holds framework rules, task requirement, tool docs, and observation heads with snapshot keys. Parsed action goes through an error check, then to environment (log system, databases, code repositories) or to an expert agent prompt. Errors go back to memory as error logs. It is an architecture diagram, no numbers.
- **Figure 2 (p. 3): code analysis tool.** Recursive reading of classes via a task queue, then a summary. The worked example is an Advisor rule class that fires on `SINK_CONN_ERROR` within 300000 ms. This matters: the agent can read the very rule code that produced the labels (see weaknesses).
- **Algorithm 1 (p. 4): log expert.** Graph clustering of log lines plus RAG plus evidence fuzzy-match filter.
- **Figure 3 (p. 4): TSC.** Greedy path; at each finalize point, sampled branches add thoughts and maybe more steps; all finalize outputs go to aggregation.
- **Table 1 (p. 5): root-cause prediction, 161 jobs.**
  - METEOR: ReAct 6.44, RCAgent 15.15, +TSC 16.49. METEOR is word-overlap on a 0-100 scale. Both are low in absolute terms; the agent's text shares few words with the reference. The ratio (2.3x) looks big, but the absolute level shows the output is far from the reference wording.
  - EmbScore: 89.64 to 91.67. Cosine similarity of embeddings is compressed near 90 for any on-topic text. A 2-point gap is hard to interpret.
  - BLEURT 25.17 to 34.43; BARTScore -6.20 to -5.40 (log-likelihood, closer to 0 is better).
  - G-Correctness (GPT-4, 0-10): ReAct 3.06, RCAgent 5.22, TSC 5.47. So even the best is near the middle of the scale. GPT-4 thinks root causes are roughly half right on average.
  - The ± values exist only for SC/TSC rows; greedy rows are single runs.
- **Table 2 (p. 5): solutions.** Same pattern. G-Helpfulness 3.41 (ReAct) to 5.48 (RCAgent) to 5.69 (TSC).
- **Table 3 (p. 5): evidence.** METEOR 11.82 to 28.10 to 30.84. Evidence is copied log text, so word overlap with reference evidence is a fairer metric here than for root causes. Removing LLM experts drops it to 13.10, close to ReAct. So most of the evidence gain comes from the log expert, which by design copies log lines.
- **Table 4 (p. 6): stability.** Pass rate, steps, invalid rate as above. The most useful numbers for us: SQL tools 65.84% pass / 70.94% invalid; sampling 70.19% / 44.80%. Tool design matters more than prompt tricks for a 13B model.
- **Figure 4 (p. 6): self-consistency scale.** I read the plot: greedy is flat (BARTScore about -5.43, NUBIA about 28). TSC (LLM) climbs to about -5.0 BARTScore and about 45 NUBIA by 20-30 samples. SC (LLM) is a bit below TSC (LLM). Both embedding-vote variants stay near the greedy line (BARTScore about -5.3 to -5.35, NUBIA about 30-31). So nearly all the SC gain comes from LLM merging, not from voting. That suggests the gain may come from longer, more complete merged text, which these metrics reward, rather than from picking a more correct answer.
- **Table 5 (p. 7): online OoD jobs.**
  - Responsibility precision 82.06 (best) vs 77.65 XGBoost: about 4.4 points. No recall, no class balance, no N, no confidence interval for the baselines. If most jobs are user-side, a trivial classifier could reach a similar precision; we cannot tell.
  - H-Helpfulness 2.92/5 with TSC vs 1.36/5 ReAct. On their scale 0 is "misleading", 5 is "exceptionally helpful". So the agent is useful but far from reliable.
  - Non-agent "LLM Summary" (7.88 METEOR, 3.58 G-Correctness) beats ReAct (5.21, 2.24). A plain summary of all data beats a naive agent. Only the engineered agent wins.
- **Figure 5 (p. 7): scale with data size.** I read the plot: x-axis bins 2k, 8k, 18k, 32k, 50k tokens of job data. ReAct has points only at 2k and 8k; the paper does not explain why it has no points at larger sizes (maybe it failed or no such jobs were run with it). At 50k tokens, RCAgent uses roughly 160k prompt tokens, about 5k completion tokens and about 140 s; RCAgent + 10-path TSC uses roughly 420k prompt tokens, about 13k completion tokens and about 540 s. So TSC costs about 3-4x tokens and time for the gains in Tables 1-5. The BARTScore line for RCAgent is around -5.6 to -5.8 and for TSC around -5.3 to -5.0 across bins. Values are my reading of the plot, not printed numbers.

## Key findings to cite (with page numbers)

- RCAgent vs ReAct (same Vicuna-13B): root-cause METEOR 15.15 vs 6.44; G-Correctness 5.22 vs 3.06 (0-10) (p. 5).
- TSC with LLM aggregation lifts root-cause METEOR to 16.49 and G-Correctness to 5.47 (p. 5).
- Removing the LLM expert tools cuts the root-cause METEOR gain over ReAct from +8.71 to +3.16 (p. 6).
- Pass rate within 15 steps: 99.38% RCAgent vs 86.33% ReAct; invalid action rate 7.93% vs 22.82% (p. 6).
- Raw SQL/SLS tools instead of simple ID-based tools: pass rate drops to 65.84%, invalid rate 70.94% (p. 6).
- Nucleus sampling for the controller: pass rate 70.19%, invalid rate 44.80% (p. 6).
- SC gains plateau around 20 samples; LLM aggregation beats embedding vote (p. 6).
- Online OoD: SRE helpfulness 2.92/5 (TSC) vs 1.36/5 (ReAct), Tukey HSD p = 0.001; responsibility precision 82.06% vs XGBoost 77.65% (p. 7).
- Dataset: 15,616 anomalous jobs over one month, ~5,000 non-trivial, 161 in the offline set with at most two per root cause (p. 5).
- Model: Vicuna-13B-V1.5-16K on a single A100 80 GB (p. 5).

## Quotable sentences

> "current methods are still reliant on manual workflow settings and do not unleash LLMs' decision-making and environment interaction capabilities." (p. 1)

> "instead of giving SQL interface and Log query API to LLM, these tools only accept simple parameters like the ID of entities. This semantically minimalist tool setting will reduce the threshold for LLMs to take valid actions" (p. 3)

> "We use the Flink Advisor knowledge base, which is a large rule set distilled from experienced SREs' domain knowledge, to create analysis results for these jobs." (p. 5)

> "For log and database entries, only data before the detection time of the anomaly can be retrieved, preventing the analysis of future information and adhering to real-world usage." (p. 5)

> "This clearly shows the necessity of providing semantically minimalist tools for locally hosted LLMs." (p. 6)

> "human evaluators rate our method with an H-Helpfulness of 2.92, indicating moderate support for RCA." (p. 7)

## Methodology weaknesses and things glossed over

- **Possible label leakage through the code tool.** Labels come from Flink Advisor rules (p. 5). The agent can read "Repositories containing the code of advisor services" and a "Database containing the history of advisor services" (p. 5). Figure 2 shows the agent reading an Advisor rule class (p. 3). They only say the log retrieval set does not overlap the labelling content (p. 5). They do not say whether the advisor history database contains the Advisor's verdict for the same job. If it does, the offline task is partly "find the rule that fired". This could inflate offline results.
- **Offline set only covers what rules already solve.** Only jobs "successfully analyzed" by Advisor are kept (p. 5). So the offline benchmark has no unknown root causes. The truly hard cases appear only in the online OoD set, which has no reported size.
- **Small N and no per-class view.** 161 jobs, at most two per root cause (p. 5). Number of root-cause classes is not reported. No per-class or per-difficulty breakdown.
- **Labels written by an LLM.** An LLM summarises Advisor output into the four label fields, then SREs proofread (p. 5). The reference text style may favour LLM-style outputs on word-overlap metrics.
- **No accuracy metric.** No top-1 or exact match of root cause class. Everything is text similarity or LLM judge. METEOR of 15 and EmbScore near 91 are hard to turn into "how often is it right".
- **LLM judge not validated.** GPT-4 scores (0-10) are not compared with human scores on the offline set (p. 5). Single judge, no agreement study.
- **No repeats for greedy runs.** Greedy rows have no variance (p. 5). They argue greedy is reproducible, but vLLM batching can still change outputs. Ablation gaps like -0.06 G-Correctness are within plausible noise.
- **Only one baseline agent and one model.** ReAct on the same 13B model is the only agent baseline offline. No stronger model (even as an upper bound), no other open models. We cannot tell whether the tricks still matter with a stronger model.
- **OoD study under-reported.** Number of jobs, number of SRE raters, inter-rater agreement and the exact Likert anchors are not given (p. 6-7). "Semantically clustered" sampling is not explained (p. 6).
- **Responsibility precision only.** No recall or base rate (p. 7). A gain of 4.4 points over XGBoost is small without these.
- **Misused statistics in 6.2.** Kruskal-Wallis p = 1.0 is used to claim "without substantial performance degradation" (p. 7). A non-significant test does not show no effect, and p = 1.0 exactly is odd. ReAct points are missing for bins over 8k in Figure 5 with no explanation.
- **"+2.28% G-Helpfulness"** is a 0.21-point change on a 0-10 scale (p. 5). Wording overstates.
- **Cost of TSC is not discussed in the text** even though Figure 5 shows about 3-4x tokens and time (p. 7).
- **No limitations or threats-to-validity section.** Nothing on generalisation outside Flink or Alibaba.
- **Error-handling rule "early finalizing without thorough investigation"** is not defined (p. 4). It is a hidden piece of process knowledge.
- **Log expert weight** exp(-d) makes the 200-line window irrelevant beyond a few lines (p. 4). Not discussed.

## Open questions the paper leaves

- Does the agent find the right root-cause class, as a count? — Yes, our verdict-based scoring (blueprint verdict vs known injected fault) gives exact accuracy, which RCAgent lacks.
- Do these stabilisation tricks still matter with a strong modern model? — Partly; we run one API model and one open model, so we can report whether invalid-action rates differ.
- What happens if the agent gets the expert procedure directly, instead of the rules being used only to make labels? — Yes, this is exactly our correct / wrong / no blueprint study.
- What if the agent is given the wrong expert knowledge? — Yes, our wrong-blueprint condition.
- How does the method work on data other than logs and code, for example kernel traces? — Yes, our whole setting.
- Is the label free of leakage from the rule engine? — For us, ground truth comes from fault injection, not from a rule engine the agent can read. We should say this explicitly.
- Does performance hold on a held-out set the developers never tuned on? — They do not report a dev/test split. Our frozen dev/test protocol answers this for our setting.

## How we can use it

- **Related-work sentence (draft):** "RCAgent (Wang et al., 2024) runs a ReAct-style agent with a locally hosted 13B model on Alibaba Flink job failures, using simple ID-based data tools and LLM-based code and log analysers. Expert knowledge in that work (a rule base distilled from SREs) is used only to produce reference labels, and results are reported as text-similarity and LLM-judge scores. In contrast, we give the expert knowledge to the agent as a blueprint with its own trace-analysis tools and a verdict line, and we score the diagnosis against injected ground truth."
- **Method to borrow:**
  - Their "semantically minimalist tools" result (raw SQL tools: 65.84% pass, 70.94% invalid, p. 6) supports our design of blueprint tools that take a run and return a verdict line instead of exposing raw babeltrace or SQL. Cite it to justify narrow tools.
  - OBSK-style references for large tool outputs: our trace tools already summarise; if we pass large outputs between tools we can cite OBSK.
  - Their time cut-off rule ("only data before detection time", p. 5) is a leakage control we should state for our runs (the agent sees only the run window, not fault-state files or labels).
  - Report pass rate, trajectory length and invalid action rate (Table 4) for our agent runs. Cheap to add, and reviewers know these numbers from this paper.
  - Report cost against data size like Figure 5 (tokens, time) for our cost section.
- **Compare with our results:** Their best offline judge score is 5.47/10 and online SRE helpfulness 2.92/5 (p. 5, 7). We report exact verdict accuracy, so a direct number comparison is not fair. We can say that text-similarity scoring hides whether the cause is right, and our verdict scoring does not.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me, so ids to fill by the main agent. Threats a reviewer could raise against us from this paper:
  - "Your agent reads blueprints written from the same knowledge that defined the faults; is that leakage?" Our answer must separate blueprint authoring (dev set) from test runs, and show the wrong/no blueprint conditions. RCAgent itself has a related leakage risk, so the question is natural.
  - "Why not a fully autonomous agent with generic tools, like RCAgent?" Our no-blueprint condition is the answer; RCAgent's SQL-tool result also shows generic tools hurt weaker models.
  - "Small local models vs API models": RCAgent's privacy argument matches our industry case (anonymised partner traces on a local model). We should report results for the open model as well.
  - "Is your evaluation only on a lab system?" RCAgent has production data; we have the industry line-card case. Make that case visible.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. It is an early, frequently cited LLM agent for production RCA with tools, expert sub-agents, and self-consistency.
- Observability data: logs (three levels), a service database and source code. No metrics, no distributed traces, no kernel traces. Failures are job failures (crash, no start), not performance problems like latency or CPU contention.
- Kernel tracing: no direct link. This is a gap we fill: no tool in RCAgent works on kernel events.
- Expert knowledge: Flink Advisor rules (SRE knowledge) define labels; the agent gets only "basic cloud knowledge" in the task prompt (p. 3) and must find things itself. Our blueprints are the opposite choice: hand the agent the procedure and the tools.

## To verify

- Page range in the CIKM '24 proceedings (not printed in this PDF).
- Whether the "database containing the history of advisor services" includes the Advisor verdict for the evaluated jobs (leakage question). Not stated in the paper.
- Size of the online OoD set and number of SRE raters (not reported).
- Values read from Figure 5 and Figure 4 are approximate readings from the plot images, not printed numbers.

## Terms

- ReAct: an agent prompt style where the LLM repeats thought, action (tool call), and observation until it decides to stop.
- Controller agent: the main LLM in RCAgent that plans and calls tools.
- Expert agent: a second LLM call used as a tool for one job, such as reading code or logs.
- OBSK (Observation Snapshot Key): the agent sees only the start of a tool output plus an ID; the full output is kept in a store and passed to later tools by that ID.
- JsonRegen: a repair step that asks the LLM to rewrite broken JSON through YAML until it parses.
- Self-consistency (SC): sample several answers from the LLM and combine them, for example by majority vote.
- Trajectory-level self-consistency (TSC): sample alternative endings only at the point where the agent decides to finish, then merge them.
- METEOR: a word-overlap score between generated text and a reference text, with stemming and synonyms.
- BLEURT: a learned score that rates how close a generated text is to a reference.
- BARTScore: a score based on how likely a BART model finds one text given the other; closer to zero is better.
- NUBIA: a learned text-similarity score that combines several neural features.
- EmbScore: cosine similarity between the embeddings of generated and reference text.
- LLM-as-judge: using a strong LLM (here GPT-4) to score the outputs of another model.
- Louvain clustering: a fast method to split a graph into groups of nodes that are densely linked.
- RAG (retrieval-augmented generation): adding retrieved examples or documents to the prompt before the LLM answers.
- Out-of-Domain (OoD) job: a failed job that the existing rule-based tools cannot diagnose.
- Tukey's HSD test: a statistical test that compares all pairs of group means while controlling false positives.
- Kruskal-Wallis H-test: a rank-based test of whether several groups come from the same distribution.
- Nucleus sampling: random decoding that picks the next token only from the smallest set of tokens covering a set probability mass.
- Pass rate (agent): share of runs that end with a valid final answer within the step limit.
