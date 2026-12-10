# DiagDBench: Evaluating Agentic LLMs on Interactive Database Diagnosis and Anomaly Remediation

## Citation

- **APA:** Zhao, X., Kang, R., Zhang, T., Li, C., Chen, H., & Zhang, J. (2026). DiagDBench: Evaluating agentic LLMs on interactive database diagnosis and anomaly remediation [Experiment, Analysis & Benchmark]. arXiv:2611.07339v1 [cs.DB].
- **In-text:** (Zhao et al., 2026)
- **PDF:** `research-docs/papers/round1/Zhao_2026_DiagDBench.pdf`
- **Version:** Preprint (arXiv:2611.07339v1, 5 Nov 2026, p. 1). The PDF uses the PVLDB template and says "PVLDB, 20(1): XXX-XXX, 2027" with "doi:XX.XX/XXX.XX" (p. 1). These are placeholders, so it is not yet a final published version. Page numbers may differ in the published PVLDB version.
- **Cite key:** zhao2026diagdbench

```bibtex
@misc{zhao2026diagdbench,
  author        = {Xinxin Zhao and Rong Kang and Tieying Zhang and Cuiping Li and Hong Chen and Jing Zhang},
  title         = {DiagDBench: Evaluating Agentic LLMs on Interactive Database Diagnosis and Anomaly Remediation},
  year          = {2026},
  eprint        = {2611.07339},
  archivePrefix = {arXiv},
  primaryClass  = {cs.DB},
  note          = {Preprint; PVLDB 20(1), 2027 template with placeholder pages and DOI}
}
```

First author confirmed: Xinxin Zhao (Renmin University of China and ByteDance). Year 2026 (arXiv). Corresponding author: Jing Zhang (p. 1). Artifact: https://github.com/RUCKBReasoning/DiagDBench (p. 1).

## Why it matters for our paper (2–4 lines)

It is the closest "agentic LLM RCA benchmark with a held-out, expert-checked test set" in the database area. Use it in related work (LLM RCA benchmarks, held-out evaluation) and in the evaluation-design discussion: they separate a 454-sample test set from 6,940 training samples, and they hide the injection scripts so agents cannot read the ground truth. Their data is SQL-level and DBMS-internal; ours is kernel traces. It also maps directly onto our `slow_db` and `db_table_lock` problems (Transaction Lock Contention, long transaction blocking DDL).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Benchmark + data-construction method + empirical evaluation |
| Data source | DBA operational manuals and official PostgreSQL 16 / MySQL 8.4 docs (public), plus 1,086 filtered enterprise diagnosis incident records from May–July 2026 (private) (pp. 4–6) |
| Scope (country, system, domain) | PostgreSQL and MySQL in Docker containers; TPC-H, TPC-DS, IMDB schemas; 3 hardware sizes (pp. 3, 8) |
| Period | Incident records May–July 2026 (p. 6) |
| Sample size (N, unit) | 7,394 valid samples: 6,940 training + 454 held-out test (236 PostgreSQL, 218 MySQL) (pp. 7–8) |
| Main method | LLM (ReAct) pipelines generate user request, data changes, and anomaly-injection script; evaluator checks the anomaly really slows the workload; difficulty filter + one DBA reviews the test candidates (pp. 4–7) |
| Evaluation (metric, baseline) | Score 0–100 = 0.70 x execution-grounded remediation score + 0.30 x LLM-judged report score; 8 agents (5 ReAct LLMs, Codex, D-Bot, DBAIOps) (pp. 8–10) |
| Main finding (one line, with number) | Best agent (ReAct + GPT-6 Astra) scores 56.24/100; most agents below 45; D-Bot 20.09, DBAIOps 20.55 (p. 10) |

## Section-by-section notes

### Abstract

- Problem: building live database (DBMS) environments that reproduce many anomalies is hard, so there are few executable samples for training and testing database agents (p. 1).
- Each sample = a user request (issue text + an "anomaly-verified workload", i.e. the SQL under which the problem shows) + a self-contained executable DBMS environment (p. 1).
- Two LLM pipelines: Manual-Guided Anomaly Synthesis and Incident-Guided Anomaly Reproduction (p. 1).
- 6,940 synthesized training samples, 454 expert-annotated held-out test samples, 3 hardware configs, 2 DBMSs, 3 schemas (p. 1).
- Best agent ReAct + GPT-6 Astra scores 56.24; most below 45 (p. 1).

