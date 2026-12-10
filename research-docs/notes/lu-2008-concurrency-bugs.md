# Learning from Mistakes: real-world concurrency bug characteristics (Lu et al., ASPLOS 2008)

## Citation

- **APA:** Lu, S., Park, S., Seo, E., & Zhou, Y. (2008). Learning from mistakes: A comprehensive study on real world concurrency bug characteristics. In *ASPLOS'08* (pp. 329–339). ACM. DOI: to verify (not printed in the PDF).
- **In-text:** (Lu et al., 2008)
- **PDF:** `research-docs/papers/blueprint-references/4 deadlock-lock-order (deadlock)/Learning from Mistakes — A Comprehensive Study on RealWorld Concurrency Bug Characteristics.pdf`
- **Version:** Published conference version (ACM copyright block on p. 1, printed pages 329–339). PDF page 1 = printed page 329. Below, "p. X" is the PDF page, with the printed page in brackets.
- **Cite key:** lu2008concurrencybugs

```bibtex
@inproceedings{lu2008concurrencybugs,
  author    = {Lu, Shan and Park, Soyeon and Seo, Eunsoo and Zhou, Yuanyuan},
  title     = {Learning from Mistakes -- A Comprehensive Study on Real World Concurrency Bug Characteristics},
  booktitle = {ASPLOS'08},
  address   = {Seattle, Washington, USA},
  year      = {2008},
  pages     = {329--339},
  publisher = {ACM},
  isbn      = {978-1-59593-958-6},
  doi       = {}
}
```

## Why it matters for our paper (2–4 lines)

It is the standard citation for "what real deadlocks look like": almost all involve 2 threads and at most 2 locks (ABBA), and 22% are one thread waiting on a lock it already holds. It backs the mechanism section of our deadlock blueprint (14) and the lock blueprints (11, 25). It also shows two hang shapes our futex-only rule can miss: self-deadlock on one lock, and spin-wait hangs. Use in literature and in the blueprint "Limits" text.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical bug study (manual reading of bug reports, patches, discussions) |
| Data source | Bug databases of MySQL, Apache, Mozilla, OpenOffice (p. 3 [331]) |
| Scope (country, system, domain) | C/C++ server and client applications, 1–4 MLOC, 9–13 years old (p. 3 [331]) |
| Period | Not stated. To verify. |
| Sample size (N, unit) | 105 fixed concurrency bugs: 74 non-deadlock, 31 deadlock (p. 2 [330], Table 3 p. 3) |
| Main method | Keyword search, random pick of ~500 reports, manual filter to 105, manual classification on pattern, manifestation, fix, TM benefit (p. 3–4) |
| Evaluation (metric, baseline) | Counts and percentages per category. No baseline, no inter-rater check. |
| Main finding (one line, with number) | 97% of deadlocks involve at most 2 threads and 2 resources; 92% of all bugs manifest by forcing an order among at most 4 accesses (p. 3 [331], Table 1) |

## Section-by-section notes

### Abstract
- 105 random real bugs from 4 apps (p. 1 [329]).
- Four headline results: about one third of non-deadlock bugs are order violations; 34% of non-deadlock bugs involve several variables; 92% of bugs can be triggered by forcing an order among at most 4 memory accesses; 73% of non-deadlock bugs were not fixed by adding or changing locks, and many first fixes were wrong (p. 1 [329]).

### 1. Introduction
- 1.1 Motivation: multi-core makes concurrency common. Bugs are non-deterministic and hard to repeat (p. 1 [329]).
- Defines data race (two conflicting accesses, no common lock), deadlock ("two or more operations circularly wait for each other to release the acquired resource"), and atomicity violation (p. 1 [329]).
- Open questions in three areas: detection (are single-variable assumptions valid? how are bugs really fixed?), testing (can a few interleavings expose most bugs?), language design (how much can transactional memory, TM, prevent?) (p. 1–2).
- Why few prior studies: bugs are under-reported and hard to understand. The only earlier pattern study used bugs that students wrote on purpose [11] (p. 2 [330]).
- 1.2 Contributions: 105 bugs, each read through report, code, patches and discussion. Authors say results are tied to these 4 apps and languages (p. 2 [330]).
- Table 1 (p. 3 [331]) lists all 13 findings with implications. Explained below.

