# Heracles: colocating batch jobs next to latency-critical services without SLO violations

## Citation

- **APA:** Lo, D., Cheng, L., Govindaraju, R., Ranganathan, P., & Kozyrakis, C. (2016). Improving resource efficiency at scale with Heracles. *ACM Transactions on Computer Systems*, 34(2), Article 6, 33 pages. https://doi.org/10.1145/2882783
- **In-text:** (Lo et al., 2016)
- **PDF:** `research-docs/papers/blueprint-references/7 cpu-contention-co-tenant (noisy_neighbor)/Heracles- Improving Resource Efficiency at Scale.pdf`
- **Version:** Published journal version (ACM TOCS, May 2016). It extends the ISCA 2015 conference paper (Lo et al., 2015, DOI 10.1145/2749469.2749475) with the IPC-vs-latency analysis, the shared vs exclusive LLC experiment, and the gradient-descent description (p. 1). Most people cite the ISCA'15 version; page numbers here are the TOCS ones (6:1 to 6:33).
- **Cite key:** lo2016heracles

```bibtex
@article{lo2016heracles,
  author  = {Lo, David and Cheng, Liqun and Govindaraju, Rama and Ranganathan, Parthasarathy and Kozyrakis, Christos},
  title   = {Improving Resource Efficiency at Scale with Heracles},
  journal = {ACM Transactions on Computer Systems},
  year    = {2016},
  volume  = {34},
  number  = {2},
  pages   = {6:1--6:33},
  doi     = {10.1145/2882783}
}
```

First author and year confirmed from the ACM reference line on p. 1: David Lo, 2016.

## Why it matters for our paper (2–4 lines)

This is the standard mechanism reference for the **noisy_neighbor** blueprint. It measures, on real Google servers, how a co-located job hurts a latency-critical service through six channels: shared core (HyperThread), LLC, DRAM bandwidth, network transmit, power/frequency, and plain OS scheduling (CFS shares). Use it in the blueprint "mechanism" section and in related work. It also gives a reviewer a clear argument: much of the noisy-neighbor damage lives in hardware (cache, memory bandwidth, frequency) that a kernel trace only sees indirectly.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (system/controller) plus empirical characterization |
| Data source | Production Google servers and workloads; anonymized production request traces for load (p. 6, 19) |
| Scope (country, system, domain) | Google datacenter servers, dual-socket Intel Xeon Haswell, 2.3 GHz, 2.5 MB LLC per core, CAT support (p. 6) |
| Period | Not stated. Cluster test replays a 12-hour diurnal trace (p. 23) |
| Sample size (N, unit) | 3 latency-critical (LC) workloads (websearch, ml_cluster, memkeyval) x 8 antagonists x 19 load points (p. 27-28); 6 best-effort (BE) jobs in evaluation (p. 20); one websearch cluster with "tens of servers" (p. 23) |
| Main method | Per-server feedback controller. Reads LC tail latency every 15 s; three sub-controllers manage cpuset cores + CAT cache ways (with DRAM bandwidth guard), per-core DVFS power, and HTB qdisc network limits (p. 15-19) |
| Evaluation (metric, baseline) | Worst-case tail latency as % of SLO; Effective Machine Utilization (EMU = LC throughput + BE throughput, normalized); baseline = LC alone (p. 19-20); TCO model (p. 23-24) |
| Main finding (one line, with number) | No SLO violations at any load in any tested colocation, with 90% average EMU (p. 3, 20, 23); OS-only isolation (CFS shares) breaks the SLO even at 5% load (p. 7-8, 27-28) |

## Section-by-section notes

### Abstract

LC services (e.g., websearch) leave resources idle at low traffic. Operators rarely reuse them because shared-resource contention causes latency spikes. Heracles is a feedback controller that manages CPU, memory, and network isolation so BE tasks can run next to one LC service. Claim: 90% average server utilization, no latency violations, across all tested loads and colocations (p. 1).

The first-page note lists what is new versus ISCA'15: (1) the pitfall of using IPC as the control signal, (2) exclusive vs shared LLC partitioning, (3) the gradient-descent controller detail (p. 1).

### 1. Introduction

