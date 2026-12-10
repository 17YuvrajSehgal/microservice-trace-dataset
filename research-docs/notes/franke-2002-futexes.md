# Fuss, Futexes and Furwocks: Fast Userlevel Locking in Linux

## Citation

- **APA:** Franke, H., Russell, R., & Kirkwood, M. (2002). Fuss, futexes and furwocks: Fast userlevel locking in Linux. In *Proceedings of the Ottawa Linux Symposium* (pp. 479–495). Ottawa, Ontario, Canada.
- **In-text:** (Franke et al., 2002)
- **PDF:** `research-docs/papers/blueprint-references/4 deadlock-lock-order (deadlock)/Fuss, Futexes and Furwocks- Fast Userlevel Locking.pdf`
- **Version:** Published conference paper, taken from the full OLS 2002 proceedings (the PDF ends with the proceedings title page and organizer page, PDF pp. 18–19). Page headers print 480 to 495. The first page has no printed number; 479 is inferred (see "To verify"). In these notes, "p. 4xx" is the printed proceedings page.
- **Cite key:** franke2002futex

```bibtex
@inproceedings{franke2002futex,
  author    = {Franke, Hubertus and Russell, Rusty and Kirkwood, Matthew},
  title     = {Fuss, Futexes and Furwocks: Fast Userlevel Locking in Linux},
  booktitle = {Proceedings of the Ottawa Linux Symposium},
  year      = {2002},
  pages     = {479--495},
  address   = {Ottawa, Ontario, Canada}
}
```

Author order confirmed from page 479: Hubertus Franke (IBM T.J. Watson Research Center), Rusty Russell (IBM Linux Technology Center), Matthew Kirkwood. Year 2002 confirmed (header "Ottawa Linux Symposium 2002"; symposium dates June 26–29, 2002, PDF p. 18). No DOI is printed.

## Why it matters for our paper (2–4 lines)

This is the original description of the futex, the kernel mechanism under every pthread mutex, condition variable and rwlock on Linux (and under Java and Go locks). Our "deadlock" and "lock-contention" blueprints are about user-level locks (our kernels have no `lock_*` tracepoints), so this paper is the mechanism reference for the "Mechanism" and "Signal" parts of those blueprints. Use it in the method section (why a kernel trace can see lock trouble at all) and in limits (what it cannot see). It is not an RCA or tracing paper.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method / systems design paper with benchmarks |
| Data source | Synthetic benchmark (ulockflex) and a modified database test (tdbtorture) |
| Scope (country, system, domain) | Linux kernel 2.5.7 (experimental series), user-level synchronization |
| Period | Early 2002 (p. 484) |
| Sample size (N, unit) | ulockflex: 9 lock types x 4 configs x 5 task counts; each point is 10 s runs, at least 10 runs or until a 95% confidence interval (p. 489). tdbtorture: 3 lock types x 3 contention levels, one number each (p. 495) |
| Main method | Lock state lives in a shared memory word changed with atomic instructions; the kernel is entered only on contention, to sleep (FUTEX_WAIT) or wake (FUTEX_WAKE) on that address |
| Evaluation (metric, baseline) | Throughput (loop iterations), % efficiency vs no locking, coefficient of variance of per-task throughput (fairness), completion time; baseline = System V semaphores (`sysv`) and fcntl locks |
| Main finding (one line, with number) | With no contention, user-level locks keep 84.6–87.9% of lock-free speed vs 25.1% for sysv (p. 489); in TDB, futexes finish the high-contention test in 593 s vs 1003.69 s for fcntl (p. 495) |

## Section-by-section notes

### Abstract (p. 479)

- Fast user-level locking replaces heavy kernel locks (fcntl, System V semaphores).
- Processes share lock state through shared memory and atomic operations.
- "Kernel involvement is only necessary when there is contention on a lock" (p. 479). This one sentence is the basis of everything our blueprints can and cannot see.

### 1. Introduction (pp. 479–480)

- Motivation: enterprise apps (databases, app servers) are multi-process or multi-threaded and share state, for example database I/O buffers (p. 479–480).
- Old way: System V IPC and `flock()`. Each lock operation is a system call. With low contention, the syscall cost dominates (p. 480).
- User-level locks: the lock word is in shared memory; only the contended case enters the kernel (p. 480).
- The futex has two parts: a user library and a kernel service merged in Linux 2.5.7 (p. 480).

