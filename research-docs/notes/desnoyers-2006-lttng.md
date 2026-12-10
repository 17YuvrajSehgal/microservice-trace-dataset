# LTTng tracer (Desnoyers & Dagenais, 2006)

Page numbers below are the printed proceedings page numbers (209 to 223). PDF page = printed page minus 208. PDF pages 16 to 18 are a blank page, the proceedings cover and the committee list.

## Citation

- **APA:** Desnoyers, M., & Dagenais, M. R. (2006). The LTTng tracer: A low impact performance and behavior monitor for GNU/Linux. In *Proceedings of the Linux Symposium, Volume One* (pp. 209–223). Ottawa, Ontario, Canada, July 19–22, 2006.
- **In-text:** (Desnoyers & Dagenais, 2006)
- **PDF:** `research-docs/papers/claude-recommendations/2006_The-LTTng-Tracer-A-Low-Impact-Performance-and-Behavior-Monitor-for-GNU.pdf`
- **Version:** published (proceedings version, Ottawa Linux Symposium 2006). Not a preprint.
- **Cite key:** desnoyers2006lttng

```bibtex
@inproceedings{desnoyers2006lttng,
  author    = {Desnoyers, Mathieu and Dagenais, Michel R.},
  title     = {The {LTTng} tracer: A low impact performance and behavior monitor for {GNU/Linux}},
  booktitle = {Proceedings of the Linux Symposium, Volume One},
  address   = {Ottawa, Ontario, Canada},
  year      = {2006},
  pages     = {209--223},
  doi       = {}
}
```

## Why it matters for our paper (2–4 lines)

This is the original paper of the tracer that produces all our kernel traces. We cite it in the method / data collection section when we say "we collect kernel traces with LTTng". Its design ideas (per-CPU lockless ring buffers, lost-event counters, state dump at start, cycle-counter timestamps) still explain the shape of our data. Its overhead numbers (about 2% CPU on a busy single-CPU machine in 2006) are too old to carry our overhead claim; we must use our own measurements on LTTng 2.15.

## At a glance

| Item | Detail |
| --- | --- |
| Type | tool / system paper |
| Data source | Microbenchmarks and macrobenchmarks the authors ran themselves |
| Scope (country, system, domain) | Linux 2.6 kernel and user space tracing; x86 (Pentium 4) test box |
| Period | 2006 (LTTng 0.5.41) |
| Sample size (N, unit) | 20,000 probe hits per microbenchmark (p. 219); 4 workload levels (p. 221); one gcc compile; about 4,600 NMI timer events (Fig. 7, p. 222) |
| Main method | Lockless per-CPU buffer write (compare-and-exchange reserve, then commit), TSC timestamps, XML-generated probes, LTTV viewer |
| Evaluation (metric, baseline) | CPU cycles per probe; % CPU for probes and disk daemon; slowdown vs gprof; code size; timestamp jitter vs NMI watchdog timer. Only baseline is gprof (user space) and a spinlock cost estimate |
| Main finding (one line, with number) | One kernel probe costs 288.5 cycles (96.15 ns) on average (p. 219); total tracing CPU on a busy system is 1.54% to 2.28% (p. 220) |

## Section-by-section notes

### Abstract (p. 209)
- LTTng (Linux Trace Toolkit Next Generation) replaces the older LTT. Goals: low disturbance, architecture independence, reentrant, scalable, precise, extensible, modular.
- Supports tracepoints inside NMI (non-maskable interrupt) code, several traces at once, and a "flight recorder mode" (p. 209).
- Covers: architecture, atomic operations and RCU lists for reentrancy, scalability on multiprocessors, time precision, a template code generator for the trace format, and the LTTV viewer that "can simultaneously display multiple multi-GBytes traces" (p. 209).

### 1. Tracing goals (p. 209–210)
- Performance depends on many layers: I/O, drivers, interrupts, lock contention, scheduling, memory (p. 209). A low impact system-wide tracer may be "the only tool capable" of seeing all of these together (p. 209).
- printk/printf are too slow for interrupt paths and cannot run in NMI handlers (p. 210).
- Precise timestamps across many CPU architectures (MHz to GHz, multi-processor) are a core requirement (p. 210).
- Many drivers carry their own small ad hoc tracer; this shows the need for one flexible, extensible system (p. 210).

