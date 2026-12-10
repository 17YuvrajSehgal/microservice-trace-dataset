# wPerf: generic off-CPU analysis to find bottleneck waiting events (OSDI 2018)

## Citation

- **APA:** Zhou, F., Gan, Y., Ma, S., & Wang, Y. (2018). wPerf: Generic off-CPU analysis to identify bottleneck waiting events. In *Proceedings of the 13th USENIX Symposium on Operating Systems Design and Implementation (OSDI '18)* (pp. 527–543). USENIX Association. https://www.usenix.org/conference/osdi18/presentation/zhou
- **In-text:** (Zhou et al., 2018)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2018_wPerf-Generic-Off-CPU-Analysis-to-Identify-Bottleneck-Waiting-Events.pdf`
- **Version:** Published (USENIX open-access proceedings copy, with the USENIX cover page). Page numbers in these notes are the printed proceedings pages (527–543). Printed page = PDF page + 525 (PDF page 1 is the cover sheet).
- **Cite key:** zhou2018wperf

```bibtex
@inproceedings{zhou2018wperf,
  author    = {Zhou, Fang and Gan, Yifan and Ma, Sixiang and Wang, Yang},
  title     = {wPerf: Generic Off-CPU Analysis to Identify Bottleneck Waiting Events},
  booktitle = {Proceedings of the 13th USENIX Symposium on Operating Systems Design and Implementation (OSDI '18)},
  year      = {2018},
  pages     = {527--543},
  publisher = {USENIX Association},
  address   = {Carlsbad, CA, USA},
  isbn      = {978-1-939133-08-3},
  url       = {https://www.usenix.org/conference/osdi18/presentation/zhou}
}
```

## Why it matters for our paper (2–4 lines)

wPerf is the classic, non-LLM way to turn kernel scheduler events (switch and wakeup) into a root cause for throughput problems. It is the strongest "algorithmic baseline" a reviewer will think of for our off-CPU blueprints (lock/futex, blocking I/O, disk sync, thread-pool size, load imbalance). We use it in related work (kernel-trace RCA without LLMs), in the method section (our wakeup-chain tools do a similar thing), and in the discussion (why a generic graph algorithm is not enough, and where it is better than us).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool (systems paper) |
| Data source | Kernel scheduling and soft-IRQ events recorded with kprobes, plus perf call-stack samples at 100 Hz, plus optional user-space annotations (p. 532–534, 535) |
| Scope (country, system, domain) | Multi-threaded server and data applications on Linux: HBase, ZooKeeper, HDFS NameNode, NFS, BlockGrace, Memcached, MySQL (p. 535) |
| Period | 90-second recordings per experiment (p. 535) |
| Sample size (N, unit) | 7 applications, 8 problems (BlockGrace has two), one recording each as far as the paper says (p. 535–538) |
| Main method | Wait-for graph of threads (I/O devices as pseudo threads), edge weights by "cascaded re-distribution", find knots (sink SCCs), trim lowest-weight edges until the knot is simple (p. 529–534) |
| Evaluation (metric, baseline) | Throughput speedup after fixing the reported event; yes/no comparison with COZ, off-CPU flame graph, SyncPerf; recording slowdown, trace size, analysis time (p. 535–540) |
| Main finding (one line, with number) | Fixes guided by wPerf raised throughput by 1.42× to 4.83× across 7 applications, at 5.1% average recording overhead (p. 527, 535, 539–540) |

## Section-by-section notes

### Abstract

- Goal: find the waiting events that limit the maximum throughput of a multi-threaded program (p. 527).
- Two ideas. "Local impact" = effect on the threads that wait for the event, computed by cascaded re-distribution. "Global impact" = whether that effect can reach all request-processing threads, computed with a wait-for graph (p. 527).
- Claims: up to 4.83× throughput gain, about 5.1% average recording overhead (p. 527).

### 1. Introduction

- On-CPU analysis (perf, DTrace, critical path, COZ) finds slow code. Off-CPU analysis must find bad waiting (locks, I/O, condition variables) (p. 527).
- Existing off-CPU tools either rank waits by length (wrong, see Section 2) or only handle lock contention (incomplete) (p. 527).
- Core gap: local impact vs global impact. A long wait does not mean a big throughput effect (p. 527).
- Key observation: if thread B never waits for A, directly or indirectly, then speeding A cannot help B (p. 528).
- A "knot" is an inescapable part of the wait-for graph. Each knot that holds worker threads must contain a bottleneck (p. 528).
- Knots come from cycles of waiting: blocking I/O, load imbalance, lock contention (p. 528).
- Large knots are trimmed by removing edges with small local impact. Nested waits are handled by cascaded re-distribution (p. 528).

### 2. Motivating Example (Figure 1)

- Thread A receives requests (funA 2 ms) and puts them in a bounded queue. Thread B dequeues, runs funB (5 ms), logs to a file, then calls sync (5 ms) (p. 528).
- B and the disk never work in parallel, so each request costs 10 ms. The app is saturated while no thread and no disk is fully busy (p. 528).
- Three lessons (p. 528–529):
  - On-CPU tools would say "optimize funB and disk write". They miss that making the write asynchronous could double throughput.
  - The bottleneck is not lock contention. It is waiting on I/O. A condition variable would make the same pattern.
  - Thread A waits 80% of its time, longer than B waits for the disk, yet A is not the cause. So "longest wait" ranking is misleading.
- Off-CPU flame graphs show where waiting happens, but not which waiting matters (p. 529).

### 3. Identify Bottleneck Waiting Events

- Model: the app is a set of threads. I/O devices are pseudo threads. A thread is either executing or blocked waiting for an event from another thread (p. 529).
- A thread can be improved by running faster, doing fewer tasks, or waiting less. wPerf only targets the third (p. 529).

#### 3.1 Definitions

- Worker thread: its throughput grows with the app's throughput (includes GC and disk-flush threads). Background thread: does not grow (for example heartbeats). Most threads in real apps are worker threads (p. 529).
- Wait-for relation: A directly waits for B if B sometimes wakes A. Indirect = a chain of direct waits (p. 529).
- Wait-for graph: vertex = thread, edge A→B = A directly waits for B (p. 529).
- Knot: a nonempty vertex set K where every vertex's reachable set is exactly K. Sink: vertex with no outgoing edges. Taken from Holt 1972 deadlock theory [32] (p. 529).

#### 3.2 Simplified model

- Assumptions: fixed thread count, more cores than threads, all threads are workers, no I/O (p. 529).
- Lemma 3.1: if B never waits for A, reducing A's waiting does not raise B's throughput (p. 530).
- Theorem 3.2: if the graph has knots, you must optimize at least one waiting event in each knot to raise throughput. Proof by contradiction using Lemma 3.1 and the worker-thread definition (p. 530).
- A graph always has knots or sinks or both. A sink means pure execution is the bottleneck, which is on-CPU and out of scope (p. 530).
- Common causes of knots: lock contention, blocking operations, load imbalance across phases (p. 530).
- Step 2, refining knots: local impact is an upper bound on global impact. So removing small-weight edges should not remove a real bottleneck (no false negatives), but it can leave unimportant edges (false positives) (p. 530).
- Nested waits (Figure 3, p. 531): C wakes B at t1, B wakes A at t2. "Symmetric" (both waited on the same lock) vs "asymmetric" (true task dependency). wPerf cannot tell them apart from the events.
  - Graph1 (naive) underweights B→C. Graph2 underweights A→B. Graph3 adds a fake A→C edge.
  - wPerf keeps A→B = t2−t0 and adds t1−t0 to B→C, so B→C = 2·(t1−t0). The overlap is counted twice on purpose, since fixing B→C helps both A and B.
  - For symmetric waits they argue a long run evens out the bias (p. 531). This is an argument, not a measured result.

#### 3.3 Extending the model (p. 531)

- Not enough CPUs: record "runnable" time. A knot thread that is often runnable suggests more cores or higher priority.
- I/O: device = pseudo thread. Edge thread→device when a thread waits for I/O. Edge device→thread when the device is not fully used, meaning the device waits for new I/O from that thread.
- Busy waiting (spin locks) looks like running to the OS; it must be counted as waiting (needs manual annotation, Section 4.1).
- Background threads: a knot with no I/O thread and summed CPU use below 100% is reported as likely background, removed, and analysis continues. This is a heuristic.
- Short-term threads (thread per task) are merged into one virtual long-running thread.

### 4. Design and Implementation

- Three parts: recorder (runtime), controller (start/stop commands), analyzer (offline graph building) (p. 532).

#### 4.1 Recording sufficient information

- Must answer: who does a waiting thread wait for, and for how long (p. 532).
- They record at the scheduler and interrupt layer, not syscall length. Syscall time mixes real I/O wait, in-kernel copy, and in-kernel contention (p. 532).
- Kernel events, via kprobe (p. 532):
  - `try_to_wake_up`: timestamp, woken thread ID, and the waker (thread or IRQ).
  - `switch_to`: timestamp and the states of both threads (switched-out thread runnable = preempted; blocked = waiting on lock/I/O).
  - Soft IRQ functions from `interrupt.h`: start, end, type, CPU. The function name tells the device type but not which device instance (IRQ number not visible in every IRQ function; they avoid kernel changes).
- Device idle time (p. 532–533): disk idle time estimated from used bandwidth (sequential) and IOPS (random). NIC idle time estimated against the NIC's maximum bandwidth, which is only an upper bound because the link or remote service may be the real limit. Idle time is split across issuing threads by how much data each sent.
- Busy waiting and false wakeups need developer-inserted calls: `before_spin`/`after_spin` and a "this wakeup was false" marker (p. 533). Developers are told to find the hot ones with on-CPU tools first.
- Call stacks: perf samples on the scheduler and IRQ events, tied to graph edges by timestamp. Needs schedstats, `-g` builds, and for Java `-XX:+PreserveFramePointer` plus perf-map-agent. No Python support (p. 533).
- Overhead tricks: per-core buffers and trace files, background flush; vDSO clock in user space; pthread ID recorded and mapped once to kernel TID; each kernel event stores two clocks (vDSO and perf clock) because no single clock is supported by both (p. 533). No call stacks for user-space events.

#### 4.2 Building the wait-for graph

- Step 1: match each wait event (running/runnable → blocked) with the next wakeup event naming that thread. This splits each thread's time into running/runnable and waiting segments. Segments with a declared false wakeup are dropped (p. 533–534).
- Step 2: cascaded re-distribution (Figure 4 pseudocode, p. 534). For each waiting segment w: add its length to edge w.ID→w.wakerID; find the waker's own waiting segments that overlap [w.start, w.end); clip them to that window; recurse. Nested waits are counted several times on purpose.
- Then: Strongly Connected Components (SCC); SCCs with no outgoing edges are knots or sinks. If a knot is complex, repeatedly remove the lowest-weight edge until it splits, then find knots again. Finally check for runnable segments (CPU shortage) (p. 534).
- Optimizations: parallel graph building with per-thread local graphs merged at the end; merging "similar" threads by similar call-stack distributions, which can create self-loops (threads of the same pool waiting for each other) (p. 534).

#### 4.3 Using wPerf (p. 534–535)

- Workflow: record; annotate busy waiting / false wakeups if large and re-run; run the analyzer (graphic and text output); set the stop condition (default: single vertex or simple cycle; or minimum edge weight above a user threshold, which is the upper bound on the gain).
- Then a human reads the call stacks on knot edges. For someone who knows the app this takes "no more than a few hours" (p. 535). Many edges are "waiting for new work" (for example Disk→B) and are not fixable.
- wPerf does not help with the fix. Fix effort ranged from minutes (a config option) to weeks (redesign) (p. 535).
- Common fix patterns they list: blocking I/O → non-blocking or batching; load imbalance → finer task scheduling; lock contention → finer locks (p. 535). This is close to a small runbook.

### 5. Case Study

- Setup: 21 machines. One with 2× Xeon E5-2630 8-core, 64 GB, 10 Gb NIC; 20 with Xeon E3-1231 4-core, 16 GB, 1 Gb NIC (p. 535).
- Each experiment records 90 s. Stop condition: single vertex, simple cycle, or lowest edge weight above 20% of recording time (= 18). Graphs drawn with D3.js, solid edges for weight > 18. Thread IDs replaced with names by hand from call stacks. perf at 100 Hz (p. 535).
- They say they avoided complex fixes since fixing is not the contribution (p. 535).

#### 5.1 Effectiveness

- **HBase 0.92** (1 RegionServer, 3 DataNodes, write workload, 16 B keys, 1024 B values): default 9,564 RPS. Knot: Handler → Streamer → NIC → ResponseProcessor → Handler, caused by blocking flush with only 10 Handlers (p. 535–536). 60 Handlers → 13,568 RPS. Edge Handler→ResponseProcessor weight dropped from 87.4 to 16.5 (p. 536). New bottleneck: self-loop in Handlers (contention). HBase 1.28's fixes give 26,164 RPS, total 2.74× (p. 536).
- **ZooKeeper 3.4.11** (1 KB pairs): adding 0.1% writes drops throughput from 102K to about 44K RPS (p. 536). Read-only: NIC is the bottleneck (1 Gbps ≈ 102K RPS). With 0.1% writes: knot of SyncThread, disk and the journaling thread (JBD); the disk waits a lot, so it is under-used (p. 537). Cause: two batch limits of 1,000 count reads and writes together, so a read-heavy mix batches few writes per sync. Raising both to 10,000 (config plus source change) gives up to 4.83× (p. 537). They note a size-based limit would be better.
- **HDFS NameNode 2.7.3** (synthetic workload scaled from TeraSort RPC traces [62]): 3,129 RPC/s default. Knot: Handlers ↔ disk; batching limited by 10 Handlers. 60 Handlers → about 8,029 RPC/s (2.56×) (p. 537). Known online.
- **NFS** (server 3.2.29 on CloudLab, client 2.7.5, grep over Linux 4.1.6 source): knot of grep, kernel worker threads and the NIC, caused by blocking reads. Two NFS instances and eight parallel greps → 3.9× (p. 537). Note this "fix" changes the workload (more parallel clients and servers), not grep.
- **BlockGrace** (SSSP, 32 worker threads): cycle main ↔ computation threads. Parallel initialization → +34.19%. Re-run shows load imbalance; finer task scheduling and long-running threads → +17.82%, 44.14% total (1.44×) (p. 537–538). Graph not shown.
- **Memcached 1.4.36** (memaslap): knot of worker threads, LRU and slab allocator lock contention. Finer locking: 354K → 547K RPS. Memcached 1.5.2 reaches 527K; plus slab fix 580K (p. 538). Table 1 says 1.64× (580/354).
- **MySQL 5.7.20** (TPC-C on RAM disk): knot of worker threads, contention. More buffer pages: 2,682 → 3,806 TPS (1.42×). Row contention left alone (p. 538).
- Memcached and MySQL details are only in the technical report [78] (p. 538).
- **Termination threshold (Figure 9, HBase)**: weights alone cut many edges but leave 20–30 even at high thresholds; knot detection cuts the rest down to a few. Same trend in ZooKeeper, HDFS, NFS, MySQL; BlockGrace and Memcached graphs were already simple (p. 538).
- Summary: most problems are classic. Many come from bad settings (thread count, outstanding-request limit, task granularity). They suggest apps should adapt such settings to the workload (p. 538).

#### 5.2 Comparison to existing tools (p. 538–539)

- COZ and SyncPerf do not support Java, so they only ran on NFS, BlockGrace, Memcached, MySQL.
- COZ: cannot virtually speed up I/O devices, so in NFS it points at grep's `kwset.c`. Deeper issue: slowing other code to "virtually speed up" a wait also slows the wait itself. COZ helps for BlockGrace-1 (init code) and partly for contention ("Maybe"). They call COZ and wPerf complementary.
- Off-CPU flame graph: the longest wait matched wPerf for HBase, NFS, BlockGrace; for the others the longest waits were rare events (GC threads, threads waiting for new connections). Figure 10 shows ZooKeeper, where the wPerf bottleneck is a narrow box.
- SyncPerf: matches on Memcached; nothing for NFS (no contention); wrong focus for BlockGrace (asymmetric contention instead of imbalance); crashed on MySQL.

#### 5.3 Overhead (p. 539–540)

- Average 5.1% slowdown. MySQL 14.64% (user-space busy-wait annotation is 9.9% of it), BlockGrace 8.04% (kernel events 3.1%, perf stacks 4.9%).
- Trace size from 3.6 MB (NFS) to 7.4 GB (MySQL) for 90 s. Analysis 5.1 s to 271.9 s. Parallel analysis on 32 threads cut HBase from 657.1 s to 110.6 s.
- Manual annotations: 7 lines in HBase (false wakeup), 12 lines in MySQL (busy waiting).

### 6. Related Work (p. 540)

- wPerf targets average throughput, not latency or rare anomalies (it cites X-ray, Mystery Machine, Canopy, Pivot Tracing, PCatch, Stitch as other sub-areas).
- On-CPU: sampling profilers, instrumentation, critical-path tools, COZ.
- Off-CPU: rank by wait length (perf, yourkit, jprofiler); lock-only metrics (Free-lunch, SyncProf, SyncPerf).
- SyncProf and SyncPerf also diagnose root cause and suggest fixes. wPerf does not.

### 7. Conclusion and Future Work (p. 540)

- Plan: extend to distributed systems by connecting wait-for graphs across nodes. Not done in this paper.

## Tables and figures explained

All figures and tables below were viewed as page images.

- **Figure 1 (p. 528):** timeline of A, B and the disk. You can see B and the disk alternate (funB/sync vs idle/write), so per-request cost is 5+5 ms. A's long "queue is full" gaps are a symptom, not the cause.
- **Figure 2 (p. 529):** wait-for graph A→B, B↔Disk. The knot is {B, Disk}. A is outside the knot, so its 80% waiting is ignored. This is the whole method in one small picture.
- **Figure 3 (p. 531):** four ways to weight nested waits. Only wPerf's version keeps A→B whole and gives B→C double weight 2·(t1−t0). The point: the edge that causes chains of waiting gets ranked higher.
- **Figure 4 (p. 534):** the cascade pseudocode (about 15 lines). Simple enough to reimplement on LTTng `sched_switch`/`sched_waking` events.
- **Table 1 (p. 535):** 7 apps, problem type, speedup, whether a fix is already known, and which special techniques were needed. Speedups: HBase 2.74× (known fix), ZooKeeper 4.83× (no known fix), HDFS 2.56× (known), NFS 3.9× (no), BlockGrace 1.44× (no), Memcached 1.64× (partially), MySQL 1.42× (known). Meaning: 3 of 7 match fixes already found by developers, which is the closest thing to a ground truth in the paper. The speedups measure how good the fix was, not how good the diagnosis was. A 4.83× number says the bottleneck was real, but a different fix could give a different number.
- **Figure 5 (p. 536):** HBase graphs (top 40 edges). (a) 10 Handlers: boxed knot of Streamer(Log), NIC, Handler*, RespProc(Log). (b) 60 Handlers: knot shrinks to Handler* (self-loop). Shows the bottleneck moving after a fix, which is a nice "re-run after fix" check.
- **Figure 6 (p. 536):** (a) read-only ZooKeeper: NIC alone is the bottleneck. (b) 0.1% write: knot Disk, SyncThread, JBDThread. (c) throughput vs write percent: default (1,000 outstanding) falls from about 100K RPS at 0% to about 45K at 0.1% and about 20K at 0.5% and stays near 15–18K up to 100% writes; with 10,000 outstanding it stays near 80K up to 10% writes and falls to about 43K at 100% writes (values read from the plot, approximate). Meaning: the gain is largest for read-heavy mixes with a few writes; for write-only the two lines are about 3× apart.
- **Figure 7 (p. 537):** HDFS NameNode knot Disk ↔ Handler*.
- **Figure 8 (p. 537):** NFS grep knot: NIC, Kworker(Send), Kworker(Recv), KworkerHP(Recv), Grep. Note that kernel worker threads appear as graph nodes, so the method sees inside the kernel path, not just the app.
- **Figure 9 (p. 538):** HBase edges vs termination threshold (0 to about 45). Total edges about 200. Edges above threshold fall fast to about 45 at threshold 10 and about 30 at 18. Edges in reported knot drop to about 10 at threshold 10 and a handful (about 3–5) at 18 and above. Meaning: weight trimming alone leaves too many candidates; knot detection is what removes the last 80–90%.
- **Table 2 (p. 538):** Can other tools find the same problem? Flame graph: Yes for HBase, NFS, BlockGrace-1/2; No for ZooKeeper, HDFS, Memcached, MySQL. COZ: only one clear Yes (BlockGrace-1), two Maybe. SyncPerf: Yes only on Memcached. This is a binary judgment by the authors, not a metric.
- **Figure 10 (p. 539):** ZooKeeper off-CPU flame graph. The wPerf bottleneck (fsync path) is a narrow tower, much narrower than the wide futex/GC waits. Visual proof that "widest = most important" fails.
- **Table 3 (p. 540):** slowdown, trace size, analysis time for 90 s. Average slowdown 5.1% is a plain mean of 7 values (2.84, 3.37, 3.40, 0.77, 8.04, 2.43, 14.64); median is 3.37%. MySQL's 14.64% is mostly user-space annotation, so pure kernel recording is cheaper.

## Key findings to cite (with page numbers)

- Up to 4.83× throughput gain guided by wPerf; 5.1% average recording overhead (p. 527).
- Waiting events with large local impact may not have a large global impact; in the toy example thread A waits 80% of the time but is not the cause (p. 528–529).
- If the wait-for graph has knots, at least one waiting event in each knot must be optimized to raise throughput (Theorem 3.2, p. 530).
- Recording at scheduler/IRQ level is more precise than syscall durations for knowing who waits for whom (p. 532).
- Kernel events used: `try_to_wake_up`, `switch_to`, soft IRQ entry/exit, via kprobe; perf stacks at 100 Hz (p. 532, 535).
- ZooKeeper: 0.1% writes cut throughput from 102K to about 44K RPS; root cause is batch limits counting reads (p. 536–537).
- Off-CPU flame graph longest waits matched wPerf in only 3 of 7 apps (HBase, NFS, BlockGrace) (p. 539).
- Analysis time up to 271.9 s and traces up to 7.4 GB for 90 s of MySQL (p. 540).
- Human step: reading knot call stacks takes "no more than a few hours" for someone who knows the app (p. 535).

## Quotable sentences

> "if thread B never waits for thread A, either directly or indirectly, then optimizing A's waiting events would not improve B" (p. 528)

> "In other words, each knot must contain a bottleneck." (p. 528)

> "this application is saturated while none of its threads or disks are fully saturated." (p. 528)

> "Longer waiting events are not necessarily more important." (p. 528)

> "Similar as most other profiling tools, wPerf does not provide any help in this step." (p. 535)

> "Similar as many other tools, wPerf does not provide such diagnosis functionality." (p. 540)

## Methodology weaknesses and things glossed over

- **Evaluation is "we fixed it and it got faster".** There is no labelled set of bottlenecks, no precision/recall, no false-positive count. One case per app. A reviewer of our paper would not accept this for us, but it is the norm in this systems line of work.
- **Authors are also the users.** The same people ran wPerf, read the call stacks, picked the fix and judged Table 2 ("Yes/No/Maybe"). No blind users, no user study, no time-to-diagnosis numbers beyond "a few hours" (p. 535).
- **No repeats or variance.** Throughput numbers are single values; no error bars, no number of runs (p. 535–538).
- **The theorem rests on idealised assumptions.** All threads are workers, every worker's throughput must rise. Real apps break this, and the background-thread rule (no I/O and summed CPU < 100%) is a heuristic with no validation (p. 531).
- **"No false negatives" claim is only as good as the weights.** It assumes local impact upper-bounds global impact, but the weights are approximations (device idle time from bandwidth/IOPS, NIC capped at line rate, symmetric waits argued to even out). None of this is measured (p. 530–533).
- **Device modelling is coarse.** Cannot tell two disks or two NICs of the same type apart (p. 532). NIC idle time ignores the network and remote service.
- **Manual parts are real.** Busy waiting and false wakeups need code changes; thread names were mapped by hand; final diagnosis is human. The tool narrows the search; it does not produce a root-cause statement.
- **Throughput only.** Not tail latency, not rare incidents, not faults. Many microservice incidents are latency or error problems, which wPerf does not target (p. 540).
- **Comparison is thin and partly unfair to tools.** COZ and SyncPerf could only run on 4 of 7 apps (no Java). SyncPerf failed on MySQL. Table 2 is a yes/no judgment.
- **NFS fix changes the setup** (two servers, eight greps), so the 3.9× measures a parallel deployment, not a fix to the diagnosed event (p. 537).
- **Memcached/MySQL details are pushed to a tech report** (p. 538), so these cases cannot be checked from the paper.
- **Kernel version, kprobe stability and container support are not discussed.** kprobes on internal functions like `try_to_wake_up` can break across kernels.

## Open questions the paper leaves

- How often does the knot contain the real root cause on labelled data? Our 1079 labelled runs with known injected causes could measure this directly for off-CPU problem types.
- Does it work across processes and containers (microservices) and across machines? The paper only plans this (p. 540). Our Sock Shop / Train Ticket kernel traces have cross-container wakeups (network, futex, epoll) that could test a container-level wait-for graph.
- Can the "human reads the call stacks" step be automated? This is exactly where an LLM agent with a blueprint could sit.
- Does it handle latency faults, injected delays (netem, toxiproxy), CPU throttling (cgroup), or memory pressure? cgroup throttling shows up as runnable/throttled time, which wPerf only treats as "need more cores".
- How stable are the knots across repeated runs of the same workload? No repeat data in the paper.
- Can it diagnose problems that are not throughput limits, such as deadlocks (a true cycle with no progress), fork storms or fd exhaustion?

## How we can use it

- **Related-work sentence (draft):** "Off-CPU analysis tools such as wPerf (Zhou et al., 2018) build a wait-for graph from kernel scheduling and wakeup events and report knots that must contain the throughput bottleneck, but they stop at a candidate set of edges and leave the diagnosis and the fix to a developer who reads call stacks. Our blueprints start from the same kernel signals and add a written decision rule and an agent that produces the root-cause statement."
- **Method to borrow:**
  - Wakeup-based wait-for edges: build waker→wakee edges from LTTng `sched_waking`/`sched_wakeup` plus `sched_switch` prev_state. We already record these on every run (full kernel profile). This could be a shared tool across our futex/lock, disk-sync, thread-pool and blocking-I/O blueprints.
  - Cascaded re-distribution for nested waits: about 15 lines of code (Figure 4), cheap to add to a tool so that the "who is really holding everyone up" thread ranks first.
  - Pseudo threads for devices: use block `block_rq_issue`/`block_rq_complete` and net IRQs to add disk/NIC vertices.
  - "Longest wait is not the cause" as an explicit limit line in our blueprints, with the 80% example as motivation.
  - Re-run after fix and check that the knot moves (HBase Figure 5): a validation idea for our controlled programs.
- **Compare with our results:**
  - wPerf hands a graph to an expert; our agent must output a named root cause. We can argue we cover the step wPerf explicitly leaves out (p. 535, p. 540).
  - wPerf's overhead (5.1% avg, kprobe + perf stacks) is a reference point for our LTTng collection overhead numbers.
  - Their analysis time (up to 272 s for 90 s, 7.4 GB) vs our tool run times on similar trace sizes.
  - We evaluate on labelled runs with injected faults and held-out test data; wPerf has no labels. This is a clear strength of ours to state.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids were given to me (to verify). Likely threats it raises:
  - "Why use an LLM when a provable graph algorithm (wPerf) finds off-CPU bottlenecks?" We should either run a wPerf-style knot baseline on our off-CPU problems, or argue clearly why it does not cover our problem set (latency faults, cgroup limits, network delays, multi-container).
  - "Your blueprints for lock contention / blocking I/O are just known recipes." wPerf's fix list (p. 535) shows these patterns are old; our novelty must be in encoding, selection and agent use, not in the pattern itself.
  - "Ranking by longest wait is wrong." If any of our tools rank by total off-CPU time, a reviewer can cite this paper. Check our tools.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link. wPerf is kernel-trace-based performance RCA: it uses scheduler switch and wakeup events plus soft-IRQ events (the same family of events we record with LTTng) to explain throughput bottlenecks in multi-threaded server apps. It has no agent and no LLM. Its human step (read knot call stacks, decide the cause, choose a fix, with a small list of fix patterns) is close to what our blueprints write down and what our agent does. Its wait-for graph is a strong candidate for a shared tool or a non-LLM baseline in our off-CPU blueprints. It does not cover microservices across containers or machines (only planned, p. 540), latency, or injected faults, which is where our work extends past it.

## To verify

- DOI: none printed on the paper; the USENIX page is the stable link. Check if a DOI exists before final bibliography.
- Technical report [78] (Ohio State) holds Memcached/MySQL details and all edge weights; not read here.
- Whether wPerf's code is public (the paper does not give a code link).
- PLAN.md weakness ids to map the reviewer threats above.
- Figure 6c and Figure 9 values in these notes are read from the plots and are approximate.

## Terms

- Off-CPU analysis: finding performance problems in the time a thread is not running on a CPU (waiting on locks, I/O, other threads).
- On-CPU analysis: finding which code uses the most CPU time while it runs.
- Wait-for graph: a graph where each thread (or device) is a node and an arrow A→B means A sometimes waits for B to wake it.
- Knot: a group of graph nodes that only reach each other, so there is no way out of the group; wPerf proves a bottleneck must sit inside each knot.
- Sink: a graph node with no outgoing arrows; here it means a thread that never waits, so its own execution is the limit.
- Strongly connected component (SCC): a largest group of nodes where every node can reach every other node.
- Cascaded re-distribution: wPerf's way of weighting edges, where time a waker itself spends waiting is added again to the waker's own edges, so the root of a waiting chain gets more weight.
- Local impact vs global impact: effect of a waiting event on the threads that wait for it vs its effect on the whole application's throughput.
- Worker thread / background thread: a thread whose work grows with the application's load vs one whose work does not (for example a heartbeat).
- Pseudo thread: a node that stands for a device (disk, NIC) in the wait-for graph.
- kprobe: a Linux feature to attach a probe to almost any kernel function at runtime.
- try_to_wake_up / switch_to: Linux kernel functions that wake a sleeping thread and swap which thread runs on a CPU.
- Soft IRQ: deferred interrupt work in the Linux kernel, used for network and block I/O completion.
- Busy waiting / spin lock: a thread loops checking a condition instead of sleeping, so the OS sees it as running.
- False wakeup: a thread is woken but its condition is still not true, so it sleeps again.
- vDSO: a Linux mechanism that lets user code read the clock without a system call.
- COZ (causal profiling): a profiler that estimates the gain from speeding up a code line by slowing everything else down.
- Off-CPU flame graph: a picture of call stacks where threads were blocked, with box width equal to total blocked time.
- SyncPerf: a tool that reports long or frequent lock contention.
- Bulk Synchronous Parallel (BSP): a model where all threads compute a phase, then wait at a barrier before the next phase.