### 2. Requirements (pp. 480–482)

- **Fairness policies** (p. 480–481):
  - *Fair*: lock given to the longest waiter. Costs context switches and causes the **convoy problem** (everyone moves at the speed of the slowest).
  - *Random fairness*: wake all waiters on release and let them race. Causes the **thundering herd problem** (p. 481).
  - *Greedy / convoy avoidance (ca-locking)*: mark lock free on release, wake one waiter; the releaser can grab it again at once. Fast, but can **starve** others (p. 481).
- **Waiting choices**: (a) block in the kernel, (b) yield and retry, (c) spin and burn CPU (p. 481). Spin-then-block is also required.
- **Two performance goals**: avoid syscalls ("several hundred instructions") and avoid context switches (TLB cost) (p. 481).
- The uncontended path must not enter the kernel at all. The contended path does a syscall to block (p. 481).
- The lock word sits in memory from `shmat()` or `mmap()`, so it can have different virtual addresses in different processes (p. 481).
- **Global lock identity** = [B, O]: the backing memory object and offset (p. 482). Anonymous memory works only between threads of one process; shm and mapped files work across processes (p. 482).
- The word update and the syscall are not atomic together, so the kernel must handle the race "to avoid deadlock and inproper functioning" (p. 482).
- **Dead locks (owner died)**: if a process dies holding a lock, nobody can know. "There are no convenient means for the kernel or for the other processes to determine which locks are currently held by a particular process" (p. 482). The authors say they have not solved this (p. 482).

### 3. History and implementations (pp. 482–488)

