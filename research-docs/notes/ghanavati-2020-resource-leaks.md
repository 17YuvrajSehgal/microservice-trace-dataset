# Memory and resource leak defects and their repairs in Java projects (P-006)

## Citation

- **APA:** Ghanavati, M., Costa, D., Seboek, J., Lo, D., & Andrzejak, A. (2019). Memory and resource leak defects and their repairs in Java projects. *arXiv preprint* arXiv:1810.00101v2 [cs.SE].
- **In-text:** (Ghanavati et al., 2019)
- **PDF:** `research-docs/papers/blueprint-references/12 fd-exhaustion/Memory and Resource Leak Defects and their repairs in Java Projects.pdf`
- **Version:** Preprint. arXiv:1810.00101v2, dated 27 Jun 2019 (p. 1). The PDF uses a journal template ("Noname manuscript No. (will be inserted by the editor)", p. 1), so it was prepared for a journal, but the PDF does not say which. The file name of these notes says 2020; the PDF itself says 2019. Page numbers may differ from any published version. A 2-page early version appeared at ICSE 2018 Companion, pp. 410-411 (p. 4, p. 40).
- **Cite key:** ghanavati2019leaks <!-- keep stable; change year only after the published version is confirmed -->

```bibtex
@misc{ghanavati2019leaks,
  author  = {Ghanavati, Mohammadreza and Costa, Diego and Seboek, Janos and Lo, David and Andrzejak, Artur},
  title   = {Memory and Resource Leak Defects and their Repairs in Java Projects},
  year    = {2019},
  eprint  = {1810.00101},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {arXiv:1810.00101v2}
}
```

## Why it matters for our paper (2-4 lines)

This is the main empirical source on how resource leaks (file handles, connections, threads) happen in real Java systems. We use it as the mechanism reference for the **fd-exhaustion** and **connection-pool-exhaustion** blueprints: what leaks, why (unclosed on normal path, or on exception path), and how people found them (mostly by reading code, or at runtime with `lsof`, heap dumps, OOM). It is for the method section (blueprint "mechanism" and "root cause" fields) and related work. It does not use traces of any kind, so it also shows a gap: runtime leak diagnosis in practice was manual.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study (mining issue trackers, manual coding) |
| Data source | JIRA (Apache) and GitHub issue reports, their discussions and fix patches |
| Scope (country, system, domain) | 15 large open-source Java projects: AMQ, Cassandra, CXF, Derby, Hadoop, HBase, Hive, HttpComponents, Lucene, Solr, Realm Java, Spring Boot, Logstash, RxJava, Selenium (p. 8) |
| Period | Apache issues up to June 2016; GitHub issues up to January 2019 (p. 9) |
| Sample size (N, unit) | 491 fixed leak bugs (from 1255 keyword hits) (p. 9-10) |
| Main method | Keyword "leak" search, filter to Bug + Fixed, manual removal of false positives, open coding into taxonomies; Cohen's kappa on 80 issues (p. 9-11) |
| Evaluation (metric, baseline) | Frequencies and cross-tabs; kappa 0.57-0.86 (p. 11); Infer static analyzer on 30 resource-leak issues (p. 31-32); time-to-resolve vs non-leak bugs (p. 29) |
| Main finding (one line, with number) | 76% of leaks happen on normal (error-free) paths; non-closed resource is the top root cause (149 issues, 30.35%) and bad exception handling is second (98, 19.96%) (p. 21) |

## Section-by-section notes

### Abstract
- 491 issues from 15 Java projects. Taxonomies for leak type, defect (root cause) and repair action (p. 1).
- Manual code inspection and manual runtime detection are the main ways leaks are found (p. 1).
- Most leaks happen on error-free paths. Leaks are fixed faster than non-leak bugs. 13 recurring code changes in fixes (p. 1).