### 1. Introduction

- Database diagnosis = find root causes from metrics, logs and query executions, then guide repair (p. 1).
- Older work: rule-based / ML classifiers on time-series metrics (DBSherlock, iSQUAD, AutoMonitor). DBPA gives pre-collected metrics for 9 anomaly types (p. 1).
- Gap: interactive agents need live, anomalous DBMS environments, not static datasets. D-Bot has 539 PostgreSQL cases + 2,819 static training records; DBA-Bench has 241 cases and no separate training data (p. 1).
- Three claimed strengths: scenario diversity, large scale, real-world grounding (p. 2).
- Validity problem they name clearly: LLM-made samples can be wrong. Two kinds: (i) the issue text claims a symptom the injection does not create; (ii) the injection does not produce the intended anomalous state (p. 2). They say this makes it "difficult to determine whether an agent's failure stems from defects in the anomaly sample or limitations of the agent itself" (p. 2). Their fix: validity filter, difficulty filter with a reference agent, expert review (p. 2).
- Two-part scoring: execution-grounded remediation (re-run workload, compare latency) + LLM-judged report (p. 2).

### 2. Preliminary

- 2.1 Definition 1: DBA(E_anomalous, issue, W_verify) -> (E_normal, report, remediation actions, optimized workload) (p. 3). The agent must not only explain but repair, and may also speed up the workload.
- Definition 2: sample = (request(issue, workload), environment(hardware H, DB instance D, anomaly mechanism Ano)) (p. 3).
- 2.2 ReAct: Thought–Action–Observation loop (p. 3). ReAct is used both to build samples and as the main agent under test.

### 3. Overview

- Every sample is an isolated Docker container (p. 3).
- Figure 1 (p. 3, viewed as image): top lane is the 3-stage manual pipeline (user request -> database modification -> anomaly injection), each stage an LLM-execute-feedback loop on the database; bottom lane is incident records -> data filtering -> single-stage reproduction with skills, config, schema, incident record as input. Output sample has: config, anomaly definition, user issue, workload, data modification, anomaly injection.
- Each sample has a user request, an anomalous DBMS container (config + data modification + injection script), and an anomaly definition (p. 4).

### 4. Manual-Guided Anomaly Synthesis

- 4.1 Source: 17 single root-cause definitions from DBA manuals, in 3 layers (Table 1, p. 4): SQL layer (4), DBMS layer (8, incl. Transaction Lock Contention, MVCC, buffer/latch contention, log subsystem), Server layer (5: storage I/O, storage space, CPU, OS resource limits, network).
- Combinations of the 17 give 833 general root-cause definitions (p. 4). (17 singles + 136 pairs + 680 triples = 833; the paper does not say this, it is my arithmetic, so "to verify".)
- Example of a combined cause: missing index makes UPDATE scan more rows and hold locks longer, causing blocking chains (p. 4). This is a classic slow_db / table lock story.
- Symptom knowledge base from official docs: PostgreSQL 249 error codes + 13 timeout types; MySQL 6,068 error codes + 17 timeout types (Table 2, p. 5).
- Retrieval: field-weighted BM25 (k1=1.5, b=0.75) mixed with term overlap, final score 0.7 x BM25 + 0.3 x overlap (pp. 4–5). Keep top 25% error codes, top 40% timeouts, pick up to two per set, prefer rarely retrieved entries (p. 5). Result: 1,666 anomaly definitions per DBMS (p. 5). The weights (0.7/0.3) are not justified.
- 4.2 User request synthesis: ReAct LLM makes the workload and issue text. Constraints: workload runs over one minute, gives the same results on repeats, and can be optimized (p. 5). Verify action runs the workload repeatedly (p. 5).
- 4.3 Database modification: SELECTs must return non-empty results so pre/post results can be compared; some anomalies need specific data skew (e.g. orders on one buyer so payments fight over the same rows) (p. 5).
- 4.4 Anomaly injection: script built by ReAct; evaluator runs workload (baseline), injects, reruns, checks slowdown or errors (p. 6). Injection is limited to DBMS-level operations "that simulate business logic"; no OS-level operations (p. 6). So Server-layer anomalies (CPU, I/O, OS limits) can only be made through SQL-visible effects, which limits how "server layer" they really are.