### 2. Existing solutions (p. 210)
- Two classes. **Post-processing**: record raw data, analyse offline, usually static instrumentation (LTT, K42, IrixView, Tornado). **Pre-processing**: compute summaries on the live machine, usually dynamic instrumentation (SystemTap, Kerninst, DTrace; PEM is static) (p. 210).
- Authors reject dynamic probes for their target (real-time, embedded) because a breakpoint interrupt is "too intrusive" (p. 210).
- Main argument for raw traces: "almost every aspect of a system can be studied" once you have the full event flow (p. 210). The two approaches can be combined (p. 210).
- This is the same argument we rely on: we keep raw kernel traces and let tools/agent analyse offline.

### 3. Previous works (p. 211)
- Old LTT: stable on 2.6 kernels, cross-platform, but only fixed-size types, monolithic tracer and viewer, and it used NTP-corrected time, "which is not monotonic" (p. 211).
- RelayFS: kernel-to-user data relay, merged in Linux 2.6.14 (p. 211).
- K42 (IBM research kernel): lockless tracing with atomic compare-and-exchange; LTTng borrows this (p. 211).
- PEM: shared XML event description format came from joint discussions (p. 211).
- Future goal: combined analysis of several computers in a cluster (p. 211).

### 4. The LTTng approach (p. 211–218)

**4.1 Control (p. 211–212, Fig. 1).** Three parts: `lttctl` command-line tool, `lttd` disk-writer daemon, kernel side. Control goes over a netlink socket. Kernel modules: `ltt-core`, `ltt-heartbeat` (periodic events to catch 32-bit cycle-counter overflow, so one monotonic time base), `ltt-facilities` (list of event types loaded), `ltt-statedump` (events that describe processes, files, etc. at trace start), and built-in `ltt-base` (p. 211–212).

**4.2 Data flow (p. 212, Fig. 2).** Events go through `ltt-base` into RelayFS circular buffers. Full sub-buffers go to `lttd`, which uses poll, takes exclusive access with a "get" ioctl, writes to disk, then "put" to release (p. 212). A separate pure user-space path, `libltt-usertrace-fast`, writes its own files (p. 212). Output only to disk for now; network "eventually" (p. 212).

**4.3 Instrumentation (p. 212–213, Fig. 3).** Events are described in XML. A generator (`genevent`) produces C tracing headers; the XML is also copied into the trace as metadata (p. 213). Types: fixed and host-size integers, floats, enums, strings, nested arrays, sequences, structures, unions; host or network byte order; packed or aligned (p. 213). An event type group is a "facility", a loadable kernel module or user library (p. 213).

**4.4 Event type registration (p. 214, Fig. 4).** `ltt-facilities` controls who can register what; user processes cannot register names that clash with kernel facilities (p. 214). Facility names, checksums and type sizes are dumped in a low-traffic channel at trace start; new facilities can register while tracing runs (p. 214). A 32-bit and a 64-bit build of the same facility differ (p. 214).

**4.5 Tracing (p. 214–218, Fig. 5, Fig. 6).**
- *4.5.1 Reentrancy (p. 214–216).* Goal: trace everywhere, NMI handlers included, without locks or disabling interrupts. The call site must already protect its own data (p. 215). Trace control is a RCU list in `ltt-base` (p. 215). Write algorithm (from K42): (1) compute size and alignment, (2) reserve space in the per-CPU buffer with a compare-and-exchange loop, retry on conflict, and read the timestamp *inside* the loop so timestamps increase with buffer offset, (3) copy data, (4) commit (p. 215–216). If the buffer is full in normal mode, the reserve fails and the "event lost counter" goes up; in flight recorder mode old unread data is overwritten, so it never fails (p. 215). Only reserved and committed byte counts per sub-buffer are kept; a sub-buffer is readable when they are equal (p. 216). If a process dies between reserve and commit (kernel OOPS), that sub-buffer is skipped, the "subbuffers lost counter" goes up (p. 216). Buffers must be big enough for the longest chain of nested events (softirq, IRQ, NMI) (p. 216). Sub-buffer delivery is signalled by a flag and checked by a timer, so it is safe in NMI context (p. 216). Unlike printk, which "calls the scheduler, disables interrupts, and takes spinlocks", LTTng can be called from scheduler code and NMI handlers (p. 216).
- *4.5.2 Scalability (p. 216–217).* Per-CPU buffers and per-CPU control data avoid cacheline false sharing; RCU readers take no lock (p. 216). Cycle costs on a 3 GHz Pentium 4: compare-and-exchange 29 cycles without LOCK prefix, 112 with; atomic increment 7 vs 93; spinlock with interrupts off 214 (p. 216). Per-CPU buffers allow the non-LOCK versions: 29 + 7 + 7 = 43 cycles vs 214, so "five times faster than an equivalent spinlock" (p. 217).
- *4.5.3 Time (im)precision (p. 217).* Kernel time uses a boot-time cycle-to-ns scale factor tuned for scheduling, with integer shift math, so it loses precision (p. 217). LTTng reads the CPU timestamp counter (TSC) directly and stores `cpu_khz`; LTTV converts cycles to ns later in double precision (p. 217). For 32-bit counters, `ltt-heartbeat` keeps a 64-bit value by detecting overflow (p. 217). The time base is neither `do_gettimeofday` (NTP corrected, "non monotonic") nor kernel monotonic time (integer imprecision) (p. 217).
- *4.5.4 User space tracing (p. 217–218).* Old LTT wrote events through a device, needing a kernel round trip and copies (p. 217). K42 shared kernel/user buffers but a process could corrupt other traces (p. 217–218). LTTng offers two paths: a slow path, one system call per event, no library needed, copied into kernel buffers after facility-ID check (p. 218); and a fast path, a per-thread companion process with an anonymous shared-memory circular buffer, writing to `/tmp/ltt-usertrace` (p. 218). The companion process means data survives program exit and disk-write time is charged to another process (p. 218). User traces must be moved "manually" into the kernel trace folder afterwards; time spans need not match (p. 218).

