# OS noise mitigations for benchmarking (Toufie & Kabaso 2024)

Paper id: P-161.

## Citation

- **APA:** Toufie, Z., & Kabaso, B. (2024). Os noise mitigations for benchmarking web browser execution environment performance. *Discover Computing*, *27*, Article 37. https://doi.org/10.1007/s10791-024-09471-4
- **In-text:** (Toufie & Kabaso, 2024)
- **PDF:** `research-docs/papers/Os noise mitigations for benchmarking web browser execution environment performance.pdf`
- **Version:** Published version (Springer Nature, open access, CC BY 4.0). Received 26 June 2024, accepted 3 October 2024 (p. 1). Page numbers here are the PDF pages 1-29; the journal uses an article number (37), not page ranges.
- **Cite key:** toufie2024osnoise

```bibtex
@article{toufie2024osnoise,
  author  = {Toufie, Zahir and Kabaso, Boniface},
  title   = {Os noise mitigations for benchmarking web browser execution environment performance},
  journal = {Discover Computing},
  year    = {2024},
  volume  = {27},
  number  = {},
  pages   = {37},
  doi     = {10.1007/s10791-024-09471-4}
}
```

The title is printed as "Os noise" (lower-case s) on p. 1. Keep it as printed, or wrap in braces if the style changes case. "37" is the article number, not a page range.

## Why it matters for our paper (2–4 lines)

It gives a ready checklist of eight Linux OS noise sources (CPU sharing, timer ticks, frequency scaling, IRQs, swap, THP, NUMA balancing, CPU-vulnerability mitigations) and the commands to turn them off (p. 3, pp. 23-27). Useful for the **threats to validity / discussion** part: a reviewer can ask whether our fault signals are mixed with OS noise on shared GCP VMs. It is also a useful **background** reference for the user's OS-noise study. It is a weak paper (one old laptop CPU, no per-mitigation ablation, no statistics), so cite it as a practical checklist, not as strong evidence.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical (small experiment) + practical how-to guide |
| Data source | PolyBench/C 4.2.1 run time, measured with POLYBENCH_TIME (p. 4) |
| Scope (country, system, domain) | Linux (Fedora 39), one Intel i7-2630QM machine; motivated by web-browser JS/WASM benchmarking but no browser was measured (p. 4) |
| Period | Not stated (paper submitted June 2024) |
| Sample size (N, unit) | 30 benchmarks x 2 conditions x 10 script executions x 5 runs each = 50 runs per benchmark per condition (p. 4) |
| Main method | Before/after: all 8 mitigations off vs all on (p. 4) |
| Evaluation (metric, baseline) | Mean execution time per benchmark, "speed up" column, density plots of run times; baseline = default Fedora with no mitigation (p. 6) |
| Main finding (one line, with number) | Every one of 30 benchmarks got faster with mitigations, from 0.09% (atax) to 15.9% (floyd-warshall, 32.26 s -> 27.13 s), and run-time spread looked much narrower (p. 6, Figs. 2-31) |

## Section-by-section notes

### Abstract
- Claims web-browser execution environment (EE) studies use sound benchmarks but "often overlooked" OS noise (p. 1).
- Lists the OS noise types on an Intel/Linux machine, proposes mitigations, tests them with PolyBench/C. Not all noise was removed, but the provided mitigations "significantly reduced OS noise" (p. 1). Note: they never measure OS noise directly; they infer it from run time.

### 1. Introduction
- Browser EEs (JavaScript, WebAssembly) host ever heavier apps (p. 1).
- From their own earlier review of 133 browser EE performance studies since 2014, only one study [45] applied any OS noise mitigation (it disabled CPU vulnerability mitigations and maximised CPU frequency) (p. 2).
- All 133 studies were exposed to at least some of the eight noise types (p. 2). This is asserted, not shown.
- Argues that modern multitasking and hybrid performance/efficiency cores make noise mitigation "a fundamental part" of benchmarking (p. 2). Note: their own test CPU has no hybrid cores, so this motivation is not tested.
- Two contributions: (1) show the impact of mitigations; (2) show how to mitigate, with a practical example (p. 2).

### 2. Background
- Defines OS noise as time when a CPU runs instructions not part of the task even though the task is ready to run (p. 2). Cites Oliveira et al. 2023 (osnoise in Linux) [52].
- Simple example: two tasks sharing one CPU for 30 s, each gets 50% of time (p. 2).
- Reviewed studies describe benchmark algorithms well but give no information on noise mitigation (p. 2).

