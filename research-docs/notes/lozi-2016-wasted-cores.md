# The Linux Scheduler: a Decade of Wasted Cores

## Citation

- **APA:** Lozi, J.-P., Lepers, B., Funston, J., Gaud, F., Quéma, V., & Fedorova, A. (2016). The Linux scheduler: A decade of wasted cores. In *Proceedings of the Eleventh European Conference on Computer Systems (EuroSys '16)*, April 18-21, 2016, London, United Kingdom. ACM. https://doi.org/10.1145/2901318.2901326
- **In-text:** (Lozi et al., 2016)
- **PDF:** `research-docs/papers/blueprint-references/1 host-cpu-saturation (anomaly_cpu)/The Linux Scheduler- a Decade of Wasted Cores.pdf`
- **Version:** Published (EuroSys '16 camera-ready, ACM copyright block on p. 1). Page numbers below are PDF pages 1-16, not the proceedings page numbers.
- **Cite key:** lozi2016wastedcores

```bibtex
@inproceedings{lozi2016wastedcores,
  author    = {Lozi, Jean-Pierre and Lepers, Baptiste and Funston, Justin and Gaud, Fabien and Qu{\'e}ma, Vivien and Fedorova, Alexandra},
  title     = {The Linux Scheduler: a Decade of Wasted Cores},
  booktitle = {Proceedings of the European Conference on Computer Systems (EuroSys '16)},
  year      = {2016},
  address   = {London, United Kingdom},
  publisher = {ACM},
  pages     = {},
  doi       = {10.1145/2901318.2901326}
}
```

First author and year confirmed from p. 1: Jean-Pierre Lozi, EuroSys '16 (2016). The full proceedings title and the article/page numbers are not printed in the PDF (see "To verify").

## Why it matters for our paper (2-4 lines)

This is the classic mechanism reference for "CPU looks busy, but threads still wait": it shows that runqueue waiting and idle cores can co-exist, and that only fine-grained scheduler traces (per-core runqueue size, wakeup placement, migrations) reveal it. For blueprint 1 (host CPU saturation, anomaly_cpu) it gives the core invariant the decision rule must separate: true saturation (every core busy and runqueues long) versus wasted cores (some cores idle while others have waiting threads). Use it in the method section (blueprint mechanism and signal) and in related work on kernel tracing for performance diagnosis.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical systems study + bug fixes + two tools (sanity checker, visualizer) |
| Data source | Their own kernel instrumentation of Linux CFS (custom event array) + SystemTap profiles, on one machine |
| Scope (country, system, domain) | Linux kernel CFS scheduler, kernels 3.17 to 4.3 (p. 2), multi-node NUMA servers |
| Period | Not stated as a period; bugs date from kernel 2.6.32+ to 3.19+ (Table 4, p. 11) |
| Sample size (N, unit) | 4 bugs; 9 NAS benchmark apps, kernel make + R, TPC-H on a commercial DB; one 64-core 8-node AMD Opteron machine (Table 5, p. 10) |
| Main method | Find long-lasting violations of the "no idle core while threads wait" invariant, then trace and visualize scheduler events to find the root cause; patch and re-measure |
| Evaluation (metric, baseline) | Execution time with bug vs. with fix (speedup factor); TPC-H time averaged over five runs (Table 2, p. 9) |
| Main finding (one line, with number) | Scheduler bugs leave cores idle while threads wait; typical loss 13-24%, up to 138x for lock-heavy apps (p. 1) |

## Section-by-section notes

### Abstract

- The scheduler must keep one simple invariant: ready threads run on available cores. Linux often breaks it; "Cores may stay idle for seconds while ready threads are waiting in runqueues" (p. 1).
- Effects: many-fold slowdown for synchronization-heavy scientific apps, 13% higher latency for kernel make, 14-23% lower TPC-H throughput on a commercial database (p. 1).
- Conventional testing and debugging tools do not catch these bugs. The authors built an online invariant checker and a visualizer, both portable and with "negligible overhead" (p. 1).

### 1. Introduction

- By 2000, scheduling was seen as solved. Multicore, NUMA and energy concerns made the scheduler complex and "often broken" (p. 1).
- Four bugs, all with the same symptom: cores idle while runnable threads wait. Typical loss 13-24%, corner cases up to 138x; "Energy waste is proportional" (p. 1).
- Footnote: this happens even when the scheduler is not set to save power on purpose (p. 1).
- Short-term idle-while-waiting is normal (thread exit, block, create, wake). Only long-term occurrence is a bug, because CFS is work-conserving (p. 2).
- Key detection point: in TPC-H, each episode lasted "only a few hundreds of milliseconds", too short for htop, sar or perf, but together they slowed the worst query by 23% (p. 2).
- The bugs were found by accident, while evaluating TPC-H for another project (p. 2).

### 2. The Linux Scheduler

**2.1 Single CPU.** CFS is weighted fair queueing. Each thread gets a timeslice share of a fixed period in proportion to its weight (niceness). Threads build up vruntime (runtime divided by weight). The runqueue is a red-black tree ordered by vruntime; the leftmost thread runs next (p. 2).

**2.2 Multicore.** Per-core runqueues are used so context switches stay local and fast. Runqueues must then be balanced, by a periodic load balancer, an "emergency" balance when a core goes idle, and placement logic at thread creation and wakeup (p. 2-3).

**2.2.1 Load metric and algorithm.**
- Load is not thread count. It combines weight and average CPU use. With cgroups (since 2.6.38) a thread's load is also divided by the number of threads in its cgroup. Autogroup puts processes from different ttys into different cgroups (p. 3).
- Balancing is hierarchical over "scheduling domains" (SMT pair, NUMA node/LLC, nodes 1 hop apart, nodes 2 hops apart) (p. 3-4, Figure 1).
- Algorithm 1 (p. 4): per domain, one designated core (first idle core, else first core) computes the *average* load of each scheduling group, picks the busiest group, and steals from its busiest core only if busiest group load > local group load.

**2.2.2 Optimizations.**
- Only the designated core runs the balancer for a domain (p. 4).
- Tickless idle (since 2.6.21, default on): idle cores are not woken by the tick. An overloaded core must wake one idle core to act as the "NOHZ balancer" for all tickless idle cores (p. 5).
- Wakeup placement: a woken thread goes to the idlest core, but if a waker thread woke it, cores sharing a cache with the waker are preferred (p. 5).

### 3. Bugs

**3.1 Group Imbalance** (p. 5-6)
- Setting: 64-core 8-node NUMA server; `make -j64` plus two single-thread R processes, each from a different ssh tty (p. 5).
- Symptom (Figure 2a): two nodes have cores with one or zero threads, other nodes have many cores with two threads (p. 5).
- Cause: autogroup divides load by thread count, so a make thread has about 64x less load than an R thread (p. 5). The balancer compares group *averages*. The one heavy R thread raises its node's average, hiding the idle cores on that node, so they do not steal from overloaded nodes (p. 5).
- Fix: compare the *minimum* load of groups instead of the average. Same cost; no extra ping-pong migrations "in our experience" (p. 6).
- Impact: make finishes 13% faster, R unchanged. With NAS lu (60 threads) plus four R processes, lu ran 13x faster, super-linear because the bug made lock contention worse when lu threads shared a core (p. 6).

**3.2 Scheduling Group Construction** (p. 6-7)
- Trigger: an app pinned (taskset / numactl) to two nodes that are two hops apart, e.g. Nodes 1 and 2 (p. 6).
- Cause: groups are built from Core 0's point of view. Groups become {0,1,2,4,6} and {1,2,3,4,5,7}; Nodes 1 and 2 are in both, so averages are equal and Node 2 never steals (p. 6-7). Since threads are created on the parent's node, the app runs on one node only.
- The bug came from a NUMA optimization (extra hop levels to keep threads near their node) (p. 7).
- Fix: build groups from each core's own perspective (p. 7).
- Impact: Table 1, 1.33x to 27x (p. 7). Slowdown beyond the expected 2x comes from spinlocks and spin-barriers: a lock holder is descheduled and a spinner burns its slice (p. 7).

**3.3 Overload-on-Wakeup** (p. 7-9)
- Symptom: a sleeping thread wakes up on an overloaded core while cores on other nodes are idle (p. 7).
- Cause: in `select_task_rq_fair`, if the waker runs on the same node as where the sleeper slept, only that node's cores are considered (cache reuse) (p. 7).
- Trigger: commercial DB, 64 workers (1 per core), TPC-H. Autogroups disabled to isolate this bug from Group Imbalance (p. 8).
- Chain: a sub-millisecond kernel/background task (logging, IRQ handling) lands on a DB thread's core; the balancer moves a DB thread (not the transient one) to another node; that node now has one extra DB thread forever, because wakeups stay local (p. 8).
- Why recovery takes ms to seconds: the balancer cannot tell short-term idle cores (DB thread briefly sleeping) from long-term idle cores. Migrating to a short-term idle core does not help. Recovery happens only when, by luck, a long-term idle core is the designated one (p. 8).
- Fix: wake on the thread's last core if idle; else on the core idle the longest; else the old algorithm. Applied only when the power policy forbids low-power states. Constant time, since the kernel already keeps an idle-core list (p. 8).
- Impact: Table 2 (p. 9). Threads wait for "straggler" threads that share a core, so whole-app gaps appear (Figure 3) (p. 9).

**3.4 Missing Scheduling Domains** (p. 9-10)
- Trigger: disable then re-enable a core through /proc. After that, no balancing between NUMA nodes at all (p. 9).
- Cause: a refactoring dropped the call that rebuilds cross-node domains; the domain count variable is set to the in-node count, so the loop in Algorithm 1 exits early (p. 9).
- Effect: new threads stay on their parent's node. Since processes come from one root (sshd), all new threads run on one node (p. 9).
- Impact: Table 3, 4x to 137.59x with 64-thread NAS apps (p. 9-10). Expected about 8x (one node of eight); super-linear for lock and barrier heavy apps (p. 10).

**3.5 Discussion** (p. 10)
- History: O(n) scheduler, then O(1) in 2001, then CFS in 2007 (O(log n)). Each new design gathered hacks. A clean redesign is "not a long-term solution" (p. 10).
- Linux 4.3 has a new simpler load metric, but the authors confirmed with their tools that Group Imbalance is still present (p. 10).
- Code review might catch the two "easier" bugs but did not (p. 10).
- Short idle periods "move around" between cores, so htop, sar and perf miss them. Performance testing usually runs one app on a dedicated machine, so multi-app triggers are not tested (p. 10).

### 4. Tools

**4.1 Online Sanity Checker** (p. 10-12)
- Algorithm 2: for each idle core CPU1 (nr_running = 0), if any CPU2 has nr_running >= 2 and CPU1 could steal from it (can_steal, e.g. affinity allows), start monitoring (p. 11).
- Unlike an assert, it must ignore short transient violations and catch long ones (p. 11).
- Check every S = 1 s. If violated, watch migrations, forks and exits for M = 100 ms; if not fixed in that window, flag a bug and record a profile (p. 11).
- Why 100 ms: the balancer runs every 4 ms but may need several hierarchical passes; 100 ms is chosen to "virtually eliminate" false positives (p. 11).
- Overhead: under 0.5% with up to 10,000 threads at S = 1 (p. 11).
- Detection probability for short repeating violations (Overload-on-Wakeup, hundreds of ms) depends on the fraction of time spent in the bad state (p. 11).
- After detection: SystemTap profiles all load-balancing functions (`load_balance`, `select_task_rq_fair`) with statements and variable values, for 20 ms, because SystemTap costs about 7% (p. 11-12).
- Port from 3.17 to 4.3: one line changed (p. 12).

**4.2 Scheduler Visualization tool** (p. 12)
- Records every change, no sampling, into a static global in-memory array (p. 12):
  1. runqueue size: hooks in `add_nr_running` / `sub_nr_running` (timestamp, core, new size);
  2. runqueue load: hooks in `account_entity_enqueue` / `account_entity_dequeue`;
  3. cores considered: hooks in `select_idle_sibling`, `update_sg_lb_stats`, `find_busiest_queue`, `find_idlest_group` (bit mask of cores looked at).
- Under 150 lines of kernel code; 20 bytes per event (p. 12).
- Rate for the DB workload: about 60,200 + 58,000 + 68,000 = 186,200 events/s, i.e. 3.6 MB/s on 64 cores (p. 12). Only active after a bug is detected.
- The text says "Figures 2, 4, and 5 are examples of these plots" (p. 12). Figure 4 is the topology diagram, so this is likely a typo for Figure 3.

### 5. Lessons Learned (p. 12-13)

- Optimizations for modern hardware turned the scheduler into "a complex monster" (p. 12).
- Many research scheduling ideas (contention-aware, NUMA, asymmetric cores, power) are not adopted because there is no safe way to combine them (p. 12-13).
- Proposal: a modular scheduler; a core module keeps the basic invariant, optimization modules only suggest. Combining conflicting suggestions is an open problem (p. 13).
- Visualization is crucial. Without it, developers "only summarize and aggregate the information available in the traces, which obscures outliers" (p. 13). What to show, when the user does not know what to look for, is an open problem (p. 13).

### 6. Related Work (p. 13-14)

- Performance bugs: Linux Kernel Performance project (2005), Boyd-Wickizer et al. scalability bugs, Harji et al. (p. 13).
- LITMUS-RT scheduler regression testing does not cover CFS or blocking (p. 13).
- Performance assertions (Perl & Weihl) and I/O models (Shen et al.) do not fit, because short imbalances are normal (p. 13).
- Race/deadlock detectors, invariant checkers (D3S, Likely Invariants, ExpressOS), model checking and formal verification cannot reason about time-limited invariant violations (p. 13-14).
- Tracing: ETW, DTrace, Ftrace, SystemTap, KernelShark exist. The novelty is to trigger detailed tracing only during an invariant violation, since always-on tracing produces mostly non-buggy data "with no way to jump to the buggy sections" (p. 14).

### 7. Conclusion (p. 14)

- The scheduler breaks the work-conserving invariant; threads can be stuck for seconds; fixes and tools at http://git.io/vaGOW (p. 14).

### References (p. 14-16)

- 46 references. Read through; no appendix.

## Tables and figures explained

- **Figure 1 (p. 4, seen as image):** 32-core, 4-node example of scheduling domains around core 0. Only a diagram; no results.
- **Algorithm 1 (p. 4, seen):** the simplified balancer. The key detail is line 11 (group *average* load), which is the root of two bugs.
- **Figure 2 (p. 6, seen):** heatmaps over 17.5 s, cores on the y axis grouped by 8 nodes. (a) runqueue size: nodes 0 and 4 show many white (idle) and single-thread cells, other nodes are green with red (2+ threads) dots. (b) load: a few cores (the R threads) show a dark high-load line; everything else is pale. This is why the average-based balancer is fooled. (c) after the fix: almost solid green (one thread per core). Meaning: thread count per core is the visible symptom; load per core explains why the balancer did nothing.
- **Figure 3 (p. 7, seen):** 450 ms of the TPC-H run. Two marked bug instances: first, one idle core and one overloaded core; second, three idle and three overloaded. Purple squares mark "Thread wake-up on a non-idle core". White vertical gaps across many cores show threads all waiting for stragglers. After about 340 ms (the right part) the bug resolves and the gaps disappear. Meaning: the signal is wakeups placed on busy cores at the same time other cores are idle, over hundreds of ms.
- **Figure 4 (p. 6, seen):** the 8-node AMD topology; Nodes 1 and 2 are two hops apart.
- **Figure 5 (p. 9, seen):** 0.7 s; Node 1 cores all orange (2 threads each); core 0 runs a failed balance every 4 ms and only looks at its own node (blue ticks). Meaning: the balancer runs, but its search scope is wrong. You see it only if you trace which cores were considered.
- **Table 1 (p. 7, seen):** Scheduling Group Construction bug, NAS apps pinned with `numactl --cpunodebind=1,2`. Speedups from fixing: is 1.33x, bt 1.75x, ft 1.92x, ep 2x, mg 2.03x, sp 2.23x, cg 2.73x, ua 3.63x, lu 27x (1040 s vs 38 s). About 2x is what losing half the cores predicts; ua and lu go far beyond because of spinning on descheduled lock holders.
- **Table 2 (p. 9, seen):** commercial DB, mean of five runs. TPC-H Q18: 55.9 s with no fix, 48.6 s (-13.1%) with Group Imbalance fix, 43.5 s (-22.2%) with Overload-on-Wakeup fix, 43.3 s (-22.6%) with both. Full TPC-H: 542.9 s, 513.8 s (-5.4%), 471.1 s (-13.2%), 465.6 s (-14.2%). Meaning: Overload-on-Wakeup is the main cost here; the two fixes barely add (Group Imbalance occurs only at the core-pair level here, p. 9). No variance or confidence interval is given, so small differences (e.g. 43.5 vs 43.3 s) cannot be judged.
- **Table 3 (p. 9, seen):** Missing Scheduling Domains bug, 64-thread NAS apps after one core was disabled and re-enabled. Speedups 4.0x (ep) to 137.59x (lu: 2196 s vs 16 s); cg 24.90x, ua 64.27x. About 8x is expected from using one node of eight; values above that again come from lock/barrier effects.
- **Table 4 (p. 11):** summary: Group Imbalance (2.6.38+, all apps, max 13x), Scheduling Group Construction (3.9+, all, 27x), Overload-on-Wakeup (2.6.32+, apps that sleep or wait, 22%), Missing Scheduling Domains (3.19+, all, 138x).
- **Table 5 (p. 10):** 8 x 8-core Opteron 6272 (64 cores), 2.1 GHz, 512 GB DDR3, HyperTransport 3.0.

## Key findings to cite (with page numbers)

- Linux can leave cores idle for seconds while ready threads wait in runqueues (p. 1).
- Typical degradation 13-24%, up to 138x in corner cases (p. 1).
- TPC-H bug episodes lasted a few hundred ms each, too short for htop, sar or perf, but slowed the worst query by 23% (p. 2).
- Fixing Overload-on-Wakeup cut TPC-H Q18 time by 22.2% and full TPC-H by 13.2% (Table 2, p. 9).
- Super-linear slowdowns (27x, 138x) come from spinlocks/barriers when threads share a core (p. 7, p. 10).
- Sanity checker: S = 1 s, M = 100 ms, overhead below 0.5% at 10,000 threads (p. 11); SystemTap profiling about 7% (p. 12).
- Event tracing of runqueue changes: about 186,200 events/s and 3.6 MB/s on 64 cores for the DB workload (p. 12).

## Quotable sentences

> "Cores may stay idle for seconds while ready threads are waiting in runqueues." (p. 1)

> "They do not cause the system to crash or hang, but eat away at performance, often in ways that are difficult to notice with standard performance monitoring tools." (p. 2)

> "These microscopic idle periods cannot be noticed with performance monitoring tools like htop, sar or perf." (p. 10)

> "a sanity checker must minimize the probability of flagging short-term transient violations, and catch long-term violations with a high probability." (p. 11)

> "without effective visualization, developers tend to only summarize and aggregate the information available in the traces, which obscures outliers that are responsible for bugs and performance problems" (p. 13)

## Methodology weaknesses and things glossed over

- **One machine.** All results come from one 64-core 8-node AMD Bulldozer with an unusual asymmetric interconnect (Table 5, Figure 4). Two bugs depend on NUMA topology. How common they are on Intel or small VMs is not shown.
- **No variance.** Only Table 2 says "averaged over five runs" (p. 9), with no spread. Tables 1 and 3 give single times with no repeat count.
- **Workloads chosen to trigger bugs.** The 138x and 27x numbers come from lock-heavy NAS apps in special setups (core hot-unplug, two-hop pinning). The "typical" 13-24% is the more honest headline.
- **Overload-on-Wakeup run with autogroups disabled** (p. 8), a non-default setting, so Table 2's split between bugs is not the default-system picture.
- **Fix limited to no-low-power systems.** The wakeup fix is enabled only when cores may not enter low-power states (p. 8). Energy effects are not measured, though "Energy waste is proportional" is claimed (p. 1).
- **Commercial DB is unnamed**, so results cannot be reproduced.
- **Sanity checker evaluation is thin.** No false positive / false negative rates; M = 100 ms "virtually" eliminates false positives is an argument, not a measurement (p. 11). Detection of short repeating violations is only argued (p. 11).
- **Claims that htop/sar/perf miss the bugs are not tested** with an experiment; it is stated from experience (p. 2, p. 10). perf sched / ftrace sched events could see per-event wakeups; the paper does not try them.
- **"No ping-pong" for the Group Imbalance fix** is "in our experience" with no data (p. 6).
- Small text error: Figure 4 listed as a visualizer plot (p. 12).

## Open questions the paper leaves

- How often do these patterns occur on production fleets, VMs and containers with cgroup CPU limits? Our data could add a small piece: whether "idle core while another core has runnable waiters" shows up in our Sock Shop/Train Ticket runs on cloud VMs.
- How to pick S and M per workload, and what the detection recall is? Not answered; our tools-only sweep measures detection on labelled runs, a related but different question.
- What to visualize when the user does not know what to look for (p. 13)? This is close to our selector + blueprint problem: a blueprint tells the agent what to look at.
- How to combine conflicting scheduler optimizations (p. 13). Out of scope for us.

## How we can use it

- **Related-work sentence (draft):** "Scheduler problems that waste CPU are often invisible to sampled tools: Lozi et al. (2016) showed that Linux can keep cores idle while threads wait in runqueues, in episodes of a few hundred milliseconds that htop, sar and perf miss, and that only event-level scheduler traces exposed the cause."
- **Method to borrow:**
  - The invariant as a decision rule: flag when, for a sustained window, some core is idle while another core's runqueue has >= 2 runnable threads that could move there. Their persistence window (M = 100 ms on top of a 4 ms balancer) is a defensible starting threshold for our tool.
  - "Short-term vs long-term idle" distinction for wakeup placement.
  - Event-driven reconstruction of per-CPU runqueue length over time, not sampled averages.
- **Kernel events/signals a host-CPU-saturation blueprint should check (LTTng names; our mapping, not the paper's):**
  - Per-CPU runqueue length over time: rebuild from `sched_wakeup` / `sched_wakeup_new` (target_cpu), `sched_switch` (prev_state, next), and `sched_migrate_task` (orig_cpu, dest_cpu). The paper hooks `add_nr_running`/`sub_nr_running` directly (p. 12); LTTng has no such tracepoint, so we must rebuild the count.
  - Runnable wait (wakeup to switch-in latency) per thread, and its tail, not only the mean.
  - Idle time per CPU: time running the swapper/idle task in `sched_switch`, and optionally `power_cpu_idle` (available on our VMs). The key test: are there idle CPUs at the same time as other CPUs have waiters? If yes, it is a placement/balancing or affinity problem, not real saturation. If no idle CPU and waiters everywhere, it is true saturation.
  - Wakeups placed on busy CPUs while another CPU is idle (Figure 3's purple marks, p. 7).
  - Migration counts and direction (`sched_migrate_task`), to tell "balancer not moving work" from ping-pong.
  - Thread affinity / cpuset limits (can_steal in Algorithm 2, p. 11): a waiting thread may be unable to move. In containers, cpuset or CPU quota (`cpu.max` throttling) can look like saturation; this paper does not cover CFS bandwidth throttling.
  - Lock side effects: `syscall_entry_futex` / `syscall_exit_futex` waits growing when threads share a core (super-linear slowdowns, p. 7, p. 10).
  - Short-lived kernel threads / IRQ work landing on busy cores (`irq_handler_entry`, `softirq_entry`, kworker switch-ins) as the trigger of Overload-on-Wakeup (p. 8).
- **Compare with our results:** our anomaly_cpu runs are probably true saturation (stress on host), not wasted cores. The blueprint can use this paper to state the alternative explanation it rules out (idle cores present). If our traces show idle CPUs during the fault, that is a finding worth reporting.
- **Weakness or reviewer comment of ours it helps fix:** supports the claim that metrics/sampled tools miss sub-second CPU scheduling problems and that kernel event traces are needed (motivation for the kernel-trace modality). Reviewer threat: "your CPU blueprint just reads high utilization"; this paper gives the reason to also check runqueue wait and idle-while-waiting. PLAN.md ids: to verify.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link to kernel tracing for performance diagnosis. The paper argues that aggregated metrics hide scheduler problems and that event-level traces of runqueue size, wakeup placement and balancing decisions were needed to find root causes (p. 2, p. 13-14). Its sanity checker (detect invariant break, then capture detailed trace, p. 11) is a hand-written, single-problem diagnosis procedure, close in spirit to one of our blueprint tools with a verdict line. Difference: their procedure is used by kernel developers to find scheduler bugs; ours is a written procedure an LLM agent applies to existing LTTng traces to explain an application-level incident. No LLM or agent link.

## To verify

- Full proceedings title, article number and page range for EuroSys '16 (not printed in the PDF).
- Whether git.io/vaGOW (p. 14) still resolves; the tools may be in a different repository now.
- Which of the four fixes were merged upstream ("will be submitted ... shortly", p. 10 footnote 6).
- PLAN.md reviewer ids for "How we can use it".

## Terms

- CFS (Completely Fair Scheduler): the default Linux CPU scheduler since 2007, which shares CPU time among threads in proportion to their weight.
- vruntime: a thread's run time divided by its weight; CFS runs the thread with the smallest vruntime next.
- Runqueue: the per-core list of threads that are ready to run and waiting for that core.
- Work-conserving: a scheduler property that no core stays idle while some thread is ready to run.
- Load balancing: the periodic kernel step that moves threads from busy cores to less busy cores.
- Scheduling domain: one level of the core hierarchy (core pair, NUMA node, group of nodes) at which the balancer compares load.
- Scheduling group: a set of cores inside a scheduling domain that is compared as one unit during balancing.
- NUMA (non-uniform memory access): a machine where each group of cores (node) has its own memory, and other nodes' memory is slower to reach.
- Autogroup: a Linux feature that puts processes from different terminals into separate CPU groups, so each group gets a fair share.
- Tickless idle (NOHZ): an idle core stops receiving the periodic timer tick to save power, so another core must wake it to give it work.
- Wakeup placement: the decision of which core a thread runs on when it stops sleeping.
- Sanity checker: a periodic check that a rule holds, which ignores short violations and flags only long ones.
- Super-linear slowdown: a slowdown larger than the lost CPU share alone predicts, here caused by threads spinning on locks held by descheduled threads.
- NAS Parallel Benchmarks: a set of small scientific programs used to test parallel performance.
- TPC-H: a standard database benchmark of analytical queries.
- SystemTap: a Linux tool for dynamic kernel tracing with scripts.
