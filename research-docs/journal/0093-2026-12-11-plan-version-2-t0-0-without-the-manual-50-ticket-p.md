# 0093 · major-change · Plan version 2: T0.0 without the manual 50-ticket pilot; data rule as practised

- **type:** major-change
- **date:** 2026-12-11T13:03-05:00
- **by:** claude
- **stage:** 2 Scope · task T0.0
- **engine:** 0.7.0

After the Critic's review of T0.0 the owner decided the manual labelling is not needed and unlocked the plan. Changes to T0.0 only: (1) removed the pilot in which the owner labels 50 tickets and its agreement table; (2) the consequence is written into the contract: labels come from one model reading, no human check, no second rater, and the not-a-problem share and the OS-level split have no measured accuracy; (3) the data rule now describes what happened: raw tickets only on owner-controlled machines and a local model, generic records readable by the assistant and reader agents with the owner's permission, record files git-ignored and unpublished, reported records set aside; (4) method steps describe the reader-agent labelling, the hand grouping, the fold-in rule with coverage reported both ways, and the filter estimate from 300 dropped tickets; (5) evidence and done-when adjusted. No other task changed.

**Why:** The owner does not want to spend time on manual labelling; the review required the plan and the practice to agree.

**Options rejected:** Keep the plan and label 50 tickets (about one hour of the owner's time); replace the human pilot by a second independent model reading with an agreement number (offered, not chosen).

**Evidence:** research-docs/PLAN.md T0.0; research-docs/journal/0089 (review)
