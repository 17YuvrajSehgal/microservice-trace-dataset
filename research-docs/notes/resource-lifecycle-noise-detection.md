# Resource life-cycle aware noise detection via kernel event monitoring (Noferesti, Grandy, Ezzati-Jivan, CASCON 2024)

## Citation

- **APA:** Noferesti, M., Grandy, B., & Ezzati-Jivan, N. (2024). Resource life-cycle aware noise detection via kernel event monitoring. In *2024 34th International Conference on Collaborative Advances in Software and COmputiNg (CASCON)*. IEEE. https://doi.org/10.1109/CASCON62161.2024.10838205
- **In-text:** (Noferesti et al., 2024)
- **PDF:** `research-docs/papers/Resource_Life-Cycle_Aware_Noise_Detection_via_Kernel_Event_Monitoring.pdf`
- **Version:** Published version (IEEE Xplore download; footer on p. 1 gives the conference, ISBN 979-8-3315-0483-0/24 and DOI). Page numbers in these notes are PDF pages 1-10. The proceedings page range is not printed on the PDF.
- **Cite key:** noferesti2024lifecycle

```bibtex
@inproceedings{noferesti2024lifecycle,
  author    = {Noferesti, Morteza and Grandy, Ben and Ezzati-Jivan, Naser},
  title     = {Resource Life-Cycle Aware Noise Detection via Kernel Event Monitoring},
  booktitle = {2024 34th International Conference on Collaborative Advances in Software and COmputiNg (CASCON)},
  publisher = {IEEE},
  year      = {2024},
  pages     = {},
  doi       = {10.1109/CASCON62161.2024.10838205}
}
```

## Why it matters for our paper (2-4 lines)

It is close prior art for the "signal" part of our blueprints: it turns LTTng kernel events into per-request phase durations (queue wait vs device time for disk, wakeup-to-run for CPU, IRQ handler time, packet send/receive gaps) to say *which phase* is slow. That is the same idea several of our blueprint tools use (16 anomaly_disk, 65 slow_device, 66 io_cap, 2 noisy_neighbor, 8 cpu_starvation, 10 irq_imbalance). It belongs in related work (kernel-trace diagnosis without an LLM) and as a contrast: they give an admin a set of Trace Compass views and no decision rule; we give an agent a written procedure with a verdict, and we evaluate on 1079 labelled runs instead of four one-off demos.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool (visual views), with a demo-style evaluation |
| Data source | LTTng 2.13.9 kernel traces, analysed in Trace Compass 8.3 (p. 8) |
| Scope (country, system, domain) | One Ubuntu 22.04 guest VM (VirtualBox 6.1, 10 vCPUs, 16 GB) on an Intel Core i7 3.60 GHz host with 32 GB (p. 8). OS "noise" on CPU, IRQ, disk, network |
| Period | Not stated |
| Sample size (N, unit) | 4 test cases (network, disk, CPU, IRQ), each one noise-free trace vs one noisy trace (pp. 8-9). No repeats reported |
| Main method | Model each resource request as a finite state machine whose edges are kernel events; compute duration-based measures (time between two events) and count-based measures (how often an event/state occurs); show them in four custom Trace Compass views (pp. 3-7) |
| Evaluation (metric, baseline) | Visual comparison of noisy vs noise-free trace. No accuracy, precision/recall, threshold, or competing tool (pp. 8-9) |
| Main finding (one line, with number) | Under injected noise the per-phase measures rise, e.g. the most frequent disk-wait bin moves from about 8.648 to about 41.935 (unit not given) (p. 9); selected events are "less than 6% of all captured events" (p. 2) |

## Section-by-section notes

### Abstract (p. 1)

- Problem: "noise" (non-deterministic disturbance) hurts process performance. Detection must be non-intrusive, or the monitor hides the noise it looks for.
- Method: passively collect kernel events, compute metrics along the request life-cycle of CPU, disk and network, and point to the phase that makes the noise.
- Adds visual views for administrators. Claims "efficiency and accuracy" on "diverse test cases" (p. 1). In fact no accuracy number appears anywhere in the paper.

### I. Introduction (pp. 1-2)