- Generic `ulock_t` with one status word. `usema_down` does an atomic decrement in user space; only if contended does it call `sys_ulock_wait`. `usema_up` likewise calls `sys_ulock_wakeup` only if there are waiters (p. 483).
- Counter meaning: positive = available count; 0 or less = busy; a negative value can mean the number of waiters in the kernel (p. 483).
- Race: a wakeup can arrive before the waiter has enqueued (p. 483).
- Early design: explicit kernel object with a security signature as the handle. Rejected: needs allocation and a stored handle, and the key could be guessed (p. 483).
- **ulocks** (Franke's earlier prototype): fair and convoy-avoidance semaphores, plus rwlocks with two kernel wait queues. Premature wakeups handled with kernel semaphores initialised to 0 (pp. 483–484). rwlock word = 1 bit write-locked, 15 bits writers waiting, 16 bits readers (p. 484). Needs compare-and-exchange (missing on old 386) and two hash tables plus a vma scan; judged "too heavy" (p. 484).

#### 3.1 Futexes (p. 484)

- In early 2002, several independent implementations were merged into a minimal version for 2.5.7 (p. 484).
- Key points: futex identity = `struct page` pointer + offset, page pinned while sleeping; the waiter record is on the sleeping process's kernel stack, chained into a hash table; the name "futex" = fast userspace mutex (p. 484).

#### 3.1.1 The 2.5.7 implementation (pp. 485–486)

- One syscall `sys_futex(struct futex *, int op)`, ops FUTEX_UP and FUTEX_DOWN; file `kernel/futex.c`, 140 code lines, 233 total (p. 485).
- FUTEX_DOWN: check alignment, pin page, hash (page, offset), mark process INTERRUPTIBLE, add `futex_q` to the tail of the bucket (FIFO), try atomic decrement; if not obtained, check signals then `schedule()` and loop (p. 485).
- FUTEX_UP: set the counter to 1, wake the first waiter (pp. 485–486).
- No limit on futex count; one futex user cannot starve others of kernel resources, since at most one page per process is pinned (p. 486).

#### 3.1.2 Read-write locks (p. 486)

- Paul Mackerras's **furwocks**: rwlocks built in user space from two futexes and a count. Any kernel rwlock must beat this to be added (p. 486).

#### 3.1.3 Problems with 2.5.7 (pp. 486–487)

- Could not do `pthread_cond_timedwait` (no timeout), `pthread_cond_broadcast` (wake all), N:M threading (async notice), and starvation when a process drops and re-takes the lock at once (p. 486).
- New design (the one that lasted): the kernel checks the expected value. Syscall gains `int val` and `struct timespec *reltime` (p. 487).
- **FUTEX_WAIT**: set INTERRUPTIBLE, enqueue, read futex value; if it is not `val`, return EWOULDBLOCK; else sleep until woken, timeout (ETIMEDOUT) or signal (EINTR); if already dequeued, return 0 (p. 487).
- **FUTEX_WAKE**: does not touch the value; wakes up to `val` waiters and returns the number woken (p. 487).
- **FUTEX_AWAIT**: proposed async variant, not settled (p. 487).
- Cost: "only slightly slower" than the old one; footnote 6 gives about 1.5% slower on low-contention and 3.5% on high-contention tdbtorture (p. 487). Reason: the lock claim moves to user space after return, so each retry costs one more syscall (p. 487).
- Gain: all POSIX locks, single-word rwlocks and FIFO wakeup can now live in the user library (pp. 487–488). Kernel code is again 233 lines (p. 488).

#### 3.1.4 FIFO queueing (p. 488)

- Naive "up": set to 1, and if the old value was negative call `sys_futex` to wake. Between these two steps another process can take the lock without entering the kernel; the woken one fails and sleeps again (p. 488).
- So a thread that does `futex_up(); futex_down();` to "give way" always wins it back (p. 488).
- Fix: `futex_up_fair()` sets the word to a large negative "passed" value, so the lock is handed straight to the woken waiter (p. 488).

### 4. Performance evaluation (pp. 488–492)

#### 4.1 Microbenchmark: UlockFlex (pp. 488–491)

- Tasks (threads or processes) loop: take lock, work `lht`, release, work `nlht`. Both drawn uniform in [0.5, 1.5] x mean (p. 488). Reports total throughput and coefficient of variance of per-task throughput (fairness) (p. 488). Lock data is checked for integrity (p. 488).
- 9 primitives: futex_fair, futex, ulocks_fair, ulocks, each with and without 3 µs spin, plus sysv (p. 489).
- Hardware: dual Pentium-III 500 MHz, 256 MB (p. 489).
- Base cost, 1 task, nlht = lht = 0: sysv 25.1% efficient; user locks 84.6–87.9% (p. 489). With nlht + lht = 10 µs: sysv 82.2%, user locks 98.9–99.1% (p. 489).
- 2 tasks, 2 locks: sysv drops to 18.3% (a "hot lock in the kernel"); scaling factor 1.99–2.02 for user locks vs 1.51 for sysv (p. 489).
- Contention configs (nlht, lht) with total 10 µs: (0,10) high to (9,1) low (p. 489). Contention measured in a separate run with fair ulocks (p. 489).
- 2 tasks: contention 100%, 97.8%, 41.7%, 13.1% for the four configs; Figures 2–5 all above 99.8% (p. 490).
- Qualitative result: fair ulocks usually beat fair futexes; fair futexes are worse than sysv under high contention and only win at high task counts; spin helps only at low contention; regular (ca) futexes and ulocks always beat sysv; futexes beat ulocks at (7,3) and (9,1) (pp. 489–490).
- rwlocks (Figure 6): furwocks beat shared ulocks except at 100% reads, where ulocks win by about 2–3% (p. 491).
- Global fairness (coeff): sysv usually below 0.01, but 9.1 at 1000 tasks because "tasks did not all properly get started" (p. 491). Fair futexes and fair ulocks below 0.01 at 2–4 tasks; ulocks reach 1.10 at 100/1000 tasks while futexes stay low (p. 491). Furwocks and shared ulocks below 0.16, 0.45 at 100 tasks; mean 0.068 vs 0.054 (p. 491).
- Local fairness, 100 tasks, (9,1): kernel lock and fair futexes: 99.99% never re-took the lock in a row. Fair ulocks 92.1% (3.6% twice, 0.4% three times, max 1034). Futexes 79.0% / 21.0% / max 575; ulocks 82.4% / 17.54% / max 751 (p. 491). The authors admit this "fails to shed more light on why futexes are so much better than ulocks" (p. 491).

#### 4.2 TDB torture (p. 492)

- TDB (Samba's small database) normally uses fcntl locks; replaced with futexes in the mapped file, plus a "spin then yield" variant (1000 tries then `yield()`) (p. 492).
- tdbtorture: 6 processes x 200000 random operations. High contention = 1 hash chain (2 locks); low = 4096 chains; none = 1 process (p. 492). Hardware: 2-processor 350 MHz Pentium II (p. 492).
- fcntl does worse at low contention than at high, maybe because the kernel tracks more locks (p. 492).
- The change from fcntl to futex took "no longer than five minutes" (p. 492).

### 5. Current and future directions (pp. 492–493)

- Async wait (AFUTEX_WAIT) for NGPT's M:N threading: a waitobj must be allocated dynamically, which risks leaks on abnormal exit and denial of service (p. 492).
- Options: one `/dev/futex` fd per waitobj (limits DoS by fd limit, but pollutes fd space) or one fd with many waitobjs (needs a tuning knob). Undecided (p. 493).
- Priorities: the implementation is "strictly FIFO order"; a priority argument could be added if useful (p. 493).

### 6. Conclusion (p. 493)

- Claims futexes give "significant performance advantages over standard System V IPC semaphores in all cases studies" (p. 493). This overstates Table 1, where fair futexes lose to sysv in many low-task cases (see weaknesses).

### 7. Acknowledgements and References (pp. 493–494)

- Thanks Drepper (glibc/POSIX), Mackerras (furwocks), Waechtler and Abt (p. 493). 11 references; four are mailing-list Message-IDs (p. 494).

## Tables and figures explained

All figures and tables were viewed as page images.

- **Figures 1–5 (pp. 490–491)**: bar charts, throughput (x10^4 loop iterations, over a 10 s run) for 9 lock types at 4 configs; 2, 3, 4, 100, 1000 tasks on one lock. What they mean:
  - Fig. 1 (2 tasks): everything is close at (0,10), about 4.5–6.3 x10^4. At (9,1) the best (futex(spin,3), ulocks_fair(spin,3)) are about 16 x10^4 vs sysv about 11 x10^4. So at low contention a user lock is roughly 1.4x faster.
  - Figs. 2–3 (3–4 tasks): sysv stays around 6–12 x10^4 and beats the fair futexes at (7,3) and (9,1). Regular futex is best, about 16 x10^4 at (9,1).
  - Figs. 4–5 (100 and 1000 tasks): sysv collapses to about 1–2 x10^4 (100 tasks) and near zero (1000 tasks), while regular futexes stay about 9–16 x10^4. This collapse is why the percentages in Tables 1–2 get huge.
- **Figure 6 (p. 491)**: throughput (x10^5) vs read share 0–100%. All lines sit around 0.6–0.9 x10^5 up to 80% reads, then jump to about 1.7 x10^5 at 100% reads. Furwocks (solid) are above ulocks (dashed) for each task count. Meaning: rwlocks only pay off when almost all accesses are reads.
- **Table 1 (p. 494)**: % throughput gain of *fair* locks over sysv. Negative at 2–4 tasks under high contention: e.g. fair futex -15.5% (2 tasks, (0,10)) and down to -43.6% (4 tasks, (9,1)). At 100 tasks +172% to +496%; at 1000 tasks +1787% to +4394%. Meaning: fair handoff costs a context switch per release, so with few tasks it is slower than a kernel semaphore; with many tasks sysv itself breaks down, so the big numbers are mostly "sysv got very bad", not "futex got very good".
- **Table 2 (p. 495)**: % gain of *regular (ca)* locks over sysv. All positive: 7.6% to 130.5% at 2–4 tasks; up to 11869.9% at 1000 tasks. Meaning: giving up fairness (letting the releaser re-grab) is what makes futexes fast under contention.
- **Table 3 (p. 495)**: tdbtorture completion time (s). High contention: fcntl 1003.69, spin 751.18, futex 593.00 (futex takes about 59% of fcntl time). Low: fcntl 1482.08, spin 431.42, futex 111.45 (futex about 13x faster). None: 76.4, 67.6, 41.5 (futex about 1.8x faster). Meaning: the biggest gain is when contention is low, because then futexes never enter the kernel. One run per cell, no spread shown.

## Key findings to cite (with page numbers)

- Kernel is entered only on contention; uncontended lock/unlock are pure user-space atomic operations (pp. 479, 481).
- A contended waiter calls FUTEX_WAIT, is set INTERRUPTIBLE and sleeps; the releaser calls FUTEX_WAKE, which returns the number of tasks woken (p. 487).
- FUTEX_WAIT returns EWOULDBLOCK if the word changed, ETIMEDOUT on timeout, EINTR on signal (p. 487).
- The kernel cannot tell which locks a process holds (p. 482).
- A lock released with the naive "up" can be re-taken by the releaser before the woken waiter runs; the waiter fails and sleeps again (p. 488).
- Uncontended efficiency: sysv 25.1% vs user-level 84.6–87.9% (p. 489).
- Fair futexes can be up to 43.6% slower than sysv at 4 tasks (p. 494); regular futexes are always faster than sysv (p. 495).
- TDB high contention: futex 593 s vs fcntl 1003.69 s; low contention: 111.45 s vs 1482.08 s (p. 495).
- The value-checking FUTEX_WAIT/WAKE design costs about 1.5% (low contention) to 3.5% (high contention) vs the first design (p. 487, footnote 6).

## Quotable sentences

> "Kernel involvement is only necessary when there is contention on a lock, in order to perform queueing and scheduling functions." (p. 479)

> "There are no convenient means for the kernel or for the other processes to determine which locks are currently held by a particular process, as lock acquisition can be achieved through user memory manipulation." (p. 482)

> "the futex is merely a memory location like any other until the sys_futex syscall is entered" (p. 486)

> "this analysis fails to shed more light on why futexes are so much better than ulocks." (p. 491)

## Methodology weaknesses and things glossed over

- **Old, small hardware**: dual Pentium-III 500 MHz and dual Pentium II 350 MHz (pp. 489, 492). Context-switch and syscall costs today are very different. Numbers are not transferable; only the mechanism is.
- **Different machines for the two benchmarks** (pp. 489, 492). Not explained.
- **Conclusion overclaims**: "in all cases studies" (p. 493) conflicts with the negative values in Table 1 (p. 494).
- **Huge percentages come from a collapsing baseline**: at 100/1000 tasks sysv nearly stops (Figs. 4–5). The 1000-task sysv run also had tasks that "did not all properly get started" (p. 491), so those comparisons are not clean.
- **Throughput only**: no lock wait time, no latency distribution, no tail. For RCA work the wait time is what matters.
- **Contention measured with a different lock type** (fair ulocks, separate run) (p. 489), so the contention level for each futex bar is assumed, not measured.
- **TDB table has single numbers** with no repeats or spread (p. 495).
- **No explanation** of why futexes beat ulocks (authors admit it, p. 491).
- **Owner-died locks unsolved** (p. 482).
- **A leftover "?"** after "passing the expected value into the kernel for checking" (p. 487) looks like a broken reference.
- **The API is the 2002 one.** Modern Linux futexes have more ops and flags (private futexes, priority inheritance, requeue, robust lists, futex_waitv). This paper does not describe them. Anything a blueprint uses beyond FUTEX_WAIT/FUTEX_WAKE needs a newer source (the `futex(2)` man page or Drepper's "Futexes Are Tricky").

## Open questions the paper leaves

- How to find the owner of a contended lock from outside? (p. 482) Our traces could partly answer it: the thread whose FUTEX_WAKE on the same address wakes the waiter is the last releaser. That gives a waker-to-waiter chain, but not who holds the lock right now.
- How does contention look in terms of wait time, not throughput? Our kernel traces give futex wait durations directly; yes, our data could show it.
- When does fairness (convoys) vs greed (starvation) hurt real services? Our lock-contention runs could show the per-thread spread of wait time, but we do not vary the lock policy, so only partly.

## How we can use it

- **Related-work sentence (draft):** "Linux user-level locks are built on futexes, which keep the lock word in user memory and enter the kernel only when a thread must sleep or wake a waiter (Franke et al., 2002). Lock contention and lock-order deadlocks therefore become visible in a kernel trace only as futex wait and wake system calls and the scheduler events around them."
- **Method to borrow (what a blueprint should check, based on this paper's mechanism):**
  - `syscall_entry_futex` / `syscall_exit_futex` (LTTng syscall events): read the op (FUTEX_WAIT vs FUTEX_WAKE), the user address `uaddr`, `val`, timeout, and the return value. Group waits by (pid, uaddr) for threads of one process. Wait duration = exit time minus entry time (pp. 485, 487).
  - Return codes: 0 = woken; EAGAIN/EWOULDBLOCK = value changed before sleeping (a lost race, normal under contention); ETIMEDOUT = timed wait expired (e.g. `pthread_cond_timedwait`, lock timeouts); EINTR = signal (p. 487).
  - FUTEX_WAKE return = number of tasks woken (p. 487). Many WAKE calls returning 0 means no waiter at that moment; large values point to broadcast or thundering herd (p. 481).
  - `sched_switch` with prev_state = S (INTERRUPTIBLE) right after a FUTEX_WAIT entry: the thread is blocked on a lock (pp. 485, 487). `sched_waking`/`sched_wakeup` of that thread, caused by a thread inside FUTEX_WAKE on the same uaddr, gives the waker-to-waiter edge.
  - **Lock contention signature**: many threads in FUTEX_WAIT on the same uaddr, long summed wait time, the same few wakers, frequent EAGAIN retries, and repeated wake-then-wait-again cycles (the "woken one fails and sleeps again" case, p. 488). Context-switch rate rises (p. 481). CPU may stay low because waiters sleep.
  - **Deadlock signature**: two or more threads enter FUTEX_WAIT with no timeout and never exit before the end of the trace; no FUTEX_WAKE on their uaddrs follows; they stay in state S; their CPU time goes to zero while the process is still alive. A lock-order deadlock looks like a cycle only if we can tie each address to its holder, which the kernel cannot (p. 482). The blueprint can show "N threads stuck forever on K addresses with no waker", and must treat the cycle itself as an inference, not an observation.
  - **Spin-then-block or spin-then-yield** locks (pp. 481, 492): with spinning, contention shows as CPU burn and `sched_yield` syscalls, with few or no futex calls. A blueprint that only counts futex waits will miss this.
  - **Process-shared locks**: the same lock can have different virtual addresses in different processes (pp. 481–482). Grouping by uaddr is only safe inside one process. Cross-process locks (shm, mmap'd files like TDB) need the mapping to match them.
- **Compare with our results:** Their Table 3 shows the largest effect at low contention, because then no syscalls happen at all. Our tools see nothing in that regime. This matches our expectation that light contention is invisible in our traces.
- **Weakness or reviewer comment of ours it helps fix:** Supports the limits section of the deadlock and lock-contention blueprints: uncontended locking leaves no kernel trace, and lock ownership is not visible in kernel events. Plan ids: none known (to verify against PLAN.md).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link through mechanism, not method. The paper defines what a kernel trace can observe about user-level locks: only the contended path (FUTEX_WAIT sleep, FUTEX_WAKE wakeup, the scheduler switches around them) (pp. 479, 481, 487). It also states that lock ownership is not known to the kernel (p. 482). These two facts set the ceiling for our futex-based lock-contention and deadlock blueprints. There is no tracing, RCA or LLM content in the paper.

## To verify

- First page number 479: inferred from p. 480 on the second page; the first page has no printed number.
- Proceedings volume/editor fields: not printed in this PDF; left empty.
- Whether the "?" on p. 487 is a broken citation in the original proceedings.
- Modern futex details used in the "Method to borrow" list (EAGAIN as the modern name for EWOULDBLOCK, LTTng event field names, prev_state codes) come from outside this paper; check against the `futex(2)` man page and our LTTng traces.

## Terms

- futex: a "fast userspace mutex"; a lock word in user memory plus a kernel call used only when a thread must sleep or wake another.
- FUTEX_WAIT: futex operation that puts the caller to sleep if the lock word still has the expected value.
- FUTEX_WAKE: futex operation that wakes up to N threads sleeping on a futex address and returns how many it woke.
- uncontended lock: a lock taken when nobody else holds or wants it; with futexes it never enters the kernel.
- convoy problem: with strict first-come-first-served locks, all waiting threads move at the speed of the slowest one.
- thundering herd: waking all waiters at once so they all race for one lock and most go back to sleep.
- starvation: a thread waits a very long time because others keep getting the lock first.
- furwock: a reader-writer lock built in user space from two futexes and a counter.
- System V semaphore: an older kernel lock where every lock and unlock is a system call.
- fcntl lock: a file-region lock managed fully by the kernel; TDB used it before futexes.
- spin lock: a lock where the waiter loops on the CPU checking the lock instead of sleeping.
- coefficient of variance: standard deviation divided by mean; here a high value means some tasks got much less throughput (unfair).
- INTERRUPTIBLE sleep (state S): a sleeping thread that a signal can wake; the state a futex waiter is in.