### 5. Incident-Guided Anomaly Reproduction

- 5.1 Source: enterprise DBA diagnosis conversations May–July 2026, filtered to 1,086 records (p. 6). Filters drop knowledge questions, platform/UI issues, instance life-cycle ops, and records with too little detail (p. 6).
- Table 3 (p. 6): record fields. Important honesty point: the "Root Cause" field is "a rule-derived candidate anomaly category ... rather than a verified root cause" (p. 6). So the real incidents do not carry confirmed root causes.
- 5.2 Single-stage reproduction with "skills" in the prompt: User-Request Interpretation Skill (says lock contention, plan degradation and resource pressure are reproducible; platform and infrastructure incidents can only be approximated), Executable Scenario Construction Skill, Reproduction Protocol Skill (pp. 6–7). Symptoms classed as performance degradation, blocking timeout, or execution error (p. 6).
- This is how they encode expert knowledge: as prompt "skills" for the sample generator, not for the agent under test.

### 6. DiagDBench for Database Diagnosis

- 6.1 Preparation: 3,332 anomaly definitions + 1,086 records -> 8,836 candidate samples (p. 7). Four generator LLMs: GPT-5.5, o3, GLM-5.2, DeepSeek-V4-Pro; max 20 iterations per stage (p. 7).
- Some generations hit the iteration limit without finishing. Filter by evaluator: drop samples with no substantial performance change -> 7,394 valid (p. 7). "Substantial" is not given as a number.
- Test set selection (key for us): for each sample, measure normal runtime t0, run an o3-based ReAct agent to diagnose and repair, rerun to get t1 (failure = infinity). Rank by r = t1/t0, take top 600 "across DBMSs and construction pipelines" for expert review (p. 7). After review: 454 test, 6,940 training (p. 7).
- So the test set is not a random hold-out. It is the hardest 600 for one reference agent (o3), then reviewed. This is adversarial filtering.
- Leakage control: test injection scripts are released "in a protected form to reduce the risk of agents identifying root causes through code inspection rather than database diagnosis" (p. 7). Entry points stay executable (p. 7).
- 6.2 Expert review: one DBA with five years of experience (p. 7). Four checks: scenario reasonability, trigger mechanism correctness (no OS-level interventions), script executability and config effect, consistency between injection and user request (p. 7). Examples of LLM errors caught: claiming disk-full without filling storage; claiming login failures when the injection only slows queries (p. 7). DBA can approve, discard, or request revisions (double check, modification, refinement to raise difficulty) (p. 7). A GPT-5.5 ReAct agent then applies the revisions, iterating until the DBA approves (p. 7).
- 6.3 Statistics (Table 4, p. 8): PostgreSQL train 3,644 / test 236; MySQL train 3,296 / test 218. Hardware: 4 CPU/4 GB, 8 CPU/8 GB, 16 CPU/16 GB (p. 8). Claims 7,394 distinct anomaly definitions (p. 8).
- Table 5 (p. 9, read as text): comparison with DBPA (9 static sources), D-Bot (2,819 static train, 539 test), DBA-Bench (241 test, interactive). DiagDBench is the only one with interactive support and workload-optimization evaluation.
- 6.4 Metrics:
  - 6.4.1 Remediation score (p. 8). r_i = t1/t0. E_i = 1 if workload runs without error and r_i < 8. C_i = 1 if an LLM judge accepts the optimized workload as semantically equal. R_i = 0 if C or E fails; 80 - 10(r - 1) for 1 <= r < 8; 80 + 20(1 - r) for 0.2 <= r < 1; 100 for r < 0.2. Meaning: fully restoring baseline speed gives 80. Every extra 1x slowdown costs 10 points. A 5x speedup beyond baseline gives 100. Note: at r just under 8, R is about 10, then drops to 0 at r = 8.
  - 6.4.2 Report score (p. 9): LLM judge sees ground truth (definition, issue, workload, injection script) and scores root-cause accuracy, evidence-grounded reasoning, remediation appropriateness, operational safety. D = 0.45 RCA + 0.25 reasoning + 0.20 remediation + 0.10 safety (p. 9).
  - 6.4.3 Overall S = 0.70 R + 0.30 D (p. 9). Root-cause accuracy is only 0.30 x 0.45 = 13.5% of the final score. This is a repair benchmark more than an RCA benchmark.