- Servers are 50%-70% of datacenter total cost of ownership (p. 2).
- Average datacenter utilization is 10%-50% across cited studies (p. 2). Google websearch servers average 30% idleness over 24 hours; for 10,000 servers that is 3,000 servers of wasted capacity (p. 2).
- The main obstacle to colocation is interference on caches, memory, I/O, and network links. LC tasks have strict tail-latency SLOs, and "even small amounts of interference can cause significant SLO violations" (p. 2).
- Prior systems (Bubble-Up, Paragon, Quasar, CPI2, DeepDive) mostly detect or predict interference and then avoid or stop the colocation. That protects the LC job but gives up utilization (p. 2).
- Heracles manages two hardware mechanisms (cache partitioning, per-core power/frequency) and two software mechanisms (core/thread scheduling, network traffic control) (p. 3).
- Contributions: characterization of interference on three Google LC workloads; design lessons (application latency as input, coordinated mechanisms, split into independent sub-problems, local per-server controller is enough); 90% EMU; 15%-300% throughput/TCO gain; a call for hardware DRAM bandwidth isolation (p. 3).

### 2. Shared Resource Interference

This section is the core mechanism text for our blueprint. Each shared resource and why it causes interference:

- **Cores.** Static cpuset partitioning wastes cores during load spikes. Giving the LC task high priority and relying on the OS also fails: "Common scheduling algorithms such as Linux's completely fair scheduler (CFS) have vulnerabilities that lead to frequent SLO violations" when LC and BE share cores (p. 4, citing Leverich and Kozyrakis 2014). SCHED_FIFO is not work-conserving. A BE HyperThread on the same physical core competes for instruction bandwidth, L1/L2, and TLBs (p. 4).
- **LLC.** Uncontrolled shared last-level cache use hurts colocated tasks. Intel CAT allows way-partitioning; a core can only fill lines in its ways but can hit anywhere (p. 4). LC cache footprint changes with load, so partitioning must be dynamic (p. 4).
- **DRAM bandwidth.** LC services with large datasets push DRAM bandwidth at high load. There was no commercial hardware isolation for memory bandwidth at that time (p. 4).
- **Network.** Interference happens in both directions on the server link. Outgoing traffic can be shaped with Linux traffic control; static priorities cause starvation, so it must be dynamic (p. 4-5).
- **Power.** Turbo Boost means an LC core's frequency depends on what BE tasks on the same socket are doing. A busy BE task can lower the LC cores' frequency. Per-core DVFS can protect the LC cores (p. 5).
- **Cross-resource effects.** LLC contention raises DRAM demand for both tasks; network congestion can trigger compression, which adds core and power load. The number of interactions grows with the square of the sources (p. 5).
- **Not studied:** disks, SSDs, other I/O. The authors argue their LC workloads avoid slow devices (p. 5).

### 3. Interference Characterization & Analysis

**3.1 Workloads (p. 5-6).**
- websearch: leaf of a fan-out search; SLO is tens of ms at p99; large DRAM footprint; DRAM bandwidth 40% of available at 100% load; compute intensive; little network.
- ml_cluster: real-time text clustering; SLO tens of ms at p95; DRAM bandwidth 60% at peak; small per-request cache footprint that adds up across many outstanding requests; DRAM use grows super-linearly with load.
- memkeyval: memcached-like; hundreds of thousands of requests/s at peak; SLO a few hundred microseconds at p99; network bandwidth bound at peak and compute bound; DRAM only 20% at max load.

**3.2 Method (p. 6-7).** Each LC workload runs with one synthetic antagonist at a time, at many load points. Antagonists:
- HyperThread: a register-only spin loop on the sibling HyperThread. This is a lower bound on HyperThread interference (p. 7). The LC and BE never share one logical core here, because OS scheduling adds "latency spikes in the order of tens of milliseconds" (p. 7).
- LLC small/med/big: streaming over arrays of about 1/4, 1/2, almost all of the LLC, on the rest of the socket's cores (p. 7).
- DRAM: streaming over a much larger array; numactl keeps it on the same sockets (p. 7).
- Network: iperf with many low-bandwidth "mice" flows saturating transmit (p. 7).
- Power: a CPU power virus on the remaining cores (p. 7).
- OS isolation ("brain"): the production deep-learning job in a separate container with very low CFS shares; no other isolation (p. 7).

