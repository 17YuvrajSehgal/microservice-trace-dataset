# SREGym: a live benchmark for AI SRE agents with noise and cross-stack faults

## Citation

- **APA:** Clark, J., Su, Y., Pial, S. M. R., Tian, Y., Gniedziejko, L., Jacobsen, H.-A., Chen, Y., & Xu, T. (2026). SREGym: A live benchmark for AI SRE agents with high-fidelity failure scenarios. *40th Conference on Neural Information Processing Systems (NeurIPS 2026), Track on Evaluations and Datasets*. arXiv:2605.07161v4.
- **In-text:** (Clark et al., 2026)
- **PDF:** `research-docs/papers/round1/Clark_2026_SREGym.pdf`
- **Version:** preprint, arXiv:2605.07161v4, dated 15 Nov 2026 (p. 1). The footer says NeurIPS 2026 E&D track (p. 1). Page numbers here are the arXiv PDF pages (32 pages incl. NeurIPS checklist). The proceedings version may have different pages.
- **Cite key:** clark2026sregym

```bibtex
@inproceedings{clark2026sregym,
  author    = {Clark, Jackson and Su, Yiming and Pial, Saad Mohammad Rafid and Tian, Yifang and Gniedziejko, Lily and Jacobsen, Hans-Arno and Chen, Yinfang and Xu, Tianyin},
  title     = {{SREGym}: A Live Benchmark for {AI} {SRE} Agents with High-Fidelity Failure Scenarios},
  booktitle = {Proceedings of the 40th Conference on Neural Information Processing Systems (NeurIPS), Track on Evaluations and Datasets},
  year      = {2026},
  pages     = {},
  doi       = {},
  note      = {arXiv:2605.07161v4}
}
```

## Why it matters for our paper (2-4 lines)

SREGym is the newest and strongest "live" SRE agent benchmark (successor to AIOpsLab and ITBench, same group). It is the main benchmark a reviewer will ask us to compare with. Use it in the intro and related work (agents fail on low-level OS/hardware faults, p. 8), in evaluation design (noise, LLM judge with a checklist, 3 runs), and in threats to validity. It has no kernel trace modality and no expert-knowledge encoding, which is exactly our gap.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Benchmark / tool, plus an empirical evaluation of agents |
| Data source | Live Kubernetes cluster with fault and noise injectors; no static dataset (p. 3-5) |
| Scope (country, system, domain) | Cloud-native microservices on Kubernetes: DeathStarBench (Hotel Reservation, Social Network), Train Ticket, Astronomy Shop, two in-house apps; MongoDB, TiDB, Kafka, MySQL, Valkey (p. 4) |
| Period | Not stated. Machines from CloudLab (p. 29) |
| Sample size (N, unit) | 90 problems; 4 agent-model pairs; 3 runs per problem per pair; clean and noisy conditions (p. 6-7). About 2,160 runs total (my arithmetic, not stated) |
| Main method | Problem = (environment, agent interface, faults+noises, oracles). Agents diagnose in natural language, then mitigate on the live system (p. 3-4) |
| Evaluation (metric, baseline) | Diagnosis success (checklist LLM judge, 9 yes/no questions, pass at 7/9), mitigation success (problem-specific programmatic oracle), E2E (both), time to diagnose/mitigate, tokens (p. 6-7). No non-LLM baseline |
| Main finding (one line, with number) | E2E success falls from 57.8-63.7% on problems ported from older benchmarks to 15.4-28.2% on the 13 new cross-stack / compound problems (p. 8) |

## Section-by-section notes

### Abstract

- Agentic SRE = AI agents that diagnose and mitigate production failures (p. 1).
- Existing SRE benchmarks are "oversimplified" and hard to extend (p. 1).
- SREGym: live system, fault injectors, (1) faults at many layers, (2) ambient noise, (3) failure modes like metastable and correlated failures (p. 1).
- 90 problems. Up to 40% difference in end-to-end results across failure types (p. 1).

### 1. Introduction

- Motivation: AI-generated code has 1.7x more defects; 43% of AI code changes escape testing (p. 1). These are blog/survey sources ([58], [23]), not peer-reviewed.
- SRE needs reasoning over config, metrics, logs, distributed traces (p. 1). Kernel traces are not mentioned as a modality anywhere.
- Gaps in prior work: static Q&A datasets test only knowledge; RCA datasets (OpenRCA etc.) do not test mitigation; AIOpsLab and ITBench are live but focus on application-layer faults and inject one fault into a clean system (p. 1-2).
- Lower-layer faults (OS, hardware) "are known to be harder to address" (p. 2).
- Fig. 1 (p. 2): Astronomy Shop problem. Fault: frontend loses the CART_ADDR environment variable. Noise: memory pressure on product-catalog. Stratus (Sonnet-4.6) fixates on the 20 MiB memory limit and fails. Codex (GPT-5.4) checks cart traces, finds the missing variable, and succeeds.
- Headline numbers: diagnosis 38.1-72.6%, mitigation 40.4-78.5% across agent-model pairs (p. 2).
- Footnote 2 (p. 2): uses Avizienis/Laprie fault-error-failure terms. Fault = root cause; error = abnormal behavior; failure = user-visible.
- Used in Devin Oncall and Datadog Scout 1.0 releases (p. 3).