### 1. Introduction
- Defines a leak as an unreleased resource or memory object no longer used by the application (p. 2).
- Memory in Java is freed by the garbage collector (GC) only if unreachable. Finite resources (file handles, threads, DB connections) need explicit release in code (p. 2).
- Leaks are non-functional bugs. They escape testing and often first show up in production (p. 2).
- Key point for us: "The root cause of a memory leak can differ from the allocation which exhausts the memory" (p. 2, citing Jump and McKinley 2007). The place where the limit is hit is not the place of the bug.
- Some leaks need an abnormal event to trigger: an exception or a race condition (p. 2).
- Microsoft engineers rank leak detection and localization among the top ten developer challenges (p. 2, citing Lo et al. 2015).
- Prior tools: static analysis (false positives, scaling problems) and dynamic analysis (p. 2). try-with-resources (Java 7), FindBugs, Infer only cover resource leaks, not memory leaks (p. 2-3).
- Six RQs: leak type distribution, detection, localization, root causes, repair patches, repair complexity (p. 4).
- Dataset is public: https://github.com/heiqs/leak_study (p. 4).

### 2. Background
- 2.1: Memory leak in Java = the process keeps unneeded references to unused objects (p. 5). Resource leak = the programmer forgets to call close on a handle object (or forgets to stop a thread). It "gradually depletes system resources which degrades performance and can lead to a failure" (p. 5).
- 2.2: Issue trackers (JIRA, GitHub). Fig. 1 shows DERBY-1142: a metadata call loop leaks memory; OutOfMemoryError after about 80000 calls (p. 6).

### 3. Empirical Study Design
- 3.1: 15 projects, 74 to over 1200 kLOC, chosen as mature and with good bug trackers (p. 6-7, Table 1 p. 8).
- 3.2: RQ list with motivations (p. 7-8).
- 3.3 Data extraction: four filters (p. 9-10):
  - Keyword "leak" in title or description: 1255 issues. Other keywords (unreleased, OOM, closed) gave too many false positives and were dropped (p. 9).
  - Type = Bug: 838 (p. 9).
  - Resolution = Fixed (Apache) or Closed (GitHub): 591 (p. 9).
  - Manual removal of non-leak hits ("information leak") and invalid reports: 491 (p. 10).
- Table 2 (p. 10): 238 memory leak issues and 253 resource leak issues. Hadoop alone has 119 issues (24% of the data); Selenium has 1.
- 3.4 Tagging: first author coded a sample to propose categories; the second and third authors joined; iterative open coding with majority vote for new types (p. 10-11). Two coders labelled a sample of 80 of 491 issues (95% confidence, 10% interval) (p. 11). Kappa: leak type 0.86, detection type 0.83, detection method 0.70, defect type 0.69, repair type 0.57 (Table 3, p. 11). Repair type is lowest because its categories are not mutually exclusive (p. 11).
- 3.5: When an issue fits several categories, they pick the "underlying cause". Example HADOOP-6833: a missing `calls.remove(id)` on an error path is labelled bad exception handling, not collection mismanagement (p. 11-12).

### 4. Empirical Study Results

#### 4.1 RQ1: leak types
- Four leak types: Memory, File handle (file descriptors, I/O streams), Connection (non-closed network or database connections), Thread (unused thread kept alive, which also leaks its internal resources) (p. 12).
- Resource leaks 253, memory leaks 238 of 491 (summary box, p. 13). Note: Finding 1 in the text says 233 resource vs 219 memory and "six out of the ten projects" (p. 12). These numbers do not match Table 2 and the study has 15 projects. Probably left over from the earlier short paper.
- Each project has its own leak mix: Lucene 55.9% file handle, Hadoop 42.9% file handle; CXF 78.4% memory; HBase 37.5% connection, HttpComponents 30%, Hive 27.3%; Spring Boot 10 of 12 thread leaks (p. 13).