**3.3 Results (p. 7-10).** Cell values are tail latency as % of SLO. Over 100% is a violation.
- OS isolation alone fails for all three workloads, even at low load; tail latency goes above 300% of SLO (p. 7-8). The authors blame the OS letting both run on the same core and even the same HyperThread (p. 8).
- Sensitivity is workload- and load-dependent. memkeyval is very sensitive to network; websearch and ml_cluster are not at all (p. 8). ml_cluster tolerates medium LLC interference below 50% load but not above (p. 8-9). So any static policy is either too conservative or too optimistic (p. 9).
- websearch: hurt by LLC (big) and DRAM. Reason 1: the inclusive LLC means BE cache pressure evicts websearch instructions. Reason 2: LLC contention also creates DRAM pressure (p. 9). The damage falls as websearch load rises, because websearch then holds more cores and the antagonist fewer (p. 9). Power interference hurts at low load, when more cores run the power virus (p. 9).
- ml_cluster: hurt by even small LLC interference at some loads, by DRAM at lower loads, and by HyperThread only at high load (p. 9).
- memkeyval: sensitive to everything because its SLO is sub-millisecond. DRAM streaming hurts it even though it uses little DRAM: "Ironically, the few memory requests from memkeyval are overwhelmed by the DRAM antagonist" (p. 9). Very sensitive to power (compute bound) and to network mice flows (p. 9-10).

### 4. Heracles Design

**Overview (p. 10).** Iso-latency policy: increase efficiency as long as latency slack (SLO target minus measured latency) stays positive. One LC workload with many BE tasks; multiple LC workloads left for future work (p. 10).

**4.1 Latency as the primary control input (p. 10-12).** Prior colocation systems (Bubble-Flux, Bubble-Up, CPI2, Iyer et al.) steer on IPC. Figure 2 shows that, for one production job, the same IPC can come with latency well under or well over the SLO (p. 10-11). Using an M/M/1 queue, p99 latency is r99 = ln(100) / (ημ − λ), where η is degraded IPC / original IPC (Eq. 3, p. 11). Latency depends on both η and load λ, so IPC alone cannot predict it (p. 11). Example: at 25% load the M/M/1 system can lose up to 50% of its IPC before violating the SLO (p. 12). So IPC-only controllers must be conservative and waste colocation chances (p. 12).

**4.2 Isolation mechanisms (p. 12-13).**
- Cores: Linux cpuset cgroups; LC and BE on separate core sets; reallocation speed limited by task migration, "typically in the tens of milliseconds" (p. 12).
- LLC: Intel CAT, set via MSRs, takes effect in a few ms; exclusive (non-overlapping) partitions are used (p. 12).
- DRAM bandwidth: no hardware limit. A software monitor reads performance counters for total bandwidth and estimates LC vs BE share; if LC is short, BE loses cores (p. 12).
- Power: RAPL for socket power, per-core DVFS in 100 MHz steps including Turbo, changes in a few ms (p. 12).
- Network: Linux qdisc with HTB; BE egress capped with the `ceil` parameter; LC unlimited; changes take effect in under hundreds of ms. Ingress out of scope (p. 12-13).

**4.3 LLC partitioning exploration (p. 13-14).** Exclusive (hard split) vs shared (LC has a private part and also competes in the rest). Measured LC p99 and reduction in backend-stall cycles (TopDown) versus no partitioning (p. 13). Exclusive wins when the LC part is large enough: best latency when BE gets at most about 10% of the LLC (p. 14). But exclusive is dangerous when misconfigured: if BE gets more than 50%, exclusive is worse than shared, and can even be worse than no partitioning (p. 14). Footnote: this "best when nearly all cache goes to LC" result is specific to these workloads (p. 14). Heracles uses exclusive plus feedback (p. 14).

**4.4 Design approach (p. 14-15).** Key idea: interference only matters when a shared resource is **saturated**. Below an inflection point the antagonists do little; past it, tail latency rises "extremely rapidly" (p. 14). So if no resource saturates, the big joint problem splits into small 1D/2D problems (p. 14). The controller watches latency slack and load; it disables colocation at high load (p. 15). Indirect metrics like CPU utilization are "insufficient to guarantee that the SLO is met" (p. 15, citing Lo et al. 2014). Offline input needed: a model of LC DRAM bandwidth vs load, cores, and LLC, because the Intel chips could not measure per-core DRAM bandwidth (p. 15). No offline profiling of BE tasks is needed (p. 15).

