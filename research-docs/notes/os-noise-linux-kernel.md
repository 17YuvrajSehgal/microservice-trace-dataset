# Operating System Noise in the Linux Kernel (the osnoise tracer)

## Citation

- **APA:** de Oliveira, D. B., Casini, D., & Cucinotta, T. (2023). Operating System Noise in the Linux Kernel. *IEEE Transactions on Computers*, 72(1), 196-207. https://doi.org/10.1109/TC.2022.3187351
- **In-text:** (de Oliveira et al., 2023)
- **PDF:** `research-docs/papers/Operating_System_Noise_in_the_Linux_Kernel.pdf`
- **Version:** Published journal version (open access, CC BY 4.0). Header: "IEEE TRANSACTIONS ON COMPUTERS, VOL. 72, NO. 1, JANUARY 2023". Received 29 Jan 2022, revised 24 May 2022, accepted 26 Jun 2022, published online 30 Jun 2022 (p. 196). Page numbers below are the printed journal pages 196-207. PDF page 1 = p. 196, PDF page 12 = p. 207.
- **Cite key:** deoliveira2023osnoise

```bibtex
@article{deoliveira2023osnoise,
  author  = {de Oliveira, Daniel Bristot and Casini, Daniel and Cucinotta, Tommaso},
  title   = {Operating System Noise in the Linux Kernel},
  journal = {IEEE Transactions on Computers},
  year    = {2023},
  volume  = {72},
  number  = {1},
  pages   = {196--207},
  doi     = {10.1109/TC.2022.3187351}
}
```

Note on the text: in the machine-extracted text the micro sign is lost, so "µs" reads as "ms". I checked the rendered pages. Every timing value in the paper is in microseconds (µs) or nanoseconds (ns), not milliseconds.

## Why it matters for our paper (2–4 lines)

- Related work for kernel-trace RCA: it is the standard, in-kernel way (ftrace `osnoise` + `rtla osnoise`) to measure "time stolen from a thread" and to name the cause (NMI, IRQ, softirq, thread, hardware).
- Its only root-cause case study (Sec. 6.3) is the same fault as our **blueprint 10 (irq_imbalance)**: a NIC interrupt plus `NET_RX` softirq / `ksoftirqd/N` on one CPU, fixed by moving the IRQ affinity. Good prior evidence that this mechanism is real and worth a blueprint.
- For the separate OS-noise-for-agentic-AI paper: it gives the formal definition of "OS noise" (Definition 1, p. 199). That paper uses the term for something much larger (cgroup limits, seconds). We should cite this definition and say clearly how ours differs.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Tool + method (kernel tracer), with a small empirical evaluation |
| Data source | Own measurements on one workstation; one example on a virtual machine (Fig. 2) |
| Scope (country, system, domain) | Linux kernel; real-time HPC and NFV (5G vRAN) setups with isolated CPUs |
| Period | Not stated. Kernel 5.15 + PREEMPT_RT, Fedora 35 (p. 203) |
| Sample size (N, unit) | 1 machine (AMD Ryzen 9 5900, 12 cores / 24 threads), 4 configurations, one 6-hour run each for the summary and one 6-hour run each for the histogram, plus one 6-hour re-run after the fix (p. 203-206) |
| Main method | A per-CPU kernel thread busy-reads the clock; a gap above a threshold is a "noise sample". In-kernel probes on IRQ/softirq/thread/NMI entry and exit count interferences and compute each interferer's own (nested-free) duration. Both are emitted as tracepoints (p. 200-202) |
| Evaluation (metric, baseline) | % of OS noise per run (Fig. 8) and per-CPU histograms of noise duration (Fig. 9, 12). No baseline tool compared. No measured tracer overhead |
| Main finding (one line, with number) | With CPU isolation tuning, total noise drops from 0.5484% (As-is) to 0.00001% (Tuned), and Tuned + SCHED_FIFO:1 has max single noise below 5 µs (p. 203-204) |

## Section-by-section notes

