# 0016 · decision · (01-12-2026) Blueprints frozen as v1.0 with a dev/test evaluation protocol

- **type:** decision
- **date:** 2026-12-10T00:09-05:00
- **by:** Yuvraj Sehgal
- **stage:** 1 Plan
- **engine:** 0.7.0

All 895 runs at the freeze are the development set (in-sample). Only runs collected after tag blueprints-v1.0 form the test set; one pass, no changes; a fix is a new version with a new test set.

**Why:** Tools were built and tuned on the same runs; reporting them as results would be testing on training data.

**Evidence:** Blueprint/EVALUATION-PROTOCOL.md; progress-notes/01-12-2026/decisions.md