### 5. Graphical viewer: LTTV (p. 218–219)
- Trace format is documented and a reading library exists, so the tracer is independent of the viewer (p. 218).
- LTTV rebuilds the evolving kernel state over time, keeps statistics in a hierarchical container, has plugins (analysis, text, graphical, control) with dependency control, and a logical-expression event filter (p. 219). Written in C with GTK/glib, GPLv2 (p. 219).
- This "rebuild kernel state from events" idea is the same thing our blueprint tools do (per-thread state from sched_switch, etc.).

### 6. Results (p. 219–222)

**6.1 Test environment (p. 219).** One machine: 3 GHz uniprocessor Pentium 4, hyperthreading off, LTTng 0.5.41. CPU clock calibrated at 3,000.607 MHz. Results in cycles.

**6.2 Microbenchmarks (p. 219–220, Table 1).** 20,000 hits of a probe writing 4 bytes plus a 20-byte header. Each hit wrapped by two TSC reads that cost 97 to 105 cycles (average 100.0), which they subtract (p. 219). Kernel tests run inside a module with interrupts disabled; user-space tests are disturbed by interrupts and the scheduler (p. 219). Key result: "average 288.5 cycles (96.15ns) spent in a probe" (p. 219). Probes do not disable interrupts, but IRQ entry/exit probes add twice the probe time to low-priority interrupt latency: 577.0 cycles (192.29 ns) (p. 219–220). Scheduler delay is also twice the probe time, 577.0 cycles (p. 220). The use of `preempt_enable_no_resched()` can make the scheduler "miss a timer interrupt"; proposed fix only for real-time use (p. 220).

**6.3.1 Kernel tracing macrobenchmarks (p. 220–221, Table 2).** Four loads from browsing to find + gcc + ping flood. Probe CPU time is *computed* as 288.5 cycles x number of probe hits; lttd time is measured from the trace; load is wall time minus idle-process system-call time (p. 220). Total tracing CPU on a busy system (medium, high): 1.54% to 2.28% (p. 220). Ping flood is expensive because it hits the system-call entry path very often (p. 220).

**6.3.2 User space tracing (p. 220–221, Table 3).** gcc built with `-finstrument-functions` compiles a 6.9 KiB C file at -O2 (p. 220). gprof: 1.73x normal time. LTTng fast path to /dev/null: 3.22x normal, about 2x gprof; to SATA disk: 4.13x gprof (p. 220–221). LTTng writes 238 MiB in 1.553 s (153.25 MiB/s); on disk it is I/O bound at 74.44 MiB/s (p. 221).

**6.4 Instrumentation object size (p. 221, Table 4).** Each probe object is about 2.3 to 2.4 kB, varies at most 3.3% from the average; "2.37kB per event might be too much for embedded applications" (p. 221). Full L1 cache profiling "is planned" (p. 221), so cache impact is not measured.

**6.5 Time precision (p. 221–222, Table 5, Fig. 7).** The NMI watchdog timer is the reference clock; board crystal is ±30 PPM (p. 222). Interval std dev 52 ns, max deviation 5,075 ns from the average (p. 222). Worst case ±5.075 µs between PIT and the TSC-based trace clock, partly from cache misses, higher-priority NMIs, minor page faults and the PIT itself (p. 222). "A 52ns standard deviation each 4ms means a 13µs error each second, for a 13 PPM frequency precision" (p. 222).

