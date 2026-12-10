# Understanding and Detecting Real-World Performance Bugs (Jin et al., PLDI 2012)

## Citation

- **APA:** Jin, G., Song, L., Shi, X., Scherpelz, J., & Lu, S. (2012). Understanding and detecting real-world performance bugs. In *PLDI'12* (Beijing, China, June 11–16, 2012). ACM. {pages and DOI not printed on the PDF; to verify}
- **In-text:** (Jin et al., 2012)
- **PDF:** `research-docs/papers/blueprint-references/future-blueprints/Understanding and Detecting Real-World Performance Bugs.pdf`
- **Version:** Published conference version (ACM copyright block on p. 1: "PLDI'12, June 11–16, 2012, Beijing, China", ISBN 978-1-4503-1205-9/12/06). The PDF is 11 pages; page numbers below are PDF pages 1–11, not proceedings page numbers.
- **Cite key:** jin2012performance

First author and year confirmed: Guoliang Jin, 2012 (p. 1).

```bibtex
@inproceedings{jin2012performance,
  author    = {Jin, Guoliang and Song, Linhai and Shi, Xiaoming and Scherpelz, Joel and Lu, Shan},
  title     = {Understanding and Detecting Real-World Performance Bugs},
  booktitle = {PLDI'12},
  year      = {2012},
  address   = {Beijing, China},
  publisher = {ACM},
  pages     = {},
  doi       = {}
}
```

## Why it matters for our paper (2–4 lines)

This is the classic taxonomy of code-level performance bugs. It gives us named root-cause classes (uncoordinated functions, skippable function, synchronization issues) that our `code_*` problem families inject on purpose (N+1, chatty calls, lock contended, lock across I/O, spin loop, etc.). Use it in related work and in the method section to justify why our code families are realistic. It also says profiling alone is weak for these bugs (p. 6), which is the gap our kernel-trace blueprints try to fill at runtime.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study + method (static rule checkers) |
| Data source | Bug databases, patches, forums of Apache, Chrome, GCC, Mozilla, MySQL (p. 2–3) |
| Scope (country, system, domain) | Large open-source C/C++/Java/JS software: servers, browsers, compiler, DB, libraries (p. 2, Table 1) |
| Period | Bugs reported before 2004 (27), 2004–2007 (38), after 2008 (44) (p. 3) |
| Sample size (N, unit) | 109 fixed performance bugs (p. 2); 25 efficiency rules turned into checkers (p. 7) |
| Main method | Manual study (each bug by at least two people, more than one year, p. 3); LLVM (14) and Python (11) static checkers (p. 7) |
| Evaluation (metric, baseline) | Counts of potential performance problems (PPPs), bad practices, false positives, good practices per checker (Table 4, p. 9); some unit-test speedups; no baseline tool compared |
| Main finding (one line, with number) | Most perf bugs fall into a few root-cause classes (42 uncoordinated functions, 34 skippable function, 12 synchronization of 109, p. 5); rules mined from 25 patches found 332 previously unknown PPPs in latest versions (p. 1) |

## Section-by-section notes

### Abstract
- Performance bugs = inefficient code sequences that a simple patch could fix (p. 1).
- Study of 109 randomly sampled real bugs from five suites (p. 1).
- Efficiency rules taken from 25 patches; checkers found 332 previously unknown problems in latest MySQL, Apache, Mozilla, including 219 found by applying a rule to a different application (p. 1).

### 1. Introduction
- Definition: "software defects where relatively simple source-code changes can significantly speed up software, while preserving functionality" (p. 1). Compilers cannot optimize them away.
- Example (Fig. 1, p. 1): Apache bug 45464. After an API upgrade, `apr_stat` with `APR_DEFAULT` fetches more file-system info than needed; httpd became 10+ times slower in file listing. Fix: one parameter (`APR_TYPE`).
- Mozilla fixed 5–60 user-reported perf bugs per month over 10 years (p. 1). Diagnosis is costly: months of expert effort for a few hundred ms at p99 (p. 1, citing Sites).
- Findings summary (p. 2): two thirds introduced by wrong workload or API understanding; over one quarter arise in previously correct code; almost half need inputs with special features AND large scale; almost half of patches contain reusable efficiency rules; perf bugs hide longer than functional bugs; some are "always active".
- A "non-negligible portion" in multi-threaded software relates to synchronization (p. 2).