### 7. Experiments

- 7.1.1 Baselines (p. 9): same prompt template (task overview, sample info incl. DBA credentials, output format). Five ReAct agents (GPT-6 Astra, Qwen3.8-Max, DeepSeek-V4.1-Flash, Kimi K3, GLM-5.3-Flash), 20 interactions each; actions are Bash scripts run in the container, or Finish (p. 9). Codex with GPT-6 Astra via MCP tools db_execute and db_finish_diagnosis, max 20 tool actions (p. 9). D-Bot (PostgreSQL only) with 12 monitoring snapshots and an LLM adapter that turns its report into a fix script (p. 9). DBAIOps with a read-only snapshot and its knowledge-base service, plus a separate LLM call that writes the fix (pp. 9–10).
- 7.1.2 Settings (p. 10): one warm-up + five timed runs; median latency. Judge = GPT-6.1 Sol. Semantic equivalence by majority of 3 judgments; report score = median of 3 scoring rounds (p. 10). There is no mention of repeating the agent runs themselves; each agent seems to run once per sample.
- 7.2 Main results (Table 6, p. 10): see table section. GPT-6 Astra beats the second-best backbone (Qwen3.8 Max) by 11.32 points under ReAct; ReAct beats Codex 56.24 vs 52.44 with the same model (p. 10). Kimi K3 vs DeepSeek ranks flip between PostgreSQL and MySQL (p. 10).
- 7.3 Detailed analysis (p. 10): they exclude successful recoveries with r in [0.8, 1.2], then label errors E1–E5 and optimizations O1–O5 (Figure 2).
- 7.3.1 Errors: workload execution failure is the most or second-most common error for most agents; residual slowdown is 56.2% (ReAct GPT-6 Astra) and 52.8% (Codex) of errors (p. 10). Their reading: agents fix the main root cause and stop without checking end-to-end performance (p. 10).
- 7.3.2 Optimization: average speedup 4.42x among r < 0.8 cases; knob tuning in 47.1%–81.8% of those cases; index recommendation 9.1%–52.9% (p. 11).
- 7.4 Case study (Figure 3, pp. 11–12): IMDB on PostgreSQL. Injected: [A1] open transaction holding a lock on `title`; [A2] 4 recurring heavy writers; [A3] 8 analytical queries; [A4] ALTER TABLE on `title` (DDL that queues behind A1 and blocks all later readers); [A5] knobs work_mem=64kB, max_parallel_workers_per_gather=0 (p. 12). The agent ran 10 iterations, cancelled queries (marked wrong), kept killing replacement writers for 4 iterations without stopping the source (wrong), refreshed statistics (one probe from 1,208.385 ms to 0.221 ms, p. 12), and submitted a report without fixing A5 (p. 12). Remediation failed. DBA remarks: trace the lock chain and coordinate with owners rather than cancel (R1); trace A2 to its source service and limit it (R2); fix residual knob slowdown (R3) (pp. 11–12).
- Discussion: agents stop once the "superficial blocking is resolved" without checking residual bottlenecks (p. 11).

### 8. Related Work

- 8.1 Benchmarks: DBPA (9 anomalies, metrics, classification), DBA-Bench (241 samples PostgreSQL/TiDB, interactive, no training set) (p. 12).
- 8.2 Traditional: DBSherlock (causal graph on metric predicates), iSQUAD (intermittent slow queries, clustering + Bayesian case model), AutoMonitor (LSTM + KS test + KNN) (p. 12). LLM-based: D-Bot (multi-agent, tree search, knowledge base), GaussMaster, Panda, DBAIOps (knowledge graph of DBA expertise) (p. 12).
- No related work outside databases (no AIOps / microservice RCA benchmarks like RCAEval or ITBench), even though the reference list includes SWE-bench, OSWorld, AgentBench (p. 13) that are never discussed in text I could find.