### 2. SREGym (design principles)

Four principles (p. 3):
- Noisy, eventful environments. A clean system is unrealistic and too easy.
- "Simulating faults, not symptoms." Chaos tools create symptoms that are fixed only by stopping the tool.
- Composability. Faults and noises are orchestrated in one runtime, not Ansible scripts.
- Usability and extensibility. Push-button, with an extension API.

Fig. 2 (p. 3): agents (Stratus, Codex, Claude Code) connect through MCP tools to a Kubernetes environment; a data collector gives trace, log, metric, state; fault/noise injectors cover HW faults, code bugs, bad ops, misconfigs; a coordinator runs problems; oracles score diagnosis and mitigation; leaderboard.

### 2.1 Problem definition

- P = (E, I, F, O): environment, agent interface, faults and noises, oracles (p. 3).
- Noises are a subset of F: "transient, low-impact disturbances that an agent must distinguish from the root cause(s)" (p. 3).
- Two submissions: a natural-language diagnosis (triggers diagnosis oracle), then a "done mitigating" signal (triggers mitigation oracle on the live state) (p. 3-4).
- Fig. 3 (p. 4): a problem is a short Python class: app, root-cause text, oracles, and an `inject_fault` method that calls an injector.

### 2.2 System environments

- Kubernetes, Docker containers, Helm, Kubernetes operators manage apps (p. 4).
- Apps: DeathStarBench, Train Ticket, Astronomy Shop, a satellite orbit simulator, a flight booking service (p. 4). No Sock Shop.
- Each app has a workload generator (p. 4). Workload details (rates, mix) are not given except 3000 req/s in the metastable example (p. 5).

### 2.3 Agent interface

- MCP servers: metrics (Prometheus), logs (Loki), traces (Jaeger), cluster control (kubectl), submission (p. 4).
- Raw endpoints also exposed for custom tools (p. 4).
- No architecture assumption; only a `submit()` call needed (p. 4, p. 9). Footnote 3 criticises AIOpsLab for splitting detection, localization, RCA, mitigation into separate scored tasks (p. 4).
- Important for us: there is no kernel-level observability tool for the agent. The agent can only reach the kernel through kubectl exec or shell, if at all.

### 2.4 Creating problems by composing faults

- 47 fault primitives, 139 deployable services, 5 apps; 3,623 valid (fault, component) pairs; 90 curated problems = about 2.5% of the space (p. 5, p. 18).
- Table 1 (p. 4), fault mechanisms -> simulated faults:
  - kill process/pod -> fail-stop
  - stress hardware (stress-ng) -> fail-slow
  - fail syscall via eBPF -> OS/hardware faults
  - corrupt disk sector (dm-dust) -> disk sector errors
  - fault in deploy.yaml -> service mis-deployment
  - fault in app config -> app misconfiguration
  - fault in K8s config -> K8s misconfiguration
  - buggy app code -> code bugs
  - buggy app operator -> misoperations
  - increase client load -> service overload
- Table 1 noise mechanisms (p. 4): pause/restart unrelated pods (transient pod failures), inject latency / drop packets (network delay, jitter), stress node resources (noisy neighbors).
- Noise definition: "transient, self-recovering disturbances ... they are not failure root causes" (p. 5). Injected on a configurable schedule (p. 5).
- Failure modes (p. 5):
  - Metastable: gRPC timeout 50 ms and 30 retries, load 3000 req/s on Hotel Reservation, then transient CPU stress triggers a retry storm (Fig. 4a).
  - Concurrent: scheduler misconfig makes the Jaeger pod unschedulable, plus a port misconfig breaks UserID on Social Network. The agent must prioritise the user-facing one (Fig. 4b).
  - Correlated: many components fail from one shared cause (p. 5). No concrete example in the main text; the heatmap lists "faulty image correlated" and "update incompatible correlated" (p. 24).

### 2.5 Evaluation oracles

- Exact-label matching is brittle; ITBench's topology-aware matching needs costly propagation-graph labels (p. 6).
- Diagnosis oracle: checklist LLM-as-a-judge. 9 yes/no questions in 3 dimensions, each dimension weighted 1/3, pass if S >= 7/9, which "prevents a submission from passing while missing an entire dimension" (p. 6).
- Dimensions: fault localization (right component, not a downstream victim), fault characterization (right mechanism and concrete values, e.g. the wrong port), failure scope (no over- or under-blame) (p. 6). Full checklist in Appendix A (p. 17).
- Judge validation (Table 2, p. 6): 100 stratified agent diagnoses. Sonnet-4.6 vs human: agreement 0.95, kappa 0.90. GPT-5.4 vs human kappa 0.70; Kimi K2.5 vs human kappa 0.76; GPT-5.4 vs K2.5 kappa 0.94.
- The "human" is one internal SRE expert who is a co-author (p. 32).
- Mitigation oracle: problem-specific; checks fault resolved and system healthy, using user request success rate and system state (p. 6).