### 2. Methodology
- 2.1 Applications (Table 1, p. 2): Apache 25 (HTTPD, Tomcat, Ant), Chromium 10, GCC 10, Mozilla 36 (Firefox, Thunderbird), MySQL 28 (server, connectors). Total 109.
- 2.2 Bug collection (p. 2–3): GCC, Mozilla, MySQL use tags (compile-time-hog, perf, S5). Apache and Chrome were keyword-searched ('slow', 'performance', 'latency', 'throughput'). Random sampling of fixed bugs "that have sufficient documentation". 41 server bugs, 68 client bugs.
- 2.3 Caveats (p. 3): no scientific computing or distributed systems. Only reported and fixed bugs. More than one year of study; each bug studied by at least two people with several rounds of re-categorization. Authors say they "do not emphasize any quantitative characteristic results" (p. 3).

### 3. Case Studies (p. 3–4)
Four bugs, each a pattern:
- Transparent Draw (Mozilla 66461, Fig. 2): `nsImage::Draw` does full work for transparent images; became common when 1x1 transparent GIFs were used as spacers. Fix: early return. Hidden two years.
- Intensive GC (Mozilla 515287, Fig. 3): GC at the end of every XMLHttpRequest; Firefox used 10x more CPU than Safari on idle Gmail. Fix: remove the call. The call was added five years earlier when XHRs were rare.
- Bookmark All (Mozilla 490742, Fig. 4): N DB transactions for N tabs; Firefox hung with 20 tabs. Fix: one aggregate transaction. Reviewers found two more similar places.
- Slow Fast-Lock (MySQL 38941, Fig. 5): `fastmutex_lock` called glibc `random()`, which holds a global lock; 40x slower than normal locks. Fix: non-synchronized RNG.
- Lessons (p. 4): perf bugs resemble functional bugs (API usage rules) but often become buggy long after writing; coverage-driven functional testing will not grow the tab count, so it misses Bookmark All; even lock-library experts missed a hidden lock in an opaque API.

### 4. Characteristics Study
- 4.1 Root causes (p. 4, Table 2 p. 5). "Performance is mostly lost at call sites and function boundaries" (p. 4).
  - Uncoordinated Functions: 42/109. Each call is efficient, the combination is not (e.g. N separate transactions).
  - Skippable Function: 34/109. A call whose result is not needed in this context.
  - Synchronization Issues: 12/109. Unneeded synchronization that increases thread competition. 4 of 15 Apache server bugs and 5 of 26 MySQL server bugs (p. 4).
  - Others: 23. Wrong data structures, hardware issues, design issues with long propagation chains (MySQL 39295: query cache wrongly invalidated for read-only queries; the invalidation is cheap but causes later misses) (p. 4). Common in GCC.
- 4.2 How introduced (p. 4–5).
  - Workload mismatch: 41 bugs. Input paradigm shifts after code is written; workloads are more diverse.
  - API misunderstanding: 31 bugs. Performance depends on a parameter value, or the API does a hidden extra task (the lock inside `random()`).
  - Others: 38. Some are side effects of functional bugs: Mozilla 196994 forgot to reset a busy flag, so the event handler is always busy and performance loss is the only visible symptom (p. 4).
  - 29 of 109 "were not born buggy" (p. 4): workload shift or code change elsewhere. Chrome 70153: GPU accelerator made software rendering code inefficient (p. 5).
- 4.3 How exposed (p. 5).
  - Always Active: 15. Start-up, shutdown, or paths every input touches. Often found by comparing with other software.
  - Special Feature: 75 (about two thirds). Special Scale: 71 (about two thirds). Both: 52 (almost half).
  - Judging whether a perf bug has manifested is itself hard (no oracle).
