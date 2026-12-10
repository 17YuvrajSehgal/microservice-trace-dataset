# 0018 · decision · (09-12-2026) Engine journal kept apart from progress-notes

- **type:** decision
- **date:** 2026-12-10T00:09-05:00
- **by:** Yuvraj Sehgal
- **stage:** 1 Plan
- **engine:** 0.7.0

progress-notes/ stays the daily decision log. The engine journal (research-docs/journal) records gates, plan changes and key decisions. No code moved: the repo is the artifact; papers and the product get released per folder with artifact pack --path.

**Why:** The engine makes its journal folder append-only, which would block the daily decisions.md habit; moving code would break runs.csv paths, cluster scripts and rca-studio.

**Evidence:** this adoption session


**Correction (2026-12-10T00:09-05:00, by claude):** Date in the title should be 10-12-2026 (the adoption day), not 09-12-2026.