### Abstract (p. 196)
- Setting: Network Function Virtualization (NFV) moves network functions to software on Linux. These need low latency.
- Contribution: describes which parts of Linux cause OS noise, and presents `osnoise`, an in-kernel tracer that both measures noise "as observed by a workload" and traces its sources "in an integrated manner".
- Claims Linux can reach OS noise in the "single-digit µs order" (p. 196, checked on the rendered page).

### 1. Introduction (p. 196-197)
- Linux runs on all top-500 supercomputers (Nov 2021) and in embedded real-time systems (p. 196).
- 5G / vRAN needs latencies "in the order of tens of microseconds" (p. 196).
- Standard setup: hardware tuned for determinism (CPU speed, power saving, disable SMIs). Linux split into **isolated** CPUs (for the NFV work) and **housekeeping** CPUs (daemons, kworkers, RCU callback threads, most IRQs) (p. 196).
- Even with isolation, "some housekeeping work is still necessary on all CPUs", e.g. the timer IRQ and per-CPU kworkers (p. 196).
- NFV threads often use real-time priority and the PREEMPT_RT kernel (p. 196-197).
- "Why yet another tool?": two families exist (p. 197):
  - **Workload-based** (e.g. read the time in a loop, report gaps): measure what the workload feels, but give no root cause.
  - **Trace-based**: show causes, but "cannot account for how the workload perceives the noise".
- osnoise joins both. Mainline since kernel 5.14; usable through `rtla` since 5.17 (p. 197).
- Three contributions (p. 197): (I) a precise definition of the causes of OS noise in Linux; (II) a tracer that measures noise and pinpoints causes, including hardware and virtualization; (III) measurements on NFV-like configs showing how to find root causes.

### 2. Background (p. 197-198)
- **2.1 Execution contexts.** Four: NMI, IRQ, softirq, thread. Under PREEMPT_RT, softirqs run as threads (p. 197).
- Seven rules R1-R7 (p. 197): NMI preempts everything and runs to completion; IRQs preempt softirqs and threads and are not preempted by other IRQs; softirqs preempt threads and are not preempted by other softirqs; threads cannot preempt NMI/IRQ/softirq. Derived from their automata-based Thread Synchronization Model [17] "and by industrial expertise".
- These rules matter because they define how to **subtract nested interference**: if an IRQ fires inside a thread's noise window, the IRQ time is removed from the thread's time.
- **2.2 Schedulers.** Five in fixed order: stop-machine, SCHED_DEADLINE (EDF), fixed-priority RT (SCHED_FIFO / SCHED_RR), CFS (SCHED_OTHER), idle (p. 197-198).
- **Tracers.** ftrace is the in-kernel tracing set; tracepoints cost nothing when not enabled (p. 198).

### 3. Motivations and Proposed Approach (p. 198-199)
- OS noise (also "OS jitter") is a known HPC problem. Fig. 1 (SPMD model): each processor runs one process; noise on any processor delays the whole parallel job at the sync point (p. 198).
- NFV is like HPC (dedicated isolated CPUs, often busy-polling with DPDK Poll Mode Driver), but with real-time limits of tens of µs (p. 198).
- Remaining per-CPU OS work even after isolation: scheduler tick, virtual memory stat operations, legacy network packet processing. `NOHZ_FULL` reduces the tick; some causes need kernel code changes (p. 198).
- Today's practice: run `sysjitter` / `oslat` (time-read loops) and separately trace. Correlating the two "is not always possible, mainly because the workload and the tracing features are unaware of each other" (p. 198).
- **Hardware noise** (hyper-threading shared resources, SMIs) is seen by the workload but is invisible to the trace. This "grey area ... often misleads the analysis" (p. 198-199).
- **3.1 Approach** (p. 199): define noise composition; pick a minimum set of trace events; build a trace-aware workload; make it production-ready.
- **3.2 Definition 1 (Generalized OS noise)** (p. 199): "all the time spent by a CPU executing instructions not belonging to a given application task assigned to that CPU while the task is ready to run." This includes other user threads, not only the OS.
- Link to real-time theory: Equation 1 is the classic worst-case response time, R_i = e_i + sum over higher-priority tasks of (arrivals in R_i) x WCET (p. 199). WCET and arrival curves of OS threads and IRQs are hard to know on modern hardware, so osnoise can **measure the high-priority interference empirically** by running at the same priority as the real workload (e.g. SCHED_FIFO) (p. 199).

