# Priority Inheritance Protocols: An Approach to Real-Time Synchronization (Sha, Rajkumar, Lehoczky, 1990)

Paper id: P-034. Mechanism reference for blueprint 11 `priority_inversion`.

## Citation

- **APA:** Sha, L., Rajkumar, R., & Lehoczky, J. P. (1990). Priority inheritance protocols: An approach to real-time synchronization. *IEEE Transactions on Computers*, 39(9), 1175-1185.
- **In-text:** (Sha et al., 1990)
- **PDF:** `research-docs/papers/blueprint-references/8 priority-inversion-nice (priority_inversion)/Priority Inheritance Protocols- An Approach to Real-Time Synchronization.pdf`
- **Version:** Published journal version (IEEE Xplore scan, header "IEEE TRANSACTIONS ON COMPUTERS, VOL. 39, NO. 9, SEPTEMBER 1990", first page 1175, last page 1185). Manuscript received December 1, 1987; revised May 1, 1988 (p. 1175). An earlier CMU tech report with the same title exists (1987, ref [13], p. 1185). Page numbers below are the journal page numbers (1175-1185); PDF page = journal page minus 1174.
- **Cite key:** sha1990priority

First author and year confirmed from the paper: L. Sha is listed first in the footnote (p. 1175) and in the running head "SHA et al." (p. 1177); year 1990 (p. 1175).

```bibtex
@article{sha1990priority,
  author  = {Sha, Lui and Rajkumar, Ragunathan and Lehoczky, John P.},
  title   = {Priority Inheritance Protocols: An Approach to Real-Time Synchronization},
  journal = {IEEE Transactions on Computers},
  year    = {1990},
  volume  = {39},
  number  = {9},
  pages   = {1175--1185},
  doi     = {}
}
```

DOI is not printed in the PDF. To verify (likely 10.1109/12.57058, but not checked).

## Why it matters for our paper (2-4 lines)

This is the classic source that defines priority inversion and names the fix (priority inheritance). Blueprint 11's "Background" and "Mechanism" parts should cite it for the definition of the H/M/L pattern and for the claim that the waiter's delay is unbounded without inheritance. Use it in the method section (blueprint mechanism) and in related work (mechanism references). It has no data, no traces and no evaluation. It is pure theory for a uniprocessor with fixed priorities.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Theory (protocol definitions, lemmas, theorems, worked examples) |
| Data source | None. Hand-made examples (Examples 1-4) and two timeline figures |
| Scope (country, system, domain) | Hard real-time systems, uniprocessor, priority-driven preemptive scheduling, binary semaphores (also monitors, Ada rendezvous) |
| Period | Written 1987-1988, published 1990 |
| Sample size (N, unit) | Not applicable. Worked examples have 3 jobs/tasks |
| Main method | Define two protocols (basic priority inheritance, priority ceiling); prove blocking bounds; extend rate-monotonic schedulability tests with a blocking term B_i |
| Evaluation (metric, baseline) | Proofs only. Worst-case blocking time compared between plain semaphores (unbounded), basic inheritance (up to min(n, m) critical sections), ceiling protocol (one critical section) |
| Main finding (one line, with number) | Under the priority ceiling protocol a job is blocked for at most the duration of one critical section of a lower priority job, and deadlocks cannot form (p. 1175, Theorem 10 p. 1181, Theorem 12 p. 1182) |

## Section-by-section notes

### Abstract (p. 1175)

- Plain semaphores, monitors or the Ada rendezvous can cause "uncontrolled priority inversion": a high priority job is blocked by lower priority jobs "for an indefinite period of time" (p. 1175).
- Two protocols: basic priority inheritance and the priority ceiling protocol. Both solve the uncontrolled inversion. The ceiling protocol bounds worst-case blocking to one critical section of a lower priority task and prevents deadlock. They also give sufficient schedulability conditions (p. 1175).

### I. Introduction (p. 1175)

- Context: scheduling jobs with hard deadlines. Mok showed that deciding schedulability of periodic processes that use semaphores is NP-hard (p. 1175).
- Other approaches: Mok's kernelized monitor (no preemption inside critical sections; good only for short critical sections), and heuristic schedulers by Zhao, Ramamritham and Stankovic (p. 1175).
- This paper works in priority-driven preemptive scheduling (as supported by Ada). Protocols are defined for a uniprocessor and binary semaphores (p. 1175).