### 3. Results (setup)

- Agents: Stratus (an SRE multi-agent system from the same group [32]) with Sonnet-4.6 and with Kimi K2.5; Claude Code with Sonnet-4.6; Codex with GPT-5.4 (p. 6).
- 3 runs per problem per pair. Judge is Sonnet-4.6 for all (p. 6).
- Noise schedule: "we randomly inject two noise patterns every five minutes, each lasting two minutes" (p. 7). Done by the framework, not per problem.
- Agent timeout 1800 s; timed-out runs count as 1800 s for TTD/TTM (p. 7).

### 3.1 Overall results

- Table 3 (p. 7), see below. Claude Code has best E2E (60.7% clean). Stratus-Sonnet has best mitigation (78.5%), credited to its undo-and-retry. Stratus-Kimi is lowest (p. 7).
- Tokens: Claude Code uses 1.81x more tokens than Stratus with the same model; Codex at least 2.44x more. Reason given: Stratus preprocesses observability data (p. 7).
- Noise: diagnosis drops for every pair; mitigation is more robust (p. 7).
- "Greedy" behavior: agents "always treat the first plausible anomaly as the target failure (which can be a noise)"; some found the real root cause evidence and ignored it (p. 7).

### 3.2 Results on new failure scenarios

- Table 4 (p. 8): ported (n=34), similar new (n=43), new failures (n=13).
- Ported and similar problems give similar scores. New failures are much harder: E2E drops 63.7 -> 17.9 (Stratus-Sonnet), 60.8 -> 28.2 (Claude Code), 57.8 -> 15.4 (Codex) (p. 8).
- Hardware fault case: `latent_sector_error` injects intermittent errors into read syscalls. In 3 runs of Stratus and Claude Code, no diagnosis scored above 0.22, characterization was 0 every time. All blamed application error handling. None ran dmesg or smartctl (p. 8).
- Metastable: agents find the application trigger (visible in traces and config), but none found both interacting parts (p. 8).
- Authors' summary: agents lack understanding of interactions between control plane, systems, and requests (p. 8).

### 3.3 Diagnosis vs mitigation

- Table 5 (p. 9): P(mitigation | correct diagnosis) = 0.68-0.89. P(mitigation | wrong diagnosis) = 0.22-0.62 (p. 8-9).
- Two ways to fix without understanding: pattern-match a known symptom to a known fix, or keep trying new hypotheses as the failure persists (p. 8).
- Stratus-Sonnet clean: 3.82 mitigation attempts when the diagnosis is wrong vs 1.88 when right (p. 9, Table 12 p. 21).

### 3.4 Tool usage

- 60-72% of tool calls are read-only kubectl; `get` and `logs` are about 87% of reads (p. 9).
- 19-28 reads before the first write (p. 9; Table 9 p. 20 gives 18.9-27.6).
- Stratus writes with `patch` (39-41%); Claude Code and Codex use `rollout` restarts (29-40%). Codex uses `run` (19-21%) and `port-forward` (11-12%) (p. 9).
- Stratus's custom observability tools are 15-17% of its calls. Claude Code and Codex reach observability only with raw curl, 2-3% of calls (p. 9). So the coding agents almost ignore metrics and traces.

### 4. Engineering practices for SRE benchmarks