**4.5 Controller (p. 15-19).**
- Top level (Algorithm 1, p. 16): polls LC tail latency and load every 15 s. Rule of thumb for the interval: Interval × QPS × (1 − Percentile/100) > 100, i.e., at least 100 tail samples (p. 15). If slack < 0: disable BE and cool down (e.g., 5 minutes). If load > 85%: disable BE; re-enable below 80% (hysteresis). If slack < 10%: stop BE growth. If slack < 5%: take 2 cores back from BE. All constants found by empirical tuning (p. 16).
- Core & memory sub-controller (Algorithm 2, p. 16-18): if measured DRAM bandwidth exceeds 90% of peak streaming bandwidth, remove BE cores in proportion to the overage (p. 16-17). BE tasks are pinned to one socket with numactl so per-socket counters can be attributed (p. 17). Otherwise grows BE resources by quantized gradient descent, alternating GROW_LLC and GROW_CORES; starts BE at 1 core and 10% LLC; one step every 2 s; converges in about 30 s (p. 17-18). Claims convexity of performance in (cores, LLC) from offline analysis (Fig. 6, p. 17).
- Power sub-controller (Algorithm 3, p. 19): if socket power > 90% of TDP and LC core frequency is below the guaranteed level, lower BE core frequency; if power ≤ 90% TDP and LC frequency is fine, raise BE frequency. Both conditions are needed because idle LC cores also show low frequency (p. 19). The guaranteed frequency is the one the LC job reaches when running alone at full load (p. 18-19). 2 s cycle, per socket.
- Network sub-controller (Algorithm 4, p. 19): BE limit = LinkRate − LC_bw − max(5% LinkRate, 10% LC_bw). Every 1 s. Enforced by HTB qdisc (p. 19).

### 5. Heracles Evaluation

**5.1 Method (p. 19-20).** Single leaf server first, then a websearch cluster of "tens of servers" with an anonymized trace with diurnal load. All on production Google servers. SLO defined over 60 s windows; they report the worst-case latency seen (p. 19). EMU = LC throughput + BE throughput, each normalized (BE to its standalone single-server throughput); EMU can exceed 100% (p. 20). BE jobs: stream-LLC, stream-DRAM, cpu_pwr, iperf (synthetic) and brain, streetview (production) (p. 20).

**5.2 Single server (p. 20-23).**
- No SLO violations at any load, for any colocation, including brain, which "even with the state-of-the-art OS isolation mechanisms would render any LC workload unusable" (p. 20).
- It still worked when the websearch binary and shard changed after the DRAM model was built (p. 21).
- Slack drops at low load: websearch and ml_cluster from 40% to 20%; memkeyval from 80% to 40% or less (p. 21).
- EMU: websearch+brain at least 75%; websearch+streetview above 100% between 25% and 70% load because the two use different bottlenecks (compute vs DRAM) (p. 21).
- At 20% load, EMU rises from 20% to 60%-90% while CPU power only rises from 60% to 80% of TDP, so 2.3-3.4x energy efficiency (p. 22-23).

**5.3 Cluster (p. 23-24).** SLO = mean latency at the root over 30 s (μ/30s), target = that value at 90% load without colocation. brain on half the leaves, streetview on the other half; one shared DRAM model for all leaves (p. 23). Over 12 hours: no SLO violations, slack reduced by 20%-30%, average EMU 90%, minimum 80%; websearch load ranged 20%-90% (p. 23). TCO model (Barroso et al.: $2,000 servers, PUE 2.0, 500 W peak, $0.10/kWh, 10,000 servers): +15% throughput/TCO if the cluster already averages 75% load; +306% if it averages 20%. An energy-proportionality-only controller gets about 3% and under 7% in the same cases (p. 24).

### 6. Related Work (p. 24-26)

- Cache partitioning work mostly optimizes throughput (utility-based). Ubik handles LC caches but needs application changes (p. 24-25).
- Memory controller QoS proposals exist but are not in commercial chips. NIC hardware limiters exist but drivers do not expose them, so qdisc is used (p. 25).
- Storage isolation options listed: blkio cgroup, NCQ priorities, file-system queue priority, separate disks, replication; SSD channel partitioning and suspend (p. 25).
- Interference-aware cluster managers (Q-Clouds, Bubble-Flux/Bubble-Up, DeepDive, CPI2, Paragon, Quasar) avoid or throttle bad colocations; many use IPC rather than latency (p. 25-26). Heracles can be combined with such a manager (p. 26).

### 7. Conclusions (p. 26)

Three lessons: (1) iso-latency using application-level performance beats maximizing LC IPC; (2) shared-resource **saturation** is the main cause of degradation; (3) preventing saturation keeps SLOs and simplifies optimization (p. 26). Future work: disks/SSDs, and deeper integration with the application, e.g., task queue length and function-level profiling (p. 26).

### Appendix (p. 26-28)