- 4.4 How fixed (p. 5).
  - Change Call Sequence 47; Change Condition 35; Change A Parameter 13; Others 23.
  - 42 of 109 patches have five or fewer changed lines; median patch is 8 lines. 33 of 47 call-sequence patches use only existing functions.
  - MySQL 45475 fixed by changing config `TABLE_OPEN_CACHE_MIN` from 64 to 400 (p. 5).
- 4.5 Other characteristics (p. 5–6).
  - Life time (Mozilla only): 935 days on average to be discovered, plus 140 days to fix. 36 random Mozilla functional bugs: 252 days to discover, 117 to fix (p. 5–6).
  - Location (p. 6): over three quarters inside an input-dependent loop or an input-event handler. About 40% contain a loop whose iterations scale with input. **About half involve I/Os or other time-consuming system calls.** A few run only once or twice per execution.
  - Correlation by lift (p. 6): Skippable Function with Change Condition 2.02; Workload Issues with Change A Parameter 1.84; Uncoordinated Functions with API Issues 1.76; Synchronization with Change Condition 0.26 (strongly negative).
  - Server vs client (chi-square, alpha 0.01, p. 6): only Synchronization Issues differs: 22% of server bugs vs 4.4% of client bugs.

### 5. Lessons from Our Study (p. 6)
- Perf bugs follow neither the bathtub model nor the maturing model of functional bugs; some are always active, so they are not rare events; synchronization share is higher than in a prior functional-bug study.
- Detection: rule-based, invariant-based, and delta debugging are promising.
- Annotations: warn about locks inside library functions, state complexity, give safe ranges for performance-sensitive parameters.
- Testing: needs workload-aware regression testing and large-scale input generation; performance oracles are an open problem.
- **Diagnosis:** profiling alone struggles when the bug has a long propagation chain or wastes time at function boundaries (p. 6).
- Claims findings are consistent across old (27 pre-2004) and new (44 post-2008) bugs and old and new software (p. 6).

