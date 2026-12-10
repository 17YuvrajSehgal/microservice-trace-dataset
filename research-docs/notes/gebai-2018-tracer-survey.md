# Survey and analysis of kernel and userspace tracers on Linux (per-event overhead of LTTng, ftrace, perf, eBPF, SystemTap, strace and others)

## Citation

- **APA:** Gebai, M., & Dagenais, M. (2018). Survey and analysis of kernel and userspace tracers on Linux: Design, implementation, and overhead. *ACM Computing Surveys*, 51(2), 26:1-26:33. https://doi.org/10.1145/3158644
- **In-text:** (Gebai & Dagenais, 2018)
- **PDF:** `research-docs/papers/claude-recommendations/2018_Survey-and-Analysis-of-Kernel-and-Userspace-Tracers-on-Linux.pdf`
- **Version:** Accepted author version (refereed), from the PolyPublie repository of Polytechnique Montreal (PDF p. 1 is the repository cover sheet, which gives the citation above). It is NOT the publisher layout. The published version has pages 26:1-26:33; this PDF has 20 paper pages. All page numbers below are **PDF pages** (PDF p. 2 = printed page 1 of the author version). They will not match the ACM page numbers.
- **Cite key:** gebai2018tracers
- **First author confirmed:** Mohamad Gebai (PDF p. 1 and p. 2). Second author is printed as "Michel Dagenais" on the cover and "Michel R. Dagenais" on p. 2.

```bibtex
@article{gebai2018tracers,
  author  = {Gebai, Mohamad and Dagenais, Michel R.},
  title   = {Survey and Analysis of Kernel and Userspace Tracers on Linux: Design, Implementation, and Overhead},
  journal = {ACM Computing Surveys},
  year    = {2018},
  volume  = {51},
  number  = {2},
  pages   = {26:1--26:33},
  doi     = {10.1145/3158644}
}
```

## Why it matters for our paper (2–4 lines)

This is the standard reference for "how much does one kernel trace event cost, and which tracer is cheapest". It measures LTTng at 92 ns per kernel event, the lowest of all kernel tracers tested (ftrace 116, perf 121, eBPF 128-140, SystemTap 130) (p. 12). It also shows LTTng scales flat to 64 cores while ftrace (global clock), eBPF and SystemTap blow up (p. 15). Use it in the method section to justify "why LTTng" and in threats to validity for "is full kernel tracing too heavy?". It does not answer the second question fully: it measures a single event in a tight loop, not the slowdown of a real application.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Survey + microbenchmark study (design review of tracers, then measurement) |
| Data source | Own microbenchmarks: a kernel module with a tight loop calling one tracepoint, reading hardware counters before and after each call (p. 10) |
| Scope (country, system, domain) | Linux tracers. Kernel: LTTng, LTTng-kprobe, ftrace, perf, eBPF, SystemTap. User space: LTTng-UST, LTTng tracef(), printf, Extrae, VampirTrace, SystemTap, a minimal in-house tracer (LW-ust). System calls: ftrace, LTTng, strace (p. 6-10, p. 18-19) |
| Period | Software of about 2016-2017: Linux 4.5.0 (4.7.0 / 4.12 for eBPF), LTTng 2.9-rc1, SystemTap 3.0, Extrae 3.3.0, VampirTrace 5.14.4 (p. 8, p. 11) |
| Sample size (N, unit) | 5000 tracepoint calls per tracer per run in steady state; 5000 per core for scaling tests; two runs per tracer because only 4 hardware counters fit per run (p. 10). User-space figure shows 1000 samples per tracer (p. 16) |
| Main method | Per-call latency (ns) plus PMU counters (L1/cache misses, cycles, instructions, TLB misses, bus cycles, branches) per call; interrupts disabled; calls hit by an NMI are dropped (p. 10, p. 12) |
| Evaluation (metric, baseline) | Mean, standard deviation and 90th percentile latency per event; baseline "None" = tracepoint compiled in but disabled (17 ns) (p. 6, p. 12) |
| Main finding (one line, with number) | LTTng kernel tracepoint costs 92 ns per event vs 116 ns ftrace, 121 perf, 128-140 eBPF, 130 SystemTap; strace makes an empty syscall cost 18,991 ns vs 63 ns untraced (p. 12, p. 19) |

## Section-by-section notes

Page numbers are PDF pages.

### Abstract