Full version of Figure 1: 19 load points (5% to 95%) x 8 antagonists x 3 workloads (Fig. 12, p. 27-28).

## Tables and figures explained

- **Fig. 1 / Fig. 12 (p. 8, 27-28), interference heat map.** Each cell = LC tail latency under one antagonist at one load, as % of SLO. Green ≤ 100%, yellow 100%-120%, red ≥ 120%.
  - brain row (CFS-shares-only OS isolation): websearch 158% at 5% load and >300% from 45% load; ml_cluster 151% at 5%, >300% from 55%; memkeyval 197% at 5%, >300% from 15% (p. 27-28). Meaning: plain cgroup CPU shares do not protect an LC service from a heavy neighbor. This is the closest row to a container "noisy neighbor".
  - LLC (big) and DRAM: >300% for websearch from 10% up to 75% load, then falling to 102%-103% at 95% load (p. 27). Meaning: the harm is worst when the LC job holds few cores and the antagonist holds many. At high LC load the LC job "defends its share" (p. 9). So a noisy-neighbor effect can be larger at low victim load, which is the opposite of a naive guess.
  - memkeyval CPU power: 192%-294% at low loads, 82% at 90% load (p. 28). Frequency theft by a power-hungry neighbor is a big effect for a sub-ms service.
  - memkeyval network: 27%-29% up to 30% load, then >300% from 35% load (p. 28). A sharp cliff, which fits the "saturation, then rapid collapse" idea (p. 14).
  - HyperThread spin loop: memkeyval only 26%-62% up to 70% load, then 119%, 153%, >300% at 80%-95% (p. 28). Even a register-only sibling thread matters only near saturation of the core's issue bandwidth.
  - Odd cell: websearch at 5% load shows 134%-190% for LLC small/med and CPU power (p. 27). The text does not explain the 5% row. I'm not sure why low-load cells are bad; possibly few LC cores and more antagonist cores (the text's reasoning on p. 9).
- **Fig. 2 (p. 10).** Scatter of p99 latency (% of SLO, 40%-145%) vs IPC for one production job. Two branches: similar IPC values map to about 70% (point A) or about 145% (point B) of SLO. Meaning: IPC cannot tell you whether the SLO is broken. Axis has no IPC values, so the size of the IPC range is not shown.
- **Fig. 3 (p. 11).** M/M/1 curves: at 25% load (λ/μ) the SLO line is crossed near η ≈ 45%-50%; at 50% load near η ≈ 70%; at 75% load near η ≈ 95%-100%. Meaning: the IPC loss you can afford depends on load. This is a toy model, not data.
- **Fig. 4 (p. 13).** (a) LC p99 vs % of LLC accessible to BE. Exclusive: about 77% of SLO at 10% BE access, crosses 100% near 40%, goes above the no-partitioning baseline (about 145%) by about 55%. Shared: about 105% at 10%, rising slowly, never meets the SLO. (b) Reduction in backend-bound cycles: exclusive about 22% at 10% BE, negative past about 55%; shared about 8%, slowly falling. Meaning: hard partitioning is better if sized right and worse than nothing if sized wrong. One LC/BE pair, one load; the paper does not name the pair.
- **Fig. 5 (p. 15).** System diagram of the controller. I did not view it as an image (it is a block diagram, not a result); described from the text.
- **Fig. 6 (p. 17).** 3D surface: max websearch load under SLO vs cores (%) and LLC (%). Mostly rises with cores; LLC matters at the low end. Used to justify convexity. Shown only for websearch even though the text says "both BE and LC applications" (p. 17).
- **Fig. 7 (p. 20).** LC tail latency (% of SLO) vs load under Heracles. All curves stay at or below 100%. websearch colocated runs sit around 60%-100%; baseline alone 50%-100%. memkeyval is noisy, jumping between about 20% and 95% (p. 20). Meaning: no violations, but memkeyval runs close to the line at many points. Worst-case only; no distribution or repeats.
- **Fig. 8 (p. 21).** EMU vs load. Baseline is the diagonal (EMU = load). Heracles lines: memkeyval+brain dips to about 53% at 10% load; search+brain about 72%-85%; streetview combos reach 100%-115% at 25%-70% load. Meaning: at 10% LC load the server goes from 10% used to 53%-90% used. memkeyval+brain is the weakest pair.
- **Fig. 9 (p. 22).** DRAM BW, CPU utilization, CPU power (% TDP) vs load for each colocation. DRAM-heavy BE (stream-DRAM, streetview) holds DRAM near 80%-90% at low load while CPU stays low; with brain, CPU use is high. CPU power with BE is near 90%-100% TDP across loads; baseline websearch power goes from about 42% to 100%. Meaning: Heracles drives the bottleneck resource right up to the guard limit and keeps it there.
- **Fig. 10 (p. 23).** memkeyval network transmit: with iperf, total about 85% of link at low load, falling to about 77% at peak; baseline rises from about 4% to 77%. Meaning: HTB keeps about 15% headroom.
- **Fig. 11 (p. 24).** 12-hour cluster: baseline latency 38%-85% of SLO, Heracles 55%-100%, touching the line near hour 9-10. EMU baseline falls to about 25% at hour 4; Heracles stays 83%-110%. Meaning: almost all slack is turned into work. The latency curve touching 100% shows there is little margin left.