### 3. Methodology
- Hardware advice: at least two cores per socket, each with two hyper-threads (HT/SMT), so one core can be isolated for the benchmark and the rest left for the OS (p. 2). HT only matters if the benchmark is multi-threaded (p. 2).
- Eight mitigations, all deployed together (p. 3):
  1. CPU isolation: isolated CPU gets no load balancing; benchmark is pinned to it.
  2. Timer ticks: reduce scheduler ticks on the isolated CPU.
  3. CPU frequency scaling: set to max frequency for "stable and uniform" speed.
  4. Interrupt affinity: move IRQ handling off the isolated CPU with irqbalance.
  5. Disable swap.
  6. Disable transparent huge pages (THP).
  7. Disable NUMA memory balancing.
  8. Disable CPU vulnerability mitigations (Spectre, Retbleed, Downfall).
- Note: item 8 is not noise. It changes the code path the CPU runs (a constant bias), and it makes the system less secure. Mixing it with true noise sources makes the "faster" result hard to read.
- Says the same ideas can apply to Windows, macOS, SunOS, BSD, but gives no evidence (p. 3).
- Fig. 1: a loop of Identify OS noise -> Mitigations -> Performance analysis -> Findings (p. 3). Conceptual only.

### 4. Benchmarking instruments
- Chose PolyBench/C v4.2.1 because it is the most used suite across the 133 reviewed studies, free, portable, and ported to WASM (p. 4).
- PolyBench's script: 5 runs per benchmark, drop the extreme runs, take the mean of the middle 3, within a 5% maximum deviation (p. 4).
- 30 numerical kernels with static control flow (linear algebra, stencils, data mining, medley) (p. 4, Table 1 p. 5).
- Testbed: Intel i7-2630QM at 2.00 GHz, minimal Fedora 39 x86_64, bash 5.2.26, gcc 13.3.1, flags POLYBENCH_TIME and -O3 (p. 4).
- Note: no browser, no JS, no WASM. The test is native C only, though the title is about browser EEs.

### 5. Findings
- Each script run 10 times, so 50 runs per benchmark, with extremes of each execution dropped (p. 4). Run once with no mitigations and once with all mitigations (p. 4).
- Results in Table 2 (p. 6) and Figs. 2-31 (pp. 6-16). Red = no mitigation, green = all mitigations (p. 4).
- Claim: all 30 benchmarks improved; the green densities are "much narrower" (p. 4).
- Claim: with all noise removed, the density would collapse to one point (p. 4). This is too strong: caches, memory layout and hardware state also vary run to run.
- 5.1 to 5.6 (pp. 5-21): one short paragraph per benchmark, each with two bullets: improvement is "substantial / significant / minor" and spread is "narrower / significantly / substantially narrower". The words are used without any definition or number. "Significant" is not a statistical test here. Only atax, bicg and doitgen are called "minor" improvements (p. 18).

### 6. Discussion
- Mitigations give faster runs and smaller spread, so a "more controlled benchmarking environment" (p. 21).
- Claims less CPU resource and time could be needed on expensive systems (p. 21). Not measured.
- Across varied algorithm categories (Table 3, p. 21), they "reasonably deduce" mitigations help any algorithm (p. 22). Only one kind of workload (single-thread numeric C) was tested.
- Limitations: HT/SMT noise and Kernel Samepage Merging (KSM) were not mitigated (p. 22). Different OS designs may block applying all mitigations (p. 22).

### 7. Conclusion
- Repeats: few studies mitigate noise; mitigation improves performance "regardless of the type of task" (p. 22). Again, broader than the evidence.

### 8. Future directions
- Residual noise is visible in the density widths; study HT, SMT, KSM; extend to ARM, RISC-V (p. 22).
- Review whether PolyBench/C is still fit for purpose (p. 22).
- AI/ML workloads might gain shorter run time and lower power (p. 22). Power was never measured.
- Data: only means in Table 2; detailed data in Supplementary files (p. 22). I did not see the supplementary files.

