# Gap analysis (10-12-2026)

Based on 160 notes (`research-docs/notes/`), summarised one row per paper in `lit-matrix.csv`. Numbers below are counts from that matrix.

## Corpus by theme

| Theme | Papers |
|---|---|
| Procedure-guided agents (SOP, runbook, TSG, playbook, skill) | 26 |
| Evaluation, benchmarks, agent failure studies | 21 |
| Mechanism references (one problem each) | 20 |
| Other LLM / agent RCA | 19 |
| Classic (non-LLM) RCA | 19 |
| Tracing infrastructure | 15 |
| Anomaly detection, log parsing | 14 |
| Empirical studies of incidents and bugs | 11 |
| Kernel-trace analysis | 11 |
| Datasets | 4 |

## What each theme says

### 1. Procedure-guided agents (26)

- **Known.** Giving an LLM written expert procedures helps. Removing SOPs drops Flow-of-Action from 54.06 to 15.39 ([flow-of-action-2025](../notes/flow-of-action-2025.md)); removing workflows drops RCAFlow from 40.44 to 12.50 ([gao-2026-rcaflow](../notes/gao-2026-rcaflow.md)); SiriusHelper drops 73% to 63% ([siriushelper](../notes/siriushelper.md)). Industry runs such procedures at scale: Meta's coded analyzers ([somani-2025-drp](../notes/somani-2025-drp.md)), Microsoft TSGs ([autotsg-2022](../notes/autotsg-2022.md), [nissist-2024](../notes/nissist-2024.md), [stepfly-2026](../notes/stepfly-2026.md)).
- **Contested.** Whether procedures help at all against a free agent. "Free to Look" finds free harnesses (65-77% top-1) beat SOP and fixed-stage agents (16-53%) ([bi-2026-free-to-look](../notes/bi-2026-free-to-look.md)); Cloud-OpsBench finds SOPs help little or hurt ([wang-2026-cloud-opsbench](../notes/wang-2026-cloud-opsbench.md)); HERO argues SOP coverage is low ([lyu-2026-hero](../notes/lyu-2026-hero.md)); long skills can hurt by 2.9 points ([jiang-2026-sok-agentic-skills](../notes/jiang-2026-sok-agentic-skills.md)). But Free-to-Look withheld the input FoA uses to pick its SOP, so FoA fell back to the generic SOP in 69 of 90 cases.
- **Not done.** No paper in this theme uses kernel event traces (0 of 26). Procedures are text the LLM reads or turns into code, judged by the LLM; none attaches a tested decision tool with a verdict to each procedure. Only 4 papers measure whether the right procedure was picked ([pan-2026-tsg-suggester](../notes/pan-2026-tsg-suggester.md) Top-1 54.78%, [li-2026-self-defining-operator](../notes/li-2026-self-defining-operator.md), [sinha-2026-e4](../notes/sinha-2026-e4.md), [bi-2026-free-to-look](../notes/bi-2026-free-to-look.md)), and none tests a forced wrong procedure ([dong-2026-skills-harmful](../notes/dong-2026-skills-harmful.md) let the agent decline the skill).

### 2. LLM RCA agents and how they fail (19, plus agent studies in theme 3)

- **Known.** General agents on metrics, logs and app traces are weak on hard cases: OpenRCA best 11.34% ([openrca-2025](../notes/openrca-2025.md)), ITBench 13.81% ([itbench-2025](../notes/itbench-2025.md)). Failures are reasoning failures ([stalled-biased-confused-2026](../notes/stalled-biased-confused-2026.md), [kim-2026-why-agents-fail](../notes/kim-2026-why-agents-fail.md)); agents given verdicts still fail 12-38% ([li-2026-sopbench](../notes/li-2026-sopbench.md)).
- **Contested.** Whether an LLM adds value over trained models ([tamo-2025](../notes/tamo-2025.md): classifier 70-88% top-1, LLM only writes the report).
- **Not done.** No agent paper uses kernel data (0 of 45 agent papers). Faults below the service tier are where agents fail most: 4.1% on node and 2.1% on disk faults ([beyond-fault-localization-2026](../notes/beyond-fault-localization-2026.md)); host-level faults weakest at 51.52% ([llmrca-2026](../notes/llmrca-2026.md)); agents fail on OS/hardware and silent cgroup-cap problems ([clark-2026-sregym](../notes/clark-2026-sregym.md)). No taxonomy has a code for "found the signature, answered normal" (our pilot failure).

