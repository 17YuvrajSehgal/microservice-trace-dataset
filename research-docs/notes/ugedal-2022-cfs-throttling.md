# Mitigating Unnecessary Throttling in Linux CFS Bandwidth Control

## Citation

- **APA:** Ugedal, O., & Kumar, R. (n.d., to verify). Mitigating unnecessary throttling in Linux CFS bandwidth control. {venue to verify}.
- **In-text:** (Ugedal & Kumar, {year to verify})
- **PDF:** `research-docs/papers/blueprint-references/10 service-cpu-throttle (svc_cpu_cap)/Mitigating Unnecessary Throttling in Linux CFS Bandwidth Control.pdf`
- **Version:** Unknown. The PDF prints no venue, no year, no DOI and no page numbers of a proceedings. It is a 10-page IEEE-style two-column paper (IEEE "Index Terms", p. 1). It may be a preprint or a workshop paper. Page numbers below are PDF pages 1-10; they may differ from a published version.
- **Cite key:** ugedal2022cfsthrottling

```bibtex
@misc{ugedal2022cfsthrottling,
  author  = {Ugedal, Odin and Kumar, Rakesh},
  title   = {Mitigating Unnecessary Throttling in Linux {CFS} Bandwidth Control},
  year    = {},
  note    = {Venue and year to verify; PDF creation date 2022-11-07}
}
```

Authors as printed (p. 1): Odin Ugedal (NTNU, Norway), Rakesh Kumar (NTNU, Norway). First author confirmed: Ugedal. Year NOT printed in the paper. The PDF metadata creation date is 2022-11-07 and the experiments use Linux v5.12.0 (p. 7), so 2022 is plausible but must be verified. File name kept as asked.

## Why it matters for our paper (2–4 lines)

This is the mechanism reference for the `svc_cpu_cap` blueprint (CFS bandwidth throttling). It explains, in plain kernel terms, how a cgroup CPU quota stops a container's threads: per-CPU local pools, a global pool refilled every period, and throttling when a local pool cannot refill (p. 3-4). It also shows that throttling can happen even when the group used LESS than its quota (p. 4-6). That is a direct warning for our decision rule: "throttled" does not always mean "used the full quota". Use in: method (blueprint mechanism section) and discussion (limits of the rule).

## At a glance

| Item | Detail |
| --- | --- |
| Type | method (kernel mechanism analysis + patch proposal + small evaluation) |
| Data source | Sysbench CPU and Sysbench Threads benchmarks on a self-compiled kernel (p. 7-8) |
| Scope (country, system, domain) | Linux kernel scheduler, CFS bandwidth control (cgroup `cpu` controller) |
| Period | Not stated. Kernel v5.12.0 (p. 7) |
| Sample size (N, unit) | 10 runs per row in Table II (p. 6); 30 runs per configuration in Fig. 5-9 (p. 8-9) |
| Main method | Find why bandwidth control throttles too much; add a "slush fund" for last period's leftover runtime, make same-value config writes a no-op, replace the global-pool spinlock with an atomic (p. 6-7) |
| Evaluation (metric, baseline) | Throttled periods, % periods throttled, execution time; baseline = unmodified kernel; for overhead, baseline = no bandwidth control (p. 8-9) |
| Main finding (one line, with number) | Slush fund cuts throttled periods from about 50% to under 1% at a 10 ms period and saves about 12% execution time; atomic pool cuts overhead about 24x at a 1 µs slice (p. 8-9) |

## Section-by-section notes

### Abstract (p. 1)
- CFS bandwidth control sets a maximum CPU limit per group of processes. The authors say it can throttle processes when it should not.
- Root cause: the CPU runtime accounting. Second problem: overhead of the lock around the shared runtime pool.
- Claims: "eliminate nearly all throttling", "up to 12% performance gain", overhead cut "by up to 24x" (p. 1).

