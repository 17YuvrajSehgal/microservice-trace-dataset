# Database access bugs in Java applications (Liu, Mondal, Chen 2024)

## Citation

- **APA:** Liu, W., Mondal, S., & Chen, T.-H. (2024). An empirical study on the characteristics of database access bugs in Java applications. *ACM Transactions on Software Engineering and Methodology*. arXiv:2405.15008v1. (Volume, issue, article number and DOI: to verify.)
- **In-text:** (Liu et al., 2024)
- **PDF:** `research-docs/papers/blueprint-references/future-blueprints/An Empirical Study on the Characteristics of Database Access Bugs in Java Applications.pdf`
- **Version:** Preprint. arXiv:2405.15008v1, 23 May 2024 (p. 1). It uses the TOSEM template, but the header has placeholder values: "Vol. 1, No. 1", "Article ." and DOI "XXXXXXX.XXXXXXX" (p. 1). So it is the author version, not the final published copy. Page numbers in the published TOSEM version may differ.
- **Cite key:** liu2024dbaccessbugs

```bibtex
@article{liu2024dbaccessbugs,
  author  = {Liu, Wei and Mondal, Shouvick and Chen, Tse-Hsun (Peter)},
  title   = {An Empirical Study on the Characteristics of Database Access Bugs in Java Applications},
  journal = {ACM Transactions on Software Engineering and Methodology},
  year    = {2024},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {},
  note    = {arXiv:2405.15008v1. Volume, number, pages and DOI to verify (preprint shows placeholders)}
}
```

## Why it matters for our paper (2–4 lines)

