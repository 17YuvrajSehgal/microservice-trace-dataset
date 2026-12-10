# Lockless Multi-Core High-Throughput Buffering Scheme for Kernel Tracing (LTTng ring buffer)

## Citation

- **APA:** Desnoyers, M., & Dagenais, M. R. (2012). Lockless multi-core high-throughput buffering scheme for kernel tracing. *{venue to verify}*, {vol(issue) to verify}, 65–81. https://doi.org/10.1145/2421648.2421659
- **In-text:** (Desnoyers & Dagenais, 2012)
- **PDF:** `research-docs/papers/claude-recommendations/2421648.2421659.pdf`
- **Version:** Published ACM version (printed page numbers 65–81). The PDF itself does not print the venue, volume, issue or year. The year 2012 comes from the PDF file metadata (created Dec 2012) and the newest reference in the paper (Desnoyers et al. 2012, p. 81). The DOI comes from the file name (ACM DOI prefix 10.1145). See "To verify".
- **Cite key:** desnoyers2012lockless

```bibtex
@article{desnoyers2012lockless,
  author  = {Desnoyers, Mathieu and Dagenais, Michel R.},
  title   = {Lockless Multi-Core High-Throughput Buffering Scheme for Kernel Tracing},
  journal = {},
  year    = {2012},
  volume  = {},
  number  = {},
  pages   = {65--81},
  doi     = {10.1145/2421648.2421659}
}
```

## Why it matters for our paper (2–4 lines)

This is the design paper for the per-CPU ring buffer that LTTng (our only kernel tracer) still builds on. We cite it in the method / data-collection section to explain why kernel tracing at our event rates is possible at all, and in threats to validity: tracing has a real overhead (3% to 35% in their tests, p. 14–15) and in "discard" mode events are dropped and counted when buffers fill (p. 5, p. 14). Both matter for how much a reviewer can trust our traces as a faithful picture of the faulty run.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method / system design, with a performance evaluation |
| Data source | Micro- and macro-benchmarks on their own machines (tbench, dbench, lmbench, Linux kernel build) |
| Scope (country, system, domain) | Linux kernel tracing (LTTng 0.140 on Linux 2.6.30), x86 and ARM |
| Period | Not stated; LTTng work started 2005 (p. 1); references accessed up to Oct 2009 (p. 16–17) |
| Sample size (N, unit) | 4 CPU architectures for probe cost; 1 main test machine (Intel Core2 Xeon E5405, 2.0 GHz, 8 cores, 16 GiB) (p. 13); one run per configuration as far as the paper says |
| Main method | Per-CPU circular buffers split into sub-buffers; space is reserved with a local compare-and-swap (no locks, no interrupt disabling); commits are counted per sub-buffer; a timer wakes the reader; reader swaps out a whole sub-buffer |
| Evaluation (metric, baseline) | Probe cost in cycles/ns; workload throughput or run time with tracing off vs on (flight recorder vs disk); baselines: mainline kernel, an interrupt-disabling version of LTTng, Kprobes, DTrace (DTrace number taken from elsewhere) |
| Main finding (one line, with number) | One probe costs about 119 ns on a 2 GHz Core2 (p. 13); overhead ranges from ~3% (kernel build, dbench in memory) to 28% (loopback tbench, ~9.8 M events/s) and 35% when writing the trace to the same busy disk (p. 14–15) |

## Section-by-section notes

### Abstract
- Problem: find rare latency and performance problems in live concurrent systems. The trace is large, and tracing must not disturb the workload or the problem may vanish (p. 1).
- LTTng is reentrant in all kernel contexts, including NMI (non-maskable interrupt) handlers (p. 1).
- Speed comes from three choices: per-CPU data, *local* atomic operations as the main sync primitive, and RCU to control tracing (p. 1).
- The probe never calls kernel services (they could be traced too and cause infinite recursion). A buffer being ready is signalled asynchronously instead (p. 1).

### 1. Introduction
- Goals of LTTng: wide instrumentation coverage and small observer effect. "Ideally, a problematic workload should be repeatable both under normal conditions and under tracing" (p. 1).
- Multi-core makes it harder: time sync across cores, and kernel/process interactions produce a lot of data (p. 1).
- They reject debugger-style approaches that stop processes or change memory (p. 1).