### 4. Related Work (p. 199-200)
- Classic HPC: Petrini et al. [15] (ASCI Q), Gioiosa et al. [28], Ferreira et al. [29] (noise injection).
- Workload-based: FTQ [30], Tsafrir "smart timers" [31], sysjitter [32], oslat [33], jHiccup [34], MicroJitterSampler [35]. "Not capable of pointing to the root causes" (p. 200).
- Trace-based: De et al. [36] (OProfile), **Morari et al. [16] built on LTTng** and also captures softirqs, Nataraj et al. [38] (KTAU), Jitter-Trace [40] (perf). "Do not account for how workloads perceive the noise" (p. 200).
- Claim: osnoise is "the only tool for directly monitoring the OS noise" in mainline Linux (p. 200).

### 5. The osnoise Tracer (p. 200-203)
- **5.1 Workload threads** (p. 200). One periodic kernel thread per CPU; can run under SCHED_DEADLINE, FIFO, RR or CFS. Loops reading `trace_local_clock()` (ns resolution). Gap above the tolerance threshold = one noise sample. Runs with preemption and IRQs enabled, so anything can preempt it.
- Summary per period (Fig. 2): RUNTIME, NOISE, % CPU AVAILABLE, MAX SINGLE NOISE (all in µs), plus interference counters per class: HW, NMI, IRQ, SIRQ, THREAD.
- Fig. 2 was taken on a VM, so it shows many HW noise samples: "interference due to virtualization is detected as hardware noise" (p. 201).
- **5.2 Parameters** (p. 201): `osnoise/cpus`, `period_us`, `runtime_us`, `stop_tracing_us` (stop on one noise above X), `stop_tracing_total_us`, `tracing_threshold` (default 5 µs).
- **5.3 Tracing features** (p. 201-202). Probes attach to existing IRQ, softirq and thread entry/exit tracepoints. They (1) count interferences per class, (2) feed the interference counter read by the workload, (3) compute the interferer's execution time, (4) subtract nested noise by rules R1-R7. New tracepoints: `irq_noise`, `softirq_noise`, `thread_noise`, `nmi_noise` (each with nested-free duration) and `sample_threshold` (the workload's view, with the interference count). NMI has no tracepoint, so a special function was added (p. 201, footnote 5).
- Fig. 3 vs Fig. 4: same trace, raw `sched_switch` / `local_timer` events vs osnoise events. The osnoise output is shorter and already does the arithmetic (p. 201-202).
- Trace vs workload gap: trace sums to 1,409,532 ns; workload saw 1,414,624 ns, i.e. 5,092 ns more (p. 202). Causes listed: tracepoint overhead, hardware cost of context switches and IRQ dispatch, cache effects after an interrupt, `irq_enter()`/`irq_exit()` code, the scheduler call itself (p. 202). This is their main argument for the dual design.
- **Hardware noise** (p. 202): the older `hwlat` tracer busy-loops with IRQs and preemption off. osnoise was inspired by it. In osnoise, "when a sample noise is detected without a respective increase in any of the interference counters", the noise is assigned to a layer below the OS.
- **5.4 Interface** (p. 202): ftrace tracer since 5.14; `rtla osnoise` since 5.17 gives long-run summaries or a histogram from `sample_threshold`.
- **5.5 Internals** (p. 202-203). Per-CPU data; config under a mutex outside the loop. No disabling of preemption/IRQs (that would change the noise). On a non-preemptive kernel, it checks "need resched" between reads to imitate full preemption.
- **5.5.2 Reentrancy** (p. 203-204). Fig. 6 shows the race: an IRQ can land between the time read and the counter read. Fix (Fig. 7, `set_int_safe_time()`): read counter, barrier, read time, barrier, re-read counter, loop until equal. Uses local atomic integers and compiler barriers. Claims this gives "measurements within one µs of granularity" (p. 203).