#### 4.2 RQ2: detection
- Two detection types: source code-based (manual inspection or static analyzer, no runtime evidence) and runtime (performance degradation in production, OOM error, failed test, warning message) (p. 14).
- Runtime reports often carry heap profiles, memory dumps, logs or stack traces (p. 14).
- Memory leaks: 170 of 238 runtime (71.4%). Resource leaks: 139 of 253 runtime (54.9%), 114 source-code based (45.1%) (Fig. 4, p. 15).
- Table 4 (p. 16): static analyzer found 0 memory leaks and 1 resource leak. Failed test: 17 memory, 40 resource. OOM: 43 memory, 12 resource. Warning message: 8 memory, 11 resource. "Runtime (other)": 102 memory, 76 resource.
- 309 of 491 issues (about 63%) found at runtime. Users verify with jmap, Eclipse MAT, YourKit, or OS commands like `lsof` (p. 16). This is the closest the paper gets to OS-level evidence.
- Some projects build their own leak warnings, e.g. Netty's "LEAK: ByteBuf.release() was not called before it's garbage-collected" (p. 16).
- OOM is about three times more frequent for memory leaks than resource leaks (p. 17).
- 57 issues (11.6%) found by a failing test (p. 17). Lucene example: "MockDirectoryWrapper: cannot close: there are still open files" (p. 15). This is a test that counts open files at teardown.
- Only one issue (CASSANDRA-7709) found by a static analyzer (p. 17).

#### 4.3 RQ3: localization
- 57% of issues changed only one source file; about 81% changed three or fewer (p. 18). Summary box says 54% and 12% changed more than three (p. 19). The two numbers likely use different denominators (see weaknesses).
- 15 issues added or deleted a Java file; 17 issues changed no Java file (8 C, 3 XML dependency swaps, 6 Scala/Ruby) (p. 18-19). 15 issues changed only test files; 29 issues closed with no patch (already fixed or the leak was in a third-party library) (p. 19).

#### 4.4 RQ4: root causes
- Table 5 (p. 21), 12 root causes: nonClosedRes 149 (30.35%), exception 98 (19.96%), collection 93 (18.94%), unreleasedRef 59 (12.02%), concurrency 18 (3.67%), callSchedule 16 (3.26%), cache 14 (2.85%), wrongAPI 10, threadLocal 10, classloader 10 (2.04% each), jni 8 (1.63%), leakyLib 7 (1.43%).
- About 76% of defects show up on the normal path (p. 21). This goes against the usual idea that normal paths are well tested (p. 21-22).
- Bad exception handling is second. The text says "20% of the issues (93 issues)" (p. 22) but Table 5 and Fig. 6 say 98. It rises to about 32% for resource leaks, and is about 5 times more common for resource leaks than memory leaks (p. 22). Fig. 6 confirms: 82 of 253 resource leaks (32.4%) vs 16 memory leaks.
- Collection mismanagement causes 39% of memory leaks (p. 22). Non-closed resource causes 58% of resource leaks (p. 22).
- Concurrency example: Lucene file handle leak when files are opened and deleted concurrently (p. 20).

#### 4.5 RQ5: repair patches
- Table 6 (p. 23), 10 repair actions: disposeReg 111 (22.61%), removeElm 104 (21.18%), disposeExcep 97 (19.76%), releaseRef 69 (14.05%), threadDown 45 (9.16%), threadSafe 23 (4.68%), correctAPI 12, weakRef 9, nonLeakyLib 4, others 17.
- Example fixes: close stream in a `finally` block (HADOOP-7090, p. 23-24), null out references (HBASE-5141, p. 24), remove from collection on the error path (AMQ-3052, p. 24), remove expired token from a map (YARN-3472, p. 25), call `shutdown()` on a thread pool (HDFS-9003, p. 25).
- About 93% of resource leaks fixed by disposeReg, disposeExcep or threadDown; about 73% of memory leaks fixed by releaseRef or removeElm (p. 25-26).
- Near one-to-one root cause to repair mapping: exception to disposeExcep (93), collection to removeElm (91), nonClosedRes to disposeReg (100) or threadDown (38) (Fig. 7, p. 25-26).
- 13 recurring code transformations (Table 7, p. 26). Only 88 of 491 issues are fixed with a single transformation (p. 27).
- Five repair actions cover over 86% of issues (p. 27).