- Defines noise vs a performance issue with an example: a text editor slow on a big file is a performance issue; if the lag comes from an overloaded disk driver or broken hardware, that is noise, "an external disruption unrelated to the editor's inherent design" (p. 1). So "noise" = interference from outside the program.
- Three challenges (p. 1): non-interference, comprehensive scope (many resource types), precise root cause (which phase).
- Fig. 1 (p. 2): process states (CREATED, READY, RUNNING, WAITING, TERMINATED) with other processes hitting HDD, network, external devices. Noise can enter in READY (scheduler sharing CPU) and WAITING (shared disk/network).
- Fig. 2 (p. 2): disk request life-cycle NULL -> CREATED (block_getrq) -> WAITING (block_rq_insert) -> UNDER PROCESS (block_rq_issue) -> FINALIZED (block_rq_complete).
- Key diagnostic idea (p. 2): long issue-to-complete gap = slow disk; long insert-to-issue gap = busy driver queue, perhaps from other processes' I/O. This is the most reusable idea in the paper.
- Claim: the selected events are "less than 6% of all captured events in our use cases, highlighting the low overhead" (p. 2). No table or measurement backs this.
- Four contributions (p. 2): non-intrusive detection, comprehensive analysis (CPU, storage, network), precise root cause by phase, real-time visualization.

### II. Related works (pp. 2-3)

- Lameter [12]: coined OS noise (scheduling, interrupts, timers).
- Akkan et al. [13], [14]: soft partitioning and kernel config to remove clock-tick and preemption noise in HPC. Judged intrusive and narrow (p. 3).
- Leon et al. [8]: use SMT to move noise off the critical cores. Non-intrusive but CPU only.
- Gonzalez et al. [15] Jitter-Trace: perf-based scheduler tracing that records when app processes are preempted. CPU/jitter only.
- de Oliveira et al. [1]: osnoise, in-kernel tracer for CPU noise.
- Table II (p. 4) scores each on non-interference, comprehensive scope, precise root cause. Only the proposed approach gets both ticks. The table is self-scored, and the "precise root cause" column just names what each work targets.

### III. Proposed approach (pp. 3-7)

**A. Resource request life-cycle model (pp. 3-4).**
- A life-cycle RR(S, E, L): states S, directed edges E, and L maps each edge to a kernel event. Starts at NULL, ends at FIN (p. 4).
- Fig. 3 (p. 4): toy graph with six states and seven edges; noise drawn on edge e5.
- Duration measure dm(e_a, e_b) = timestamp(e_b) - timestamp(e_a) (Eq. 1, p. 4).
- Count measure cm(s_i), cm(e_j): how often a state is reached or an event fires. Example: a spike in incoming connections (p. 4).
- Table I (p. 3) lists the event sets:
  - CPU: sched_switch, sched_wakeup, irq_handler_entry, irq_handler_exit.
  - Storage: block_rq_insert, block_rq_issue, block_rq_complete.
  - Network: irq_softirq_entry, net_dev_queue, sched_waking, net_if_receive_skb.

**B. The approach (pp. 4-7), three steps (Fig. 4, p. 5).**

*Step 1, life-cycle creation (pp. 4-5).*
- Collect with LTTng. Each event has timestamp, CPU, type, details, PID, TID (p. 5).
- Tracepoint list on p. 5: sched_switch, irq_handler_entry/exit, block_rq_insert, block_rq_complete, netif_receive_skb. This list is shorter than Table I (no block_rq_issue, sched_wakeup, sched_waking, net_dev_queue, irq_softirq_entry) even though the metrics need them.
- An application is a set of per-thread event sequences ES^k, ordered by time (p. 5). Life-cycles are built "for each process, each thread, and each resource" using timestamp, PID and TID (p. 5).
- Disk example: ⟨block_getrq, block_rq_insert, block_rq_issue, block_rq_complete⟩ "associated with the same thread of the same program" (p. 5).

*Step 2, life-cycle analysis (pp. 5-7).* Repository RR_Set of (RR_i, PID_i, TID_i). Metrics:
- Disk (p. 6): Block_Wait_Time = issue - insert (time in the block queue, Eq. 2); Disk_Wait_Time = complete - issue (time at the device, Eq. 3). Matched "for the same thread within the same process" (p. 6).
- Network send (p. 6): Trs_Wait_Time = irq_softirq_entry - net_dev_queue (Eq. 4), the softirq expected "with matching process ID (PID) and thread ID (TID)".
- Network receive (p. 6): Recv_Wait_Time = sched_waking - net_if_receive_skb (Eq. 5), packet arrival to the app being woken.
- CPU (p. 7, Fig. 6): Sched_Switch_Count (count of sched_switch) and CPU_Wait_Time = sched_switch(in) - sched_wakeup (run-queue wait).
- IRQ (p. 7): IRQ_Wait_Time = irq_handler_exit - irq_handler_entry. Note this is handler run time, not a wait.