### 6. Experimental Results (p. 203-206)
- **Setup** (p. 203): Dell workstation, AMD Ryzen 9 5900 (12 cores, 24 threads), Fedora 35, kernel 5.15 + PREEMPT_RT, driven by `rtla osnoise`.
- **Configurations** (p. 203):
  - *As-is*: no tuning.
  - *Tuned*: CPUs {0,1} housekeeping, {2..23} for the workload; performance CPUFreq governor; CPU isolation; RCU callback offload; `nohz_full`; all movable kthreads and IRQs moved to {0,1}.
  - *FIFO:1* variants: workload at SCHED_FIFO priority 1. Needed: RT throttling disabled (so RT threads can use more than 95% CPU), `ksoftirqd` and per-CPU RCU threads raised to FIFO 2 to avoid RCU stalls, 10 s period with a 100 µs gap per period, tolerance threshold 1 µs.
  - Default case (SCHED_OTHER, nice 0): 1 s runtime and 1 s period.
- **6.1 Percentage of OS noise** (p. 203, Fig. 8). Six-hour run per config. Max total noise 0.5484% (As-is); min 0.00001% (both Tuned). CPU isolation is the main factor; what is left on isolated CPUs is mostly IRQ work. Note: this is on PREEMPT_RT, which adds average-case overhead.
- **6.2 Noise occurrence analysis** (p. 204, Fig. 9). Six-hour histograms. As-is: 230 out-of-scale samples, max 13,045 µs. As-is + FIFO:1 cuts the max because non-RT threads starve and migrate away, but still has a very high count and a longer tail than Tuned. Tuned has `nohz_full`, so fewer ticks and less `ksoftirqd` timer work. Tuned + FIFO:1: max single noise below 5 µs. Advice: an RT polling app should yield a little CPU now and then (e.g. 100 µs every 10 s) so deferred kworker jobs can run (p. 204).
- They say the experiments also "show the low impact that the osnoise internals imposes", but give no overhead number (p. 204).
- Explicit limit: "results presented in this section are only valid for this specific scenario" (p. 204).
- **6.3 Root cause with osnoise** (p. 204-206). In As-is + FIFO:1, a few samples pass 30 µs. Step 1: trace only osnoise events, stop when one noise > 30 µs (Fig. 10). It shows `irq_noise` from IRQ 62 (`eno1` Ethernet driver) followed by a long `thread_noise` of `ksoftirqd/16`. Step 2: add only softirq events (to keep overhead low). Fig. 11 shows `NET_RX` softirq inside `ksoftirqd`. Step 3: pin IRQ 62 to CPUs 0-1 and re-run 6 hours (Fig. 12). "This configuration alone" brought the tail to Tuned-like figures (p. 205-206).

### 7. Conclusion and Future Work (p. 206)
- Workload tools measure precisely but give no cause; trace tools give the cause but not the noise the thread felt; using both by hand "can often mislead the investigation because the trace is not synchronized with the workload or adds too much overhead" (p. 206).
- Repeats: Linux reaches max sample noise below 5 µs (p. 206).
- Future work: combine with `perf` counters, LTTng and KernelShark GUIs; add memory/cache data, workload-dependent methods, other clock sources, energy-aware methods; a more formal analysis; tests under SCHED_DEADLINE (p. 206).

### References and author bios (p. 206-207)
- 45 references. Relevant for us: Morari et al. [16] (LTTng-based OS noise analysis, IPDPS 2011), Gonzalez et al. [40] (Jitter-Trace on perf), De et al. [36]. First author is a Red Hat real-time kernel engineer and maintainer of the RT tracers (p. 207).

## Tables and figures explained

All figures were viewed as rendered page images.