### 7. Conclusion (p. 222–223)
- LTTng "uses about 2% of CPU time on a heavy workload" (p. 222). Entirely based on atomic operations, so it can trace every context including NMI handlers (p. 222).
- 13 PPM error vs 30 PPM crystal (p. 223).
- Future work: time synchronisation between cluster nodes for cluster-wide analysis in LTTV (p. 223).

### References (p. 223)
Eight references: DTrace, Dagenais et al. 2003 cluster tracing, SystemTap, Kerninst, K42, PEM, LTT, RelayFS.

## Tables and figures explained

- **Fig. 1 (p. 212), viewed as image.** Control path: `lttctl` -> `liblttctl` -> netlink -> `ltt-control` -> `ltt-core`, which drives statedump, heartbeat, facilities, base and RelayFS. Today's equivalent is `lttng` CLI -> `lttng-sessiond` -> kernel modules (my background knowledge, not from the paper).
- **Fig. 2 (p. 212), viewed as image.** Data path: `ltt-base` -> RelayFS -> `lttd` -> trace files; separate `libltt-usertrace-fast` -> trace files. Kernel and user traces are written by different writers and only joined later. Same split as our kernel trace vs UST relay.
- **Fig. 3 to 6 (p. 213–215).** Not rendered as images; I read their box labels from the text layer (XML -> genevent -> instrumentation; registration and tracing paths through `ltt-facilities` / `ltt-base`; instrumentation site with three inputs). They carry no result numbers.
- **Table 1 (p. 220), viewed as image.** Cycles per probe hit (min / avg / max): kernel disabled 0 / 0.000 / 338; kernel active 278 / 288.5 / 6,997; user fast library 225 / 297.0 / 88,913; user via syscall 1,013 / 1,042.2 / 329,062. Meaning: an enabled kernel event costs about 100 ns at 3 GHz. The syscall path costs about 3.6x the fast path. The huge max values in user space are interrupts and scheduling landing inside the measured window, so they are noise, not probe cost (authors say so, p. 219). The "disabled" max of 338 cycles is never explained.
- **Table 2 (p. 221), viewed as image.** Columns: load %, probe CPU %, lttd CPU %, MiB/s, events/s.
  - Small (mozilla): 1.15 / 0.053 / 0.27 / 0.19 / 5,476
  - Medium (find): 15.38 / 1.150 / 0.39 / 2.28 / 120,282
  - High (find+gcc): 63.79 / 1.720 / 0.56 / 3.24 / 179,255
  - Very high (+ping flood): 98.60 / 8.500 / 0.96 / 16.17 / 884,545
  - Meaning: the "1.54% to 2.28%" is just probes + lttd for medium (1.150 + 0.39) and high (1.720 + 0.56). The very-high row sums to 9.46%, which the conclusion's "about 2% ... on a heavy workload" leaves out. Overhead grows linearly with event rate (probe % = events/s x 288.5 / 3.0 GHz; check: 120,282 x 288.5 / 3.0006e9 = 1.16%). Each event is about 19 to 20 bytes on disk (16.17 MiB/s / 884,545 ev/s). So the honest rule is "cost per event x events per second", not a fixed percentage.
- **Table 3 (p. 221), viewed as image.** gcc run time: 0.446 s plain, 0.774 s gprof, 1.553 s LTTng to /dev/null, 3.197 s LTTng to disk. Ratios: LTTng null = 3.48x plain (authors say 3.22x, p. 221; 1.553/0.446 = 3.48, so their 3.22 does not match their own table; maybe a typo, to verify), gprof = 1.73x plain, LTTng/gprof = 2.0x (null) and 4.13x (disk). Meaning: full function-entry/exit tracing is very heavy; disk bandwidth is the real limit.
- **Table 4 (p. 221), viewed as image.** Object code per probe: 2,288 / 2,384 / 2,432 bytes. Code size barely depends on payload complexity.
- **Table 5 and Fig. 7 (p. 222), viewed as images.** About 4,600 NMI intervals, average 3,999,339 ns, min 3,994,844, max 4,004,468, std dev 52 ns. The plot shows a tight band near 3.9994 ms with about 20 spikes up to roughly ±5 µs. The spikes come in pairs (one long interval next to one short), which points to one late timestamp, not clock drift. There is also extra scatter in the first few events near event 0 (probably trace start, not explained by the authors). Meaning: ordinary jitter is tens of ns; rare outliers are a few µs.

