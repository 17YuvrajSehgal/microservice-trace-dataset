# 0012 · decision · (04-11-2026) RCA Studio product lives in its own repository

- **type:** decision
- **date:** 2026-12-10T00:09-05:00
- **by:** Yuvraj Sehgal
- **stage:** 1 Plan
- **engine:** 0.7.0

rca-studio/ is a separate git repo (FastAPI server + VS Code extension), ignored here. Agent and blueprints are vendored in by scripts/sync_from_research.py and never edited there.

**Why:** The partner asked for RCA inside VS Code; the product must ship apart from the research code.

**Evidence:** progress-notes/04-11-2026/decisions.md §1