It is a bug taxonomy (25 root causes, 5 categories) for how Java apps talk to relational databases. We can use it as a mechanism reference for the slow_db, db_table_lock and code_* blueprints, and to argue in the discussion which DB bug classes a kernel trace can and cannot see. Its main lesson for us is negative: almost all of these bugs are functional (wrong SQL, exceptions, wrong rows). Only a small slice (cache misuse, missing cache, inefficient API call, 17 of 423) is about performance, and none is about locks or slow queries.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study (mining issue trackers + manual coding) |
| Data source | Jira/GitHub issue trackers and fix commits of 7 open-source Java apps |
| Scope (country, system, domain) | Java apps on relational DBMSs (MySQL, PostgreSQL, etc.); 4 use JDBC, 3 use Hibernate ORM; e-commerce, ERP, chat server, DB tool, CMS, medical records |
| Period | Each app from its first report to 06/2021 (BroadleafCommerce only to 03/2017) (p. 6) |
| Sample size (N, unit) | 5,323 fixed bug issues studied; 423 database access bugs (237 JDBC, 186 Hibernate); 4,900 non-DB bugs (p. 3, p. 7) |
| Main method | Keyword filter + manual check; two authors code root causes (Cohen's kappa 0.83); Spearman correlation for trends |
| Evaluation (metric, baseline) | Counts and percentages; non-DB bugs are the comparison group in RQ1 |
| Main finding (one line, with number) | SQL query, schema and API bugs are 84.2% of DB access bugs; SQL query bugs are 54% under JDBC, API bugs 38.7% under Hibernate (p. 1, p. 16) |

## Section-by-section notes

### Abstract

- 423 DB access bugs from 7 large Java open-source apps using relational DBMSs (p. 1).
- DB and non-DB bug counts follow a similar trend over time, but the files changed to fix them are different (p. 1).
- 5 main categories (SQL queries, Schema, API, Configuration, SQL query result) and 25 root causes (p. 1).
- SQL queries + Schema + API = 84.2%. SQL query bugs are 54% under JDBC; API bugs 38.7% under Hibernate (p. 1).

### 1. Introduction

- Two ways to reach a DB from Java: write SQL by hand and run it through JDBC, or use an ORM (Hibernate) that writes SQL for you (p. 2).
- Problem with JDBC: SQL text is not checked at compile time, so typos fail only at run time (p. 2).
- Problem with ORM: it hides the SQL, so developers misuse its API; the generated SQL can fetch data that is never used, which gives performance bugs (p. 2, citing Chen et al. ICSE 2014).
- Prior work covers SQL semantic errors, SQL anti-patterns, SQL code smells and DB performance anti-patterns (Shao et al. list 34 performance anti-patterns; Redgate lists 119 smells) (p. 2). Authors say nobody has studied DB access *bugs* as a whole.
- Root cause definition: "a human mistake in the program code, database schema, or configuration that causes database access errors" (p. 2). Note: this definition is about the code change, not about the runtime mechanism. That is different from our blueprints, where root cause means the runtime mechanism (lock wait, CPU cap, slow disk).
- Three RQs: occurrence trend (RQ1), root causes (RQ2), category vs. technology (RQ3) (p. 3).
- Claims to be "the first empirical study of database access bugs" (p. 3). Dataset is public at github.com/SPEAR-SE/empirical-db-issue-data (p. 22, ref [5]).

### 2. Background

- Fig. 1 (p. 5) shows the same read done in JDBC (hand-written SELECT, manual ResultSet to object loop) and in Hibernate (@Entity/@Table/@Column mapping, then `session.get`).
- Schema and code co-evolve; a renamed column breaks a hand-written query at run time (p. 5).
- JDBC risk = SQL text errors. Hibernate risk = API misuse and hidden SQL (p. 5).

### 3. Case study setup

- 3.1 App selection (p. 5-6): top 100 starred Java GitHub apps using a DB; must have an issue tracker with DB bug reports; more than 1,000 commits and at least 100 fixed bug reports. Seven apps survive.
- Apps span 117K to 1,610K LOC, 10K to 52K commits, 5 to 16 years (p. 6, p. 19).
- 3.2 Bug collection (p. 6-7): issues typed "bug" with status fixed/resolved. Apps with under 1,000 fixed bugs: all studied. Apps with 2,359 to 4,607: random sample at 95% confidence, 3% margin.
- Keyword filter: database, constraint, MySQL/PostgreSQL/SQLite/Oracle/DB2/SQL Server, SQL, Hibernate, JDBC (p. 7). Keywords came from reading 50 random DB issues (p. 6).
- Then manual check to remove false positives (example BroadleafCommerce#378, a UI refresh bug that only mentions "database") (p. 7).
- Result: 3.8% to 13.2% of studied bugs per app are DB access bugs (p. 7).

### 4. Case study results

#### 4.1 RQ1: trend

- Bugs binned by report date (3, 6 or 12 month bins per app) (Fig. 2, p. 8).
- DB bugs appear across the whole history, not only at first release (p. 8).
- Spearman r_s between DB and non-DB bug counts per bin: 0.4 to 0.9 (Table 2, p. 9).
- Fixed files differ: DB bug fixes touch 33 to 182 unique files; non-DB fixes touch 452 to 2,946; DB files are 2% to 20% of all fixed files; 23 to 90 files are shared (Table 3, p. 9).

#### 4.2 RQ2: root causes

Method (p. 10): Phase I, two authors code each bug alone from title, description, commits, comments, code change. Phase II, merge and resolve disagreements; kappa 0.83 ("almost perfect"). Phase III, group into 5 categories by the stage of DB access where the bug happens.

- **SQL Queries, 169/423 (40%)** (p. 10-11)
  - Syntax error 108 (63.9% of this category). Example ADempiere #2494: generated WHERE clause `WHERE ( AND C_BP_Group_ID=103)` gives `PSQLException: syntax error at or near "AND"` (p. 10).
  - Logic error 45 (26.6%), e.g. missing WHERE condition (p. 10).
  - Incompatible with some DBMS 11 (6.5%); invalid user-defined function 3 (1.8%); data type conversion 2 (1.2%) (p. 10-11).
  - Authors checked tests by hand and say many bad queries were not covered by tests; they propose "SQL query coverage" as a test criterion (p. 11-12).
- **Schema, 95/423 (22.5%)** (p. 12-13)
  - Constraint violation 46 (48.4%): not-null, foreign key, unique, primary key. Example Openfire #692: hostname left null after an uncaught exception, then INSERT into a NOT NULL column fails (p. 12).
  - Non-existent table/column 20 (21.1%), from schema/code co-evolution (p. 12).
  - Poor schema design 11 (11.6%), e.g. missing unique constraint gives duplicates (p. 12-13).
  - Invalid column value 9 (9.5%), e.g. value longer than column size (p. 13).
  - Invalid schema change 9 (9.5%), e.g. CREATE UNIQUE INDEX fails on existing duplicates (p. 13).
- **API, 92/423 (21.7%)** (p. 13-14)
  - Incomplete/invalid entity values 21 (22.8%); incorrect call flow 18 (19.6%), e.g. never calling save after update (BroadleafCommerce #1538); inconsistent entity state 16 (17.4%), e.g. Hibernate `NonUniqueObjectException` (p. 13-14).
  - Bugs inside JDBC driver/Hibernate 9 (9.8%); missing exception handling 8 (8.7%); incorrect parameter 7 (7.6%); Hibernate proxy misuse 6 (6.5%); transaction misuse 4 (4.3%); inefficient API call (fetches too much data, performance bug) 3 (3.3%) (p. 14).
- **Configuration, 38/423 (9%)** (p. 14-15)
  - Wrong connection URL/host/port 16 (42.1%); driver version incompatible with DB version 12 (31.6%); wrong ORM config 10 (26.3%), e.g. duplicate @JoinTable adds duplicate rows (p. 14).
- **SQL Query Result, 29/423 (6.9%)** (p. 15)
  - Wrong conversion of rows to objects 15 (51.7%), mostly JDBC (p. 15).
  - Cache misuse 10 (34.5%). Example dotCMS #5553: whole cache cleared instead of one entry, which causes performance bugs from needless reloads (p. 15).
  - Missing cache 4 (13.8%). Example dotCMS #6288: frequently queried table not cached, "significant data retrieval overhead" (p. 15).

#### 4.3 RQ3: category vs. technology

- JDBC apps: metasfresh, Openfire, ADempiere, DBeaver (237 bugs). Hibernate apps: BroadleafCommerce, dotCMS, OpenMRS (186 bugs) (p. 16).
- SQL query bugs: JDBC 128/237 (54%), Hibernate 41/186 (22%). Hibernate still has SQL bugs because developers write HQL/JPQL by hand (p. 16-17).
- API bugs: Hibernate 72/186 (38.7%), mostly in persist/update calls (p. 16).
- Schema bugs: JDBC 51/237 (21.5%), Hibernate 44/186 (23.7%). Under JDBC 18/51 (35.3%) are non-existent table/column; under Hibernate only 2/44 (4.5%), since one mapping change fixes all queries. Under Hibernate 31/44 (70.5%) are constraint violations; Hibernate has @NotNull but no built-in check for foreign key, primary key or unique (p. 17).
- Cache issues inside SQL-result bugs: JDBC 5/13 (38.5%), Hibernate 9/16 (56.3%) (p. 17).

### 5. Discussion

- Need static tools that check SQL syntax and SQL/schema consistency across frameworks; existing ones (dbcritic, holistic) are limited mostly to JDBC (p. 17-18).
- Change impact analysis: when the schema changes, find all affected queries and ORM calls (p. 18).
- ORM support: an "entity object checker" for unset fields; detection of wrong API call order (p. 18).
- Test adequacy: SQL query coverage, DB coverage (schema, constraints), SQL-specific mutation operators (p. 18).
- JDBC vs Hibernate choice: they read the top 15 Stack Overflow questions comparing the two and contacted main contributors. Contributors say Hibernate code is easy to read but developers "may not truly know the automatically generated SQL queries", which "may cause major slowdowns or failures after deployment" (p. 18-19). No count of how many contributors replied.

### 6. Threats to validity

- External: 7 Java apps; metasfresh is a 2015 fork of ADempiere, kept because both study periods are after the fork and code differs (p. 19). Only relational DBs, no NoSQL (p. 19).
- Internal: coder bias, handled by two coders and kappa. Only JDBC vs Hibernate considered as a factor; other factors (design, coding style) set aside after checking docs (p. 19-20). Only Java; they expect overlap with Ruby/Python ORMs, e.g. fetching too much data, no batching, caching (p. 20).
- Construct: sampling noise; keyword list may miss DB bugs with little text (p. 20). They looked for a link between dev process and bug trends and found none clear; spikes match big releases (p. 20).

### 7. Related work

- DB access issues: SQL semantic errors (Brass and Goldberg), SQL anti-patterns (Karwin; SQLCheck), SQL code smells (Redgate 119; Muse et al. MSR 2020), DB performance anti-patterns (Shao et al. ICSME 2020; Yang et al. ICSE 2018; Yan et al. CIKM 2017) (p. 21).
- Test adequacy for DB apps: command-form coverage, SQL predicate coverage, schema constraint coverage; SQL mutation operators (SQLMutation, JDAMA) (p. 21-22).
- Schema/code co-evolution: Curino et al., Maule et al., Qiu et al. FSE 2013, Chen et al. MSR 2016 (p. 22).

### 8. Conclusion

- Repeats the 40% SQL query and 22.5% schema shares; calls for SQL-coverage test generators and DB-coverage tests (p. 22).

### References and appendices

- References p. 22-25. No appendix. Replication package [5] on GitHub (p. 22).

## Tables and figures explained

- **Table 1 (p. 6, read from extracted text).** Per app: persistence tech, stars, LOC, commits, study period, fixed bugs, studied bugs, DB bugs. DB bug share ranges from 27/712 (3.8%, metasfresh) to 106/801 (13.2%, DBeaver). Meaning: DB access bugs are a minority, about 1 in 8 at most. DBeaver is a DB client tool, so its high share is expected and inflates the JDBC side.
- **Fig. 2 (p. 8, viewed as image).** Bar histograms per app of reported bugs per bin, DB bugs as grey bars at the bottom, non-DB as white, with density curves. The grey DB bars are tiny (usually under 15 per bin, ADempiere peaks near 30). The "similar trend" claim mainly says DB bugs rise and fall with total bug activity. It does not show that DB bugs have any special timing.
- **Table 2 (p. 9, viewed as image).** Spearman r_s of DB vs non-DB counts per bin. 0.9 for BroadleafCommerce, metasfresh, DBeaver; 0.4 to 0.5 for dotCMS and OpenMRS. Meaning: when more bugs get reported overall, more DB bugs get reported. No p-values, and bins are few (some apps have about 10 bins), so these coefficients are noisy. The text says "four apps strong, two moderate" (p. 8) but that is seven apps; the counts depend on which interval you read (3 months: 4 strong at 0.7-0.9, 3 at 0.4-0.5). Small mismatch.
- **Table 3 (p. 9, viewed as image).** Unique files changed in DB vs non-DB fixes. E.g. metasfresh 72 vs 2,946 (2%); DBeaver 182 vs 735 (20%). Meaning: DB fixes touch a small, mostly separate set of files. But DB bugs are also only 4% to 13% of the bugs, so fewer files is partly just fewer bugs. The authors do not normalise per bug.
- **Table 4 (p. 11, read from extracted text).** The full taxonomy with counts. I checked the sums: 169 + 95 + 92 + 38 + 29 = 423. Performance-related rows: inefficient API call 3, cache misuse 10, missing cache 4, total 17/423 (about 4%). No row for slow query, lock wait, deadlock, connection pool exhaustion or N+1 queries.
- **Fig. 4 (p. 16, viewed as image).** Bar chart, % of each category for Hibernate vs JDBC. JDBC: SQL ~54, Schema ~21.5, API ~8.4, Config ~10.5, Result ~5.5. Hibernate: SQL ~22, Schema ~23.7, API ~38.7, Config ~7, Result ~8.6. I derived the JDBC API (20), JDBC config (25) and Hibernate config (13) counts from the totals; they match the bar heights. Meaning: the access technology shifts where bugs land; hand SQL makes SQL bugs, ORM moves them into API misuse. Schema bugs are about the same in both.
- There is no Figure 3 in the paper; numbering jumps from Fig. 2 (p. 8) to Fig. 4 (p. 16). Probably a leftover from an earlier draft.

## Key findings to cite (with page numbers)

- 423 DB access bugs out of 5,323 studied fixed bugs in 7 Java apps (p. 3, p. 7).
- 25 root causes in 5 categories; SQL queries 40%, Schema 22.5%, API 21.7%, Configuration 9%, SQL query result 6.9% (p. 10-15).
- SQL syntax errors alone are 108/423, about a quarter of all DB access bugs (p. 10-11).
- SQL query bugs 54% of JDBC bugs; API bugs 38.7% of Hibernate bugs (p. 16).
- Hibernate cuts "non-existent table/column" bugs (2/44 vs 18/51 for JDBC) but not constraint violations (31/44) (p. 17).
- Cache misuse and missing cache cause performance bugs (14 bugs together) (p. 15).
- Inter-rater kappa 0.83 (p. 10).

## Quotable sentences

> "we define the root cause as a human mistake in the program code, database schema, or configuration that causes database access errors." (p. 2)

> "since the syntax of SQL queries is not checked during compile time, syntax errors in SQL queries may lead to production issues." (p. 2)

> "developers may not truly know the automatically generated SQL queries by Hibernate, which may cause major slowdowns or failures after deployment." (p. 19)

> "Hibernate cannot abstract database access completely, so many issues such as SQL query bugs and Schema bugs still exist when using Hibernate." (p. 17)

## Methodology weaknesses and things glossed over

- **Keyword filter bias.** Bugs are kept only if the report mentions words like "database" or "SQL" (p. 7). Performance bugs are often reported as "page is slow" with no DB word. So slow-query, lock and N+1 bugs are likely under-counted. This matters for us: the tiny performance share may be partly an artifact of the filter.
- **Only "bug"-typed, fixed issues.** Performance problems are often filed as "improvement" or "task", not "bug". Not discussed.
- **No severity or symptom dimension.** They say most bugs cause exceptions or wrong results (p. 3), but there is no table of symptoms (crash, wrong data, slowdown). We cannot tell how many bugs were performance symptoms.
- **Root cause = code mistake, not runtime mechanism.** No bug is linked to any runtime evidence (logs, traces, metrics). Nothing about how each bug was detected or diagnosed.
- **RQ1 is weak.** Correlation of counts per time bin mostly reflects overall project activity. No p-values, few bins, no control for release cadence. Table 3 file counts are not normalised for the much smaller number of DB bugs.
- **Technology confounded with app.** JDBC vs Hibernate is compared across different apps (4 vs 3). DBeaver (a DB tool, 106 bugs) is in JDBC. Differences may come from app domain, not the technology. The authors mention other factors (p. 19-20) but do not test them.
- **metasfresh is a fork of ADempiere** (p. 19); 90 of the JDBC bugs come from two related code bases.
- **Small mismatches.** Text "business logic error when calling database access APIs" (p. 13) vs table "Incorrect flow of calling APIs" (p. 11); SQL query result is 6.9% on p. 15 but 6.8% on p. 22; "four strong, two moderate" for seven apps (p. 8); missing Fig. 3.
- **Test coverage claim is qualitative.** "many problematic SQL queries are not fully covered by test cases" (p. 11) has no number.
- **Developer survey is anecdotal.** Contributors "contacted", no count or method (p. 19).

## Open questions the paper leaves

- How many DB access bugs show up as performance problems (slow queries, lock waits, pool exhaustion), and are they under-counted by the keyword filter? Our work can partly answer the runtime side: which DB performance faults are visible in kernel traces.
- How are these bugs detected and diagnosed in production? Not studied. Our blueprints are exactly a diagnosis procedure, but only for performance faults.
- Do findings hold for microservices with many small DBs (MongoDB, MySQL per service, as in Sock Shop and Train Ticket)? NoSQL is out of scope (p. 19). Sock Shop uses MongoDB and MySQL; Train Ticket uses MySQL/MongoDB depending on version (to verify for our pinned forks).
- Can runtime data separate "wrong SQL" (fast error) from "slow SQL" (long wait)? Our kernel traces could, see below.

## How we can use it

- **Related-work sentence (draft):** "Liu et al. (2024) classify 423 database access bugs from seven Java applications into 25 root causes; most are functional errors such as SQL syntax mistakes and schema constraint violations, and only a few, such as cache misuse, are performance bugs. Our database blueprints target the opposite slice: performance faults whose cause is a runtime mechanism, such as lock waits or slow storage, diagnosed from kernel traces."
- **Method to borrow:**
  - Their 5-stage split (query, schema, API, configuration, result handling) is a good checklist for the "what this blueprint does NOT cover" part of the slow_db and db_table_lock blueprints.
  - Two coders + Cohen's kappa for labelling. If we hand-label root causes or blueprint verdicts, report kappa the same way.
- **Mechanism notes for our blueprint families (our hypotheses, not the paper's claims):**
  - *SQL syntax / schema / constraint errors (62% of their bugs).* Runtime look: the DB answers fast with an error. Kernel signal: short request-response on the DB socket (small `recvfrom` after `sendto`), no long blocking, then often an HTTP 5xx and an exception stack in logs. Kernel traces alone cannot say "syntax error" vs "constraint violation"; logs can. This is a code_* style fault where logs beat kernel traces.
  - *Wrong connection config / driver mismatch (28 bugs).* Kernel signal: `connect()` returning ECONNREFUSED or timing out, DNS lookups to a wrong host, repeated reconnect loops. Close to our dependency_outage blueprint.
  - *Missing cache / cache misuse (14 bugs).* Kernel signal: more DB round trips per request (more `sendto`/`recvfrom` pairs on the DB port), more DB-side CPU, higher latency without any lock wait. Could be a code_* family candidate ("cache flush storm").
  - *Inefficient API call / fetching too much (3 bugs, plus the Chen et al. ORM anti-pattern line).* Kernel signal: large receive bytes on the DB socket per request, more memory copy and GC in the JVM.
  - *Transaction misuse (4 bugs).* The only row near db_table_lock. A long or missing transaction can hold row/table locks. Kernel signal on the DB side: worker threads sleeping on `futex` while the holder is idle; app side: DB socket call that blocks a long time with the DB host idle. The paper gives no lock bugs at all, so it does not support or contradict our lock blueprint.
  - *slow_db* (slow disk or slow queries) is not covered by this taxonomy. Cite Yang et al. ICSE 2018 and Shao et al. ICSME 2020 instead (refs [73], [62], p. 25) for performance anti-patterns.
- **Compare with our results:** Their categories are code-level and found from issue text. Our faults are injected and labelled by mechanism. Little overlap; useful mainly to show our DB faults are a different, runtime-level class.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "are your injected DB faults realistic?" This paper says real DB access bugs are mostly functional, which cuts both ways: it supports that we picked the performance slice on purpose, but also shows we do not cover the most common real DB bugs. Say so in threats. (No PLAN.md ids checked; to map later.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Weak, indirect link. The paper has no tracing, no logs, no metrics, no RCA tool and no LLM. Its value for us is as a taxonomy of DB bug mechanisms. It shows that the most common real DB bugs are fast-failing functional errors, best seen in logs and exception traces, not in kernel traces. The performance slice (cache misuse, missing cache, fetching too much, transaction misuse, about 21 of 423) is where kernel signals such as DB-socket round-trip counts, bytes per request, blocking time and futex waits could help. The contributors' quote that hidden ORM SQL "may cause major slowdowns" (p. 19) is a fair motivation line for runtime-level DB diagnosis.

## To verify

- Final TOSEM volume, issue, article number, pages and DOI (preprint shows placeholders, p. 1).
- Whether the published version fixed the missing Fig. 3 and the "four strong, two moderate" count.
- Which DBs our pinned Sock Shop and Train Ticket forks use (for the NoSQL scope point).

## Terms

- JDBC: the standard Java API for sending hand-written SQL to a database and reading the rows back.
- ORM (Object-Relational Mapping): a library that maps database tables to program objects and writes the SQL for you.
- Hibernate: the most popular ORM for Java.
- HQL / JPQL: object-style query languages of Hibernate/JPA that get translated to SQL; developers still write them by hand.
- Entity object: a program object that Hibernate maps to one row of a table.
- Hibernate session: the unit of work in which Hibernate tracks entity objects; saving an object from outside it can fail.
- Hibernate proxy (lazy loading): a placeholder object whose fields are fetched from the database only when first accessed.
- Database constraint: a rule the database enforces on data, such as not-null, unique, primary key or foreign key.
- Schema co-evolution: the database structure and the application code change over time together and can get out of sync.
- Spearman's rank correlation: a measure from -1 to 1 of whether two quantities rise and fall together, based on ranks.
- Cohen's kappa: a measure of agreement between two human labellers that corrects for chance; 0.83 counts as almost perfect.
- SQL anti-pattern / code smell: a SQL or schema design habit that works but tends to cause slowness or maintenance trouble.
- Mutation testing: deliberately inserting small faults into code (or SQL) to check whether tests catch them.
