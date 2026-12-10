# ITBench: Evaluating AI Agents across Diverse Real-World IT Automation Tasks

## Citation

- **APA:** Jha, S., Arora, R., Watanabe, Y., Yanagawa, T., Chen, Y., Clark, J., Bhavya, B., Verma, M., Kumar, H., Kitahara, H., Zheutlin, N., Takano, S., Pathak, D., George, F., Wu, X., Turkkan, B. O., Vanloo, G., Nidd, M., Dai, T., ... Puri, R. (2025). ITBench: Evaluating AI agents across diverse real-world IT automation tasks. *arXiv preprint* arXiv:2502.05352v1. (45 authors in total, full list on p. 1.)
- **In-text:** (Jha et al., 2025)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2025_ITBench-Evaluating-AI-Agents-across-Diverse-Real-World-IT-Automation-T.pdf`
- **Version:** Preprint, arXiv:2502.05352v1 [cs.AI], 7 Feb 2025 (p. 1). The layout is ICML-style. A published version may exist (possibly ICML 2025); page numbers below are for this arXiv v1 and may differ in the published version. To verify.
- **Cite key:** jha2025itbench

```bibtex
@article{jha2025itbench,
  author  = {Jha, Saurabh and Arora, Rohan and Watanabe, Yuji and Yanagawa, Takumi and Chen, Yinfang and Clark, Jackson and others},
  title   = {ITBench: Evaluating AI Agents across Diverse Real-World IT Automation Tasks},
  journal = {arXiv preprint arXiv:2502.05352},
  year    = {2025},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

ITBench is the main IBM benchmark for LLM agents doing SRE work (diagnosis and mitigation) on live Kubernetes apps. It is a key related-work and comparison point: it shows that a generic ReAct agent with metrics, logs, app traces and alerts gets only 13.81% diagnosis pass@1 with GPT-4o (p. 7). It encodes no expert procedure beyond a prompt and in-context examples, which is exactly the gap our blueprints fill. It uses no kernel data. Use in intro (agents struggle), related work (benchmarks), and discussion (evaluation design, observability ablation).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Benchmark / tool framework, plus baseline-agent evaluation |
| Data source | Live Kubernetes testbeds with injected faults: OpenTelemetry Astronomy Shop, DeathStarBench Hotel Reservation, TiDB, Elasticsearch (p. 32); observability via Grafana, Prometheus, Loki, Jaeger, alerts (p. 4) |
| Scope (country, system, domain) | IT operations: SRE (incidents), CISO (compliance on K8s and RHEL9), FinOps (cloud cost) |
| Period | Not stated. Experiments around Jan 2025 (leaderboard dates 2025-01-29, p. 21) |
| Sample size (N, unit) | 94 scenarios: 42 SRE, 50 CISO, 2 FinOps (p. 2). SRE "42" = 21 unique scenarios run with and without traces (p. 7, p. 25). SRE: 10 runs per scenario per model, 420 runs per model (p. 30). CISO: 8 runs, 400 per model (p. 48) |
| Main method | CrewAI ReAct agents with reflection; LLM-backed tools NL2Kubectl/Traces/Metrics/Logs/Alerts; two sequential sub-agents (diagnosis then mitigation) (p. 5, 28-29) |
| Evaluation (metric, baseline) | pass@1, NTAM (topology-aware partial score), MTTD, MTTR for SRE; pass@1, Time to Process for CISO; pass@1 and proximity-to-optimal for FinOps. Baselines = different LLMs in the same agent; no human or non-LLM baseline |
| Main finding (one line, with number) | Best agents solve 13.8% of SRE, 25.2% of CISO and 0% of FinOps scenarios (p. 1); hiding traces drops GPT-4o diagnosis from 18.10% to 9.52% and mitigation from 20.00% to 2.86% (p. 38) |

## Section-by-section notes

### Abstract
- ITBench = framework to benchmark AI agents on IT automation. Three areas: SRE, CISO, FinOps (p. 1).
- 94 scenarios, "push-button workflows and interpretable metrics" (p. 1).
- Headline: state-of-the-art agents resolve 13.8% SRE, 25.2% CISO, 0% FinOps (p. 1).
- Note: "resolve" means different metrics per area. 13.8% is SRE diagnosis pass@1 (GPT-4o, Table 4, p. 7). 25.2% is CISO overall pass@1 of gpt-4o-mini (25.19, Table 5, p. 8). 0% is FinOps mitigation (Table 6, p. 8), while FinOps diagnosis reached 33%.

### 1. Introduction
- Motivation: IT complexity, the CrowdStrike outage cost Fortune 500 firms an estimated $5.4 billion (p. 1); EU DORA regulation (p. 1).
- Claims ITBench is "first of its kind" (p. 1). Three axes: real-world grounding, open and extensible, automated evaluation with partial scoring (p. 2).
- 94 scenarios: SRE 42, CISO 50, FinOps 2; success 13.8%, 25.2%, 0% (p. 2).
- Positions itself as the IT analogue of SWE-bench (p. 2).

### 2. Related Work
- Compares with TrainTicket (22 scenarios, diagnosis only, no automated eval), AIOpsLab (10 problems, real env, unverified leaderboard), InsightBench (100, synthetic ticket data), TSB-AD (40, synthetic anomaly detection), CIS benchmark (1000+ policies, no platform) (p. 2-3, Table 1).
- FinOps: no comparable benchmark beyond scorecards (p. 3).
- Table 1 is the authors' own feature checklist; it favors ITBench by construction.

### 3. ITBench
- 3.1 Scenario = tuple <M, E, T, D>: metadata (name, description, domain, class, complexity, ground truth), environment, triggering events (alerts), desired outcome (p. 3-4).
- SRE ground truth = entities in the fault propagation chain, the chain itself, fault conditions; mitigation ground truth = plausible actions (p. 3-4).
- SRE scenarios "based on real-world incidents observed in our own SaaS products" (p. 3). CISO from CIS benchmarks. FinOps from FinOps Foundation capabilities (p. 3).
- Benchmark Runner randomly selects scenarios, builds a testbed per scenario (p. 4).
- 3.2 Agent-environment loop formalized as a POMDP (Eq. 1-5, p. 4-5). Success = indicator that final state equals goal state (Eq. 5, p. 5). The formalism is not used later in any analysis.
- Table 2 lists scenario classes with complexity, e.g., CorruptImage Easy, HighCPU Medium, CacheFailure Medium, MemoryResourceLimit Easy (p. 5).
- Fig. 4 (p. 5): personas 44.7% SRE, 53.2% CISO, 2.1% FinOps; SRE complexity 24% Easy / 52% Medium / 24% Hard; CISO 20/60/20; FinOps 50/50.
- 3.3 Baseline agents: ReAct planning, reflection (linting, semantic validation, LLM-as-judge), disaggregation; CrewAI; models via watsonx, Azure or vLLM (p. 5).
- Expert knowledge encoding: "Each agent is initialized with a prompt that describes its goal, the context, the tasks, and the expected output format. In-context learning examples are included" (p. 5-6). No runbooks or procedures per fault type.
- Telemetry would "overwhelm the context window", so tools return structured or summarized data (p. 6). NL2Kubectl turns an utterance into a kubectl command using an LLM (p. 6).
- 3.4 Leaderboard with partial scoring. Only 11 of 94 scenarios are open-sourced; the rest are held back to evaluate submitted agents (p. 6). This is a held-out test set by design.

### 4. Results
- 4.1 Setup: reasoning models GPT-4o (2024-11-20), Llama-3.3-70B, Llama-3.1-8B, Granite-3.1-8B; code models GPT-4o-mini, Llama-3.1-405B, Mixtral-8x7B; all with 128K context (p. 6). AWS m4.xlarge; can run on a laptop with Kind (p. 6).
- 4.2 SRE: GPT-4o best: diagnosis pass@1 13.81%, mitigation 11.43% (p. 7). Granite-8B (3.57%) beats Llama-70B (3.10%) on diagnosis; the text says "Llama-3.1-70B", but that model was not tested (p. 7), so it is a typo.
- Trace ablation: GPT-4o diagnosis "falls from 13.81% with traces to 9.52%" and mitigation "plummets to 2.86%" (p. 7). The 13.81% is the mixed average, not the with-trace number; the with-trace number is 18.10% (Table 19, p. 38). The appendix text (p. 32) uses the correct 18.10%.
- Authors' open problem: how to guide agents to collect new observability data and reason with incomplete observability (p. 7).
- CISO: GPT models best; pass@1 "nearly 2x better" than the next (p. 7).
- FinOps: GPT-4o 33% diagnosis; no model reaches optimal cost (p. 7).
- 4.3 Complexity: GPT-4o diagnosis 36% Easy, 7.73% Medium, 5.0% Hard; mitigation 21%, 12.27%, 0.0% (p. 8). No model mitigated any Hard scenario (p. 8).
- 4.4 Non-determinism: GPT-4o diagnosed scenario 13 in 6/10 runs, scenario 8 in 1/10, scenario 21 in 8/10, despite temperature 0 (p. 8). Blamed on "minor real-time telemetry changes" (p. 8).

### 5. Discussion and Conclusion
- Plans: more processes, beyond event-triggered scenarios, community scenarios (p. 9).
- Open questions they pose: domain-specific agents, multi-agent orchestration, safety, human-in-the-loop (p. 9).

### 6. Statements
- 6.1 Ethics: risk of destructive commands (e.g., `kubectl delete node`, `rm -rf`), mitigated by containerizing agents (p. 9). Risk of fake harness repos. Dual use (p. 9).
- 6.2 Reproducibility: claims all code is on GitHub (p. 9-10). This conflicts with only 11 of 94 scenarios being public (p. 6).

### Appendix A. Related Work (long)
- A.1 SRE: prior LLM RCA (RCACopilot, Cloud Atlas, Roy et al.) has variable success, e.g., chain-of-thought 35% (p. 16). They say variability comes from differences in dataset realism (p. 16-17). AIOpsLab criticized for no alert manager and no leaderboard (p. 17).
- A.2 Compliance: no known benchmark for compliance automation (p. 17).
- A.3 FinOps: lists FinOps Foundation KPIs and cost-optimization work; no benchmark exists (p. 17-18).

### Appendix B. ITBench framework
- Benchmark registration (scenario metadata, Table 7) and agent registration (agent type, level Beginner/Intermediate/Expert mapped to Easy/Medium/Hard, Table 8) (p. 18-19).
- Workflow: queue, runner provisions env, injects fault, waits for FaultInjected, agent gets manifest, agent reports STARTED/FINISH, runner evaluates and deletes the scenario (p. 19).
- Fig. 6 leaderboard screenshot (p. 21): CISO entries with % resolved, mean processing time, number passed.

### Appendix C. SRE
- C.1 Background on failures; Fault-Error-Failure model (Avizienis) in footnote (p. 20). ITBench covers diagnosis and mitigation; detection is "simplified with golden-signal-based alerts" (p. 21). Some scenarios inject multiple faults to create alert floods (p. 21).
- C.2 Real incident (Table 9, p. 23): Elasticsearch outage after accidental node deletion during cost-cutting downscale; 180 min duration, 60 min to detect, 60 to diagnose, 120 to mitigate; propagation depth six; resolution plan of 5 steps (4 human + 1 playbook).
- C.3 Architecture (Fig. 7, p. 24): enroll, session, ready, install scenario and observability, agent works, finish, evaluate, restore. Apps listed: DeathStarBench, TrainTicket, AstronomyShop.
- Principles (p. 22): follow SRE handbook golden-signal alerts; "We systematically examined 105 real-world incidents from our SaaS products" but not all were reproducible; observability via Grafana (or Instana, Dynatrace, Datadog); "only about 20% of applications have tracing enabled" (no source given); modalities can be enabled, disabled, or partly enabled; determinism = alerts verified before READY.
- C.3.2 Recreating incidents: Table 11 (p. 25) turns the Elasticsearch incident into 3 scenarios (change port/IP; delete node + EBS volume; make a shard read-only).
- C.4 Table 12 (p. 25): 21 unique scenarios with propagation length 1-8 and resolution steps 1-6. Claim: parameterizing service/location/concurrency gives "hundreds or even thousands of variations" (p. 24).
- Complexity = cube root of (propagation length × resolution steps × #technologies) (Eq. 6, p. 25).
- C.4.1 Faults as Ansible playbooks (network policy port block example, p. 26-27). Cluster: 1 control-plane + 3 workers (p. 27). Table 13: usage 2.07 cores, 13.84 GiB, 62.21 GiB PVC during fault injection (p. 27). Kind on a 12-core 16 GB box works (p. 27).
- C.5 Observability = logs, traces, metrics (Fig. 10, p. 27). Tools (Table 14, p. 28): NL2Kubectl, NL2Traces, NL2Metrics, NL2Logs, NL2Alerts (with reflection), plus Mitigation, Wait, Summarization, JSON reports. All tools are LLM-based (p. 28). Reflection = linter feedback and execution errors fed back (p. 28). Summarizer condenses long log/trace output (p. 28).
- Architecture (Fig. 11, p. 29): sequential Diagnosis Agent then Mitigation Agent. Diagnosis starts with NL2Alerts, then iterates over telemetry and kubectl, outputs JSON report. Mitigation reads report, runs kubectl, checks alerts, uses Wait to confirm alerts stay cleared.
- C.6.1 Hyperparameters: temperature 0, top_p 1e-7, seed 42, greedy (Table 15, p. 29). No model fine-tuned (p. 29).
- Table 16 (p. 30): 420 runs per model; agent returned results in 98.76-100%.
- Fault condition (free-text "what is wrong") is NOT scored automatically; planned LLM-as-judge (p. 30). So pass@1 only checks the root-cause entity, not the mechanism.
- C.6.3 Metrics: pass@1 via the Codex unbiased estimator; correctness = exact match of predicted root-cause entity, or alerts cleared (p. 30). NTAM: topology-distance scoring, node importance by position in chain, length-mismatch penalty; tunable hyperparameters; 0-1 scale (p. 30). MTTD/MTTR set to infinite when failed (p. 30).
- C.6.4 Results (p. 31-32): GPT-4o best; Llama-8B has the lowest MTTD 57.50 s and MTTR 245.13 s "among successful attempts". Five Hard scenarios never repaired; for Easy, 5 of 8 repaired by at least one agent. Difference-of-proportions z-test used for Easy vs Hard, but no z or p-values shown (p. 31).
- Diagnosis and mitigation decouple: scenario 15, Llama-70B blamed memory limit (real cause: HTTP body tampering) but cleared the alert by scaling replicas (p. 31, Fig. 12). Scenario 13 the reverse: well diagnosed, never fixed (p. 31).
- Run-time inconsistency: GPT-4o on scenario 8 took 100-800 s; reported CPU 58% vs 71% across runs changes LLM output (p. 32).
- Trace masking: GPT-4o 18.10% -> 9.52% diagnosis; Llama-70B 5.24% -> 0.95%; only three scenarios resolved by GPT-4o without traces; scenario 13 diagnosis "80%" -> 0 (p. 32).
- Four apps integrated; adding an app took "around four human hours" for external collaborators (p. 32).
- Fig. 18 JSON report format (p. 37): entities with root_cause flag, propagations (source, target, condition, effect), mitigation actions.

### Appendix D. CISO
- D.1-D.2 Compliance-as-code background; agent generates evidence-collection scripts and policies (Kyverno, OPA Rego, Ansible) from natural-language CIS requirements (p. 38-39).
- D.2.2 Tasks: Identify Evidence Collector, Identify Policy Assessment tool, Collect Evidence, Scan Assessment Posture; only CE and SAP are in this release (p. 40).
- D.3 Principles follow NIST CSF; text says CIS scenarios are "25% Easy, 50% Medium, and 25% Hard" (p. 41) while Fig. 21 shows 20/60/20 (p. 42). Inconsistent.
- D.5 Classes: Kyverno (10, Easy), K8s OPA (10, Medium), RHEL9 Ansible-OPA (20, Medium), Kyverno-update (10, Hard) (p. 42-44). Ground truth = expected pass/fail posture.
- D.6 Same models plus Mistral-large-2, which is not in the model list on p. 6. 8 runs per scenario (Table 23, p. 48). Bench runner completed 90.83-95.25% of experiments; agent submitted in 84.50-94.67% (p. 48). So 5-10% of runs failed for harness reasons.
- Trajectories (Fig. 23-24, p. 47, 49): Llama-405B succeeds on cron rule; fails on SSH LoginGraceTime by writing invalid Rego three times until the retry limit.

### Appendix E. FinOps
- E.1 FinOps phases and 14 KPIs (p. 47-49).
- E.2 Two scenarios: cost alert threshold too low after legit load increase; autoscaler thresholds too low (Tables 25-26, p. 51).
- E.3 OpenCost with a custom pricing model (p. 51-52).
- E.4 Metrics: pass@1, and proximity = 1 - |observed - optimal| / optimal for CPU/memory cost and efficiency (p. 52).
- E.5 Fig. 26 (p. 53): agent scales down adservice without checking utilization; alert not cleared.

## Tables and figures explained

- **Table 4 (p. 7), SRE main result.** 42 scenario-configs × 10 runs. GPT-4o diagnosis pass@1 13.81 ± 1.67%, NTAM FL 0.39, FPC 0.34, MTTD 72.44 s, mitigation 11.43%, MTTR 282.47 s. Others are 1-3.6% diagnosis. Meaning: even the best model names the exact root-cause entity in about 1 of 7 runs. NTAM 0.39 means it often lands "near" the root cause in the topology but not on it. The ± is standard error across runs.
- **Tables 17-18 (p. 32), by complexity.** GPT-4o diagnosis 36.00 / 7.73 / 5.00% (Easy/Medium/Hard); repair 21.00 / 12.27 / 0.00%. The big drop is Easy to Medium (about 5x). Repair on Medium (12.27%) is higher than diagnosis on Medium (7.73%), which shows agents fix things they did not diagnose (generic restart/scale).
- **Tables 19-20 (p. 38), trace ablation.** GPT-4o with traces: diagnosis 18.10%, mitigation 20.00%. Without traces: 9.52% and 2.86%. Diagnosis halves; mitigation falls 7x. Granite-8B diagnosis is slightly higher without traces (3.81 vs 3.33), so for weak models traces do not help. Note the same 21 scenarios are used in both settings, so this is a paired ablation, but no significance test is given.
- **Fig. 14 (p. 33), diagnosis per scenario (viewed as image).** Most scenarios (1, 2, 3, 5, 7, 9, 10, 14-18) are 0% for every model. Successes cluster on 12 (GPT-4o 100%), 19 (GPT-4o 100%, Llama-70B 50%), 21 (GPT-4o 80%), 13 (GPT-4o 60%), 6 (GPT-4o 30%). So the 18.10% average comes from about five scenarios. The benchmark mostly separates "GPT-4o on a few easy cases" from everything else.
- **Fig. 15-16 (p. 34-35), NTAM per scenario (viewed).** Non-zero everywhere (about 0.05-0.5) even where pass@1 is 0. NTAM gives partial credit, but the scale is hard to interpret: Llama-8B gets about 0.05 by naming something.
- **Fig. 17 (p. 36), repair per scenario (viewed).** GPT-4o repairs 9 (60%), 10 (40%), 11 (60%), 16 (60%), 19 (90%), 21 (60%). Scenario 12 is 100% diagnosed but 0% repaired. Scenario 15 is repaired only by Llama-70B (40%) and diagnosed by nobody.
- **Fig. 8-9 (p. 26, viewed).** Propagation length mostly 2-4 (max 9); resolution steps mostly 1-2; technologies mostly 2-3. Pie 24/52/24 Easy/Medium/Hard.
- **Table 5 / Table 24 (p. 8, 48), CISO.** Overall pass@1: gpt-4o-mini 25.19%, gpt-4o 24.74%, Llama-405B 12.46%, Granite-8B 1.71%. GPT-4o 40.28% on Easy Kyverno but only 7.61% on RHEL-OPA and 17.74% on Hard Kyverno-update. gpt-4o-mini beats gpt-4o on OPA classes (43.10 vs 39.34, 30.38 vs 7.61), so model size does not predict success here. Note Llama-8B scores 7.46% on Hard but 0% on Medium, so "Hard" is not uniformly harder.
- **Fig. 25 (p. 50, viewed).** Per-scenario CISO pass@1. Many scenarios at 0 for all models (kyverno-4..7, k8s-opa-6..9, several rhel-opa, kyverno-update 2, 3, 6-8, 10). Same pattern as SRE: a few scenarios carry the averages.
- **Table 6 (p. 8), FinOps.** 2 scenarios. Diagnosis GPT-4o 33%, Llama-70B 16.6%; mitigation 0 for all. Proximity values around 0.47-0.63 for CPU cost/efficiency, about 0.92-0.96 for memory efficiency, flat across models. With 2 scenarios this table carries almost no evidence.
- **Table 9 (p. 23).** Real incident used as a scenario template. Useful as an example of an incident report structure (propagation chain, resolution plan).
- **Table 13 (p. 27).** Harness footprint: 2.07 cores, 13.84 GiB used. Small; no overhead of the observability stack on the app is measured.
- **Fig. 6 (p. 21, viewed).** Leaderboard screenshot. Shows "% Resolved" of 100 for mistral-large on k-opa with only 2 passes, so leaderboard rows can be based on tiny samples.
- **Fig. 12, 13, 18, 23, 24, 26** are trajectory or output examples, not results. Fig. 23, 24, 26 viewed as images; 12, 13, 18 read as extracted text.

## Key findings to cite (with page numbers)

- Best agents resolve 13.8% SRE, 25.2% CISO, 0% FinOps scenarios (p. 1).
- GPT-4o SRE diagnosis pass@1 13.81%, mitigation 11.43% over 42 scenarios × 10 runs (p. 7).
- GPT-4o diagnosis 36% Easy, 7.73% Medium, 5.0% Hard; no model mitigated any Hard scenario (p. 8).
- Masking traces: GPT-4o diagnosis 18.10% -> 9.52%, mitigation 20.00% -> 2.86% (p. 38, Tables 19-20).
- Temperature 0 and fixed seed still give run-to-run variation: scenario 13 diagnosed 6/10, scenario 8 1/10 (p. 8; settings p. 29).
- Agents can clear alerts without the correct root cause (scenario 15, p. 31).
- Only 11 of 94 scenarios are public; the rest are held out for evaluation (p. 6).
- Authors examined 105 real SaaS incidents to derive patterns (p. 22).
- About 20% of applications have tracing enabled (p. 22; no source given).

## Quotable sentences

> "Logs, traces, and metrics collected during the diagnosis process would overwhelm the context window of any LLM currently available due to large volume of data." (p. 6)

> "As there is no perfect observability in practice, how to guide SRE-agents to collect new observability data and to help SRE-agents reason about failures with incomplete observability is an important but open problem." (p. 7)

> "These fluctuations arise from minor real-time telemetry changes, which can alter the large language model's token generation." (p. 8)

> "Such cases illustrate how generic mitigation actions, such as restarting services or scaling replicas, can sometimes fix the system symptoms even without a fully accurate diagnosis." (p. 31)

> "only about 20% of applications have tracing enabled, complicating incident diagnosis." (p. 22)

## Methodology weaknesses and things glossed over

- **Scenario count is inflated.** "42 SRE scenarios" are 21 unique scenarios, each run with and without traces (p. 7, Table 12 p. 25). Counting the ablation as separate scenarios doubles N.
- **Internal inconsistencies in numbers.** SRE complexity is 24/52/24 Easy/Medium/Hard in Fig. 4b and Fig. 9 but "24% Easy, 24% Medium, and 52% Hard" in text (p. 22). CISO is 20/60/20 in Fig. 4c and 21 but "25/50/25" in text (p. 41). p. 31 says 8 Easy and 5 Hard scenarios, but 24% of 21 is 5, not 8; the percentages being multiples of 4 suggest a denominator of 25, not 21. Scenario 13 GPT-4o diagnosis is "roughly 80%" in text (p. 31-32) but 60% in Fig. 14 and "6 out of 10" on p. 8. The trace ablation on p. 7 compares the mixed 13.81% to the no-trace 9.52%, rather than 18.10% vs 9.52%.
- **"Resolve" is not one metric.** Abstract mixes SRE diagnosis, CISO overall pass@1 of a different model, and FinOps mitigation (p. 1, 7, 8).
- **Root-cause scoring is entity-only.** pass@1 checks the root-cause entity; the fault condition (mechanism) is not scored (p. 30). An agent naming the right pod for the wrong reason passes.
- **MTTD/MTTR are computed over successes only** (p. 30). Llama-8B is "fastest" (p. 31) with under 1% success, so time numbers cannot be compared across models.
- **No significance numbers.** A z-test is mentioned for complexity levels, but no statistic or p-value is shown (p. 31). The trace ablation has no test.
- **Averages driven by a few scenarios.** Fig. 14 and Fig. 25 show most scenarios at 0% for all models. A per-scenario or median view would tell a different story.
- **Agent design confounded with model.** One fixed CrewAI agent; tools themselves are LLM-based (NL2X), and it is not stated which LLM powers the tools vs the planner. Low scores may reflect tool translation errors (Fig. 13: tool argument validation failure, p. 32) rather than reasoning.
- **No human, rule-based or classic RCA baseline.** We cannot tell whether 13.81% is low relative to a simple heuristic (e.g., "pick the service named in the alert").
- **Expert knowledge is left out by design.** Only a prompt plus in-context examples (p. 5-6). The paper does not test whether giving the agent runbooks or playbooks (which it describes as how real SREs work, p. 22) would help.
- **Non-determinism blamed on telemetry, not tested.** The claim that 58% vs 71% CPU readings flip outputs (p. 32) is an anecdote; GPT-4o is also non-deterministic at temperature 0 on its own.
- **Ground truth set by the authors**, including "plausible mitigation actions" (p. 3-4). No inter-rater check.
- **Harness failures.** CISO bench runner completed only 90.83-95.25% of runs (p. 48). It is not said whether failed runs count as agent failures.
- **Reproducibility claim vs closed scenarios.** "We open source all of our resources" (p. 9) vs 11 of 94 public (p. 6).
- **Cost not reported.** No tokens, dollars or LLM call counts per run.
- **"Real-world" grounding is thin.** 105 incidents examined, but only some patterns reproduced (p. 22). Most SRE faults are standard chaos faults (CPU stress, pod kill, network delay).
- **Observability modality limited.** Metrics, logs, app traces, alerts, kubectl. No host or kernel data, so CPU/memory faults are seen only through coarse metrics.

## Open questions the paper leaves

- Would procedural knowledge (runbooks, playbooks per fault class) raise pass@1? — Yes, our correct/wrong/no-blueprint ablation answers this directly.
- How should agents reason with incomplete observability (p. 7)? — Partly: kernel traces need no app instrumentation, so they cover the "80% without tracing" case. We can show diagnosis from kernel data alone.
- How much of failure is tool translation (NL2X) vs reasoning? — Our deterministic blueprint tools with a verdict line separate tool accuracy (tools-only sweep) from agent reasoning.
- Is the mechanism (fault condition) right, not just the entity? — Our blueprints state mechanism and signal; we can score mechanism, not just location.
- How much variance is from the model vs the environment? — We analyze fixed recorded traces, so the input is identical across repeats; any variance is from the agent. Useful contrast.
- Does the complexity score (Eq. 6) predict difficulty beyond Easy vs rest? — Not our focus.
- What does a run cost? — We report cost; they do not.

## How we can use it

- **Related-work sentence (draft):** "ITBench (Jha et al., 2025) benchmarks LLM agents on SRE incidents in live Kubernetes testbeds using metrics, logs, application traces and alerts; its best agent (GPT-4o) identifies the root-cause entity in only 13.8% of runs, and gives the agent no fault-specific procedure beyond a prompt and in-context examples. We instead encode expert diagnosis procedures as blueprints and work from kernel traces, which need no application instrumentation."
- **Method to borrow:**
  - Modality masking as an ablation (their with/without traces, p. 32, 38). We can mirror it: blueprint tools with and without certain kernel event groups.
  - Separate scores for location (entity) and propagation/mechanism, like FL vs FPC NTAM (p. 30). We could score root-cause class and mechanism separately.
  - Multiple runs per item with standard error (10 runs, p. 30), and report per-scenario bars like Fig. 14 to show where averages come from.
  - Hold out most scenarios from public release (p. 6); supports our frozen dev/test protocol argument.
  - JSON diagnosis report schema (Fig. 18, p. 37) as a reference for structured output.
- **Compare with our results:** Their generic agent: 13.81% diagnosis overall, 36% on Easy (p. 7-8). Our agent-with-correct-blueprint and selector accuracy can be placed against this, with the caveat that tasks, data and scoring differ (they need an exact entity in a live K8s cluster; we classify a problem type from recorded kernel traces). Do not claim a direct win; say the settings differ.
- **Weakness or reviewer comment of ours it helps fix:** PLAN.md ids not available to me; to map. Likely uses: (a) a reviewer asking "why not just evaluate on ITBench/AIOpsLab?" — answer: no kernel data, and its scenarios are mostly closed (83/94); (b) a reviewer asking about non-determinism — they saw variance even at temperature 0, so we must report repeats; (c) a reviewer saying blueprints leak the answer — ITBench shows the no-knowledge baseline is very low, so we must show the wrong-blueprint and no-blueprint arms to prove the gain is not leakage.
- **Threats a reviewer could raise against us based on it:**
  - Our problems are injected, like theirs; "real-world" grounding must be argued (our industry line-card case helps).
  - They score mitigation in a live env; we only diagnose. A reviewer may ask about mitigation.
  - They test 4-8 models; we test fewer (one API + one open). Be ready to justify.
  - Their ground truth includes propagation chains; ours is a problem label per run. A reviewer may ask whether we localize the faulty component or just name the problem class.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to agentic RCA: same task family (LLM agent diagnoses injected faults in microservices). TrainTicket is listed as one of their apps (Fig. 7, p. 24), which is also one of ours.
- Observability: they use metrics, logs, distributed traces, alerts; no kernel traces. Several of their fault classes (HighCPU, CPUStress, MemoryLeak, MemoryResourceLimit, NetworkDelay) are exactly the kind that kernel traces (sched_switch, page faults, net events) show directly, while app telemetry only shows symptoms. This is a concrete argument for our modality.
- Their trace ablation shows that losing one modality halves diagnosis (p. 38). Supports the claim that modality choice matters, and motivates testing kernel data as a modality that is always available.
- Their statement that telemetry overflows the LLM context (p. 6) supports our design of tools that reduce a trace to a verdict line before the LLM sees it.
- Knowledge encoding: ITBench has prompt + in-context examples only; playbooks appear only as a human practice (footnote, p. 22). Our blueprints are the structured version of these playbooks given to the agent.

## To verify

- Whether a peer-reviewed version exists (likely ICML 2025) and its venue, pages, DOI. Not printed in this PDF.
- Full author list order beyond what is used in the APA line (all 45 are on p. 1; check spelling of "Bhavya Bhavya").
- Which LLM powers the NL2X tools in each model run (not stated).
- Exact Easy/Medium/Hard counts for the 21 SRE scenarios (text and figures disagree, p. 22, 26, 31).
- Mapping to our PLAN.md reviewer ids (not given to me).

## Terms

- SRE (Site Reliability Engineering): the job of keeping production services available and reliable, including diagnosing and fixing incidents.
- CISO persona: in this paper, the security and compliance role that checks systems against security rules.
- FinOps: the practice of managing and optimizing cloud spending.
- CIS Benchmark: a public set of security configuration rules for systems like Kubernetes and RHEL.
- Kyverno / OPA Rego: policy engines that check Kubernetes or other configs against rules written as code.
- Scenario: one benchmark problem, made of an environment, an injected fault, a triggering alert and a goal.
- pass@1: the chance that a single attempt is correct, estimated from several runs.
- NTAM (Normalized Topology-Aware Match): a 0-1 score that gives partial credit when the predicted root cause is close to the true one in the system topology graph.
- Fault propagation chain: the sequence of components a fault passes through, from root cause to the visible alert.
- MTTD / MTTR: mean time to diagnosis and mean time to repair, in seconds.
- Golden signals: four standard service health indicators (latency, traffic, errors, saturation) used for alerts.
- POMDP: a model where an agent acts in an environment it can only partly observe.
- ReAct: an agent loop that alternates reasoning steps and tool actions.
- Reflection (in agents): feeding errors or linter output back to the LLM so it can fix its own output.
- NL2Kubectl (and NL2Traces, NL2Logs, NL2Metrics): tools that use an LLM to turn a natural-language request into a query or command.
- Playbook / runbook: a written or scripted step-by-step procedure for handling a known operational problem.
- Kind cluster: a small Kubernetes cluster that runs inside Docker on one machine.
- OpenCost: an open-source tool that assigns cloud cost to Kubernetes workloads.