#### 4.6 RQ6: repair complexity
- Code churn = added plus deleted lines; change entropy = normalized Shannon entropy of lines changed per file (p. 28).
- Median churn under 20 lines for almost all repair actions; disposeExcep has the highest median (p. 28).
- Median added lines 29.5 vs removed 16.5 (p. 28).
- Change entropy is bimodal: peak near 0 (one file) and a smaller peak near 1 (p. 29).
- Median time to resolve (TTR) 5.88 days for leak bugs vs 6.04 days for non-leak bugs (p. 29). About 84% of Apache leak issues are Blocker, Critical or Major priority (p. 29-30).

#### 4.7 Other results
- Infer on 30 random resource-leak issues: detected 8 (p. 31). All 8 were nonClosedRes on normal paths fixed with try-finally. Infer found none of the exception-path leaks in the sample (p. 31; Table 8, p. 32).
- Table 9 (p. 33): 6 of their 13 transformations do not appear in PAR, R2Fix or the 27-pattern list of Pan et al.: set reference to null, add finally, add try-with-resources, static to non-static, weak reference, change collection.

### 5. Implications of the Study
- Each project has a dominant leak type; pick detection methods for it (p. 33).
- Resource leaks: manual code inspection, with checklists (PSP) (p. 33). Memory leaks: regular profiling (p. 33).
- Good practices: try-with-resources (32.4% of resource leaks come from bad exception handling); wrap HashMap values that point to their key in WeakReference (p. 34).
- Tests as lightweight leak detectors (over 11% of leaks found by a failing test) (p. 34).
- Leaks are highly local (57% one file, 73% at most two files, about 90% only Java files) so automatic repair is promising (p. 34). About 57% of patch-analysis issues are fixed by a combination of the 13 transformations (p. 34-35).

### 6. Threats to Validity
- Construct: issue trackers miss leaks; some reported leaks may never manifest at runtime (especially code-based ones); reports may be wrong or incomplete; keyword "leak" misses issues such as YARN-5257 (p. 35).
- Only one static-analyzer detection: maybe analyzers were used earlier and their findings never became issues (p. 35).
- Internal: manual coding; kappa 0.57-0.86 (p. 35).
- External: open-source Java only; may not hold for closed source or other languages (p. 36).

### 7. Related Work
- Machida et al. (2012): 55 leak bugs in 5 cloud Java projects, 0.4%-1.4% of all bugs, file descriptor leaks 30% of them (p. 36).
- Tan et al. (2014): in C projects, 16.7-40.0% of memory bugs are leaks, most crash (p. 36).
- Dynamic memory leak detection directions: staleness, growth analysis, captured-state analysis, hybrid (p. 37). Resource leak detection is mostly static (p. 37).
- Automated leak repair is "still embryonic": Footpatch on Infer, AddFree/MvFree for C (16 of 41 fixed) (p. 38).

### 8. Conclusions and Future Work
- Simple process changes (code review, tests) could improve leak avoidance (p. 38).
- Future: interview developers about tools; mine use of try-with-resources; template-driven repair; a **fault injector that copies the real distribution of leak and defect types** as a benchmark (p. 38).

### References (p. 39-43)
- Read. Useful leads: Jump and McKinley 2007 (Cork, growth-based leak detection); Xu and Rountev 2008 (container profiling); Machida et al. 2012 (aging-related bugs); Matias et al. 2014 (software aging detection).

## Tables and figures explained