Five recommendations (p. 9-10):
- Evaluate in live environments, not snapshots (criticises Cloud-OpsBench). A snapshot "reduces troubleshooting to log triage" (p. 9).
- Do not constrain agent architecture (criticises AIOpsLab's ReAct orchestrator) (p. 9).
- Make the runtime programmable (criticises ITBench Ansible playbooks) (p. 9).
- Inject defects, not symptoms. MicroRemed uses only Chaos Mesh; Cloud-OpsBench uses Chaosblade; 6 of 36 ITBench SRE scenarios wrap a Chaos Mesh schedule (p. 9).
- Guard against reward hacking. In AIOpsLab and ITBench, injector pods are visible and can be killed; 8 of 18 ITBench mitigation problems can be "solved" by a generic pod-restart loop. SREGym hides the injection plane behind a proxy and checks live state, not alerts (p. 10).

### 5. Related work

- Agentic RCA and mitigation work cited, incl. Flow-of-Action, StepFly, RCAgent, mABC, TAMO (p. 10).
- Static datasets (Q&A, observability datasets, snapshots) cannot let agents probe and cannot test mitigation (p. 10). "SREGym can also be used to generate such datasets" (p. 10).
- Complementary to deployment/regression testing benchmarks and Terminal-Bench (p. 10).

### 6. Conclusion

- Future: richer noise, more faults and failure modes, edge environments, and an RL training ground (p. 10).
- Funding includes Anthropic AI for Science and the ChatGPT for Academic Researchers program (p. 10). Authors declare no competing interests (p. 10).

### Appendix A. Diagnosis checklist

- Table 6 (p. 17): 9 questions. D1 localization (same component; root vs downstream victim; no healthy component blamed). D2 characterization (same injected mechanism; concrete mutated values; no wrong fault type). D3 scope (no over-blame; all affected components named; correct impact).
- The judge also returns evidence and High/Medium/Low confidence per question (p. 17). Confidence is not used in the score.

### Appendix B. Combinatorial coverage

- Table 7 (p. 18): 25 universal Kubernetes-level faults x 139 pods = 3,475 of the 3,623 pairs (96%). Node/kernel class: only 3 faults x 3 worker nodes = 9 pairs.
- So the "40x" space is almost all Kubernetes-level faults. The low-level space, which is where agents fail, is tiny.

### Appendix C. Case studies

- C.1 Metastable (p. 18-19): each problem = application trigger (retry policy, GC flag) + infrastructure constraint (CPU/memory quota). The constraint "produces no errors and no failed traces; it is discoverable only through explicit inspection of deployment configuration" (p. 18). Fix needs removing the constraint and restarting.
  - `gc_capacity_degradation`: very low GOGC forces frequent GC under a capacity limit. The agent never checked GOGC. It saw a ~300 ms gap between frontend and profile-service in traces, while the handler took microseconds, and concluded a tc netem rule added ~150 ms each way (p. 18). Wrong fault type and wrong scope.
- C.2 Hardware (p. 19): `latent_sector_error` makes pread() fail on one node; MongoDB crashes with "read: input/output error". 3 runs each of Stratus, Claude Code, Codex, no noise: no score above 0.22, D2 = 0 every run. Agents blamed memcached, user load, or app error handling.
- C.3 Greedy diagnosis (p. 19): agents treat "the first plausible abnormality as a stopping criterion". In `missing_env_variable_astronomy_shop` neither Stratus nor Claude Code ever inspected the frontend. In `valkey_auth_disruption` the agent saw a TCP check pass while the DB connection failed (an authentication sign), even named `requirepass`, but still blamed low memory (p. 19).

### Appendix D. Tool usage details

- Categories: kubectl read, kubectl write, observability, network probes, wait, shell, other (p. 20).
- Table 8 (p. 20): Stratus 0% shell and 0% network; Claude Code 14-16.5% shell, about 8% network; Codex 17.8-18.4% shell.
- Table 9 (p. 20): read:write ratio 5.5:1 (Stratus-Sonnet clean) to 14.5:1 (Claude Code noisy).
- Tables 10-11 (p. 21): see 3.4.
- Table 12 (p. 21): only Stratus. With Sonnet clean: mitigation reads 17.3 with right diagnosis vs 66.2 with wrong one. With noise, attempts are about the same (1.55 vs 1.61).

### Appendix E. Tokens vs E2E

- Stratus 0.53M tokens per run on average (0.41-0.81M), Claude Code 1.59M (3.0x), Codex 1.93M (3.6x) (p. 21).
- "Token spend does not predict success" (p. 21). Stratus-Sonnet is within 6 points of the best E2E with a fraction of the tokens (p. 21).
- Stratus-Sonnet spends fewer tokens under noise, but because it "often times out" in the noisy condition (p. 22).

### Appendix F. Broader impacts

- Positive: raises the bar for SRE agent products; open infrastructure (p. 22).
- Negative: job displacement (judged distant), misuse of injectors (standard tools anyway), over-reliance on scores. Users should read scores "as a lower bound on the failure modes an agent can recover from" (p. 23).

### Appendix G. Limitations

- Oracle variance from the LLM judge (p. 23).
- Noise is simplified: only pod crashes and resource stress on schedules; no traffic anomalies, partial partitions, or slow resource exhaustion (p. 23).
- Scale: largest app Train Ticket has 40 microservices vs thousands in production (p. 23).
- Kubernetes only; no monolith or edge (p. 23).
- Only 4 agent-model pairs because of budget (p. 23).

### Appendix H. Per-problem E2E heatmaps

- Fig. 7 (clean) and Fig. 8 (noisy), cell = k/3 runs E2E correct (p. 23-25). See below.

### NeurIPS checklist (p. 26-32)

- Says "Yes" to statistical significance, citing 3 runs and per-problem results, but there are no error bars or tests (p. 29). This is an overstatement.
- Compute: hosted APIs, CloudLab machines; runs on a MacBook with Kind up to multi-node clusters (p. 29). No dollar cost or total compute given.
- The human judge study used a co-author (p. 32).
- LLM use declared: agents and the judge (p. 32).

## Tables and figures explained

All figures and tables were viewed as page images (p. 2, 3, 4, 5, 7, 8, 9, 22, 24, 25); appendix tables 6-12 read from text.

- **Fig. 1 (p. 2):** one problem, two trajectories. Shows the noise trap: a real but harmless oddity (20 MiB memory limit) captures one agent. The successful agent used traces first. Good motivating figure for "noise misleads agents".
- **Fig. 2 (p. 3):** architecture. Observability = trace, log, metric, state. No kernel data.
- **Table 1 (p. 4):** 10 fault mechanisms, 3 noise mechanisms (listed above). Only 2 mechanisms (eBPF syscall failure, dm-dust sector corruption) plus stress-ng reach the OS/hardware layer.
- **Fig. 4 (p. 5):** metastable (Hotel Reservation, retry config + load + CPU stress) and concurrent failure (two misconfigs on Social Network).
- **Table 2 (p. 6):** judge agreement. Kappa 0.90 means near-perfect agreement beyond chance with the one human. The GPT-5.4 and K2.5 judges agree with each other (0.94) more than with the human (0.70, 0.76). So "the LLM choice does not matter" is only half true: LLM judges agree with each other, but they drift from the human more than Sonnet does. And Sonnet-4.6 is also the model inside two of the evaluated agents.
- **Table 3 (p. 7):**

  | Agent / model | Noise | Diag | Mitig | E2E | TTD s | TTM s | Tokens |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | Stratus / Sonnet-4.6 | no | 61.5 | 78.5 | 54.8 | 114.0 | 771.1 | 812K |
  | Stratus / Sonnet-4.6 | yes | 51.5 | 61.1 | 39.6 | 170.5 | 885.0 | 464K |
  | Stratus / K2.5 | no | 40.4 | 40.4 | 27.4 | 674.5 | 1348.8 | 413K |
  | Stratus / K2.5 | yes | 38.1 | 41.9 | 26.7 | 656.4 | 1283.2 | 443K |
  | Claude Code / Sonnet-4.6 | no | 72.6 | 75.6 | 60.7 | 292.5 | 702.0 | 1.47M |
  | Claude Code / Sonnet-4.6 | yes | 62.6 | 76.3 | 53.7 | 314.0 | 736.5 | 1.71M |
  | Codex / GPT-5.4 | no | 70.0 | 63.7 | 53.3 | 176.4 | 376.0 | 1.98M |
  | Codex / GPT-5.4 | yes | 59.3 | 61.9 | 45.9 | 218.1 | 397.7 | 1.88M |

  Meaning: noise costs about 10 points of diagnosis for the three Sonnet/GPT pairs (61.5 -> 51.5, 72.6 -> 62.6, 70.0 -> 59.3), and 7-15 points of E2E. Stratus-Sonnet loses most (E2E -15.2 points, mitigation -17.4). Kimi barely changes because it is already low. TTM is long (6-22 min), so each run is expensive in wall time. The "at least 2.44x" token ratio for Codex compares Codex 1.98M with Stratus-Sonnet 812K; against Stratus noisy (464K) it is about 4x.
- **Table 4 (p. 8):** biggest result. On ported problems the best E2E is ~58-64%; on the 13 new problems it is 10-28% clean. Diagnosis on new problems is 15-39% clean. With n=13 problems x 3 runs = 39 runs per cell, one problem flipping changes a rate by about 7.7 points. An odd row: Claude Code noisy on new failures is better than clean (Diag 38.5 -> 51.3, E2E 28.2 -> 48.7). The paper does not explain this. It suggests the run-to-run variance is large.
- **Table 5 (p. 9):** P(M|D) vs P(M|not D). The gap (25-46 points) says a correct diagnosis helps mitigation a lot. But 0.54-0.62 for Claude Code means more than half of its wrong-diagnosis runs still fix the system, often by restarts (rollout is its top write, Table 11). So mitigation success alone is a weak signal of understanding.
- **Fig. 5 (p. 9):** mean tool calls per problem: Stratus-S 81 clean / 54 noisy; Stratus-K 63 / 68; Claude Code 49 / 52; Codex 60 / 58. Mostly kubectl read (blue). Coding agents show a visible shell share (purple).
- **Fig. 6 (p. 22):** tokens vs E2E scatter. Two clusters: Stratus at 0.4-0.8M tokens, coding agents at 1.5-2.0M. Noise marker is below the clean marker for every agent. More tokens did not buy more success.
- **Figs. 7-8 (p. 24-25):** per-problem heatmaps. I count 89 problem rows in the label list, not 90 (to verify). Clean: the top ~10 problems are 3/3 for all agents (pvc claim mismatch, rbac misconfiguration, resource request too small, etc.). The bottom ~13 are 0/3 for all four agents: kubelet crash, latent sector error, service DNS resolution failure (astronomy shop), network policy block, two operator faults, silent data corruption, valkey auth disruption, workload imbalance, wrong DNS policy (astronomy shop), and three wrong service selector problems. Noisy: the clean ordering gets scrambled; many top problems drop to 1/3 or 2/3. Claude Code under noise gets about 2/3 on latent sector error and 3/3 on gc capacity degradation, both 0/3 when clean. The text claim that no run scored above 0.22 on latent sector error is only for the no-noise runs (p. 19). This again points to large run-to-run variance with 3 runs.

## Key findings to cite (with page numbers)

- 90 problems, 47 fault primitives, 139 services, 5 apps, 3,623 valid fault-component pairs; the 90 cover 2.5% (p. 5, p. 18).
- Diagnosis success 38.1-72.6%, mitigation 40.4-78.5% across agent-model pairs (p. 2, p. 7).
- Noise lowers diagnosis for every agent-model pair; e.g. Claude Code 72.6% -> 62.6% (p. 7).
- E2E on new cross-stack/compound problems: 17.9% (Stratus-Sonnet), 28.2% (Claude Code), 15.4% (Codex) vs 63.7 / 60.8 / 57.8% on ported problems (p. 8).
- Hardware fault (latent sector errors): no diagnosis scored above 0.22; characterization 0 in every run; no agent ran dmesg or smartctl (p. 8, p. 19).
- Metastable failures: no agent identified both the trigger and the resource constraint (p. 8, p. 18).
- Agents are greedy: they take the first plausible anomaly as the root cause (p. 7, p. 19).
- Correct diagnosis -> mitigation succeeds 68-89%; wrong diagnosis -> 22-62% (p. 8).
- Coding agents use 1.81x-2.44x+ more tokens than Stratus; token spend does not predict success (p. 7, p. 21).
- Checklist LLM judge agrees with a human expert at kappa 0.90 on 100 diagnoses (p. 6).
- 8 of 18 ITBench mitigation problems can be "solved" by a generic pod-restart loop (p. 10).

## Quotable sentences

> "faults in lower layers such as operating systems [34] and hardware [45, 63] are known to be harder to address." (p. 2)

> "they always treat the first plausible anomaly as the target failure (which can be a noise)." (p. 7)

> "None of the runs proposed disk-level diagnostics (e.g., reading dmesg and inspecting smartctl output)." (p. 8)

> "This lack of understanding limits agents' ability to diagnose complex failures in SREGym, which are arguably closer to real-world incidents." (p. 8)

> "A snapshot reduces troubleshooting to log triage and removes the skills the benchmark should measure" (p. 9)

> "Chaos-engineering tools [1, 12] inject symptoms (killed pods, dropped packets, throttled CPUs) rather than defects, so the only 'mitigation' is to stop the injector." (p. 9)

> "The constraint produces no errors and no failed traces; it is discoverable only through explicit inspection of deployment configuration." (p. 18)

> "the agent treats the first plausible abnormality as a stopping criterion." (p. 19)

## How it limits training-data contamination and noise (asked by the main agent)

**Contamination.** The paper never uses the words contamination, memorization, leakage, or held-out (I searched the full text). It has no train/test split; the checklist says "We do not train models" (p. 28). What it does that partly helps:
- Live environment, not a static dataset (p. 9). There is no fixed log/trace file that could be in a model's pretraining data. But the problem code, root-cause texts, and fault injectors are public on GitHub (p. 3), so a future model could have seen the problem list and answers.
- Mutation and combinatorics: 3,623 fault-component pairs and noise schedules mean problems can be re-generated with new targets (p. 5, p. 18). This is the closest thing to a contamination defence, but the paper does not evaluate on unseen mutations.
- Ported vs similar-new split (Table 4, p. 8): ported problems from public benchmarks (AIOpsLab/ITBench) score about the same as new problems with the same fault families. The authors read this as a difficulty effect. It also weakly suggests that memorization of the old public problems is not driving scores. They do not make this argument themselves.
- Reward-hacking guards (p. 10): hidden injection plane behind a proxy; mitigation checked on live state, not alerts. This blocks shortcuts in the environment, not knowledge leakage from training.
- Randomness: noise is injected randomly every 5 minutes (p. 7). The paper does not report seeds.

**Noise.** Noise is a first-class part of the problem (F includes noises, p. 3). Three noise types: restart/pause unrelated pods, network latency/packet drop, node resource stress (p. 4). Schedule: 2 random noises every 5 min, each lasting 2 min (p. 7). Noises are transient and self-recovering, so they are not root causes by definition (p. 5). Each config is run clean and noisy, so the effect of noise is measured directly (Table 3, p. 7). The judge has a "scope" dimension that punishes blaming uninvolved components (p. 17), which penalises blaming a noise. Limitation they admit: noise is only pod churn and resource stress; no slow exhaustion, traffic anomalies, or partial partitions (p. 23). Also, "pre-existing application characteristics such as low memory limits" act as unplanned noise (p. 19).

## SREGym fault types vs ours

| Area | SREGym (from Table 1, Table 7, heatmaps) | Ours (79 problems, problems.csv) |
| --- | --- | --- |
| Main focus | Kubernetes and app misconfig (ports, selectors, probes, DNS policy, configmaps, PVCs, RBAC, taints, operators); 96% of the fault-target space is K8s-level (p. 18) | Performance problems seen in the kernel: CPU scheduling, memory, disk/FS, network, dependencies, code patterns, security, kernel/host limits |
| CPU | stress-ng fail-slow; noisy-neighbor as noise only; "astronomy shop ad service high cpu"; workload imbalance | svc_cpu_cap, svc_cpuset, cpu_weight, noisy_neighbor (as a fault), rt_hog, priority_inversion, cpu_starvation, code_spin_loop, code_ctxswitch_storm |
| Memory | memory limits (namespace_memory_limit, valkey memory disruption), GC (gc_capacity_degradation, ad service manual gc) | svc_mem_cap, mem_cap, gc_pause, swap_thrash, page_cache_stolen, code_unbounded_cache |
| Disk / storage | dm-dust latent sector errors, silent data corruption, PVC faults | anomaly_disk, disk_full, fsync_storm, io_stall, slow_device, io_cap, inode_full, writeback_throttle |
| Network | latency/drop only as noise; network policy block, DNS faults, port misconfig, ingress misroute | net_latency, net_reorder, net_bandwidth, mtu_blackhole, nagle_delayed_ack, dns_delay, port_exhaustion, listen_overflow, slow_reader, wrong_dns, bad_port |
| Syscall / OS | eBPF syscall failure injection; kubelet crash (3 node/kernel faults total, p. 18) | fd_exhaustion, pid_limit, fork_storm, zombie procs, code_fd_leak, code_thread_leak |
| Code / concurrency | buggy app code, Train Ticket SQL bugs (F17, F22) | deadlock, lock_contention, lock across I/O, event loop block, N+1, chatty calls, regex backtrack, retry_storm |
| Compound | metastable (retry storm + capacity), concurrent, correlated | `compound` problem; retry_storm |
| Not in ours | auth/credential faults, K8s scheduling/selector/probe misconfig, operator misoperations, wrong image | security family (exfiltration, port scan, brute force, syn flood) is not in theirs |

Short version: overlap is small. SREGym is mainly about configuration and platform faults that are visible in kubectl state; ours are performance faults whose evidence is in kernel events. Their hardest bucket (OS/hardware, metastable with a silent resource cap) is our main bucket. Their finding that a CPU/memory cap "produces no errors and no failed traces" (p. 18) is exactly where kernel traces (sched_switch wait, cgroup throttling) give direct evidence.

## Methodology weaknesses and things glossed over

- **Same group built Stratus and the benchmark.** Stratus [32] shares authors (Clark, Su, Chen, Xu). Evaluating your own agent on your own benchmark is a conflict of interest; the paper declares "no competing interests" (p. 10).
- **Judge = Sonnet-4.6, and two of four agents run Sonnet-4.6** (p. 6). Self-preference bias is possible. Only one human labeller, a co-author (p. 32).
- **3 runs, no error bars or significance tests**, though the checklist answers "Yes" to significance (p. 29). The odd Claude Code noisy > clean result on new failures (p. 8) and the heatmap flips (p. 24-25) show high variance.
- **New-failure set is only 13 problems** (p. 8), and the key claims (hardware, metastable) rest on 1-2 problems each with 3 runs.
- **Which 13 problems are "new failures" is not listed.** The reader cannot check the Table 4 split.
- **"Up to 40%" in the abstract** (p. 1) is not tied to a specific table cell; Table 4 differences range up to about 46 points (63.7 -> 17.9). The exact source is unclear.
- **Observability excludes the OS layer.** Agents get metrics/logs/traces/kubectl but no kernel or host tools (p. 4). Then the paper blames agents for not finding OS/hardware faults (p. 8, p. 19). Part of the failure may be the benchmark's interface, not the agent's reasoning. Whether agents could even run dmesg or smartctl on the node is not stated.
- **No expert knowledge given to agents.** No runbooks, SOPs, or skills are tested. So we do not know if the failures are knowledge gaps or reasoning gaps.
- **Noise is light and patterned** (3 types, fixed schedule) (p. 7, p. 23).
- **Workload and cluster details are thin**: no node specs, no request rates except one example, no K8s version (p. 4, p. 29).
- **No cost in dollars** and no wall-clock total; TTM up to ~22 min per run (p. 7).
- **Mitigation success counts restarts.** Claude Code's top write is rollout (p. 21), and wrong-diagnosis runs still mitigate 54-60% (p. 9). The paper argues against symptom fixes (p. 9-10) but its own oracle still rewards some of them.
- **Heatmap row count**: I count 89 rows vs 90 claimed (p. 24). Minor, to verify.
- **Contamination is not discussed at all** (see section above).

## Open questions the paper leaves

- Would agents find OS/hardware faults if given kernel-level tools (traces, dmesg, perf)? Our work can answer this: our agent reads LTTng kernel traces and our problems are mostly in this layer.
- Does a written diagnosis procedure (runbook/blueprint) fix the "greedy first anomaly" habit? Our correct / wrong / no-blueprint ablation tests exactly this.
- How large is run-to-run variance? We can report it with our repeated runs and the frozen protocol.
- Do scores hold on unseen mutations of the same fault (held-out targets)? Our held-out test set and second app (Train Ticket) speak to this.
- How do agents tell noise from the root cause when the noise is in kernel data (e.g. a background CPU hog)? Our noisy_neighbor problem is a fault, not noise; we could add their kind of noise to our runs.
- Can the 3,623-pair space be used for RL training without leaking test problems? Not something we address.

## How we can use it

- **Related-work sentence (draft):** "Live SRE benchmarks such as SREGym (Clark et al., 2026) show that frontier agents handle Kubernetes and application misconfigurations well but fail on OS- and hardware-level faults, where no diagnosis scored above 0.22, and on metastable failures caused by silent resource limits. These benchmarks give agents metrics, logs, and distributed traces, but no kernel-level view. Our work targets this layer: the agent diagnoses performance problems from LTTng kernel traces, guided by written blueprints."
- **Method to borrow:**
  - Checklist judge with three dimensions (localization, characterization, scope) and a 7/9 threshold (p. 6, p. 17). Our verdict lines are programmatic, but for free-text agent explanations we could adopt this rubric and report kappa against a human.
  - Report clean vs noisy conditions side by side (Table 3).
  - Report P(fix | correct diagnosis) vs P(fix | wrong diagnosis)-style conditional numbers; for us, P(correct | right blueprint) vs P(correct | wrong blueprint).
  - Tool-call category breakdown (Fig. 5, Tables 8-11) to show what the agent actually reads.
  - Tokens vs success scatter (Fig. 6) for our cost section.
- **Compare with our results:** their hard cases (latent sector errors, metastable with CPU/memory cap, GC pressure mistaken for network latency, p. 18) map to our slow_device/io_stall, svc_cpu_cap/svc_mem_cap, gc_pause, retry_storm, net_latency. The GC case is a good example: traces showed a ~300 ms gap and the agent guessed netem; kernel traces would show the GC threads and CPU throttling directly.
- **Reviewer threats this paper raises against us:**
  - "You use a static, recorded dataset; SREGym says snapshots reduce troubleshooting to log triage" (p. 9). Answer: RCA from recorded kernel traces is the real offline workflow for kernel tracing (traces are captured, then analysed); we do not claim mitigation.
  - "Your faults come from tools like stress or tc (symptoms, not defects)" (p. 9). We need to state which of our faults are real defects (code_* families, misconfigs) and which are injected conditions.
  - "Your environment is clean, no noise." We need a noise story or to list it as a threat.
  - "Is your judge the same model as your agent?" Avoid or report it.
  - "3 runs is too few / no variance reported." Report variance.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me; to map later.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Strong link. SREGym is an agentic RCA benchmark on microservices (including Train Ticket, which we also use). Its observability is metrics, logs, distributed traces and kubectl; there is no kernel trace modality. Its main negative finding is that agents fail on OS/hardware faults and on resource-limit-driven metastable failures, which leave "no errors and no failed traces" (p. 18). It injects some OS faults with eBPF (syscall failures) but does not trace the kernel for diagnosis. This is a direct motivation for kernel-trace-based RCA with encoded expert procedures.

## To verify

- Final NeurIPS 2026 proceedings pages and DOI (not in the arXiv PDF).
- Whether the full name list and spelling "Pial, Saad Mohammad Rafid" is split correctly into given/family names.
- Which 13 problems make up "New Failures" (Table 4); check the GitHub repo.
- Heatmap shows 89 problem rows vs 90 claimed (p. 24-25).
- Source of the "up to 40%" figure in the abstract (p. 1).
- Whether agents can run node-level commands (dmesg, smartctl) at all in SREGym.

## Terms

- SRE (Site Reliability Engineering): the job of keeping production systems running, including diagnosing and fixing failures.
- Live benchmark: a test where the agent works on a running system it can probe and change, not on recorded data.
- Fault / error / failure: the root cause, the abnormal behavior it causes, and the problem users finally see.
- Ambient noise: harmless, short, self-healing disturbances (e.g. a pod restart) that look like problems but are not the root cause.
- Metastable failure: the system falls into a bad state (e.g. a retry storm) because of a short trigger and stays there after the trigger is gone.
- Concurrent failure: two or more independent faults happening at the same time.
- Correlated failure: many components fail together because they share one cause or dependency.
- Fault primitive: one reusable fault-injection action (e.g. "set wrong port") that can be applied to many services.
- Mitigation oracle: an automatic check that the fault is fixed and the system is healthy again.
- Checklist LLM-as-a-judge: an LLM grades an answer by answering fixed yes/no questions, which makes grading more stable.
- Cohen's kappa: a score of agreement between two raters that removes agreement expected by chance (1 = perfect, 0 = chance).
- MCP (Model Context Protocol): a standard way to expose tools and data to an LLM agent.
- Reward hacking: an agent passing the test by exploiting the test setup instead of solving the task.
- Chaos engineering tools: tools (Chaos Mesh, Chaosblade) that inject failures such as killed pods or dropped packets into a system.
- dm-dust: a Linux kernel module that makes a disk act as if it has bad blocks.
- Latent sector error: a disk block that fails when read, usually found only when someone reads it.
- Kubernetes operator: a controller program that manages an application on Kubernetes automatically.
- E2E success: the agent got both the diagnosis and the fix right in the same run.
- Greedy diagnosis: the agent takes the first odd thing it sees as the root cause and stops looking.
