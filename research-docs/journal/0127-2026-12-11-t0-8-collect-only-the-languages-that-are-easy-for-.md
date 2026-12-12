# 0127 · decision · T0.8: collect only the languages that are easy for a family; skip the hard ones

- **type:** decision
- **date:** 2026-12-11T23:17-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.8
- **engine:** 0.7.0

A family is collected in every language where its fault is natural to build; a language that needs a workaround (helper code, a second process model, a runtime-specific trick) is skipped and listed with its reason. Applied to the J designs: J6 drops Java (WatchService needs one folder per watch).

**Why:** Owner, 12-12-2026: 'we do not have to collect each language - if it is difficult for some language skip it.' Saves program work; the blueprints are about the kernel mechanism, and at least one language shows it.