- **Fig. 1 (p. 198).** SPMD picture: M processors, compute / sync / communication phases, red OS-noise blocks. Point: the slowest processor sets the job's response time, so noise on one CPU delays everyone.
- **Fig. 2 (p. 200).** osnoise summary on a VM, CPUs 0-4. Runtime 1,000,000 µs (1 s) each. Noise 125-5,675 µs per second, so CPU available 99.43%-99.98%. Max single noise 9-202 µs. IRQ counts about 1,000 per second per CPU (this is the 1000 Hz tick). HW counts 1-23. Meaning: even an idle VM loses up to about 0.6% of each CPU, and the hypervisor shows up as "HW" noise.
- **Fig. 3 (p. 201).** Raw ftrace: `sched_switch` and `local_timer_entry/exit` events on CPU 3. To get the noise you must do the arithmetic yourself.
- **Fig. 4 / Fig. 5 (p. 202).** osnoise events for the same window. Four interferers: `sleep:5842` 195,472 ns, `bash:5802` 415,172 ns, `local_timer:236` 5,627 ns (nested inside `sleep:5843`), `sleep:5843` 793,261 ns, already with the timer time removed. Workload's `sample_threshold`: 1,414,624 ns with "interference 4". Trace sum 1,409,532 ns. The 5,092 ns gap is about 0.36% of the noise: small, but it is time the trace cannot explain.
- **Fig. 6, Fig. 7 (p. 203-204).** Pseudo-code of the race, and the real retry loop that keeps the time read and counter read consistent.
- **Fig. 8 (p. 204).** Log-scale bar chart of average % OS noise, error bars = min to max. As-is and As-is FIFO:1 sit near 0.3-0.5%; both Tuned near 0.00001%. Reading: tuning removes about four to five orders of magnitude of noise (0.5484 / 0.00001 is about 55,000x if you compare the reported max and min, my arithmetic). FIFO priority alone barely changes the total; isolation does.
- **Fig. 9 (p. 205).** 3D per-CPU histograms, x = noise duration (µs, 0-100), y = CPU (2-23), z = count over 6 h.
  - (a) As-is: peaks of about 15-18 million counts at a few µs; many samples spread to 50-90 µs. Inset: out-of-scale samples on CPU 9 (176, max 1,536 µs), CPU 12 (53, max 13,045 µs), CPU 20 (1, max 516 µs). 176 + 53 + 1 = 230, matching the text.
  - (b) As-is FIFO:1: similar huge counts; tail now mostly under about 20 µs with a band on one CPU out to about 60 µs (visual reading).
  - (c), (d) Tuned / Tuned FIFO:1: counts collapse to near zero on this scale, all under about 10 µs.
  - (e) zoom of Tuned: peaks about 1,800 counts at 1-2 µs, entries up to about 7 µs.
  - (f) zoom of Tuned FIFO:1: peaks about 2,800-3,000 counts at 1-2 µs, nothing past about 5 µs.
  - Meaning: tuning cuts the number of noise events by roughly four orders of magnitude (millions to thousands over 6 h) and the max length to single-digit µs. Odd detail: FIFO:1 has higher peak counts than plain Tuned in the zoom, but a shorter tail. The paper does not comment on this.
- **Fig. 10 (p. 205).** CPU 16: `irq_noise eno1:62` 2,204 ns, then `thread_noise ksoftirqd/16:129` 45,816 ns; `sample_threshold` 50,946 ns, interference 2; tracing stopped. Trace explains 48,020 ns of the 50,946 ns (about 94%, my arithmetic).
- **Fig. 11 (p. 205).** Same with softirq events: IRQ 3,165 ns; `softirq_entry/exit vec=3 [NET_RX]` inside `ksoftirqd/16`; thread noise 25,438 ns; sample 30,938 ns, interference 2. The extra event confirms the softirq is network receive.
- **Fig. 12 (p. 206).** As-is FIFO:1 after pinning IRQ 62 to CPUs 0-1. Tail now ends near 20 µs (visual reading). Peak counts are still about 15 million, so the number of noise events is still As-is level. The claim "figures like the system Tuned" (p. 206) is only true for the tail, not for the count.

## Key findings to cite (with page numbers)

