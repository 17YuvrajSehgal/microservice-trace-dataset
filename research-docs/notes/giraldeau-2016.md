# Wait analysis of distributed systems using kernel tracing (active path / critical path)

## Citation

- **APA:** Giraldeau, F., & Dagenais, M. (2016). Wait analysis of distributed systems using kernel tracing. *IEEE Transactions on Parallel and Distributed Systems*, 27(8), 2450-2461. https://doi.org/10.1109/TPDS.2015.2488629
- **In-text:** (Giraldeau & Dagenais, 2016)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/giraldeau-2016-wait-analysis/paper.pdf`
- **Version:** Published version (publisher PDF from the PolyPublie repository, p. 1 of the PDF is a repository cover sheet). Page numbers below are the printed journal pages 2450-2461. PDF page = journal page minus 2448 (journal p. 2450 = PDF p. 2).
- **Cite key:** giraldeau2016wait

```bibtex
@article{giraldeau2016wait,
  author  = {Giraldeau, Francis and Dagenais, Michel},
  title   = {Wait Analysis of Distributed Systems Using Kernel Tracing},
  journal = {IEEE Transactions on Parallel and Distributed Systems},
  year    = {2016},
  volume  = {27},
  number  = {8},
  pages   = {2450--2461},
  doi     = {10.1109/TPDS.2015.2488629}
}
```

## Why it matters for our paper (2–4 lines)

This is the base paper for "follow the wake-up to find who you waited for" on LTTng kernel traces. It is the origin of the critical-path analysis later used in the LTTng / Trace Compass world. Several of our blueprints (off-CPU, lock/futex, network wait, dependency outage, event-loop block) use the same idea by hand. Use it in related work (kernel-trace wait analysis) and in method (why sched_switch + wake-up + network events are enough to attribute blocking time). It encodes no expert diagnosis knowledge: it gives a path, a human still reads it.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool (with small case studies) |
| Data source | LTTng 2.4 kernel traces on Linux 3.13 (Ubuntu 14.04), custom kernel modules (p. 2453, 2455) |
| Scope (country, system, domain) | Distributed systems over TCP: a C RPC toy, Java RMI, Samba/CIFS, Django+Apache+PostgreSQL, Erlang echo, OpenMPI (p. 2455-2457) |
| Period | Not stated (experiments around 2014; manuscript received Dec. 2014, p. 2450) |
| Sample size (N, unit) | 5 use cases + 3 controlled experiments; overhead on 3 workloads; scalability up to 1,024 HTTP requests / ~500 MB trace (p. 2458) |
| Main method | Build an execution graph from scheduler, interrupt and TCP-packet events; compute the "active path" of one task by recursively following wake-up and packet edges backward through blocked intervals (p. 2453-2454) |
| Evaluation (metric, baseline) | Qualitative: does the active path look right in the viewer (no ground truth, no baseline tool). Quantitative only for cost: request latency with vs without tracing, daemon CPU, analysis runtime (p. 2457-2459) |
| Main finding (one line, with number) | Blocking + wake-up source recovers cross-host wait causes for several runtimes; tracing overhead is 18.3% worst case (tight RPC loop) and 5.1% on a web app; analysis is linear in trace size (p. 2458) |

## Section-by-section notes

### Abstract (p. 2450)

- Proposes "a new class of profiler" for distributed, heterogeneous systems. Instruction profilers (perf, OProfile, Valgrind) do not see waiting time and stay on one host.
- Key idea: blocking is "the fundamental mechanism to detect changes in the control flow". Uses only OS events: scheduling, interrupts, network.
- Output: the "active path" of a chosen task, shown in an interactive viewer.
- Overhead: worst case 18%, typical average about 5%. Analysis is linear in trace size.

### 1. Introduction (p. 2450-2451)

- Problem: in distributed systems a task waits for another task, local or remote. Profilers that sample CPU do not show this.
- Prior approaches and their gaps:
  - Middleware / library instrumentation (Magpie, Dapper, Stardust, Whodunit, MPE): works, but is tied to one runtime and costly to add for every framework.
  - System-call tracing (BorderPatrol, vPath, Fournier & Dagenais): not enough, because packets can be sent from any kernel code (interrupts, kernel threads, other syscalls).
  - Network-only tracing (tcpeval): cannot see what happens inside each host.
- Kernel tracing works with unmodified binaries and is system-wide.
- Five contributions: kernel instrumentation design (loadable modules, unmodified kernel); graph model + active path algorithm; experiments by host type, architecture, network; overhead and processing cost; two optimizations.
- Explicit non-goal: they do not recover request flow inside application protocols. Payload is a black box. If one thread serves many requests (user-level threads, event loops), you need extra user-space instrumentation to separate requests (p. 2450-2451). This is a big scope limit for microservices.

### 2. Analysis architecture (p. 2451)

- Eight steps: start tracing on every host, run, stop, gather traces, synchronize, build graph, compute active path, view (p. 2451).
- All hosts in the path must be traced. Otherwise the path is incomplete (p. 2451).

### 2.1 Operating system trace of a distributed system (p. 2451-2452)

- Four task states: running, preempted (ready but not on CPU), interrupted, blocked. All but running are lost progress (p. 2451).
- Preemption: blame goes to the tasks running on that CPU in that time (p. 2451).
- Blocking: the wake-up event names the cause. Two kinds:
  - wake-up from another task in kernel mode (mutex, pipe, IPC) -> the waker is the cause, improve the waker;
  - wake-up from an interrupt -> the IRQ vector names the device (timer, disk, NIC). For a network IRQ they match the packet back to the sending task on the other host (p. 2451).
- select() example: wake-up by local writer, by timer (timeout), or by network IRQ (remote sender). So the method does not depend on which syscall blocked or its arguments (p. 2451).
- Stated limit: busy-wait (spinlocks, polling in user space) is invisible to the OS. They argue most distributed apps block because network delay is much larger than CPU speed (p. 2451).
- Linux facts used: send and receive happen in kernel mode, either in a syscall or in softirq. Reception is in softirq, then the waiting task is woken. TCP ACKs are sent right after reception; retransmissions come from the timer softirq; heavy softirq load moves to ksoftirqd (p. 2451).
- Fig. 1 netcat example: follow wake-ups backward from the client's last poll() through FIN-ACK, server read(), SYN-ACK, client write(), etc. (p. 2451-2452).
- Instrumentation, Table 1 (p. 2452): three methods.
  - Existing tracepoints for scheduler and interrupts.
  - The stock sched_wakeup tracepoint runs on the target CPU inside an IPI, so the waker is lost. They add `sched_ttwu`, a kprobe on `try_to_wake_up()`, which fires on the waker's side before the IPI (p. 2452).
  - Netfilter hooks record TCP headers (`inet_sock_local_in` / `inet_sock_local_out`).
- LTTng chosen for per-CPU buffers, ns monotonic timestamps, no copy. They say perf could also work (p. 2452).

### 2.2 Trace synchronization (p. 2452-2453)

- Need: no global clock. Messages must not look like they arrive before they are sent (clock condition), and local durations must stay correct (p. 2452).
- NTP: ms accuracy, too coarse for µs Ethernet latency (p. 2452). Lamport clocks: order only, no durations, and invasive. Controlled Logical Clock: works but corrects locally per packet (p. 2452).
- Chosen: convex hull method. For each host pair, plot send/receive timestamps both ways, find min and max slopes that separate the two point sets, take the bisector. Gives a linear transform f(t) = mt + b (offset + drift) (p. 2453).
- Needs at least two points in each direction. Fails if clock drift is non-linear (traces longer than about one hour); then split into sub-intervals (p. 2453).
- More than two hosts: graph of hosts with transforms on edges, compose along a path to a reference host (Figs. 2, 3). Composed transforms do not guarantee ordering, but "in practice" error is below network latency (p. 2453). No number is given for this.

### 2.3 Trace analysis (p. 2453-2454)

- Execution graph: a 2-D doubly linked list. Horizontal edges = a task's states over time. Vertical edges = signals between tasks (wake-up or network packet). Every edge goes forward in time (p. 2453).
- Algorithm 1 (graph construction, p. 2453-2454):
  - sched_switch: close prev task's interval as running, close next task's interval as preempted.
  - sched_ttwu: close target's interval as blocked, close source's as running, add vertical wake-up edge source -> target. The source can be a per-CPU placeholder "interrupt task" when the wake-up happens in IRQ context.
  - irq/softirq/hrtimer entry/exit: push/pop a stack of interrupt placeholder tasks (handles nesting).
  - packet out: add vertex on sender, keep (packet, vertex) in an unmatched set. Packet in: if match, add vertex on receiver and a network edge. Adding the send vertex immediately keeps it O(n) (p. 2454).
- Algorithm 2 (active path, p. 2454): walk the chosen task forward. On a blocked edge that has an incoming wake-up, jump to the waker and walk it backward until the start of the blocked interval, prepending edges. If you hit an incoming packet, jump to the sender. If you hit another blocked edge, recurse. Then resume forward.
- Effect: the blocked time of the main task is replaced by what the waker (or remote sender) was doing during that time. This is a critical path, built only from wake-ups.
- Complexity: both steps O(n) in events (p. 2454).

### 3. Evaluation (p. 2454-2459)

- Three steps: single blocking call under different conditions; five real systems; cost (p. 2454).
- Setup: Ubuntu 14.04, Linux 3.13, LTTng 2.4. Local/VM machine Intel i7-4770, 16 GB. Bare-metal cluster: 4 nodes, dual-core AMD Opteron 246, 4 GB RAM, Gigabit Ethernet. Analyzer is Java / Eclipse plug-ins. Code on GitHub (p. 2455).

### 3.1 Effect of host type (p. 2455)

- wk-rpc: a minimal C RPC; server computes for a time the client asks for.
- Same host (loopback, softirq, no sync needed), two KVM VMs (sync needed, each VM scales TSC separately), two physical machines. All three give the same structure as Fig. 1 (p. 2455).
- Difference for large transfers: locally the client can be preempted inside sendto() by the receiver; remotely it blocks instead. Still visible in the trace (p. 2455).
- Shared memory: if programs detect same-host peers and use shared memory, behavior changes. If they synchronize with futex(), the wait is still captured, no need to trace memory (p. 2455). Relevant to our futex-based lock blueprints.

### 3.2 Effect of network conditions (p. 2455)

- tc adds 10 ms and 100 ms latency (Fig. 4). Network share of the path grows with latency, "as expected". No numbers given, only the figure.
- DNS lookups at the start stay unresolved (pink) because UDP and the DNS server are not traced. Only TCP is matched (p. 2455).
- Bandwidth test (apache + wget): almost all wait time is network delay, even without a limit, because of the TCP window and low server work (p. 2455). Not shown in a figure.

### 3.3 Effect of asynchronous processing (p. 2455-2456)

- Client busy-loops between send and receive (0%, 50%, 100% async). The blocking window shrinks; at 100% the client never blocks, so the active path never jumps to the server (Fig. 5a-c, p. 2456). So server work that overlaps client CPU work is not attributed. That is correct for critical path, but it means "no wait seen" does not mean "no dependency".
- Event loop with poll() timeout 16 ms: three timeouts (blue) then the real reply. Only the last interval is attributed to the server (Fig. 5d). The earlier wait is blamed on the timer, which misstates the real wait. Left as future work (p. 2456).

### 3.4 Use-cases (p. 2456-2457)

- 3.4.1 Java RMI: client waits twice for rmiregistry and three times for the compute server. RMI is synchronous, so results are "accurate" (p. 2456). Accurate is judged by eye.
- 3.4.2 Network share (Samba/CIFS): `ls` waits twice on the file server, in newstat() and getdents(). The kernel daemon cifsd receives the reply and wakes ls. Only visible because tracing is system-wide (p. 2456).
- 3.4.3 Web application: Django poll app, Apache + mod_wsgi + PostgreSQL, each tier in its own KVM. Control flow switches often between the apache worker and postgres; near the end postgres blocks in fdatasync() (disk flush tied to the SQL UPDATE) (p. 2456-2457).
- 3.4.4 Erlang echo: 10 round trips across two VMs; works. The last round trip does not reach the server because the client was preempted just before blocking, so the blocking window was smaller (p. 2457). This shows a fragility: attribution depends on when the task blocks, not on the real dependency.
- 3.4.5 MPI: OpenMPI barrier busy-waits (non-blocking poll() in a loop). Kernel view shows it as normal running. They needed user-space instrumentation (MPE-style) to see the wait (Fig. 10). mpi_yield_when_idle only adds sched_yield. OpenMP with OMP_WAIT_POLICY=PASSIVE blocks, and then the method works with no user-space instrumentation (p. 2457).

### 3.5 Analysis cost (p. 2457-2458)

- Cost per event about 200 ns. Overhead ratio scales with event rate (p. 2457). CPU governor set to performance.
- netperf 16 KiB messages: 424 Mbit/s with and without tracing. No measurable throughput loss (p. 2458).
- wk-rpc tight loop, 32-byte messages: latency +18.3%, 155.9 to 190.8 µs (mean diff 34.9 [95% CI 34.7-35.1], p < 0.01). Fig. 11 shows a near constant shift plus a small second mode about 5 µs below the main one, not explained (p. 2458). Note: the text extraction rendered the unit as "ms"; the page image shows µs.
- wkdb (Django): +5.1%, 116.3 ms to 122.5 ms (mean diff 6.3 [95% CI 4.8-7.7], p < 0.01) (p. 2458).
- Trace consumer daemon: 0.8% to 8.2% of one CPU, proportional to event rate (R² = 0.91) (p. 2458).
- Fig. 12: interrupt events are the most frequent in all three workloads (p. 2458).
- Scalability: up to 1,024 requests, about 500 MB trace, trace in page cache. Linear. Reading the trace is about half of graph build time. Graph build is two orders of magnitude slower than path extraction. Path for the largest trace in under 0.5 s (p. 2458).

### 3.6 Analysis optimizations (p. 2459)

- Memory: unmatched packets pile up when traces are skewed. Fix: shift traces to a common origin, coarse convex-hull sync until all hosts connected with transform precision better than 1% (checked with weighted quick-union), drop packets unmatched after a delay, then do the normal sync. Peak memory 319x lower on a 126 MB three-tier trace, same precision, at +16.8% processing time (95% CI 14.5-19.1%, t(10) = 14.1) (p. 2459).
- Fast timestamp transform: double-precision multiply on ~10^18 ns timestamps is not monotonic, so they had used Java BigDecimal. New integer method (Algorithm 3): scale slope by 2^30, work on (t - t0), recompute the constant about once per second of trace. Micro-benchmark on 2^25 timestamps: 10.1 s to 65 ms, 155x faster. On real trace reading: 20.8% faster (95% CI 16.4-25.3%, t(10) = 9.2) (p. 2459).

### 4. Future work (p. 2460)

- Cut overhead by replacing IRQ entry/exit events with per-event context (net effect unknown).
- Graph memory grows with events; propose an incremental bottom-up tree of blocking intervals that frees vertices once resolved.
- Cold page cache was only 2% slower, so the analysis is CPU bound; parallel processing could help.
- Link the active path to source code with user-space tracing, stack sampling and counters.

### 5. Related work (p. 2460)

- Hollingsworth critical path: propagates CPU time along messages; ignores I/O wait.
- Panappticon: user + kernel instrumentation on Android; client only.
- tcpeval: critical path of TCP from packets; one flow, two hosts, NTP, no view inside hosts.
- Request tagging (Magpie, Dapper): server-side frameworks only, not the client.
- MPE/Jumpshot: MPI only.
- BorderPatrol (libc interposition, fails on static binaries), vPath (hypervisor syscalls), Fournier & Dagenais kernel tracing. All syscall-based methods assume things about communication that do not hold in general.

### 6. Conclusion (p. 2460)

- Blocking marks control-flow change; wake-up source names the cause. Works on convex-hull-synchronized traces, across many runtimes, with "moderate" impact.

## Tables and figures explained

All figures and Table 1 were looked at as page images.

- **Fig. 1 (p. 2452):** netcat TCP session. (a) server and client states (blocked, syscalls) with interrupt rows and packets S, SA, A, PA, FA between hosts. (b) the resulting task flow: the client's active path alternates between client CPU, network segments and short server CPU bursts. Meaning: the client's long blocks are almost all network or server time, and the path tells you which.
- **Table 1 (p. 2452):** the ten events needed: sched_ttwu (kprobe), sched_switch, hrtimer_expire_entry/exit, irq_handler_entry/exit, softirq_entry/exit (tracepoints), inet_sock_local_in/out (netfilter). Meaning: a small event set is enough. No syscall events, no block I/O events, no page-fault events.
- **Figs. 2-3 (p. 2453):** three hosts synced by chaining pairwise transforms to a reference. Illustration only.
- **Fig. 4 (p. 2455):** wk-rpc with natural, 10 ms and 100 ms latency. The pink (unresolved network) part of the client grows a lot at 100 ms; the green server burst is the same size. Meaning: the path correctly shifts blame to network as latency grows. No numbers.
- **Fig. 5 (p. 2456):** (a) 0% async: the client path is almost all server CPU. (b) 50%: half client CPU, half server. (c) 100%: all client CPU, the server is gone from the path. (d) event loop: long blue timer waits, only the final part attributed to the server. Meaning: the path is a critical path, not a dependency graph. Overlapped work and timeout-chopped waits are lost or misattributed.
- **Fig. 6 (p. 2456):** Java RMI: client path jumps to rmiregistry and server several times. Qualitative.
- **Fig. 7 (p. 2456):** CIFS ls: path goes ls -> cifsd -> smbd and back. Qualitative.
- **Fig. 8 (p. 2457):** Django POST: python client, apache2 workers, postgres processes in three VMs; many jumps between apache and postgres, long purple fdatasync at the end. Meaning: the slow part at the end is the DB disk flush. No timing numbers in the text.
- **Fig. 9 (p. 2457):** Erlang beam.smp ten round trips; the last one does not reach the server.
- **Fig. 10 (p. 2457):** MPI: user-space trace (green run, red wait per thread) below, kernel trace of thread 1 above. The kernel only shows running plus many poll() calls. Meaning: busy-wait hides the wait from kernel-only analysis.
- **Fig. 11 (p. 2458):** latency density for wk-rpc, tracing disabled peak near 156 µs, enabled near 188 µs. Shift of about 35 µs per request, shape kept. This is a worst case: a request does almost nothing but generate traced events.
- **Fig. 12 (p. 2458):** event mix per workload. Read from the bars (approximate, my reading): interrupts about 64% (netperf), 61% (rpc), 58% (wkdb); scheduler about 13%, 24%, 32%; network about 23%, 15%, 10%. Meaning: interrupt entry/exit events cost the most, so they are the first target to trim.
- **Fig. 13 (p. 2458):** analysis time vs number of requests (up to 1,024). Read from the plot (approximate): build about 55 s, read about 28 s, extract about 0.43 s at 1,024 requests. All linear. Meaning: a ~500 MB trace takes about a minute to build in their Java tool; the path query itself is cheap.

## Key findings to cite (with page numbers)

- Waker identity is lost with the stock sched_wakeup tracepoint because it runs on the target CPU inside an IPI; they add a kprobe on try_to_wake_up() (p. 2452).
- Ten kernel events (scheduler, interrupt, TCP netfilter) are enough to build the active path (Table 1, p. 2452).
- Graph construction and active path extraction are both O(n) in events (p. 2454), confirmed up to 1,024 requests / ~500 MB (p. 2458).
- Tracing overhead: +18.3% latency in a tight 32-byte RPC loop (155.9 to 190.8 µs), +5.1% for a Django web request (116.3 to 122.5 ms) (p. 2458).
- Tracing cost about 200 ns per event (p. 2457); consumer daemon 0.8-8.2% of one CPU (p. 2458).
- Interrupts are the most frequent event type in all workloads (p. 2458).
- Two-step sync cuts peak memory 319x (p. 2459); integer timestamp transform 155x faster than BigDecimal (p. 2459).
- Busy-wait (OpenMPI barrier) is invisible to the method (p. 2457); full asynchrony removes the server from the path (p. 2456).

## Quotable sentences

> "The key idea is that the event unblocking the task (thereafter referred as the wake-up event) indicates the cause of the wait, which is unknown a priori and is non-deterministic in general." (p. 2451)

> "Busy wait in user-space is not visible from the operating system." (p. 2451)

> "In other words, even the most trivial program ls can indirectly be a distributed program." (p. 2456)

> "We define the active path of execution as the execution path where all blocking edges are substituted by their corresponding subtask." (p. 2454)

## Methodology weaknesses and things glossed over

- **No ground truth and no accuracy metric.** Correctness of the active path is judged by looking at figures ("produces accurate results", p. 2456). No injected fault, no known root cause, no comparison to another tool. Our labelled fault runs are stronger evidence.
- **"Typical average overhead about 5%" (p. 2450) rests on one app (Django, p. 2458).** The 18% worst case is one micro-benchmark. No repeats count is given for the latency tests, only CIs. The t(10) for optimizations suggests 11 runs (p. 2459), but this is my inference.
- **Old hardware and kernel** (Linux 3.13, LTTng 2.4, 2004-era Opteron nodes, p. 2455). The kprobe on try_to_wake_up() was needed then; modern kernels have a sched_waking tracepoint fired on the waker side (my knowledge, not in the paper; to verify). Numbers are not transferable to our 2026 setup.
- **Only TCP is matched.** UDP (DNS) stays unresolved (p. 2455). Containers, veth, overlay networks and NAT are not discussed; packet matching across namespaces may break. Not tested.
- **One thread, many requests is out of scope** (p. 2450-2451). Event loops, thread pools, Go/Node runtimes are common in microservices. Fig. 5d already shows event-loop timeouts break attribution (p. 2456).
- **Preemption blame is only stated** ("can be assigned to the tasks running on the corresponding CPU", p. 2451). The active path algorithm does not actually follow preemption to the preemptor; it only follows blocking. CPU contention from a noisy neighbour therefore shows as "preempted" on the path with no named culprit.
- **Interrupt-context wake-ups for disk/timer stop at the device.** fdatasync is shown as a purple block (p. 2457), but there is no link from the disk IRQ to who else filled the disk queue. Block I/O events are not in Table 1.
- **Attribution depends on timing**: in Erlang the last round trip loses the server because of a preemption just before blocking (p. 2457). The same dependency can be visible or not from run to run. Not quantified.
- **Clock sync error not measured.** "In practice ... no inversion occurs" (p. 2453) without data.
- **Scalability tested only to ~500 MB** with the trace in page cache (p. 2458). Graph is fully in memory; they admit limited memory scalability (p. 2460). Our runs have millions of events.
- **Overhead of the custom kprobe and netfilter hooks is not separated** from tracepoint cost.

## Open questions the paper leaves

- How often is the active path correct when the root cause is known? — Yes, our labelled fault runs could test a critical-path tool against ground truth.
- How to attribute waits in event loops and thread pools without user-space instrumentation? — Partly; our event_loop_block blueprint and Node/Go services hit this case.
- How to name the culprit of preemption (CPU contention) and of disk waits? — Our noisy-neighbour / cpu-cap / disk blueprints do this with separate rules; we could report where pure wake-up following fails.
- Does packet matching work across container network namespaces and veth pairs? — Our Docker-based Sock Shop / Train Ticket traces could show this, if net events are in our profile (to verify).
- Can the graph be built in constant memory? — Not our topic.

## How we can use it

- **Related-work sentence (draft):** "Giraldeau and Dagenais (2016) recover wait causes across hosts from kernel traces alone by following the wake-up source of each blocked interval, producing the active (critical) path of a task. Their output is a path a human must read; it encodes no diagnosis knowledge and was checked only by inspection. Our blueprints reuse wake-up reasoning but add a decision rule and are scored on labelled faults."
- **Method to borrow:** the rule "blocked interval -> waker (task or IRQ vector) -> recurse" as a formal basis for our off-CPU / wait blueprints. Cite it when a tool says "thread X blocked N ms, woken by Y". Also the event set in Table 1 as a minimal list to check against our kernel_profile.
- **Compare with our results:** their overhead (+5.1% web, +18.3% tight RPC, p. 2458) is a reference point for our LTTng overhead numbers, with the caveat of very different hardware and kernel.
- **Weakness or reviewer comment of ours it helps fix:** a reviewer may ask "why an LLM and blueprints, when critical-path analysis already exists?" Answer from this paper: critical path gives a path, not a verdict; it misses busy-wait, async overlap, event-loop timeouts and preemption culprits (p. 2451, 2456, 2457), and it was never scored against known root causes. A reviewer may also ask us to use critical path as a baseline. Consider it (Trace Compass has an implementation; to verify which version and whether it handles containers). No PLAN.md ids checked.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link. This is a core kernel-tracing wait-analysis paper from the LTTng group, on LTTng. It shows that sched_switch + wake-up + IRQ + TCP packet events can explain where a request's time went across hosts. Our blueprints for futex locks, dependency outage, network delay and event-loop block rely on the same wake-up reasoning. Its listed blind spots (busy-wait, asynchrony, event loops, one thread for many requests, unresolved UDP) are exactly the places where our blueprints need other signals, and they give us honest "limits" text for those blueprints. No agentic or LLM part.

## To verify

- Whether modern kernels' `sched_waking` tracepoint (and LTTng's `sched_waking` event) gives the waker context, so the kprobe is no longer needed (my knowledge, not from the paper).
- Whether our kernel profile records the network events needed for packet matching (Table 1 uses custom netfilter probes, not stock LTTng events).
- Which Trace Compass version ships the critical path analysis derived from this work, and whether it supports containers (not stated in the paper).
- Number of repeats in the overhead experiments (not stated; t(10) in Section 3.6 suggests 11 runs there).
- Exact GitHub repo URL: reference [21] gives only https://github.com/giraldeau/ (p. 2461).

## Terms

- Active path: the chain of work a task really waited on, built by replacing each blocked interval with what the task's waker was doing during it.
- Critical path: the longest chain of dependent work that sets the total completion time of a request.
- Wake-up event (sched_ttwu / try_to_wake_up): the kernel action that moves a blocked thread back to runnable; the code doing it shows who ended the wait.
- IPI (inter-processor interrupt): a signal one CPU sends to another, here used to wake a task on a different CPU.
- kprobe: a dynamic hook placed on almost any kernel function to record an event without changing the kernel source.
- Netfilter hook: a kernel callback on the network path, used here to log TCP packet headers in and out.
- softirq: deferred interrupt work in the Linux kernel, where most packet receive and send processing happens.
- ksoftirqd: a per-CPU kernel thread that runs softirq work when there is too much of it to do inline.
- Busy-wait: waiting by looping on the CPU instead of sleeping, so the OS sees it as normal running.
- Convex hull synchronization: a method to align clocks of two hosts by fitting a line (offset and drift) between send and receive timestamps of packets exchanged in both directions.
- Clock condition: the rule that a message must never appear to be received before it was sent after clocks are aligned.
- Execution graph: a graph where each thread is a line of state intervals and vertical edges are wake-ups or network packets between threads.
- Preempted state: the thread is ready to run but another thread holds the CPU.