### Appendix A. Linux-based OS mitigations (pp. 23-27)
Commands are printed as images; I read them from rendered pages.
- A.1 CPU isolation: `taskset -pc 6 999`; `grubby --update-kernel DEFAULT --args="isolcpus=6,7"`; move kernel threads (children of PID 2) with `pgrep -P 2 | xargs -i taskset -pc 0-5 {}` or `tuna isolate --cpus=6,7`; set workqueue cpumask to `3f` under `/sys/devices/virtual/workqueue` (pp. 23-24).
- A.2 Timer ticks: `grubby ... --args="nohz_full=6,7"`; "the timer tick cannot be completely eliminated" (p. 24).
- A.3 Frequency: `cpupower frequency-info` (their machine shows max transition latency 20.0 µs); set `performance` in `/sys/devices/system/cpu/cpufreq/policy7/scaling_governor` (p. 25).
- A.4 IRQ affinity: `irqbalance --foreground --oneshot` (pp. 25-26).
- A.5 `swapoff -a`; A.6 `echo never > /sys/kernel/mm/transparent_hugepage/enabled`; A.7 disable `numad` and `echo 0 > /proc/sys/kernel/numa_balancing` (p. 26).
- A.8 `grubby ... --args="mitigations=off"` (p. 27).
- Last advice: measure each change with the Linux kernel osnoise tracer or Jitter-Trace (p. 27). They recommend this but did not do it in the paper.
- Note on numbering: the text says "pin to CPU 7" and "isolate CPUs 7 and 8", but the commands use 6 and 6,7 (pp. 23-24). The text counts from 1, Linux counts from 0. Easy to misread.

## Tables and figures explained

- **Table 1 (p. 5):** the 30 PolyBench kernels with a short description and category. Context only.
- **Table 2 (p. 6):** mean time with and without mitigations, the difference, and a "Speed up" column.
  - The "Speed up" column is not a speedup ratio. I checked it: it equals difference / no-mitigation time x 100, so it is the **percent reduction in run time**. Example: floyd-warshall 5.122 / 32.256 = 15.88%, matches 15.8798; 2mm 0.178 / 14.315 = 1.25%, matches 1.2466 (p. 6). The paper never states the unit.
  - Range: 0.09% (atax, 7 µs saved on 7.7 ms) to 15.9% (floyd-warshall) and 15.0% (durbin, 0.67 ms saved on 4.46 ms) (p. 6).
  - Rough split by my count: 6 benchmarks under 1.1% (atax, doitgen, 3mm, nussinov, cholesky, adi), about half between 1% and 5%, and 9 above 5% (durbin, fdtd-2d, floyd-warshall, gesummv, gramschmidt, heat-3d, jacobi-1d, jacobi-2d, ludcmp, syrk) (p. 6).
  - Meaning: for most kernels the mean shifts by a few percent. That is the same size as many effects papers report, so ignoring noise can hide or fake a result. But the mean shift mixes noise removal with bias changes (mitigations=off, pinned vs unpinned), so the table cannot say which part is "noise".
  - "Measured in seconds to within a nanosecond" (p. 6). Nine decimals are printed, but the precision of the timer and of the means is not justified.
- **Figs. 2-31 (pp. 6-16):** kernel density plots of execution time, y-axis "Density (10 Rounds)", dashed vertical lines appear to be the two means (the red line in Fig. 2 sits at about 15.62 s, matching Table 2). I looked at all 30 as images. What they show:
  - Big separation and a wide red tail for the long kernels: e.g. floyd-warshall red spreads from about 29 to 34.5 s, green is a spike near 27.1 s (Fig. 24, p. 14); gramschmidt red 30-34.5 s vs green near 30.1 s (Fig. 19, p. 12); ludcmp red up to 26 s vs green near 22.5 s (Fig. 21, p. 13).
  - The fastest no-mitigation runs often reach the green spike. So mitigations mostly cut the **slow tail**, they do not make the best case faster. This fits a "noise adds delay" story.
  - Heavy overlap for atax (Fig. 13, p. 10), bicg (Fig. 14, p. 10) and doitgen (Fig. 15, p. 11). In atax, part of the red mass is to the left of the green peak, so some unmitigated runs were faster.
  - Green is still multi-modal in several plots: gemver has a second green peak near 0.0513 s (Fig. 5, p. 7), bicg has extra green bumps (Fig. 14, p. 10), durbin and adi show two green peaks (Figs. 18, 26). This is residual noise or another source of run-to-run change the paper does not explain.
  - Durbin red mass is far right (about 0.0045 s) vs green about 0.0038 s, no overlap (Fig. 18, p. 12): for a 4 ms kernel, startup and scheduling effects dominate.
  - No variance, standard deviation, or coefficient of variation is reported anywhere. "Narrower" is judged by eye.
- **Table 3 (p. 21):** the same kernels grouped by category. No result in it.
- **Fig. 1 (p. 3):** a conceptual loop, no data.

## Key findings to cite (with page numbers)

- Of 133 browser EE performance studies since 2014, only one used any OS noise mitigation (p. 2).
- With eight mitigations all on, all 30 PolyBench/C kernels ran faster; the reduction ranged from 0.09% (atax) to 15.9% (floyd-warshall, 32.26 s to 27.13 s) (p. 6).
- The run-time spread looked much narrower with mitigations (Figs. 2-31, pp. 6-16; text p. 4).
- HT/SMT and KSM noise were not mitigated and residual spread remains (p. 22).
- The timer tick cannot be fully removed even with nohz_full (p. 24).
- They recommend the kernel osnoise tracer or Jitter-Trace to measure each mitigation (p. 27).

