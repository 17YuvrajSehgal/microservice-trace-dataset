# DrAsync: anti-patterns in asynchronous JavaScript (promises, async/await)

## Citation

- **APA:** Turcotte, A., Shah, M. D., Aldrich, M. W., & Tip, F. (2022). DrAsync: Identifying and visualizing anti-patterns in asynchronous JavaScript. In *44th International Conference on Software Engineering (ICSE '22)*, May 21–29, 2022, Pittsburgh, PA, USA. ACM. https://doi.org/10.1145/3510003.3510097
- **In-text:** (Turcotte et al., 2022)
- **PDF:** `research-docs/papers/blueprint-references/future-blueprints/DrAsync - Identifying and Visualizing Anti-Patterns in Asynchronous JavaScript.pdf`
- **Version:** Published (ICSE '22, ACM, 12 pages; p. 1). Page range in the proceedings is not printed on the PDF.
- **Cite key:** turcotte2022drasync

```bibtex
@inproceedings{turcotte2022drasync,
  author    = {Turcotte, Alexi and Shah, Michael D. and Aldrich, Mark W. and Tip, Frank},
  title     = {DrAsync: Identifying and Visualizing Anti-Patterns in Asynchronous JavaScript},
  booktitle = {44th International Conference on Software Engineering (ICSE '22)},
  year      = {2022},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3510003.3510097}
}
```

First author and year confirmed: Alexi Turcotte, 2022 (p. 1).

## Why it matters for our paper (2–4 lines)

It is the main SE reference for "async anti-patterns" in Node.js. It names and defines the
"await in a loop over an array" pattern (loopOverArrayWithAwait) that our `code_serial_awaits` fault
is named after. Use it in related work and in the mechanism section of blueprint 17 (event_loop_block)
and any future "serialized awaits" blueprint. It works at source-code and promise level only; it uses
no kernel or OS data. That is the gap our kernel-trace blueprints fill.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Tool + empirical study (static + dynamic analysis, visualization) |
| Data source | Source code and test-suite executions of 20 open-source JavaScript/Node.js projects (p. 8–9) |
| Scope (country, system, domain) | JavaScript / Node.js applications and libraries (CLI tools, web frameworks, CMS, build tools) |
| Period | Projects "edited in the last year" before the study (p. 8); exact dates not given |
| Sample size (N, unit) | 20 projects; 2.6K static anti-pattern instances; 80 instances refactored by hand; 3 targeted performance experiments + 2 full-suite refactors (p. 8–10) |
| Main method | 8 anti-patterns written as AST predicates, run as CodeQL queries; Node.js async_hooks instrumentation records promise create/settle and await suspend/resume; Gantt-chart visualization (p. 5–6) |
| Evaluation (metric, baseline) | Counts of instances (static, executed, runtime promises); refactor success rate; run-time before/after refactoring over 50 runs; tool overhead over 20 runs. No baseline tool compared head-to-head (only a qualitative comparison with ESLint, p. 10–11) |
| Main finding (one line, with number) | 65 of 80 sampled anti-patterns could be refactored away (p. 8); fixing await-in-loop made one directory copy 16.4% faster (4.8 s vs 5.8 s) (p. 9), but full-suite refactors gave no measurable test-time change (p. 10) |

## Section-by-section notes

### Abstract

- Promises and async/await are popular but hard to use well (p. 1).
- 8 anti-patterns, a light static analysis to find them, and a visual tool that also uses dynamic
  analysis to show promise lifetimes (p. 1).
- 2.6K static instances in 20 repos. Most checked cases could be refactored. "In a few cases" the fix
  reduced run time (p. 1). Note the careful wording: the performance claim is weak by the authors' own words.

### 1. Introduction

- async/await came into JavaScript in 2017 (p. 1). Programmers often create redundant promises or
  order async work more strictly than needed (p. 1).
- Examples given: redundant await, await in loops over arrays, explicit new Promise where none is
  needed (p. 1).
- Static detection as CodeQL queries; the DrAsync profiler shows promise lifetimes so users can focus on
  frequently executed instances (p. 1).
- Headline numbers: 2.6K static instances, executed "24K times" by test suites; 65 of 80 refactored (p. 1).
- Contributions: 8 anti-patterns, the tool, a 20-app study, a refactoring case study (p. 2).

### 2. Promises and async/await

Background only. Key points for us:

- A promise is pending, then fulfilled or rejected, once (p. 2).
- `then`/`catch` register reactions; they return new promises, so chains create many promises (p. 2).
- A reaction that returns a promise "links" it to the outer promise (p. 2).
- `Promise.all` waits for many promises together (p. 3).
- Promisification turns callback APIs into promise APIs; `util.promisify` does this (p. 3).
- **`await x` returns control to the main event loop** until x settles (p. 3). This is the core fact:
  an await is not blocking. The event loop is free to serve other work while it waits.
- async/await is described as "syntactic sugar" for promises (p. 3).

### 3. Motivating examples

- **ui5-builder (SAP), promiseResolveThen:** `Promise.resolve().then(async () => ...)` creates 3
  promises where 1 is enough. The fix saves 2 promises per call; the code runs 204 times in the test
  suite (p. 3–4). So the saving is about 400 promises in total: tiny in absolute cost.
- **appcenter-cli (Microsoft), loopOverArrayWithAwait:** `cpDir` copies files one by one with
  `await cp(...)` inside a `for` loop (p. 4). In the visualization this is a "staircase" of
  promises whose lifetimes do not overlap (Figure 2, p. 4). Fix: `Promise.all(files.map(...))` (p. 4).
- Why the fix helps: "although JavaScript is single-threaded at the language level, it relies on I/O
  libraries that can execute concurrently" (p. 4). So the gain comes from overlapping I/O, not from
  freeing the event loop.
- Dynamic counts help prioritise: many await-in-loop instances in appcenter-cli, but cpDir was by far
  the most executed one (p. 4).

### 4. Anti-patterns

How found: manual reading of JS code, looking at DrAsync profiles for odd shapes (repeated structures,
very short-lived promises), plus two from StackOverflow (p. 4). An instance is "not necessarily" wrong; it
means the code can "likely" be improved (p. 4). Formal definitions as sets of AST nodes in Figure 3 (p. 5).

The 8 patterns (p. 5–6):

1. **asyncFunctionNoAwait**: async function with no await. Makes a promise every call for nothing.
2. **asyncFunctionAwaitedReturn**: `return await x` in an async function. Redundant; return the promise.
3. **loopOverArrayWithAwait**: a `for` loop over an array (checks `.length`) with an await in the body.
   Needlessly slow if iterations are independent. ESLint has a rule (p. 5). Implementation also covers
   for-of and for-in (p. 6).
4. **promiseResolveThen**: `Promise.resolve(e).then(f)`. Extra promise; often `Promise.resolve(f(e))`.
5. **executorOneArgUsed**: `new Promise` whose executor only resolves or only rejects. Could be
   `Promise.resolve/reject`. Implementation excludes `resolve` passed to `setTimeout` (p. 6).
6. **reactionReturnsPromise**: a `then` reaction returns `Promise.resolve/reject(...)`. Redundant.
7. **customPromisification**: hand-written promisification of a callback API. Use `util.promisify`.
   Does not reduce promises; avoids bugs (p. 6).
8. **explicitPromiseConstructor**: wraps an existing promise in `new Promise` that just forwards
   resolve/reject. Return the original promise instead (p. 6).

Only #3 is about ordering (latency). The other 7 are about extra promise objects or code clarity.

### 5. Implementation

- 5.1 Static: CodeQL queries that follow Figure 3 closely (p. 6). Queries in supplementary material.
- 5.2 Dynamic: Node.js **async_hooks** API logs promise creation and settlement, and when an await is
  first hit and when it resumes (p. 6). It separates runtime instances from the same source location.
  It records `asyncId` and `triggerAsyncId` for promise dependencies (p. 6).
- I/O promises are marked by a simple heuristic: the promise comes from a predefined list of I/O
  functions in Node's `util` library (p. 6). User vs library code is also tagged.
- 5.3 Visualization in P5.js: Gantt chart of promise lifetimes (x = time, one bar per promise),
  source view, mini-map, metrics view, filters (file I/O, network I/O, text search) (p. 6–7, Figure 4).
- Artifact: https://doi.org/10.5281/zenodo.5915257 (p. 6).

### 6. Case study

- 10 random instances per pattern = 80, at most 3 per app, only ones executed by tests so behavior can be
  checked (p. 7).
- Result in Table 1 (p. 7): 65 successful, 15 not. Some loop refactors took more than 15 minutes to
  understand data dependencies (p. 7).
- Failure example: eleventy's loop where each iteration uses the previous result (`data` reassigned),
  so it cannot be parallelized (p. 7). This is a true dependency, so the pattern is a false positive
  for "can be made parallel".
- dash.js executorOneArgUsed: the refactor exposed missing error handling (`catch` that swallows errors)
  (p. 8).
- customPromisification: 9 of 10 done with `util.promisify`; one needed `.call(tmpl, ...)` to keep `this` (p. 8).
- reactionReturnsPromise: 9 of 10; failed case had complex event handlers (p. 8).

### 7. Evaluation

RQ1 how common, RQ2 refactorable, RQ3 performance gain, RQ4 tool performance (p. 8).

- **7.1 Setup:** CodeQL query over a large set of GitHub JS repos found >100K projects with promise
  features; npm-filter kept 450 with a running test command; 20 picked at random with: edited in last year,
  >20 stars, >20 promise features, tests create at least 40 promises (p. 8). Server: CentOS 7.8, 2x 32-core
  2.35 GHz, 128 GB RAM (p. 8).
- **7.2 RQ1:** 2.6K static instances (excluding test code, compiled TypeScript, distributions); 24K
  runtime instances (p. 8, Table 3).
- **7.3 RQ2:** 65 of 80 refactored. The 15 failures are "not all necessarily false positive" (p. 8).
- **7.4 RQ3 (p. 9–10):** see table notes below. Their own expectation: a fix matters only if the pattern
  runs very often, removes many promises, or enables more concurrency (p. 9).
- Discussion: hard to measure because of async nature; the app may be waiting on something slower than
  all the removed promises together (p. 10).
- **7.5 RQ4:** QL database build is one-time per project; 160 queries, mean 18.4 s, 14 took over 30 s;
  dynamic analysis adds "roughly 27%" overhead as a harmonic mean (p. 10).

### 8. Threats to validity

- Subject apps may not be representative (random selection with criteria) (p. 10).
- Case-study instances may not be representative (random, max 3 per project) (p. 10).
- Manual refactoring may be biased or wrong; mitigated by only using instances executed by tests (p. 10).
- Speedups are small, only in 3 apps, "under idealized conditions"; "we do not make broader claims" (p. 10).

### 9. Related work

- Code smells and linters: Fowler; JSHint, JSLint, ESLint. ESLint finds only 3 of the 8 patterns, and its
  no-await-in-loop flags any loop, not just loops over arrays (p. 10–11).
- Event and promise analysis: event-based call graph (Madsen et al.), promise graph and formal semantics
  (Madsen et al.), PromiseKeeper (Alimadadi et al., dynamic promise graphs, predates async/await) (p. 11).
- Arteca et al. [11]: static analysis and refactoring that splits and reorders awaits to gain parallelism.
  Gokhale et al.: migrate sync APIs to async (p. 11).
- Profiling concurrent programs: Paradyn, Carnival (waiting-time analysis), Joao et al. bottleneck
  identification, Dutta et al. (p. 11).
- Visualization: AwaitViz, Async Graphs (Sun et al., reasoning about the Node.js event loop), PyCharm,
  Visual Studio Concurrency Visualizer, Intel VTune (p. 11).
- No OS or kernel-level work is cited for Node.js.

### 10. Conclusion and future work

- Future: grow the catalogue, refine patterns to exclude corner cases where refactoring is unlikely (p. 11).

### 11. Data availability

- Data: https://doi.org/10.5281/zenodo.5428997; artifact: https://doi.org/10.5281/zenodo.5915257 (p. 11).

## Tables and figures explained

All viewed as page images (pages 4, 5, 7, 9).

- **Figure 1 (p. 4):** Gantt bars for promiseResolveThen. A is a very short-lived promise from the empty
  `Promise.resolve()`, B is the reaction's promise, C is the async function's promise. The point: the short
  bar A is pure overhead.
- **Figure 2 (p. 4):** the "staircase". Small green bars step up diagonally, one per loop iteration, with no
  overlap. This is the visual signature of serialized awaits: total time = sum of each step.
- **Figure 3 (p. 5):** formal AST predicates for all 8 patterns. Purely syntactic; no data-flow check that
  loop iterations are independent (that is why the eleventy case fails).
- **Figure 4 (p. 7):** full tool screenshot: promise Gantt chart (A), source view (B), mini-map (C), metrics
  (D: shows e.g. 127 total promises, 851 anti-patterns found in this example run), promise/anti-pattern
  browser (E), filters (F), search (G).
- **Table 1 (p. 7):** refactor success per pattern. Most are 9/10. Lowest: executorOneArgUsed 6/10,
  loopOverArrayWithAwait 7/10, explicitPromiseConstructor 7/10. So the one pattern that matters for latency
  (await-in-loop) is also among the least reliable: 3 in 10 flagged loops had real data dependencies or
  other blockers.
- **Table 2 (p. 9):** 20 projects, 12 to 223 KLOC. Anti-pattern density varies a lot: fastify 0.01 per
  KLOC vs CodeceptJS 21.5 per KLOC. Instrumentation overhead = (test time with instrumentation) / (without),
  e.g. appcenter-cli 34.29/31.45 s = 9.03% (I checked the arithmetic). Range 1.28% (flowcrypt-browser) to
  224.79% (vuepress); eleventy 135.6%, ui5-builder 117.31%. So the "27%" harmonic mean hides that the
  tool can more than triple run time on promise-heavy suites.
- **Table 3 (p. 9):** per pattern S (static), E (static instances actually executed), D (runtime promises).
  Totals: P1 asyncFunctionNoAwait 1401 (76) / 7893; P2 loopOverArrayWithAwait 293 (30) / 5401;
  P3 asyncFunctionAwaitedReturn 458 (18) / 4053; P4 39 (13) / 299; P5 106 (17) / 1231; P6 63 (13) / 2068;
  P7 72 (17) / 425; P8 159 (21) / 2604. I summed: S = 2591 (the "2.6K"), E = 205, D = 23,974 (the "24K").
  What this means: only about 8% of static instances (205 of 2591) run at all in the tests. Most findings
  are in code the tests never touch. The 24K is a count of runtime promises tied to patterns, not 24K
  separate executions, although the text says "executed 24K times" (p. 1, p. 8).
- **RQ3 numbers (p. 9–10):**
  - cpDir (await-in-loop): 50 runs, 7.8 GB directory with 37 files: 4.8 s vs 5.8 s mean, "16.4%" faster;
    spread 0.33 s vs 0.54 s, "37.9%" smaller. My check from the rounded numbers gives about 17% and 39%;
    the paper probably used unrounded values. Meaning: overlapping 37 large file copies saves only one
    second of six, because the disk is the real limit. Parallelism helps less when I/O is already
    bandwidth bound.
  - vuepress/apply (await-in-loop, `writeTemp`): test suite 50 times; fragment 36.1% faster, variability
    16% lower. No absolute times given.
  - strapi/evaluate (promiseResolveThen, 5 promises removed per call): fragment 4% faster, std 7.4% lower.
    Very small, and no significance test.
  - Full-suite refactor: eleventy 39,978 to 38,748 user promises (about 3% fewer), vuepress 32,264 to
    31,021 (about 4% fewer), "no meaningful change" in test-suite time.
  - Meaning: the only pattern with a real latency effect is await-in-loop over independent I/O. Redundant
    promises cost almost nothing measurable.

## Key findings to cite (with page numbers)

- 8 anti-patterns in promise/async-await JavaScript, defined as AST predicates (p. 5, Figure 3).
- 2.6K static instances in 20 projects; 24K associated runtime promises (p. 1, p. 8, Table 3).
- 65 of 80 sampled instances refactored successfully (p. 8, Table 1).
- `await` returns control to the main event loop until the promise settles (p. 3).
- Await in a loop over an array gives a non-overlapping "staircase" of promise lifetimes (p. 4, Figure 2).
- cpDir refactor: 16.4% faster (4.8 s vs 5.8 s), 37.9% less variation, 50 runs (p. 9).
- vuepress loop refactor: fragment 36.1% faster (p. 9); strapi promise-chain refactor: 4% (p. 10).
- Removing about 1.1K to 1.2K promises in a whole test suite: no meaningful run-time change (p. 10).
- Dynamic analysis overhead roughly 27% (harmonic mean), range 1.28% to 224.79% (p. 9–10, Table 2).

## Quotable sentences

> "when execution encounters an expression await x during the execution of an async function, control returns to the main event loop." (p. 3)

> "although JavaScript is single-threaded at the language level, it relies on I/O libraries that can execute concurrently" (p. 4)

> "an occurrence of one of these anti-patterns is not necessarily a reflection that a design is "wrong" or "inefficient"" (p. 4)

> "Even if thousands of redundant promises are eliminated, it is possible that the application was waiting on another operation which takes longer than the sum total of the lifetimes of the eliminated promises." (p. 10)

> "one may object that the observed speedups are small and only apply to code fragments in three selected subject applications, under idealized conditions. This is correct, and we do not make broader claims in this regard." (p. 10)

## Methodology weaknesses and things glossed over

- **No measure of precision against ground truth.** "Refactorable" (65/80) is judged by the authors and checked
  only by passing tests. Tests may not cover the changed behavior (e.g. error paths, as in dash.js, p. 8).
- **Only 8% of static instances run in tests** (205 of 2591, my sum from Table 3). The "pervasive" claim rests
  mostly on code never executed in the study.
- **"Executed 24K times" vs "runtime promises" (p. 1, p. 8 vs Table 3 legend).** The text and table legend
  describe the number differently.
- **Performance evidence is thin.** 3 hand-picked fragments, chosen because they were easy to check and run
  often (p. 9). No confidence intervals or significance tests. The vuepress result has no absolute times.
- **Fragment timing method is not described.** How the "time to execute this code fragment" was measured
  (p. 9–10) is not explained. If measured with DrAsync's instrumentation on, it adds 20% to 225% overhead.
- **Overhead summary hides the tail.** A harmonic mean of overhead percentages pulls toward small values; the
  max is 224.79% (Table 2, p. 9).
- **Event-loop blocking is not covered at all.** None of the 8 patterns is synchronous CPU work on the loop
  (e.g. sync crypto, JSON on big payloads, busy loops). The paper studies promise overhead and serialization only.
- **No OS view.** I/O detection is a name-list heuristic (p. 6). The tool cannot tell whether I/O ran
  concurrently in libuv or the kernel; it only sees promise lifetimes.
- **Test suites, not production load.** No request-serving workload, no latency under concurrency. A
  serialized await in a server with many concurrent requests may not hurt throughput at all, because other
  requests fill the loop.

## Open questions the paper leaves

- Does await-in-loop hurt a server under real concurrent load, or only single-request latency? Our Sock Shop
  runs with load could answer this for one service, if we had a genuine serialized-await fault (see below).
- What does each pattern look like below the runtime (syscalls, scheduler)? The paper has no OS data. Our
  kernel traces can show it.
- How to separate "loop is busy" (blocking) from "loop is idle but waiting serially" (serialization) from
  outside the process, without instrumenting code? Our blueprint 17 tool answers the first; the second is open.
- Can the 15 failed refactors be detected automatically with data-flow analysis? Not something our work addresses.

## How we can use it

- **Related-work sentence (draft):** Turcotte et al. (2022) define eight anti-patterns in promise-based
  JavaScript, detect them with static CodeQL queries, and show promise lifetimes with Node.js async_hooks;
  their only pattern with a clear latency cost is awaiting inside a loop over independent work. Their analysis
  needs source code and runtime instrumentation, and sees nothing below the JavaScript runtime. Our blueprints
  diagnose the runtime effect of such defects from a kernel trace alone.
- **Method to borrow:**
  - The "staircase" idea: serialized awaits = non-overlapping intervals. In a kernel trace, the same shape
    should appear in I/O syscalls (one outstanding operation at a time, back to back), not in CPU.
  - The prioritise-by-execution-count idea: rank suspects by how often they run, not by how often they appear.
- **Compare with our results:** Their cpDir fix gave 16.4% (p. 9); our `code_serial_awaits` effect on
  front-end latency can be put next to it, but only if the mechanism is the same (see caution below).
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md id known to me (to verify). It helps answer a
  reviewer asking "is `code_serial_awaits` a realistic defect?": it is a named, measured anti-pattern in real
  repos (293 static instances, Table 3, p. 9).

**Caution for our blueprint 17 (read from our own repo, not from the paper):**
`Blueprint/latency/17_event_loop_block/RESULTS.md` says our `code_serial_awaits` runs inject "a 40 ms busy wait
per request". That is synchronous CPU work, so in kernel terms it is a blocked event loop, not DrAsync's
loopOverArrayWithAwait. DrAsync's pattern leaves the loop idle (await yields to the event loop, p. 3). A reviewer
who knows this paper could say our "serial awaits" fault is mislabelled. Either rename/describe it as a blocking
variant, or add a true serialized-await fault (await in a loop over independent I/O calls) whose kernel signature
is different.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link to blueprint 17 (event_loop_block) and a possible future "serialized awaits" blueprint. The paper
itself uses no kernel data. The kernel signals below are **my inference** from how Node works (one main thread,
epoll for network, libuv thread pool for file I/O and crypto), not claims from the paper:

- **Blocked event loop (sync CPU work; not in the paper):** the main thread stays on CPU with long
  syscall-free runs; `epoll_wait` calls almost stop; syscall rate drops many times while CPU share stays high.
  Check `sched_switch` (thread stays running, maybe preempted only by timer) plus `syscall_entry_*` gaps on the
  main thread tid. This is what our `loop_block.py` already measures.
- **Await in a loop over independent I/O (loopOverArrayWithAwait, p. 4–5):** the opposite on CPU. The main
  thread is mostly asleep in `epoll_wait` (off-CPU, `sched_switch` prev_state = S). For file I/O, the libuv
  worker threads would show only one active at a time: their `read`/`write`/`openat`/`copy_file_range`/`fstat`
  syscalls do not overlap, and each new one starts right after the last one returns (the kernel version of
  Figure 2's staircase). For network calls (e.g. to another microservice), the main thread would show one
  `connect`/`sendto`/`write` on a socket, then `epoll_wait` until the reply, then the next send: one outstanding
  request at a time per incoming request. A blueprint should check: (1) low main-thread CPU, (2) count of
  concurrently outstanding I/O ops per request stays at 1, (3) request latency roughly equals the sum of the
  downstream calls, (4) block-layer events (`block_rq_issue`/`block_rq_complete`) show queue depth 1 if disk.
- **Redundant-promise patterns (the other 7):** extra work stays in user space (microtasks, V8 heap). Likely no
  kernel signal, except maybe a little more GC activity (`mmap`/`munmap`/`madvise` from V8). The paper shows
  they barely change run time (p. 10), so a kernel-trace blueprint should not target them.
- **Thread pool saturation (related, not in the paper):** if code fixes await-in-loop with `Promise.all` over
  many file ops, the libuv pool (default 4 threads) can saturate: 4 workers busy, queue grows. Kernel: 4 worker
  tids always in I/O syscalls. Worth separating from serialization.

So DrAsync is evidence that serialization and blocking are different mechanisms with different kernel
signatures. Our current blueprint 17 tool detects blocking only.

## To verify

- Page range of the paper in the ICSE '22 proceedings (not printed on the PDF).
- Whether "executed 24K times" means runtime promises (Table 3 legend) or execution counts.
- How fragment-level times in RQ3 were measured (with or without instrumentation).
- Whether our `code_serial_awaits` fault really contains a busy wait (RESULTS.md says so) and whether it was
  meant to model DrAsync's loopOverArrayWithAwait.
- PLAN.md reviewer ids this could address (not checked).

## Terms

- Promise: a JavaScript object that stands for a result that will arrive later; it is pending, then fulfilled or rejected.
- async/await: JavaScript syntax where `await` pauses one function until a promise settles and lets the event loop run other work meanwhile.
- Event loop: the single main thread in Node.js that runs callbacks one at a time; if one callback computes for long, nothing else runs.
- Anti-pattern: a common code shape that is likely slow, wasteful or error-prone, though not always wrong.
- loopOverArrayWithAwait: an await inside a loop over an array, which makes independent async operations run one after another instead of together.
- Promise.all: a JavaScript function that starts waiting on many promises together and finishes when all are done.
- Promisification: wrapping a callback-style API so that it returns a promise instead.
- CodeQL: a GitHub tool that stores code as a database and finds code patterns with queries.
- async_hooks: a Node.js API that reports when async resources such as promises are created, run and finished.
- libuv thread pool: a small set of worker threads (4 by default) that Node.js uses for file I/O, DNS and crypto so the main thread does not block.
- Static analysis: finding problems by reading source code without running it.
- Dynamic analysis: finding problems by watching the program while it runs.
- Gantt chart: a chart with one horizontal bar per item, from its start time to its end time.
