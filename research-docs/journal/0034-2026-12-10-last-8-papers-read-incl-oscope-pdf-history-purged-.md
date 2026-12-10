# 0034 · note · Last 8 papers read (incl. OScope); PDF history purged from GitHub

- **type:** note
- **date:** 2026-12-10T00:56-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

Read and spot-checked (3 numbers each, all match): OScope, RCAFlow, HERO, RunbookFX, TSGen, LLexus, AIOps 2.0, HybridRCA. OScope, the closest competitor, does NOT use kernel event traces: it reads metrics, logs and sampled CPU stacks, matches SOP text by title embedding, has no selector accuracy, no wrong or missing SOP test, no held-out split; its own deployment example (direct memory reclaim) is directly visible in LTTng. The gap holds. HERO suggests the selector keep the top 3 blueprints and decide by their verdict tools; OScope suggests an embedding-nearest-blueprint baseline for the selector. History: with the user's yes, rewrote the 3 commits since 3e8bdcb with filter-branch to drop the 7 PDFs and force-pushed (lease on 219ec95); origin/master now has 0 such PDFs in any commit; local backup refs deleted. GitHub may still serve the old commit 5ea3b65 by direct SHA until its own cleanup. Total read: 51 papers.

**Why:** Finish the literature before the gap analysis; remove copyrighted files from a public repo.

**Evidence:** research-docs/notes/INDEX.md; git rev-list origin/master check