### I. Introduction (p. 1-2)
- Bandwidth control was proposed by Google about a decade earlier (ref [1], Turner et al., Linux Symposium 2010) (p. 1).
- It is used by Kubernetes, Borg and Docker to enforce container CPU limits (p. 1). This is why it matters for Sock Shop and Train Ticket: a Docker `--cpus` limit is this mechanism.
- Core idea in one line: runtime is handed out in periods; a process can overrun its quota a little; the overrun ("debt") is paid back on the next refill. If that refill happens in the NEXT period, the new period loses quota and the group is throttled before it has really used its quota (p. 1).
- Second problem: a spinlock guards the per-period runtime; waiting grows with thread count (p. 1).
- Fix ideas: account the debt "as if" in the old period; use atomic variables instead of the spinlock (p. 2).

### II. Background and Motivation (p. 2-4)
- A. Linux scheduler (p. 2): six policies (Table I). CFS implements SCHED_NORMAL (named SCHED_OTHER in user space). cgroups organize processes in a tree; controllers distribute one resource.
- Four distribution models: weights, limits, protections, allocations (p. 2). Bandwidth control is a "limit" (can be overcommitted). Weights (`cpu.shares`/`cpu.weight`) are a different thing. Useful: our blueprint must not confuse a weight problem with a quota problem.
- The effective limit is set by the ancestor with the strictest limit (p. 2). Relevant: a quota on a parent cgroup (e.g., a Docker slice) can throttle a child that has no quota itself.
- B. CFS bandwidth control API (p. 3):
  - Period: accounting interval, default 100 ms.
  - Quota: CPU time allowed per period, default unlimited.
  - Quota / period = number of CPUs the group can use continuously. Example 300 ms / 100 ms = 3 CPUs; 50/100 = half a CPU (p. 3, Fig. 1-2).
  - Statistics per group: Periods, Periods throttled, Time throttled (summed across all CPUs) (p. 3). These are the `cpu.stat` counters (`nr_periods`, `nr_throttled`, `throttled_time` in cgroup v1; the paper does not give file names, see To verify).
- Enforcement (p. 3-4):
  - Global pool per cgroup: an integer protected by a spinlock, set to the quota at each period start.
  - Local pool per CPU per cgroup.
  - Runtime is subtracted from the local pool when the task is switched out or on a scheduler tick (p. 4).
  - When the local pool is empty, it takes one "slice" (default 5 ms, admin-tunable) from the global pool (p. 4).
  - If it cannot refill, that CPU's part of the group is throttled: all its scheduling entities are marked throttled and not scheduled. Throttling is per CPU; other CPUs of the same group may keep running (p. 4).
  - At the next period, the period timer refills the global pool and hands runtime to the throttled local pools, which are then unthrottled (p. 4).
- Fig. 3 (p. 4): a group with quota 200 ms / period 100 ms (2 CPUs) on a 4-CPU machine; local pools of 5 ms and 1 ms. Example only.

### III. Limitations (p. 4-6)
- A. Unnecessary throttling (p. 4).
  - Local pools often go negative. This is worse for many-threaded apps running on many CPUs at once (p. 4).
  - A negative pool means the CPU ran longer than given. The debt is paid on the next refill. Paid in the same period: fine. Paid in a new period: the new period starts with less quota, so the group is throttled near the end of the period "even though they have used less runtime in the new period than the quota" (p. 4).
  - 1) Negative runtime causes (p. 4-6). Two knobs: tick interval (jiffy; Linux supports 1, 3.33, 4, 10 ms) and slice length. Accounting only happens at ticks and switches, so with 1 ms left and a 4 ms tick, the pool can reach -3 ms (p. 4-5).
  - Slice trade-off (p. 5): a big slice means fewer refills, less overhead, less debt; but a CPU may grab runtime it cannot use and starve other CPUs.
  - Fig. 4 worked example (p. 5): period 10 ms, quota 10 ms, slice 5 ms, tick 4 ms. In period 3 the process runs only 8 ms but is throttled 2 ms, because 3 ms of debt from period 2 was paid from period 3's quota.
  - Making slice a multiple of the tick does not fix it in practice: process start/exit is not tick-aligned, hierarchies, fractional ratios (p. 5-6).
  - 2) Config writes (p. 6): writing bandwidth settings resets all local pools to zero and refills the global pool, "even though the new values are the same as the old values". Daemons and container runtimes rewrite these values regularly. So a periodic rewrite can itself cause throttling.
  - 3) Performance loss (p. 6): a 30 ms throttle adds at least 30 ms to finish time. Table II measures it (see below).