- osnoise is in mainline Linux since 5.14 and exposed via `rtla osnoise` since 5.17 (p. 197, 202).
- Definition 1: OS noise is all CPU time spent on instructions not of the task assigned to that CPU while the task is ready to run (p. 199).
- Workload-only tools give no root cause; trace-only tools miss the noise the workload feels (p. 197, 200).
- In one example the workload saw 1,414,624 ns of noise; the trace explained 1,409,532 ns; 5,092 ns came from outside the traced events (p. 202).
- Noise with no matching interference-counter increase is attributed to hardware or the hypervisor; on a VM this shows as HW noise (p. 201-202).
- Total noise 0.5484% (As-is) vs 0.00001% (Tuned), 6-hour runs, 24-thread Ryzen, PREEMPT_RT 5.15 (p. 203).
- As-is: 230 samples off the chart, max 13,045 µs (p. 204).
- Tuned + SCHED_FIFO:1: max single noise below 5 µs (p. 204, 206).
- Root cause in As-is FIFO:1: NIC IRQ 62 (`eno1`) and its `NET_RX` softirq in `ksoftirqd/16`; moving the IRQ to housekeeping CPUs removed the tail (p. 204-206).

## Quotable sentences

> "The OS noise is defined as all the time spent by a CPU executing instructions not belonging to a given application task assigned to that CPU while the task is ready to run." (p. 199)

> "The limitation of workload-based tools is that they do not provide any insight into the root cause of the noise. Conversely, trace-based methods show potential causes of latency spikes, but they cannot account for how the workload perceives the noise." (p. 197)

> "This noise observed by the workload but not by the trace creates a grey area that often misleads the analysis." (p. 199)

> "Indeed, the trace cannot be used as the only source of information because it cannot account for the overheads occurring outside the scope of the tracing." (p. 202)

> "It is important to highlight that the results presented in this section are only valid for this specific scenario." (p. 204)

## Methodology weaknesses and things glossed over

- **One machine, one run per config.** Each config is one 6-hour run. No repeats, no variance across runs, no second machine or kernel. The authors admit the results are scenario-specific (p. 204).
- **Tracer overhead is claimed, not measured.** They say osnoise has "low impact" (p. 204) and reduces overhead by pre-processing (p. 202), but report no overhead number and no with/without comparison.
- **No baseline tool.** No head-to-head with sysjitter, oslat, hwlat, or the LTTng-based tool of Morari et al. [16]. So "better than prior work" is argued, not shown.
- **Root-cause accuracy is shown on one case.** Sec. 6.3 is a single anecdote (NIC IRQ). There is no set of injected, labelled faults to measure how often the "interference counter" points at the right cause.
- **Hardware noise is found by elimination.** "No counter moved, so it is hardware" (p. 202) also absorbs any untraced kernel path and tracer overhead. Fig. 4 already shows 5,092 ns that is not hardware but tracing/entry cost.
- **Threshold ambiguity.** The 1 µs threshold is stated in the FIFO:1 paragraph (p. 203); the default is 5 µs (p. 201). It is not clear which threshold the SCHED_OTHER runs used. If different, Fig. 9 panels are not directly comparable. Fig. 9(c, e) shows 1-2 µs samples, which suggests 1 µs was used everywhere, but the text does not say so.
- **FIFO:1 changes the system.** RT throttling is off, `ksoftirqd` and RCU threads are raised to FIFO 2 (p. 203). So the FIFO:1 results mix two changes. Tuned FIFO:1 is not "Tuned plus a priority"; it also changes the priority of the noise sources.
- **The workload is synthetic.** A busy clock-read loop has no cache footprint, no syscalls and no memory traffic. Real NFV code would feel cache and memory interference the loop does not (they list memory/cache as future work, p. 206).
- **"Figures like Tuned" (p. 206) overstates Fig. 12.** The tail shrinks, but the event count stays at the As-is level.
- **3D histograms are hard to read.** Exact counts per CPU and per bin are not given in a table, so readers cannot check most numbers.
- **"Single-digit µs" in the abstract vs "a few tens of µs" requirement in the conclusion** (p. 196, 206) are both used. Only the Tuned FIFO:1 case reaches single-digit µs.

## Open questions the paper leaves

- How much overhead does osnoise add at a 1 µs threshold with all noise tracepoints on? Could our LTTng overhead runs (lttng_only vs baseline) give a comparable number for the passive approach? Partly yes, for LTTng; not for osnoise.
- Can the same nested-subtraction accounting be done **offline from a passive LTTng trace** of the real workload (no synthetic thread)? Our kernel profile already records `irq_handler_entry/exit`, `softirq_entry/exit` and `sched_switch`, so a tool could compute per-thread "stolen while runnable" time. Our work could answer this.
- How well does the interference counter attribute noise when the cause is indirect (cache, SMT sibling, memory bandwidth)? Our blueprint 10 needs the SMT pairing from `/sys` for exactly this reason. Not answered by the paper.
- How does noise look on cloud VMs (steal time, hypervisor)? Fig. 2 hints that it is large and lands in "HW". Our GCP collection runs on VMs, so we could report this.
- Results under SCHED_DEADLINE and on non-RT kernels are left open (p. 206).