### 3. Evaluation practice (21)

- **Known.** Leakage and tuning on test data are common: of 45 agent papers, 11 use held-out data, 24 do not, 10 are unclear. Random splits inflate scores (F1 0.927 random vs 0.426 by time, [le-2022-log-ad-how-far](../notes/le-2022-log-ad-how-far.md)); pooled scores hide per-system winners ([pooled-leaderboards-2026](../notes/pooled-leaderboards-2026.md)); trivial baselines are often competitive ([wu-2021-ts-benchmarks-flawed](../notes/wu-2021-ts-benchmarks-flawed.md), [schmidl-2022-timeeval](../notes/schmidl-2022-timeeval.md)); agents are non-deterministic, 12-30% flaky over 3 attempts ([jiang-2026-distdebug-bench](../notes/jiang-2026-distdebug-bench.md)); text-similarity scores do not measure diagnosis ([tran-2026-cloudir-bench](../notes/tran-2026-cloudir-bench.md)).
- **Not done.** Per-procedure evaluation with a frozen dev/test split, a forced wrong-procedure arm, and selector error separated from agent error ([muhammad-2026-where-rca-fails](../notes/muhammad-2026-where-rca-fails.md) gives the decomposition but not for procedures).

### 4. Classic RCA (19)

- **Known.** On Sock Shop and Train Ticket resource faults, simple metric methods are strong: NSigma and BARO reach about 0.9-1.0 Avg@5 ([pham-2024-causal-rca-how-far](../notes/pham-2024-causal-rca-how-far.md), [pham-2024-baro](../notes/pham-2024-baro.md), [torai-2026](../notes/torai-2026.md)). They output a service ranking, not a mechanism, and assume the fault moves the faulty service's own metrics.
- **Not done.** Evaluation on faults that leave the service's metrics quiet (locks, scheduling, futex, kernel limits), which kernel traces see.

### 5. Kernel-trace analysis (11) and tracing infrastructure (15)

- **Known.** Kernel events explain waits that app tracing cannot: critical path and wait analysis ([giraldeau-2016](../notes/giraldeau-2016.md), [depgraph-2020](../notes/depgraph-2020.md), [wperf-2018](../notes/wperf-2018.md)); kernel + span joins ([gelle-2021](../notes/gelle-2021.md), [ekhlasi-2025-hybridrca](../notes/ekhlasi-2025-hybridrca.md)). App tracing misses contention and uninstrumented code ([sambasivan-2014-tracing-design](../notes/sambasivan-2014-tracing-design.md), [sigelman-2010-dapper](../notes/sigelman-2010-dapper.md), [kaldor-2017-canopy](../notes/kaldor-2017-canopy.md)). LTTng is the cheapest per event (92 ns, [gebai-2018-tracer-survey](../notes/gebai-2018-tracer-survey.md)) but can lose events when it shares a disk with I/O load ([desnoyers-2012-lockless-buffering](../notes/desnoyers-2012-lockless-buffering.md)).
- **Contested.** None strongly; overhead numbers are old micro-benchmarks.
- **Not done.** Turning kernel-trace analysis into automatic, scored diagnosis. Existing work ends with a human reading a graph or view ([depgraph-2020](../notes/depgraph-2020.md), [resource-lifecycle-noise-detection](../notes/resource-lifecycle-noise-detection.md), [ekhlasi-2025-hybridrca](../notes/ekhlasi-2025-hybridrca.md)), detects without diagnosing ([kohyarnejadfard-2022](../notes/kohyarnejadfard-2022.md)), answers descriptive questions ([ezaz-2026-taaf](../notes/ezaz-2026-taaf.md)), or answers yes/no about a named symptom on 9 small programs ([patel-2026-traceassist](../notes/patel-2026-traceassist.md)). Argus localizes OS bottlenecks with a fixed rule but only in 2 cases ([nitu-2026-argus](../notes/nitu-2026-argus.md)).

