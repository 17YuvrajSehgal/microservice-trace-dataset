# 0061 · decision · Collection scope: 15 missing families (A + B); T0.3 and T0.4 added

- **type:** decision
- **date:** 2026-12-10T15:21-05:00
- **by:** claude
- **stage:** 2 Scope
- **engine:** 0.7.0

User chose groups A (10 never collected) and B (5 parked) for the new collection; not C (app runs for v4-only problems) or D (Train Ticket for Sock Shop-only). Checked against the catalog: 10 candidates listed as left/parked in CANDIDATE-PROBLEMS.md (08-12) were collected in v4 batches 3-4 on 10-12 (C2, C4, C5, C7, B2, B5, D10, E12, G6, H6). T0.3 collects the 15 (amendment log first, fix each blocker, 5 aggressive + 3 subtle runs, validity checks), sharing a VM campaign with T0.1 but as development data. T0.4 builds blueprints 75+ for them and tags a new frozen version; their held-out test needs a later collection.

**Why:** User asked to add the missing collections to the shared prerequisites.

**Options rejected:** C: app runs for 18 controlled-only problems; D: Train Ticket for about 32 Sock Shop-only families (both rejected for now)

**Evidence:** dataset/catalog/problems.csv; Blueprint/latency/CANDIDATE-PROBLEMS.md