## How we can use it

- **Related-work sentence (draft):** "Kernel-level tools such as osnoise (de Oliveira et al., 2023) measure the time a dedicated probe thread loses to IRQs, softirqs, threads and hardware, and attribute it per interference class. They need a synthetic workload on the CPU under test. Our blueprints instead read a passive LTTng trace of the real service and decide which fault explains the slowdown."
- **Method to borrow:**
  - Definition 1 as the precise meaning of "interference" when a blueprint says a thread lost CPU time (blueprints 8, 10, 39).
  - Rules R1-R7 (p. 197) for nested subtraction: when our tools sum per-CPU busy time by context, IRQ time inside a softirq or thread should not be counted twice. Worth checking our tools against this (I have not checked them).
  - The **narrowing loop** of Sec. 6.3 (few events first, stop on a threshold, then add only the needed events) is a written expert procedure. It is very close to how a blueprint "procedure" section reads. Good example for the "how experts encode knowledge" paragraph: here it is prose in a paper plus a kernel tool; ours is a structured blueprint with a tool and a verdict line, run by an LLM agent.
  - Trace-vs-workload cross-check: they compare the trace sum against what the workload felt (Fig. 4). We do a similar check in the agentic OS-noise study (trace on-CPU vs `cpu.stat`). We could cite this as precedent.
- **Compare with our results:**
  - Blueprint 10 (irq_imbalance): same root cause (NIC IRQ + `NET_RX` in `ksoftirqd/N` on one CPU) and same fix (IRQ affinity). Their example: `ksoftirqd/16` thread noise of 45.8 µs on one sample (p. 205). Our partner case shows the same mechanism at a much larger time scale (management requests taking minutes, per the blueprint). We can cite this paper as independent evidence that the mechanism exists.
  - Blueprint 39 (rt_hog): they had to disable RT throttling to let a FIFO thread take more than 95% of a CPU, and had to raise `ksoftirqd`/RCU threads to avoid RCU stalls (p. 203). This is the flip side of rt_hog: what an RT spinner does to the kernel's own threads on that CPU.
  - Blueprint 8 (cpu_starvation): Definition 1 counts other user threads at the same priority as noise. That is exactly the "ready but waiting for the CPU" case blueprint 8 measures.
