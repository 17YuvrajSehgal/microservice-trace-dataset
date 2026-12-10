# DepGraph: waiting dependency graphs from kernel traces (Ezzati-Jivan et al., 2020)

## Citation

- **APA:** Ezzati-Jivan, N., Fournier, Q., Dagenais, M. R., & Hamou-Lhadj, A. (2020). DepGraph: Localizing performance bottlenecks in multi-core applications using waiting dependency graphs and software tracing. In *2020 IEEE 20th International Working Conference on Source Code Analysis and Manipulation (SCAM)*, pp. {to verify}. https://doi.org/10.1109/SCAM51674.2020.00022
- **In-text:** (Ezzati-Jivan et al., 2020)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/ezzati-2020-depgraph/paper.pdf`
- **Version:** arXiv preprint copy (arXiv:2103.04933v1 [cs.SE], 8 Mar 2021, p. 1) of the SCAM 2020 paper. The DOI 10.1109/SCAM51674.2020.00022 is printed on p. 1. Page numbers below are the arXiv PDF pages (1 to 11). They will differ from the IEEE proceedings pages.
- **Cite key:** ezzatijivan2020depgraph

```bibtex
@inproceedings{ezzatijivan2020depgraph,
  author    = {Ezzati-Jivan, Naser and Fournier, Quentin and Dagenais, Michel R. and Hamou-Lhadj, Abdelwahab},
  title     = {DepGraph: Localizing Performance Bottlenecks in Multi-Core Applications Using Waiting Dependency Graphs and Software Tracing},
  booktitle = {},
  year      = {2020},
  pages     = {},
  doi       = {10.1109/SCAM51674.2020.00022}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest prior work on "which thread or resource made my thread wait", built only from LTTng kernel events (sched_switch, sched_wakeup, interrupt entry/exit). Our blueprints for lock contention, CPU contention and disk contention diagnose the same three problem types it shows. It belongs in related work (kernel-trace RCA without an LLM) and in discussion: it shows hand-run, case-by-case analysis with no accuracy number, which is the gap our labelled 1079-run evaluation fills. The co-author link (Ezzati-Jivan, Brock) also makes it a likely reviewer reference.

## At a glance

| Item | Detail |
| --- | --- |
| Type | method + tool, with case studies and an overhead study |
| Data source | LTTng 2.11 kernel traces (p. 8) |
| Scope (country, system, domain) | Single Linux host, multi-core apps: Apache/PHP/MariaDB, a real-time kernel with Cyclictest, Apache with disk load (pp. 7-8) |
| Period | not stated |
| Sample size (N, unit) | 3 use cases (one problem each); overhead = 3 sysbench profiles x 4 tracing settings, mean of 50 executions (p. 9) |
| Main method | Kernel events -> thread states in a state history tree -> waiting dependency graph per execution (direct = wake-up edges; indirect = waiting for CPU or disk) -> k-means groups executions -> merge each group -> diff the fast vs slow group graphs (pp. 3-6) |
| Evaluation (metric, baseline) | No accuracy metric and no RCA baseline. Overhead as relative run time vs no tracing (Table I); analysis time (Table II); state tree vs PostgreSQL (Fig. 8) |
| Main finding (one line, with number) | Root cause shown in 3 hand-picked cases; "dependency tracing" overhead at most 10.1% (IO benchmark), 0.7% for CPU-bound (p. 9) |

## Section-by-section notes

### Abstract
- Goal: find bottlenecks caused by blocking dependencies between threads and hardware resources (p. 1).
- Builds a Waiting Dependency Graph from system-level traces that shows how a task's time splits across threads and resources (p. 1).
- Three performance anomalies analysed; overhead "never exceeds 10.1%" (p. 1).

### I. Introduction
- Splits RCA work into on-CPU and off-CPU analysis (p. 1). Profilers see on-CPU time only. Debuggers must pause the program (p. 1).
- Claim: much run time is waiting on disk, network, timer, or another thread's lock. Off-CPU analysis is the paper's focus (p. 1).
- DepGraph targets: long system calls, blocking disk access, network latency, CPU scheduling, thread collaboration (p. 1). Note: network waits are claimed here, but the method later only handles CPU and disk as indirect waits (p. 4).
- Uses LTTng for low overhead (p. 1).
- The outline skips Section IV (says II, III, V, VI, VII) even though Section IV exists (p. 1). Small editing slip.

### II. Related Work
- Kernel tracing used for trace correlation, code change detection, config errors, disk bottlenecks (p. 2).
- Metric-based approaches: interrupt counts, schedules per second, disk waiters, critical section pressure (p. 2).
- Profilers (perftools, Oprofile) rank functions but miss multi-thread waits (p. 2).
- Critical path analysis: Fournier & Dagenais use `sched_wakeup` to find waits; Giraldeau & Dagenais extend to distributed tasks with TCP packet matching (p. 2).
- Their key gap: critical path tools show that a thread waits but "does not show automatically which thread is currently using the blocking resource" (p. 2). DepGraph aggregates the critical paths of interacting threads to name the thread causing the block (p. 2).
- Doray & Dagenais add user stack traces (ECCT, differential flame graphs). IntroPerf does the same on Windows ETW. DepGraph argues stack collection is costly or impossible without debug symbols (p. 2).
- wperf (OSDI'18) also builds a wait-for graph but targets throughput-wide waits. DepGraph targets the latency of one thread (p. 2).

### III. The DepGraph Approach
Fig. 1 lists six steps: trace collection, state extraction, critical path extraction, aggregation, DepGraph construction, DepGraph comparison (p. 4). The text does not describe "critical path extraction" or "aggregation" as separate steps. They are implied by Algorithm 1 and the merging.

**A. Trace collection (p. 3).** LTTng event = (tid, event, argument, cpu, time). The user must pick delimiter events for the task of interest, for example `socket_accept` and `socket_shutdown` of an Apache thread to bound one web request (p. 3).

**B. State extraction (pp. 3-4).** Four thread states (Fig. 2, p. 3): running, runnable (preempted), blocked, interrupted. Fig. 3 (p. 3) shows the raw event sequence for one wait: sched out -> waiting (blocked) -> wake up -> runnable -> sched in.

Kernel events used (p. 3-4):
- `sched_switch`: the new thread becomes running; the old thread becomes runnable or blocked (from its previous state).
- Interrupt entry/exit: `irq_handler`, `softirq`, `hrtimer_expire` (hardware, software, timer interrupts) -> "interrupted" state.
- `sched_wakeup`: blocked -> runnable. The context of the wakeup reveals the reason. A wakeup from a hardware timer context means a timer was the blocker (p. 3-4).
- A "current thread on a CPU" state is made on each `sched_schedule` event (p. 4). This name looks like a slip for `sched_switch`.
- System call entry/exit events give the "current context" (which syscall the thread was in when it blocked) (p. 4, Alg. 1 line 6).
- Disk: the paper keeps a "thread using the disk" state (p. 4) but never names the block-layer events used. Not stated.
- The paper calls all these "system calls" (p. 3), but scheduler and IRQ events are tracepoints, not syscalls.

States are stored in a state history database (the state history tree of Montplaisir et al., ref [26]) so the trace is read once (p. 4, p. 9). Formal model: a state value is (interval [ti, tj], key, value), the database is a set of them, and mapping rules turn sets of events into state values (Eq. 1-4, p. 4).

**C. DepGraph construction (p. 4, Algorithm 1 on p. 5, Algorithm 2 on p. 6).**
- Graph G = (S, T): nodes are threads and resources; edge (a, b) means "b is waiting for a". Acyclic if no deadlock (p. 4).
- Direct dependency: thread A blocked, thread B wakes it -> edge. Example: web server thread waits, database thread wakes it after the query (p. 4).
- Indirect dependency: competition for a resource with no wakeup between the threads. Only two kinds: "waiting for CPU" and "waiting for disk" (p. 4). The state database is queried to find who held the CPU or disk during the wait.
- If the wait happened inside a syscall, a syscall node is inserted between the thread and the blocker (p. 4).
- Algorithm 1 (p. 5), for the target thread over [tss, tse], loops over its states:
  - "blocked for another thread": edge thread -> current syscall -> waker thread, then recurse into the waker thread and merge its graph.
  - "blocked for disk": edge to a "DISK" node, then one edge per thread using the disk in that interval, recurse into each.
  - "runnable" (waiting for CPU): find the last CPU of the thread, find threads running on that CPU in the interval, edge thread -> "CPU" -> each such thread, recurse.
- Algorithm 2 (p. 6): if the edge exists, add the new duration to its label; else insert. So edge weights are summed wait times.
- Recursion is how the method gets chains like A waits on B, B waits on C (Fig. 4 right side shows three levels).
- mergeGraphs is "omitted for the sake of brevity" (p. 4).

### IV. Analysis of the DepGraph (pp. 4-7)
- Root node = the thread being analysed. Each node shows total time in microseconds; each edge shows the share of the parent's time (p. 5-6).
- Example (Fig. 4): fast Apache request 2815 µs, 90% in userspace; slow request 40148 µs, 91% in `syscall_fcntl` waiting on other Apache threads -> lock contention (p. 6).

**A. Grouping, merging, comparing (p. 6).**
- Features per execution: count and duration of blocked-for-disk, blocked-for-CPU, blocked-for-futex, blocked-for-task, blocked-for-interrupt, blocked-for-timer; page faults, bytes read/written, total request time (p. 6).
- k-means with k = 2 to 4; choosing k "is left for a future work" (p. 6).
- Each cluster's graphs are merged into one representative graph. Only two clusters are compared at a time (p. 6).
- Comparison (Fig. 5, p. 6): mean count per node on each side, standard deviation of the left node, then "Mean Difference's Standard Deviation" sets one of five boldness levels for edges. Dashed edges = only in graph 1, dotted = only in graph 2, solid = both. The formula and the five thresholds are not given.
- The output is a picture for a human to read. There is no automatic "root cause = X" step.

### V. Use Cases (pp. 7-8)
**A. Lock contention (p. 7).** Apache 2.4.23 + MariaDB 10.2 + PHP 7.0 as Apache module. Response time rises now and then. Slow-group graphs show Apache threads waiting on each other inside `fcntl`, absent in normal requests. Text says "82% of the waiting" is in fcntl (p. 7); Fig. 4 shows 91% (p. 7). Real cause found by "deeper investigation": PHP OPcache too small, cache restarts, every request recompiles and takes an exclusive lock on shared memory. Fix: larger OPcache (p. 7). The graph pointed to fcntl lock waits between Apache threads; the OPcache explanation came from human knowledge, not the trace.

**B. CPU contention (pp. 7-8).** Real-time task `ktimersoftd` under Cyclictest on an RT kernel takes 9 ms instead of 1 ms sometimes (p. 7). No code changes; kernel trace only. Fig. 6 (p. 8): cyclictest thread 9348 µs, 96% in `rt_sigtimedwait` waiting on `ktimersoftd/3`, which spends 94% (8450 µs) waiting for CPU, held 99% by `irq/154-hpd`, a higher-priority interrupt thread fired by plugging an HDMI cable (p. 8). Cyclictest reports the latency but not the culprit; DepGraph names the thread (p. 8).

**C. Disk contention (p. 8).** Some Apache requests about 10 times slower. Fig. 7 (p. 9): Apache thread 10145 at 100667 µs; 74% in `newlstat` (74282 µs), 99% of that waiting on DISK (73214 µs). Disk held by grep 9739 (43%), kworker/1:1H (44%), thread 10147 (13%). A recursive grep is the cause (Fig. 7 caption). The text says grep held the disk "for 43% of the newfstat execution" (p. 8), but in Fig. 7 the 43% sits under `newlstat`. Syscall names are mixed up in the text (newstat, newlstat, newfstat).

### VI. Evaluation (pp. 8-10)
**A. Setup (p. 8).** LTTng 2.11, i7-6700K quad-core 4.00 GHz, 32 GB RAM, Ubuntu 16.04.6, kernel 4.15.0-62, 7200 RPM HDD storing traces.

**B. Tracing cost (pp. 8-9).** Four settings: no tracing, full tracing (all kernel tracepoints), syscall-only, "dependency tracing" (syscalls + events needed for the graph). Three sysbench profiles: CPU (primes to 20000), IO, interleaved CPU+IO. Mean of 50 runs (p. 9). Results in Table I. Full tracing on IO costs 42% because trace writes compete for the same disk; streaming to a remote relay dropped worst case to 6% (p. 9). Mixed: "number of system call events is reduced by 40%", worst case about 23% (p. 9).

**C. Analysis cost (pp. 9-10).** Babeltrace reads CTF. Analysis time is 30-40% of trace read time; analysis is done while reading (p. 9). Grouping and comparison time is "neglected" as dominated by graph construction (p. 9). State tree query is O(log n) (p. 9). Compared with PostgreSQL as the state store (Fig. 8, p. 10).

### VII. Conclusion (p. 10)
- Repeats: waits modelled "solely from kernel-level tracing events"; total overhead below 10.1%; fit for production (p. 10).
- No limitations section, no threats to validity, no future work beyond choosing k (p. 6).
- Funding: NSERC, Ericsson, Ciena, EfficiOS (p. 10).

## Tables and figures explained

All figures and tables below were viewed as page images.

- **Fig. 2 (p. 3), state machine.** running -> preempted (quantum expires), preempted -> running (selected), running -> blocked (insert into wait queue), blocked -> preempted (wake-up), running <-> interrupted. Meaning: off-CPU time splits into "waiting for CPU" (preempted) and "waiting for something" (blocked). Only blocked has a cause to find.
- **Fig. 3 (p. 3).** Timeline: sched out, red "Waiting" block, wake up, blue runnable gap, sched in. The wait is measured from sched out to wakeup; the CPU wait from wakeup to sched in.
- **Fig. 4 (p. 7), lock contention.** Fast request 2815 µs (writev 9%, userspace 90%). Slow request 40148 µs: fcntl 36504 µs (91%) -> waits on apache2-10061 (99%) -> which is itself in fcntl 33401 (93%) -> waits on apache2-10055 (99%). Also 6% waiting for CPU. Meaning: the slow request is about 14x slower, and almost all extra time is a chain of threads waiting on the same file lock. Shows the recursion value: the graph goes two hops deep to the thread at the front of the queue.
- **Fig. 5 (p. 6), comparison toy.** Node A count goes from 2 to 5, drawn bold; C only in graph 1 (dashed), D only in graph 2 (dotted). It is an illustration, not data.
- **Fig. 6 (p. 8), CPU contention.** 9348 µs total; 96% in sigtimedwait; the woken thread spends 94% waiting for CPU; 99% of that CPU is held by irq/154-hpd. Meaning: a three-hop chain from symptom to culprit interrupt thread.
- **Fig. 7 (p. 9), disk contention.** 100667 µs total, about 92% of it waiting on the disk across three syscall paths (18350 + 5203 + 73214 µs of DISK nodes). grep and kworker share most disk time. Meaning: about 10x slowdown explained by other processes using the disk.
- **Table I (p. 9), overhead as % of untraced run time.**

  | Setting | CPU | IO | Multithread |
  | --- | --- | --- | --- |
  | Full | 101.0 | 142.3 | 123.5 |
  | Syscall | 100.5 | 108.7 | 107.3 |
  | Dependency (theirs) | 100.7 | 110.1 | 108.5 |

  Meaning: on CPU-bound work tracing is almost free (under 1%). On syscall-heavy IO work, their minimal event set still costs 10.1%, only 1.4 points more than syscall-only. So most of the cost is the syscall events, not the scheduler events. The 42% full-tracing cost is mostly the trace writing to the same disk. No spread (std dev) is given for the 50 runs.
- **Table II (p. 9), analysis cost (dependency setting).** CPU: 25 s traced, 31 MB trace, 4.6 MB state DB, 10.8 s read, 4.2 s analysis. IO: 12 s, 104 MB, 9.1 MB, 20.87 s, 7.1 s. Multithread: 15 s, 74 MB, 8.4 MB, 17.1 s, 6.5 s. Meaning: offline analysis takes about the same time as the traced run (for IO, longer). State DB is roughly 7 to 15 times smaller than the trace. These are small traces (tens of MB).
- **Fig. 8 (p. 10), state tree vs PostgreSQL, three trace sizes (about 30, 80, 130 MB on the x-axis).** (a) DB size: state tree 69 / 239 / 305 MB vs PostgreSQL 754 / 1997 / 3050 MB, about 10x smaller. (b) build time: 2 / 6 / 6 s vs 1010 / 3317 / 4956 s (y-axis labelled seconds). (c) one complete query: 0.29 / 3.29 / 7.88 ms vs 1100.90 / 2968.94 / 4439.61 ms. Meaning: a purpose-built interval tree is hundreds to thousands of times faster than a generic SQL store for this lookup. Oddity: state DB sizes in Fig. 8a (69 to 305 MB) are much larger than in Table II (4.6 to 9.1 MB) for similar trace sizes; the paper says Fig. 8 tracks "a large number of different states" (p. 10), so it is a different state set, but this is not explained.

## Key findings to cite (with page numbers)

- Thread states are rebuilt from `sched_switch`, `sched_wakeup`, and irq/softirq/hrtimer entry/exit events (p. 3-4).
- Direct waits come from wake-up edges; indirect waits only for CPU and disk (p. 4).
- Slow Apache request 40148 µs vs fast 2815 µs, 91% inside `fcntl` lock waits (p. 6, Fig. 4 p. 7).
- Real-time task delayed 9 ms vs 1 ms by a higher-priority HDMI interrupt thread (pp. 7-8).
- Dependency-tracing overhead: 0.7% (CPU), 10.1% (IO), 8.5% (mixed); full tracing up to 42.3% on IO (Table I, p. 9).
- Remote relay cut worst-case IO overhead to 6% (p. 9).
- Analysis time is 30-40% of trace read time (p. 9).
- State history tree query 0.29-7.88 ms vs PostgreSQL 1100-4440 ms (Fig. 8, p. 10).

## Quotable sentences

> "Their method does not show automatically which thread is currently using the blocking resource at the time of the waiting." (p. 2)

> "Although critical path analysis gives a precise breakdown of the elapsed time in general, it does not provide the reasons for the waiting states in the critical path." (p. 2)

> "in this study, only two types of competition are considered: “waiting for CPU” and “waiting for disk”." (p. 4)

> "Blocking states should not be readily mistaken for anomalies as they may be inevitable such as waiting for a request or a user input." (p. 3)

> "Note that the Cyclictest tool easily detects and reports the unexpected latency. However, it is not able to show why this is happening" (p. 8)

## Methodology weaknesses and things glossed over

- **No accuracy evaluation.** Three hand-picked cases, one problem each, no ground truth set, no precision/recall, no baseline tool (not even the critical path tool it criticises or wperf). Effectiveness is shown, not measured.
- **The last step is human.** The comparison output is a drawing with edge boldness. In use case A, the actual cause (OPcache size) came from "deeper investigation" and PHP knowledge (p. 7). The graph narrows to "lock in fcntl between Apache threads", not to the fix.
- **Comparison method under-specified.** "Mean Difference's Standard Deviation" and the five boldness levels have no formula or thresholds (p. 6). mergeGraphs is omitted (p. 4). Not reproducible from the paper.
- **k-means choices.** k = 2 to 4 picked by hand, features not scaled or listed per use case, no check that clusters match fast/slow (p. 6). With few slow runs, k-means can easily split on noise.
- **Limited indirect waits.** Only CPU and disk (p. 4). Network, memory pressure, cgroup throttling, and futex waits without a clear waker are not modelled as resource waits, although the intro claims network latency (p. 1).
- **Event set not fully listed.** The "dependency tracing" profile used for Table I is not enumerated. Disk events (block layer) are never named. `sched_schedule` (p. 4) looks like a typo for `sched_switch`.
- **Task delimiting needs prior knowledge.** The user must choose start/end events per request (p. 3). For pooled threads or async servers this is hard, and it is not discussed.
- **Text vs figure mismatches.** 82% in text vs 91% in Fig. 4 (p. 7 vs Fig. 4); 43% attributed to newfstat in text but to newlstat in Fig. 7 (p. 8 vs p. 9); "syclictest" label; Alg. 1 line 39 recurses on `thread` instead of `th` (p. 5). Signs of light editing.
- **Overhead study.** Means of 50 runs with no variance (p. 9). Overhead only on sysbench, not on the three use-case apps. One machine with a spinning disk, which inflates the IO number. The "never exceeded 10.1%" claim is for this hardware only.
- **Single host.** No containers, no cross-host or cross-service waits (Giraldeau's TCP matching is cited but not used).

## Open questions the paper leaves

- How often does the DepGraph diff point to the right cause across many labelled faults? — Yes, our 1079 labelled runs and tools-only sweep give exactly this kind of measured accuracy for the same three classes (lock, CPU, disk contention).
- Does the method work in containers, where the CPU holder may be in another cgroup and throttling (not preemption) causes the wait? — Partly: our cgroup CPU-cap and noisy-neighbour problems test this; a throttled thread shows as runnable or not scheduled with no holder thread.
- How to handle waits with no clear waker (futex timeouts, epoll in event loops)? — Our futex/lock and event_loop_block blueprints face this; we could report how we resolved it.
- Can the last human step (from "fcntl lock between threads" to "OPcache too small") be automated? — This is the gap an LLM agent with a blueprint targets: it combines the trace signal with written domain knowledge.
- How to pick k and the features automatically? — Not answered by us; our setting compares to baseline runs rather than clustering.

## How we can use it

- **Related-work sentence (draft):** "Ezzati-Jivan et al. (2020) build waiting dependency graphs from LTTng scheduler and interrupt events to show which thread or resource a slow request waited on, and compare fast and slow groups of requests; their output is a graph read by an expert, shown on three cases. We instead encode the diagnosis procedure as a blueprint with a tool that returns a verdict, and measure accuracy on labelled runs."
- **Method to borrow:**
  - The wake-up edge (who called `sched_wakeup` on the waiting thread) as the core signal for "blocked on another thread". Useful for lock, deadlock and dependency blueprints.
  - The "runnable -> who held my CPU in that interval" query for CPU contention / noisy neighbour blueprints.
  - The fast-vs-slow diff idea, as a tool output an agent reads ("edges only in slow group").
  - Recursion up the wait chain (A waits on B waits on C) to reach the front of a lock queue.
  - A state history tree (Trace Compass style) for fast interval queries, if our tools get slow on large traces.
- **Compare with our results:**
  - Their overhead: 0.7% CPU-bound, 10.1% IO-heavy with a minimal event set (Table I, p. 9). We record a full kernel profile on every run, so our overhead will be higher; we should report ours next to this number and say why (full profile is a dataset choice).
  - Their three cases map to our lock contention, CPU contention and disk contention problem families; we can say these classes are known-diagnosable by hand and we test them at scale.
- **Weakness or reviewer comment of ours it helps fix:**
  - A reviewer may ask "why an LLM, when wait-graph tools exist?" Answer from this paper: the tool stops at a graph, the cause needs expert reading (p. 7), and there is no measured accuracy. Our blueprints turn that expert step into a written procedure and we measure it.
  - A reviewer may say our tools are reinventing critical path / wait analysis. We should cite this and the Giraldeau and Fournier work, and say which of our tools reuse the same events.
  - PLAN.md ids: to verify (not checked in this reading).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link. Same tracer (LTTng), same core events (`sched_switch`, `sched_wakeup`, irq entry/exit, syscall entry/exit), same goal (root cause of latency), and same problem types (lock, CPU, disk contention) as several of our blueprints. It is the non-agentic, expert-in-the-loop version of what we do. It uses only kernel traces (no metrics, logs or app spans), one host, no containers. It encodes expert knowledge only implicitly, in which states and resources the algorithm tracks; there is no written procedure or decision rule. Our difference: explicit blueprints with verdict tools, an LLM agent that reads them, and evaluation on many labelled runs with a held-out test set.

## To verify

- Proceedings page numbers for SCAM 2020 (not printed in the arXiv copy).
- Exact booktitle string as IEEE prints it (I wrote "2020 IEEE 20th International Working Conference on Source Code Analysis and Manipulation (SCAM)" from the DOI prefix; not printed in this PDF).
- Whether the published version fixes the 82% vs 91% and newfstat/newlstat mismatches.
- PLAN.md reviewer-comment ids this paper helps with.

## Terms

- Off-CPU analysis: studying the time a thread spends not running on a CPU (waiting for disk, network, locks, or a CPU slot).
- On-CPU analysis: studying the time a thread spends executing on a CPU, usually with a profiler.
- Waiting Dependency Graph (DepGraph): a directed graph where an edge from A to B means B was waiting for A, with total wait time on each edge.
- Direct dependency: a wait where one thread explicitly wakes another, so the waker is known from the `sched_wakeup` event.
- Indirect dependency: a wait for a shared resource (CPU or disk) where no thread wakes the waiter; the holder is found by looking up who used the resource in that interval.
- Runnable (preempted) state: the thread is ready to run but has no CPU yet.
- Blocked state: the thread is off the CPU and waiting for an event or resource before it can run again.
- sched_wakeup: a Linux scheduler tracepoint fired when a blocked thread is made runnable; its context shows who or what woke it.
- sched_switch: a Linux scheduler tracepoint fired when a CPU switches from one thread to another.
- Critical path analysis: finding the chain of running and waiting segments that determines how long a task takes end to end.
- State history tree: a disk-based interval tree (used in Trace Compass) that stores "attribute had value V from time t1 to t2" for fast lookups.
- Cyclictest: a benchmark that measures scheduling latency of real-time threads on Linux.
- OPcache: PHP's shared-memory cache of compiled script bytecode.
- fcntl: a Linux system call that controls a file descriptor, including taking file locks.
- k-means clustering: an algorithm that splits items into k groups by distance between their feature vectors.
- Relay daemon (lttng-relayd): an LTTng process on another machine that receives trace data over the network so the traced host does not write it to its own disk.