## Quotable sentences

> "OS noise refers to the period when a CPU processes instructions that are not part of a specific application task or process, despite that task or process being ready to execute." (p. 2)

> "OS noise mitigation should be considered to be a fundamental part of any computer software performance benchmarking research." (p. 2)

> "Whilst not all OS noise was mitigated against, our results confirm that the OS noise mitigations that were provided, significantly reduced OS noise." (p. 1)

> "In order to measure the effectiveness of each OS configuration change in mitigating against OS noise, one should use an OS profiling tool such as the Linux Kernel OS Noise Tracer or Jitter-Trace" (p. 27)

## Methodology weaknesses and things glossed over

- **No browser was tested.** Title and motivation are about JS/WASM EEs, but only native C PolyBench ran (p. 4). The browser claim is not supported.
- **All-or-nothing design.** All eight mitigations switched on together (p. 4). No per-mitigation ablation, so we cannot know which one mattered. Their own advice to measure each change with osnoise (p. 27) was not followed.
- **Bias vs noise are mixed.** `mitigations=off` and the performance governor change the mean, not just the noise. A faster mean is reported as "less noise". Pinning to an isolated core vs letting the scheduler migrate also changes cache behaviour.
- **No direct noise measurement.** OS noise is inferred from wall-clock time only. No osnoise, perf, ftrace or interrupt counts. The claim "significantly reduced OS noise" (p. 1) has no direct evidence.
- **No statistics.** No standard deviation, CV, confidence interval, or test. "Significant" and "substantial" are used as plain words (pp. 5-21).
- **Unclear sample unit.** "50 runs per benchmark where the outmost benchmarks ... were discarded" (p. 4) and y-axis "Density (10 Rounds)". It is unclear if the plots show 10 means, 30 retained runs, or 50 runs. The PolyBench script's 5% deviation filter may also discard noisy runs before they are plotted, which hides the very noise being studied.
- **Order, reboot and thermal effects not reported.** Kernel command-line changes need a reboot. Order of the two conditions, warm-up, and laptop temperature (the i7-2630QM is a 2011 mobile chip; to verify) are not reported.
- **Frequency is not truly fixed.** The performance governor does not turn off Turbo Boost, so frequency can still change with temperature. Turbo is not mentioned (pp. 3, 25).
- **NUMA step likely does nothing.** A single-socket laptop CPU has one NUMA node, so disabling NUMA balancing should have no effect here. Not discussed.
- **HT sibling sharing.** They isolate logical CPUs 6 and 7. On many Intel layouts, CPU n and n+4 are sibling threads of the same core, so the isolated CPUs may share physical cores with busy non-isolated CPUs. I'm not sure of the enumeration on their machine; the paper does not say. They admit HT noise was not mitigated (p. 22).
- **Baseline is not described.** "Standard and minimal" Fedora "with no special settings" (p. 4), but what was running in the background is not given.
- **Overreach in claims.** "Regardless of the type of task" (p. 22) from one machine, one single-threaded numeric suite. Power and cost savings claimed (pp. 21-22) but never measured.
- **Appendix CPU numbering mismatch** between text (7, 8) and commands (6, 7) (pp. 23-24).
- **Not peer-benchmarked.** Only one prior study is compared conceptually, and it is their own review [53] that sets the "133 studies" number.

## Open questions the paper leaves

- Which single mitigation gives most of the gain? Could our work answer it? Partly: our kernel traces record IRQ, softirq, sched_switch and power_cpu_frequency events, so the noise sources on a CPU can be counted directly per run. We did not run mitigation ablations, though.
- How much of the "speedup" is bias (mitigations=off, pinning) and how much is real noise removal? Not answered by us.
- Do the results hold for multi-threaded, I/O-heavy, or containerised workloads (like microservices) and on cloud VMs where the hypervisor adds noise the guest cannot control? Our GCP VM runs are exactly this setting; we could report baseline run-to-run spread per environment.
- Does noise mitigation change which root cause a diagnosis tool finds? Open; relevant to our noisy_neighbor and CPU-frequency style problems.
- What does residual multi-modality in the green plots come from? A kernel trace would show it; they did not trace.

## How we can use it