- **Table 1 (p. 8):** project list with category, first commit, committers, kLOC. Shows the set is large server software (DBs, messaging, Hadoop stack). Close to the kind of backends in our microservices.
- **Table 2 (p. 10):** filtering funnel 1255 to 838 to 591 to 491. Only 39% of keyword hits survive. Hadoop (119) and AMQ (80) give 40% of all issues, so totals lean toward those two projects.
- **Fig. 3 (p. 13, viewed):** leak type per project, four panels. File handle panel is dominated by Hadoop (about 51) and Lucene (about 19). Connection panel is small: the largest bar is HBase (about 15). Connection leaks are the smallest group overall (51 issues by Fig. 6 column sum).
- **Table 3 (p. 11):** kappa. 0.86 for leak type means the leak type label is reliable. 0.57 for repair type is only moderate.
- **Fig. 4 (p. 15, viewed):** runtime vs code-based detection per leak class. Memory 170/68, resource 139/114. Meaning: resource leaks are almost half the time caught by reading code, because the missing `close()` is visible. Memory leaks mostly need runtime evidence.
- **Table 4 (p. 16):** detection methods. The "Runtime (exclude above)" row (102 memory, 76 resource) is the biggest runtime group, but the paper does not break it down further. That row is where `lsof`, monitoring and production symptoms sit. It is the part most relevant to trace-based diagnosis and it is the least described.
- **Fig. 5 (p. 18, viewed):** heatmap of files changed per project. The 1-file column is dominant (column sum 264, i.e. 53.8% of 491). The 0-file column (60 in total) is the no-patch / non-Java / test-only cases.
- **Table 5 + Fig. 6 (p. 21, viewed):** root cause by leak type. I summed the columns: Connection 51, File handle 129, Memory 238, Thread 73 (resource = 253, matches Table 2).
  - Connection (51): nonClosedRes 28 (55%), exception 18 (35%), concurrency 3.
  - File handle (129): nonClosedRes 69 (53%), exception 51 (40%), callSchedule 4.
  - Thread (73): nonClosedRes 50 (68%), exception 13 (18%), callSchedule 4.
  - Memory (238): collection 93, unreleasedRef 57, exception 16, cache 14, concurrency 13.
  - Meaning: for fd and connection leaks, two causes explain about 90%: forgot to close on the normal path, or forgot to close when an exception is thrown. The exception share is high for file handles (40%) and connections (35%).
- **Table 6 + Fig. 7 (p. 23, 25, viewed):** repair action vs root cause. Strong diagonal: nonClosedRes to disposeReg 100 and threadDown 38; exception to disposeExcep 93; collection to removeElm 91; unreleasedRef to releaseRef 45. Meaning: if you know the root cause class, you nearly know the fix class.
- **Table 7 (p. 26):** 13 code transformations with before/after examples.
- **Fig. 8 (p. 27, viewed):** only for the 88 single-transformation fixes. Biggest cell: removeElm with "call disposal method" (12). Small numbers per cell (max 12), so it is weak evidence.
- **Fig. 9 (p. 29, viewed):** violin plots of churn per repair action. The violins extend below 0 (down to about -200), which is a kernel-density smoothing artifact since churn cannot be negative. The caption text calls it a box plot. threadSafe has the longest tail (near 900 lines).
- **Fig. 10 (p. 29, viewed):** added vs removed lines per project, split violins. Same below-zero artifact.
- **Fig. 11 (p. 30, viewed):** change entropy histogram with KDE. Tall bar at 0 (single-file fixes) and a smaller bar near 1 (changes spread evenly over files).
- **Fig. 12 (p. 30, viewed):** TTR per repair action, violins go to -400 days, again a smoothing artifact.
- **Fig. 13 (p. 31, viewed):** mean TTR (with error bars) leak vs non-leak per project. In most projects leak bugs are fixed faster, e.g. AMQ about 110 vs 185 days, HTTPCOMP about 65 vs 370 days. Note these plotted values are far larger than the 5.88 vs 6.04 day medians in the text, so the figure likely shows means pulled up by long tails. The paper does not say.
- **Table 8 (p. 32, viewed):** Infer on 30 resource leaks: 8 check marks, all nonClosedRes + disposeReg. 0 of 15 exception-path leaks detected. Meaning: static tools catch the easy "never closed" case and miss the "not closed on error" case. A runtime signal is needed for the second case.
- **Table 9 (p. 33, viewed):** 6 of 13 transformations are new compared with PAR, R2Fix, 27Repairs.