- **Weakness or reviewer comment of ours it helps fix:**
  - Threat a reviewer could raise: "Why not just use `rtla osnoise`?" Answer: osnoise needs a probe thread that occupies each measured CPU, so it is a benchmark, not a passive monitor of a production microservice. It also only reports interference per CPU, not which service request was hurt. Our setting (passive kernel trace of the real app + blueprint) is different.
  - Threat: "trace-only RCA misses noise outside the trace." This paper shows it directly (Fig. 4, hardware/VM noise in Fig. 2). Our data comes from GCP VMs, so hypervisor noise is invisible to our LTTng traces. We should state this as a limit.
  - Threat for the agentic OS-noise paper: "OS noise" in this literature means µs-scale interference on a CPU while the task is ready. cgroup throttling, memory reclaim and I/O caps are second-scale configuration limits. A reviewer from the RT/HPC community may object to the term. Cite Definition 1 and explain the broader use, or rename (e.g. "OS-level delay").

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Kernel tracing:** direct. The tool is built on kernel tracepoints (IRQ, softirq, sched) and adds its own. The noise sources it names (timer tick, kworkers, RCU callbacks, `ksoftirqd` / `NET_RX`, SMIs, SMT siblings, hypervisor) are the vocabulary of our scheduling-family blueprints (0, 8, 10, 39).
- **Measuring noise with tracing (summary for the OS-noise study):**
  - Workload view: a per-CPU thread reads the clock in a loop; gap > threshold = noise sample (p. 200).
  - Trace view: probes on IRQ / softirq / thread / NMI entry and exit count interferences and compute their nested-free durations (p. 201).
  - Join: each noise sample carries the number of interferences that happened inside it, so it can be tied to the exact events (p. 201).
  - Hardware: a noise sample with zero interferences = below the OS (p. 202).
  - Commands (for the user's own tests, from the kernel docs this paper describes; I have not run them here): `rtla osnoise top -c 2-11`, `rtla osnoise hist -c 2-11 -d 60s`, and stop-on-spike tracing `rtla osnoise top -c 2 -s 30 -t` (stop if one noise > 30 µs, save trace). Flag names should be checked against the installed `rtla --help`.
- **LTTng link:** future work explicitly names LTTng as a front-end (p. 206), and Morari et al. [16] did OS-noise analysis on LTTng. Whether LTTng-modules can record the `osnoise:*` tracepoints is not stated in the paper (see To verify).
- **Agentic RCA:** no direct link. The root-cause step in Sec. 6.3 is done by a human expert following a manual narrowing loop.

## To verify

- Whether LTTng-modules (2.15) has probes for the `osnoise:*` tracepoints (`sample_threshold`, `irq_noise`, `thread_noise`, ...). Not in the paper.
- Whether our blueprint tools (e.g. 10_irq_imbalance, 0_host_triage) subtract nested IRQ/softirq time per rules R1-R7. I did not check the code.
- Exact `rtla osnoise` flag names on the installed kernel version.
- Which tolerance threshold the SCHED_OTHER experiments used (paper unclear, p. 203).

## Terms

- OS noise (OS jitter): time a CPU spends on anything other than the task assigned to it while that task is ready to run.
- osnoise tracer: a Linux ftrace tracer (kernel 5.14+) that runs a clock-reading thread per CPU and records which interrupts or threads stole its time.
- rtla (Real-Time Linux Analysis): a user-space tool in the kernel tree (5.17+) that drives osnoise and other RT tracers and prints summaries or histograms.
- hwlat: an older Linux tracer that busy-loops with interrupts off to detect delays caused by hardware or firmware.
- Housekeeping CPU: a CPU kept for system daemons, kernel threads and interrupts, so other CPUs can stay isolated.
- Isolated CPU: a CPU kept free of most OS work so a latency-sensitive task can run there alone.
- nohz_full: a kernel boot option that stops the periodic scheduler tick on CPUs that run only one task.
- RCU callback offload: moving the kernel's RCU clean-up work off isolated CPUs onto housekeeping CPUs.
- PREEMPT_RT: a kernel patch set that makes almost all kernel code preemptible and runs interrupt and softirq work in threads, to bound latency.
- NMI (non-maskable interrupt): an interrupt that cannot be disabled and preempts everything on a CPU.
- Softirq: deferred kernel work that runs after a hardware interrupt, such as network receive (NET_RX).
- ksoftirqd/N: the per-CPU kernel thread that runs softirq work when there is too much of it, or always under PREEMPT_RT.
- SMI (system management interrupt): a firmware interrupt that pauses the CPU outside the OS's view.
- Interference counter: an osnoise per-CPU count of interrupts and threads that ran, used to tie a noise sample to its causes.
- Tolerance threshold: the minimum gap between two clock reads that osnoise counts as noise (default 5 µs).
- NFV (Network Function Virtualization): running network functions (routers, 5G radio processing) as software on general servers.
- vRAN: the radio access part of a mobile network, run as software; needs tens-of-µs latency.
- SPMD (single program, multiple data): an HPC model where one process per CPU runs the same code and all sync at the end, so the slowest CPU sets the pace.
- SCHED_FIFO: Linux real-time policy where a thread runs until it blocks or a higher-priority thread arrives.
- RT throttling: a Linux limit that by default lets real-time threads use at most 95% of each CPU.
- WCET (worst-case execution time): the longest time a piece of code can take, used in real-time schedulability analysis.
- DPDK Poll Mode Driver: a user-space network driver that busy-polls the NIC instead of waiting for interrupts.