- **Related-work sentence (draft):** "OS noise, such as timer ticks, interrupts, frequency scaling and memory management, adds run-to-run variance and can bias benchmark results; Toufie and Kabaso (2024) report that switching off eight such sources on Linux reduced PolyBench/C run time by up to 15.9% and visibly narrowed its spread."
- **Method to borrow:**
  - Their eight-item list as a checklist for our threats-to-validity section: say which of these were on or off on our GCP collection VMs (we did not isolate CPUs; containers share cores; cloud adds hypervisor noise).
  - Their advice to use the osnoise tracer: our LTTng kernel profile already records irq, softirq, sched and power_cpu_frequency events, so we can quantify noise per run from data we already have, which is stronger than their wall-clock-only approach.
  - Report spread (CV, percentiles) of baseline runs, not just means. This paper shows means can move a few percent purely from setup.
- **Compare with our results:** No direct comparison. Their effect sizes (mostly 1-5% mean shift, up to 16%) give a scale: if a fault effect in our runs is a few percent of latency, a reviewer can say it is within OS-noise range. Our injected faults are usually much larger, which we should state with numbers from our baseline runs.
- **Weakness or reviewer comment of ours it helps fix:** A threat a reviewer could raise: "Your runs are on shared cloud VMs without noise control; are your labels and tool verdicts robust to OS noise?" Our answer: (a) we record the noise sources in the kernel trace, (b) we have healthy baseline runs per environment, (c) tool decision rules compare against baselines, not absolute values. For the user's OS-noise / cgroup-limit study, this paper is a background citation for "noise sources and standard mitigations". No PLAN.md ids checked (to verify).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Real but indirect link. The paper is about benchmarking hygiene, not diagnosis, and uses no tracing.
- Its noise list matches event groups in our kernel traces: timer ticks and IRQs (irq_handler_entry/exit, softirq, hrtimer), scheduler interference (sched_switch, sched_migrate_task), frequency scaling (power_cpu_frequency), memory effects (page faults, THP/compaction). A blueprint for "OS noise / noisy neighbor" could use the same list as the candidate causes and read them directly from the trace.
- It points to the Linux osnoise tracer (ftrace) (p. 27), which is a natural tool reference for kernel-level noise measurement next to LTTng.
- No agent, no LLM, no expert-knowledge encoding (no SOPs or runbooks). No link to blueprints as a method.

## To verify

- Issue number for Discover Computing vol. 27: none printed; left empty.
- Whether the PolyBench 5% deviation rule discarded runs in either condition (not stated, p. 4).
- What the density plots are computed over (10 means vs 30 or 50 runs) (p. 4, figure y-axis).
- Supplementary Information files (detailed data) were not read; only the main PDF.
- i7-2630QM core/thread count and turbo behaviour (outside knowledge, not stated in the paper).
- CPU sibling layout (which logical CPUs share a core) on their machine; not stated.

## Terms

- OS noise: time when the CPU runs something other than your ready-to-run task, such as kernel work, interrupts or other processes.
- Execution environment (EE): the runtime that runs code inside a browser, such as a JavaScript engine or WebAssembly runtime.
- WebAssembly (WASM): a compact binary code format that browsers can run at near-native speed.
- PolyBench/C: a suite of 30 small numeric C kernels (matrix maths, stencils) used to benchmark compilers and runtimes.
- isolcpus: a Linux boot option that keeps the scheduler from placing normal tasks on chosen CPUs.
- taskset: a Linux command that pins a process to specific CPUs.
- nohz_full: a Linux boot option that stops the periodic scheduler tick on CPUs that run only one task.
- Timer tick: a regular interrupt the kernel uses to run the scheduler and update time.
- Scaling governor: the Linux policy that decides CPU clock speed; "performance" keeps it at the highest normal level.
- Turbo Boost: an Intel feature that raises clock speed above base when temperature and power allow, so speed can still vary.
- IRQ affinity: which CPUs are allowed to handle a given hardware interrupt.
- irqbalance: a Linux daemon that spreads interrupts over CPUs and can keep them off isolated CPUs.
- Transparent huge pages (THP): the kernel merging normal 4 KB memory pages into large pages automatically, which can cause pauses.
- NUMA balancing: the kernel moving memory pages between memory nodes to be close to the CPU using them; only matters on multi-node machines.
- CPU vulnerability mitigations: kernel fixes for hardware security bugs like Spectre that slow some code; `mitigations=off` disables them.
- Kernel Samepage Merging (KSM): the kernel merging identical memory pages to save memory, which costs CPU time in the background.
- Hyper-threading (HT) / SMT: one physical core running two hardware threads that share its resources, so they can slow each other.
- osnoise tracer: a Linux ftrace tracer that measures how much OS noise each CPU sees and what caused it.
- Kernel density plot: a smoothed histogram showing how run times are spread.