### 9. Conclusion

- Restates contributions; agents "reveal persistent performance limitations" (p. 12). No limitations or threats-to-validity section. No future-work section.

### Appendices

- None. The paper ends at the references on p. 13.

## Tables and figures explained

- **Table 1 (p. 4):** 17 root-cause types in SQL / DBMS / Server layers. Useful as a taxonomy for our DB-related problems. "Transaction Lock Contention Anomaly" = our db_table_lock family. "Storage I/O Throughput", "CPU Resource", "OS Resource Limit" overlap with our kernel-visible problems, but here they are only injected via SQL, not OS.
- **Table 2 (p. 5):** symptom counts from docs. MySQL's 6,068 error codes vs PostgreSQL's 249 just reflects how MySQL documents its errors. It is a retrieval pool, not a result.
- **Table 4 (p. 8):** sizes of workloads, data modifications, and injection scripts. Average PostgreSQL test injection script has 27.31 operations (max 107); MySQL test 18.33 (max 64). Test samples are therefore multi-part anomalies, not single faults. Note min 0 operations in MySQL training injection scripts (p. 8), which means some training samples have an empty injection; not explained.
- **Table 5 (p. 9):** dataset comparison. Size and interactivity are the selling points. Read from text, not from the rendered image.
- **Table 6 (p. 10, viewed as image):** mean overall score (0–100).
  - ReAct: GPT-6 Astra 56.24 (PG 56.81, MySQL 55.61); GLM-5.3 Flash 42.97; Kimi K3 42.65; DeepSeek-V4.1 Flash 43.10; Qwen3.8 Max 44.92.
  - Codex GPT-6 Astra 52.44; D-Bot 20.09 (PG only); DBAIOps 20.55 (PG 23.27, MySQL 11.03).
  - What it means: 80 points per sample means "fixed to baseline speed with a perfect report" roughly. So 56 means the best agent is, on average, far from full recovery on this hard subset. Because the test set was chosen as the hardest cases for an o3 ReAct agent, these numbers say little about typical-case performance. The gap between ReAct models (42.65 to 44.92, about 2 points) is small and has no error bars, so the order among the four non-GPT backbones is not reliable. The 11.32-point GPT-6 Astra lead and the ~32-point gap to D-Bot/DBAIOps are large enough to matter. D-Bot and DBAIOps were never designed to write fix scripts; an adapter does that, so their low score partly measures the adapter.
- **Figure 1 (p. 3, viewed):** pipeline diagram, described above.
- **Figure 2 (p. 11, viewed as image):** heatmaps. (a) Error shares per agent (rows sum to ~100%): ReAct GPT-6 Astra E1 0.0, E2 31.8, E3 11.5, E4 56.2, E5 0.5. GLM-5.3 Flash 17.5/34.5/24.2/23.2/0.5. Kimi K3 32.0/23.6/8.9/35.5/0.0. DeepSeek 26.1/19.9/16.5/37.5/0.0. Qwen 12.1/30.4/12.6/44.4/0.5. Codex 1.5/38.1/7.1/52.8/0.5. D-Bot 0.0/54.8/14.3/31.0/0.0. DBAIOps 0.0/62.5/15.2/21.8/0.5. Meaning: weaker open models often fail to submit at all (Kimi 32%, DeepSeek 26%), the strong model mostly "fixes some but not all" (residual slowdown), and the non-interactive systems mostly leave the workload broken (E2 55–63%). These are shares of each agent's own error set, not of all 454 samples, and the absolute number of errors per agent is not given, so you cannot compare raw failure counts. (b) Optimization types among r < 0.8 cases: knob tuning dominates (Codex 81.8%, ReAct GPT-6 Astra 68.8%); index recommendation highest for Kimi (52.9%) and GLM (46.0%). D-Bot/DBAIOps N/A (no eligible cases). The base counts are again not given; ReAct GPT-6 Astra percentages (6.2, 12.5, 68.8) suggest a base of about 16 samples, so this panel may rest on very few cases (my inference, to verify).
- **Figure 3 (p. 12, viewed):** case study, described in 7.4.