### 2. Methodology
- 2.1 Bug sources: 4 apps with good bug trackers. Servers use hundreds or thousands of threads for client requests; clients use threads for GUI and background work (p. 3 [331]).
- Over 500,000 reports in total. Keywords: race, deadlock, synchronization, concurrency, lock, mutex, atomic, compete. From thousands of matches they randomly picked about 500 with clear root cause, code and fix. Manual check kept 105 (p. 3 [331]).
- Deadlock and non-deadlock bugs are studied apart because they "have completely different properties" (p. 4 [332]).
- 2.2 Categories (Table 2, p. 4): pattern (atomicity / order / other), manifestation (smallest set S of accesses whose order guarantees the bug; counted in threads, variables, accesses), fix strategy, TM concerns.
- Data races are not a pattern: a race can be benign (while-flag), and race-free code can still be buggy (p. 4 [332]).
- Deadlocks are not split into sub-types "as most of them are relatively similar and simple" (p. 4 [332]).
- 2.3 Threats to validity: only C/C++ server/client apps; not scientific apps, OS kernels, or Java. Only fixed and reported bugs. Authors know the apps from earlier work. They say "we do not emphasize any quantitative characteristic results" (p. 4–5 [332–333]).

### 3. Bug pattern study
- Table 4 (p. 5 [333]): of 74 non-deadlock bugs, 51 atomicity, 24 order, 2 other. 3 bugs counted in both atomicity and order, so the columns sum to 77.
- Finding 1: 72 of 74 (97%) are atomicity or order violations (p. 5 [333]).
- Figure 1 (MySQL): check `thd->proc_info` non-NULL, another thread sets it NULL, then `fputs` crashes. Classic check-then-use (p. 5).
- Figure 2 (Mozilla): child thread reads `mThread` before the parent has stored the return of `PR_CreateThread`. Crash (p. 5).
- Figure 3 (MySQL, "Other"): a monitor thread kills the server if any thread waits on a lock longer than `fatal_timeout`. Under heavy load (2048 worker threads) normal lock waits exceed the timeout, so the server keeps crashing. Fixed by limiting worker threads (p. 5–6 [333–334]). This is a timeout-based deadlock detector giving false alarms under contention.
- Figure 4 (Mozilla): `io_pending=TRUE` is set after an async read starts; the callback sets it FALSE first, then thread 1 spins forever in `while(io_pending)`. A hang that is not a lock wait (p. 5–6).
- Figure 5 (Mozilla): order between two groups of operations (`js_MarkAtom` must come before `js_UnpinPinnedAtom`), crash otherwise (p. 5).
- Finding 2: 24 of 74 (32%) are order violations, which race and atomicity detectors do not cover. Locks alone do not enforce "A before B" (p. 6 [334]).

### 4. Bug manifestation study
- 4.1 Threads (Table 5, p. 6 [334]). Finding 3: 101 of 105 involve at most 2 threads. Non-deadlock: 71 two-thread, 1 more than 2, 2 environment-dependent. Deadlock: 23 two-thread, 7 one-thread, 1 three-thread.
- Heavy load does not change this. Load raises context switches and competition, which makes the bad order between the two threads more likely (p. 6 [334]).
- "Env" bugs need an outside event, e.g. another program editing the same file (p. 6).
- Finding 4: 7 of 31 deadlocks (22%) involve one thread acquiring a resource it already holds (p. 6 [334]). Authors call them easy to detect.
- 4.2 Variables (Table 6, p. 7 [335]). Finding 5: 49 of 74 (66%) non-deadlock bugs involve one variable. Finding 6: 25 of 74 (34%) involve more than one (Figure 6: `mContent`, `mOffset`, `mLength` must change together).
- Finding 7: 30 of 31 deadlocks involve at most 2 resources (23 two-resource, 7 one-resource). Only 1 was 3 threads circularly waiting on 3 resources (p. 7 [335]).
- 4.3 Accesses (Table 7, p. 7 [335]). Finding 8.1: 67 of 74 (90%) non-deadlock bugs manifest by forcing an order among at most 4 accesses. Finding 8.2: 30 of 31 deadlocks manifest with at most 4 acquire/release operations. The "1 acc." column exists only for deadlocks: one thread waits for itself, no inter-thread order needed.
- Implication: test orders in small groups of accesses; polynomial instead of exponential. Supports context-bounded model checking [28] (p. 8 [336]). Actually forcing an order in practice is left as future work (p. 8).