### II. The Priority Inversion Problem (pp. 1175-1177)

- Definition: "Priority inversion is the phenomenon where a higher priority job is blocked by lower priority jobs" (p. 1175). Some blocking is unavoidable to keep shared data consistent. Long blocking can make deadlines miss "even at a low level of resource utilization" (p. 1176).
- **Example 1 (p. 1176), the core mechanism for blueprint 11.** J1 (high), J2 (middle), J3 (low). J1 and J3 share semaphore S. J3 locks S. J1 arrives, preempts J3, then blocks on S. Now the middle job J2 preempts J3. J1 stays blocked until J2 "and any other pending intermediate jobs are completed". "The blocking period in Example 1 can be arbitrarily long" (p. 1176). Key point: the middle job does not touch the lock at all. It only takes the CPU from the holder.
- Simple fixes and their costs (p. 1176):
  - Make critical sections non-preemptible: fine only for very short sections, because a high job that does not need the lock is then blocked too.
  - Run the monitor/server above all its callers (Lampson and Redell's suggestion for monitors): a low job can then block unrelated high jobs.
- Assumptions (p. 1176): a job does not suspend itself (no I/O) while it runs; critical sections are properly nested; a job releases all locks before it ends; fixed priority per task; FCFS among equal priorities. Waiting for higher or equal priority jobs is not called "blocking".
- Notation (p. 1176): J_i job, P_i priority, T_i period, S_i semaphore, P(S)/V(S) lock/unlock, z_i,j the j-th critical section of J_i, d_i,j its duration. beta_i,j is the set of critical sections of lower job J_j that can block J_i; beta*_i is the set of the longest (outermost) of these (p. 1177).

### III. The Basic Priority Inheritance Protocol (pp. 1177-1178)

- Idea: when J blocks higher jobs, it runs its critical section at the highest priority of the jobs it blocks, then drops back on exit (p. 1177). Applied to Example 1: J3 runs at J1's priority, so J2 cannot preempt it (p. 1177).
- Definition rules (p. 1177): (1) highest-priority ready job runs; a lock request on a held semaphore blocks. (2) A job uses its own priority unless it blocks higher jobs; then it inherits P_H, the highest priority of the jobs it blocks. (3) Inheritance is transitive: if J3 blocks J2 and J2 blocks J1, J3 inherits J1's priority. Inheritance and its undo must be atomic. (4) A job preempts another only if its priority beats the other's current (inherited or assigned) priority.
- Two kinds of blocking (p. 1177): **direct blocking** (the high job asks for a held lock) and **push-through blocking** (a middle job is delayed because a low job has inherited a high priority). Push-through is the intended cost of the fix.
- Properties (deadlock assumed prevented by other means, p. 1177):
  - Lemma 1: a lower job can block a higher job only while it is inside a critical section that can block it (p. 1177).
  - Lemma 2: a lower job can block a higher job for at most one critical section, however many semaphores they share (p. 1177).
  - Theorem 3: with n lower jobs, blocking is at most one critical section per lower job (p. 1178).
  - Lemma 4: a semaphore can cause push-through blocking to J only if it is used by a job below J and by a job that has or can inherit priority at or above J (p. 1178).
  - Theorem 6: with m semaphores that can block J, J is blocked at most m times (p. 1178). So the bound is min(n, m) critical sections (stated on p. 1181).
- Two remaining problems (p. 1178): (a) the basic protocol does not prevent **deadlock** (example with J1, J2 locking S1 and S2 in opposite order); (b) **chained blocking**: J1 needs S1 then S2, held by J3 and J2; J1 waits for two critical sections in a row.

### IV. The Priority Ceiling Protocol (pp. 1178-1182)

- Overview (p. 1178): each semaphore gets a **priority ceiling** = the priority of the highest-priority task that may use it. A job may start a new critical section only if its priority is higher than the ceilings of all semaphores currently locked by other jobs.
- Example 2 and Fig. 1 (pp. 1178-1179): J1 is refused S1 at t2 even though S1 is free, because J2 holds S2 whose ceiling equals P1. This refusal prevents the J1/J2 deadlock. J0 (above all ceilings) never blocks. J1 is blocked in two disjoint intervals [t2,t3] and [t4,t6] that are parts of one critical section of J2 (p. 1179).
- Example 3 (p. 1179): the chained blocking case from Section III. Now J1 waits only for J3's single critical section z3,1.
- Definition (p. 1180): same as basic protocol plus the ceiling test against S*, the locked semaphore with the highest ceiling held by other jobs. Footnote 4: a lock request on an already held semaphore always fails the test (p. 1180).
- Example 4 and Fig. 2 (pp. 1180-1181): shows a new, third kind of blocking, **ceiling blocking**: at t5, J0 asks for free S0 but is refused because J2 holds S1 with ceiling P0 (p. 1181). J2 then inherits P0. The authors say ceiling blocking is "pessimistic" and "sometimes create[s] unnecessary blocking" (p. 1181).
- Bound comparison (p. 1181): basic protocol, at most min(n, m) critical sections; ceiling protocol, at most "one longest subcritical section".
- Properties (pp. 1181-1182):
  - Lemma 7: J can be blocked only if its priority is not above the highest ceiling of semaphores held by lower jobs when J starts (p. 1181).
  - Lemma 8: a preempted lower job cannot inherit a priority at or above the preemptor's until the preemptor completes (p. 1181).
  - Lemma 9: the ceiling protocol prevents **transitive blocking** (J blocked by Ji, which is blocked by Jj) (p. 1181).
  - Theorem 10: the ceiling protocol prevents deadlocks (p. 1181). Remark: programmers can then nest locks in any order, as long as a job does not deadlock with itself (p. 1182).
  - Lemma 11 and Theorem 12: J is blocked for at most one element of beta*_i (p. 1182).
  - Corollary 13: if a job suspends itself n times (e.g. for I/O), it can be blocked by at most n + 1 critical sections (p. 1182).

### V. Schedulability Analysis (pp. 1182-1183)

- Model (p. 1182): periodic tasks, deterministic execution times, no synchronization with external events, rate-monotonic priorities (shorter period = higher priority).
- Theorem 14 (Liu and Layland): n independent tasks always meet deadlines if sum C_i/T_i <= n(2^(1/n) - 1) (p. 1182).
- Theorem 15 (Lehoczky, Sha, Ding): exact test over scheduling points (p. 1182).
- Theorem 16 (p. 1183): add a blocking term. For every i, C_1/T_1 + ... + C_i/T_i + B_i/T_i <= i(2^(1/i) - 1). B_i = worst-case blocking from lower tasks = the longest element of beta*_i. The proof treats blocking as extra execution time (C_i + B_i).
- Harmonic example (p. 1183): tau1 (1, 2), tau2 (1, 4), tau3 (2, 8), B1 = B2 = 1. Bound is 100% for harmonic tasks; each check equals exactly 1, so all deadlines are met with zero slack.
- Corollary 17 (p. 1183): a single simpler test that uses max(B_1/T_1, ..., B_(n-1)/T_(n-1)).
- Theorem 18 (p. 1183): the exact test of Theorem 15 with B_i added; it becomes sufficient only, not exact.
- Worked example (p. 1183): see "Tables and figures explained".

### VI. Applications of the Protocol and Future Work (pp. 1183-1184)

- Implementation, basic protocol (p. 1183): priority-ordered queue of blocked jobs per semaphore, and atomic Lock_Semaphore / Release_Semaphore system calls that also do the inheritance.
- Implementation, ceiling protocol (pp. 1183-1184): no per-semaphore queues; one priority-ordered Job_Q, plus S_List of locked semaphores ordered by ceiling. Each semaphore records its holder and ceiling. Lock_Semaphore can detect self-deadlock by comparing requester and holder (p. 1184).
- Monitors: a job in a monitor inherits the priority of higher jobs waiting on it; ceiling rule applies per monitor (p. 1184). Ada tasking is out of scope (p. 1184).
- Future work (p. 1184): the ceiling protocol is suboptimal. Two sketches: the **priority limit protocol** (adds a "priority floor"; removes the ceiling blocking of Example 4 at t5 but does not improve worst case) and the **job conflict protocol** (suggested by Ramamritham; better but still suboptimal). Open goal: an optimal priority inheritance protocol (p. 1184).

### VII. Conclusion (p. 1184)

- Restates: plain primitives cause uncontrolled inversion; both protocols fix it on a uniprocessor; the ceiling protocol prevents deadlock and limits blocking to one critical section; sufficient rate-monotonic tests are given (p. 1184).

### Acknowledgment, references, biographies (pp. 1184-1185)

- 15 references. Lampson and Redell [2] first discussed priority inversion for monitors (p. 1176). Biographies only; no extra content.

## Tables and figures explained

All figures and equations were viewed as page images (journal pp. 1179, 1180, 1182, 1183).

- **Fig. 1 (p. 1179), Example 2 timeline.** Three rows J0, J1, J2; shaded boxes are critical sections on S0, S1, S2. What it shows: J1 is "blocked by J2 (attempt to lock S1)" even though S1 is free, because J2 holds S2. J0 runs its S0 section without delay. Meaning: under the ceiling protocol the waiter can be blocked on a lock nobody holds. In a trace, this looks like a wait whose cause is a different lock than the one requested. Linux futexes do not implement ceilings by default, so we do not expect this pattern in our runs.
- **Fig. 2 (p. 1180), Example 4 timeline.** J0 is "blocked by J2 (attempt to lock S0)" at t5, J1 is "blocked by J2 (attempt to lock S2)" at t2. J2's critical sections are drawn split by the preemptions. Meaning: one low-priority holder (J2) can be the blocker of two different higher jobs, and the blocking for each is still bounded by one of J2's critical sections.
- **Worked schedulability example (p. 1183), not a numbered table.** tau1: C=40, T=100, B=20, U=0.4. tau2: C=40, T=150, B=30, U=0.267. tau3: C=100, T=350, B=0, U=0.286. Total utilization ignoring blocking is 0.952 (p. 1183); the simple bound of Theorem 16 is far below that (for 3 tasks, 3(2^(1/3) - 1) is about 0.78), so the simple test cannot say yes. The exact-style Theorem 18 checks pass: tau1, 40 + 20 <= 100; tau2, 2C1 + C2 + B2 = 120 + 30 = 150, so it meets its deadline exactly at 150 in the worst phasing; tau3, 3C1 + 2C2 + C3 = 120 + 80 + 100 = 300, deadline met exactly at 300 (p. 1183). Meaning: with bounded blocking, a 95% loaded processor can still be proven to meet every deadline, but with zero slack for tau2. The blocking term B is what costs the slack: 30 of tau2's 150 units is pure waiting on tau3.

## Key findings to cite (with page numbers)

- Without a protocol, a high priority job blocked by a low one can be delayed by any number of middle jobs; "The blocking period in Example 1 can be arbitrarily long" (p. 1176).
- Basic priority inheritance bounds blocking to at most min(n, m) critical sections (n lower jobs, m semaphores) (Theorems 3 and 6, p. 1178; summary p. 1181).
- Basic inheritance does not prevent deadlock and allows chained blocking (p. 1178).
- The priority ceiling protocol bounds blocking to one critical section of a lower priority job (Theorem 12, p. 1182) and prevents deadlock (Theorem 10, p. 1181) and transitive blocking (Lemma 9, p. 1181).
- Three blocking types: direct, push-through (p. 1177) and ceiling blocking (p. 1181).
- A job that suspends itself n times can be blocked by up to n + 1 critical sections (Corollary 13, p. 1182).
- Worst-case blocking B_i enters schedulability as extra execution time (Theorem 16, p. 1183).

## Quotable sentences

> "Priority inversion is the phenomenon where a higher priority job is blocked by lower priority jobs." (p. 1175)

> "This is because job J3 can be preempted by the intermediate priority job J2. The blocking of J3, and hence that of J1, will continue until J2 and any other pending intermediate jobs are completed." (p. 1176)

> "Prolonged durations of blocking may lead to the missing of deadlines even at a low level of resource utilization." (pp. 1175-1176)

> "The basic idea of priority inheritance protocols is that when a job J blocks one or more higher priority jobs, it ignores its original priority assignment and executes its critical section at the highest priority level of all the jobs it blocks." (p. 1177)

> "Priority inheritance is transitive." (p. 1177)

## Methodology weaknesses and things glossed over

- **No measurement at all.** Everything is proofs and hand examples. There is no implementation cost, no overhead number, no real system. Section VI points to [13] for an implementation but gives no numbers (p. 1184).
- **Uniprocessor only** (p. 1175). Our hosts have 12+ CPUs. On a multiprocessor, the holder L can be starved only if the middle threads fill the CPUs L is allowed on (affinity, cgroup cpuset or quota). The paper's mechanism carries over only per CPU set.
- **Strict fixed priorities.** The paper assumes the highest-priority ready job always runs (p. 1176). Linux CFS/EEVDF with nice values is proportional share: a nice 19 thread still gets a small slice. So with nice values the inversion is a long but finite delay, not an indefinite one. Only SCHED_FIFO/RR match the paper's model. (This is from general Linux knowledge, not from the paper; to verify against our scheduler version.)
- **No self-suspension inside jobs** (p. 1176). Real holders do I/O, page faults and nested waits. Corollary 13 handles this only as a bound (n + 1), not as a cause analysis.
- **"Chained" means a different thing from our blueprint.** The paper's "chained blocking" is the waiter blocked by several lower jobs one after another on different semaphores (p. 1178). The paper's "transitive blocking" is the holder itself blocked by a third job (p. 1181). Blueprint 11's "chained inversion" (holder asleep on a second lock) is the paper's transitive case, not its chained case. Our wording could confuse a reviewer who knows this paper.
- **Ceiling protocol needs static knowledge** of which tasks use which semaphore (p. 1178). The paper does not discuss where this comes from in dynamic systems.
- Worked example tests are sufficient, not necessary (p. 1183); a set that fails them may still be schedulable.

## Open questions the paper leaves

- What is the real overhead of inheritance/ceiling on a running system? Not answered here. Our work does not measure it either.
- How does inversion behave on multiprocessors and under proportional-share (nice) scheduling? Our blueprint 11 runs (nice 19 holder, nice 0/-5 waiter on a 12-CPU host) are an empirical data point for the proportional-share case: RESULTS.md reports waits of 347-751 ms with the holder blocked 51-100% of the wait on a second lock. So in our runs the delay comes mostly from the transitive (second-lock) path, not from pure CPU starvation of the holder.
- An optimal priority inheritance protocol (p. 1184). Not our question.
- How to detect inversion after the fact from an execution record. The paper only prevents it. This is exactly what our blueprint does, so we can claim the diagnosis side.

## How we can use it

- **Related-work sentence (draft):** "Priority inversion, where a high-priority thread waits for a lock held by a low-priority thread that middle-priority threads keep off the CPU, was formalised by Sha et al. (1990), who showed the delay is unbounded without priority inheritance. Our blueprint 11 does not prevent it; it detects it after the fact from kernel scheduling and futex events."
- **Method to borrow:**
  - The H/M/L three-role model and the "blocked by" relation (p. 1176) as the blueprint's background.
  - The three blocking types (direct, push-through, ceiling) and transitive blocking as named sub-verdicts. Direct = the waiter's own futex wait. Transitive = our "chained" case.
  - Lemma 1 as a decision rule: a low job can only block a high one while it holds the lock (p. 1177). So the evidence window is the holder's critical section, i.e. the interval between the waiter's futex wait entry and the wake issued by the holder.
  - Their bound idea: blocking per wait should be about one critical section. A wait much longer than the holder's normal critical section is the inversion signature.
- **Kernel events and signals a blueprint should check (implied by the mechanism; the paper itself names no trace events, these are our mapping):**
  - `syscall_entry_futex` / `syscall_exit_futex` with `uaddr` and `op`: who waits on which lock address (FUTEX_WAIT / WAIT_BITSET) and who wakes it (FUTEX_WAKE). The waker on the same address is the holder (the paper's J_L).
  - Futex ops FUTEX_LOCK_PI / FUTEX_UNLOCK_PI: if present, the program already uses kernel priority inheritance (PTHREAD_PRIO_INHERIT), so classic unbounded inversion should not occur; a long wait then points elsewhere. (Linux detail, not from the paper; to verify on our traces.)
  - `sched_pi_setprio`: the kernel tracepoint that fires when a task's priority is boosted by inheritance. Its presence is direct proof that inheritance happened (the paper's rule 2). Check whether our kernel profile records it.
  - `sched_switch` (prev_tid, prev_prio, prev_state, next_tid, next_prio) for the holder during the wait: runnable-preempted (`prev_state` = R/R+) means CPU starvation by middle threads (Example 1); sleeping (S/D) means transitive blocking on another resource.
  - `sched_waking` / `sched_wakeup` to time when the holder became runnable and how long it waited for a CPU (wake-to-run latency).
  - The `next_tid` / `next_prio` of switches on the holder's CPU(s) during the wait: these are the middle-priority jobs (the paper's J2). Their priority should lie between waiter and holder.
  - `sched_migrate_task` and CPU affinity/cpuset: on multi-CPU hosts the holder is starved only if middle threads occupy its allowed CPUs.
  - Priorities: `prio` fields in sched events (120 + nice for normal tasks, lower for RT). The verdict needs waiter priority better than holder priority, and middle priority in between.
  - Duration of the holder's critical section in normal runs (wake-to-wake on the same `uaddr`) as the baseline for "one critical section" (Theorem 12 idea).
