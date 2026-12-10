# 0075 · decision · T0.0 added: mine the partner's Jira tickets (NDA, local model only), at most 10 new problems

- **type:** decision
- **date:** 2026-12-10T17:29-05:00
- **by:** claude
- **stage:** 2 Scope
- **engine:** 0.7.0

Q-016: ticket mining is in this plan, before T0.1, capped at 10 uncovered problems. Tickets are read only by a local open-weight model (laptop if good enough, else Nibi); never git, never a cloud LLM; only an owner-reviewed table of generic problems and counts leaves the machine. Pipeline is written against the schema only. Pilot of 50 hand-labelled tickets before the full run. New problems must still be reproduced and collected on our testbed (T0.1), since tickets carry no publishable traces. The coverage number goes into the Ciena case study (T10.1).

**Why:** Real industry problems make the library stronger and give a coverage result; the cap keeps the collection bounded.

**Options rejected:** Coverage number only; follow-up work (not chosen).

**Evidence:** research-docs/PLAN.md T0.0