### 2. State of the art
- User requirements come from field work (Google, IBM Research, Autodesk, Wind River, Montavista, SuSE, Ericsson, Siemens, others) (p. 2). This is a list of users, not a measured study.
- Why not generic lock-free queues: tracing inserts atomically but removes in bulk, needs preallocated bounded memory, must work in NMI context, and must **discard events on buffer full rather than block** (p. 2).
- DTrace: disables interrupts, uses a sequence lock for the clock, aims at moderate event rates; so no NMI coverage and higher cost (p. 2).
- SystemTap: interrupt disabling plus a busy-spin lock; not built for high data volume (p. 2–3).
- Ftrace: used per-CPU spin locks and interrupt disabling, "now implements a lockless buffering scheme similar to that already used by LTTng" (p. 3).
- K42 (IBM research OS) is the closest prior work. Differences: K42 shares buffers between kernel and any user process (not OK on multi-user systems), ties reader threads to the CPU being traced (an idle CPU cannot help, and an offlined CPU's data cannot be read), and has a **race that can let the reader read uncommitted data** (p. 3). LTTng fixes it with free-running per-sub-buffer commit counters and a new buffer-full rule (Equation 1) (p. 3).
- The algorithms were model-checked with Spin (in Desnoyers' thesis, not in this paper) (p. 3).

### 3. Design of LTTng
- **3.1 Components (Fig. 1, p. 4).** Static instrumentation (Tracepoints, Markers) or dynamic (Kprobes) calls the LTTng probe. The probe reads the trace session state and writes to channels. Control tool `lttctl` and extraction daemon `lttd` talk to the kernel through DebugFS files (p. 4). This is the old LTTng 0.x tool chain; today it is `lttng` / `lttng-sessiond` / `lttng-consumerd`.
- **3.2 Channels (Fig. 2, p. 4–5).** A channel = one buffer per CPU (cache locality, no false sharing). Each buffer = several sub-buffers. Probes reserve "slots" in order. Because an interrupt can nest between reserve and commit, a later event can be committed before an earlier one; the reader only reads a sub-buffer once it is fully committed, so it never sees holes (p. 5).
  - Event = header (timestamp + event type ID) + variable payload. Max event size = sub-buffer size (p. 5).
  - **Two buffer-full modes** (p. 5):
    - *Flight recorder*: overwrite oldest data. For snapshots before a point of interest.
    - *Discard*: drop **and count** new events when full. "Those discarded events are counted to evaluate tracing accuracy. These counters are recorded in each sub-buffer header to allow identifying which trace region suffered from event loss" (p. 5). For full traces over a period. This is the mode our runs use (lttng default for normal sessions; to verify against our session config).
- **3.3 Probe data flow (Fig. 3, p. 5).** Probe reads event data (registers, stack, memory), the trace session, and the timestamp, then serialises the event into the circular buffer. Static instrumentation is faster and keeps a stable API; breakpoints are flexible but slower and need debug info (p. 5).
- **3.4 Control (p. 5–6).** Sessions are in a list protected by a mutex for writers and RCU for the probes (readers). One per-session flag starts/stops tracing with a single memory write (p. 6). Buffer layout can only be set at session creation (p. 6).
  - **Live streaming / low-rate channels:** data is readable only after a sub-buffer is full, so a quiet channel might never be readable until stop. Fix: a per-CPU timer that flushes non-empty sub-buffers periodically (p. 6). Meaning for us: during a run, quiet channels can lag; at session stop everything is flushed.

### 4. Atomic buffering scheme
- Preemption is disabled around the probe so the thread cannot migrate CPU mid-probe (p. 6). Footnote: user-space tracing (later LTTng-UST) can use the same algorithms with SMP-aware atomics instead (p. 6).
- **4.1 Data structures (Fig. 4, p. 6–7).** Per CPU: write count (bytes reserved), read count (bytes consumed), and per sub-buffer a commit count and commit seq. Three atomic instructions: local CAS on write count (reserve), local add on commit count, SMP CAS on commit seq and on read count (p. 7). Local atomics skip the bus lock and memory barriers, so they are cheap and NMI-safe (p. 7).
  - Sub-buffer size and count must be powers of 2: bit masks are faster than division, and counter overflow stays correct (p. 7). This is why `lttng enable-channel --subbuf-size` wants powers of 2.
  - The reader can run on another CPU, so an idle CPU can drain a busy CPU's buffer (p. 7). Only one reader thread at a time per buffer (p. 7).
- **4.2 Equations (Figs. 5–6, p. 7–8).** Four conditions on the counters, all in modulo 2^32 or 2^64 arithmetic: Buffer Full (Eq. 1), Sub-buffer Ready (Eq. 2), Fully Committed (Eq. 3), Sub-buffer Written (Eq. 4) (p. 8). The trick is to compare free-running counters with masks so overflow does not break the tests.
- **4.3.1 Producer (Alg. 1–4, p. 8–10).**
  - TryReserveSlot reads the write count and **the timestamp inside the CAS retry loop**, so physically consecutive events in a buffer always have increasing timestamps. This makes merging per-CPU streams a single-pass merge (p. 9).
  - **Event loss rules (Alg. 1, p. 9):** at the start of a new sub-buffer, if the next sub-buffer is not fully committed (nested writers would overflow), or if the buffer is full in discard mode, the "event lost count" is incremented and the event is dropped (p. 9). In flight-recorder mode the writer instead pushes the reader forward and overwrites (p. 9).
  - Wrap-around detection: on 64-bit, up to 16.8 million TiB written while nested over one CAS loop can be detected; on 32-bit, 4 GiB (p. 9). Typical buffer is 2 MiB (p. 9).
  - **Ordering guarantee (p. 9):** within one thread, events are never reversed even across CPU migration, because migration takes an order of magnitude longer than clock + reorder error. "However, causality between threads is not guaranteed" (p. 9).
  - CommitSlot (Alg. 3, p. 10) adds the slot size to the commit count and updates commit seq when the sub-buffer is full. Sub-buffer switch adds padding at the end of the old sub-buffer and writes a header in the new one (p. 10).
  - ForceSwitch (Alg. 4, p. 10) = the periodic flush; a user-set timer controls how often (p. 10).
- **4.3.2 Consumer (Alg. 5–7, p. 10–11).** `lttd` uses poll(), ioctl() and splice(). poll returns high priority (POLLPRI) when the buffer is full (p. 10–11). The reader owns one extra sub-buffer and swaps it atomically with the full one it wants to read, so the writer can never overwrite what is being read in flight-recorder mode (p. 11).
- **4.3.3 Asynchronous delivery (Alg. 8, p. 11).** The probe cannot call the scheduler, so a timer interrupt checks buffers and wakes readers (p. 11).
- **4.4 Memory barriers (p. 12).** Instead of a write barrier per event, the writer uses only a compiler barrier, and the reader sends an IPI to the writer CPU once per sub-buffer to force a real barrier. With 8-byte events and 1 MiB sub-buffers that is one IPI per 131,072 events; IPI ≈ 2500 cycles vs barrier ≈ 8 cycles, so barrier cost drops by a factor of 419 (p. 12). This number is a calculation, not a measurement of end-to-end gain.
- **4.5 Buffer allocation (p. 12–13).** Buffers are non-contiguous pages with a one-level software page table; data goes out with zero-copy splice() to disk or network (p. 12). Planned backends: contiguous boot-time memory, video memory to survive a crash (p. 13).

### 5. Experimental results
- **5.1 Method (p. 13).** Intel Core2 Xeon E5405 2.0 GHz, 16 GiB RAM, Linux 2.6.30, full preemption. High-rate channels: two 1 MiB sub-buffers per CPU; block I/O: eight 1 MiB sub-buffers (p. 13). No number of repeats, no variance, no confidence intervals are reported anywhere.
- **5.2 Probe cost (Table 1, p. 13).** Tight loop of 20,000 calls, interrupts off, cache warm, so this is a **lower bound** (p. 13). Disabling interrupts instead of the local CAS: 240 → 256 cycles, a 6.6% slowdown (p. 13).
- **5.3 tbench (Tables 2–3, p. 13–14).** Over a 100 Mb/s NIC: no measurable overhead, because the network link is the bottleneck and the system "was mostly idle" (p. 14). On loopback (8 client + 8 server threads): 28% throughput loss in flight-recorder mode, 92 GiB of trace in memory, 130.9 MiB/s (p. 14). Disk mode was not run because "a significant proportion of events" would be dropped (p. 14).
- **5.4 Scalability (Fig. 7, p. 14).** 1 to 8 cores: both lines are straight; the gap grows in proportion to cores, so cost per CPU is constant (p. 14).
- **5.5 dbench (Table 4, p. 14).** Flight recorder: 3% slower, 30.2 GiB in 720 s = 43.0 MiB/s (p. 14). Tracing to the **same disk** as the workload: 35% slower, 23 GiB written, **21.8 million events lost**. Lost bytes are only ~244 MiB (~1% of data, 12-byte average events); most of the size gap is because the workload itself changed under the extra disk I/O (p. 14).
- **5.6 lmbench (p. 15).** Full OS test: 5.41 GiB of trace in 6 min = 150 MiB/s (p. 15). Null syscall: 0.1752 → 0.6057 µs (about 3.5x), because entry and exit are both traced; each event costs 0.215 µs in practice vs 0.119 µs expected, due to saved registers and cache effects (p. 15). read(): 0.2138 → 0.8043 µs (p. 15). Page fault: 1.3512 → 1.6433 µs, 0.146 µs per tracepoint (p. 15). fork+exit: 177.8 → 211.5 µs, +33.7 µs, because those events used a slow format-string serializer (p. 15).
- **5.7 gcc kernel build (Table 5, p. 15).** 85 s → 87 s (3%) flight recorder, 90 s (6%) to disk; 1.1 GiB and 1.3 GiB of trace (p. 15). CPU-bound user work suffers less than I/O-bound work (p. 15).
- **5.8 Comparison (Table 6, p. 16).** Lockless vs an interrupt-disabling variant: 7–8% faster on Core2 and ARM, 14% on Pentium 4, 34% on Athlon64 (p. 16). Empty Kprobe = 4200 cycles (1.413 µs) on 3 GHz P4 vs 0.182 µs for an LTTng probe, 7.8:1 (p. 16). DTrace: 1.18 µs per event vs 0.182 µs, 6.42:1; they then **extrapolate** that the 28% tbench overhead would become 180% under DTrace (p. 16).

### 6. Conclusion
- Wide coverage incl. NMI, traps, scheduler; per-event overhead 6.42x lower than DTrace; local atomics on per-CPU data are cheaper than disabling interrupts on many CPUs (p. 16).
- Ported to the Xen hypervisor and to a user-space library (the start of LTTng-UST), to merge hypervisor, guest kernel and application traces (p. 16).

### 7. Acknowledgments / 8. References
- Funding: NSERC, Google, IBM Research, Autodesk, Ericsson (p. 16). Nothing else to note.

## Tables and figures explained

All figures (1–7) were viewed as page images. Tables 1–6 were read from the extracted text and Tables 3–4 also checked on the page image (p. 14).

- **Fig. 1 (p. 4), Fig. 2 (p. 4), Fig. 3 (p. 5), Fig. 4 (p. 6):** architecture diagrams. Fig. 2 is the useful one: per-CPU buffers, each with sub-buffers holding a header then events; it shows a reserved-but-uncommitted slot followed by a committed one on CPU n. Fig. 4 shows which counters the producer, consumer and timer read or write.
- **Figs. 5–6 (p. 8):** bit-field diagrams of how the write/read/commit counters are split (bytes in sub-buffer, sub-buffer index, buffer count). Only needed to understand the equations.
- **Table 1 (p. 13), probe cost:** P4 3.0 GHz 545 cycles = 182 ns; Athlon64 2.0 GHz 628 = 314 ns; Core2 Xeon 2.0 GHz 238 = 119 ns; ARMv7 OMAP3 0.5 GHz 507 = 1014 ns. Meaning: on a modern x86 core each kernel event costs on the order of 100+ ns at best. At 1 M events/s per core that is already ~10%+ of a core. Warm-cache loop, so real cost is higher (lmbench shows 0.146–0.215 µs per event, p. 15).
- **Table 2 (p. 13), tbench over 100 Mb/s NIC:** 12.45 / 12.56 / 12.49 / 12.44 MiB/s, overhead 0 everywhere, ~104–107 K events/s. Meaning: at ~100 K events/s the tracer is invisible, but only because the NIC is the bottleneck and CPUs idle. Not evidence of zero cost.
- **Table 3 (p. 14), tbench loopback:** 2036.4 → 1474.0 MiB/s in flight recorder (28% loss) at 9,768 K events/s. Worst case. Meaning: at ~10 M events/s on 8 cores (~1.2 M per core) the tracer eats over a quarter of throughput, and disk mode was not even possible.
- **Fig. 7 (p. 14), scalability:** at 8 cores about 2030 vs ~1480 MB/s, at 1 core about 260 vs ~190 MB/s (read off the plot). Both straight lines; relative overhead stays ~27% at every core count. Meaning: no contention between CPUs, the cost is per-CPU.
- **Table 4 (p. 14), dbench:** 1334.2 → 1297.0 MiB/s flight recorder (3%), → 872.0 MiB/s to disk (35%), 2,840 vs 2,562 K events/s. Meaning: the big hit is not the probe, it is the trace output competing with the workload for the same disk. And the loss of 21.8 M events is reported only in the text, not in the table.
- **Table 5 (p. 15), kernel build:** 85 s → 87 s (3%) / 90 s (6%), ~820 K events/s. Meaning: CPU-bound user work with many short processes barely notices.
- **Table 6 (p. 16), lockless vs IRQ-off:** P4 212 vs 182 ns (14%), Athlon 381 vs 314 (34%), Core2 128 vs 119 (7%), ARM 1108 vs 1014 (8%). Meaning: lockless is not much faster on Intel; the main gain is NMI safety, with speed a bonus.
- "Instrumented" (compiled-in, tracing off) rows are 1–2% *faster* than mainline in Tables 3–5 (p. 14–15). Authors say cache layout. With one run each this is within noise; it shows the measurement noise floor is at least ~2%.

## Key findings to cite (with page numbers)

- Per-event probe cost 119 ns on a 2.0 GHz Core2 Xeon, 182 ns on a 3.0 GHz P4 (warm-cache lower bound) (p. 13).
- In practice ~0.146–0.215 µs per kernel event on real code paths (p. 15).
- Overhead depends strongly on workload: 3% kernel build, 3% dbench in memory, 28% loopback network at ~9.8 M events/s, 35% when the trace goes to the same disk as an I/O-heavy workload (p. 14–15).
- Discard mode drops and counts events when buffers are full; the count is stored in each sub-buffer header so the lossy trace region can be found (p. 5).
- Tracing dbench to its own disk lost 21.8 million events (~1% of data) and changed the workload's behaviour (p. 14).
- Overhead per CPU is constant from 1 to 8 cores (p. 14).
- Within one thread, event order is never reversed across CPU migration; across threads it is not guaranteed (p. 9).
- Timestamps of consecutive events in one per-CPU buffer always increase, enabling a single-pass merge (p. 9).
- Quiet channels are only readable after a sub-buffer fills or a periodic flush timer fires (p. 6, p. 10).

## Quotable sentences

> "Ideally, a problematic workload should be repeatable both under normal conditions and under tracing, without suffering from the observer effect caused by the tracer." (p. 1)

> "Those discarded events are counted to evaluate tracing accuracy. These counters are recorded in each sub-buffer header to allow identifying which trace region suffered from event loss." (p. 5)

> "However, causality between threads is not guaranteed, as their execution would need to be modified to provide the level of granularity required to keep track of synchronization performed through shared memory." (p. 9)

> "This nicely shows how the tracer, in discard mode, can affect disk throughput in I/O-heavy workloads." (p. 14)

## Methodology weaknesses and things glossed over

- **No repeats, no variance.** Every table has one number per configuration (p. 13–15). Differences of 1–3% (including the "faster when instrumented" rows) cannot be told apart from noise.
- **Old system.** LTTng 0.140, Linux 2.6.30, 2009-era hardware (p. 13). Our stack is LTTng 2.15, lttng-modules on kernel 6.x/7.0, cloud VMs. The algorithm survived into LTTng 2.x's ring buffer library, but absolute numbers do not transfer. I'm not sure how much the current implementation differs in detail.
- **DTrace comparison is not a same-test comparison.** The 1.18 µs DTrace figure is from a separate benchmark, and the "180% slowdown" for DTrace is a linear extrapolation, not a measurement (p. 16).
- **Small inconsistencies.** Core2 probe = 238 cycles in Table 1 but 240 in the text (p. 13). Expected IRQ-off penalty 14.3% vs measured 6.6% (p. 13). tbench event size stated as 16 bytes for "approximately 8 million events/s" (p. 16), but Table 3 says 9,768 K events/s (130.9 MiB/s / 9.77 M ≈ 14 bytes). Event size given as 8 bytes (p. 12), 12 bytes (p. 14) and 16 bytes (p. 16) in different places.
- **Event loss is barely measured.** Loss is reported for one case only (dbench to disk, p. 14). No study of loss vs buffer size, sub-buffer count or event rate, though they say users must "tweak the tracer configuration" (p. 14).
- **Overhead measured as throughput, not latency.** No tail latency numbers. For RCA of latency problems, the tracer's effect on p99 latency is what matters, and it is not shown.
- **Proof of correctness is elsewhere.** Spin model checking is cited from the thesis, not shown here (p. 3). Several helper routines (PushReader, SwitchOldSubbuf, etc.) are "not expanded in this paper for brevity" (p. 8).
- **Observer effect on the workload itself** is admitted only for dbench (p. 14). No general method is given to check that a traced run still shows the same behaviour as an untraced one.

## Open questions the paper leaves

- How does event loss grow with event rate and buffer size? — Partly yes: we can count discarded events (CTF packet `events_discarded`) across our 1079 runs and relate them to fault type and event rate.
- Does tracing change the problem being diagnosed (e.g. I/O faults, CPU-cap faults)? — Yes, partly: we could compare KPIs of traced vs untraced runs of the same fault, or point to our earlier lttng_only overhead result.
- Overhead on modern kernels, containers and VMs? — Only on our setup; we have overhead data from the LMAT work (lttng_only vs baseline).
- How to get cross-thread causality without extra instrumentation? — Not answered by us; our tools infer it from sched_wakeup/sched_switch, which is a heuristic.

## How we can use it

- **Related-work sentence (draft):** "We record kernel events with LTTng, whose per-CPU lockless ring buffer reserves space with local atomic operations and never blocks the traced code; when buffers fill, it drops and counts events instead (Desnoyers & Dagenais, 2012)."
- **Threats sentence (draft):** "Kernel tracing is not free. On the original design, overhead ranged from 3% on CPU-bound work to 28–35% on network- and disk-heavy work, and writing traces to the workload's disk caused event loss (Desnoyers & Dagenais, 2012). We therefore report discarded-event counts per run and [measured overhead on our VM]."
- **Method to borrow:**
  - Report per-run discarded-event counts (from CTF packet headers / babeltrace2 "discarded events" messages) as a data-quality field in `runs.csv`, and flag runs whose fault window overlaps a lossy packet.
  - Report overhead the way they do: same workload, tracing off vs on, broken down by workload type (CPU-bound vs I/O-bound faults).
- **Compare with our results:** our gate run produced ~2.3 M kernel events per run (project notes). Over a multi-minute run that is a far lower rate than their 9.8 M events/s worst case, closer to the kernel-build (~0.8 M/s, 3%) regime. Exact rate per run should be computed before claiming this.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids known to me. It answers the likely reviewer question "does the tracer perturb the fault / lose events?".

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Direct link to our data pipeline.** Every kernel trace in our dataset comes from this buffer design. Its properties shape what the agent's tools can and cannot trust:
  - **Event loss is local and recorded.** A lost-event gap is tied to a specific sub-buffer (p. 5). Our analysis tools should check discarded counts inside the fault window before calling a verdict, otherwise a "missing" event (e.g. no sched_switch for a while) could be read as a symptom.
  - **I/O faults are the risky case.** The 35% slowdown and 21.8 M lost events came from writing the trace to the same disk as an I/O-heavy workload (p. 14). Our VM wrote LTTng output to the boot disk; disk-fault families (e.g. anomaly_disk, io-type faults) compete with the tracer for the same device. This is a concrete threat a reviewer can raise; we should check discarded events and overhead for those families specifically.
  - **Ordering.** Per-thread order is safe; cross-thread order on different CPUs is not guaranteed (p. 9). Tools that build wakeup chains or lock-holder chains across CPUs (deadlock, lock_contention, futex blueprints) depend on cross-CPU timestamp order; very close events (sub-microsecond) on different CPUs should not be ordered with confidence.
  - **Per-CPU overhead is constant (p. 14),** so scaling to more cores does not by itself add tracer cost; but event rate per core does (Table 3 vs Table 5).
  - **Flush timer (p. 6, p. 10)** matters only if we ever stream live to an agent; for our offline runs everything is flushed at session stop.
- It encodes no expert knowledge, no RCA, no LLM. It is infrastructure, cited for the trace modality and threats to validity.

## To verify

- Venue, volume and issue: not printed in the PDF. Likely ACM SIGOPS Operating Systems Review, vol. 46, no. 3 (2012), based on the DOI prefix 10.1145/2421648; check on the ACM DL before citing.
- Year 2012: from PDF metadata and the newest reference, not printed on the paper.
- DOI 10.1145/2421648.2421659: taken from the PDF file name; confirm on the ACM DL.
- Whether our LTTng sessions use discard mode (default) and what sub-buffer size/count we configured: check `collect_trace.sh` / `kernel_profile.sh`.
- Whether we already record discarded-event counts per run anywhere (audit_alignment.py or check_profile.py).

## Terms

- Ring buffer (circular buffer): a fixed-size memory area where writing wraps back to the start when it reaches the end.
- Per-CPU buffer: a separate buffer for each CPU core, so cores never fight over the same memory.
- Sub-buffer: one fixed-size piece of a per-CPU buffer; the reader takes whole sub-buffers at a time (in CTF these become "packets").
- Slot: the space reserved inside a sub-buffer for one event (header plus payload).
- Reserve / commit: first claim space for an event, then mark it written; only fully committed sub-buffers can be read.
- Lockless: shared data is updated with atomic instructions instead of locks, so a writer never waits for another.
- Local atomic operation: an atomic instruction that is only safe against code on the same CPU, which makes it cheaper than a cross-CPU atomic.
- Compare-and-swap (CAS): an instruction that writes a new value only if memory still holds the expected old value.
- NMI (non-maskable interrupt): a hardware interrupt that cannot be blocked, so a tracer that runs inside it cannot use locks.
- Reentrant: code that still works correctly if it is interrupted and called again before the first call finishes.
- Flight recorder mode: when the buffer is full, overwrite the oldest events; keeps only the most recent history.
- Discard mode: when the buffer is full, drop new events and count how many were lost; used to record a whole run.
- Discarded (lost) events: events the tracer dropped because the buffer was full; LTTng records their count per sub-buffer.
- Observer effect (probe effect): the change in a program's behaviour caused by measuring it.
- RCU (Read-Copy Update): a kernel sync method where readers never block and writers replace data with an updated copy.
- Memory barrier: an instruction that forces memory writes or reads to become visible in program order across CPUs.
- IPI (inter-processor interrupt): an interrupt one CPU sends to another CPU to make it do something.
- splice(): a Linux system call that moves data between file descriptors without copying it through user space.
- Tracepoint: a static hook placed in kernel source code where a tracer can attach.
- Kprobe: a dynamic hook placed by inserting a breakpoint instruction at run time; slower than a tracepoint.
- tbench / dbench: benchmarks that imitate the network part and the disk part of a Samba file server.
- lmbench: a benchmark suite that times individual kernel operations such as system calls and page faults.