## Key findings to cite (with page numbers)

- 491 fixed leak issues from 15 Java projects; 253 resource leaks, 238 memory leaks (p. 10, p. 13).
- About 76% of leak defects manifest on normal (error-free) execution paths (p. 21).
- Non-closed resource on the normal path is the top root cause: 149 issues, 30.35% (p. 21); 58% of resource leaks (p. 22).
- Bad exception handling: 98 issues, 19.96% (p. 21); about 32% of resource leaks (p. 22, p. 34).
- 309 issues (about 63%) were detected at runtime; users verify with jmap, MAT, YourKit or `lsof` (p. 16).
- Only 1 of 491 issues was found by a static analyzer (p. 17); Infer found 8 of 30 sampled resource leaks and none on exception paths (p. 31-32).
- 57 issues (11.6%) were found by failing tests (p. 17).
- Median time to resolve 5.88 days for leaks vs 6.04 for other bugs (p. 29).

## Quotable sentences

> "The root cause of a memory leak can differ from the allocation which exhausts the memory" (p. 2)

> "a resource leak gradually depletes system resources which degrades performance and can lead to a failure." (p. 5)

> "We find that manual code inspection and manual runtime detection are still the main methods for leak detection." (p. 1)

> "In these issues, users often use a third-party memory analyzer (e.g., jmap, MAT, yourkit), or OS-specific commands (e.g., lsof) to verify the presence of the leaks." (p. 16)

> "Automated leak repair is still embryonic" (p. 38)

## Methodology weaknesses and things glossed over

- **Internal number mismatches.** RQ1 Finding 1 says 233 resource vs 219 memory and "six out of the ten projects" (p. 12), but Table 2 says 253 vs 238 over 15 projects (p. 10, 13). RQ4 Finding 2 says exception = 93 issues (p. 22); Table 5 says 98 (p. 21). RQ3 says 57% single-file (p. 18) but the summary says 54% (p. 19). Section 5 says "For memory leaks, about 63% ... detected using runtime information" (p. 33), but 63% is the all-leaks figure; memory is 71.4% (p. 15). These look like leftovers from the short paper. Cite the table numbers, not the text.
- **Keyword-only sampling.** Only "leak" in title or description (p. 9). Issues described as "too many open files", "EMFILE", "pool exhausted" or "connection timeout" without the word "leak" are missed. For our fd and pool blueprints this is exactly the population that matters, and it is likely under-counted.
- **Leak vs exhaustion not separated.** The paper studies leaks (resource never returned). It does not study exhaustion from load (pool too small, limit too low) with no leak. A blueprint must tell these two apart, and the paper gives no help there.
- **No runtime signal described.** The large "Runtime (exclude above)" group (178 issues, Table 4 p. 16) is not broken down. We do not learn what symptoms or metrics were seen, nor how fast resources grew.
- **Detection is not broken down per resource type.** Table 4 lumps file handle, connection and thread into "resource" (p. 16). We cannot tell how connection leaks specifically were found.
- **Heavy project skew.** Hadoop has 119 of 491 issues (p. 10). Fig. 3 shows the file-handle panel is mostly Hadoop and Lucene (p. 13). Pooled percentages lean toward those projects.
- **Kappa on a sample only, and only two coders.** 80 of 491 issues (p. 11). Repair type kappa 0.57 is moderate. Root-cause kappa 0.69. Main labels for the other 411 issues rest on discussion, not measured agreement.
- **Root-cause rule.** "Pick the underlying cause" (p. 12) moves issues from collection to exception. This choice inflates the exception class in a way that depends on the coders.
- **Plots.** Violin plots show negative churn and negative days (Figs. 9, 10, 12, p. 29-30), and Fig. 9 is called a box plot in the text (p. 28). Fig. 13 values do not match the text medians and the statistic is not named.
- **TTR is weak.** Created-to-resolved time is not fix effort (they say this, p. 28). No statistical test for 5.88 vs 6.04 days; the difference is tiny.
- **Infer sample is small.** 30 issues, random but not stratified (p. 31). "Infer cannot find exception-path leaks" rests on 0 of 15.
- **Survivorship.** Only "Fixed" bugs are kept (p. 9), so hard or unfixed leaks are excluded.