### 6. Expert diagnosis rules without LLMs (prior art)

- PPD and DynamicSpotter walk a hierarchy of performance problems with an expert detection rule at each node ([wert-2013-ppd](../notes/wert-2013-ppd.md), [wert-2015-dynamicspotter](../notes/wert-2015-dynamicspotter.md)). Same shape as selector + blueprints, but they run live load experiments (about 3 hours), use Java instrumentation, cover two problem classes, and tune on the 10 scenarios they report.

## The gap (one sentence)

No published work gives an RCA agent per-problem written procedures that come with tested decision tools on OS kernel traces, and measures, on held-out data, both whether the right procedure is chosen and what happens when the procedure is missing or wrong.

## Our position (one sentence)

Blueprints turn kernel-trace expertise into per-problem procedures with verdict tools; a selector picks the blueprint; and a frozen dev/test protocol measures tools alone, the agent with correct, wrong and no blueprint, the selector, and end-to-end diagnosis against strong free-agent and metric baselines.

## Would a reviewer say "already done"?

| Closest paper | What overlaps | What it does not do | Risk |
|---|---|---|---|
| OScope, ICSE-SEIP 2026 ([zhao-2026-oscope](../notes/zhao-2026-oscope.md)) | SOP-guided LLM diagnosis of Linux OS performance failures, deployed | No kernel event traces (metrics, logs, sampled stacks); SOPs are text matched by title; no selector accuracy; no wrong or missing SOP test; no held-out split | **Medium**: same problem area and same idea class. We must be explicit about data, verdict tools and evaluation. |
| Self-Defining Operator, 2026 ([li-2026-self-defining-operator](../notes/li-2026-self-defining-operator.md)) | Detectors pick a playbook with a "decide step"; selection measured | Kubernetes object state only, config/dependency faults, no performance faults, no kernel data; playbooks written by the agent | **Low-medium**: same shape, different data and faults. |
| PPD / DynamicSpotter, ICSE 2013 ([wert-2013-ppd](../notes/wert-2013-ppd.md)) | Problem hierarchy + per-problem detection rules = selector + blueprints | No LLM, live experiments, Java instrumentation, 2 problem classes, no held-out | **Medium for the "blueprint" idea itself**: we must cite it as the origin and claim the kernel-trace, agent and evaluation parts, not the hierarchy. |
| TraceAssist, 2026 (same lab, [patel-2026-traceassist](../notes/patel-2026-traceassist.md)) | LTTng traces; code analyzers measure, LLM decides | Answers a named symptom question; 9 small programs; not held out; no selector | **Low**, but reviewers in this community will see both; state the difference. |

Honest summary: the combination is new, each part is not. Procedure-guided agents (Flow-of-Action, OScope), kernel-trace analysis (Giraldeau, DepGraph) and rule hierarchies (PPD) all exist. The claim must be about the combination and about the evaluation (wrong/no blueprint, selector, held-out), not about "procedures help".

## What the search did not cover

- Semantic Scholar returned HTTP 429 on all tries; DBLP was blocked. Searches used OpenAlex, arXiv and WebSearch.
- OSDI, SOSP, EuroSys, NSDI and ATC 2025-2026 were checked through WebSearch only, not page by page.
- No university library access was used.
- So "nobody has done X" rests mainly on OpenAlex + arXiv + citation chasing from Flow-of-Action, StepFly and TAAF. A systems-venue paper without an arXiv copy could be missed.
