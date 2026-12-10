# How not to structure your database-backed web applications (ORM performance anti-patterns)

## Citation

- **APA:** Yang, J., Subramaniam, P., Lu, S., Yan, C., & Cheung, A. (2018). How not to structure your database-backed web applications: A study of performance bugs in the wild. In *Proceedings of the 40th International Conference on Software Engineering (ICSE '18)*, Gothenburg, Sweden. ACM. https://doi.org/10.1145/3180155.3180194
- **In-text:** (Yang et al., 2018)
- **PDF:** `research-docs/papers/blueprint-references/9 db-latency-dependency-wait (slow_db)/How not to Structure Your Database-Backed Web Applications- A Study of Performance Bugs in the Wild.pdf`
- **Version:** Published conference paper (ICSE'18, ACM copyright block and DOI on p. 1). The PDF pages are numbered 1 to 11. The page range in the ACM proceedings is not printed in this PDF, so the page numbers below are the PDF's own page numbers.
- **Cite key:** yang2018howNot

```bibtex
@inproceedings{yang2018howNot,
  author    = {Yang, Junwen and Subramaniam, Pranav and Lu, Shan and Yan, Cong and Cheung, Alvin},
  title     = {How not to structure your database-backed web applications: a study of performance bugs in the wild},
  booktitle = {Proceedings of the 40th International Conference on Software Engineering (ICSE '18)},
  year      = {2018},
  pages     = {},
  publisher = {ACM},
  doi       = {10.1145/3180155.3180194}
}
```

First author and year confirmed from p. 1: Junwen Yang, ICSE'18 (2018). The file name `yang-2018-db-perf-bugs.md` is correct.

## Why it matters for our paper (2–4 lines)

This is the main empirical catalogue of ORM/database performance anti-patterns (N+1, missing index, loop-invariant queries, over-eager loading, no pagination). It gives the "mechanism" part of our `slow_db`, `slow_query`, `code_n_plus_one`, `code_chatty_calls` and `code_large_payload` blueprints a citable source, with real speedups. It is method/literature support, not a competing RCA method: the paper finds bugs by profiling and code review with app-level instrumentation, never with kernel traces, and has no automated diagnosis except a regex-style static checker.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical bug study + profiling study + small static checker |
| Data source | Bug trackers of 12 Rails apps (140 fixed perf issues) + profiling of latest versions on synthetic data (64 issues) (p. 2, p. 4) |
| Scope (country, system, domain) | Ruby on Rails ORM web apps: forum, collaboration, e-commerce, task management, social network, map (Table 1, p. 3). Small Django check (45 issues, p. 10) |
| Period | Not stated (apps developed for 5 to 12 years, p. 3). Bug-report dates not given |
| Sample size (N, unit) | 12 apps; 140 bug reports; 40 problematic actions with 64 issues; 428 static-checker hits (pp. 4–9) |
| Main method | Manual classification of issues into 9 anti-patterns; manual fixes measured on 20,000-record DB; regex-like static checker for 9 API-misuse patterns |
| Evaluation (metric, baseline) | Server-time speedup of each fix vs the unfixed code; lines of code changed; developer confirmation of reports |
| Main finding (one line, with number) | 9 anti-patterns; fixing 64 issues gives median 2x server-time speedup (max 39x), and average end-to-end page load drops from 4.17 s to 0.69 s (p. 1, p. 9) |

## Section-by-section notes

### Abstract

- ORM frameworks hide query generation, so developers write slow code without seeing it (p. 1).
- 12 real Rails apps, 9 anti-patterns generalised from "more than 200" issues (p. 1). The exact count is 204 = 140 + 64 (Table 6, p. 5).
- 64 issues fixed by hand: median 2x speedup, max 39x, most with fewer than 5 lines changed (p. 1).

### 1. Introduction

- Motivation from industry folklore: users leave if a page does not load in 3 s; every extra 0.5 s cuts traffic by 20% (p. 1). These are blog sources ([24], [35]), not peer-reviewed.
- Core argument: the app developer cannot see the SQL the ORM will generate, and the ORM/DBMS cannot see app semantics, so nobody optimizes across the stack (p. 1).
- Data-related slowness often only appears at production data size, so in-house tests miss it (p. 1). This matters for us: many of these bugs are "scale with data" bugs, not "fixed delay" bugs.
- Three RQs (p. 2): RQ1 how apps perform as data grows; RQ2 common root causes; RQ3 fixes and whether they can be automated.
- Headline answers (p. 2): 11 of 12 apps have pages over 2 s and pages that scale super-linearly; 9 anti-patterns in 3 groups; 6 anti-patterns appear in more than half of the apps; fixes give 2x median, and 39 problematic pages go from 4.17 s to 0.69 s.

### 2. Background

- Rails uses MVC. Models inherit from ActiveRecord; associations (`has_many`, `belongs_to`) are declared in model classes; controllers have actions; views render with templates (Figure 1, p. 2–3).
- Life cycle of a request: route lookup -> controller action -> ORM call like `where` is translated to SQL at run time -> results turned into objects -> view renders (p. 3).
- Claim that findings carry over to Django and Hibernate because they offer similar features (p. 2). Only Django is checked later (p. 10). Hibernate is not checked at all.

### 3. Profiling and study methodology

**3.1 Application selection (p. 3).** 6 categories that cover 90% of Rails apps with over 100 GitHub stars; top 2 apps by stars in each. Sizes 7K LOC (Lobsters) to 145K LOC (Gitlab). Table 1 lists stars, commits, contributors.

**3.2 Profiling methodology (pp. 3–4).**
- No access to real databases. They build synthetic data from public statistics (e.g. gitlab.com/explore, Table 2) with a crawler that fills forms N times (p. 3).
- Three data scales: 200, 2,000 and 20,000 records in the "main" table; other tables scale along. Total DB sizes in Table 3 range from 3 MB to 982 MB (p. 3).
- They argue 20,000 is small: real deployments hold 25,000+ (Lobsters) up to 500 million products (Spree) (p. 4).
- Setup: app in Rails production mode on one AWS m4.xlarge; a Chrome-based crawler on another AWS instance clicks links randomly for 2 hours; each of 3 DB sizes repeated 3 times (p. 4). Data from Chrome logs and the Rails Active Support Instrumentation API (p. 4).
- "Problematic action" = one of the top 10 slowest actions that either spends over 1 s on the server or grows super-linearly from 200 to 2,000 to 20,000 records (p. 4).
- Not stated: which DBMS (MySQL? PostgreSQL?), whether the DB runs on the same VM, cache warm-up, and any variance across the 3 repeats.

**3.3 Report-study methodology (p. 4).**
- Apps with fewer than 1,000 reports: all reports read. 1,000 to 5,000: random 100 fixed reports with keywords "performance", "slow" or "optimization". Gitlab and Redmine (over 10,000): 200 sampled the same way (p. 4).
- Each report cross-checked by at least two authors; 140 kept (Table 4, p. 4). No inter-rater agreement number is given.

**3.4 Threats to validity (p. 4).** They list: other apps may differ; synthetic workload may not match reality; machine/network may differ from users'; unfixed or unclear reports were skipped. The section ends with "we have made our best effort", with no mitigation numbers.

### 4. Profiling results (pp. 4–5)

- 11 of 12 apps have pages with average end-to-end load over 2 s; 6 of 12 over 3 s. Tracks is worst: all its top-10 pages exceed 2 s (p. 4, Figure 2).
- Server time is at least 40% of end-to-end latency for more than half of the top-10 pages in all apps but one (p. 5, Figure 3). For problematic actions, over 50% spend more than 80% of time on the Rails server (p. 5). Footnote 3: server/client/network overlap is "negligible" (p. 5), no number.
- Table 5: 40 problematic actions in total; 34 have scalability problems and 28 take over 1 s of server time (so 22 are both) (p. 5). Tracks alone has 10 "slow & not-scalable" actions.
- 64 performance issues are found inside these 40 actions (p. 5).

### 5. Causes of inefficiencies (pp. 5–8)

Three groups, 9 anti-patterns. Counts below are from Table 6 (p. 5): first number = 64 profiling issues, second = 140 bug reports.

**5.1 ORM API misuses** (about half of all issues, p. 5).

- **5.1.1 Inefficient Computation (IC), 8 / 18.** Same result, worse query.
  - `any?` generates `SELECT COUNT(*)` (full scan if no index); `exists?` generates `SELECT 1 ... LIMIT 1` (Figure 4, p. 6). Swapping it in OneBody gives 1.7x server time (p. 5).
  - `where(c).first` adds an `ORDER BY` primary key; `find_by(c)` does not (p. 5).
  - Moving work to the DBMS: `pluck(:total).sum` (load all rows, sum in Ruby) vs `sum(:total)` (sum in SQL); two `pluck` + in-memory union vs one SQL UNION; `exists?`-then-`find`/`create` vs `find_or_create_by` (p. 6).
  - Moving work to the server: `count` always sends a COUNT query; `size` uses already-loaded rows. Spree-6819 changed this in 17 places (p. 6).
- **5.1.2 Unnecessary Computation (UC), 5 / 17.** Queries that need not run.
  - Loop-invariant query: Redmine-23334 issued the same "read-only fields" query in every loop iteration; hoisting it out gave over 20x for that function (Figure 5, p. 6).
  - Dead-store queries: Spree reloaded `order` after every cart change though it was only used at checkout (p. 6).
  - Queries with known results: Tracks-63 ran a query with `LIMIT 0` (always empty) because 0 was a common setting (Figure 6, p. 6).
- **5.1.3 Inefficient Data Accessing (ID), 15 / 29.** Wrong batching.
  - N+1 (lazy loading): 1 query for N objects, then N queries for their associations. "It appears in 15 problematic actions and 9 performance issues" (p. 7). Lobsters example: 50 `mods`, then 1 query each for `story` = 51 queries and 51 round trips; adding `includes(:story)` cuts page load from 1.10 s to 0.34 s (Figure 7, p. 7).
  - Over-eager loading: Spree-5063, loading 405 products pulled 13,811 variants with 276,220 option_values and froze the page (Figure 8, p. 7). Fix delays (not removes) the load.
  - Inefficient updating: N separate `update` calls instead of one `update_all`; checker finds this in 6 of 12 apps (p. 7).
- **5.1.4 Unnecessary Data Retrieval (UD), 1 / 8.** Loading data that is never used. Gitlab Dashboard/Milestones/index: 3.0 s -> 1.1 s after fix (p. 7). `map(&:id)` loads whole rows; `pluck(:id)` loads only ids (p. 7).
- **5.1.5 Inefficient Rendering (IR), 5 / 0.** Calling a helper like `link_to` once per object in a partial view; faster to render once and substitute strings with `gsub` (Figure 9, p. 7). 2.5x average on 5 actions (p. 7). No bug report proposed this. Note: this is pure app CPU, not database.

**5.2 Database design problems** (pp. 7–8).
- **Missing Fields (MF), 3 / 5.** A derived value computed on every page instead of stored. Openstreetmap computes `location_name` from lat/long/language for every diary: 1 s for 20 diaries; storing it as a column gives 0.36 s (pp. 7–8).
- **Missing Indexes (MI), 3 / 30.** The most common cause in bug reports (30 of 140), but only 3 of 40 problematic actions in latest versions (p. 8). Authors "speculate" developers add indexes after deployment when a query hurts (p. 8). This explains the gap, but it is a guess.

**5.3 Application design trade-offs** (p. 8). 33 of 140 reports are fixed by changing display or removing features (14 DT + 19 FT, matches Table 6).
- **Content Display Trade-offs (DT), 22 / 14.** Showing all matching records on one page. Most common cause of scalability problems: 15 of the 34 non-scalable actions (p. 8). Always fixed by pagination (e.g. Diaspora-5335, 25 contacts per page).
- **Functionality Trade-offs (FT), 2 / 19.** Removing a costly feature. Tracks-870 removed a sidebar whose innocent-looking `@sidebar.active_projects` issued a big SELECT (p. 8). Lobsters `story.edit` spends 1.5 s of a 2 s page on one query that decides whether to show guidelines (p. 8).

### 6. Fixing the inefficiencies (pp. 8–9)

**6.1 Methodology.** Same 20,000-record DB. If an action has several issues, they fix one at a time and report each speedup separately (p. 8). API fixes in model/view/controller files; indexes and fields via Rails migrations; pagination with `will_paginate`. They say they "carefully" keep semantics the same (p. 8); no tests are mentioned as evidence.

**6.2 Results.**
- 64 fixes over 39 actions; 1 Gitlab action spends most of its time in file-system operations and cannot be sped up (footnote 5, p. 9).
- About a quarter of fixes give over 5x; over 60% give over 2x; every anti-pattern has at least one case over 2x (p. 9).
- Max 39x: removing the guideline check in Lobsters `StoriesController.new` (p. 9). So the biggest win changes features, it is not a pure code fix.
- The 40 fixes that keep display and features the same (sections 5.1 and 5.2) average 2.2x, max 9.2x (missing field in Redmine `GanttsController.show`) (p. 9).
- Over the 39 actions: average server time 3.57 s -> 0.49 s; average end-to-end 4.17 s -> 0.69 s, "about 6x" (p. 9).
- 14 of 64 reported fixes got developer feedback; all 14 confirmed, 7 already fixed (p. 9).
- Simplicity: largest change 56 LOC (an IR fix); 27 fixes are 1 line; over 78% are under 5 lines; over 90% of the 3x-or-better fixes are under 10 lines; about 60% are inside one function (p. 9).

### 7. Finding more API misuses (p. 9)

- 9 simple patterns (Table 7): `any?`->`exists?`, `where.first`->`find_by`, add `except(:order)`, `each.update`->`update_all`, `.count`->`.size`, `.map`->`.pluck`, `pluck.sum`->`sum`, `pluck + pluck`->SQL UNION, exists/find/create -> `find_or_create_by`.
- 428 hits in latest versions; authors checked all 428 by hand. 53 confirmed by developers, 29 fixed, none denied (p. 9).
- Only 3 of the 428 overlap the 64 profiled issues, because most hits are not in the slow actions (p. 9). So most checker hits have no measured impact under the paper's workload.
- Implementation details "skipped due to space" (p. 9). They admit many misuse types "cannot be detected simply through regular expression matching" (p. 9). Text also calls this checker "Section 8" in places (p. 5, p. 7), a small cross-reference slip.

### 8. Discussion (pp. 9–10)

- Better ORM APIs: rename confusing APIs (`count`/`size`), add union and rendering support (p. 9–10).
- Tool support: static performance estimation of ORM code, field-persistence advice (p. 10).
- Compiler and runtime optimizations, including "trace-based optimization": runtime switching of lazy/eager loading, automatic pagination, moving work between server and DBMS. "Automated tracing and trace-analysis tools can help model workloads and workload changes" and must "understand the ORM framework and the interaction among the client, server, and DBMS" (p. 10).
- Generalising to Django: API equivalents listed; 15 reports sampled from each of Redash, Zulip, Django-CMS (45 total). They fall into 8 of the 9 anti-patterns (no IR) (p. 10). UC dominates Django-CMS (9 of 15).

### 9. Related work (p. 10)

- Earlier perf-bug studies on C/Java (Jin et al. PLDI'12; Zaman et al. MSR'12) and JavaScript (Selakovic and Pradel ICSE'16).
- Their own CIKM'17 paper overlaps only on UD, DT and part of ID.
- Specific ORM tools: Chen et al. ICSE'14 (N+1 and anti-patterns detection), ICSE'16 (redundant data access), Cheung et al. PLDI'13 (query synthesis), SIGMOD'14 Sloth (query batching). These do not cover UC, IR, MF, MI, FT.

### 10. Conclusion (p. 10)

Restates 12 apps, 9 anti-patterns, many problems in latest versions. No new numbers. Replication package on the Hyperloop site (p. 2).

## Tables and figures explained

All figures and tables on pp. 3–9 were viewed as rendered page images.

- **Table 1 (p. 3).** 12 apps, 2 per category. Gitlab is largest (49,810 commits, 1,276 contributors). Some are small (Fallingfruit: 41 stars, 7 contributors). So "popular" covers a wide range.
- **Table 2 (p. 3).** Gitlab public stats used to shape synthetic data (e.g. 74,678 users own at most 1 project; 4 users own over 1,000). Shows the data is long-tailed, which is why super-linear pages hurt.
- **Table 3 (p. 3).** DB size in MB at 200 / 2,000 / 20,000 records. At 20,000 records: Lobsters 982 MB, Gitlab 764 MB, but Tracks only 62 MB and Fallingfruit 32 MB. So "20,000 records" means very different data volumes per app. Even 982 MB fits in RAM on an m4.xlarge (16 GB). Most "slow DB" effects here are therefore CPU and round-trip effects, not disk I/O.
- **Table 4 (p. 4).** Sampled vs total reports. Gitlab: 22 kept out of 18,038 total; Redmine 22 of 12,117. The keyword filter plus random sampling means the 140 are a small, keyword-biased slice.
- **Figure 2 (p. 4).** Box plot of end-to-end load time of top-10 pages per app at 20,000 records. Most app medians are around 0.5 to 2 s. Tracks is an outlier (median 7.0 s, 75th percentile 8.2 s, max 17.8 s). The PA (problematic actions) box has median about 2.2 s and max 23.5 s. Meaning: the slow pages are seconds slow, not milliseconds, so this is a big-effect setting.
- **Figure 3 (p. 4).** Share of end-to-end time spent on the server. Large spread per app (Fu goes from about 5% to 100%). PA median about 85%. Meaning: for the pages that matter, server-side work (app + DB) dominates; client and network are minor.
- **Table 5 (p. 5).** 40 problematic actions: 6 only slow, 12 only not-scalable, 22 both. Tracks has 10 of the 22.
- **Table 6 (p. 5).** The core result. Totals: profiling 64 = IC 8, UC 5, ID 15, UD 1, IR 5, MF 3, MI 3, DT 22, FT 2. Bug reports 140 = IC 18, UC 17, ID 29, UD 8, IR 0, MF 5, MI 30, DT 14, FT 19. Meaning: in old, fixed bugs, missing indexes (30) and data-access batching (29) dominate. In current code under synthetic load, no-pagination (22) and data-access batching (15) dominate. The two lenses see different bugs, so the "distribution" of causes depends a lot on how you look.
- **Figure 4 (p. 6).** `any?` -> `SELECT COUNT(*)`; `exists?` -> `SELECT 1 ... LIMIT 1`. One word of Ruby changes a full count into an early-exit lookup.
- **Figure 5 (p. 6).** Redmine loop-invariant query hoisted out of the loop.
- **Figure 6 (p. 6).** Tracks guard `unless show_number_completed == 0` avoids a LIMIT 0 query.
- **Figure 7 (p. 7).** Lobsters N+1: `Moderation.limit(50)` -> `Moderation.includes(:story).limit(50)`.
- **Figure 8 (p. 7).** Spree eager-load list with `option_values` removed.
- **Figure 9 (p. 7).** Partial rendering with `link_to` per item vs once plus `gsub`.
- **Figure 10a (p. 8).** Histogram of server-time speedups for the 64 fixes, coloured by anti-pattern. Read from the bars: about 21 fixes under 1.5x, about 4 at 1.5–2x, about 15 at 2–3x, about 5 at 3–4x, about 2 at 4–5x, about 17 over 5x. So about 39 of 64 (61%) exceed 2x and about 17 (27%) exceed 5x, matching the text. The >5x bar is mostly DT (pagination). Meaning: the biggest speedups come from showing less data, not from smarter SQL. About a third of fixes give under 1.5x, which is small. Bar heights are read by eye, so counts are approximate.
- **Figure 10b (p. 8).** LOC per fix: about 27 fixes are 1 line (mostly ID and IC), about 23 are 1–5 lines (mostly DT), very few over 10. Meaning: most fixes are tiny once you know where to look. The hard part is finding the problem, which is exactly what diagnosis tools target.
- **Table 7 (p. 9).** 428 checker hits. `where.first -> find_by` is by far the most common (287), then `any? -> exists?` (42) and `.count -> .size` (42), `.map -> .pluck` (31). Discourse (85) and OneBody (76) have the most. Meaning: easy-to-detect misuses are everywhere, but only 3 of 428 sit in the slow pages, so frequency is not impact.
- **Django table (p. 10).** 45 Django issues across 8 anti-patterns. UC 17 and ID 11 are the largest groups; no IR. Small sample, but it supports the generality claim for the categories, not for the frequencies.

## Key findings to cite (with page numbers)

- 9 ORM performance anti-patterns from 204 issues (140 bug reports + 64 profiling) in 12 Rails apps (p. 2, Table 6 p. 5).
- 11 of 12 apps have pages over 2 s at 20,000 records; 6 of 12 have pages over 3 s (p. 4).
- For over 50% of problematic pages, over 80% of load time is on the server (p. 5).
- Missing index is the most common cause in bug reports (30 of 140) but rare in latest versions (3 of 40 actions) (p. 8, Table 6 p. 5).
- No pagination causes 15 of 34 non-scalable actions (p. 8).
- N+1 appears in 15 problematic actions; Lobsters fix cuts page load from 1.10 s to 0.34 s by turning 51 queries into eager loading (p. 7).
- Median speedup 2x, max 39x (p. 1); 40 semantics-preserving fixes average 2.2x, max 9.2x (p. 9).
- Average server time 3.57 s -> 0.49 s; end-to-end 4.17 s -> 0.69 s over 39 actions (p. 9).
- Over 78% of fixes need fewer than 5 lines; 27 are one line (p. 9).
- Static checker: 428 API misuses; 53 confirmed and 29 fixed by developers; only 3 overlap the 64 profiled issues (p. 9).

## Quotable sentences

> "the ORM framework hides the underlying database query generation and execution." (p. 1)

> "data-related performance and scalability problems are particularly difficult to expose during in-house testing, as they might only occur with large amounts of data that only arises after the application is deployed." (p. 1)

> "In other words, by writing code that contains the anti-patterns discussed earlier, developers degrade the performance of their applications by about 6×." (p. 9)

> "Automated tracing and trace-analysis tools can help model workloads and workload changes, which can then be used to adapt database and application designs automatically." (p. 10)

> "In the side-bar code, the only data-related part is simply a @sidebar.active_projects expression, which seems like a trivial heap access but actually issues a SELECT query and retrieves a lot of data from the database." (p. 8)

## Methodology weaknesses and things glossed over

- **DBMS not named.** The paper never says which database engine, version, or configuration was used, or whether it ran on the same VM as Rails (p. 4). Query-cost claims (e.g. full scan for COUNT) depend on this.
- **No variance.** Profiling repeats 3 times per data size but only averages are reported (p. 4). No error bars on speedups in Figure 10.
- **Synthetic data.** Workloads are built by a crawler from public statistics (p. 3). Their own threats section admits it may not match reality (p. 4). Data skew, cache state and concurrency are not studied: a single random crawler, not concurrent users.
- **Small data.** At 20,000 records, DBs are 32 MB to 982 MB (Table 3, p. 3), so everything fits in memory. Disk I/O effects of missing indexes are likely hidden. This may partly explain why MI is rare in profiling (3 of 40) but common in real bug reports (30 of 140); the authors offer only a speculation (p. 8).
- **Selection of "problematic actions".** Only the top 10 slowest actions per app are examined (p. 4). Issues on other pages are missed, which Table 7 confirms (425 of 428 checker hits are elsewhere, p. 9).
- **Keyword-filtered sampling.** Large trackers are sampled only among reports with "performance", "slow" or "optimization" (p. 4). Perf bugs described in other words are missed.
- **No agreement metric.** Classification "cross-checked by at least two authors" (p. 4), but no Cohen's kappa or disagreement count.
- **Small text/table mismatches.** UD: text says 9 reports (p. 7), Table 6 says 8 (p. 5). DT: text says 7 of 140 reports (p. 8), Table 6 says 14 (p. 5). N+1: "9 performance issues" (p. 7) vs ID 29 in reports, which may be because ID also contains eager-loading and updating, but this is not explained. Checker is called "Section 8" but it is Section 7 (pp. 5, 7).
- **Headline 39x is a feature removal.** The max speedup comes from deleting a check (p. 9), not from fixing a coding mistake. The fair number for pure fixes is 2.2x average, 9.2x max (p. 9).
- **"Median 2x" vs "average 2.2x".** The abstract gives a median over all 64 fixes; Section 6 gives an average over 40. It is not stated whether "average" is arithmetic or geometric mean of ratios.
- **Semantics preservation not tested.** "We carefully apply fixes" (p. 8); no test suite results are given.
- **Static checker not evaluated for recall.** Implementation skipped (p. 9); precision is claimed 100% by manual check; recall unknown.
- **Generalisation.** Hibernate claim untested; Django check is 45 reports from 3 apps (p. 10).
- **Only app-level instrumentation.** Chrome logs and Rails Active Support Instrumentation (p. 4). No OS-level view. The one Gitlab action dominated by file-system work is just dropped (footnote 5, p. 9).

## Open questions the paper leaves

- How do these anti-patterns look from below the application, without SQL text or ORM hooks? Yes, our work can answer this for N+1, slow query (missing index), chatty calls and large payloads, with kernel traces.
- Can an N+1 problem be told apart from a slow network path to the DB, given both raise "time waiting on the DB"? Our `code_n_plus_one` vs `slow_db` runs can answer this (round-trip count vs per-round-trip latency).
- How do the anti-patterns behave under concurrent load and DB contention, not a single crawler? Partly: our runs use a load generator with concurrency.
- Does the missing-index rarity in profiling come from in-memory data? Not directly, but our `slow_query` runs could show whether an index drop produces block I/O or only CPU on the DB side.
- Runtime/trace-based switching between lazy and eager loading (p. 10). Not our scope.

## How we can use it

- **Related-work sentence (draft):** "Database access anti-patterns such as N+1 queries, missing indexes, loop-invariant queries and over-eager loading are common in real web applications and often cost 2x or more in server time (Yang et al., 2018). Their study finds them through application profiling and code review; we instead diagnose the same mechanisms from kernel traces, without access to SQL text or ORM instrumentation."
- **Method to borrow:**
  - The 9-category taxonomy as the mechanism list for the database/code blueprints, and as a checklist of what the `slow_db`-type selector must separate.
  - The "problematic action" rule (over 1 s server time OR super-linear growth across 3 data sizes, p. 4) as an idea for a scale-based test: an N+1 or no-pagination bug grows with data; a fixed network delay does not.
  - Their fix-and-measure step: they confirm a cause by fixing it and measuring speedup. This is a counterfactual check we can mention as a validation idea for blueprint verdicts.
- **Compare with our results:** Their effect sizes (seconds per page, 2x median) are much bigger than a typical injected fault in our runs. If our `code_n_plus_one` effect is milder, say so: our tools must work at smaller effects.
- **Kernel events and signals a blueprint should check (per anti-pattern).** These are implications we derive; the paper itself uses no kernel data.
  - **N+1 / chatty calls / inefficient updating (ID, UC loop-invariant, `code_n_plus_one`, `code_chatty_calls`):** count DB round trips per request. In LTTng: `syscall_entry/exit_sendto`, `recvfrom`, `write`, `read`, `sendmsg`, `recvmsg` (and `poll`/`epoll_wait`) on the DB socket fd, matched to the caller thread. Expect many small send/recv pairs per request, each short, with `sched_switch` (prev_state = S) and `sched_waking` of the app thread per round trip; on the wire many small `net_dev_xmit` / `netif_receive_skb` packets. Signal: round trips per request rise with rows returned; per-round-trip latency is normal. Total wait = N x RTT.
  - **Slow DB path (`slow_db`, our proxy delay):** same number of round trips as baseline, each one longer. App thread blocked in recv with a long gap before wakeup. DB process (and toxiproxy, which sits in our catalogue-db path) shows no extra CPU. This is the key contrast with N+1.
  - **Missing index / inefficient query (MI, IC; `slow_query`):** few round trips, but the reply to one statement type is slow. On the DB side (mysqld threads): long on-CPU runs (`sched_switch` with the DB thread running long), and, if data is not cached, `block_rq_issue`/`block_rq_complete` and page-cache misses. App thread waits in one long recv. Signal: latency concentrated in one request type, DB CPU up, round-trip count unchanged.
  - **Over-eager loading / unnecessary data retrieval / no pagination (ID-eager, UD, DT; `code_large_payload`):** large bytes per reply (return values of `recvfrom`/`read` summed per request), many `netif_receive_skb` events, then app-side CPU and memory work: `mm_page_alloc`, page faults, `brk`/`mmap` growth, GC-like CPU bursts. Signal: bytes per request grow with data size; latency grows with bytes.
  - **Computation in the app, not the DB (IR, MF, `pluck.sum`):** long app on-CPU runs with few DB syscalls during the slow part. A `slow_db` blueprint should explicitly rule these out: if the slow request spends its time on-CPU in the app, the database is not the cause.
  - **Limit:** kernel traces do not show SQL text or ORM call sites. Loop-invariant and known-result queries look like N+1 from the kernel (same-size repeated messages). The blueprint can say "repeated round trips", not which line of Ruby/Java caused them.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not just use APM / ORM instrumentation, which sees the SQL?" This paper shows the standard approach needs app-level hooks and manual code review, and still misses bugs outside the top-10 pages. Our angle (no app changes, kernel-only) is a different trade-off; we must state that we lose query text. PLAN.md ids: to verify, not checked by this reader.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to our blueprints `3_slow_db`, `53_slow_query`, `23_code_n_plus_one`, `50_code_chatty_calls`, `37_code_large_payload` (folder names in `Blueprint/latency/`; problem rows in `dataset/catalog/problems.csv`). The paper is the literature source for these mechanisms.
- Their call for "automated tracing and trace-analysis tools" that understand "the interaction among the client, server, and DBMS" (p. 10) is close to our motivation. They mean app-level traces; we do it at kernel level.
- Their data is app profiling only (Chrome logs, Rails instrumentation). No kernel tracing, no agent, no automated RCA. Their "diagnosis" is human profiling plus a regex-like checker. So there is no baseline to compare against directly.
- The Gitlab action dominated by file-system time that they could not fix (p. 9) is the kind of case only an OS-level view explains.

## To verify

- ACM proceedings page range (not printed in this PDF).
- Whether "average speedup 2.2x" (p. 9) is arithmetic or geometric mean.
- Which DBMS was used (not stated in paper; maybe in the replication package at hyperloop.cs.uchicago.edu).
- PLAN.md reviewer ids that this paper helps with (not checked).

## Terms

- ORM (Object-Relational Mapping): a library that lets code treat database rows as normal objects and writes the SQL for you.
- Ruby on Rails / ActiveRecord: a popular Ruby web framework and its ORM layer.
- MVC (model-view-controller): a way to split a web app into data classes, request handlers and page templates.
- Controller action: the function that handles one kind of web request (one page).
- N+1 query problem: loading N items with one query and then running one more query per item, so N+1 database round trips instead of one or two.
- Lazy loading: fetching related data only when the code first touches it, which can cause N+1.
- Eager loading: fetching related data up front in the same query; too much of it loads data that is not needed.
- Loop-invariant query: a query inside a loop that returns the same answer each time and could run once before the loop.
- Database index: a lookup structure that lets the database find rows without scanning the whole table.
- Pagination: showing a fixed number of records per page instead of all of them.
- Super-linear scaling: run time grows faster than the data size (for example, 10x data gives more than 10x time).
- Round trip: one request sent to the database and its reply coming back; each costs at least one network delay.
- Static checker: a tool that scans source code for risky patterns without running it.
- Partial view: a small template file reused to render one item inside a larger page.