### 5. Bug fix study
- 5.1 Table 8 (p. 8 [336]), non-deadlock fixes: COND 19, Switch 10, Design 19, Lock 20, Other 6. Finding 9: only 20 of 74 (27%) used locks. Locks cannot enforce order, and lock fixes can hurt performance or add deadlocks (p. 8).
- COND fixes detect a bad interleaving and recover (e.g. re-read and retry in Figure 8, MySQL `btr0sea.c`), which the authors say performs better than locking (p. 8).
- Design fixes, e.g. make a shared field thread-local (MySQL #7209), copy to a local and write back (Mozilla #201134) (p. 8).
- Table 9 (p. 9 [337]), deadlock fixes: GiveUp 19, Split 1, AcqOrder 7, Other 4. Finding 10: 19 of 31 (61%) fix by not taking one lock. Some developers knowingly accepted a new non-deadlock bug as the price (p. 9). Only 7 of 31 changed lock order.
- 5.2 Mistakes: in 57 Mozilla bugs, 17 had at least one buggy patch; 23 distinct buggy patches, 0.4 per final fix. 6 only lowered the bug's probability, 5 added new concurrency bugs, 12 added non-concurrency bugs (p. 9 [337]). Figure 9 shows a first flag-based fix that left a small race window; a second flag closed it.
- 5.3 TM (Table 10, p. 9): of 105 bugs, TM can help 41 (39%), might help 44 (42%) if concerns are solved (8 long regions, 30 hard-to-rollback I/O, 6 code nature), little help 20 (19%) (p. 9–10).
- Finding 13: order intentions cannot be enforced by basic TM. A sub-type, "A before B or not at all", appears in 7 bugs (p. 10 [338]).

### 6. Other characteristics
- Impact: 34 of 105 bugs crash, 37 hang (p. 10 [338]).
- Hard to repeat: one developer saw a bug "only once a day" (p. 10).
- Good test cases decide diagnosis. One bug report was closed because it could not be repeated; another got a wrong fix from guessing (p. 10).
- For 29 of 57 Mozilla bugs, reports do not mention any tool, core dump or stack trace. No automatic diagnosis tool was ever mentioned. Contrast: memory bugs often cite Valgrind or Purify (p. 10 [338]).

### 7. Related work
- Earlier bug studies: IBM defects [38], OS errors [8], recovery [6] (only 12 concurrency bugs), student-written bugs [11] (p. 10).
- Testing coverage criteria and language work: AtomicSet [40], Autolocker [24] (p. 10).

### 8. Conclusions and future work
- Future: detectors for multi-variable and order bugs, pairwise thread testing, language support for order. Plan to extend to other app types (p. 11 [339]).

### 9. Acknowledgments, References
- NSF, DOE, Intel funding. 43 references (p. 11).

## Tables and figures explained

- **Table 1 (p. 3):** summary of all 13 findings. Note the abstract's "92%" is the combined number: (67 + 30) / 105 = 92.4%.
- **Table 3 (p. 3):** sample. Mozilla gives 57 of 105 bugs (54%). So every percentage is heavily Mozilla-weighted.
- **Table 4 (p. 5):** atomicity 51/74 = 69%, order 24/74 = 32%. Atomicity is the main shape, but a third of bugs are about order, not mutual exclusion.
- **Table 5 (p. 6):** for deadlocks, 23 two-thread + 7 one-thread = 30 of 31. MySQL alone has 4 of the 7 one-thread deadlocks, OpenOffice 2. So self-deadlock is not rare in some codebases (4 of 9 MySQL deadlocks).
- **Table 6 (p. 7):** deadlock resources mirror Table 5 exactly (23 two, 7 one, 1 more). In practice "deadlock" here means ABBA on two locks or self-deadlock on one.
- **Table 7 (p. 7):** deadlocks: 7 need 1 access (self-wait), 3 need 2, 20 need 3, 1 needs more than 4. Non-deadlock: most need 3 (33). A bound of 4 covers 90–97%.
- **Table 8 (p. 8):** lock fixes 27%; COND and Design 26% each. Saying "these accesses lack a common lock" covers only a minority of real fixes.
- **Table 9 (p. 9):** 61% GiveUp, 23% AcqOrder. Deadlocks are usually fixed by dropping a lock, not by reordering.
- **Table 10 (p. 9):** TM full help 39%, conditional 42%, little 19%. Rollback of I/O is the main concern (30 bugs), mostly MySQL (14).
- **Figures 1–9:** code sketches with arrows showing correct vs buggy orders. I viewed them as images (p. 5, 6, 7, 8, 9). None are measurement plots.

## Key findings to cite (with page numbers)

- 97% (30 of 31) of deadlocks involve at most two resources; only one involved three threads and three resources (p. 7 [335]).
- 7 of 31 (22%) deadlocks involve only one thread acquiring a resource it already holds (p. 6 [334]).
- 101 of 105 concurrency bugs need no more than two threads to manifest (p. 6 [334]).
- 92% of bugs manifest when an order among at most 4 memory accesses is enforced (p. 1, p. 3).
- 19 of 31 deadlocks were fixed by giving up one lock; only 7 by changing acquisition order (p. 9 [337]).
- Only 20 of 74 non-deadlock bugs were fixed by adding or changing locks (p. 8 [336]).
- 34 of 105 bugs crash the program and 37 hang it (p. 10 [338]).
- In 29 of 57 Mozilla bug reports no tool, core dump or stack trace was mentioned in diagnosis (p. 10 [338]).

## Quotable sentences

> "Deadlock occurs when two or more operations circularly wait for each other to release the acquired resource (e.g., locks)." (p. 1 [329])

> "Heavy-workload increases the resource competition and context switch intensity. It therefore increases the possibility of hitting certain orders among the two threads that can trigger the bug." (p. 6 [334])

> "We have never seen programmers mentioned that they used any automatic diagnosis tools." (p. 10 [338])

> "There is no silver bullet for fixing concurrency bugs." (p. 8 [336])

## Methodology weaknesses and things glossed over

- Single-pass manual labelling, no second rater, no agreement score. The categories (e.g. atomicity vs order, 3 double-counted bugs) depend on judgment.
- Keyword selection biases the sample toward bugs that developers already named as races or deadlocks. Hangs reported as "slow" or "freeze" may be missed.
- Mozilla is 54% of the sample. Overall percentages are close to Mozilla percentages.
- Only 31 deadlocks. "97%" is 30 of 31. The one-thread result (7) mostly comes from MySQL and OpenOffice (6 of 7). Small counts, no confidence intervals.
- Only C/C++ user-space apps. No Java, no managed runtimes, no OS kernels, no distributed systems. Our services are Java, Go, Node.js and microservices with cross-process waits.
- No runtime data at all. The study says nothing about what a deadlock looks like in a trace, how long it took to notice, or how it was observed. "Manifestation" is about the order of accesses, not about symptoms.
- The authors themselves say not to over-weight the numbers (p. 5 [333]), yet the abstract and Table 1 lead with percentages.
- Period of the bug reports is not given.

## Open questions the paper leaves

- What does each pattern look like at runtime (kernel/syscall level)? Our deadlock blueprint gives one answer for ABBA futex deadlocks; we can show it.
- Does the "2 threads, 2 resources" shape hold for distributed deadlocks across services (e.g. DB row locks, blueprint 63, or RPC cycles)? Our DB deadlock runs touch this, but we only have injected cases.
- How often do concurrency hangs show as blocked threads vs busy spinning (Figure 4)? A kernel trace can tell them apart (sleeping in futex vs on-CPU). We could measure it on our controlled programs, not on real bugs.
- How should a timeout-based hang detector separate deadlock from heavy contention (Figure 3)? This is exactly our deadlock vs contention rule-out step.

## How we can use it

- **Related-work sentence (draft):** Real-world deadlocks are usually simple: in 105 studied concurrency bugs, 30 of 31 deadlocks involved at most two threads and two locks, and 7 were a single thread waiting on a lock it already held (Lu et al., 2008). Our deadlock blueprint targets this ABBA shape, using kernel futex waits that never return.
- **Method to borrow:** their bug taxonomy (atomicity / order / deadlock; one-thread vs two-thread deadlock) as the "mechanism" section vocabulary for blueprints 11, 14, 25, 49. Their "manifestation condition" idea maps to our injected faults: name the smallest order that guarantees the fault.
- **Compare with our results:** our injected deadlock is the 2-thread, 2-lock case, which the paper says covers 23 of 31 real deadlocks. We do not cover the one-thread self-deadlock (7 of 31) or the 3-resource cycle (1 of 31).
- **Weakness or reviewer comment of ours it helps fix:** (no PLAN.md ids given to me; to map by main agent)
  - A reviewer may ask "are your injected deadlocks realistic?" This paper says ABBA on two locks is the dominant real form. Good defense.
  - A reviewer may ask "what about self-deadlock?" Our `futex_hang.py` verdict needs threads blocked "on two or more distinct locks" (Blueprint/latency/14_deadlock/BLUEPRINT.md, step 3). A one-thread self-deadlock on a non-reentrant lock (22% of real deadlocks in this study) would block on one futex only. The verdict may say no deadlock. Should be listed under Limits, or tested.
  - Spin-wait hangs (Figure 4: `while(io_pending)`) burn CPU and make no futex call. A futex-only deadlock blueprint cannot see them; a CPU-busy-thread signal (sched_switch showing the thread always runnable, no syscalls) would. Worth a "lookalike" line.
  - Figure 3 shows a timeout watchdog confusing heavy lock contention with deadlock. That supports our step 4 rule-out (waits that end = contention, not deadlock).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Mechanism reference for the deadlock blueprint (14) and lock blueprints (11 contention, 25 code_lock_contended, 63 db_deadlock). The paper gives the bug shapes; it gives no runtime signals. The mapping to kernel signals is ours:
  - ABBA deadlock (2 threads, 2 locks): two threads each enter `futex(FUTEX_WAIT)` on different futex addresses with no timeout, no matching `syscall_exit_futex`, then go to sleep (`sched_switch` prev_state S) and never wake. Process stays alive, throughput for that path drops to zero.
  - Self-deadlock (1 thread, 1 lock): one thread blocked in futex wait on one address, no other waiter. Our "two or more distinct locks" condition may miss it.
  - 3-way cycle: three open futex waits. Rare (1 of 31).
  - Order-violation hang by spinning (Figure 4): thread on CPU, no syscalls, no futex. Kernel shows a hot thread, not a blocked one.
  - Contention, not deadlock (Figure 3): many futex waits that do end, long tails under load.
- The finding that load raises context-switch intensity and so triggers rare orders (p. 6) matches what our kernel traces measure (`sched_switch` rate).
- Section 6 says developers diagnosed concurrency bugs mostly by reading code, with no tools (p. 10). This motivates trace-based, tool-backed diagnosis such as our blueprints, though this is 2008 evidence.

## To verify

- DOI of the ASPLOS'08 paper (not printed in the PDF). Likely 10.1145/1346281.1346323, but I did not confirm it; do not use until checked.
- Time period of the bug reports studied (not stated).
- Full proceedings name and editors for the bibtex booktitle.

## Terms

- Concurrency bug: a bug that shows up only under some timing of threads running at the same time.
- Deadlock: two or more threads each wait forever for a lock (or other resource) that another one holds.
- Self-deadlock: one thread tries to take a lock it already holds and waits for itself forever.
- ABBA deadlock: thread 1 holds lock A and wants B while thread 2 holds B and wants A.
- Data race: two threads touch the same variable, at least one writes, and no common lock protects them.
- Atomicity violation: code the programmer assumed runs without interruption gets interleaved by another thread.
- Order violation: an operation the programmer assumed runs before another one actually runs after it.
- Manifestation condition: the smallest set of accesses whose order, once forced, always makes the bug appear.
- Interleaving: one specific order in which the steps of several threads run.
- Transactional memory (TM): a language or hardware feature that runs a marked code block as one atomic unit, with rollback on conflict.
- While-flag: a shared flag that one thread spins on until another thread changes it, used to force an order.
- Pairwise testing (of threads): testing the orders between every pair of threads instead of all threads together.
- futex: the Linux "fast user-space mutex" system call that threads use to sleep while waiting for a lock.
