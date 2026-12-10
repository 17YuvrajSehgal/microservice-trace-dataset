# 0025 · note · Literature round 1 done: 24 papers read, 36 new candidates found

- **type:** note
- **date:** 2026-12-10T00:32-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

Read (notes in research-docs/notes, index in notes/INDEX.md): SOP/TSG-guided agents (Flow-of-Action, Nissist, StepFly, AutoTSG, RCACopilot, Roy 2024, self-evolving harness, X-lifecycle, TN-AutoRCA), LLM RCA agents (RCAgent, mABC, OpenRCA, Stalled-Biased-Confused), benchmarks (AIOpsLab, ITBench, RCAEval, TORAI, Pooled Leaderboards), kernel-trace analysis (Giraldeau, DepGraph, wPerf, Gelle, Kohyarnejadfard, Shahedi). Spot-check: 3 numbers per paper against the PDF text, all match. Surprises: (1) no paper with expert procedures tests a wrong procedure or picks the procedure itself on held-out data; (2) none uses kernel traces; (3) simple metric methods (BARO, z-score) already reach about 0.9 Avg@5 on Sock Shop / Train Ticket resource faults (TORAI, RCAEval), so we must show where they fail; (4) Stalled-Biased-Confused has no failure code for our 'found the signature, answered normal' failure; (5) many papers have internal number mismatches (AIOpsLab, mABC, OpenRCA, ITBench, TORAI). New search (literature/candidates-r1.md): OpenAlex, arXiv, WebSearch answered; Semantic Scholar 429, DBLP blocked. 36 candidates, 7 Tier 1. Main risks: OScope (ICSE-SEIP 2026, SOP-guided OS failure diagnosis) and 'Free to Look, Free to Reason' (free agents beat SOP agents). No paper found that does procedure-guided RCA on kernel traces. Two same-lab kernel-trace LLM papers (TAAF, TraceAssist, the latter co-authored by the user) must be positioned against.

**Why:** Prior work section of PLAN.md must rest on read notes; the novelty claim depends on the closest work.

**Evidence:** research-docs/notes/INDEX.md; research-docs/literature/candidates-r1.md