## Key findings to cite (with page numbers)

- DiagDBench: 6,940 synthesized training samples and 454 expert-annotated held-out test samples; 3 hardware configs, 2 DBMSs, 3 schemas (p. 1, p. 8).
- Test candidates = top 600 by residual slowdown after an o3-based ReAct agent's repair; 454 survive expert review (p. 7).
- Test injection scripts are shipped in protected form to stop agents reading the root cause from code (p. 7).
- Best agent, ReAct + GPT-6 Astra, scores 56.24/100; others under 47 per DBMS except Codex (p. 10).
- Same model, different harness: ReAct 56.24 vs Codex 52.44 (p. 10).
- Report-only systems with an LLM fix adapter score about 20: D-Bot 20.09, DBAIOps 20.55 (p. 10).
- Residual slowdown is 56.2% of errors for ReAct GPT-6 Astra and 52.8% for Codex (p. 10).
- Among real speedups, average 4.42x, knob tuning in 47.1%–81.8% of cases (p. 11).
- Of 8,836 generated candidates, 7,394 (84%) pass the anomaly validity filter (p. 7). So about 16% of LLM-generated injections did not produce a real anomaly.

## Quotable sentences

> "These validity issues compromise evaluation reliability, making it difficult to determine whether an agent's failure stems from defects in the anomaly sample or limitations of the agent itself." (p. 2)

> "we package anomaly-injection scripts in a protected form to reduce the risk of agents identifying root causes through code inspection rather than database diagnosis." (p. 7)

> "database agents typically focus on addressing the primary root-cause actions without sufficiently validating end-to-end performance, thereby leaving residual performance bottlenecks unresolved." (p. 10)

> "Even after successful anomaly remediation, they tend to finish diagnosis once the superficial blocking is resolved, without systematically checking for residual performance bottlenecks." (p. 11)

> "Root Cause: A rule-derived candidate anomaly category ... rather than a verified root cause." (Table 3, p. 6)

## Methodology weaknesses and things glossed over

- **Test set chosen by difficulty for one reference agent (o3 ReAct)** (p. 7). This is adversarial filtering. It biases the test set toward what o3-style ReAct agents fail at, and makes absolute scores look low by design. It also makes "training vs test" not the same distribution: training = easier leftovers. A model trained on the 6,940 would be trained on a different difficulty distribution.
- **No check for overlap between training and test samples.** Both come from the same 3,332 definitions and the same generators. Combined root causes share parts (833 combos from 17 types, p. 4). They never report deduplication or near-duplicate analysis. "Held-out" is a sample-level split, not a root-cause-type split.
- **The training set is never used.** No fine-tuning experiment shows that the 6,940 training samples help. The "training" claim is untested.
- **One DBA expert** reviews all 600 candidates (p. 7). No second reviewer, no agreement statistic, no count of how many samples were approved, revised, or discarded (only 600 -> 454).
- **LLM repairs the test samples** after DBA feedback (GPT-5.5 agent, p. 7). So the "expert-annotated" set is still LLM-written, then expert-approved.
- **Same-vendor judge.** GPT-6.1 Sol (OpenAI) judges reports and semantic equivalence (p. 10), while the winning agent uses GPT-6 Astra (OpenAI). Self-preference bias is possible. No human validation of the judge is reported.
- **Judge sees the injection script** when grading the report (p. 9), fine for ground truth, but no rubric or calibration examples are given.
- **Weights are arbitrary**: 0.70/0.30, 0.45/0.25/0.20/0.10, r < 8 cutoff, 0.7/0.3 retrieval mixes (pp. 4–5, 8–9). No sensitivity analysis. Root-cause accuracy is only 13.5% of the final score, so a correct diagnosis with a failed fix scores low.
- **Single agent run per sample, no variance.** Timing uses 5 runs and median (p. 10), but agent runs are not repeated. No confidence intervals on Table 6. Differences of 1–2 points between backbones cannot be trusted.
- **No cost or token reporting**, no latency of agents, no per-pipeline (manual vs incident) breakdown, no per-hardware or per-anomaly-type breakdown of scores.
- **"Real-world grounding" is weaker than claimed.** Incident records only carry rule-derived candidate root causes (p. 6), records are private and from three months of one company, and platform/infra incidents are only "approximated through database-visible effects" (p. 6). Server-layer anomalies are injected only through SQL, not OS (p. 6).
- **Count inconsistency**: 3,332 definitions + 1,086 records (p. 7) but "7,394 distinct anomaly definitions" (p. 8), which equals the number of valid samples. Unclear how sources become "distinct definitions".
- **Empty injection scripts in training** (MySQL train min 0 operations, Table 4, p. 8) are not explained.
- **D-Bot and DBAIOps are handicapped** by design (no interaction, adapter-written fixes), so the "database-specific approaches degrade" claim (p. 10) partly measures the adapter.
- **Figure 2 bases not reported**; percentages may rest on few samples.
- **No limitations / threats section** at all.
- The models named (GPT-6 Astra, Qwen3.8, etc.) were current in late 2026; results will age fast.