### 6. Rule-Based Performance-Bug Detection
- 6.1 (p. 7) Hypotheses: efficiency rules exist, can be mined from small regular patches, and apply widely.
- 6.2 (p. 7) Rule = transformation + condition. 50 of 109 patches contain rules; 59 are too specific or too general. Table 3 lists condition types: call-sequence (f1 in each loop iteration, f1 always followed by f2), parameter/return (param equals constant, return unused), calling context (called by many threads at once, called many times).
- 6.3 (p. 7) Of 40 rule-bearing patches from Apache, MySQL, Mozilla, 25 are mostly statically checkable. 14 LLVM checkers (C/C++), 11 Python checkers (Java, JS, C#). LLVM checkers use intra-procedural data flow; Python checkers lack type info.
- 6.4 (p. 7–8) Run on 8-core Xeon, Linux 2.6.18. Three targets: original buggy version, latest version of same software, latest versions of different software (13 checkers; e.g. a Tomcat checker on 65 other Apache Java apps). Outcomes: PPP, bad practice, false positive, good practice. 14 PPPs from 6 checkers confirmed and fixed by developers; other reports on hold for lack of a triggering input (p. 7–8).
- 6.5 Results (p. 8, Table 4 p. 9).
  - Original versions: 17 of 25 checkers found 125 PPPs. 113 of these sit in different files or modules from the original bug. 4 later fixed (14–31 months), 20 vanished with code removal, 101 still exist 12–89 months later.
  - MySQL 14637: developers fixed 5 places, missed 50 more (p. 8).
  - Latest same software: 23 checkers, 113 PPPs (101 inherited, 12 new).
  - Different software: 8 of 13 cross-app checkers found 219 PPPs. Apache 32546 rule (small read buffer for `InputStream.read`): 2KB to 200KB buffer gave 80x throughput in WebDav; checker found 135 places in 36 applications using 1–4KB buffers (p. 8).
  - Good practices: e.g. 13 places with large or configurable buffers (64K in Hadoop).
  - Violations are not rare relative to good practices, so statistical rule-inference methods for functional bugs may not work here (p. 8).
  - False positives: "false-positive-vs-PPP rate is 1:4" on average (p. 8). Sources: no type info in Python checkers; non-function rules hard to express; some rules need runtime or workload info ("can be largely eliminated by run-time checkers").
  - Speed: Python checker does 10M LOC in under 90 s; LLVM checker 4–1270 s per application (p. 8).
  - Unit tests (p. 8–9): 4KB to 40KB buffer gave stable 3x throughput; 50MB file read went 0.87 s to 0.26 s. Struts JSP fix saved 0.1 s on a 15K file.
  - Whole-system testing was hard; no detected PPP was in the always-active category (p. 9).
- 6.6 Discussion (p. 9–10): checkers also suggest the fix; most fixes are a few lines; PPPs are not copy-paste clones, so text-matching tools miss them; compilers cannot remove them; functional rule-inference tools assume rare violations and multi-function correlations, which do not fit.

### 7. Related Work (p. 10)
HPC profiling tools; profiling-based diagnosis; distributed-systems debugging (black-box bottleneck isolation, metric correlation, log mining); performance testing tools like JMeter treat software as black box; semantic patches (Coccinelle) not used for lack of type and data-flow support. Config problems and false sharing are out of scope.

### 8. Conclusions (p. 10)
One of the first studies of real perf bugs; rule-based detection found many unknown problems; "only a starting point". Data at the authors' website.

## Tables and figures explained

- **Table 1 (p. 2):** bugs per suite. Mozilla (36) and MySQL (28) dominate; Chrome and GCC have only 10 each, so per-suite percentages for those two are very noisy.
- **Table 2 (p. 5), viewed as image:** counts per category and suite. Categories are not exclusive (root-cause counts sum to 111 > 109). In shares of 109: uncoordinated 39%, skippable 31%, synchronization 11%, others 21%. Workload 38%, API 28%. Special feature 69%, special scale 65%, both 48%, always active 14%. Call sequence 43%, condition 32%, parameter 12%. Meaning: one performance test that hits a code path once (typical functional testing) misses about two thirds of bugs, because scale is needed. Synchronization is small overall but concentrated in servers (Apache 5/25, MySQL 5/28; GCC 0).
- **Figures 1–5 (p. 1, 3), viewed as images:** the four case-study bugs plus the Apache `apr_stat` bug, each with the patch diff. They show patches of 1–3 lines.
- **Table 3 (p. 7):** kinds of rule conditions. Note several are dynamic (called by many threads, called many times), which static checkers cannot fully check.
- **Table 4 (p. 9), viewed as image:** per-checker results. Totals: original version 125 PPP / 29 bad practice / 41 FP / 252 good; latest same 113 / 27 / 30 / 191; latest different 219 / 49 / 46 / 94. Overall 457 PPPs vs 117 FPs, about 1:3.9, matching the "1:4" claim. Important skew: one checker (MySQL 14637) gives 145 PPPs across the three columns and one (Apache 32546) gives 135 of the 219 cross-app PPPs (62%). So headline counts mostly come from two rules. MySQL 14637 also has the most FPs (11, 11, 31).
- **Figure 6 (p. 9), viewed as image:** two found PPPs. MySQL: computing full string length with a loop before `ismbchar`, which only reads `mbmaxlen` bytes. Struts: `indexOf` re-scans from the start inside a loop (quadratic); fixed by Struts developers after the report.

## Key findings to cite (with page numbers)

- 109 bugs from Apache, Chrome, GCC, Mozilla, MySQL (p. 2).
- Root causes: 42 uncoordinated functions, 34 skippable function, 12 synchronization, 23 others (p. 5, Table 2).
- 29 of 109 bugs "were not born buggy" (p. 4).
- 75 need special-feature inputs, 71 need large-scale inputs, 52 need both, 15 always active (p. 5).
- Median patch 8 lines; 42 of 109 patches are five lines or fewer (p. 5).
- Mozilla perf bugs: 935 days to discover vs 252 days for functional bugs (p. 5).
- Over three quarters in input-dependent loops or event handlers; about half involve I/O or costly system calls (p. 6).
- Synchronization issues: 22% of server bugs vs 4.4% of client bugs, the only significant server/client difference (p. 6).
- Profiling alone struggles to locate root causes with long propagation chains or at function boundaries (p. 6).
- 332 previously unknown PPPs in latest versions, 219 cross-application; 14 confirmed and fixed (p. 1, p. 8).
- False positive to PPP ratio about 1:4 (p. 8).

## Quotable sentences

> "performance is mostly lost at call sites and function boundaries" (p. 4)

> "29 out of 109 bugs were not born buggy." (p. 4)

> "It is difficult to use profiling alone to locate the root cause of a performance bug that has a long propagation chain or wastes computation time at function boundaries, which is very common" (p. 6)

> "Judging whether performance bugs have manifested is a unique challenge in performance testing." (p. 5)

> "about half performance bugs involve I/Os or other time-consuming system calls." (p. 6)

## Methodology weaknesses and things glossed over

- Selection bias: only reported and fixed bugs with "sufficient documentation" (p. 3). Hard, undiagnosed bugs, which are the ones an RCA tool matters most for, are likely under-sampled.
- Keyword search for Apache and Chrome vs tags for others: different inclusion rules per suite (p. 3).
- Categories are not exclusive and no inter-rater agreement number (e.g. kappa) is reported, only "at least two people" (p. 3).
- Small per-suite counts (10 for Chrome and GCC) make per-suite numbers weak; chi-square on 41 vs 68 bugs with 12 sync bugs total has small cells (p. 6). Test statistic and p-value not given.
- Life-time comparison is Mozilla only, 36 vs 36 bugs, averages only (no median or spread), and "bug life starts when buggy code was first written" counts not-born-buggy time as hidden time (p. 5).
- "Significant" slowdown of PPPs is shown only with a few unit tests; most of the 332 PPPs have no measured runtime impact, and none were always active (p. 8–9). Real end-to-end impact is unknown.
- Headline PPP counts are dominated by two checkers (Table 4, p. 9), so "332" overstates breadth.
- False-positive rate is judged by the authors, not by developers; only 14 PPPs were confirmed by developers (p. 7).
- No distributed systems or microservices (p. 3). Cross-service bugs (N+1 over RPC, chatty calls) are not studied, though the same root-cause classes plausibly apply.
- Detection is static only. The paper says runtime info is needed for some rules (p. 8) but does not try it.

## Open questions the paper leaves

- Can runtime signals (not static code) detect each root-cause class? Our kernel-trace blueprints for `code_*` families test this directly on injected bugs.
- How to build a performance oracle, i.e. decide a bug manifested (p. 5)? Our baseline-vs-fault runs and blueprint verdict lines are one answer for injected faults.
- Do these classes hold for microservices, where "function boundaries" become network boundaries? Our Sock Shop / Train Ticket code families partly answer this.
- How to rank PPPs by severity using execution frequency (p. 9)? Kernel traces give call frequency at syscall level.
- Can rules be generated automatically from patches (p. 2, p. 9)? Related to whether an LLM can write blueprints; we do not answer this.

## How we can use it

- **Related-work sentence (draft):** Jin et al. (2012) studied 109 real performance bugs and found that most come from a few root-cause classes: uncoordinated function calls, skippable work, and unneeded synchronization. Our `code_*` families inject these classes into microservices and ask whether kernel traces alone can identify them at runtime, where the authors note that profiling alone often fails.
- **Method to borrow:**
  - Their three root-cause classes as a grouping for our `code_*` blueprints (mapping below).
  - Their "rule = transformation + condition" form is close to our blueprint "decision rule"; we can cite it as prior art for writing expert knowledge as checkable rules.
  - The feature + scale exposure finding justifies that our fault injection uses load generators at scale, not single requests.
- **Mapping to our `code_*` families and runtime/kernel signals** (our interpretation, not in the paper):
  - Uncoordinated Functions (N calls instead of one batch): `code_n_plus_one`, `code_chatty_calls`, `code_serial_awaits`, `code_conn_churn`. Signal: many small `sendto/recvfrom` or `connect/close` per request, high syscall count per request, many short network round trips in a row from one thread.
  - Skippable Function (unneeded work): `code_large_payload`, `code_regex_backtrack`, `code_spin_loop`, `code_unbounded_cache`. Signal: long on-CPU runs (`sched_switch` gaps) with few syscalls; large `write` byte counts; memory growth via `mm_page_alloc`/`brk`/`mmap`.
  - Synchronization Issues (like Slow Fast-Lock): `code_lock_contended`, `code_lock_across_io`, `code_ctxswitch_storm`. Signal: `futex` wait/wake pairs, many voluntary context switches, threads blocked while another holds the lock across an I/O syscall.
  - Not-born-buggy / leaks / functional-bug side effects (busy-flag case): `code_fd_leak`, `code_thread_leak`, `code_zombie_procs`, `code_unbounded_queue`, `code_event_loop_block`, `code_blocking_wait`. Signal: growing fd numbers from `openat`/`socket` without `close`; `clone` without exit; missing `wait4`; one event-loop thread blocked in a long syscall.
  - "About half involve I/O or costly system calls" (p. 6) supports that kernel traces see a large part of these bugs; the other half (pure CPU work) needs scheduler events or sampling.
- **Compare with our results:** if our tools-only sweep does worse on CPU-only code families (regex, spin) than on syscall-heavy ones (N+1, fd leak), that is consistent with p. 6. Worth checking.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may say our injected code bugs are artificial. Jin et al. show the real root-cause classes and that fixes are small (median 8 lines, p. 5), so small injected code changes are realistic. Counter-threat: real bugs need special inputs and scale and hide for years (p. 2, p. 5); our injected bugs are always triggered by our load, so they are easier than real ones. We should say this. (PLAN.md ids: to verify.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link for the `code_*` blueprints: the paper's root-cause classes are the mechanisms those blueprints diagnose.
- p. 6 says profiling alone fails for bugs at function boundaries and with long propagation chains. Kernel traces record function-boundary effects that cross into the OS (syscalls, futex waits, context switches), so this motivates trace-based RCA.
- p. 8 says some rules need runtime or workload info, and that runtime checkers could remove false positives. Our blueprints are runtime checkers on traces.
- The paper encodes expert knowledge as efficiency rules mined by hand from patches and turned into static checkers. Ours encodes it as blueprints with runtime trace tools and an LLM agent. Their rules point to a code line; ours point to a mechanism and a service, not a line of code.
- No logs, metrics, or distributed traces are used; no agent or LLM.

## To verify

- Proceedings page numbers and DOI (not printed on the PDF). Likely ACM DL; check before citing.
- Exact booktitle string (e.g. "Proceedings of the 33rd ACM SIGPLAN Conference on Programming Language Design and Implementation") is not printed; do not use it without checking.
- PLAN.md reviewer ids for the "artificial injected bugs" threat.

## Terms

- Performance bug: a defect where a small code change makes software much faster without changing what it does.
- Uncoordinated functions: each call is efficient alone, but the way they are combined (for example N calls instead of one batch) wastes time.
- Skippable function: a call that does work whose result is not needed in that context.
- Synchronization issue: locking or other thread coordination that is not needed and makes threads wait for each other.
- Workload mismatch: the code was written for inputs that no longer match how the software is really used.
- Always-active bug: a performance bug triggered by almost every input, for example in start-up code.
- Efficiency rule: a pair of a condition and a code transformation that makes code faster while keeping its behaviour.
- PPP (potential performance problem): a code place that breaks an efficiency rule and runs slower than the suggested alternative.
- Lift: a ratio P(A and B) / (P(A) P(B)); above 1 means two categories tend to appear together, below 1 means they avoid each other.
- Static checker: a tool that scans source code or compiled bitcode for a pattern without running the program.
- LLVM: a compiler framework whose intermediate code (bitcode) can be analysed by custom tools.
- Performance oracle: a rule that decides whether a run shows a performance bug or is just normal.