## Open questions the paper leaves

- What does a leak look like at runtime, over time (growth rate, shape, time to limit)? Our kernel traces can show the per-process open-minus-close fd curve and socket counts directly. Yes, our work can answer part of this.
- How to tell a resource leak from a load-driven exhaustion with no leak? Our fd-exhaustion and connection-pool-exhaustion runs with a known injected cause can test a decision rule for this.
- Does the exception-path cause (32% of resource leaks) leave a different runtime fingerprint than the normal-path cause (leak rate tied to error rate vs tied to request rate)? Testable if we inject both kinds.
- How were the 178 "other runtime" leaks noticed? Not answerable from our data.
- The proposed fault injector that copies real leak/defect distributions (p. 38): our leak-style faults could be described against this taxonomy.

## How we can use it

- **Related-work sentence (draft):** "Resource leaks are common in mature Java systems: in 491 fixed leak bugs from 15 projects, more than half were resource leaks (file handles, connections, threads), and most were found by manual code inspection or manual runtime checks with tools such as `lsof` (Ghanavati et al., 2019). We target the runtime side and diagnose such leaks from kernel traces."
- **Mechanism text for the blueprints (from the paper):**
  - Root cause classes to name in the blueprint: (a) resource not closed on the normal path, (b) resource not closed when an exception is thrown, (c) race condition, (d) disposal called at the wrong time (callSchedule) (p. 21; Fig. 6).
  - For connection leaks: 55% normal path, 35% exception path (Fig. 6 sums, p. 21). For file handle leaks: 53% / 40%.
  - The place where the limit is hit is not the bug location (p. 2). The blueprint should say the failing `open`/`accept`/`connect` is a victim, and point to the process whose open count grows.
- **Kernel events and signals these mechanisms imply (our derivation, not from the paper; the paper uses no traces):**
  - *fd leak (fd-exhaustion):*
    - Syscall entry/exit pairs that create fds: `openat`, `open`, `socket`, `accept`/`accept4`, `dup`/`dup2`/`dup3`, `pipe`/`pipe2`, `epoll_create1`, `eventfd2`, `socketpair`; and `close`. Per process (and per thread name), compute created minus closed over time. A leak shows a steady upward slope that does not return to baseline.
    - Error return `-24` (EMFILE, per-process limit) or `-23` (ENFILE, system limit) on those syscalls. The first EMFILE time is the exhaustion point. Counting EMFILE alone is not enough: it shows the symptom, not the leak.
    - Normal-path vs exception-path cause: check whether the slope follows request rate (normal-path leak: every request leaks) or follows error rate (exception-path leak: only failed requests leak). Error events can be read from failed `connect`/`read`/`write` returns (e.g. ECONNREFUSED, ETIMEDOUT, ECONNRESET) or from app-level errors.
    - Which file types: map the fd to a path from `openat` arguments, or to a socket from `socket`/`accept`. This separates file-handle leaks from socket leaks.
    - Thread leak (same family): `sched_process_fork`/`clone` events with no matching `sched_process_exit`; thread count keeps rising.
  - *connection leak / connection-pool exhaustion:*
    - Socket lifecycle: `socket` + `connect` (client side) without a later `close`. With the `sock:inet_sock_set_state` tracepoint (if in our profile), count sockets per process in ESTABLISHED and especially CLOSE_WAIT. Many sockets stuck in CLOSE_WAIT means the peer closed but the app never called close, which is the textbook leaked-connection sign.
    - Pool exhaustion with leaked connections: new `connect` calls stop (pool is full, no new connections allowed), and worker threads block. In the kernel this shows as long `futex` wait syscalls and `sched_switch` with the worker in sleeping state, low CPU, while the DB side gets fewer requests. Latency rises with no CPU or disk saturation.
    - To separate leak from load: in a leak, the count of held connections stays at the pool maximum even when load drops, and the held sockets show little or no `read`/`write`/`sendto`/`recvfrom` traffic (idle but held). Under pure load, the sockets are busy and the count falls when load falls.
  - These are checks a blueprint tool should implement and prove on our runs before we state them (see our evidence-first rule).