## Open questions the paper leaves

- Does training on the 6,940 samples improve agents on the 454? — Not answered. Our work does not train, so no.
- How do scores change on a random (non-adversarial) hold-out? — Unknown. Our frozen dev/test protocol uses a held-out set not chosen by agent difficulty, so we can report the typical case; this is a point in our favour.
- Is the score driven by diagnosis or by repair? — They do not separate. Our evaluation scores diagnosis directly (verdict vs label), so we measure RCA cleanly.
- Would structured expert procedures (runbooks/blueprints) given to the agent fix the "stop after superficial fix" failure? — Not tested; agents get only a generic prompt. Our correct / wrong / no blueprint ablation addresses exactly this kind of question.
- Can OS-level / kernel-level evidence help when the DBMS-internal view is not enough (e.g. CPU, I/O, OS limits)? — They forbid OS-level injection. Our kernel-trace data could show this for DB-backed services.
- How reliable is the LLM judge vs humans? — Not measured.

## How we can use it

- **Related-work sentence (draft):** "DiagDBench (Zhao et al., 2026) evaluates LLM agents that diagnose and repair anomalies inside live PostgreSQL and MySQL containers, with 454 expert-reviewed held-out test samples; the best agent scores 56.24 of 100. Its agents observe the database through SQL and system views, and its expert knowledge is used to build test cases, not given to the agent. We instead give the agent written diagnosis blueprints and observe the system through kernel traces."
- **Method to borrow:**
  - Hide ground truth from the agent at the file level (their protected injection scripts, p. 7). Check that our agent cannot read run labels, fault-state files, or recipe names inside the run folder.
  - Validity filter: drop runs where the injected fault did not produce a measurable effect (their 8,836 -> 7,394, p. 7). This matches our verify_injection / CAMPAIGN-ISSUES re-scoring idea; we should report how many runs we dropped and why.
  - Error taxonomy for agent failures (missing submission, wrong output, partial fix) as in Figure 2; we can make a similar table for our agent (no verdict, wrong blueprint, right blueprint wrong verdict).
- **Compare with our results:**
  - Their held-out test = 454 samples selected by difficulty for one agent, reviewed by one DBA. Ours = frozen dev/test split fixed before final runs (EVALUATION-PROTOCOL.md). We should state that our test set is not selected by agent difficulty, and that blueprints were tuned on dev only. Their design is a reminder that we should also say whether any test run influenced blueprint text (leakage).
  - Their case study (long transaction + DDL queue + knobs) is close to our `db_table_lock`: a lock held on a table makes later queries wait. They see it through pg_locks inside the DB; we see it through kernel evidence (postgres/mysql threads blocked off-CPU, futex or socket waits, connection pile-up). We can claim our signal works without DB credentials or DB-specific views.
  - Their `slow_db` analogues (missing index, stale statistics, knob work_mem) show as longer on-CPU query work or more I/O in kernel traces. Our blueprint must separate "DB is slow" from "DB is blocked on a lock", which mirrors their Table 1 split of SQL-layer vs DBMS-layer causes.
  - Their finding that agents stop after the first fix supports why our blueprints put a decision rule with a verdict line and a "limits" section: the procedure tells the agent what else to check.
