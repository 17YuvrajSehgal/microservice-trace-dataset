# Multi-Level Execution Trace Based Lock Contention Analysis

## Citation

- **APA:** Rezazadeh, M., Ezzati-Jivan, N., Galea, E., & Dagenais, M. R. (2020). Multi-level execution trace based lock contention analysis. In *2020 IEEE International Symposium on Software Reliability Engineering Workshops (ISSREW)* (pp. 177–182). https://doi.org/10.1109/ISSREW51248.2020.00068
- **In-text:** (Rezazadeh et al., 2020)
- **PDF:** `research-docs/papers/blueprint-references/6 lock-contention-futex-storm (lock_contention)/Multi-Level_Execution_Trace_Based_Lock_Contention_Analysis.pdf`
- **Version:** Published workshop paper (IEEE Xplore copy, 6 pages). Page numbers below are the printed proceedings pages 177–182 (PDF page 1 = p. 177, PDF page 6 = p. 182).
- **Cite key:** rezazadeh2020lockcontention

First author and year confirmed from the PDF: Majid Rezazadeh, 2020 (p. 177 header and footer).

```bibtex
@inproceedings{rezazadeh2020lockcontention,
  author    = {Rezazadeh, Majid and Ezzati-Jivan, Naser and Galea, Evan and Dagenais, Michel R.},
  title     = {Multi-Level Execution Trace Based Lock Contention Analysis},
  booktitle = {2020 IEEE International Symposium on Software Reliability Engineering Workshops (ISSREW)},
  year      = {2020},
  pages     = {177--182},
  doi       = {10.1109/ISSREW51248.2020.00068}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest prior work for our lock-contention blueprint. It shows how LTTng kernel events (futex syscall, scheduling) plus user-space pthread wrappers (LD_PRELOAD) reveal who holds a lock and who waits. It is a human-in-the-loop visualization method (Trace Compass views), not an automated diagnosis. Use it in related work (trace-based lock analysis by the same lab tradition: Dagenais / Ezzati-Jivan) and as the mechanism reference in the lock-contention blueprint. Note: one co-author (Ezzati-Jivan) is linked to our group's account name on DRAC (`def-naser2`); check for self-citation framing.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool (workshop paper) |
| Data source | LTTng 2.10 kernel traces + LTTng-UST user-space tracepoints from an LD_PRELOAD pthread wrapper (p. 179) |
| Scope (country, system, domain) | Linux multi-threaded programs: a 3-thread C++ toy program, Trace Compass (mentioned), Apache + PHP OPcache use case (pp. 178, 181) |
| Period | Not stated |
| Sample size (N, unit) | One toy program (3 threads), one Apache use case; trace sizes up to about 135 MB for the processing-time plot (p. 181, Fig. 6) |
| Main method | Extended critical-path algorithm (from Giraldeau & Dagenais 2016) that adds lock request / acquire / unlock events to the execution graph (Algorithm 1, p. 180) |
| Evaluation (metric, baseline) | Tracing overhead (% execution time) and offline processing time vs trace size. No accuracy metric, no baseline diagnosis tool, no repeats reported |
| Main finding (one line, with number) | Minimal kernel + UST tracing for lock analysis costs about 7% overhead (UST alone under 0.7%); all kernel events cost up to 25% (p. 181) |

## Section-by-section notes

### Abstract
- Proposes an execution-trace method for lock contention that does not need source code (p. 177).
- Traces several system levels and uses an "extended critical path algorithm" to find user-space locking issues (p. 177).
- Claims the framework can "diagnose all contention issues" with minimal impact (p. 177). This is a strong claim; the paper gives no evidence of coverage ("all").

### I. Introduction
- Problem: contention for shared resources causes latency; existing tools (DTrace summaries, HaLock hardware profiling, scheduling fixes like shuffling) need source code or prior knowledge, and work at only one level (user or kernel) (p. 177).
- Dynamic analysis via tracing can see from kernel to user level without recompiling (p. 177).
- Goal: measure time of lock access, time waiting for the lock, and critical-section time (p. 177).
- Giraldeau et al. critical path is kernel-only, so it misses user-space locks (spinlocks) (p. 177).
- Analyzes C++ and PHP apps; claims language independence because wrappers are set by environment variables (p. 177).
- Contributions: (1) multi-level critical path algorithm showing which thread holds the lock and which wait, at any moment; (2) visual views (pp. 177–178).

### II. Related Work
- Shuffling (Pusukuri et al.) reduces variance in lock arrival times on a socket; small gain with several high-contention apps (p. 178).
- Jumbler (Bin Nisar et al.): per-application thread grouping (p. 178).
- Tallent et al.: blame lock contention on victims, then suspects, then perpetrators (p. 178). This victim/perpetrator idea is relevant to RCA: the waiter is the symptom, the holder is the cause.
- ADAPT scheduling framework; Remote Core Locking (RCL) (p. 178).
- Critique: these need source code and prior knowledge (p. 178).
- Giraldeau et al. critical path: builds an execution graph across threads (even across machines), with states running, interrupt, wait disk, wait network, wait timer, wait for task. Kernel events only, so a spinlock wait looks like plain user-space running (p. 178).

### III. Contention Analysis
**A. Motivation (p. 178).**
- Perf counters can give total mutex wait time but cannot say which threads were most affected or which mutex instance caused it (p. 178).
- They found an unexpected lock contention in Trace Compass across two releases and fixed it (p. 178). No numbers are given for this case.

**B. Data Gathering (p. 179).**
- Tools: LTTng 2.10 and Trace Compass 4 (p. 179).
- Mutex and semaphore block and wake through the futex syscall; spinlocks are pure user space. So they trace both kernel and user space (p. 179).
- Table I lists the UST events from provider `lttng_ust_pthread`: `pthread_mutex_lock_req`, `pthread_mutex_lock_acq`, `pthread_mutex_unlock` (p. 179).
- LD_PRELOAD wrapper (`lttng-pthread-wrapper`) also emits `pthread_spin_lock_req/acq`, `pthread_spin_unlock`, `sem_wait_req/acq`, `sem_post` (p. 179). No recompiling needed.

**C. Data Model (p. 179).**
- Stateful: events are mapped to state intervals by a "State Provider" and stored in the Trace Compass state system (a tree-based history database) (p. 179).
- Example mapping: on `syscall_entry_futex` the thread's state becomes "in a futex lock" (p. 179).
- Attribute tree (like a file system path per attribute). Each attribute has one value at a time; intervals are closed when the value changes (p. 179).
- Per thread (TID) states: running, waiting, blocked, futex, gettid, etc. Two lock states: "wait for lock" (req to acq) and "running critical section" (acq to unlock) (p. 179, Fig. 1).

**D. Multi-level dependency Analysis (pp. 179–180).**
- Fig. 2: with kernel-only critical path, two spinlock threads just show as green (running) bars; no lock detail (p. 180).
- Algorithm 1: walk all events. On `*_lock_req`: horizontal edge "blocked" for the thread, and a vertical edge from thread to current LOCKHOLDER. On `*_lock_acq`: vertical edge LOCKHOLDER to thread, horizontal edge "running", LOCKHOLDER = thread. On `*_unlock`: LOCKHOLDER = e.tid (p. 180).
- Execution graph: horizontal edges = a thread's state changes; vertical edges = blocking links between threads (p. 180).
- Critical path: replace waiting edges of a thread with the edges of the thread that woke it, recursively (Giraldeau's algorithm) (p. 180).
- Uses: latency, fairness, blocking behavior of lock types (p. 180).

**E. Visualization (pp. 180–181).**
- Trace Compass plugin views: wait-block, time-line, flame graph, critical flow (p. 180).
- Fig. 3 wait-block timeline for 3 threads; Fig. 4 flame graph (thread 15122 takes the mutex first; 15124 and 15123 after) (p. 181); Fig. 5 critical flow view shows blocking/preemption from thread priorities (p. 181).

### IV. Evaluation and Use Case
**A. Performance Evaluation (p. 181).**
- UST overhead under 0.7% of execution time (C++ app using pthread spinlock and semaphore) (p. 181).
- Each kernel event up to 10 ns; all kernel events enabled gives up to 25% slowdown; the minimal kernel set they need gives 7% (p. 181).
- Minimal kernel set: "cpu scheduling events, system call events (e.g., futex system call), interrupt and timer events" (p. 181).
- Offline analysis: slowest step is turning events into states. Fig. 6: about 2 s (no processing), about 3.1 s (state in memory), about 4.3 s (state on disk) for about 135 MB (p. 181, read from the plot).

**B. Use case: Apache Contention Analysis (pp. 181–182).**
- Apache workers should not contend, but extra latency appears under concurrent requests (p. 181).
- Apache uses "filelock", described as a user-space lock (p. 181).
- Cause found: PHP OPcache. Processes must wait to write into the shared cache, so one process holds up others (pp. 181–182, Fig. 7).
- No latency numbers, no before/after fix, no workload description.

### V. Conclusion (p. 182)
- Repeats: multi-level traces plus critical path pinpoint lock contention; overhead "around 7%" (p. 182).
- No future-work section, though the intro promises "our future plan" (p. 178). Not delivered.

## Tables and figures explained

- **Table I (p. 179):** three UST tracepoints for mutex. Means: lock wait time = acq.ts minus req.ts; hold time = unlock.ts minus acq.ts, per thread. Only mutex events are in the table; spin and sem events are only in the text.
- **Fig. 1 (p. 180):** one thread timeline: "Waiting for futex" between `mutex_lock_req` and `mutex_lock_acq`, then "Running Critical Section" until `mutex_unlock`. This is the basic interval model.
- **Fig. 2 (p. 180):** two all-green bars. Point: kernel-only critical path cannot see spinlock waits, because a spinning thread is "running" for the kernel. Important for us: a spinlock contention looks like plain CPU use in a kernel trace.
- **Fig. 3 (p. 181):** wait-block view for 3 threads. Labels are too small to read in the rendered page; I can only see alternating colored state segments per thread.
- **Fig. 4 (p. 181):** called a "flame graph" but looks like a timeline/call-stack view with green and blue bars. Labels unreadable at the rendered resolution.
- **Fig. 5 (p. 181):** critical flow view; one green line that switches between 3 threads (step shape). Shows the active path hopping from thread to thread as the lock passes.
- **Fig. 6 (p. 181):** processing time vs trace size (MB). Roughly linear. At about 135 MB: about 2.0 s read only, about 3.1 s with in-memory state, about 4.3 s with on-disk state. Meaning: about 30 MB/s end to end with disk state; building state roughly doubles the cost of just reading. Single runs, no machine spec given.
- **Fig. 7 (p. 182):** Trace Compass critical flow view for many Apache/PHP processes with purple, orange and blue segments and vertical links. Labels unreadable at rendered resolution. Shown as evidence of OPcache write contention; no numbers.

## Key findings to cite (with page numbers)

- UST lock tracing overhead under 0.7% of execution time (p. 181).
- Kernel tracing: up to 10 ns per event; all events up to 25% slowdown; minimal lock-analysis set 7% (p. 181).
- Mutex and semaphore block via the futex syscall; spinlocks stay in user space (p. 179).
- Kernel-only critical path shows spinlock threads as just "running" (p. 180, Fig. 2).
- Perf counters give total mutex wait but not which threads or which mutex instance (p. 178).
- Apache latency traced to PHP OPcache shared-cache write contention (pp. 181–182).

## Quotable sentences

> "Some lock methods like mutex and semaphore are only implemented in kernel space (syscall-futex) in order to block and wake up the critical section. However, some methods like spinlock use only user-space." (p. 179)

> "the performance counters in a large multi-threaded application can be used to examine total wait time over a fixed period of time, across all mutex instances, but they cannot discern which threads were affected most, or which specific mutex instances resulted in large wait time." (p. 178)

> "The critical path is extracted by recursively replacing the waiting edges of a thread with the edges of the waking thread." (p. 180)

> "with a minimal tracing (events necessary for conducting lock-contention analysis, the case of our method) the overhead is 7%." (p. 181)

## Methodology weaknesses and things glossed over

- **No accuracy evaluation.** No ground truth, no injected faults, no precision/recall, no comparison with perf/Tallent/HaLock. "Diagnose all contention issues" (p. 177) is unsupported.
- **Algorithm 1 has one global LOCKHOLDER** (p. 180). It does not key by lock address, so two different mutexes would be merged. Real programs have many locks. Also, on unlock it sets LOCKHOLDER to the unlocking thread instead of clearing it (line 17, p. 180), which looks like a bug or typo.
- **Futex is mentioned but not used in the algorithm.** Algorithm 1 only consumes UST req/acq/unlock events. The kernel futex events only appear in the state model (p. 179). So the "multi-level" part is mostly UST, and the method needs LD_PRELOAD; it cannot work on kernel-only traces.
- **LD_PRELOAD limits.** Works only for dynamically linked pthread calls. Statically linked binaries, Go runtime locks, Java monitors (JVM uses its own futex calls), and inlined locks are missed. The claim of language independence (p. 177) is too broad.
- **Overhead numbers have no setup.** No hardware, workload, repeat count, or variance for 0.7%, 7%, 25% (p. 181). "Up to 10 ns per event" has no source.
- **Apache case is anecdotal.** No latency numbers, no fix validation, no workload. Also "filelock implemented in user space" (p. 181) is doubtful: Apache's accept mutex options (fcntl/flock/pthread/sysvsem) mostly go through kernel calls. Not explained.
- **Figure references are mixed up.** Text says "Figure 7" for the processing-time plot, which is Fig. 6; the Apache text says "Figure 5" for what is Fig. 7; "our algorithm (Figure 2) reveals data not available in Giraldeau's (Figure 5)" seems reversed (pp. 181–182). Readers must guess.
- **Spin wait vs. CPU work.** For spinlocks the method relies purely on UST timestamps; it does not show how the kernel trace alone could tell spinning apart from useful work.
- **Trace Compass TraceCompass case (p. 178)** is mentioned as motivation but no data is shown.

## Open questions the paper leaves

- Can lock contention be diagnosed from kernel events only (no LD_PRELOAD)? Yes for futex-based locks, in principle, using futex uaddr + sched_waking. Our blueprint answers this directly on uninstrumented containers.
- How to key contention per lock instance (futex uaddr) and find the hottest lock? Our tool can group by uaddr.
- How accurate is trace-based detection over many runs with known injected contention? Our 1079 labelled runs could give detection rates; the paper gives none.
- How to separate lock contention from CPU throttling or CPU saturation, which also produce wait time? Our blueprints with wrong-blueprint tests address this.
- Can the analysis be automated into a verdict instead of human-read views? Our agent + tools with verdict lines answer this.

## How we can use it

- **Related-work sentence (draft):** "Rezazadeh et al. (2020) combine LTTng kernel traces with LD_PRELOAD pthread wrappers and extend a critical-path algorithm to show which thread holds a lock and which threads wait, but the diagnosis is left to a human reading Trace Compass views and is not evaluated against labelled faults."
- **Method to borrow:**
  - The interval model: wait time (request to acquire) and hold time (acquire to release) per thread (p. 179).
  - The waker-to-wakee edge as the "who blocks whom" link (critical path idea, p. 180). In kernel-only traces this comes from `sched_waking`/`sched_wakeup` emitted by the thread that ran `futex(FUTEX_WAKE)`.
  - Victim vs perpetrator framing (Tallent et al., cited p. 178): our verdict should name the holder, not only the waiters.
- **Kernel events / signals a lock-contention blueprint should check** (the paper names only futex syscall, scheduling, interrupt and timer events, p. 181, and `syscall_entry_futex`, p. 179; the specific list below is our inference for LTTng kernel traces):
  - `syscall_entry_futex` / `syscall_exit_futex`: `op` (FUTEX_WAIT / FUTEX_WAKE, incl. PRIVATE and WAIT_BITSET variants), `uaddr`, return value. Count futex calls per second and per `uaddr`; time from entry to exit of FUTEX_WAIT = blocked time per lock. A "futex storm" = many short WAIT/WAKE pairs on one or few `uaddr`.
  - `sched_switch` with `prev_state` = S (interruptible sleep) right after a futex WAIT entry: the thread went off-CPU for the lock. Sum off-CPU time attributed to futex.
  - `sched_waking` / `sched_wakeup`: the waking TID (current thread on that CPU) issuing FUTEX_WAKE is the lock releaser; the woken TID is the waiter. This builds the holder-to-waiter edge (Algorithm 1's vertical edge) without UST.
  - Run-queue latency after wakeup (sched_wakeup to sched_switch-in): separates "waiting for the lock" from "waiting for a CPU".
  - Context-switch rate per process (voluntary switches spike under contention) and CPU utilisation: futex contention usually shows low CPU with high wait; a spinlock contention shows high CPU with no futex rise (Fig. 2 point, p. 180), which kernel traces alone cannot label as lock spinning.
  - Interrupt and timer events (paper's minimal set, p. 181) mainly to keep the critical path correct, not as lock signals.
  - If UST is available: `lttng_ust_pthread:*` req/acq/unlock (Table I, p. 179) give exact wait/hold times. Our containers do not have this, and our kernels have no `lock_*` tracepoints (project note), so futex + sched is our path.
- **Compare with our results:** their 7% overhead for "minimal" kernel + UST (p. 181) vs our measured LTTng overhead with the full kernel profile. Their up-to-25% for all kernel events is a number a reviewer may quote against our "full profile on every run" choice.
- **Weakness or reviewer comment of ours it helps fix:** Reviewer may ask "why not just use Trace Compass critical path?" Answer: it gives views, not a verdict; no evaluation; needs UST for user-space locks. Also a reviewer may raise overhead (25% with all events) against full-profile collection; we need our own overhead number. (PLAN.md ids: to verify.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link. Same toolchain (LTTng, kernel futex and scheduling events) and the same problem (lock contention as a root cause of latency). It encodes expert knowledge as an algorithm plus visual views for a human analyst; we encode it as a blueprint (mechanism, signal, decision rule) with tools that an LLM agent runs to a verdict. It uses one application case and a toy program with no labels; we evaluate on labelled runs with held-out data. Its key mechanism point for us: futex-based locks are visible in kernel traces, spinlocks are not (pp. 179–180), so our blueprint's "limits" section should say pure user-space spinning looks like CPU work.

## To verify

- Volume/series fields for ISSREW 2020 proceedings (not printed on the PDF).
- Whether Apache "filelock" is really user space (p. 181); check Apache accept-mutex docs.
- Whether the `lttng-pthread-wrapper` is the standard LTTng-UST `liblttng-ust-pthread-wrapper.so` (likely, not stated).
- PLAN.md reviewer ids for the overhead concern.

## Terms

- futex: a Linux "fast user-space mutex" system call; threads only enter the kernel to sleep (FUTEX_WAIT) or wake others (FUTEX_WAKE) when a lock is contended.
- lock contention: several threads want the same lock at the same time, so some must wait.
- critical section: the code that runs while a thread holds a lock.
- spinlock: a lock where a waiting thread loops on the CPU instead of sleeping, so it looks busy to the kernel.
- LD_PRELOAD: a Linux environment variable that loads a chosen library first, so its functions can wrap library calls without recompiling.
- LTTng-UST: the user-space part of LTTng, which records tracepoints placed in application or library code.
- critical path (active path): the chain of thread activity that actually decides when a task finishes, found by following who woke whom.
- execution graph: a graph where horizontal edges are one thread's state changes over time and vertical edges link a waiting thread to the thread it depends on.
- state system (Trace Compass): a database of time intervals that stores the state of each resource (thread, CPU) over the trace.
- State Provider: the code that turns trace events into state changes in the state system.
- Trace Compass: an open-source Eclipse tool to view and analyze traces such as LTTng.
- OPcache: a PHP cache that stores compiled scripts in shared memory so they are not recompiled.