- B. Scheduler overhead (p. 6): one global spinlock per group; taken at each period refill and each local refill; contention grows with the number of CPUs running the group's threads, "potentially happening multiple thousand times per second" (p. 6).

### IV. Mitigating the Limitations (p. 6-7)
- A1. Slush fund (p. 6-7): at period refill, save last period's leftover global runtime into `slush_fund` (Listing 2). On the first local refill in a new period (period number check), pay the local debt from the slush fund first (Listing 3). The new period keeps its full quota.
- A2. Modified update logic (p. 7): if the new period and quota equal the old ones, the write is a no-op. Real changes behave as before (a quota change refills and resets all local pools; a period change applies from the next period).
- B. Atomics (p. 7): replace the spinlock-protected global runtime with a 64-bit atomic and fetch-and-subtract (Listing 4). Architectures without atomics fall back to a spinlock.
- Note: listings are simplified pseudo-code, not the real kernel patch. Listing 4 mixes `cfs_rq->remaining_runtime` and `local_pool->remaining_runtime` (p. 7), so it is not literal code.

### V. Evaluation (p. 7-10)
- Setup (p. 7): throttling tests on an Intel Core i5-4670K, 4 cores (no SMT), 4.0 GHz, 24 GB, Arch Linux, self-compiled Linux v5.12.0, idle system, exclusive CPUs via cpuset. Overhead tests on a 2-socket Xeon Silver 4114 server (20 SMT threads each), 128 GB.
- Three designs: Baseline (unmodified), Slush, All (slush + update logic) (p. 8).
- A1. Throttled periods: Fig. 5 (100 ms / 300 ms, 3 threads) and Fig. 6 (10 ms / 30 ms) (p. 8).
- A2. Runtime: Fig. 7 (100 ms) and Fig. 8 (10 ms), Baseline vs All (p. 9).
- B. Overhead: Sysbench Threads, 100 ms period, quota never reached (so no throttling), slices 5 ms, 1 ms, 1 µs; 38 threads on 38 CPUs, 500,000 events, 10 locks (p. 8-9).
- At 5 ms and 1 ms slices spinlock and atomic are the same; only 1 µs shows a gap. The authors argue more threads would show the gap at larger slices too, but they did not measure it (p. 9-10).

### VI. Conclusion (p. 10)
- Repeats the claims: slush fund removes nearly all throttling, up to 12% gain; atomics cut overhead up to 24x (p. 10).
- No future-work or limitations section.

### References (p. 10)
- 11 references, mostly docs and websites. Only two papers: Turner et al. 2010 (bandwidth control design) and Verma et al. 2015 (Borg). No related work section.

## Tables and figures explained

All figures and Table II were viewed as page images (pages 3-9).