- **Weakness or reviewer comment of ours it helps fix:** (no PLAN.md ids given to me; to map by main agent)
  - Reviewer: "Your test set is small / synthetic faults." They also use synthetic injection at scale and argue validity via filters + expert review; we can do the same with our audited runs and the industry case.
  - Reviewer: "Did the agent see the labels?" Borrow their protected-ground-truth argument.
  - Reviewer: "LLM-as-judge bias." We score with verdict lines against labels, not an LLM judge, which avoids the bias they carry (p. 10).
  - Threat against us: they show that a frontier agent with only a generic prompt already gets about 56/100 on a hard repair task; a reviewer may ask for a no-blueprint baseline with a strong generic agent (e.g. Codex). Our "no blueprint" condition answers this; make sure it uses a strong harness.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: yes, directly. ReAct and Codex agents run Bash/SQL in a live container to diagnose and repair performance anomalies (p. 9). Same agent loop style as ours.
- Observability data: the agent uses whatever it can query inside the DB container (SQL, system views, Bash); D-Bot gets 12 monitoring snapshots of resource use, DB stats, blocking relationships (p. 9). No distributed traces, no kernel traces, no LTTng. Logs are mentioned in the definition of diagnosis (p. 1) but not used as a modality.
- Kernel tracing: no direct link. OS-level injection is explicitly excluded (p. 6), so CPU / I/O / OS-limit anomalies are only seen through the DB. This is the gap our kernel-trace blueprints can fill for DB-backed microservices (`slow_db`, `db_table_lock`).
- Expert knowledge: they encode DBA knowledge as (a) 17 root-cause definitions from manuals, (b) doc-derived symptom knowledge base, (c) prompt "skills" for the sample generator, and (d) one DBA's review (pp. 4–7). The agents under test get no procedures. Ours puts the expert procedure (blueprint) in the agent's hands and tests that effect.

## To verify

- Final PVLDB volume, pages and DOI (only placeholders in the preprint, p. 1).
- 833 = 17 + C(17,2) + C(17,3) is my arithmetic; the paper does not state the combination rule.
- Figure 2(b) base counts (my estimate of about 16 cases for ReAct GPT-6 Astra is an inference from the percentages).
- Whether the released GitHub artifact includes the training set and the protected test scripts.
- Whether each agent was run once per sample (the paper does not say it repeated agent runs).

## Terms

- DBMS: database management system, the software that stores and serves data (here PostgreSQL and MySQL).
- DBA: database administrator, the engineer who runs and fixes databases.
- Anomaly-verified workload: the set of SQL statements under which the injected problem is confirmed to show up as slowness or errors.
- Anomaly-injection script: a script that creates the fault on purpose (for example, holds a lock or changes a setting).
- ReAct: an agent loop where the LLM alternates thinking, acting with a tool, and reading the result.
- Codex: OpenAI's coding agent harness, used here with database tools through MCP.
- MCP (Model Context Protocol): a standard way to give an LLM agent tools it can call.
- Held-out test set: data kept apart during development and used only for the final evaluation.
- Adversarial (difficulty) filtering: building a test set by keeping only the cases a reference model fails on.
- Remediation latency ratio (r): workload time after the agent's fix divided by normal time; 1 means fully restored.
- Semantic equivalence: two SQL workloads give the same meaning and results, even if written differently.
- LLM-as-a-judge: using an LLM to grade another model's output against a reference.
- Majority voting: running the judge several times and taking the most common answer.
- Knob tuning: changing database configuration settings such as memory per query or parallel workers.
- Index recommendation: suggesting new indexes so queries find rows faster.
- MVCC (multi-version concurrency control): the way a database keeps old row versions so readers and writers do not block each other.
- Lock contention: many transactions waiting for the same lock, so they queue and slow down.
- DDL: SQL statements that change table structure (e.g. ALTER TABLE); they need strong locks and can queue behind open transactions.
- BM25: a classic text-retrieval scoring method that ranks documents by matching words.
- TPC-H / TPC-DS / IMDB (JOB): standard database benchmark schemas and data used to test query performance.
- D-Bot / DBAIOps: earlier LLM systems that write database diagnosis reports using knowledge bases.
