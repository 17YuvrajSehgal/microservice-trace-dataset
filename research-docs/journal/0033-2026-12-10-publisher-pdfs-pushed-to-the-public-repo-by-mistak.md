# 0033 · lesson · Publisher PDFs pushed to the public repo by mistake; ignore rule added

- **type:** lesson
- **date:** 2026-12-10T00:50-05:00
- **by:** claude
- **stage:** 1 Plan
- **engine:** 0.7.0

Commit 5ea3b65 (pushed) included 7 publisher PDFs the user had saved in research-docs/literature/ while I ran 'git add -A research-docs'. Removed from the tree in 219ec95 and research-docs/**/*.pdf added to .gitignore. They remain in public history until the history is rewritten (needs the user's yes: force push). User's 8 downloads registered (OScope, RCAFlow, AIOps 2.0, TSGen, LLexus, HERO, RunbookFX, HybridRCA) and 8 readers started.

**Why:** Public repo; papers are copyrighted. Never stage a whole folder without checking for binaries.

**Evidence:** git show --stat 5ea3b65; .gitignore last lines