## Key findings to cite (with page numbers)

- OS isolation alone (separate containers, low CFS shares) gives SLO violations "even at low loads" for all three LC workloads; latency goes above 300% of SLO (p. 7-8).
- Interference sensitivity is non-uniform and depends on both the workload and its load, so static partitioning cannot work (p. 3, 8-9).
- DRAM streaming hurts memkeyval although memkeyval uses only 20% of DRAM bandwidth (p. 6, 9).
- Interference is harmless until a shared resource saturates; then tail latency degrades "extremely rapidly" (p. 14).
- IPC cannot predict tail latency; latency depends on both IPC degradation and load (p. 10-11).
- Heracles: no SLO violations across all tested loads and colocations; 90% average EMU (p. 20, 23).
- Slack drops from 40% to 20% (websearch, ml_cluster) and 80% to ≤40% (memkeyval) (p. 21).
- Energy efficiency 2.3-3.4x at 20% load (p. 23).
- Throughput/TCO +15% (75% baseline load) to +306% (20% baseline load) (p. 24).
- CPU utilization is an insufficient indirect signal for SLO protection (p. 15).

## Quotable sentences

> "Common scheduling algorithms such as Linux's completely fair scheduler (CFS) have vulnerabilities that lead to frequent SLO violations when LC tasks are colocated with BE tasks" (p. 4)

> "OS scheduling can introduce latency spikes in the order of tens of milliseconds" (p. 7)

> "By observing the rows for brain, we immediately notice that current OS isolation mechanisms are inadequate for colocating LC tasks with BE tasks." (p. 7)

> "interference is problematic only when a shared resource becomes saturated, that is, its utilization is so high that latency problems occur." (p. 14)

> "Ironically, the few memory requests from memkeyval are overwhelmed by the DRAM antagonist." (p. 9)

> "Fundamentally, IPC cannot capture the latency behavior of an application." (p. 11)

> "the clock frequency for the cores used by an LC task depends not just on its own load but also on the intensity of any BE task running on the same socket." (p. 5)

## Methodology weaknesses and things glossed over

- **No repeats or variance.** Each result looks like a single run; Fig. 7 reports the worst-case latency per load, with no error bars or confidence intervals (p. 19-20). "No SLO violations" rests on one run per point.
- **No comparison with other controllers.** Baseline is "LC alone". There is no head-to-head with Bubble-Flux, CPI2, Quasar, or even static partitioning on the same workloads. Related work is argued, not measured (p. 25-26).
- **Constants tuned by hand.** 15 s poll, 85%/80% load thresholds, 10%/5% slack, 90% DRAM limit, 90% TDP are all "determined through empirical tuning" (p. 16). Not clear how they transfer to other services.
- **Needs an offline LC DRAM model** (p. 15). Robustness to model staleness is shown with one anecdote (binary and shard changed) (p. 21).
- **Convexity claim is thin.** Only websearch is shown (Fig. 6), yet the text says both LC and BE are convex (p. 17). Quantized alternating 1D search does not inherit global-optimum guarantees anyway.
- **Load cap hides the hard case.** BE is disabled above 85% LC load (p. 16). So "no violations at all loads" partly means "no colocation at high load".
- **Single LC per server** (p. 10). Microservice hosts usually run many latency-sensitive containers together; the paper does not cover that (our Sock Shop case).
- **Coarse latency signal.** 15 s windows cannot catch sub-second spikes; SLO is defined over 60 s windows (p. 15, 19). Short bursts may be invisible.
- **Antagonists are mostly synthetic** and one at a time in Section 3; only brain and streetview are real (p. 7, 20).
- **Hardware-specific.** Haswell, inclusive LLC, CAT (p. 6, 9). Results may differ on non-inclusive LLCs and on VMs where CAT/RAPL/DVFS are not exposed.
- **Fig. 4 setup is unnamed** (which LC, which BE, what load) (p. 13).
- **Ingress network and storage ignored** (p. 5, 13). A noisy neighbor that saturates disk is out of scope.
- **Proprietary workloads and traces.** Not reproducible by others.