- **Table II (p. 6)** Baseline kernel, Sysbench CPU, 300,000 events, 3 processes on 3 exclusive CPUs, mean of 10 runs. Quota/period ratio fixed at 3 CPUs, so the group should never need to be throttled (3 threads on 3 CPUs, each using at most 1 CPU).
  - Unlimited: 734 periods, 0 throttled.
  - 100 ms / 300 ms: 735 periods, 50 throttled (6.8%), 94 ms throttled.
  - 50 ms / 150 ms: 1486 periods, 661 throttled (45%), 2,457 ms throttled.
  - 10 ms / 30 ms: 7840 periods, 3835 throttled (49%), 14,608 ms throttled.
  - Meaning: the group never needs more than its quota, yet it is throttled. Shorter periods make it much worse. At 10 ms, about half of all periods see some throttling. This is "throttling without real overuse". The authors say 18.6% of execution time is throttled at 10 ms (p. 6). 14,608 ms / (7840 x 10 ms = 78.4 s) = 18.6%. But throttled time is summed over all CPUs (p. 3), while 78.4 s is wall time over 3 CPUs. Per CPU-time it is about 14.6 / (3 x 78.4) = 6.2%. So "18.6% of execution time" likely overstates the share (my arithmetic, not the paper's).
- **Fig. 5 (p. 8)** 100 ms / 300 ms, 3 threads, 30 runs. Baseline box: median about 19 throttled periods, range about 12-25 (about 5%-10% of periods). Slush and All: 0. Meaning: at the default period the slush fund removes the throttling fully.
- **Fig. 6 (p. 8)** 10 ms / 30 ms, 3 threads, 30 runs. Baseline about 1,200 throttled periods (about 50%). Slush about 50 (under 1% per the text, though the right axis puts it near 2%). All close to 0 with lower variance. Meaning: at short periods the config-rewrite fix also matters. Note Baseline count (about 1,200) differs from Table II (3,835); the event count is not given for the figure runs.
- **Fig. 7 (p. 9)** 100 ms period, execution time (unit not on the axis; seconds assumed). Baseline median about 37.9, All about 36.8. That is about 3% from the median, not the "about 5%" in the text (p. 8). 5% matches only the top whisker (about 38.7). Caption says "two threads" while Fig. 5 says three.
- **Fig. 8 (p. 9)** 10 ms period. Baseline about 42.1, All about 37.1, about 12% less. This is the source of the "12%" claim. It is the 10 ms setting, which is 10x shorter than the default period; at the default it is about 3-5%.
- **Fig. 9 (p. 9)** Sysbench Threads, 38 threads on 38 CPUs, 30 runs. No bandwidth control about 20 s. Spinlock and atomic at 5 ms and 1 ms: all about 20 s (no visible overhead). Spinlock 1 µs: about 210 s. Atomic 1 µs: about 28-29 s. Overhead vs no control: 190 s vs 8 s, so about 24x (p. 9). Meaning: at normal slice sizes the lock costs nothing measurable here. The 24x is only at a 1 µs slice, which the authors say is "unlikely to be commonly used in practice" (p. 10).
- **Fig. 1-4 (p. 3-5)** are explanatory timelines, not results. Fig. 4 is the clearest picture of debt carried into the next period.

## Key findings to cite (with page numbers)

- Bandwidth control is used by Kubernetes, Borg and Docker to enforce container CPU limits (p. 1-3).
- Default period 100 ms, default quota unlimited, default slice 5 ms (p. 3-4).
- Throttling is per CPU local pool; one CPU being throttled does not throttle the group's other CPUs (p. 4).
- Throttling can happen even when the group used less than its quota in the period (p. 4-5, Fig. 4: ran 8 ms of a 10 ms quota, throttled 2 ms).
- Rewriting the same bandwidth values resets local pools and can cause throttling; container runtimes do this regularly (p. 6).
- With quota = 3 CPUs for 3 CPU-bound threads, the baseline still throttles 6.8% of periods at 100 ms and 49% at 10 ms (p. 6, Table II).
- Slush fund + update fix: throttled periods from about 50% to under 1% at 10 ms period; execution time about 12% lower at 10 ms and about 5% at 100 ms (p. 8).
- Atomic pool: 1 µs slice runtime 210 s to 28 s (7.5x), overhead 190 s to 8 s (about 24x); no difference at 5 ms and 1 ms slices with 38 threads (p. 9).

## Quotable sentences

> "Instead of setting the minimum amount, CFS Bandwidth Control sets the maximum limit on resources that a process can use." (p. 1)

> "the new period sees a reduced quota which often leads to processes being throttled at the end of the period, even though they have used less runtime in the new period than the quota." (p. 4)

> "This will happen per local pool, and throttle of one local pool does not mean that other local pools will be throttled." (p. 4)

> "System daemons or container runtimes often set these values regularly to ensure the values are correct." (p. 6)

## Methodology weaknesses and things glossed over

- Only one synthetic CPU benchmark (Sysbench CPU) for throttling and one (Sysbench Threads) for overhead. No real service, no container, no latency measure (p. 8-9). Tail latency is what microservices care about, and it is not measured.
- Small machine: 4-core desktop for throttling tests (p. 7). The "many threads on many CPUs" case that the authors say is worst (p. 4) is not tested for throttling.
- Thread count is inconsistent: Fig. 5-6 say three threads, Fig. 7-8 say two threads (p. 8-9). Table II uses 10 runs, figures 30 runs. Event count for figure runs not given. So Table II and Fig. 6 Baseline numbers cannot be matched (3,835 vs about 1,200).
- The "about 5%" gain at 100 ms (p. 8) looks larger than the Fig. 7 medians show (about 3%).
- "18.6% of execution time throttled" (p. 6) divides CPU-summed throttled time by wall time; likely overstated (see Table II note).
- No statistical tests, no confidence intervals; only box plots. Execution-time axes have no unit.
- The headline 12% is at a 10 ms period, not the 100 ms default; headline 24x is at a 1 µs slice, which the authors call unlikely in practice (p. 10).
- Fairness is claimed to be preserved (p. 2) but never measured. The slush fund lets a group use leftover runtime from the old period; whether this lets a group exceed its cap over time is not tested.
- No related work. Known later kernel changes (e.g., the `cpu.max.burst` feature, and earlier fixes to slice expiry) are not discussed. I am not sure whether these patches were merged upstream; the paper does not say.
- The listings are simplified pseudo-code, not the real patch (p. 7).

## Open questions the paper leaves

- How much of real container throttling (Docker/Kubernetes) is "unnecessary" vs real overuse? Our runs could partly answer: in `svc_cpu_cap` runs we can compare per-period CPU use from `sched_switch` against the quota.
- Does unnecessary throttling raise request tail latency in microservices? Our Sock Shop / Train Ticket runs with app traces could show this; not measured in the paper.
- Do container runtimes in our setup rewrite `cpu.max` periodically? Our kernel traces could show writes to cgroup files; not checked yet.
- Did the patches land upstream, and in which kernel? Matters for our kernel 7.0 VMs. To verify outside the paper.

## How we can use it

- **Related-work sentence (draft):** "CFS bandwidth control enforces container CPU limits by handing out runtime per period from a global pool to per-CPU local pools; a CPU whose local pool cannot be refilled is throttled until the next period (Ugedal & Kumar, {year})."
- **Method to borrow (signals for the `svc_cpu_cap` blueprint):**
  - Configuration: read quota and period (cgroup v2 `cpu.max`) of the container and of every ancestor cgroup, because the strictest ancestor wins (p. 2). Also the slice (`kernel.sched_cfs_bandwidth_slice_us` sysctl; name to verify) and HZ (tick) (p. 4).
  - Counters: `cpu.stat` periods, throttled periods, throttled time (p. 3). A rise in throttled periods during the fault window is the direct sign. In cgroup v2 these are `nr_periods`, `nr_throttled`, `throttled_usec` (names from kernel docs, not the paper).
  - Kernel trace signal 1 (period pattern): the group's threads stop running in bursts near the END of each period, and resume right at the period boundary when the period timer refills the pool (p. 4-5). In LTTng look for gaps in the service's `sched_switch` runs that line up with a fixed grid of the period (100 ms default). Our inference: the period refill runs from an hrtimer, so `timer_hrtimer_expire_entry` for the CFS period timer should mark the unthrottle points; this is not stated in the paper.
  - Kernel trace signal 2 (runnable but not running): throttled threads are "runnable but throttled" (Fig. 2, p. 3), so they are switched out while still runnable and the CPU may go idle even though work is waiting. Our inference: `sched_switch` with prev_state = runnable (R) followed by `swapper` (idle) on that CPU, with the thread woken/run again at the period boundary without a `sched_wakeup`. Check this against our own traces before writing it into the blueprint (evidence-first rule).
  - Kernel trace signal 3 (budget per period): summed on-CPU time of the cgroup's threads per period window is close to the quota in throttled periods. But per the paper it can be somewhat LESS than the quota and still throttled (p. 5), so the rule should use a tolerance (e.g., by about one slice per CPU, our suggestion), not "equals quota".
  - Per-CPU view: throttling is per CPU local pool (p. 4), so one CPU can stall while another keeps running; analyse per CPU, not only per group.
  - Confounder check: writes to the cgroup bandwidth files (`openat`/`write` syscalls on `cpu.max` or `cpu.cfs_quota_us`) can cause throttling by themselves (p. 6). If a runtime daemon rewrites them, throttling may not be from load.
  - Distinguish from neighbours: a weight/share problem (`cpu.weight`) shows waiting while other groups run (CPU busy), not idle CPU with runnable work; the paper separates "limits" from "weights" (p. 2).
- **Compare with our results:** The paper's baseline shows 6.8% periods throttled with a 3-CPU quota for 3 CPU-bound threads at 100 ms (p. 6). If our healthy runs (no fault) with a Docker CPU limit show some throttled periods, this is the expected background level, not a fault. Our blueprint's thresholds should allow a small baseline rate.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "how do you know throttling is the root cause and not normal accounting noise?" This paper documents that some throttling happens even below the quota, so we should report baseline throttling in healthy runs and set the threshold above it. (No PLAN.md ids given to me; to map by the main agent.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link to kernel-level performance analysis: it explains the exact scheduler mechanism behind container CPU limits, which is the root cause in our `svc_cpu_cap` problem. The paper itself uses only cgroup counters and benchmark run times, not kernel traces. It does not trace anything with LTTng, ftrace or eBPF. So the trace signals listed above are our mapping of its mechanism onto LTTng events, and must be checked on our data. No link to LLMs, agents or RCA methods.

## To verify

- Year and venue: not printed in the PDF. PDF metadata says created 2022-11-07. Check Google Scholar / dblp / arXiv.
- Whether the slush fund, no-op update and atomic pool patches were merged into mainline Linux, and in which version.
- cgroup v2 file and counter names (`cpu.max`, `cpu.stat` `nr_periods`, `nr_throttled`, `throttled_usec`) and the slice sysctl name; the paper does not name the files.
- Which LTTng event marks the CFS period timer refill on our kernel (hrtimer function symbol for the period timer).
- Execution-time unit in Fig. 7-9 (seconds assumed).

## Terms

- CFS (Completely Fair Scheduler): the default Linux scheduler for normal tasks, which tries to give each task a fair share of CPU.
- cgroup (control group): a Linux kernel feature that groups processes in a tree and limits or shares resources (CPU, memory) among the groups.
- CFS bandwidth control: the part of CFS that caps how much CPU time a cgroup may use in each period; Docker and Kubernetes CPU limits use it.
- Period: the time window (default 100 ms) after which a cgroup's CPU budget is refilled.
- Quota: the CPU time a cgroup may use in one period, summed over all CPUs; quota divided by period equals the number of CPUs it may use.
- Throttling: the kernel stops scheduling a cgroup's tasks on a CPU because its CPU budget for the period is used up, until the next period.
- Global pool: the per-cgroup budget of runtime for the current period, refilled to the quota at each period start.
- Local pool: a per-CPU share of the cgroup's budget, taken from the global pool in slices.
- Slice: the amount of runtime a CPU's local pool takes from the global pool at each refill (default 5 ms).
- Jiffy / scheduler tick: the periodic timer interrupt (1-10 ms) at which the scheduler updates accounting.
- Negative runtime: when a CPU runs a task longer than its local budget because accounting only happens at ticks; the overrun is a debt paid back later.
- Slush fund: the authors' fix that keeps last period's leftover budget to pay that debt, so the new period keeps its full quota.
- Spinlock: a kernel lock where waiting CPUs busy-loop until the lock is free; costly when many CPUs wait at once.
- Atomic variable: a value the CPU can change in one indivisible instruction, so no lock is needed.
- cpuset: a cgroup controller that pins a group of processes to chosen CPUs.
- Sysbench: an open-source benchmark tool; its CPU test computes primes and its Threads test stresses locks and the scheduler.
