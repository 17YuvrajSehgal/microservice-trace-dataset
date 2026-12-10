# Understanding Real-World Concurrency Bugs in Go (Tu et al., ASPLOS 2019)

## Citation

- **APA:** Tu, T., Liu, X., Song, L., & Zhang, Y. (2019). Understanding real-world concurrency bugs in Go. In *Proceedings of 2019 Architectural Support for Programming Languages and Operating Systems (ASPLOS'19)* (pp. 865–878). ACM. https://doi.org/10.1145/3297858.3304069
- **In-text:** (Tu et al., 2019)
- **PDF:** `research-docs/papers/blueprint-references/4 deadlock-lock-order (deadlock)/Understanding Real-World Concurrency Bugs in Go.pdf`
- **Version:** Published version (ACM, ASPLOS'19, April 13–17, 2019, Providence, RI, USA). Page numbers below are the printed proceedings pages (865–878). PDF page 1 = p. 865, PDF page 14 = p. 878.
- **Cite key:** tu2019goconcurrency

```bibtex
@inproceedings{tu2019goconcurrency,
  author    = {Tu, Tengfei and Liu, Xiaoyu and Song, Linhai and Zhang, Yiying},
  title     = {Understanding Real-World Concurrency Bugs in Go},
  booktitle = {Proceedings of 2019 Architectural Support for Programming Languages and Operating Systems (ASPLOS'19)},
  year      = {2019},
  pages     = {865--878},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3297858.3304069}
}
```

First author and year confirmed from the title block and ACM reference format on p. 865: Tengfei Tu, 2019. Tu and Xiaoyu Liu contributed equally (footnote, p. 865).

## Why it matters for our paper (2–4 lines)

This is the standard catalogue of how Go programs get stuck. Our v4 tier includes Go programs, and our "deadlock" blueprint needs a mechanism section. The paper gives the bug patterns (lock order, double lock, RWMutex write-priority, WaitGroup misuse, channel with no partner, channel plus lock) and shows that Go's own runtime detector catches only 2 of 21 real blocking bugs (p. 872). That gap is a direct motivation for diagnosing hangs from outside the process. Use: method (blueprint mechanism and limits), related work, and discussion.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical bug study (plus small detector evaluation) |
| Data source | Bug-fix commits and linked bug reports on GitHub from 6 Go projects (p. 869) |
| Scope (country, system, domain) | Docker, Kubernetes, etcd, CockroachDB, gRPC-Go, BoltDB; cloud infrastructure and databases (p. 867) |
| Period | Primitive-usage trend Feb 2015 to May 2018 (p. 869); bug commit dates not stated |
| Sample size (N, unit) | 171 concurrency bugs, sampled from 3211 keyword-matching commits (p. 869); 21 blocking + 20 non-blocking bugs reproduced (p. 870) |
| Main method | Manual classification on two axes: behaviour (blocking / non-blocking) x cause (shared memory / message passing); lift analysis cause vs fix; run Go deadlock and race detectors on reproduced bugs |
| Evaluation (metric, baseline) | Counts and shares per category; lift; detected-bug counts for the two built-in detectors |
| Main finding (one line, with number) | 58% of blocking bugs come from message passing, not shared memory, and Go's built-in deadlock detector finds only 2 of 21 reproduced blocking bugs (p. 870, p. 872) |

## Section-by-section notes

### Abstract
- First systematic study of concurrency bugs in real Go programs. Six applications, 171 bugs. More than half are caused by "non-traditional, Go-specific problems" (p. 865).
- They also study fixes, reproduce bugs, and test two public Go bug detectors (p. 865).

### 1. Introduction
- Go's two design ideas: cheap threads (goroutines) and explicit messaging (channels) (p. 865).
- Core question: is message passing less error-prone than shared memory? (p. 866).
- Two orthogonal axes: cause (shared memory vs message passing) and behaviour (blocking vs non-blocking) (p. 866).
- Headline: "around 58% of blocking bugs are caused by message passing" (p. 866).
- Figure 1 (Kubernetes): child goroutine sends on an unbuffered channel; parent leaves through a timeout branch of `select`; child blocks forever. Fix: make the channel buffered (size 1) (p. 866). This is a goroutine leak, not a classic deadlock. Nothing crashes; one goroutine is stuck for good each time the timeout fires.
- Contributions: first study, 9 observations, 8 implications, the two-axis taxonomy (p. 866). Data released at github.com/system-pclub/go-concurrency-bugs (p. 866).

### 2. Background and Applications
- 2.1 Goroutines are user-level threads mapped M-to-N onto kernel threads by the Go runtime (p. 867). Important for us: a blocked goroutine is not a blocked kernel thread.
- Anonymous-function goroutines share the parent's local variables, which causes races (p. 867).
- 2.2 Shared-memory primitives: Mutex, RWMutex, Cond, atomic, Once, WaitGroup (p. 867). Go's RWMutex gives write-lock requests priority over read-lock requests, unlike default `pthread_rwlock_t` (p. 867).
- 2.3 Channels: unbuffered send/receive blocks until a partner arrives; buffered send blocks only when full (p. 867). Send/receive on a nil channel blocks forever. Send on a closed channel or double close panics (p. 867). `select` picks randomly when several cases are ready (p. 867). `context` and `Pipe` are also message-passing forms (p. 867).
- 2.4 Table 1: the six apps, 9K to 2297K LOC, 3.3 to 4.9 years of history (p. 867). Docker and Kubernetes were the top two Go projects on GitHub (p. 867).

### 3. Go Concurrency Usage Patterns
- 3.1 Table 2: goroutine creation sites per KLOC range 0.18 to 0.83 in Go apps, against 0.03 in gRPC-C (C/C++) (p. 868). Most apps create more goroutines with anonymous functions.
- Table 3: under three gRPC benchmarks, gRPC-Go creates 7.33 to 201.46 times more goroutines than gRPC-C creates threads on the client side and 2.67 to 6.36 times on the server side (p. 868). Average goroutine lifetime is 63% to 93% of total run time, while every gRPC-C thread lives for 100% of the run (p. 868).
- Observation 1: goroutines are shorter-lived but created more often than C threads (p. 868).
- 3.2 Table 4: Mutex (incl. RWMutex) is the most used primitive in every app (45% to 70%); `chan` is 18.48% to 42.99% (p. 868). gRPC-Go uses 14.8 primitives per KLOC vs 5.3 in gRPC-C (p. 868).
- Figures 2 and 3: usage shares are stable from Feb 2015 to May 2018 (p. 869).
- Observation 2 and Implication 1: heavy use of both styles; more goroutines and new primitives may mean more bugs (p. 869).

### 4. Bug Study Methodology
- Collection: keyword search over commit logs ("race", "deadlock", "synchronization", "concurrency", "lock", "mutex", "atomic", "compete", "context", "once", "goroutine leak"), 3211 commits found, then random sampling and manual study, 171 bugs kept (p. 869).
- Taxonomy: a **blocking bug** is when one or more goroutines are stuck and cannot move forward. This is wider than deadlock: it includes waiting for a resource that nobody will ever supply, with no circular wait (p. 869).
- Totals: 85 blocking, 86 non-blocking; 105 shared-memory, 66 message-passing (Table 5, p. 869).
- Figure 4 (bug lifetime CDF): most bugs lived a long time in the code. Roughly 65% (shared memory) and 55% (message passing) were fixed within 100 days, and almost all within 700 days (my reading of the plotted curve, p. 869). Bugs were fixed soon after being reported (p. 869–870).
- Reproduction: 21 blocking and 20 non-blocking bugs, by rolling back to the buggy version and using the input from the bug report. Sometimes they ran many times or "manually add sleep" (p. 870).
- Threats: only six apps; only fixed bugs; bugs with too little information were dropped (p. 870).

### 5. Blocking Bugs
- 5.1 Root causes (Table 6, p. 870): shared memory 36 (Mutex 28, RWMutex 5, Wait 3) = 42%; message passing 49 (Chan 29, Chan w/ other primitive 16, messaging Lib 4) = 58% (p. 870).
- Because shared-memory primitives are used more often (Table 4), message passing is even more error-prone per use (p. 870). Observation 3.
- **Mutex (28):** double locking, conflicting lock order, forgetting to unlock. All "traditional"; static deadlock detection should catch them (p. 870).
- **RWMutex (5):** goroutine A takes a read lock; B asks for a write lock and waits; A asks for a second read lock and waits behind B's pending write. Neither moves. This pattern does not deadlock with default `pthread_rwlock_t` (p. 870–871).
- **Wait (3):** two Cond.Wait with no Signal/Broadcast; one WaitGroup.Wait placed inside the loop that spawns the goroutines that call Done (Figure 5, Docker#25384) (p. 871). No circular wait.
- Observation 4: most shared-memory blocking bugs are like C/Java ones, a few are new because of Go's implementation or semantics (p. 871).
- **Chan (29):** missing send, receive, or close leaves a partner blocked (p. 871).
- **context (Figure 6):** a `context.WithCancel` object is overwritten, so the goroutine attached to the old context can never be cancelled (p. 871). The channel is hidden inside the library.
- **Chan with lock (16), Figure 7:** goroutine 1 holds lock `m` and blocks sending on `ch`; goroutine 2 blocks on `m.Lock()` before it can receive. A circular wait across two different primitive kinds. Fix: `select` with `default` (p. 871).
- **Messaging libraries (4):** e.g. an unclosed `Pipe` (p. 871).
- Observation 5 and Implication 2: message-passing blocking bugs are Go-specific and hard to detect when mixed with other primitives (p. 871).
- 5.2 Fixes (Table 7, p. 872): Adds 31, Moves 14, Changes 9, Removes 21, Misc 10. For Mutex/RWMutex bugs: 8 fixed by adding a missing unlock, 9 by moving lock/unlock, 11 by removing an extra lock (p. 872). 11 message-passing bugs fixed by adding a missing send/close, 8 by adding `select` with `default` (p. 872).
- Lift: Mutex to Moves = 1.52, Chan to Adds = 1.42, all other big categories below 1.16 (p. 872). Average patch is 6.8 lines; about 90% of fixes adjust a sync primitive (p. 872). Observation 6, Implication 3.
- 5.3 Detection (Table 8, p. 872): Go's built-in deadlock detector, run once per reproduced bug, found 2 of 21 (BoltDB#392, BoltDB#240). By category: Mutex 1/7, Chan 0/8, Chan w/ 1/4, Libraries 0/2 (p. 872). No false positives (p. 872).
- Why it fails: it only fires when no goroutine in the process can run, and it ignores goroutines waiting on non-Go resources (p. 872–873). Design goal was low overhead (p. 873). Implication 4: combine static and dynamic detection (p. 873).

### 6. Non-Blocking Bugs
- 6.1 Root causes (Table 9, p. 873): shared memory 69 (traditional 46, anonymous function 11, WaitGroup 6, library 6), about 80%; message passing 17 (chan 16, lib 1), about 20% (p. 873, p. 874).
- Traditional: atomicity violation, order violation, data race (p. 873). Seven of these are traditional in form but caused by misunderstanding Go features, e.g. racing on a reference passed through a channel (p. 873).
- Anonymous function (11): loop variable captured by goroutine (Figure 8, Docker) (p. 873).
- WaitGroup misuse (6): `Add` not guaranteed to happen before `Wait` (Figure 9, etcd) (p. 873–874).
- Special libraries: `context` field races (etcd#7816), three races on `testing.T` (p. 874).
- Observation 7: about two-thirds of shared-memory non-blocking bugs are traditional (p. 874).
- Channel misuse (16): double close causing panic (Figure 10, Docker#24007, fixed with `Once`); `select` random choice runs `f()` one extra time (Figure 11, 3 bugs); `time.NewTimer(0)` fires at once and the function returns early (Figure 12) (p. 874).
- Observation 8, Implication 6 (p. 874–875).
- 6.2 Fixes (Table 10, p. 875): about 69% fixed by restricting timing (Adds 42 + Moves 17 = 59 of 86); 10 by bypassing instructions; 14 by making data private (p. 875).
- Table 11 (p. 875): Mutex used in 32 patches, Channel 19, other primitives 24, none 19. Channels were also used to fix shared-memory bugs (p. 875).
- Lift: misusing channel to channel fix = 2.7; anonymous function to data private = 2.23; misusing channel to Moves = 2.21 (p. 875). Observation 9, Implication 7.
- 6.3 Detection (Table 12, p. 875): Go race detector (`-race`, ThreadSanitizer happens-before, up to four shadow words per memory object), 100 runs per bug. Found 10 of 20: traditional 7/13, anonymous function 3/4, lib 0/2, misusing channel 0/1 (p. 875). Six found on every run, four needed about 100 runs (p. 876). Reasons for misses: not all bugs are races, interleaving dependence, short shadow history (p. 876). Implication 8.

### 7. Discussion and Future Work
- Message passing is the main cause of blocking bugs, and is hard to detect when combined with other primitives (p. 876).
- Authors built a preliminary detector for anonymous-function races that found new bugs, one confirmed by developers (graphql-go) (p. 876). No numbers given.
- Suggest static analysis plus classic deadlock algorithms for shared-memory blocking bugs, and runtime enforcement of channel rules (p. 876).

### 8. Related Works
- Prior bug studies (Lu et al. ASPLOS'08, TaxDC, cloud bug study); deadlock tools for C/Java; static channel checkers for Go (Lange et al., Ng & Yoshida). Claim: first Go concurrency study and first to compare shared memory vs message passing errors (p. 876).

### 9. Conclusion
- Restates 171 bugs, two dimensions (p. 876).

### References (p. 877–878)
- 64 references. Useful follow-ups for the deadlock blueprint: Lu et al. 2008 [45], Joshi et al. PLDI'09 [33], Jula et al. OSDI'08 deadlock immunity [34], Engler RacerX [51], Lange et al. POPL'17/ICSE'18 [38, 39].

## Tables and figures explained

- **Table 2 and 3 (p. 868):** Go code creates many more concurrent units than C. 201.46 more goroutines than threads on the qps_unconstrained client means a goroutine dump of a hung Go service will hold hundreds or thousands of entries, most short-lived. For us, the kernel only sees the much smaller set of OS threads.
- **Table 4 (p. 868):** Mutex is still the most-used primitive (45% to 70%). So lock-based hangs remain a realistic share even in "channel-first" Go.
- **Figures 2–3 (p. 869):** flat lines around 0.6–0.8 (shared memory) and 0.2–0.4 (message passing). Meaning: practice did not shift over three years, so the bug mix is likely stable.
- **Figure 4 (p. 869):** CDF of bug lifetime. Shared-memory bugs are fixed slightly faster than message-passing bugs early on; both reach ~1.0 at 700 days. Means these bugs hide in code for months; they show up rarely in production.
- **Table 5 (p. 869):** the 2x2 split. Blocking and non-blocking are almost equal (85/86). Shared memory is the larger cause overall (105 vs 66), but not for blocking bugs.
- **Table 6 (p. 870):** the most important table for the deadlock blueprint. Of 85 hangs: classic lock bugs 28 (33%), RWMutex 5, Wait 3, pure channel 29 (34%), channel mixed with lock/wait 16 (19%), libraries 4. So only about a third of Go hangs are classic lock-order or double-lock deadlocks.
- **Table 7 (p. 872):** fixes are small and match the cause (lift 1.52 Mutex-Moves, 1.42 Chan-Adds). Lift above 1 means "more likely than chance"; these are modest effects on small cells.
- **Table 8 (p. 872):** 2/21 = about 10% recall for the built-in deadlock detector. Each bug run once. This is the key number for us: the runtime's own check is nearly blind to partial hangs.
- **Tables 9–11 (p. 873, 875):** non-blocking side. Table 11 column totals add to 94 for 86 bugs, so some patches use more than one primitive (not explained).
- **Table 12 (p. 875):** race detector finds 10/20 (50%) within 100 runs. Even a heavy dynamic tool misses half.

## Key findings to cite (with page numbers)

- 171 concurrency bugs from six Go applications (p. 865, p. 869).
- 85 blocking and 86 non-blocking bugs; 105 shared-memory and 66 message-passing bugs (p. 869).
- About 58% of blocking bugs are caused by message passing, 42% by shared memory (p. 870).
- 28 blocking bugs come from Mutex misuse: double locking, conflicting lock order, forgotten unlock (p. 870).
- 16 blocking bugs mix a channel operation with a lock or wait (p. 871).
- Go's built-in deadlock detector detected 2 of 21 reproduced blocking bugs (p. 872).
- Go's race detector detected 10 of 20 reproduced non-blocking bugs within 100 runs (p. 875).
- Average blocking-bug patch: 6.8 lines; about 90% fix by adjusting sync primitives (p. 872).
- gRPC-Go creates up to 201.46 times more goroutines than gRPC-C creates threads (p. 868).

## Quotable sentences

> "Our definition of blocking is broader than deadlocks and include situations where there is no circular wait but one (or more) goroutines wait for resources that no other goroutines supply." (p. 869)

> "Contrary to the common belief that message passing is less error-prone, more blocking bugs in our studied Go applications are caused by wrong message passing than by wrong shared memory protection." (p. 870)

> "First, it does not consider the monitored system as blocking when there are still some running goroutines. Second, it only examines whether or not goroutines are blocked at Go concurrency primitives but does not consider goroutines that wait for other systems resources." (p. 872–873)

> "Simple runtime deadlock detector is not effective in detecting Go blocking bugs." (p. 873)

## Methodology weaknesses and things glossed over

- **Sampling is not fully described.** 3211 commits were "randomly sampled" (p. 869), but the sampling rate, stopping rule, and how many sampled commits were rejected are not given. We cannot judge how representative the 171 are.
- **Single-pass manual labelling.** No mention of multiple raters or agreement scores for the taxonomy. Borderline cases (e.g. Chan vs Chan w/) are judgement calls.
- **Keyword bias.** Hangs fixed with commit messages like "fix hang" or "timeout" would be missed; "hang", "stuck", "block" are not in the keyword list (p. 869). This may undercount non-deadlock blocking bugs, the very class they argue matters.
- **Detector test is tiny and run once.** Table 8 uses 21 bugs, one run each, justified because blocking "can be triggered deterministically in every run" (p. 872). But reproduction sometimes needed manually added sleeps (p. 870). Added sleeps change timing and maybe detector behaviour. Not discussed.
- **Reproduction is biased.** Only 41 of 171 bugs reproduced; failures were dropped (missing libraries or no symptom, p. 870). Detection results only speak for easy-to-reproduce bugs.
- **Lift on small counts.** Cells with a handful of bugs; no confidence intervals or tests. The "more than 10 bugs" cut-off (p. 872) is ad hoc.
- **Small text/table mismatch.** Text says 8 Mutex/RWMutex bugs fixed by "adding a missing unlock" (p. 872); Table 7 shows 9 Adds for Mutex plus 0 for RWMutex. Probably one Add was not an unlock, but not stated.
- **Table 11 double counting.** Column totals (94) exceed the 86 non-blocking bugs without explanation (p. 875).
- **No performance or runtime signal view.** The study never looks at what a hang looks like at run time (CPU, threads, syscalls, latency). Symptoms are taken from bug reports only.
- **Old Go version.** Go up to 2018. Later Go releases changed the runtime (e.g. goroutine preemption, the race detector) and newer tools such as goleak exist. Not covered (my note, not from the paper).
- **Self-proposed detector has no evaluation** (p. 876).

## Open questions the paper leaves

- What does each blocking-bug pattern look like at run time, from outside the process? — Yes, our kernel traces of Go programs in v4 could show this for at least classic lock-order, double lock, channel-without-partner, and channel-plus-lock hangs.
- Can partial hangs (some goroutines stuck, the process still serving) be detected at all without changing the program? — Partly. Our RCA framing can test whether kernel-level symptoms (thread wake-up patterns, missing response syscalls, growing memory) separate partial hangs from slowdowns.
- How often do these bugs cause performance symptoms (latency, leaks) instead of total hangs? — The paper does not measure it. Our runs measure latency effects directly.
- Do the counts hold for newer Go and other codebases? — Not answerable by us.

## How we can use it

- **Related-work sentence (draft):** "Tu et al. (2019) studied 171 real concurrency bugs in six large Go systems and found that most blocking bugs come from message passing rather than locks, and that Go's built-in deadlock detector caught only 2 of 21 reproduced blocking bugs. Our deadlock blueprint targets these hangs from kernel traces, without changing the program."
- **Method to borrow:**
  - Their two-axis taxonomy for v4 Go deadlock variants: behaviour (total hang vs partial hang) x cause (lock vs channel vs mixed). Pick at least one program per row of Table 6: lock-order (AB-BA Mutex), double lock, RWMutex re-read with pending writer, WaitGroup.Wait in the spawn loop, unbuffered channel with timeout leak (Figure 1), channel-send-while-holding-lock (Figure 7).
  - Their definition of blocking (no circular wait needed) for our blueprint's root-cause wording: "deadlock or permanent block".
  - Note in blueprint "limits": the Go runtime check prints "all goroutines are asleep - deadlock!" only when every goroutine is stuck; in a server with live listener goroutines it stays silent (p. 872–873).
- **Runtime and kernel signals (our reasoning, not from the paper; to check on our data before writing into the blueprint):**
  - Goroutines are M-to-N on OS threads (p. 867). A goroutine blocked on a Mutex or channel is parked by the Go scheduler; no kernel thread blocks per goroutine. So kernel traces will not show "thread A waits on lock held by B" for Go locks the way they do for pthread futex locks.
  - Total hang: all Go OS threads should go idle, likely sleeping in `futex` (runtime park) or `epoll_pwait` (netpoller); CPU near zero; incoming requests accepted (`accept4`/`read`) with no matching `write`/`sendto` back. Check with LTTng `syscall_entry_futex`, `sched_switch`, and per-thread `sched_wakeup` gaps.
  - Partial hang or goroutine leak (Figure 1 pattern): process still serves; signal is slow growth in memory (`mmap`/`brk` calls, RSS) and a rising count of timeouts, not a stop. Hard to see in kernel traces alone.
  - Channel-plus-lock and lock-order hangs in a single request path: the request's handler thread goes quiet while others continue. Kernel sees a per-request stall, not a process stall.
  - Inside-process tools that would confirm: goroutine dump (`SIGQUIT` or pprof goroutine profile), `-race` build. Not part of our trace-only setting, but useful as ground-truth checks when building v4 programs.
- **Compare with our results:** if our deadlock tool detects hangs in v4 Go programs that the Go runtime would not report, cite Table 8 (2/21) as the baseline gap.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may say "Go has a built-in deadlock detector, why trace?" Answer: it found 2/21 real blocking bugs (p. 872). A reviewer may also say our injected deadlocks are toy lock-order cases; Table 6 lets us show which real-world bug classes our v4 programs cover and which they do not (e.g. context and Pipe leaks). PLAN.md ids: to fill by main agent.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- No tracing, no observability data, no agents in the paper. The link is the deadlock blueprint's mechanism section and the v4 Go programs.
- Real link: the paper shows that in-runtime detection misses most Go hangs (p. 872) and that many hangs are partial (some goroutines stuck) (p. 869). That is the case where an outside-the-process view (kernel traces) plus a diagnosis procedure could add value.
- Caution for us: the M-to-N goroutine model (p. 867) means kernel traces cannot name the stuck goroutine or the lock. Our blueprint for Go must reason from thread-level symptoms and say so in its limits.

## To verify

- Figure 4 percentages (about 65% and 55% fixed within 100 days) are read from the plotted curve, not printed numbers (p. 869).
- The kernel-level signals listed under "How we can use it" are our hypotheses; confirm on v4 Go runs before putting them in the blueprint.
- Whether a later journal version exists with different numbers: not checked.

## Terms

- Goroutine: a lightweight thread managed by the Go runtime; many goroutines share a few OS threads.
- M-to-N threading: many user-level threads (goroutines) run on a smaller set of kernel threads, scheduled by the language runtime.
- Channel: a Go object for sending values between goroutines; unbuffered channels make sender and receiver wait for each other.
- Buffered channel: a channel with space for N values, so a send blocks only when the buffer is full.
- select (Go): a statement that waits on several channel operations and runs one ready case, chosen at random if several are ready.
- Blocking bug: a bug where one or more goroutines get stuck forever; includes deadlocks and waits that nobody will ever satisfy.
- Non-blocking bug: a concurrency bug where everything finishes but the result is wrong (e.g. a data race).
- Goroutine leak: a goroutine that blocks forever and is never cleaned up, slowly wasting memory.
- RWMutex: a lock that allows many readers or one writer; in Go a waiting writer blocks new readers.
- WaitGroup: a Go counter used to wait until a set of goroutines finish (Add, Done, Wait).
- context (Go): a library object that carries cancel signals and deadlines across goroutines.
- Lift: a ratio P(A and B)/(P(A)P(B)); above 1 means A and B occur together more often than by chance.
- Data race: two threads access the same memory at the same time, at least one writes, with no ordering between them.
- Happens-before: the ordering relation a race detector uses to decide if two memory accesses could run at the same time.
- ThreadSanitizer: a dynamic data race detector; Go's `-race` flag uses the same algorithm.
