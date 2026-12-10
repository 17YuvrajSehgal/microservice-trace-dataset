# 0027 · decision · Papers folder moved to research-docs/papers (user request)

- **type:** decision
- **date:** 2026-12-10T00:33-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

git mv of the old reading-papers library (179 tracked files kept history; 223 PDFs, still ignored by git under the same default-deny rules, now on research-docs/papers/**). Engine papers dir set to research-docs/papers; all 202 registered paths updated with their status kept. Re-adopt re-registered 20 duplicate PDF copies (merged again) and the mislabelled file (P-280, marked unreadable). Notes PDF lines, the thesis related-work context doc and archive/README.md updated. Old progress-notes and archived docs keep the old path as history. Gotcha: merged duplicate copies are not in papers.json, so any future init --adopt re-registers them; merge again or delete the extra copies.

**Why:** User asked for the papers to live in research-docs/ beside the notes, not under archive/.

**Evidence:** git commit of this move; .gitignore lines 40-55
