# Detecting ORM performance anti-patterns (excessive data, one-by-one / N+1)

## Citation

- **APA:** Chen, T.-H., Shang, W., Jiang, Z. M., Hassan, A. E., Nasser, M., & Flora, P. (2014). Detecting performance anti-patterns for applications developed using object-relational mapping. In *Proceedings of the 36th International Conference on Software Engineering (ICSE '14)*. ACM. (pages and DOI: to verify)
- **In-text:** (Chen et al., 2014)
- **PDF:** `research-docs/papers/blueprint-references/future-blueprints/Detecting Performance Anti-patterns for Applications Developed using Object-Relational Mapping.pdf`
- **Version:** Published conference version (ICSE '14, May 31 - June 7, 2014, Hyderabad, India; ACM 978-1-4503-2756-5/14/05, p. 1). The PDF has no printed proceedings page numbers. All page numbers below are PDF pages 1-12.
- **Cite key:** chen2014orm

```bibtex
@inproceedings{chen2014orm,
  author    = {Chen, Tse-Hsun and Shang, Weiyi and Jiang, Zhen Ming and Hassan, Ahmed E. and Nasser, Mohamed and Flora, Parminder},
  title     = {Detecting Performance Anti-patterns for Applications Developed using Object-Relational Mapping},
  booktitle = {Proceedings of the 36th International Conference on Software Engineering (ICSE '14)},
  publisher = {ACM},
  year      = {2014},
  pages     = {},
  doi       = {}
}
```

First author and year confirmed from p. 1: Tse-Hsun Chen, ICSE '14. "36th" is not printed in the PDF (to verify).

## Why it matters for our paper (2-4 lines)

This is the standard reference for the mechanism behind our `code_n_plus_one` family ("one extra query per returned row") and a useful contrast for `slow_query` ("an index dropped so one statement type is slow"). It names and defines "one-by-one processing" (the N+1 pattern) and "excessive data", and shows the cost grows with data size. Use it in the blueprint "mechanism" section and in related work (static detection from source code vs. our runtime kernel-trace diagnosis).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + empirical case study (tool) |
| Data source | Java source code (JPA/Hibernate annotations), test suites, SQL logs via log4jdbc, response times |
| Scope (country, system, domain) | Java web apps using JPA: Pet Clinic (3.3K LOC), Broadleaf Commerce 3.0 (206K LOC), closed BlackBerry enterprise system "EA" (>300K LOC) (p. 6, Table 1) |
| Period | Not stated (systems and tools as of 2013) |
| Sample size (N, unit) | 3 systems; 11 test suites for excessive data, 10 for one-by-one; each test repeated >30 times (p. 5, p. 6) |
| Main method | Static analysis: global call graph + data-flow graph + taint analysis + rules; then dynamic before/after timing with t-test and Cohen's d to rank |
| Evaluation (metric, baseline) | Response time before vs. after fix; p < 0.05; Cohen's d. No baseline detector compared. No precision/recall of the detector |
| Main finding (one line, with number) | Fixing detected anti-patterns cut response time by up to 98% (avg 35%); significant in 5/11 (excessive data) and 5/10 (one-by-one) test suites (p. 7) |

## Section-by-section notes

### Abstract (p. 1)
- ORM lets developers ignore database details. This leads to slow code that can cause "transactions with timeouts or hangs" at scale (p. 1).
- They propose a framework that flags ORM anti-patterns in source code and ranks them by a measured performance gain. Evaluated on two open-source and one industrial system. Up to 98% response-time improvement (p. 1).

### 1. Introduction (p. 1-2)
- ORM maps DB rows to objects (e.g., `user.setName("Peter")` runs an UPDATE). JPA is the Java standard; Hibernate and OpenJPA implement it (p. 1).
- Core problem: developers do not see which lines hit the database. "code that is efficient in memory (e.g., loops) may cause database performance problems when using ORM" (p. 1).
- Unit tests run at small scale, so these problems show up only at larger scale (p. 1).
- Contributions: first systematic framework for ORM anti-patterns; ranking by expected gain (claimed novel vs. [8-12]); case studies; being integrated into the EA development process (p. 1-2).

### 2. Motivating examples (p. 2-3)
- Example: Company has many Departments (`@OneToMany`). Fetch type EAGER = load departments whenever a company is loaded. LAZY = load them only when used (p. 2).
- Two anti-patterns studied (p. 2):
  - **Excessive data**: retrieves data that is never used (EAGER with unused relation).
  - **One-by-one processing**: "repeatedly performs similar database operations in loops". It is a special case of Smith and Williams' "Empty Semi Trucks" anti-pattern (p. 3). This is what we call N+1.
- 2.1 Excessive data: each company select becomes `select company left outer join department` (Figure 1). With 300 companies x 10 departments: 1.68 s before, 0.48 s after switching to LAZY, a 71% improvement (p. 3).
- 2.2 One-by-one: loop over companies, then loop over each company's departments. This issues one `select department where companyID = k` per company. Fix: `@BatchSize(size=50)` so ORM uses `where companyID in (1, 2, ...)`. 1.68 s before, 1.39 s after, 17% improvement (p. 3).
- Note: both examples report the same 1.68 s "before" time though they are different programs (p. 3). Not explained.

### 3. Our framework (p. 3-5)
Three phases (Figure 2, p. 3): data extraction, anti-pattern detection, performance assessment.

**3.1 Data extraction (p. 3-4).**
- Per file: local call graphs, data flows, ORM annotations. Getters/setters on mapped fields are marked "database-accessing functions" (p. 3).
- Global call graph built across files, resolving polymorphism to subclasses/implementations (p. 3).
- Static "taint analysis" by reachability: if A calls B calls C and C touches the DB, the whole path A->B->C is DB-accessing (p. 3-4).

**3.2 Detection rules (p. 4).**
- Excessive data: points-to analysis finds variables that hold entity objects. If an object never uses any of its eagerly fetched data during its lifetime, report it (p. 4).
- One-by-one: find functions called inside loops (any loop kind, nested too). If the function, or any child in its call graph, may access the DB, report the call path (p. 4).
- Suppression: not reported if the data is already eagerly loaded, or the fetch plan is Batch, SubSelect or Join (p. 4).

**3.3 Performance assessment (p. 4-5).**
- Motivation: hundreds of instances; some are not worth fixing, e.g., a loop over a table with one row (p. 4).
- Part 1: run existing performance tests (or integration tests if none). A profiler records which anti-pattern instances the tests cover (p. 4).
- Part 2, excessive data: they really fix the code (EAGER -> LAZY) and time before/after (p. 4).
- Part 2, one-by-one: fixing is hard, so they estimate. They log the generated SQL with log4jdbc, find repeated statements, and replay them in JDBC batches vs. one by one (method from Jovic et al. [23]) (p. 5).
- **Important limit:** "since JDBC does not support batch operations for select, we exclude select in our assessment" (p. 5). So the measured one-by-one gain covers only inserts/updates/deletes, not the classic N+1 SELECT from their own Section 2.2.
- Part 3, statistics: >30 repeats (following Georges et al.), Student's t-test at p < 0.05, mean with 95% CI, and Cohen's d with thresholds trivial <= 0.2, small <= 0.5, medium <= 0.8, large > 0.8 (p. 5). Output is an HTML report ranked by effect size (p. 5).

### 4. Case study (p. 5-8)
Systems: all JPA, MVC (p. 5). Open-source systems chosen so others can replicate; EA cannot be shared (p. 5).

**RQ1: performance impact (p. 5-7).**
- Approach: they manually enlarge the data and write a data loader, because problems show at large data. They fix all anti-patterns in a test suite at once and measure before/after (p. 6).
- Detection counts (Table 1, p. 6): Pet Clinic 0 one-by-one, 10 excessive data. Broadleaf 228 one-by-one (but the text says 308, p. 6), 483 excessive data. EA ">10" of each (NDA).
- One Pet Clinic instance matches a problem developers discussed online [15] (p. 6). Top 10 Broadleaf instances emailed to developers; no reply yet (p. 6). This is the only external validation.
- Excessive data (Table 2a): significant in 5 of 11 suites, d = 0.68 to 42.41 (p. 6). Pet Clinic browsing: 130.09 s -> 2.04 s (-98%). Broadleaf significant: Shopping Cart -12%, Checkout -16%, Order -16%. EA: -5%, d = 0.68.
- Why so different? Pet Clinic's EAGER relation is one-to-many (every visit of every pet), "many selects are executed" (p. 7). Broadleaf's are mostly one-to-one or many-to-one, which are cheap (p. 7).
- One-by-one (Table 2b): Broadleaf significant in 4 of 9 suites, d = 0.59 to 4.54, reductions 20-32% (p. 7). EA: 69% reduction, d = 55.3 (p. 7).
- Non-significant suites all had short response times (about 1-3 s). The authors conclude "not all anti-patterns are worth fixing" (p. 7).
- Summary box: "up to 98% (and on average by 35%)" (p. 7).

**RQ2: different input sizes (p. 7-8).**
- Data size halved at each step: large -> medium (50%) -> small (25%) (p. 7).
- Effect size mostly grows with data size (Table 3). Pet Clinic excessive data: 16.91 -> 27.94 -> 42.41. Broadleaf one-by-one Order: not significant -> 1.46 -> 4.54. EA one-by-one: 16.2 -> 21.8 -> 55.3 (p. 7).
- Reason given for one-by-one: "the data sizes directly affect the number of iterations in loops" (p. 8).
- Exception: EA excessive data is 0.76 at medium but 0.68 at large, because many-to-one objects are fetched once and cached (p. 7).
- Ranking of suites is nearly the same at medium and large (only Shopping Cart and Order swap) (p. 8). Claim: medium data is enough to find the severe problems (p. 8).

### 5. Discussion (p. 8-9)
- Accuracy of the one-by-one estimate: on a toy program with 100,000 departments, original 24.67 +/- 0.84 s, real code fix 5.36 +/- 0.06 s, estimate 10.42 +/- 0.09 s. That is 78.3% real vs. 57.8% estimated improvement (p. 8). The authors call it "an over-estimate". In fact it over-estimates the after-fix time, so it under-estimates the gain.
- Distribution (Table 4, Figure 3, Table 5): anti-patterns cluster in a few packages. Skewness 0.9 (Pet Clinic) to 10.4 (EA excessive data) (p. 8). More than 60% of Broadleaf packages have almost zero instances; only about 15-35% have any (p. 8). Top Broadleaf packages: `core.order.domain` (34 + 28), `core.order.service` (20 + 41), `core.offer.service.processor` (10 + 41) (p. 9).
- Extension: rule-based, so it "cannot detect unseen performance anti-patterns", but new rules can be added (p. 9).
- EA developers gave positive feedback; integration ongoing (p. 9). No numbers.

### 6. Threats to validity (p. 9)
- External: only three systems, all Java/JPA (p. 9).
- Construct: static analysis gives false positives, e.g., code that is never run or runs with tiny inputs. The dynamic assessment is their answer (p. 9).
- Tests are not controlled, so only covered anti-patterns are assessed (p. 9).
- Data size changes were manual; they may not have changed the inputs that matter (p. 9).
- Estimated fixes may differ from real fixes. A fix (EAGER vs LAZY) can help one use case and hurt another (p. 9).

### 7. Related work (p. 10)
- Design-level anti-patterns: Smith and Williams (incl. Empty Semi Trucks), Nijjar and Bultan (ORM data models), Cortellessa et al. (p. 10).
- Runtime performance-bug detection: Parsons and Murphy, Chis (heap dumps), Nistor et al. Toddler (similar memory access in loops), Tamayo et al. (dynamic info flow + DB ops, incl. repeated SQL and batching), Xu et al. (bloat), Xiao et al. (workload-dependent bottlenecks), Grechanik et al. (DB deadlocks) (p. 10).
- Their claimed edge: static analysis covers code not run by a workload, plus a statistical assessment step (p. 10).

### 8. Conclusion (p. 10)
Restates the results: hundreds or thousands of instances found, ranking works, up to 98% and on average 35% faster (p. 10).

### References and acknowledgements (p. 10-12)
BlackBerry provided data (p. 10). 48 references. Read in full; nothing extra found.

## Tables and figures explained

All figures and tables were viewed as page images (pages 2, 3, 6, 7, 8, 9).

- **Figure 1 (p. 2):** the Company/Department example. Shows the exact SQL before and after each fix. Excessive data before: `select company left outer join department where companyID=1`, one per company. One-by-one before: `select department as d where d.companyID = 1`, then `= 2`, and so on. After batch fix: `where d.companyID in (1, 2, ...)`. This is the clearest picture of the N+1 mechanism: query count grows with the number of parent rows.
- **Figure 2 (p. 3):** pipeline. Source code -> annotated global call/data-flow graph -> anti-patterns -> ranked anti-patterns.
- **Table 1 (p. 6):** system size and detected counts. Meaning: a static detector produces hundreds of candidates on a real app (Broadleaf 711 total by the table). This is the triage problem they then solve by measurement. Note the 228 vs. 308 mismatch.
- **Table 2a/2b (p. 6):** mean response time (s) +/- (probably CI; unit of the +/- not stated in the caption) before and after, p-value, Cohen's d.
  - The large wins are in long tests (13-130 s). Short tests (1-3 s) show nothing. So the gain is roughly proportional to how much DB work the test does.
  - Cohen's d values like 42.41 and 55.3 are extreme. They come from very small variance in repeated runs, not only from big gaps. d tells "clearly separable", not "how much faster". The % column is the practical number.
  - Broadleaf "Customer Phone" one-by-one: 1.00 -> 1.09 s is printed as "(-0.09%)". It is really about +9% (slower). A labelling error.
  - Several suites got slower after "fix" (Payment Info +1% and +8%), all not significant.
- **Table 3 (p. 7):** Cohen's d at small/medium/large data. Effect grows with size for one-to-many and loop cases. Meaning for us: N+1 cost is a function of row count, so a fault injection must use enough rows or it will be invisible. Text says EA excessive data is significant at small, but the table shows "-" (not significant) at small (p. 7). Text also gives Broadleaf range "0.52-42.41" but 42.41 is Pet Clinic.
- **Table 4 (p. 8):** skewness of instance counts per package. All above 0.5; Pet Clinic 0.9 is "moderate" by the authors' own rule, yet the text calls all of them "highly skewed".
- **Figure 3 (p. 9):** CDF of normalized per-package counts. Broadleaf curve jumps to about 0.65-0.85 at x near 0, so most packages have almost none. Pet Clinic is a step function (only a few packages).
- **Table 5 (p. 9):** top packages. Order handling and offer processing hold the most one-by-one instances. Business-logic loops over order lines are where N+1 lives.

## Key findings to cite (with page numbers)

- Fixing excessive data in the toy example: 1.68 s -> 0.48 s (71%); fixing one-by-one: 1.68 s -> 1.39 s (17%) (p. 3).
- Pet Clinic excessive data: 130.09 s -> 2.04 s (-98%), d = 42.41 (p. 6).
- Anti-patterns had a significant impact in 5/11 (excessive data) and 5/10 (one-by-one) test suites; up to 98%, on average 35% faster (p. 7).
- EA (industrial) one-by-one: 69% reduction, d = 55.3 (p. 7).
- Effect size grows with data size, e.g., EA one-by-one 16.2 -> 21.8 -> 55.3 (p. 7).
- Short (about 1-3 s) tests showed no significant gain (p. 7).
- Estimate vs. real fix: 57.8% vs. 78.3% improvement (p. 8).
- Broadleaf: 483 excessive data instances found; one-by-one 228 in Table 1 vs. 308 in text (p. 6).

## Quotable sentences

> "code that is efficient in memory (e.g., loops) may cause database performance problems when using ORM due to data retrieval overheads." (p. 1)

> "One-by-One Processing, which repeatedly performs similar database operations in loops" (p. 2)

> "The one-by-one processing anti-patterns in ORM generate repetitive SQL statements with minor differences." (p. 5)

> "since JDBC does not support batch operations for select, we exclude select in our assessment." (p. 5)

> "the data sizes directly affect the number of iterations in loops." (p. 8)

> "Similar as any other pattern detection work, our framework cannot detect unseen performance anti-patterns." (p. 9)

## Methodology weaknesses and things glossed over

- **No precision or recall for the detector.** They never check how many of the 711 Broadleaf flags are real problems. Only one Pet Clinic instance is matched to a known issue; Broadleaf developers had not replied (p. 6). The detection claim rests on very little.
- **SELECT excluded from the one-by-one assessment** (p. 5). The textbook N+1 is a repeated SELECT. So the Broadleaf one-by-one numbers measure batched writes, not the read-side N+1 shown in Section 2.2.
- **One-by-one gains are estimates, not fixes.** Replaying SQL in JDBC batches skips ORM overhead, network and app work. Their own check shows the estimate is off by 20 points (57.8% vs. 78.3%) on one toy program (p. 8). One data point is not a validation.
- **Per-suite, not per-instance, ranking.** All anti-patterns in a suite are fixed together (p. 6), so the ranking is over test suites, not over the individual instances they promise to prioritize.
- **Numbers do not add up in places.** 228 vs. 308 (p. 6); "-0.09%" for a 9% slowdown (p. 6); "on average 35%" cannot be reproduced from Table 2 (my mean of the 10 significant rows is about 32%; how they averaged is not stated) (p. 7); EA small-size significance text vs. table (p. 7); Table 3 6.44/2.08 vs. Table 2 6.45/2.07.
- **Multiple t-tests, no correction**, and t-tests assume normal data via the CLT at n > 30 (p. 5). Response times are often skewed; no non-parametric check.
- **Huge Cohen's d values** (42, 55) mainly reflect low run-to-run variance in a lab setup. Comparing d across systems is not meaningful.
- **EA results are mostly hidden** (NDA): no means, counts given as ">10" (p. 6-7).
- **Data sizes were scaled by hand** without saying how big "large" was (p. 6-7, p. 9).
- **Only single-user test runs.** No concurrency, so effects like DB connection-pool exhaustion or lock waits under N+1 load are not studied.
- **Excessive data and one-by-one overlap at runtime.** Pet Clinic's "excessive data" produced "many selects" (p. 7), which looks like N+1 on the wire. The paper separates them by code shape, not by runtime behaviour.

## Open questions the paper leaves

- What do these anti-patterns look like from outside the app (network, syscalls, DB process), without source code? Yes, our kernel traces of `code_n_plus_one` can answer this.
- How does N+1 behave under concurrent load (queueing, DB CPU, connection pool)? Partly: our Sock Shop / Train Ticket runs have a load generator.
- Can one-by-one be told apart from one slow query, from runtime data alone? Yes, this is the `code_n_plus_one` vs. `slow_query` decision in our blueprints.
- What is the detector's false-positive rate? Not with our data.
- Does the N+1 cost scale linearly with row count? Our controlled-tier runs could vary row count to show this.

## How we can use it

- **Related-work sentence (draft):** "Chen et al. (2014) detect ORM performance anti-patterns, such as one-by-one processing (the N+1 query pattern), by static analysis of Java source code and rank them by measured response-time gains. Our blueprints instead diagnose the same mechanism at run time from kernel traces, without access to source code or ORM configuration."
- **Mechanism text for the `code_n_plus_one` blueprint:** N+1 = one query for the parent list, then one query per returned row inside a loop; queries are near-identical and differ only in a parameter (p. 3, p. 5). Cost grows with the number of rows (p. 8). Fix is batching / IN-list / join fetch (p. 3).
- **Kernel events / signals a blueprint should check (my derivation from the mechanism; the paper itself uses no kernel data):**
  - *Round-trip count per request.* Count `syscall_entry_sendto`/`sendmsg`/`write` and `recvfrom`/`recvmsg`/`read` on the service's DB socket (fd to the DB port) per incoming request. N+1: many small send/recv pairs per request, count rising with result size. Normal: a small, fixed count.
  - *Small payload sizes.* Return values of send/recv on the DB socket are small and near-uniform (repeated statement with one parameter changed). Excessive data instead shows few calls with large receive sizes (big bytes per request).
  - *Ping-pong off-CPU pattern.* In `sched_switch`, the app thread blocks (prev_state S) many times per request, each a short wait, with matching `sched_wakeup` from softirq/network receive. Sum of many short waits explains the latency, not one long wait.
  - *DB-side mirror.* On the DB process (mongod / mysqld), many short on-CPU bursts and many `sched_wakeup` events per request; `net_dev_xmit` / `netif_receive_skb` packet counts high on the loopback or bridge interface.
  - *Contrast with `slow_query`:* few round trips per request, but one long gap between send and receive on the DB socket, while the DB thread is on-CPU for long (full scan after a dropped index) or doing block I/O (`block_rq_issue` / `block_rq_complete`). So the decision rule is "many short waits" (N+1) vs. "one long wait" (slow query).
  - *Excessive data side signals:* large receive bytes, more page faults (`exceptions:page_fault_user` / `mm_page_alloc`) and GC-thread CPU in the JVM caused by unused objects. Weaker and noisier; treat as secondary.
  - *Scale check:* the per-request syscall count should correlate with result-set size; flat counts argue against N+1.
- **Method to borrow:** their evaluation style. >30 repeats, report mean + CI, effect size alongside p-value (p. 5). Also their scale sweep (RQ2): show our signal grows with injected row count.
- **Compare with our results:** they report up to 98% response-time gain from fixes; we can report how much latency the injected N+1 adds and how it scales with rows.
- **Weakness or reviewer comment of ours it helps fix:** a reviewer may ask "why not use static analysis or SQL logs, which find N+1 directly?" Answer: those need source code or app-level SQL logs (this paper needs both, p. 3-5); ours works from kernel traces only, which also covers non-ORM and non-Java services. Also: a reviewer may say our N+1 injection is artificial; this paper shows the pattern is common in real code (483 + 228 instances in Broadleaf, p. 6). PLAN.md ids: to verify.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to two of our problem families: `code_n_plus_one` (F_code) and `slow_query` (E_dependency) in `dataset/catalog/problems.csv`.
- The paper encodes expert knowledge as hand-written detection rules over a call graph (p. 4, p. 9). This is like a blueprint's decision rule, but on source code. Ours encode the same expertise as a runtime procedure with trace tools and a verdict.
- Modality: source code + SQL logs + response times. No metrics, no app traces, no kernel traces.
- Their observation that small inputs hide the problem (p. 7-8) is a threat for our dataset too: if our N+1 injection returns few rows, the kernel signal will be weak.

## To verify

- Proceedings page range and DOI for ICSE '14 (not printed in the PDF).
- Whether the proceedings title is "36th International Conference on Software Engineering" (not printed).
- Broadleaf one-by-one count: 228 (Table 1) or 308 (text) (p. 6).
- How "on average by 35%" was computed (p. 7).
- What the +/- in Table 2 means (CI half-width or SD); caption does not say (p. 6).
- PLAN.md reviewer ids for the "How we can use it" section.

## Terms

- ORM (Object-Relational Mapping): a library that maps database rows to program objects so code reads and writes objects instead of writing SQL.
- JPA: the standard Java API for ORM; Hibernate and OpenJPA are implementations of it.
- Fetch type EAGER / LAZY: EAGER loads related objects right away with the parent; LAZY loads them only when the code first uses them.
- Excessive data anti-pattern: the app loads data from the database that it never uses, usually because of an EAGER setting.
- One-by-one processing (N+1 query): code that runs one similar database query per item inside a loop, instead of one batched query for all items.
- Empty Semi Trucks: a general anti-pattern where a task is done with many small requests instead of a few full ones.
- @BatchSize: a Hibernate annotation that makes the ORM fetch related rows in groups (e.g., 50 at a time) using one query.
- Taint analysis: tracking which variables or functions are "touched" by a source of interest (here, database access) through the program.
- Points-to analysis: static analysis that finds which objects a variable may refer to.
- Call graph: a graph of which functions call which other functions.
- log4jdbc: a JDBC wrapper library that logs every SQL statement and its parameters.
- JDBC batch: sending many write statements to the database in one round trip.
- Cohen's d: effect size equal to the difference of two means divided by the pooled standard deviation; above 0.8 counts as large.
- Skewness: a number that says how lopsided a distribution is; above 1 means a long tail on one side.
- CDF (cumulative distribution function): a curve that shows, for each value x, the share of items that are at most x.
