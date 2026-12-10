# 0032 · note · Round-1 candidates read: 19 papers, spot-checked; key threats and baselines for the plan

- **type:** note
- **date:** 2026-12-10T00:47-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

19 notes written (research-docs/notes, index updated); 3 numbers per paper checked against the PDF text, all match. 7 chosen papers still need a manual download (MISSING.md). Findings that shape PLAN.md: (1) 'Free to Look' (free agents beat SOP agents) and Cloud-OpsBench (SOPs help little) are the main threats; answer with fair paired arms on the held-out set: free agent on raw trace, free agent on tables, free agent + blueprints optional, free agent + tools only, full system with correct/wrong/no blueprint; score location AND mechanism; at least 3 passes; one API and one open model. (2) Several close systems exist (Self-Defining Operator, E4, DrP, TSG Suggester, TSGuard) but none uses kernel traces, none forces a wrong procedure, none has a held-out split. (3) SREGym: agents fail on OS-level and silent cgroup-cap problems with no kernel data, which motivates our work. (4) Same-lab TAAF and TraceAssist are descriptive/question answering, not unknown-problem RCA; TraceAssist names the partner (Q-009). (5) Report tools-only vs tools+agent to answer the pre-aggregation critique (TAAF), and selector vs agent error with a recovery term (Where-RCA-Fails).

**Why:** Needed before the gap analysis and the PLAN.md draft.

**Evidence:** research-docs/notes/INDEX.md; spot-check output in this session