*Step 3, visualization (pp. 7-8).* Four Trace Compass (TMF) views: Network Noise, Storage (Disk) Noise, CPU Noise, IRQ Noise. Fig. 7 disk view, Fig. 8 IRQ view (overview + zoom), Fig. 9 CPU view, Fig. 10 uses the stock Critical Path view (p. 8).

### IV. Evaluation (pp. 8-9)

- Four test cases; noise generated "following the methodology proposed in [18]" (p. 8), the same authors' JSS 2024 paper.
- Setup (p. 8): host Ubuntu 22.04, i7 3.60 GHz, 32 GB; traces recorded inside a VirtualBox 6.1 guest, Ubuntu 22.04, 16 GB, 10 CPUs; LTTng 2.13.9; Trace Compass 8.3.
- **Network (p. 8):** workload = wget of www.google.com throttled to 4 KB/s. Noise = curl downloading a 100 MB file from speed.hetzner.de. Result: Trs_Wait_Time and Rcv_Wait_Time "exhibit significant fluctuations" (Fig. 11). No numbers.
- **Disk (pp. 8-9):** Python script, 10 threads each reading a distinct 100 MB file, page cache dropped first. Noise = 3 background recursive grep. Fig. 12: both metrics low without noise (except CPU 1's first Disk_Wait_Time); with noise CPU 2 has long disk wait (pink bar), CPU 5 long block wait (grey bar). Fig. 13: noise-free values below 8.950, most frequent bin 8.648-8.649 with 17 hits; noisy most frequent bin 41.935-41.940 with 47 hits (p. 9).
- **CPU (p. 9):** Python script computing the first 100,000 primes. Noise = 9 Sysbench instances computing the first 10,000 primes at max CPU. Fig. 14: sched_switch count per 500 ms window is higher in the noisy run.
- **IRQ (p. 9):** wget trace as baseline; noise = OSNOISE_WORKLOAD of the osnoise tracer (cited as [21]). Fig. 15: in the noisy run TID 8615 on CPU 3 sees an interruption of "approximately 0.6 seconds", and more IRQs overall.

### V. Discussion (p. 10)

- Restates the three advantages.
- Limitations named by the authors (p. 10): (1) may not cover all noise factors; (2) the overhead of processing the many kernel events "needs further investigation"; (3) thresholds are system-dependent and not solved; dynamic thresholds are future work.

### VI. Conclusion and future work (p. 10)

- Future: virtualized environments and noise between co-located VMs; dynamic thresholds; more noise sources (CPU, memory, external devices); a dedicated Trace Compass plugin.

## Tables and figures explained

- **Table I (p. 3):** which kernel events serve which resource. Useful as a checklist; our kernel profile already records all of them.
- **Table II (p. 4):** self-assessed comparison. Only qualitative ticks. Not evidence.
- **Figs. 1-3, 5, 6 (pp. 2-7):** state machines. Fig. 2 (disk) and Fig. 6 (task: Running, Ready, Waiting, Preempted, Interrupt with sched_switch / sched_wakeup / irq_handler edges) are clean, reusable diagrams of what each event gap means.
- **Fig. 7, 8 (p. 7):** screenshots of the new views. Too small to read values; they show the layout only.
- **Fig. 10 (p. 8):** Critical Path view. Noise-free: an almost all-green (running) bar for the python thread. Noisy: the bar is broken by many short preemption segments (black/orange marks). This is a visual of run-queue interference, from a stock Trace Compass view, not from the new method.
- **Fig. 11 (p. 8):** network view. Noise-free: a few long green segments. Noisy: many short segments of both metrics. The meaning is "more frequent and more varied gaps", but no value is reported, and with a 4 KB/s throttled baseline any second download would change the packet pattern.
- **Fig. 12 (p. 9):** disk view. In the noisy run one bar is labelled with a value around 228047360 (likely ns, so about 0.23 s); I read this from the image label, and the unit is my guess.
- **Fig. 13 (p. 9):** a frequency line chart over value bins for the four series (Block/Disk wait, noisy/noise-free). Noise-free series sit in bins 8.646-8.681; noisy series sit in bins 41.92-41.95 and "greater than 41.95". So the typical value is about 5x higher with noise. The unit is never stated, and the bins are oddly narrow (width 0.001 to 0.005). The text also has a typo ("08.648-0.8.649", p. 9). Peak counts: 17 (noise-free) vs 47 (noisy, Disk_Wait_Time).
- **Fig. 14 (p. 9):** bar chart of sched_switch counts per 500 ms window W1-W9 (read from the image, approximate). Noise-free: about 16 in W3, then about 1-2 per window to W8. Noisy: about 5, 9, 13, 8, then about 49 in W6, then nothing. So noisy has many more switches per window (about 84 total vs about 24 total, my rough sum). Odd point not discussed: the noisy run's bars stop at W6 while the noise-free run continues to W8, which suggests the noisy run finished sooner or was cut. Not explained.
- **Fig. 15 (p. 9):** IRQ view. Noisy run shows a long blue bar (the 0.6 s interruption of TID 8615 on CPU 3). A hard-IRQ handler running 0.6 s is not plausible on a normal system; it more likely reflects osnoise's own workload or a mis-paired entry/exit. The paper does not check this.

## Key findings to cite (with page numbers)

- Disk request phases map one-to-one to block events; insert-to-issue = block queue wait, issue-to-complete = device time (pp. 2, 6).
- Selected events are "less than 6% of all captured events in our use cases" (p. 2).
- Disk test: most frequent metric bin 8.648-8.649 (17 times) without noise vs 41.935-41.940 (47 times) with noise (p. 9).
- IRQ test: an interruption of "approximately 0.6 seconds" for TID 8615 on CPU 3 (p. 9).
- Setup: LTTng 2.13.9, Trace Compass 8.3, VirtualBox 6.1 guest with 10 CPUs and 16 GB (p. 8).
- Authors admit thresholds are unsolved and system-dependent (p. 10).

## Quotable sentences

> "noise detection methods must operate non-intrusively to avoid masking the very noise they aim to identify." (p. 1)

> "A significant time gap between block rq issue and block rq complete, for instance, could indicate a slow hard disk drive, while a long interval between block rq insert and block rq issue might suggest a consistently busy driver queue" (p. 2)

> "the challenge of determining appropriate noise thresholds remains, as it is highly dependent on the specific system and its typical behavior." (p. 10)

## Methodology weaknesses and things glossed over

- **No quantitative evaluation.** Four demos, one noisy vs one clean trace each, judged by eye from screenshots. No repeats, no detection rate, no false-alarm rate, no threshold, no baseline tool (osnoise, Jitter-Trace, perf sched). "Accuracy" in the abstract is not measured.
- **No root cause is ever named by the method.** The paper shows that a metric goes up; the human still decides. The "precise root cause" contribution is really "which phase got longer", not "which process caused it". E.g. the disk test never shows that the grep processes are identified as the source.
- **Event matching by thread is wrong for several metrics.** block_rq_complete usually runs in interrupt context, not on the requesting thread; correct pairing is by device + sector. irq_softirq_entry (NET_TX) runs on whatever thread is current, so "matching PID and TID" with net_dev_queue (p. 6) is not reliable. sched_waking is not always caused by the packet received just before. The paper does not explain how pairs are formed when many are in flight.
- **Internal inconsistencies.** Tracepoint list (p. 5) misses events the metrics need; Block_Wait_Time is said to span "Created" to "Under Process" (p. 6) while Fig. 2 puts insert at Created->Waiting; the CPU view is described as sched_switch-to-sched_wakeup (p. 7) while CPU_Wait_Time is wakeup-to-switch; sched_switch is described as a thread moving "from running on one CPU to another" (p. 5), which is not what it records; "IRQ_Wait_Time" is handler run time, not a wait.
- **Overhead not measured.** "Less than 6% of events" is not overhead; LTTng cost depends on which events are enabled, and the paper does not say whether they traced all events then filtered. The authors themselves list overhead as open (p. 10).
- **Weak, confounded noise scenarios.** Network baseline is a 4 KB/s throttled wget to google.com over the internet, so internet variance is mixed in. CPU noise is 9 busy processes on 10 vCPUs inside VirtualBox; host scheduling of vCPUs is not controlled. The IRQ "noise" is osnoise's workload, whose relation to real IRQ load is not shown.
- **Units missing** on Fig. 13; bin edges look arbitrary.
- **Visualization as the output** means it does not scale to many runs; nothing about automation.

## Open questions the paper leaves

- Do these phase metrics separate noise types reliably across many runs, with fixed thresholds? Our tools-only sweep over 1079 labelled runs answers this kind of question for our blueprint signals (e.g. 65 slow_device: 15/15 found, 4 other runs fired).
- How should event pairs be matched (thread vs device/sector vs skb address)? Our disk tools pair by request, which we could state as a difference.
- How to go from "this phase is slow" to "this process caused it"? Our blueprints add the culprit step (e.g. noisy_neighbor names the newcomer process).
- How to set thresholds per system? Our baseline-vs-fault comparison (ratios to the run's own baseline slice) is one answer.
- Do the measures hold inside containers and on cloud VMs? Our data is Docker on GCP VMs, so partly yes.

## How we can use it

- **Related-work sentence (draft):** "Noferesti et al. (2024) model each CPU, disk and network request as a state machine over LTTng kernel events and show per-phase wait times in Trace Compass views, leaving the diagnosis to an administrator; our blueprints turn similar phase signals into written decision rules that an LLM agent applies, and we score them on labelled runs."
- **Method to borrow:** the request life-cycle framing (state machine whose edges are tracepoints) is a clean way to explain in the method section why a blueprint's signal is the gap between two specific events. Their Fig. 2 and Fig. 6 diagrams are a good model for one figure in our paper. The split Block_Wait_Time (queue) vs Disk_Wait_Time (device) maps directly onto our 65 slow_device vs 66 io_cap vs 16 anomaly_disk distinction.
- **Compare with our results:** they have 4 demo cases and no detection numbers; we have per-blueprint detection and false-alarm counts on 1079 runs. They need a human to read the views; we report agent accuracy with correct, wrong and no blueprint.
- **Weakness or reviewer comment of ours it helps fix:** a reviewer may say "per-phase kernel latency metrics are known; what is new?" This paper is the evidence that the signals are known (and our tools are not claiming them as new); the novelty is the encoded procedure, the selector, and the evaluation. Also a reminder to state clearly how we pair events (by request, not by thread) and to report tracing overhead with a measurement, which this paper did not. No PLAN.md id checked.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link on the kernel-tracing side, no link on the agentic side.
- Same tools as ours: LTTng kernel traces, the same tracepoints (sched_switch, sched_wakeup/waking, irq_handler_*, irq_softirq_entry, block_rq_*, net_dev_queue, netif_receive_skb). Our blueprints 16, 65, 66 (disk), 2 and 8 (CPU wait), 10 (IRQ), and network blueprints use the same event gaps.
- Expert knowledge here lives in the tool views and the paper text, not in a procedure; there is no SOP, runbook, or decision rule, and no LLM.
- Data modality: kernel traces only, single host VM, no microservices, no app traces, metrics or logs.
- Evaluation: no held-out data, no repeats, no cost, no baselines. Our frozen dev/test protocol is a clear step up.
- The authors are from Brock University, and cite the same group's adaptive tracing and JSS kernel-event papers ([5], [18]); this is the same lab line of work.

## To verify

- Proceedings page range (not on the PDF). Check IEEE Xplore for DOI 10.1109/CASCON62161.2024.10838205.
- Unit of Fig. 13 values and of the Fig. 12 bar label (228047360, assumed ns).
- Fig. 14 bar heights are my reading of the image; approximate.
- Reference [21] is cited as "OSNoise tracer" but the reference is Morari et al. 2011 "A quantitative analysis of OS noise", not the Linux osnoise tracer (which is de Oliveira et al. [1]). Possible citation mix-up in the paper.

## Terms

- OS noise: delay that the operating system or other activity adds to a program, from interrupts, scheduler preemption, timers, or shared devices.
- Request life-cycle: the series of states a resource request (disk I/O, packet, CPU turn) passes through, each step marked by a kernel event.
- Duration-based measure: the time between two kernel events in one request's life-cycle.
- Count-based measure: how often a given kernel event or state occurs in a time window.
- Block queue wait: time a disk request waits in the kernel's block layer queue, from block_rq_insert to block_rq_issue.
- Disk (device) wait: time the disk takes to serve a request, from block_rq_issue to block_rq_complete.
- Run-queue wait (CPU wait time): time a woken task waits before it actually runs, from sched_wakeup to the sched_switch that puts it on the CPU.
- softirq: deferred kernel work (for example network send and receive processing) that runs after a hardware interrupt, outside the interrupt handler.
- osnoise tracer: a Linux in-kernel tracer that measures how much the OS interrupts a busy-looping workload.
- Trace Compass: an Eclipse-based tool to view and analyse LTTng traces with timeline views.
- Critical Path view: a Trace Compass view that shows, for one thread, which periods it was running, waiting, or blocked, and on what.