## Key findings to cite (with page numbers)

- Average enabled kernel probe cost: 288.5 cycles = 96.15 ns on a 3 GHz Pentium 4 (p. 219).
- Disabled kernel probe: 0 cycles on average (p. 220, Table 1).
- IRQ latency and scheduler delay each grow by twice the probe time, 577.0 cycles (192.29 ns) (p. 219–220).
- Atomic ops without LOCK prefix: 43 cycles vs 214 for a spinlock with IRQs off, about 5x faster (p. 216–217).
- Tracing CPU (probes + lttd) on busy systems: 1.54% to 2.28% (p. 220); 9.46% under a ping flood at 884,545 events/s (p. 221, Table 2, our sum).
- Lost events are counted, not silently dropped: "event lost counter" and "subbuffers lost counter" (p. 215–216).
- Timestamps come from the CPU TSC, not NTP-corrected or kernel monotonic time (p. 217).
- Timestamp jitter vs NMI timer: 52 ns std dev, max 5,075 ns (p. 222).
- Full function-level user tracing of gcc: 2x gprof to /dev/null, 4.13x gprof to disk (p. 220–221).

## Quotable sentences

> "A low impact, high performance, tracing system may therefore be the only tool capable of collecting the information produced by instrumenting the whole system, while not changing significantly the studied system behavior and performance." (p. 209–210)

> "Indeed, almost every aspect of a system can be studied once is obtained a trace of the complete flow of the system behavior." (p. 210)

> "The key result in Table 1 is the average 288.5 cycles (96.15ns) spent in a probe." (p. 219)

> "LTTng is a low disturbance tracer that uses about 2% of CPU time on a heavy workload." (p. 222)

## Methodology weaknesses and things glossed over

- **One uniprocessor machine.** All results are on a single-CPU Pentium 4 with hyperthreading off (p. 219). The paper argues for SMP scalability (p. 216) but never measures on more than one CPU. Our VMs have many vCPUs.
- **Probe CPU in Table 2 is computed, not measured.** It is average probe cost x hit count (p. 220). Cache pollution, extra branches and indirect effects are not counted. So the real overhead is likely higher.
- **No end-to-end slowdown for kernel tracing.** There is no "workload runtime with vs without tracing" for kernel tracing. Only user-space gcc gets that (Table 3). A reviewer today would expect throughput / latency with and without tracing.
- **"About 2%" hides the 9.46% case.** The conclusion (p. 222) cites only medium/high loads; the ping-flood case (syscall-heavy, closest to a network microservice) costs about 4x more.
- **Kernel microbenchmark runs with interrupts disabled** (p. 219). That gives the best case.
- **No repeats or confidence intervals.** Each benchmark is reported once. No variance across runs.
- **Lost events not reported.** The design has lost-event counters, but no table says how many events were lost under the very-high load.
- **13 PPM claim is shaky.** Converting a 52 ns interval std dev into "13 µs error each second" (p. 222) assumes errors add up linearly; random jitter would grow more like a square root. Also the average interval (3,999,339 ns) differs from a 4,000,000 ns nominal by about 661 ns per tick (about 165 PPM). The paper does not discuss this offset. I'm not sure what the exact nominal PIT period was on that kernel, so this is a question, not a proven error.
- **Table 3 ratio mismatch.** Text says LTTng is "3.22 times slower than normal" (p. 221), but 1.553 / 0.446 = 3.48.
- **L1 cache impact not measured**, only "planned" (p. 221).

## Open questions the paper leaves

- What is the overhead on a modern multi-core machine with many probes on (syscalls + sched + net + block)? Yes, our own overhead runs on the GCP VM can answer this for LTTng 2.15.
- How many events are lost at high rates, and does loss bias analysis? Partly: we can report discarded-event counts per run from the CTF packet headers.
- Can tracing change the behaviour being studied (observer effect), e.g. scheduler delay of 2x probe time per switch? Our fault runs could compare KPIs with and without tracing, but we have not done this per fault family (to check in our notes).
- Cross-machine time sync (p. 223). Not our problem (one VM), but cross-layer clock alignment (kernel vs UST vs OTel spans) is, and we measured 0.001 ms drift.

## How we can use it