- **Compare with our results:** the paper predicts unbounded delay under strict priorities; our CFS/nice runs show bounded waits of hundreds of ms, consistent with proportional share giving the holder some CPU. Worth one sentence in the blueprint's limits.
- **Weakness or reviewer comment of ours it helps fix:** gives the blueprint a primary source for its mechanism (evidence-first rule). It also warns us to rename or define "chained inversion" so it matches the paper's "transitive blocking". No PLAN.md ids checked; to verify.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Real but indirect. The paper defines the mechanism blueprint 11 diagnoses, and its "blocked by" relation maps onto futex wait/wake pairs plus the holder's scheduling state in an LTTng kernel trace. It uses no tracing, no data and no diagnosis; it is about preventing inversion by protocol design, not detecting it.

## To verify

- DOI (not printed in the PDF; likely 10.1109/12.57058).
- That our LTTng kernel profile (kernel_profile.sh v5) records `sched_pi_setprio`, and whether any run uses FUTEX_LOCK_PI.
- Whether our Sock Shop host kernel scheduler (EEVDF on 6.x/7.x) is described correctly as proportional share for nice values in the blueprint text.
- PLAN.md reviewer-comment ids that this paper addresses.

## Terms

- Priority inversion: a high-priority task waits for a lower-priority one, usually because the low task holds a lock the high task needs.
- Uncontrolled (unbounded) priority inversion: the inversion where middle-priority tasks keep the lock holder off the CPU, so the high task's wait has no upper limit.
- Critical section: the code between taking a lock and releasing it, where shared data is changed.
- Binary semaphore: a lock with two states, free or held; P() takes it, V() releases it.
- Priority inheritance: the lock holder temporarily runs at the priority of the highest task waiting for its lock, so middle tasks cannot preempt it.
- Push-through blocking: a middle task is delayed because a low task has inherited a high priority; the price of priority inheritance.
- Direct blocking: a task asks for a lock that another task already holds.
- Transitive blocking: the lock holder is itself blocked by a third task, so the wait passes through a chain of tasks.
- Chained blocking: a task waits for several lower tasks in a row, one per lock it needs.
- Priority ceiling: the priority of the highest task that may ever use a given lock.
- Priority ceiling protocol: a task may take any lock only if its priority is above the ceilings of all locks held by other tasks; this prevents deadlock and limits blocking to one critical section.
- Ceiling blocking: a task is refused a free lock because another task holds a lock with a high ceiling.
- Rate-monotonic scheduling: fixed-priority scheduling where tasks with shorter periods get higher priority.
- Schedulability: whether a set of tasks can be proven to always meet its deadlines.
- Blocking term (B_i): the worst-case time a task can wait for lower-priority tasks, added to its execution time in the schedulability test.
- Futex: the Linux system call that puts a thread to sleep on a user-space lock address and wakes it later; the kernel half of a mutex.
- sched_pi_setprio: a Linux scheduler tracepoint that fires when a task's priority is changed by priority inheritance.
