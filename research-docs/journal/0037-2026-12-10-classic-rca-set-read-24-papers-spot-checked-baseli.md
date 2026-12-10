# 0037 · note · Classic RCA set read: 24 papers, spot-checked; baseline choice

- **type:** note
- **date:** 2026-12-10T13:25-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

24 notes written and checked (3 numbers each, all match). 75 papers now read. Baseline choice for PLAN.md: BARO and NSigma (via RCAEval code) plus a random floor as the classic metric baselines, given the same fault time as our agent; epsilon-Diagnosis and RCD as cheap extras. MicroRank/TraceRCA/Nezha need full spans (partial on Sock Shop); Eadro/DiagFusion/Chain-of-Event need labelled training runs we lack: related work only. Tracing: our overhead numbers must come from our VM (LTTng 2006 and the tracer survey are micro-benchmarks on old versions). Threats: blueprint wording sensitivity (ReAct), LLM judges unreliable for labelling failures (TRAIL). Check on our side: do per-run metric exports have per-container CPU/mem/net plus per-service latency/errors and enough pre-fault data for BARO?

**Why:** Related work and baselines for the plan.

**Evidence:** research-docs/notes/INDEX.md