- A "hands-on comparison" of modern Linux tracers in kernel and user space (p. 2).
- The authors build microbenchmarks that measure overhead and also sample fine-grained hardware metrics to explain the cause of each tracer's overhead (p. 2).
- Goal: help users choose and configure tracers to reduce overhead (p. 2).

### I. Introduction

- Tracing is framed as "a sophisticated form of logging" done by a tracer that gives efficient, configurable logging (p. 2).
- The Linux kernel has "over 1000 tracepoints", and the event volume makes low-impact tracers necessary (p. 2).
- Contributions (p. 2): a deep look at tracer design; comparing tracers by low-level metrics so that design and coding choices are visible; a benchmarking method that runs on real hardware instead of emulators.

### II. Previous work

- Earlier studies either measured only hardware-counter sampling (Bitzes & Nowak), ran general benchmarks under LTTng without explaining the cause of overhead (Sivakumar & Sundar Rajan), focused on MPI tools, on perf internals only, or on LTTng event latency without comparison (Desnoyers 2009) (p. 2-3).
- They note commercial tools are built on the same infrastructures: Brendan Gregg's work uses perf and eBPF; SysDig uses kernel tracepoints (p. 3). So the measured overhead "directly applies" to those tools (p. 2).

### III. Definitions and nomenclature

- Definitions of tracepoint, probe, event, payload, ring buffer, atomic operation (p. 3).
- Key split (p. 3-4): a **tracer** does "callback, serialize, write" (write to a ring buffer); an **aggregator** (eBPF, SystemTap) does "callback, compute, update" and outputs metrics or alerts in real time, "on the critical path of the applications, contrary to the post-mortem nature of trace analysis" (p. 3). Aggregators often do not read the clock on each callback (p. 4).
- A tracer can use several callback implementations, which implement one or more mechanisms. Example: LTTng can use TRACE_EVENT or Kprobes; Kprobes can use a trap or a trampoline (p. 3).

### IV. Callback mechanisms

- Static vs dynamic instrumentation. Static is compiled in; dynamic is inserted at run time. Not the same as "dynamic tracing" (turning tracing on/off at run time) (p. 4).
- **A. Function instrumentation:** gcc `-pg` (mcount, used by ftrace for kernel function entry) and `-finstrument-functions` (used by LTTng UST) (p. 4).
- **B. Static tracepoints:** a disabled tracepoint is just a branch check; code is placed off the hot cache lines; LTTng introduced "Immediate Values" so the check does not read memory (p. 4). In the kernel these are the TRACE_EVENT macro (p. 4). LTTng UST uses the same idea in user space (p. 5).
- **C. Trap:** Kprobes replace an instruction with a breakpoint (int3), the handler calls the probe, then the copied instruction runs (Fig. 1, p. 5). Ptrace also uses traps; it is an infrastructure, not a tracer; GDB uses it (p. 5).
- **D. Trampoline:** optimized Kprobes replace the instruction with a jump to a detour region. Cheaper than a trap but only possible when conditions hold (instruction length etc.), otherwise the kernel falls back to the breakpoint (p. 5).

### V. The tracers

