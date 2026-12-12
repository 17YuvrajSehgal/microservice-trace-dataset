# 0126 · question · Q-030 answered: Split: develop and pilot everything for T0.8 (recipes,...

- **type:** question
- **date:** 2026-12-11T23:02-05:00
- **by:** Yuvraj Sehgal
- **stage:** 3 Execute · task T0.3 · side task T0.8
- **engine:** 0.7.0

**Question (Q-030):** Use local VMs on the laptop (KVM inside WSL) for T0.8 recipe development and pilots, and later for the T0.9 portability set, while the real T0.8 collection stays on the two GCP VMs?

**Answer:** Split: develop and pilot everything for T0.8 (recipes, program code, event checks) on local VMs on the laptop (KVM in WSL); once 100% ready, run the final collection on the GCP VMs, so development is local and the dataset runs stay on one cloud machine shape.

**User's words:** "let's setup the local environment and prepare the recipes, and everything locally using the Local VMs on your laptop"

Asked by claude on 2026-12-11T22:56. Answered by Yuvraj Sehgal on 2026-12-11T23:02.