- **Related-work sentence (draft):** "We collect kernel traces with LTTng (Desnoyers & Dagenais, 2006), a tracer built on per-CPU lockless buffers that records events from every kernel context with low overhead and counts lost events instead of blocking the traced system."
- **Method to borrow:** Report overhead as cost-per-event times event rate, plus total tracer CPU (probes + consumer daemon), across several load levels, like Table 2. Report the event rate and MiB/s per workload. Use their split: probe cost vs consumer-daemon cost.
- **Compare with our results:** Our events/s and MiB/s per run can be set next to Table 2. A Sock Shop run under load is syscall and network heavy, so it is likely closer to the "very high" row than to the "about 2%" claim. We must not quote 2% for our setup.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "does tracing disturb the faults you diagnose?" This paper gives the mechanism (no locks, no IRQ disabling, lost events counted) but not modern numbers. We need our own lttng_only vs no-tracing overhead numbers (see the fair-overhead result in project memory). No PLAN.md ids checked; to verify.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link: this is the tool that creates our kernel-trace modality.
- What is still true in LTTng 2.15 (from my background knowledge, not from this paper; to verify against LTTng docs): per-CPU ring buffers with lockless reserve/commit; discard mode (count lost events) vs overwrite mode (flight recorder, now "snapshot" mode); a state dump at session start (`lttng_statedump_*` events), which our tools need to map PIDs to names; timestamps from a cycle-counter based trace clock; separate kernel and user-space (LTTng-UST, shared-memory buffers + consumer daemon) traces joined offline.
- What has changed (background knowledge, to verify): `lttctl`/`lttd` became `lttng`, `lttng-sessiond`, `lttng-consumerd`; RelayFS was replaced by LTTng's own ring buffer library; XML facilities/genevent were replaced by kernel TRACE_EVENT tracepoints and the CTF trace format; LTTV was replaced by Trace Compass and Babeltrace. The paper's numbers (Pentium 4, LTTng 0.5.41) are not valid for our setup.
- For our agent: the "rebuild kernel state over time from events" idea in LTTV (p. 219) is what our blueprint tools do. The lost-event counters (p. 215–216) mean a blueprint should check for discarded events before trusting a "missing activity" signal.
- Threat a reviewer could raise from this paper: scheduler and IRQ instrumentation adds delay on every context switch (p. 220). Faults like CPU throttling or lock contention are sensitive to this. We should show tracing overhead is small relative to the injected effect.

## To verify

- Official page range in the proceedings (paper text runs 209 to 223; page 224 is blank). No DOI printed.
- The 3.22x vs 3.48x mismatch in Section 6.3.2 (p. 221).
- Nominal PIT interval on the test kernel, to judge the 13 PPM claim.
- Modern LTTng 2.15 facts listed above (clock source, snapshot mode, CTF version) against official LTTng documentation.

## Terms

- LTTng: Linux Trace Toolkit next generation, a tracer that records kernel and user-space events with timestamps into trace files.
- Tracepoint / probe: a spot in code that writes an event to the trace when it runs.
- NMI (non-maskable interrupt): a hardware interrupt that cannot be turned off, so code running in it must never wait on a lock.
- Reentrancy: code is reentrant if it still works when it is interrupted and called again before the first call finishes.
- Compare-and-exchange (CAS): one atomic CPU instruction that changes a memory value only if it still has the expected old value.
- RCU (read-copy-update): a kernel technique that lets readers read shared data with no lock while writers make a new copy.
- Per-CPU buffer: a separate trace buffer for each CPU, so CPUs never fight over the same memory.
- Flight recorder mode: the tracer keeps overwriting the oldest data in memory, so you always have the most recent events (today called snapshot mode).
- Lost events: events the tracer could not record because the buffer was full; LTTng counts them instead of blocking.
- Sub-buffer: one slice of a ring buffer that is handed to the disk writer as a unit when it is full.
- TSC (timestamp counter): a CPU register that counts clock cycles; reading it is a very cheap way to get a timestamp.
- NTP-corrected time: wall-clock time adjusted by network time sync, which can jump or slow, so it is not monotonic.
- Monotonic clock: a clock that never goes backwards.
- State dump: events written at trace start that describe existing processes, files and so on, so tools know the starting state.
- RelayFS: an old Linux mechanism to move large data buffers from kernel to user space (no longer used by LTTng).
- LTTV: the old graphical viewer for LTTng traces, replaced today by Trace Compass and Babeltrace.
- gprof: a classic profiler that samples where time is spent and counts function calls.
- PPM (parts per million): a way to express clock error; 13 PPM means 13 µs of error per second.
- False sharing: slowdown when two CPUs write different data that sits in the same cache line.
