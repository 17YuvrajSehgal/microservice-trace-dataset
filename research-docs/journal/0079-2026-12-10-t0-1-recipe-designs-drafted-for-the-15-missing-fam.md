# 0079 · note · T0.1 recipe designs drafted for the 15 missing families (design only)

- **type:** note
- **date:** 2026-12-10T21:53-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.0
- **engine:** 0.7.0

research-docs/docs/t0_1-recipe-designs.md: all 15 fit the v4 controlled tier (program + run-time fault + healthy twin). Three candidates duplicate existing families as written (A6 = v4 cpu_starvation; C6 = slow_device/fsync_storm; E2 = retry_storm) and get a redesign proposal. A7 (no frequency driver on GCP) and H5 (corrupts timestamps) are proposed as blocked. Batches: 7 with no blocker, 5 needing a pilot, 1 needing a long timeline. About 20 runs per family. Nothing injected or registered yet. Also: CANDIDATE-PROBLEMS.md brought up to the catalog of 10-12.

**Evidence:** research-docs/docs/t0_1-recipe-designs.md
