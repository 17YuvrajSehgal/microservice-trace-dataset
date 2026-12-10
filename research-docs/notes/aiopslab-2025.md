# AIOpsLab: a framework and benchmark to evaluate LLM agents on cloud incidents

## Citation

- **APA:** Chen, Y., Shetty, M., Somashekar, G., Ma, M., Simmhan, Y., Mace, J., Bansal, C., Wang, R., & Rajmohan, S. (2025). AIOpsLab: A holistic framework to evaluate AI agents for enabling autonomous clouds. *arXiv preprint arXiv:2501.06706* (v1).
- **In-text:** (Chen et al., 2025)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/aiopslab-2025/paper.pdf`
- **Version:** preprint (arXiv:2501.06706v1 [cs.AI], 12 Jan 2025, printed on p. 1). The PDF has no venue line. A later published version may exist; page numbers and numbers in tables may differ there.
- **Cite key:** chen2025aiopslab

```bibtex
@article{chen2025aiopslab,
  author  = {Chen, Yinfang and Shetty, Manish and Somashekar, Gagan and Ma, Minghua and Simmhan, Yogesh and Mace, Jonathan and Bansal, Chetan and Wang, Rujia and Rajmohan, Saravan},
  title   = {AIOpsLab: A Holistic Framework to Evaluate AI Agents for Enabling Autonomous Clouds},
  journal = {arXiv preprint arXiv:2501.06706},
  year    = {2025},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

AIOpsLab is the best-known benchmark for LLM agents doing detection, localization, RCA and mitigation on live microservices. Reviewers will ask "why not AIOpsLab?". It is our main related-work and positioning anchor: it gives agents metrics, logs and Jaeger traces only (no kernel traces), its faults are mostly misconfigurations and auth errors (not performance problems), and its agents get no expert procedure. Use it in intro, related work, and the evaluation-design discussion (single runs, tiny per-task n).

## At a glance

| Item | Detail |
| --- | --- |
| Type | tool + benchmark (with a small empirical evaluation) |
| Data source | Live deployments of DeathStarBench HotelReservation and SocialNetwork on Kubernetes, with wrk2 workload and injected faults (p. 2, 5) |
| Scope (country, system, domain) | Cloud microservices, Kubernetes, AIOps incident lifecycle |
| Period | Not stated |
| Sample size (N, unit) | Claimed 48 problems from 10 fault types (p. 7); per-task percentages imply 59 scored problem instances (13 detection, 13 localization, 22 RCA, 11 mitigation, my calculation from Table 4, p. 9). One run per agent per problem (no repeats reported). |
| Main method | Orchestrator with an Agent-Cloud Interface (ACI): get_logs, get_metrics, get_traces, exec_shell, submit; session API where agents implement get_action(state) (p. 3-4) |
| Evaluation (metric, baseline) | Accuracy (correctness), time, steps, input/output tokens. Agents: GPT-4-turbo with shell, GPT-3.5-turbo with shell, ReAct, a simplified re-implementation of FLASH. Non-LLM baselines: MKSMC (detection), RMLAD and PDiagnose (localization) (p. 6-7) |
| Main finding (one line, with number) | Best agent (FLASH) reaches 59.32% overall; RCA tops out at 45.45% (ReAct) and mitigation at 54.55% (FLASH) (p. 8-9) |

## Section-by-section notes

### Abstract

- Proposes "AgentOps": agents that manage the whole incident lifecycle, leading to self-healing clouds (p. 1).
- AIOpsLab deploys microservices, injects faults, generates workload, exports telemetry, and gives agents an interface. They evaluate "state-of-the-art LLM agents" on the benchmark it creates (p. 1).

### 1. Introduction

- Motivation: cloud outages are costly ($100 million in one hour for Amazon, cited from a news article, p. 1).
- Gap they claim: Dev side has benchmarks (SWE-bench, HumanEval, WebArena), Ops side does not (p. 1-2).
- Existing pieces (observability tools, app suites, chaos engineering) are not integrated (p. 2).
- Existing AIOps benchmarks are static datasets (metric time series) or fixed Q&A (OpsEval); they do not capture dynamic environments (p. 2).
- Prior agent work (RCAgent, Zhang et al. 2024a) uses proprietary data (p. 2).
- They design "problems" organized by a task taxonomy and want "fine-grained root causes", not just performance or crash failures (p. 2). Note: they explicitly treat plain performance faults as less interesting because they "cannot be further analyzed or mitigated" (p. 2). Our paper is exactly about diagnosing performance problems, so this is a contrast point.
- Implementation: two DeathStarBench apps, ChaosMesh fault library, Prometheus, Jaeger, Filebeat/Logstash, Helm and Kubernetes APIs (p. 2).
- 48 problems, four agents, agent registration in under 100 lines of code (p. 2). Public release promised, link "will be provided" (p. 2).

### 2. AIOpsLab

#### 2.1 Problem Definition
- Problem P = <T, C, S>: task, context, expected solution (oracle) (p. 3).
- Four task types: detection, localization, root cause analysis, mitigation (p. 3).
- Context C = <E, I>. E (service, fault model, workload model) is hidden from the agent. I (service and task description, API docs) is given; logs, metrics, traces are queryable at runtime (p. 3).
- Mitigation is scored by the state of the whole system after the fix (are all services up), not only the faulted resource (p. 3).
- Example 2.1: Kubernetes target-port misconfiguration, a localization task where the answer is "user-service", scored by exact string match (p. 3).

#### 2.2 Orchestrator
- 2.2.1 ACI: a small, documented API set, because raw cloud interfaces carry irrelevant information that distracts agents (p. 3). Default APIs: get_logs, get_metrics, get_traces, exec_shell (shell with "security policy filters") (p. 4). API docstrings are auto-extracted and given as context (p. 4). Agents can scale, redeploy, patch through privileged access (p. 4).
- 2.2.2 Session interface: one session per agent per problem; the agent only needs `async def get_action(state: str) -> str` (p. 4). Example 2.3 uses max_steps=10 (p. 4).
- 2.2.3 Other interfaces: Helm deploys services; wrk2 workload generator, can replay "industry workloads" (no detail on which) (p. 5). Evaluators: TTD, steps, tokens, optional LLM-as-judge of trajectories, and user-defined metrics. Full trajectories logged (p. 5).

#### 2.3 Cloud Services
- HotelReservation (Go, gRPC) and SocialNetwork (28 microservices incl. Memcached, MongoDB, Redis) (p. 5).

#### 2.4 Task-oriented Fault Library
- 2.4.1 Taxonomy (Table 1): Level 1 detection, 2 localization, 3 RCA (two sub-tasks: system layer and fault type), 4 mitigation. Higher level = harder (p. 5).
- 2.4.2 Symptomatic faults: performance degradation and crashes (latency, resource exhaustion, outages), injected with ChaosMesh. Used only for detection and localization because they "do not have" a deeper root cause (p. 5-6).
- 2.4.3 Functional faults: misconfiguration, auth revoke, bugs; these support all four levels (p. 6). Example: revoke MongoDB admin privileges on mongodb-geo, so the Geo service logs "Not authorized" errors (Figure 4, p. 6). Each injector has a matching recover function (p. 6).

#### 2.5 Observability
- Jaeger traces, logs via kubectl or Filebeat/Logstash, Prometheus metrics (p. 6).
- Data can be exported offline for non-agent AIOps methods (p. 6).
- Says developers "can also design and expose low-level system information (such as syscall logs)" (p. 6). This is only a possibility; no kernel or syscall data is used in the evaluation.

### 3. Evaluation

#### 3.1 Evaluation Setup
- Four LLM agents: GPT-4-turbo with shell, GPT-3.5-turbo with shell, ReAct, and FLASH. "Naive" agents, no fine-tuning (p. 6-7).
- FLASH was not public, so they built "a simplified version that retrospectively generates insights after each step" (p. 7). So the FLASH numbers are not the real FLASH.
- ReAct's backing model is not named in this section (to verify).
- Non-LLM baselines: MKSMC (detection), RMLAD and PDiagnose (localization), given multimodal telemetry (p. 7).

#### 3.2 Metrics
- Correctness (accuracy), Time/Steps (TTD, TTM; steps = interactions with AIOpsLab, not LLM calls), Cost = input + output tokens (p. 7).

#### 3.3 Problem Pool
- "48 problems ... With six agents, we evaluate a total of 288 cases" (p. 7). But only four LLM agents plus three non-LLM methods are reported, so "six agents" does not match anything in the paper.
- Table 2: 10 faults. Functional faults 1-7 make problems at all four levels; symptomatic faults 8-9 at levels 1-2; Noop (no fault) at level 1 (p. 7).
- Task format: detection is yes/no; localization is a service or pod name; RCA is system layer + fault type (e.g., misconfiguration vs operation error); mitigation is acting on the live system (p. 7).
- Extensibility: Fault 2 can target 10 services; they use user-service, text-service, post-storage-service (p. 7-8). Faults 3, 4, 1 need scripts or Helm/config-map changes; Fault 5 (buggy image) cannot be reused (p. 8).

#### 3.4 Performance Results
- Table 3 overall: FLASH 59.32%, ReAct 55.93%, GPT-4 49.15%, GPT-3.5 15.25% (p. 8).
- Only FLASH gets all detection problems right (p. 8).
- Localization uses top-1 and top-3, because agents may list several services (p. 8).
- RCA and mitigation are the hardest. GPT-3.5 fixes zero mitigation problems (p. 8).
- "none of the agents consistently achieve high problem-solving accuracy across four task categories" (p. 8).

#### 3.5 Influence of the Step Limit
- Figure 5: accuracy at step limits 3, 5, 10, 15, 20. FLASH and ReAct improve with more steps; GPT-3.5 flat after 5 (p. 8).
- Claim: accuracy plateaus, so "self-repair with environment feedback can saturate quickly for AIOps problems" (p. 8). They contrast with Dev tasks where linters and tests give rich feedback. They call for planning, better intermediate feedback, and methods beyond self-repair (p. 8).

#### 3.6 Agent Behavior
- All LLM agents beat the non-LLM methods on detection and localization (p. 8).
- Figure 6: get_logs is the most used telemetry API, then metrics, then traces; FLASH never calls get_traces (p. 8-9).
- Table 5: shell commands used. ReAct mostly ls (26) and cat (30); FLASH ls (8), cat (10), echo (3) (p. 9).
- 3.6.1 Wasted steps: repeated calls, non-existent APIs, multi-agent chatter. They mention `speaker_selection_method` round_robin vs auto, "a maximum of ten communication rounds per step" (p. 9). This sounds like an AutoGen multi-agent setup, but no multi-agent agent is described in 3.1. Unexplained.
- 3.6.2 Information overload: successful cases use get_metrics and get_traces sparingly (Figure 7). Agents `cat` raw metric/trace files into the context, which floods the window and wastes tokens. They expect agents to need "more refined telemetry data processing and filtering mechanisms" (p. 9).
- 3.6.3 Invalid API usage: GPT-3.5 repeats malformed calls, up to 14 times in a 20-step case, with "I apologize for the error" (p. 10). ReAct self-corrects (example on p. 10).
- 3.6.4 False positives: on the two Noop problems, only GPT-4 says "normal"; others report faults, mistaking normal workload for a fault (p. 10).

### 4. Discussion
- ACIs act as guard-rails; users can define problems for their own systems (p. 10).
- Can add anomaly-detection workloads and labeling tasks (p. 10).
- Binary detection can be right for the wrong reason: one agent "detected" an anomaly but explained it using a normal, unrelated workload. They suggest LLM-as-judge to compare reasoning with the problem description (p. 10). No such judging is reported in results.

### 5. Related Work
- AgentOps: fine-tuned GPT (Ahmed et al. ICSE'23), RCACopilot, RCAgent, MonitorAssistant, Xpert. Gap: no public code, private data, no unified benchmark (p. 10).
- AIOps benchmarks: static metric datasets (ADBench, AnomalyBench) or Q&A (OpsEval); not interactive (p. 10).
- Very short. No discussion of RCA datasets from microservices (e.g., multimodal RCA datasets) or of kernel-level diagnosis.

### 6. Conclusion
- Restates the framework and 48-problem suite with four agents (p. 10). No future-work or limitations section.

### References (p. 10-14)
- Read through. Useful pointers for us: RCACopilot (Chen et al., EuroSys'24), RCAgent (arXiv 2310.16340), FLASH (Zhang et al. 2024b, no venue printed), Zhang et al. 2024a (in-context learning GPT-4 RCA, FSE'24 companion), Simonsson et al. 2021 (observability and chaos on system calls in Docker, FGCS), OpsEval.

## Tables and figures explained

All figures and tables were viewed as page images (pages 4-9). Figure 1 (p. 3, lifecycle sketch) was read from text only; it carries no result.

- **Figure 2 (p. 4)**: architecture. Agent registers, acts, submits; Orchestrator drives fault generator, workload generator, telemetry collector, evaluator. Useful as a reference design, no numbers.
- **Figure 3 / Table 1 (p. 5)**: fault categories (symptomatic: network loss, pod failure; functional: application, virtualization) and four task levels.
- **Figure 4 (p. 6)**: revoke-auth fault on mongodb-geo, error shows at Geo. Shows the faults are "error-log visible".
- **Table 2 (p. 7)**: 10 faults. Problem counts are 4, 12, 8, 8, 4, 4, 4, 2, 2, 2. These sum to **50, not 48** (my addition). Only two fault types (NetworkLoss, PodFailure) are performance-like, and both are only used for detection/localization. None is CPU, memory, I/O, lock or scheduling contention.
- **Table 3 (p. 8)**: overall accuracy. Back-calculation shows the denominator is 59: 29/59 = 49.15% (GPT-4), 9/59 = 15.25%, 33/59 = 55.93% (ReAct), 35/59 = 59.32% (FLASH). The overall numbers match the per-task tables only if localization is scored by Acc@3 (ReAct: 10+9+10+4 = 33). So the headline accuracy uses the lenient top-3 localization. The gap between FLASH and ReAct is 2 problems out of 59. With one run each, that gap is not meaningful. Time is in seconds; tokens are input+output averages. FLASH is about 3.5x slower than GPT-4 (99.6 s vs 28.6 s) for +10 points.
- **Table 4 (p. 9)**: per task.
  - (a) Detection, n = 13 (69.23% = 9/13). FLASH 100%, ReAct 76.92%, GPT-4 69.23%, GPT-3.5 23.07%, MKSMC 15.38% (2/13). One problem = 7.7 points.
  - (b) Localization, n = 13. Acc@1: GPT-4 61.54%, ReAct 53.85%, FLASH 46.15%, GPT-3.5 30.77%, PDiagnose 15.38%, RMLAD 7.69%. At top-1 the plain GPT-4 shell agent is best; ReAct is best only at top-3.
  - (c) RCA, n = 22 (40.90% = 9/22; probably 11 problems x 2 sub-tasks, my inference). ReAct 45.45%, GPT-4 40.90%, FLASH 36.36%, GPT-3.5 9.09%. Even the best agent gets the fault layer/type wrong more than half the time, and RCA here is only a coarse label (layer + type), not a mechanism.
  - (d) Mitigation, n = 11 (27.27% = 3/11). FLASH 54.55% (6/11) at 216 s, ReAct 36.36%, GPT-4 27.27%, GPT-3.5 0%. ReAct uses about 29k input tokens per problem.
  - Non-LLM baselines only appear in detection and localization. They take about 1-2 s. They are given exported telemetry, not tuned to this setting, so the large LLM win may partly be a weak-baseline effect.
- **Figure 5 (p. 8)**: accuracy vs step limit K (3, 5, 10, 15, 20). Read from the plot: at K = 3 all agents are near 0-0.15; at K = 5 GPT-4 ~0.42, FLASH ~0.30, ReAct ~0.07, GPT-3.5 ~0.15; at K = 20 FLASH ~0.59, ReAct ~0.56, GPT-4 ~0.49, GPT-3.5 ~0.15. GPT-4 is nearly flat after K = 5; ReAct keeps climbing. So the "plateau" claim holds for GPT-4 and GPT-3.5, but ReAct and FLASH are still rising at 20. Table 3 values match K = 20.
- **Table 5 (p. 9)**: shell command counts. ls and cat dominate. Agents explore files, not run analysis code (py = 0, awk = 3).
- **Figure 6 (p. 9)**: action share. ReAct: get_logs 25.5%, get_metrics 5.8%, get_traces 4.1%, others 16.4%, K8S 48.2%. FLASH: 35.1%, 1.3%, 0.0%, 5.4%, 58.1%. Kubernetes commands plus logs are about 74-93% of actions. Traces and metrics are almost unused. This fits the fault set: the faults show up in kubectl state and error logs.
- **Figure 7 (p. 9)**: action share in successful vs failed cases. Successful: get_metrics 2.6%, get_traces 2.6%, get_logs 16.7%, kubectl other 25.6%. Failed: get_metrics 8.2%, get_traces 5.8%, get_logs 17.4%, kubectl other 16.9%. Metrics/traces use is 2-3x higher in failures. This is correlation only: harder problems may push agents to metrics, so it does not prove metrics hurt.

## Key findings to cite (with page numbers)

- AIOpsLab evaluates agents on detection, localization, RCA and mitigation on live DeathStarBench apps (p. 2-3, 5).
- Best overall accuracy 59.32% (FLASH re-implementation), GPT-4 with shell 49.15%, GPT-3.5 with shell 15.25% (p. 8).
- RCA best 45.45% (ReAct); mitigation best 54.55% (FLASH); GPT-3.5 0% on mitigation (p. 9).
- LLM agents beat non-LLM AIOps methods on detection and localization (e.g., MKSMC 15.38% detection; RMLAD 7.69% localization) (p. 8-9).
- Accuracy plateaus with more steps for some agents; "self-repair with environment feedback can saturate quickly for AIOps problems" (p. 8).
- Agents dump raw metrics and traces with cat, overflowing context; authors call for better telemetry processing and filtering (p. 9).
- Only GPT-4 correctly says "no fault" on the Noop problems; others give false positives (p. 10).
- Agents can be right on detection for the wrong reason (p. 10).

## Quotable sentences

> "humans can reliably ignore irrelevant information, which can prove distracting for agents and hamper performance." (p. 3)

> "self-repair with environment feedback can saturate quickly for AIOps problems." (p. 8)

> "using these telemetry APIs without careful consideration or analysis can add more noise into the agents' reasoning, possibly leading to token exhaustion." (p. 9)

> "We expect more refined telemetry data processing and filtering mechanisms to be implemented in the agents to avoid this issue in the future." (p. 9-10)

> "Developers can also design and expose low-level system information (such as syscall logs) to agents using AIOPSLAB's interface." (p. 6)

> "none of the agents consistently achieve high problem-solving accuracy across four task categories" (p. 8)

## Methodology weaknesses and things glossed over

- **Problem count does not add up.** Text says 48 problems (p. 7). Table 2 sums to 50. Per-task percentages imply 59 scored items. "Six agents ... 288 cases" (p. 7) matches no agent list in the paper. A reader cannot tell what exactly was run.
- **One run per problem, no variance.** No repeats, seeds, or confidence intervals. LLM outputs vary run to run. With n = 11 to 13 per task, one problem moves accuracy by 8-9 points. The FLASH vs ReAct gap (2 problems overall) is noise-level.
- **Headline uses lenient scoring.** Overall accuracy in Table 3 silently uses Acc@3 for localization (my back-calculation). At Acc@1, FLASH drops from 61.54% to 46.15% in localization.
- **FLASH is not FLASH.** It is the authors' simplified re-implementation (p. 7). Results should not be read as FLASH's real performance.
- **Backing model of ReAct and FLASH not stated** in the evaluation setup. Model versions, temperature, prompts are not given. Hard to reproduce.
- **Fault set is narrow and log-visible.** 7 of 10 faults are misconfigurations or auth/permission errors that show in kubectl state or error logs. Only network loss and pod failure are symptomatic, and only for levels 1-2. No CPU, memory, I/O, lock, scheduling or noisy-neighbour faults. The claim that symptomatic faults "do not have" a root cause (p. 6) is questionable; performance problems have real mechanisms (contention, throttling) that need diagnosis.
- **RCA is a coarse label.** Level 3 asks for system layer + fault type (p. 7). It does not check the mechanism or evidence.
- **Correctness only, no reasoning check.** They admit agents can be right for the wrong reason (p. 10) but do not measure how often.
- **Contradiction on detection.** FLASH has 100% detection (p. 9), but the Noop text says only GPT-4 got the no-fault cases right and "the others report false positives" (p. 10). If Noop problems are in the 13 detection items, FLASH cannot be 100%. Not explained.
- **Weak non-LLM baselines.** MKSMC, RMLAD, PDiagnose run once, with no tuning described, and only on levels 1-2 (p. 7, 9).
- **Multi-agent behaviour discussed without a multi-agent agent.** The round_robin / auto speaker discussion (p. 9) refers to a setup not described in 3.1.
- **No leakage discussion.** Faults like "user-service target port" are simple and public; the same apps (DeathStarBench) are widely used. No held-out split; there is nothing to train, but prompt design against these problems is not controlled.
- **Cost only in tokens.** No dollar cost or wall-clock overhead of the environment.
- **Release not yet available** in this version (p. 2 footnote).

## Open questions the paper leaves

- Do agents do better on performance problems (contention, throttling) where the evidence is in low-level signals, not error logs? Our work answers this directly with kernel traces and 79 problems.
- Does giving the agent a structured, expert-written procedure fix the "wasted steps" and "information overload" failures? Our correct / wrong / no blueprint ablation answers this.
- Does pre-processing telemetry into small, decision-ready outputs help (their p. 9 wish)? Our per-blueprint tools with a verdict line are such a mechanism; we can measure tokens and accuracy with and without them.
- How stable are the results across repeated runs? We can report repeats and variance.
- Is the agent right for the right reason? We can check evidence lines in the agent's answer against the blueprint's signal.
- Would kernel / syscall data help, as they suggest is possible (p. 6)? Our paper is a concrete answer.

## How we can use it

- **Related-work sentence (draft):** AIOpsLab (Chen et al., 2025) provides an interactive benchmark where LLM agents detect, localize, diagnose and mitigate injected faults in DeathStarBench microservices using metrics, logs and distributed traces; its faults are mainly misconfigurations and access errors, and agents receive no structured diagnosis knowledge. In contrast, we target performance problems whose evidence lives in kernel traces, and we give the agent an expert-written blueprint with its own analysis tools.
- **Method to borrow:**
  - The P = <T, C, S> problem formalism (task, hidden environment vs. visible information, oracle) to describe our problems cleanly (p. 3).
  - Report steps, time and input/output tokens per agent per task, as in Table 4 (p. 9).
  - A no-fault (Noop) control to measure false positives (p. 10). We should report false alarms on healthy runs.
  - Step-limit sweep (Figure 5) as a cheap analysis of how much budget the agent needs.
  - Action-distribution analysis in success vs failure (Figure 7) for our agent's tool calls.
- **Compare with our results:** Their best RCA accuracy is 45.45% on a coarse layer+type label (p. 9), and agents rarely use traces or metrics (p. 9). If our blueprint agent reaches much higher accuracy on mechanism-level root causes from kernel traces, that is a strong contrast. Be careful: the tasks differ, so present it as context, not a head-to-head.
- **Weakness or reviewer comment of ours it helps fix:** (no PLAN.md ids given to me; to map later)
  - Reviewer: "Why not evaluate on AIOpsLab?" Answer: its faults are not performance problems, it has no kernel modality, and its RCA label is coarse. We could still port one or two blueprints to an AIOpsLab-style setup as external validity, if time allows.
  - Reviewer threat it raises against us: single runs and tiny per-class n. We should not repeat it. Report repeats, variance, and per-problem counts.
  - Reviewer threat: "right for the wrong reason". We should check evidence, not only the final label.
  - Their finding that raw telemetry floods the context supports our design choice of tools that reduce a trace to a verdict line.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on agentic RCA: same task family (LLM agents on microservice incidents), same evaluation axes (accuracy, steps, tokens).
- Observability: uses metrics (Prometheus), logs (Filebeat/Logstash/kubectl), app traces (Jaeger). No kernel traces. It only says syscall logs "can" be exposed (p. 6). This is the gap our kernel-trace work fills.
- Expert knowledge: none encoded. Agents get API docs and a problem description only. FLASH's "hindsight insights" are the closest thing, and they are generated by the model, not written by experts. Our blueprints (root cause, mechanism, signal, decision rule tool, procedure, limits) are the explicit alternative.
- Their failure modes (wasted steps, raw data overload, invalid calls) are what our blueprint procedure and focused tools aim to prevent.

## To verify

- Final published venue and version (the PDF is arXiv v1; a conference version may exist with different numbers and problem counts). Do not guess.
- Which LLM backs ReAct and the simplified FLASH.
- Whether the Noop problems are counted inside the 13 detection items (affects the FLASH 100% vs false-positive contradiction).
- Exact reason for 48 (text) vs 50 (Table 2) vs 59 (implied by percentages).
- The public repository link (not given in this version).

## Terms

- AIOps: using AI/ML to automate IT operations tasks such as detecting, locating and fixing incidents.
- AgentOps: the authors' name for LLM agents that handle the whole incident lifecycle on their own.
- Agent-Cloud Interface (ACI): a small, documented set of API calls the agent uses to observe and act on the cloud system.
- Orchestrator: the AIOpsLab component that deploys the app, injects faults, runs the workload, talks to the agent and scores it.
- DeathStarBench: a public suite of microservice benchmark apps (e.g., HotelReservation, SocialNetwork).
- ChaosMesh: a Kubernetes tool that injects faults such as network loss or pod failure.
- wrk2: an HTTP load generator that sends requests at a fixed rate.
- Symptomatic fault: a fault seen only through symptoms (latency, crash, outage) in AIOpsLab's terms.
- Functional fault: a fault with a specific cause such as a misconfiguration, a revoked permission or a code bug.
- Noop problem: a test case with no injected fault, used to check for false alarms.
- ReAct: an agent style where the model alternates between a reasoning step and a tool action.
- FLASH: a workflow agent for recurring incidents that writes "hindsight" notes from past steps (here re-implemented in simplified form).
- Acc@k: a localization answer counts as correct if the true service is in the agent's top k guesses.
- TTD / TTM: Time-to-Detect and Time-to-Mitigate, how long until the fault is found or fixed.
- LLM-as-judge: using a language model to grade another model's reasoning or answer.
