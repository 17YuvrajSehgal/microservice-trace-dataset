# FunPilot: LLM runtime performance diagnosis and remediation for serverless apps

## Citation

- **APA:** Lin, C., Wang, Y., & Shahrad, M. (2026). FunPilot: Runtime performance diagnosis and remediation for serverless applications with LLMs. In *ACM SIGOPS Asia-Pacific Workshop on Systems (APSys '26)*, September 17–18, 2026, Bangkok, Thailand (pp. 15–22). ACM. https://doi.org/10.1145/3838177.3841720
- **In-text:** (Lin et al., 2026)
- **PDF:** `research-docs/papers/round1/Lin_2026_FunPilot.pdf`
- **Version:** Published workshop paper (APSys '26, 8 pages, CC BY 4.0). Page numbers: the PDF has 8 pages, printed page numbers 15–22. In these notes "p. X" is the **PDF page**; printed page = PDF page + 14 (so p. 5 = printed 19).
- **Cite key:** lin2026funpilot

First author and year confirmed from the title block and ACM reference format (p. 1): Changyuan Lin (UBC), Yawen Wang (Google), Mohammad Shahrad (UBC).

```bibtex
@inproceedings{lin2026funpilot,
  author    = {Lin, Changyuan and Wang, Yawen and Shahrad, Mohammad},
  title     = {FunPilot: Runtime Performance Diagnosis and Remediation for Serverless Applications with LLMs},
  booktitle = {ACM SIGOPS Asia-Pacific Workshop on Systems (APSys '26)},
  year      = {2026},
  pages     = {15--22},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3838177.3841720}
}
```

## Why it matters for our paper (2–4 lines)

It is an LLM agent for **performance** problems (not crashes) that reports **cost and latency per diagnosis** very clearly ($0.0082, 6.04 s). That is the cost reporting style a reviewer will expect from us. Its expert knowledge sits in a per-app JSON config, pre-computed metric summaries and fixed tools, not in written diagnosis procedures like our blueprints. It uses metrics only (Prometheus), no logs, no traces, no kernel data. Use in: related work (LLM agents for performance), cost discussion, and threats (it measures outcome, not RCA correctness).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method / system (workshop paper) |
| Data source | Prometheus metrics of Knative apps (11 metric definitions per app); workloads replayed from Huawei Cloud FaaS traces; baseline knob settings taken from IBM Code Engine traces (p. 4–5) |
| Scope (country, system, domain) | Serverless (Knative v1.19.6 on Kubernetes v1.33.4), lab testbed (p. 4) |
| Period | Not stated; external docs accessed Feb–May 2026 (p. 7–8) |
| Sample size (N, unit) | 10 workloads; FunPilot 10 repeats per workload, each of 36 baseline configs 3 repeats; 30 min per run; 284 diagnosis engine runs in total (p. 5) |
| Main method | Alert-triggered multi-agent LLM loop (triage, reasoner, judge) over pre-rendered metric context; fast path / slow path; tiered LLM backends; deterministic guardrails before knob changes (p. 3–4) |
| Evaluation (metric, baseline) | Alert active time (AAT), vCPU-seconds, HTTP error rate, median p99 latency, diagnosis latency, $ per diagnosis. Baseline = 36 static knob configs from IBM traces (p. 5) |
| Main finding (one line, with number) | From the initial config, AAT drops 70.9% and vCPU-seconds 38.3% on average (8 of 10 workloads); diagnosis takes 6.04 s and costs $0.0082 on average (p. 1, p. 5–6) |

## Section-by-section notes

### Abstract

- Problem: serverless has a large set of knobs (vCPU, min replicas, concurrency, scaling target) and traffic that changes fast. Humans are too slow and too expensive to tune it at runtime (p. 1).
- Existing diagnostic agents are built for long-running services and do not fit serverless timescales and cost (p. 1).
- FunPilot: event-driven loop that diagnoses active symptoms, derives knob updates, validates them, and works with the autoscaler (p. 1).
- Headline numbers: 6.04 s and $0.0082 per diagnosis on average; AAT −70.9%, resources −38.3%; firing alerts resolve in 80.57 s on average after diagnosis is triggered (p. 1).

### 1. Introduction

- Serverless turns performance tuning into "a runtime control problem over a large space of interdependent knobs" (p. 1). Example of a hidden interaction: a lower scaling target helps bursts but can cause scaling oscillation and worse tail latency (p. 1).
- Prior non-LLM work (COSE, Sizeless, Parrotfish, AWS Compute Optimizer) is offline, uses historical metrics, gives static advice for few knobs (CPU, memory) (p. 1).
- LLM RCA agents (AIOpsLab, RCACopilot-style work, TAMO, TVDiag, AWS DevOps Agent, Azure SRE Agent, kagent) target crashes and failures like unreachable ports, OOM, failure propagation. They take "tens to hundreds of seconds" and "tens of cents to several dollars per decision" (p. 2).
- Cost argument: AWS DevOps Agent costs $0.498 per one-minute diagnosis, which equals running a 1 vCPU Lambda function for 4.82 hours (p. 2). So agent cost can exceed the value of the fix.
- Serverless replicas are ephemeral and scale to zero, so per-replica continuous monitoring does not work (p. 2).
- Four objectives: respond within one metrics collection interval (15–30 s), cost proportional to the workload, complement the autoscaler, fit the serverless model (p. 2).
- Key tricks: pre-fetch and pre-process diagnostic context before any LLM call; dynamic depth (fast vs slow path); dynamic backend selection (fast expensive endpoint first, cheap later) (p. 2).

### 2. System Design

**2.1 Serverless-specific objectives (p. 2–3)**
- Rapid response: Knative Pod Autoscaler (KPA) decides every 2 s over a 6–60 s window. VM / container / DB autoscaling is tens of seconds to minutes (p. 2).
- Cost efficiency: per-diagnosis cost should be small compared with the app's cost or the saving it targets (p. 2).
- Coordinate with autoscaler: do not manage replica count; set the knobs the autoscaler uses. KPA and KEDA are faster and cheaper than any LLM (p. 2).
- Serverless alignment: zero overhead when scaled to zero, revision-aware, tenant isolation, allowlists for data and knobs (p. 3).

**2.2 System architecture (p. 3–4, Figure 1)**
- Triggered by app-scoped Prometheus/Alertmanager alert rules (e.g., mean latency above threshold) (p. 3).
- User attaches a JSON config: QoS targets, alert rules, trigger semantics, allowed knobs, metric definitions, prompt templates, reasoning step limits, tool handlers (p. 3). This is where app-specific expert knowledge lives.
- Application watcher: registers/removes alert rules as apps scale from/to zero; snapshots settings per revision for temporal context (p. 3).
- Alert handler: cooldown after control updates, blackout after a new revision, per-revision alert history (p. 3).
- Agent executor logs LLM requests, responses and costs. Reconciler applies changes and enforces deterministic guardrails that reject non-allowlisted or out-of-range changes, "e.g., changes arising from LLM hallucination" (p. 3).
- Tools: metric queries, time-series processing (trend, anomaly, statistics), alert/revision/knob history summaries, capacity analysis via Little's law (p. 3). They cite Cornacchia et al. 2025 (APSys) that domain tools improve accuracy and cut tokens (p. 3).
- Important design choice: the tools are **run before** the LLM call, and the output is put into a structured context. The LLM starts from evidence, not from tool calls on the critical path. More tool calls are possible on demand (p. 3).
- Prompt templates with placeholders like `{{.AlertHistory}}` filled by registered renderers (p. 3). Renderers and tools are scoped to one app or revision for multi-tenant isolation (p. 3–4).

**2.3 Runtime diagnosis and remediation (p. 4)**
- Three LLM roles: **triage** (only sees pre-rendered context; one call; decides if a bounded, low-risk fix is enough, e.g., raise capacity with one knob), **reasoner** (slow path: finds evidence gaps, calls tools, writes candidate plans), **judge** (approve, revise to smaller/safer change, or reject with feedback) (p. 4).
- Each plan holds: plausible causes, proposed knob updates (or no change / human review), evidence, expected benefit and risk, confidence (p. 4).
- Slow path is used when evidence is ambiguous, several knobs interact, or confidence is low (p. 4).
- Tiered backends: first calls (e.g., first three) on a high-throughput accelerator endpoint; later calls on a cheaper endpoint (p. 4).

### 3. Evaluation

- **Implementation:** Knative on Kubernetes; enabling needs two annotations (feature gate, config ID) (p. 4).
- **Testbed:** 7 nodes (1 controller, 6 workers), 92 vCPUs Intel Xeon Skylake, 205 GB RAM; Istio, Prometheus, Thanos; load from FaaSProfiler on a separate machine (p. 4).
- **Workloads (10) (p. 4):**
  - 3 trace-driven from Huawei traces: C3-F405, C4-F1014, C3-F1014, chosen because mean CPU time > 20 ms and first-1800 s invocation counts close to 90k, 180k, 360k (labels HW90k, HW180k, HW360k). Each request's CPU demand is replayed by an emulating function.
  - 4 synthetic Poisson traffic patterns, three 10-min phases (RPS): 50–100–200 (increasing), 200–100–50 (decreasing), 200–0–100 (mid-run idleness), 20–200–20 (10× burst). Each request 52 ms CPU at 40% utilization, so 130 ms wall clock, to match Huawei averages (51.8 ms, 42.9%).
  - 3 performance scenarios: low concurrency limit (10 in-flight per container, on HW360k), remote-API bottleneck (200 ms injected delay, on HW360k), long cold start (15 s; traffic alternates 20/100 RPS each minute).
- **Setup (p. 4–5):** p99 SLO for trace workloads = trace p99 rounded up to 50 ms (250 ms HW90k; 200 ms HW180k/HW360k). Poisson workloads: mean latency SLO 150 ms. Utilization target: mean CPU > 20%. Alerts: latency > threshold, CPU < 20%. Three-minute cooldown/blackout. 11 metric definitions (latency, resources, pods, arrival/completion rates, errors, status codes, KPA concurrency and panic mode). Model: gpt-oss-120b via OpenRouter; Cerebras endpoint for first three calls, Google Cloud endpoint after.
- **Baselines (p. 5):** knobs from IBM Code Engine traces: scaling target {100, 50, 200}, CPU limit {1, 0.125, 0.25} vCPU, min-scale {0, 1, 2, 10}. First three values of each cover 94.8%, 85.0%, 94.7% of observed settings; min-scale 10 is an extra aggressive option. 3×3×4 = 36 static configs per workload. FunPilot starts at the most common setting (target 100, 1 vCPU, min-scale 1). FunPilot 10 repeats, baselines 3 repeats, 30 min each.
- **Remediation effectiveness (p. 5):** AAT = total time an objective is violated in a 30-min run. Envelope = cheapest baseline vCPU-seconds for each AAT threshold. From the initial setting, FunPilot cuts AAT by 70.9% and vCPU-seconds by 38.3% (13,270.4, the absolute unit is presumably vCPU-seconds; not stated) on average, **excluding** the concurrency-limit and remote-API scenarios. In the 8 remaining workloads, the FunPilot mean is a Pareto improvement over the baseline envelope in 6 and "close to the envelope" in 2. Some baselines do as well or better (e.g., HW180k), which the authors read as KPA self-healing when knobs are right.
- **Scenarios (p. 5):** long cold start: raises min-scale and scale-down-delay. Concurrency limit: sets a hard concurrency limit and smaller scaling target; HTTP error rate 79.5% to 7.8% on average. Remote-API: escalates to human review after 3.1 diagnosis runs on average.
- **Behaviour (p. 5–6):** 284 diagnosis runs: 75.7% triggered by latency alerts, 16.5% utilization, 7.7% both. 73.2% fast path. 269 lead to knob updates. On the slow path the judge approves 61.2% of plans and revises 14.9% (usually shrinks the capacity increase or delays scale-to-zero). Over all paths, 8.6% of candidate plans are rejected by judge or guardrails (contradict evidence, over-provision, malformed output).
- **Harmful updates (p. 6):** of 238 update runs (excluding remote-API), 11.3% leave the app worse: share of time in violation at least 10 percentage points higher in the 3-min window starting 1 min after the update vs the 3 min before. 10.1% are due to traffic rising after the update; 1.2% are over-provisioning that then triggers a low-utilization alert. Usually fixed by the next diagnosis run thanks to history context.
- **Latency and cost (p. 6):** for the 269 update runs, alert trigger to new revision: mean 6.04 s, median 2.81 s, p95 24.11 s; 86.6% within 15 s. Alert resolution: 80.57 s on average from the firing alert to Prometheus "resolved" (excluding remote-API). Cost: $0.0082 per run on average (21.3k input, 3.2k output tokens). Fast path $0.0052 (11.4k/1.6k); slow path $0.0175 (51.1k/8.0k). About 2.84 runs per experiment; total much lower than the mean saving from fewer vCPU-seconds, $0.382 under AWS Lambda pricing.

### 4. Discussion

- Fast diagnosis depends on high-throughput endpoints. As of May 2026 only a few providers (Cerebras, Groq) offer > 500 tokens/s, at prices up to 10× slower endpoints for the same model (p. 6).
- Smaller models (Llama-3.1-8B, gpt-oss-20b) were "unreliable": instruction-following failures, text degeneration, schema violations, repeated tool misuse (p. 6). No numbers given.
- Main remaining failure mode of gpt-oss-120b: overconfidence, proposing actions with too little evidence, often caught by the judge or guardrails (p. 6).
- Not explored: self-hosted in-cluster LLMs, fine-tuned domain models. Open questions: which model, fine-tuned vs general, when to pay for fast inference, at what traffic volume in-cluster serving is cheaper (p. 6).

### 5. Conclusion

- FunPilot navigates the efficiency/SLO trade-off while keeping latency and inference cost low enough for online use (p. 6). Funded by NSERC; used Digital Research Alliance of Canada cloud resources (p. 6).

### References (p. 7–8)

- 68 references. Relevant for us: Cornacchia et al. 2025 "Between Promise and Pain" (APSys, LLM failure analysis in microservices) [20]; AIOpsLab [12]; RCACopilot-style Chen et al. EuroSys 2024 [13]; ITBench [29]; Shetty et al. SoCC 2024 [59]; TVDiag [66]; TAMO [68]; Lin et al. EuroSys 2026 on serverless cost and OS scheduling [44].

## Tables and figures explained

- **Figure 1 (p. 3), viewed as image.** Architecture. Left: user, FunPilot interface, JSON config (objectives and alert rules, trigger policies, allowed knobs and metrics, guardrails and bounds, tools and context renderers, prompt templates, LLM policies). Middle: control plane (context builder, agent executor, state and audit log, tool/render registry, tool call handler, app watcher, alert handler, reconciler). Right: diagnosis engine: pre-rendered context → triage → either fast path (high-confidence, low-risk plan) or slow path (reasoner ↔ judge loop) → guardrail → knob change / no-op / human review. Meaning: the LLM is wrapped by deterministic code on both sides (context in, guardrail out).
- **Figure 2 (p. 5), viewed as image.** Ten panels, x = alert active time (min, 0–30), y = vCPU-seconds (log scale). Orange stars = individual FunPilot runs, red X = FunPilot mean, blue dots = baseline runs, blue step line = baseline cost envelope, grey arrow = from initial knob setting to FunPilot mean.
  - Increasing / decreasing / HW90k / HW180k / HW360k: FunPilot runs cluster at low AAT (about 3–10 min) and lower cost than most baselines. Many baselines sit near 30 min AAT (alert on all run). HW90k has one baseline point near AAT 20 min with lower cost than FunPilot, so FunPilot is not always cheapest.
  - Mid-run idleness and 10× burst: FunPilot points are spread wider (AAT about 5–15 min); the envelope reaches lower cost at higher AAT. These look like the two "close to envelope" cases, but the text does not name them, so this is my reading.
  - Long cold start: FunPilot about 10–15 min AAT at about 15–20k vCPU-s, near the envelope.
  - Concurrency limit: FunPilot points at about 30k vCPU-s and AAT 5–20 min, more expensive than many baselines. Inset bar: HTTP error rate FunPilot 7.8% vs baselines 79.5%. So FunPilot buys far fewer failed requests with more resources. Note the bar compares with the baselines' average, while the text says "reducing ... from 79.5% to 7.8%"; it is not fully clear whether 79.5% is the initial setting or the baseline mean.
  - Remote-API bottleneck: x axis is median p99 latency (s, log 0.5–300). FunPilot about 0.5–1 s at about 20k vCPU-s; baselines spread from about 2 s to 300 s. Since the 200 ms delay is outside the knobs' reach, the best possible fix is escalation, which FunPilot did.
  - What the numbers mean: the 70.9% / 38.3% are relative to the single initial config, not to the best baseline. Against the best static config, the gain is much smaller and sometimes zero (HW180k).

No tables in the paper.

## Key findings to cite (with page numbers)

- Diagnosis latency 6.04 s mean, 2.81 s median, 24.11 s p95; 86.6% within 15 s (p. 6).
- Cost $0.0082 per diagnosis (21.3k in / 3.2k out tokens); fast path $0.0052, slow path $0.0175 (p. 6).
- AAT −70.9%, vCPU-seconds −38.3% vs initial config, over 8 of 10 workloads (p. 5).
- Pareto improvement over static baseline envelope in 6 of 8 workloads (p. 5).
- HTTP error rate 79.5% → 7.8% in the concurrency-limit scenario (p. 5).
- 73.2% of 284 runs use the fast path; 8.6% of candidate plans rejected by judge or guardrails (p. 5–6).
- 11.3% of 238 update runs make the state worse (10.1% traffic change, 1.2% over-provisioning) (p. 6).
- AWS DevOps Agent one-minute diagnosis $0.498 = 4.82 h of 1 vCPU Lambda (p. 2).
- Smaller models (Llama-3.1-8B, gpt-oss-20b) unreliable for runtime diagnosis (p. 6).

## Quotable sentences

> "Existing diagnostic agents are designed for long-running services and do not adapt well to the unique characteristics of serverless, such as short timescales, cost efficiency, and ephemeral runtimes." (p. 1)

> "Thus, diagnosis starts from grounded runtime evidence rather than from issuing tool calls for routine observability framework queries and metrics analyses on the critical path." (p. 3)

> "The main remaining failure mode was overconfidence (§3): proposing actionable remediation plans despite insufficient evidence, often rejected by the judge or blocked by guardrails." (p. 6)

> "This suggests LLM backend selection is also a control-plane decision for runtime cloud operations" (p. 6)

## Methodology weaknesses and things glossed over

- **No root-cause accuracy metric.** The paper says FunPilot "can effectively identify root causes" (p. 2) but scores only outcomes (AAT, cost). There is no labelled root cause per run and no check that the stated cause was right. A knob change can clear an alert for the wrong reason.
- **Baselines are static configs only.** No other LLM agent, no rule-based controller (e.g., "if latency high, raise min-scale"), no prior tuner (Parrotfish, COSE, Sizeless). We cannot tell how much the LLM adds over a simple threshold policy.
- **Headline numbers are vs the initial config**, not vs the best baseline, and they exclude 2 of 10 workloads (p. 5). The selection is explained but it inflates the average.
- **No ablations:** no fast-path-only, no slow-path-only, no "without pre-rendered context", no "without judge", no single-backend run. The design claims (tiering, triage) are not isolated.
- **Single model** (gpt-oss-120b). The smaller-model failure claim has no numbers (p. 6).
- **Unequal repeats:** FunPilot 10, baselines 3 (p. 5). No variance or confidence intervals reported in text; only scatter in Figure 2.
- **Simple faults.** Three injected scenarios with one clear knob-level cause each (or none). Fault injection is not described beyond one line each (p. 4).
- **Latency stat is only over the 269 update runs** (p. 6). The 15 no-update runs are not in the latency number.
- **Cost saving uses AWS Lambda pricing** ($0.382) while the testbed is self-hosted Knative (p. 6). Infra cost of the FunPilot control plane itself is not counted.
- **Prompts and config not shown.** No artifact link in the paper; the 11 metric definitions and prompts are not listed. Reproducibility is unclear. No dev/test split; prompts might have been tuned on the same workloads.
- **"Worse state" definition** (≥10 percentage points over 3-min windows, p. 6) is a single arbitrary threshold; no sensitivity check.

## Open questions the paper leaves

- Does the agent's stated root cause match the injected cause? Our labelled runs plus per-blueprint verdicts measure exactly this.
- How much of the gain comes from the LLM vs the deterministic pre-processing and guardrails? Our "tools-only sweep vs agent" comparison is the same question on our side.
- Would written expert procedures (blueprints) reduce the overconfidence failure mode they report? Our correct/wrong/no-blueprint arms can speak to this.
- Can the same approach diagnose problems below the knob level (CPU contention, cgroup throttling, scheduler delays)? Metrics alone cannot see these; kernel traces can.
- Self-hosted vs API models and the break-even point (p. 6). We run local Qwen on H100; our cost numbers could add a data point.

## How we can use it

- **Related-work sentence (draft):** "Lin et al. (2026) use a triage–reasoner–judge LLM loop over pre-computed Prometheus metrics to tune serverless knobs at runtime, at about $0.008 and 6 s per diagnosis, but they score remediation outcomes rather than root-cause correctness and use metrics only. Our agent works on kernel traces and encodes diagnosis knowledge as written blueprints with labelled ground truth."
- **Method to borrow:**
  - Report cost as mean tokens in/out and $ per diagnosis, split by path (their fast/slow split maps to our blueprint vs no-blueprint, or selector vs direct).
  - Report latency as mean, median and p95, not just mean.
  - Pre-render evidence before the LLM call (our tools already emit verdict lines; we can measure tokens saved).
  - Count "harmful" or "rejected" agent outputs explicitly, like their 8.6% rejected and 11.3% worse.
- **Compare with our results:** our cost per diagnosis vs their $0.0082 (they use a cheap open model and short context; kernel trace analysis will likely cost more tokens, so explain why). Their 73.2% fast-path share is like our "blueprint decision rule is enough" share.
- **Weakness or reviewer comment of ours it helps fix:** Cost reporting and baseline choice (PLAN.md ids not checked here; to verify). A reviewer may ask "why not a simple rule-based baseline?" We do have a tools-only sweep, which is that baseline, and FunPilot does not. That is a point in our favour.
- **Expert knowledge encoding, how ours differs:** FunPilot encodes knowledge as (a) a per-app JSON config of allowed knobs, metrics, bounds and prompt templates, (b) generic tools (Little's law, trend analysis), (c) role prompts. There is no per-problem written procedure. Our blueprints are per-problem documents with mechanism, signal, decision rule and limits, plus their own tools.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA for **performance** problems with explicit cost and latency budgets: direct link to our cost evaluation.
- Data modality: metrics only (Prometheus, 11 metrics). No logs, no distributed traces, no kernel traces. Its scenarios (concurrency limit, cold start, remote-API delay) are all visible in latency/utilization metrics. Problems like CPU throttling inside a cgroup, run-queue delay, or lock contention are not covered; that is where kernel tracing adds value.
- Its guardrail + judge design against LLM overconfidence is relevant to our "wrong blueprint" arm: does a wrong procedure lead to confident wrong answers?
- Same research community (UBC, Shahrad group; DRAC resources). Lin et al. EuroSys 2026 [44] links serverless cost to OS scheduling, which is closer to kernel-level analysis; may be worth reading.

## To verify

- Whether the absolute "(13,270.4)" figure after 38.3% is vCPU-seconds (p. 5); unit not stated.
- Whether 79.5% HTTP error rate is the initial config or the mean of the 36 baselines (p. 5 text vs Figure 2 inset label "Baselines").
- Which two workloads are "close to the envelope" rather than Pareto improvements (p. 5); not named.
- Whether a code/artifact release exists (none cited in the paper).
- Our PLAN.md reviewer ids for cost and baseline concerns.

## Terms

- Serverless / FaaS: a cloud model where you deploy functions and the platform starts, scales and bills them per request, down to zero when idle.
- Knative: an open-source serverless platform that runs on Kubernetes.
- KPA (Knative Pod Autoscaler): Knative's component that decides how many replicas to run, every 2 seconds.
- Control knob: a platform setting the operator can change, such as CPU limit, minimum replicas or scaling target.
- Min-scale: the minimum number of replicas kept running, which avoids cold starts.
- Scaling target (concurrency target): how many in-flight requests per replica the autoscaler aims for before adding replicas.
- Cold start: the delay when a new replica must start before it can serve a request.
- Scale to zero: removing all replicas of an idle app so it costs nothing.
- Revision: an immutable version of a Knative app's code and settings; each knob change creates a new one.
- Alert active time (AAT): total minutes in a run during which an alert rule (an objective) was violated.
- Pareto improvement: better on one goal (e.g., fewer alert minutes) without being worse on the other (e.g., cost).
- Cost envelope (frontier): for each alert-time level, the cheapest result any baseline achieved.
- Fast path / slow path: one quick LLM call that applies a small safe fix, versus a longer reasoner–judge loop for unclear cases.
- Guardrail: deterministic code that blocks LLM-proposed changes outside an allowlist or allowed range.
- Tiered backend selection: sending early LLM calls to a fast, pricier endpoint and later calls to a slower, cheaper one.
- Little's law: queueing rule that average items in a system equal arrival rate times average time in the system; used here for capacity estimates.
- vCPU-seconds: CPU resource used, as number of virtual CPUs times seconds.
- Cooldown / blackout window: a period after a change or new revision during which new alerts do not start another diagnosis.