- **Compare with our results:** the paper reports that leaks were found mostly by reading code or manual runtime checks, and that a static tool missed all exception-path leaks in a sample (p. 31-32). If our tools detect both normal-path and exception-path leaks from kernel traces, that is a clear contrast.
- **Weakness or reviewer comment of ours it helps fix:** a reviewer may ask "are your injected fd and connection leaks realistic?" We can map each injected fault to this taxonomy (nonClosedRes vs exception path; file handle vs connection vs thread) and say which real-world share it represents. Ids from PLAN.md: none matched yet, to check.
- **Threat a reviewer could raise from this paper:** our injected leaks are probably all "normal path, every request leaks". Real leaks are 35-40% exception-path for connections and file handles (Fig. 6). If our blueprint only detects the steady-slope case, it would miss the slower, error-driven case.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Real link, but indirect. The paper is about source code and issue reports, not traces. It shows that runtime leak diagnosis in practice was manual (jmap, MAT, YourKit, `lsof`, p. 16) and that static tools miss exception-path leaks (p. 31-32). Kernel tracing of fd-creating syscalls and socket state is a direct, automatable replacement for the manual `lsof` step.
- It gives the root-cause vocabulary that our fd-exhaustion and connection-pool-exhaustion blueprints should use in their "root cause" and "mechanism" fields.
- No link to LLM agents or SOP/runbook encoding. The paper's "expert knowledge" is a taxonomy plus repair templates, not a diagnosis procedure.

## To verify

- Published venue, year, volume, pages and DOI of the final journal version. The PDF is arXiv v2 (27 Jun 2019); it does not name the journal. The notes file name uses 2020, which may be the publication year. Not confirmed.
- Whether the dataset at https://github.com/heiqs/leak_study is still online (p. 4).
- Which statistic Fig. 13 plots (mean or median), since it does not match the 5.88 / 6.04 day medians in the text (p. 29, 31).
- Whether `sock:inet_sock_set_state` and the fd-creating syscalls are in our kernel profile (kernel_profile.sh v5) before writing the blueprint checks.

## Terms

- Resource leak: a program takes a limited OS resource (file, socket, thread) and never releases it, so the count keeps growing.
- Memory leak (in Java): the program keeps references to objects it no longer needs, so the garbage collector cannot free them.
- File descriptor (fd): the small number the kernel gives a process for each open file or socket; each process has a limit on how many it can hold.
- EMFILE: the error a syscall returns when a process has reached its open-file limit ("too many open files").
- Connection leak: a network or database connection is opened and never closed or returned to its pool.
- Connection pool exhaustion: all connections in a fixed-size pool are in use, so new requests must wait or fail.
- CLOSE_WAIT: a TCP state where the other side has closed the connection but this side has not yet called close.
- Thread leak: a thread that has finished its useful work is kept alive and holds its resources.
- try-with-resources: a Java statement (since Java 7) that closes a resource automatically at the end of a block, even if an exception happens.
- Exception path: the code path that runs when an error (exception) is thrown, as opposed to the normal path.
- Open coding: a manual method where researchers read items and build categories from them step by step.
- Cohen's kappa: a score of how much two human labellers agree beyond chance; 1 is perfect, 0 is chance.
- Code churn: number of lines added plus removed in a fix.
- Change entropy: a 0-to-1 score of how evenly a fix's changed lines are spread over files; 0 means one file.
- Time to resolve (TTR): time from when an issue is created to when it is marked resolved.
- Infer: an open-source static analyzer (from Facebook) that can find resource leaks in Java without running the code.
- Static analysis: checking source code for bugs without running it.
