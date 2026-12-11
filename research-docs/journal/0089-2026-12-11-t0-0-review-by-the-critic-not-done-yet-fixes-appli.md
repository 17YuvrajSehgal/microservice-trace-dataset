# 0089 · review · T0.0 review by the Critic: not done yet; fixes applied, two owner decisions open

- **type:** review
- **date:** 2026-12-11T12:39-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.0
- **engine:** 0.7.0

Verdict: fail against the contract as written. Counting correct. Gaps: (1) the 50-ticket owner pilot was skipped; (2) labels from one model reading, no agreement measure; (3) the data rule was departed from: generic records were read by the assistant and by reader agents with the owner's chat permission but no recorded decision, and 72 records held possibly identifying items; (4) mixed populations and stale numbers in the documents; (5) a fold-in rule applied to silent-peer but not to OOM kill; (6) 'covers 87%' credited records the recipes would not reproduce; (7) the kernel-visibility column read as a measurement; (8) incident-level numbers and a quoted phrase in the public findings document; (9) gitignore gaps. Done now: coverage.py takes an exclude file, prints both populations, the coverage range (82 by readers' labels, 106 with both fold-ins, of 207) and filter recall with Wilson intervals (any problem 3.1-8.1%, OS-level 0.2-2.4% of dropped tickets); oom_kill made a setting of svc_mem_cap (nine new families); problem list rewritten with limits; incident tables removed from the findings document; candidate counts on one population; gitignore widened; stack-specific words removed from the allow list. Open, owner only: Q-022 (data rule, pilot, second labelling). Owner pick recorded as Q-023. No G3 requested.

**Evidence:** research-docs/docs/t0_0-problem-list.md; Blueprint/ticket-mining/coverage.py
