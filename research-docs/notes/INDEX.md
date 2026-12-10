# Notes index

One row per paper. Read this first, then open only the notes you need. Round 1 (10-12-2026): 24 papers, 3 numbers spot-checked against the PDF in each.

## Expert procedures given to an LLM (closest to blueprints)

| Notes | Cite | Why it matters |
|---|---|---|
| [flow-of-action-2025](flow-of-action-2025.md) | (Pei et al., 2025) | Closest prior work: SOPs retrieved by name, turned into code by the LLM; big drop without SOPs. No wrong-SOP test, no kernel data. |
| [nissist-2024](nissist-2024.md) | (An et al., 2024) | TSGs turned into JSON step nodes linked by text; 20 engineers, 5 incidents, no baseline beyond manual work. |
| [stepfly-2026](stepfly-2026.md) | (Mao et al., 2026) | TSGs as a DAG that a scheduler enforces; assumes the right TSG is known (no selector, no wrong-TSG test). |
| [autotsg-2022](autotsg-2022.md) | (Shetty et al., 2022) | Evidence that human-written TSGs help in production; mining and recommending TSGs. |
| [rcacopilot-2024](rcacopilot-2024.md) | (Chen et al., 2024) | Expert "incident handlers" per alert type collect data; the LLM only classifies. Handlers never name the root cause. |
| [roy-2024-llm-agents-rca](roy-2024-llm-agents-rca.md) | (Roy et al., 2024) | ReAct agent works only with team runbooks (KBAs); effect of runbooks never measured. |
| [self-evolving-rca-harness](self-evolving-rca-harness.md) | (Huang et al., 2026) | Expert knowledge mined automatically from past cases; same two apps as ours, no kernel data, single runs. |
| [x-lifecycle-2024](x-lifecycle-2024.md) | (Goel et al., 2024) | Extra context (dependencies, past incidents) for an LLM; small gains, ticket text only. |
| [tn-autorca-2025](tn-autorca-2025.md) | (Wu et al., 2025) | Agent writes and repairs a diagnosis program; scored on the same cases it was repaired on (no held-out set). |

## LLM RCA agents and how they fail

| Notes | Cite | Why it matters |
|---|---|---|
| [rcagent-2024](rcagent-2024.md) | (Wang et al., 2024) | Tool-using agent on production Flink jobs; local model for privacy; possible label leak. |
| [mabc-2024](mabc-2024.md) | (Zhang et al., 2024) | Multi-agent RCA on Train Ticket (one of our apps); fixed roles, not per-problem procedures. |
| [openrca-2025](openrca-2025.md) | (Xu et al., 2025) | Main public LLM-RCA benchmark; best 11.34% fully correct; its RCA-agent is our natural "no blueprint" counterpart. |
| [stalled-biased-confused-2026](stalled-biased-confused-2026.md) | (Riddell et al., 2026) | 16-code taxonomy of RCA reasoning failures; no code for our "found the signature, answered normal" failure. |

## Benchmarks and evaluation practice

| Notes | Cite | Why it matters |
|---|---|---|
| [aiopslab-2025](aiopslab-2025.md) | (Chen et al., 2025) | Best-known agent benchmark on live microservices; no kernel data, no expert procedures, single runs. |
| [itbench-2025](itbench-2025.md) | (Jha et al., 2025) | Best agent names the root-cause component in 13.81% of runs; no expert procedures, no kernel data. |
| [rcaeval-2025](rcaeval-2025.md) | (Pham et al., 2025) | Standard non-LLM baselines (BARO, CIRCA, RCD, TraceRCA) and AC@k metrics on Sock Shop and Train Ticket. |
| [torai-2026](torai-2026.md) | (Pham et al., 2026) | "Blind spots" = services without traces; simple z-score gets about 0.9 Avg@5. Threat: metric baselines are strong on our apps. |
| [pooled-leaderboards-2026](pooled-leaderboards-2026.md) | (Hu et al., 2026) | Pooled scores hide per-system winners; a per-environment reporting protocol we can adopt. |

## Kernel-trace analysis (our data type)

| Notes | Cite | Why it matters |
|---|---|---|
| [giraldeau-2016](giraldeau-2016.md) | (Giraldeau & Dagenais, 2016) | Critical-path wait analysis from LTTng wake-ups; base of several blueprint tools. |
| [depgraph-2020](depgraph-2020.md) | (Ezzati-Jivan et al., 2020) | Wait-dependency graphs from kernel events; output is a graph an expert reads, no accuracy numbers. |
| [wperf-2018](wperf-2018.md) | (Zhou et al., 2018) | Classic off-CPU wait-for-graph root cause (OSDI); the algorithmic baseline a reviewer will name. |
| [gelle-2021](gelle-2021.md) | (Gelle et al., 2021) | Joins app spans and kernel events in one LTTng clock; more precise than our docker-log relay. |
| [kohyarnejadfard-2022](kohyarnejadfard-2022.md) | (Kohyarnejadfard et al., 2022) | LSTM anomaly detection on LTTng spans of an industrial system; detects, does not diagnose. |
| [shahedi-2026](shahedi-2026.md) | (Shahedi et al., 2026) | Performance archetypes found by clustering LTTng/uftrace paths; never checked against labels. |