- Excluded: DTrace (little activity, 13 mailing list posts in H1 2017, Linux port never stable) and Ktap (superseded by eBPF) (p. 5-6).
- **None:** baseline with tracing disabled; measures only the disabled check (p. 6).
- **Ftrace** (p. 6-7): in mainline kernel, controlled via debugfs. Per-CPU ring buffer made of a linked list of pages. Reentrancy via reserve / write / commit. Reader swaps a "reader page" with the head page by CAS. Default clock is CPU-local (fast, but not monotonic across CPUs). Events are limited to one page in size, and memory barriers are needed at every page boundary. Trace stays in memory unless read or piped.
- **LTTng** (p. 7-8): out-of-tree kernel modules plus a userspace daemon. Designed for minimal impact; fully reentrant, interrupt-safe and NMI-safe. Per-CPU buffers split into **sub-buffers** (Fig. 2, p. 7). Slot reservation via local CAS. LTTng's needs led to "local atomic operations" in the kernel (no bus LOCK prefix for CPU-local data) (p. 7). RCU for control variables so readers never wait (p. 7). Sub-buffers mean events can be larger than a page and barriers are paid only at sub-buffer boundaries. On x86-64 write barriers are nearly free because of TSO; on ARM they cost more (p. 8).
- **LTTng-kprobe:** same LTTng, but the callback comes from Kprobes instead of TRACE_EVENT. Isolates the cost of the callback mechanism (p. 8).
- **Perf** (p. 8): built on perf_events; aimed at sampling and profiling; can record tracepoints. The paper states perf's scope "is restricted to a single process" (p. 8). This is questionable (see weaknesses).
- **eBPF** (p. 8): aggregator, not a tracer. The authors wrote a minimal eBPF program that reads the clock and writes timestamp + payload to an eBPF array (data never read), hooked via Kprobes. A second variant "eBPF-tracing" hooks the kernel tracepoint directly (needs kernel 4.7+), run on a 4.12 kernel (p. 8).
- **SystemTap** (p. 8): scripts compiled to a kernel module, inserted via Kprobes; aggregator; a tracer-like probe was simulated (time + constant payload into an array).
- **Strace** (p. 8): uses ptrace; traps on every syscall entry and exit, plus scheduling between two processes; "typically adds a large overhead which doesn't usually suit production environments".
- **SysDig** (p. 8-9): not benchmarked. Users cannot control its kernel part; it does on-the-fly metrics, and it uses the same tracepoint infrastructure, so its cost is "implicitly covered".
- **User space:** printf (thread-safe via a lock, not reentrant) (p. 9); LTTng UST (ring buffer, URCU, no data copy and no syscalls in the fast path) (p. 9); LTTng `tracef()` (printf-style string payload into LTTng's buffer, added for a fair comparison with printf) (p. 9); Extrae (HPC tracer from BSC, fixed two-integer payload) (p. 9); VampirTrace (HPC, per-thread buffers; benchmarked by toggling tracing in a loop) (p. 9); LW-ust (in-house, clock read + copy into a per-CPU buffer, no safety; a lower bound) (p. 9-10).
- **Table I** (p. 11): which callback mechanisms each tracer supports and which were benchmarked. LTTng benchmarked with TRACE_EVENT, Kprobe, optimized Kprobe, and user-space function call. eBPF and SystemTap benchmarked only through Kprobes. VampirTrace is not in Table I, though it is benchmarked.

### VI. Benchmarking

- **A. Objective:** "We focus on the cost of individual tracepoints, rather than analyzing the impact on more general workloads" (p. 10).
- **B.1 Approach** (p. 10):
  - All tracers in **overwrite mode** so every tracepoint really runs even when buffers are full.
  - **Producer-only** mode when possible: no consumer process, no disk or network writes, to remove noise.
  - Tight loop in a kernel module, 4-byte payload, triggered by one ioctl.
  - Interrupts disabled around each call; NMI count checked and samples with an NMI are thrown away.
  - Four PMU counters per run (hardware limit), so two runs per tracer.
  - 5000 iterations in steady state; 5000 per core for scalability (Algorithm 1, p. 10).
- **System calls** (p. 10-11): benchmarked with an **empty ioctl()** on a procfs entry from a custom module, so the cost is mostly tracing plus the user/kernel switch. Results are coarser because the syscall itself is included.
- **B.2 Test setup** (p. 11): Intel i7-3770 at 3.40 GHz, 16 GB RAM, Linux 4.5.0 (4.7.0 for eBPF tracing). LTTng 2.9-rc1, SystemTap 3.0/0.163, Extrae 3.3.0, VampirTrace 5.14.4.
- **B.3 Configuration** (p. 11): hyperthreading, C-states, dynamic frequency and Turbo Boost disabled. Ftrace switched to the **global clock** to match LTTng (default is local). Same buffer size: LTTng 2 sub-buffers x 8 KB per CPU, ftrace 16 KB per CPU. LTTng in **flight recorder** mode (never flushed to disk).
- **B.4 Steady state** (p. 11-12): results recorded only after the ring buffer has been filled at least once, so caches, TLB and memory are warm. Perf "varies greatly between the transient state and the steady state" because it does initialization on the tracepoint path (p. 12).
- **B.5 Metrics** (Table II, p. 12): latency, L1 misses, cache misses, CPU cycles, instructions, TLB misses, bus cycles, branch misses, branch instructions, collected via perf_events.

### VII. Results

#### A. Kernel tracing (p. 12-16)

- **Table III** (p. 12): average / STD / 90th percentile in ns. None 17/0/17; LTTng 92/5/89; Ftrace 116/7/114; Perf 121/1/118; LTTng-Kprobe 123/5/121; eBPF-tracing 128/5/124; SystemTap 130/5/125; eBPF 140/10/126.
- L1 and cache misses do not explain latency much: tracepoints with 0 L1 misses spread across the whole latency range (Fig. 3a-b, p. 13-14).
- Latency is almost perfectly linear in CPU cycles, but only because frequency is fixed and calls are uninterruptible (p. 13).
- **Code paths from instruction counts** (Fig. 3d, p. 13): LTTng shows three groups, 870, 927 and 1638 instructions. Fast path (fits in sub-buffer), middle path (crosses a page inside a sub-buffer, because LTTng stitches physical pages), slow path (crosses a sub-buffer boundary, writes header). Middle path every PAGE_SIZE/EVENT_SIZE events, slow path every SUB-BUFFER_SIZE/EVENT_SIZE events (p. 13). Ftrace shows two paths, 1052 and 1341 instructions (p. 13-14). Ftrace samples with the same 1052 instructions still range from 110 to 225 ns (p. 13).
- **Buffer sizing trade-off** (p. 13): larger sub-buffers mean the slow path is rarer and average latency is lower, but sub-buffers are only flushed when full, so larger sub-buffers raise the risk of lost events at high event rates. Smaller sub-buffers reduce loss.
- No TLB misses in steady state (Fig. 4b, p. 14). Every middle/slow-path sample has exactly one branch miss, and every sample with a branch miss is a middle/slow path (Fig. 4c, p. 14).
- **Kprobes vs TRACE_EVENT:** switching LTTng's callback to Kprobes adds "around 30 ns" (92 to 123 ns), with more L1 misses and instructions (p. 14).
- **Scalability** (Fig. 5, p. 15): "Ftrace, eBPF and SystemTap show poor scalability, while LTTng and Perf scale with almost no added overhead" (p. 14). Ftrace's cause is a spin lock in `trace_clock_global()` (p. 15-16). The authors admit their loop is an extreme case where some CPU always holds the lock (p. 16). With the local clock ftrace scales fine; a global atomic counter clock scales poorly because of the bus LOCK (Fig. 6, p. 16). eBPF and SystemTap results "suggest that they use internal locks" even with per-CPU arrays (p. 16). This is a guess, not verified.

#### B. Userspace tracing (p. 16-17)

- **Table IV** (p. 16): None 17; LW-UST 66; VampirTrace 84 (STD 87); Extrae 120; LTTng-UST 158; printf 250; LTTng-tracef 446; SystemTap 1039.
- `tracef()` cost is about LTTng-UST + printf, as expected (p. 16).
- LTTng UST 2.9 is faster than older versions, which were 72% slower; `_LGPL_SOURCE` saves another 5 ns (p. 16-17).
- The main UST cost is `getcpu()` on every event plus disabled scheduling around it. Restartable sequences (rseq) brought it to "a little over 100ns" in preliminary tests (p. 17). CPU-number reading and shared-memory handling are the two main reasons UST is slower than kernel LTTng (p. 17).
- Extrae: synchronous buffer flush when full (no loss, but changes the app's behaviour), PAPI counters per event, false sharing, many function-call layers, not reentrant (p. 17).
- VampirTrace: cache-aligned, macros, flush to disk every 85 events in this test, which explains its high STD; its 90th percentile (72 ns) is 17% below its mean and close to LW-ust (p. 17).
- **Scaling** (Fig. 8, p. 19): all user tracers scale except printf and SystemTap. printf latency "more than doubles" from 1 to 2 threads and again at 4, proving an internal lock (p. 17).

#### C. System calls (p. 17-19)

- **Table V** (p. 19), empty ioctl(): None 63 ns; Ftrace 300; LTTng 327; Strace 18,991 ns (STD 351).
- The text calls strace "almost 19 times slower" (p. 18). From the table, 18,991 / 63 is about 300 times. The "19" looks like the µs value (19 µs). See weaknesses.
- Strace output was sent to /dev/null and `-t` was used (p. 18). Cost comes from ptrace traps on entry and exit, blocking the traced process, waking the tracer, context switches, and no internal buffer (p. 18).
- Ftrace records syscall pointer arguments, not the strings they point to; LTTng resolves strings (e.g. file names) (p. 18). That is why LTTng is slower than ftrace for syscalls even though it is faster for normal tracepoints (p. 18).
- **Fig. 9** (p. 19): tracing `open()` with ftrace stays at about 700 ns whatever the file name length; with LTTng it rises from about 750 ns (1-byte name) to about 890 ns (48 bytes), linear in name length (read from the image).

#### D. Additional analysis (p. 19)

- **Fig. 10** (p. 19) splits one event into steps. LTTng: callback 4 + clock read 32 + serialization 29 + buffer write 28 = 93 ns. Ftrace: 4 + 32 + 56 + 25 = 117 ns.
- Clock read is 34% of LTTng's time and 27% of ftrace's (p. 19). Serialization is the main difference: 29 ns (31%) vs 56 ns (47%) (p. 19). LTTng's buffer write is slightly slower (sub-buffer checks).

#### E. Summary (p. 19-20)

- **Table VI** (p. 20): all tracers sorted by mean latency with L1 misses, cache misses, instructions and cycles. Order: VampirTrace (user) 84, LTTng 92, Ftrace 116, Extrae 117, Perf 121, LTTng-Kprobe 123, eBPF-tracing 128, SystemTap 130, eBPF 140, LTTng-UST 158, Printf 245, LTTng-tracef 446, SystemTap (user) 1046, Strace 18,224.
- "The TRACEPOINT infrastructure is the most efficient callback mechanism" (p. 20).
- Advice (p. 20): LTTng and ftrace both add little overhead; ftrace is more configurable and is in most distributions; LTTng is more feature-rich, e.g. CTF output works with analysis tools. Perf is best for quick statistics but its output "hides the details". eBPF costs slightly more than SystemTap (in-kernel VM) but is more user-friendly via BCC. VampirTrace beats Extrae for HPC.

### VIII. Conclusion

- The benchmarks quantify overhead and expose tracer internals; the analysis helps users configure tracers and helps developers find optimizations (p. 20).
- "designing a tracer is a trade-off between usability, features and overhead" (p. 20).
- No explicit future-work section, apart from the rseq improvement for UST (p. 17) and the ftrace global-clock lock as an optimization target (p. 16).

## Tables and figures explained

- **Fig. 1** (p. 5) and **Fig. 2** (p. 7): diagrams, not results. Fig. 1 shows the Kprobe int3 path; Fig. 2 shows LTTng's per-CPU buffer split into sub-buffers with a header and a reserved-but-unwritten slot (how nested writes stay safe). Viewed as images.
- **Table III** (p. 12): kernel per-event cost. Subtract the 17 ns "None" baseline to get the real tracing cost: LTTng about 75 ns, ftrace about 99 ns, eBPF about 123 ns. So LTTng is about 25% cheaper than ftrace per event and about 40% cheaper than the eBPF tracer-like program. In absolute terms all are around 0.1 µs; differences matter only at very high event rates. STD is small (1-10 ns), so the ordering is stable in this setup.
- **Fig. 3 / Fig. 4** (p. 14-15): scatter plots, one dot per tracepoint call, latency (y) vs counter (x). Viewed as images. What they show: LTTng (dark blue) forms a tight cluster near 90-100 ns, with a few slow-path points near 250 ns. Ftrace (yellow) clusters near 115 ns with slow-path points near 210-230 ns. Latency follows cycles and bus cycles in a straight line; TLB misses are all 0; branch misses are 0 on the fast path and 1 on slow paths. Meaning: the cost is set by the code path taken (instruction count), not by cache misses.
- **Fig. 5** (p. 15, log scale, viewed): average kernel latency vs number of cores (1 to 64). From the image: LTTng stays around 120-145 ns, perf around 150-190 ns, LTTng-kprobe around 160-200 ns. Ftrace (global clock) climbs to about 28,000 ns at 64 cores, eBPF to about 8,000 ns, SystemTap to about 90,000 ns. Meaning: under heavy parallel tracing, a tracer with a shared lock can be 100x to 600x slower per event; LTTng is not. Note the 1-core values in the figure (LTTng about 120 ns) are higher than Table III (92 ns); the paper does not explain this.
- **Fig. 6** (p. 16, viewed): ftrace with global clock grows to about 28,000 ns at 64 cores; with a global counter to about 3,800 ns; with the local clock stays near 110-200 ns. Meaning: ftrace's poor scaling is a clock-choice problem, not a buffer problem. Its default (local) clock is fine.
- **Table IV** (p. 16): user-space per-event cost. LTTng-UST 158 ns is about 1.7x the kernel LTTng cost; printf is 250 ns and does not scale; SystemTap in user space (Uprobes) is about 1 µs.
- **Fig. 7** (p. 18, viewed): user-space scatter plots. LTTng-UST (blue) near 150-200 ns; tracef (green) near 450-480 ns; SystemTap (black) near 1,030-1,070 ns; Extrae and VampirTrace cluster low; a few outliers with 60-100 L1 misses sit at 800-1,300 ns. Meaning: as in the kernel, code path (instructions) predicts latency.
- **Fig. 8** (p. 19, log scale, viewed): user-space latency vs threads. LTTng-UST about 280 ns at 1 core rising to about 400 ns at 32-64; tracef flat around 620-720 ns; printf from about 270 ns to about 65,000 ns at 64; SystemTap from about 1,400 to about 95,000 ns. Again the figure's 1-core LTTng-UST value (about 280) does not match Table IV (158).
- **Table V** (p. 19): syscall tracing. Subtracting the 63 ns baseline: ftrace adds about 237 ns, LTTng about 264 ns, strace about 18,900 ns per syscall. So strace is about 70x more expensive per syscall than LTTng. This is the clearest number for "do not use strace in production".
- **Fig. 9** (p. 19, viewed): open() tracing cost vs file-name length. LTTng pays about 3 ns per extra byte copied (about 750 to 890 ns over 47 bytes, my reading of the image). Ftrace stays flat because it stores only the pointer. Meaning: LTTng's richer syscall payloads (strings) cost a little more but make the trace useful after the fact.
- **Fig. 10** (p. 19, viewed): stacked bar of where the time goes. Clock read (32 ns) is a fixed cost every tracer pays; serialization is where LTTng wins.
- **Table VI** (p. 20): summary of all of the above. Instruction counts help explain ranking (LTTng 870 vs ftrace 1053 vs eBPF 1157). Note small mismatches with earlier tables (see weaknesses).

## Key findings to cite (with page numbers)

- LTTng kernel tracepoint: 92 ns average (STD 5, p90 89) vs 17 ns with tracing disabled (p. 12).
- Ftrace 116 ns, perf 121 ns, LTTng via Kprobes 123 ns, eBPF tracepoint hook 128 ns, SystemTap 130 ns, eBPF via Kprobes 140 ns (p. 12).
- Using Kprobes instead of static TRACE_EVENT tracepoints adds about 30 ns per event (p. 14).
- LTTng and perf scale to 64 cores "with almost no added overhead"; ftrace (global clock), eBPF and SystemTap do not (p. 14, Fig. 5 p. 15).
- Ftrace's poor scaling comes from a spin lock in its global clock; the local clock scales (p. 15-16, Fig. 6).
- LTTng-UST user-space event: 158 ns; printf 250 ns; LTTng tracef() 446 ns (p. 16).
- Empty syscall: 63 ns untraced, 300 ns ftrace, 327 ns LTTng, 18,991 ns strace (p. 19).
- LTTng records syscall string arguments; ftrace records only pointers (p. 18).
- Per-event breakdown, LTTng: callback 4, clock 32, serialization 29, buffer write 28 ns (p. 19).
- Larger sub-buffers lower average latency but raise the risk of lost events (p. 13).

## Quotable sentences

> "Fundamentally, tracing is a sophisticated form of logging" (p. 2)

> "The Linux kernel contains over 1000 tracepoints and the volume of events that can be generated at runtime reinforces the need for low-impact tracers." (p. 2)

> "We refer to them as aggregators, since their work is often to collect and aggregate metrics in real time or in a live fashion, on the critical path of the applications, contrary to the post-mortem nature of trace analysis." (p. 3)

> "We focus on the cost of individual tracepoints, rather than analyzing the impact on more general workloads." (p. 10)

> "Ftrace, eBPF and SystemTap show poor scalability, while LTTng and Perf scale with almost no added overhead." (p. 14)

> "The TRACEPOINT infrastructure is the most efficient callback mechanism, compared to Kprobes and other mechanisms." (p. 20)

> "In conclusion, designing a tracer is a trade-off between usability, features and overhead." (p. 20)

## Methodology weaknesses and things glossed over

- **Per-event cost only, no application slowdown.** They say so themselves (p. 10). No end-to-end overhead (throughput, latency of a real service) is measured. So the paper cannot by itself answer "is full kernel tracing too heavy?" for a microservice workload. We need our own numbers.
- **Best-case conditions.** Producer-only (no consumer daemon), flight-recorder mode (no disk writes), warm caches, interrupts disabled, turbo and frequency scaling off (p. 10-11). Real tracing has a consumer writing to disk, cold paths, interrupts, and possible event loss. The numbers are a lower bound on real cost.
- **One small payload (4 bytes).** Real kernel events (sched_switch, syscalls with strings, network events) are larger; Fig. 9 shows cost rises with payload size for LTTng (p. 19).
- **Scalability hardware not described.** The stated machine is an i7-3770 (a 4-core CPU, hyperthreading disabled) (p. 11), but Fig. 5, 6 and 8 go up to 64 cores (p. 15-16, p. 19). The machine used for those tests is not given. I am not sure how they got 64 cores; this is not explained.
- **Figure and table values do not match.** At 1 core, Fig. 5 shows LTTng near 120 ns vs 92 ns in Table III; Fig. 8 shows LTTng-UST near 280 ns vs 158 ns in Table IV. Strace is 18,991 ns in Table V (p. 19) but 18,224 ns in Table VI (p. 20); printf 250 vs 245; Extrae 120 vs 117; user SystemTap 1039 vs 1046. No explanation of which run each comes from.
- **"Almost 19 times slower" for strace** (p. 18) does not match Table V: 18,991 / 63 is about 300 times. Likely a unit slip (19 µs).
- **Kernel version for eBPF is stated two ways:** 4.7.0 in setup (p. 11) vs "a 4.12 Linux kernel" for eBPF-tracing (p. 8). Comparing eBPF on a different kernel from the other tracers (4.5.0) adds a confound.
- **eBPF and SystemTap are simulated tracers** (write to an array, never read) (p. 8). This is not how they are used (aggregation in maps, perf buffer output). The comparison is fair as "tracer-like behaviour" but not for real eBPF tools like bpftrace. Their lock explanation for eBPF/SystemTap scaling is a guess ("results suggest") (p. 16).
- **Ftrace was moved off its default clock** to the global clock for fairness (p. 11). This makes ftrace look much worse in scaling (Fig. 5) than in its default setup (Fig. 6). Readers who cite Fig. 5 alone will be unfair to ftrace.
- **Perf scope claim.** The paper says perf's monitoring scope "is restricted to a single process" (p. 8). Perf can also record system-wide (`perf record -a`). This looks inaccurate or at least too strong.
- **Author bias risk.** Both authors are from the Polytechnique Montreal lab where LTTng is developed (the paper cites many Desnoyers & Dagenais LTTng papers). Results favour LTTng. The method is open, but no independent replication is given.
- **Old software.** Linux 4.5, LTTng 2.9-rc1 (a release candidate), eBPF of 2016-2017 (p. 11). eBPF has changed a lot since (ring buffer, BTF, fentry). Numbers may not hold today.
- **No event-loss measurement**, though they discuss the trade-off (p. 13). Discard-mode behaviour (the normal production mode) is not tested.
- **No repeats across reboots or machines** and no confidence intervals; only mean, STD and p90 from one steady-state run per tracer.

## Open questions the paper leaves

- What is the end-to-end slowdown of a real application with full kernel tracing (many event types, consumer writing to disk)? — Yes, partly: we already compare lttng_only vs other setups on Sock Shop (see our fair-overhead result); we can report per-run event counts and lost events.
- How many events are lost at high rates with default sub-buffer sizes in discard mode? — Yes: our LTTng runs record lost-event counts per channel; we can report them.
- How do modern eBPF tools (bpftrace, ring buffer, fentry) compare with LTTng today? — Not directly; we do not benchmark eBPF.
- Do the 64-core scaling results hold on modern many-core servers and VMs? — Not really; our VM is 12-16 vCPUs.
- Does richer payload (string arguments) pay off in diagnosis? The paper argues it does for investigation (p. 18) but does not test it. — Yes, indirectly: our blueprints use syscall arguments (file names, fds) to reach root causes.

## How we can use it

- **Related-work sentence (draft):** "Gebai and Dagenais (2018) compared Linux kernel tracers with per-event microbenchmarks and found LTTng had the lowest cost per kernel event (92 ns, against 116 ns for ftrace and 128-140 ns for eBPF-based tracing) and the best scaling across cores. We therefore collect kernel traces with LTTng."
- **Second sentence for threats/overhead:** "These per-event costs are measured in a best-case microbenchmark without a consumer or disk writes (Gebai & Dagenais, 2018); we therefore also report the end-to-end overhead of tracing on our own workload."
- **Method to borrow:**
  - Report a "None" baseline and subtract it, as Table III does.
  - Report mean, STD and p90, not only means.
  - Explain overhead by event rate x per-event cost. A rough illustration only (not a measurement): at about 0.1 µs per event, 2.3 million kernel events (the size of our Phase 0 gate run) would cost about 0.23 CPU-seconds of producer time spread over the run. Real cost is higher (consumer, disk, larger payloads), so we must measure it.
  - The tracer vs aggregator split (p. 3) gives a clean argument for why we record raw events: the agent and its tools compute metrics after the fact, which an aggregator cannot do once the run is over.
- **Compare with our results:** if we report per-run overhead, compare our slowdown with their per-event costs times our event rates to show whether the consumer/disk part dominates.
- **Weakness or reviewer comment of ours it helps fix:** "Why LTTng and not eBPF/bpftrace?" and "Is full kernel tracing too heavy for production?" It answers the first well (lowest per-event cost, scales, CTF output, string arguments for syscalls). It answers the second only partly. PLAN.md ids: to verify (I did not read PLAN.md).
- **Threat a reviewer could raise from it:** the paper itself shows the cost of LTTng UST (158 ns) and tracef() (446 ns) is higher than kernel tracing. If our cross-layer clock bridge (the otel-to-lttng.py UST relay) emits many UST events, its cost should be stated. Also, a reviewer could note that eBPF has improved since 2018, so this paper alone is a dated justification.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to the kernel-tracing part of the thesis: it is the reference for the cost of collecting LTTng kernel traces, which is our only input modality for the RCA agent.
- It also explains LTTng internals that matter when reading our traces: per-CPU buffers, sub-buffers, overwrite vs discard, and why lost events happen when sub-buffers are large and the event rate is high (p. 13). This is useful when a blueprint must decide whether missing events are a trace artefact or a real gap.
- It shows ftrace records only pointers for syscall arguments while LTTng resolves strings (p. 18). Our fd-exhaustion and file-related blueprints rely on resolved arguments, so this supports the LTTng choice on content, not only on cost.
- No link to the agentic or knowledge-encoding parts (no SOPs, runbooks or LLMs). The paper is from 2018 and is pure tracer engineering.

## To verify

- The page numbers inside the ACM published version (26:1-26:33) differ from this author version; any quote used in the paper should be checked against the published PDF.
- The machine used for the 64-core scaling tests (Fig. 5, 6, 8) is not stated in the paper.
- Whether the strace "19 times" text (p. 18) was corrected in the published version.
- Whether the eBPF kernel was 4.7.0 (p. 11) or 4.12 (p. 8) for each eBPF variant.
- Our PLAN.md reviewer ids that this paper addresses were not checked.

## Terms

- Tracepoint: a hook compiled into the code that calls a recording function (probe) when enabled and costs almost nothing when disabled.
- Probe: the small function that runs when an enabled tracepoint is hit and records the event.
- Ring buffer: a fixed-size memory area where events are written; when full, old events are overwritten or new ones are dropped.
- Sub-buffer: LTTng's unit inside the per-CPU ring buffer; a consumer can only read a sub-buffer once it is full.
- Overwrite (flight recorder) mode: tracing mode where the newest events replace the oldest ones and nothing is written to disk until asked.
- Discard mode: tracing mode where new events are dropped (and counted as lost) when the buffer is full.
- Aggregator: a tool (eBPF, SystemTap) that computes metrics live inside the probe instead of saving every event for later analysis.
- TRACE_EVENT: the Linux kernel macro that defines static tracepoints; the cheapest way to hook a tracer.
- Kprobe: a kernel mechanism that inserts a probe at almost any kernel instruction at run time, using a breakpoint trap or a jump.
- Trampoline (optimized Kprobe): a jump-based way to reach a probe that avoids the costly breakpoint trap.
- Ptrace: a kernel interface that lets one process stop and inspect another; strace and GDB use it, which makes them slow.
- Uprobe: the user-space version of a Kprobe, used by SystemTap to probe applications.
- Reentrancy: the property that a function still works correctly if it is interrupted and called again before it finishes (e.g. from an interrupt).
- NMI (non-maskable interrupt): a hardware interrupt that cannot be turned off, so tracers must handle being interrupted by it.
- Local atomic operation: an atomic update on CPU-private data that skips the expensive memory-bus lock.
- RCU (read-copy-update): a sync method that lets many readers proceed without waiting while rare writers publish new copies.
- PMU (performance monitoring unit) counters: CPU hardware counters for cycles, instructions, cache misses and similar.
- TLB miss: a lookup failure in the address-translation cache, which forces a slow page-table walk.
- Steady state: the phase after warm-up where caches, TLB and buffers are already filled, so measurements are stable.
- Restartable sequences (rseq): a kernel feature that lets user code read per-CPU data safely without a system call, used to speed up LTTng-UST.
- CTF (Common Trace Format): LTTng's binary trace format, readable by tools like Babeltrace and Trace Compass.