## Open questions the paper leaves

- How to tell *which* resource a neighbor is stealing from inside a trace, without the controller's ground truth? Heracles controls; it does not diagnose. Our noisy_neighbor blueprint tries exactly this from kernel traces. Partly answerable by us.
- What happens with many LC services on one host (microservices)? Our Sock Shop and Train Ticket runs have many co-located LC containers. We can show the symptom, not the controller.
- Can kernel-visible signals (run-queue wait, frequency drops, softirq time) stand in for hardware counters like DRAM bandwidth? We have `power_cpu_frequency` in our profile but no uncore counters on GCP VMs (I'm not sure if perf uncore events are exposed there). Partly answerable.
- Does the "harm is worst at low victim load" pattern (p. 9) appear in our runs? Testable on our data if we vary load.
- Disk/SSD noisy neighbors (p. 26 future work). Our anomaly_disk family touches this.

## How we can use it

- **Related-work sentence (draft):** "Co-located workloads interfere through cores, hyperthreads, last-level cache, memory bandwidth, network, and power; Lo et al. (2016) showed that Linux CFS shares alone cannot protect a latency-critical service from a batch neighbor, and that tail latency collapses once any shared resource saturates. Heracles prevents this with a feedback controller; we instead diagnose it after the fact from kernel traces."
- **Method to borrow:**
  - The resource checklist (cores/SMT sibling, LLC, DRAM BW, network TX, power/frequency, OS scheduling) as the blueprint's list of sub-mechanisms to rule in or out.
  - "Saturation then cliff" as the decision logic: look for one resource near its limit during the bad window, not for a small average shift.
  - Use the victim's latency (span latency from traces) as the symptom, not IPC or CPU utilization (p. 10-12, 15).
  - The sample-size rule Interval × QPS × (1 − p/100) > 100 (p. 15) to pick a window length for tail-latency checks in our tools.
- **Kernel events / signals a noisy_neighbor blueprint should check (derived from the paper's mechanisms; my mapping, not the paper's):**
  - *Shared core / CFS (p. 4, 7):* `sched_switch` (victim threads preempted by the neighbor's PIDs on the same CPU), `sched_wakeup`/`sched_waking` to `sched_switch` delay (run-queue wait), `sched_migrate_task` (bouncing between CPUs). Also check if victim and neighbor share CPUs at all (cpuset overlap).
  - *SMT sibling (p. 4, 7):* map CPU ids to physical cores (`/sys/devices/system/cpu/cpu*/topology/thread_siblings_list`) and count time when the neighbor runs on the sibling of a victim CPU. Needs topology metadata saved with the run.
  - *CPU quota / shares (p. 7):* cgroup `cpu.stat` (nr_throttled, throttled_usec) snapshots; CFS bandwidth throttling has no default LTTng event, so it needs metric snapshots.
  - *Power / frequency (p. 5, 18-19):* `power_cpu_frequency` on victim CPUs during the neighbor's burst; `power_cpu_idle`. Frequency drop on victim cores while the neighbor is busy is the paper's power mechanism. These events are in our profile already.
  - *LLC / DRAM (p. 4, 9, 12):* not visible in kernel tracepoints. Would need perf counters as LTTng context (e.g., `lttng add-context -k -t perf:cpu:cache-misses` or LLC-load-misses) or `perf stat`. On a GCP VM, uncore/memory-bandwidth counters are likely not available (I'm not sure). The blueprint should say this is a blind spot and fall back to "victim slow, CPU not contended, frequency fine, neighbor active" as indirect evidence.
  - *Network TX (p. 4, 7, 19):* `net_dev_queue`/`net_dev_xmit`, `softirq_entry`/`softirq_exit` for NET_TX/NET_RX, per-process send syscall volume; qdisc drops from `tc -s` snapshots.
  - *Load dependence (p. 9):* record victim load (request rate) next to every check, because the same neighbor hurts more at low victim load.
- **Compare with our results:** Their OS-isolation row (149%-300%+ of SLO at 5%-95% load) is the reference effect size for a heavy CPU/memory neighbor under CFS shares. Our project notes say our noisy_neighbor recipe keeps "KPIs barely move". That is a much milder neighbor than brain; the paper helps explain why: harm appears only when a shared resource saturates (p. 14).
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids known to me; to verify against PLAN.md. Likely reviewer threat: "Your noisy_neighbor blueprint only sees scheduler/CPU effects, but the literature (Lo et al., 2016) shows LLC and DRAM bandwidth are the dominant channels for many services." Answer by stating the blind spot and, if possible, adding perf-counter context.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct mechanism link: it is the classic measurement of noisy-neighbor channels, and several of them (CFS scheduling, SMT sharing, CPU frequency, network TX) are visible in Linux kernel traces. The other two (LLC, DRAM bandwidth) are hardware-counter territory, which marks the edge of what an LTTng-only blueprint can claim.
- Supports our choice of span/request latency as the symptom signal over CPU utilization or IPC (p. 10-12, 15).
- No link to LLMs, agents, runbooks, or encoded expert procedures. Heracles encodes expert knowledge as hand-tuned control rules (Algorithms 1-4, p. 16-19), which is a loose analogy to our blueprint decision rules, but it acts (control) rather than explains (diagnosis).

## To verify

- Whether the authors want the ISCA'15 or TOCS'16 version cited; we use TOCS'16 here. ISCA'15 page numbers not checked.
- Explanation for the bad 5% load row in websearch (p. 27); not given in the text.
- Which LC/BE pair and load were used in Fig. 4 (p. 13); not stated.
- Whether GCP VMs expose LLC/memory-bandwidth perf counters for an LTTng perf context; not checked.
- Fig. 5 (system diagram, p. 15) not viewed as an image.

## Terms

- Latency-critical (LC) workload: a user-facing service judged by its tail latency, such as search or a key-value cache.
- Best-effort (BE) task: a batch job that can be slowed, paused, or restarted without harm, used to fill idle capacity.
- SLO (service-level objective): a target such as "99th-percentile latency under X ms" that the service must meet.
- Tail latency (p99, p95): the latency that 99% (or 95%) of requests are faster than.
- Latency slack: how far the measured tail latency is below the SLO target, as a fraction of the target.
- Iso-latency policy: let other work use the machine as long as the LC service still meets its latency target.
- Antagonist: a synthetic program built to stress one shared resource so its effect on a victim can be measured.
- LLC (last-level cache): the largest CPU cache, shared by all cores on a socket.
- Inclusive LLC: a cache design where everything in the private caches must also be in the LLC, so LLC evictions also evict private-cache lines.
- CAT (Cache Allocation Technology): an Intel feature that splits the LLC by ways so a group of cores can only fill its own part.
- Way partitioning: dividing a set-associative cache by giving each group a subset of the ways in every set.
- DRAM bandwidth: the rate at which cores can read and write main memory; it can be saturated by streaming jobs.
- HyperThread (SMT): two logical CPUs sharing one physical core, its execution units, and its L1/L2 caches.
- cpuset cgroup: a Linux control group that pins a set of processes to chosen CPUs and memory nodes.
- CFS shares: the Linux fair-scheduler weight that sets how much CPU a group gets when CPUs are contended.
- DVFS (dynamic voltage and frequency scaling): changing a core's voltage and clock speed at run time.
- Turbo Boost: Intel's feature that runs cores above nominal clock when there is power headroom.
- RAPL (Running Average Power Limit): Intel interface to read and cap CPU socket power.
- TDP (thermal design power): the maximum sustained power a CPU is designed to dissipate.
- qdisc / HTB: Linux traffic-control queue discipline; HTB (hierarchical token bucket) caps bandwidth per traffic class.
- Mice flows: many small, short network flows; hard to throttle with TCP congestion control.
- IPC (instructions per cycle): how many instructions a core completes per clock; a throughput measure.
- M/M/1 queue: a simple queueing model with one server and random (exponential) arrival and service times.
- TopDown: an Intel method that splits CPU cycles into frontend-bound, backend-bound, and similar categories.
- EMU (Effective Machine Utilization): LC throughput plus BE throughput, each normalized, as a measure of useful work per server.
- TCO (total cost of ownership): the full cost of a datacenter, including servers, power, and facilities.
- numactl: a Linux tool to bind a process's CPUs and memory to specific NUMA nodes (sockets).
