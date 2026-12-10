# TMO: Transparent Memory Offloading in Datacenters (Meta, ASPLOS 2022)

## Citation

- **APA:** Weiner, J., Agarwal, N., Schatzberg, D., Yang, L., Wang, H., Sanouillet, B., Sharma, B., Heo, T., Jain, M., Tang, C., & Skarlatos, D. (2022). TMO: Transparent memory offloading in datacenters. In *Proceedings of the 27th ACM International Conference on Architectural Support for Programming Languages and Operating Systems (ASPLOS '22)*, February 28 – March 4, 2022, Lausanne, Switzerland. ACM. https://doi.org/10.1145/3503222.3507731
- **In-text:** (Weiner et al., 2022)
- **PDF:** `research-docs/papers/blueprint-references/15 service-memory-cap/TMO- Transparent Memory Offloading in Datacenters.pdf`
- **Version:** published (ACM open-access copy, ASPLOS '22 header on every page). Page numbers below are the PDF's own 1-13; the proceedings page range is not printed in the PDF.
- **Cite key:** weiner2022tmo

```bibtex
@inproceedings{weiner2022tmo,
  author    = {Weiner, Johannes and Agarwal, Niket and Schatzberg, Dan and Yang, Leon and Wang, Hao and Sanouillet, Blaise and Sharma, Bikash and Heo, Tejun and Jain, Mayank and Tang, Chunqiang and Skarlatos, Dimitrios},
  title     = {{TMO}: Transparent Memory Offloading in Datacenters},
  booktitle = {Proceedings of the 27th ACM International Conference on Architectural Support for Programming Languages and Operating Systems (ASPLOS '22)},
  year      = {2022},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3503222.3507731}
}
```

First author and year confirmed from the PDF (p. 1): Johannes Weiner, 2022.

## Why it matters for our paper (2–4 lines)

This is the primary source for **PSI (Pressure Stall Information)** and for **proactive memcg reclaim** (`memory.reclaim`). It is the mechanism reference for our `service-memory-cap` blueprint: it explains, from the kernel authors, which stalls count as "memory pressure" (direct reclaim, file refault waits, swap-in waits) and why raw counters (major faults, swap-in rate) mislead. Use in method (blueprint mechanism and signal sections) and related work (kernel signals for performance diagnosis). It is not an RCA paper.

## At a glance

| Item | Detail |
| --- | --- |
| Type | system / method + industrial experience report |
| Data source | Meta production fleet; production load-testing A/B framework (p. 8) |
| Scope (country, system, domain) | Meta datacenters, Linux kernel memory management, containers (cgroup v2) |
| Period | "running in production for more than a year" (p. 1, p. 8); Fig. 14 covers 14 days (p. 11) |
| Sample size (N, unit) | "millions of servers" (p. 1); 7 apps for coldness (Fig. 2), 8 apps for savings (Fig. 9); deep A/B on one app (Web) with "often 10s of hosts" per tier (p. 8) |
| Main method | Kernel PSI metric (lost work from CPU/memory/IO stalls) + userspace controller Senpai that drives cgroup reclaim + kernel reclaim changes that balance file refaults against swap-ins |
| Evaluation (metric, baseline) | Memory saved (% of resident or total memory), RPS at fixed tail latency, PSI, swap-out MB/s; baseline = same hosts with offloading off; conceptual baseline = g-swap promotion-rate target |
| Main finding (one line, with number) | 20-32% of total memory saved fleet-wide (7-19% from apps, ~13% from memory tax) with no noticeable app slowdown (p. 1, p. 2, p. 8) |

## Section-by-section notes

### Abstract (p. 1)

- Problem: DRAM is a big and growing cost. Cheaper tiers exist (compressed memory, NVMe SSD, NVM), but they differ a lot in speed. The challenge is a fleet-wide offloading system robust to diverse workloads and devices (p. 1).
- TMO adds a new kernel mechanism that "directly measures in realtime the lost work due to resource shortage across CPU, memory, and I/O" (p. 1). This is PSI.
- Offloads both anonymous memory and file cache, and balances swap-in rate against file refault rate (p. 1).
- Result: "saved between 20-32% of the total memory across millions of servers" (p. 1). Upstreamed into Linux.

### 1. Introduction (pp. 1-2)

- Focus is kernel-driven migration (swapping) because it needs no app change (p. 2).
- Main prior system: Google's zswap deployment, called g-swap here [18]. Two limits named (p. 2):
  - only one slow tier (compressed memory). SSDs are "an order of magnitude" cheaper and some data does not compress (ML models with quantized byte values).
  - relies on offline profiling and a static target **promotion rate** (swap-ins per second). The authors say this metric does not reflect an app's sensitivity to slowdown or the device speed. They claim §4.3 "directly contradicts" g-swap's assumption: with a faster device, a higher promotion rate actually improves performance (p. 2).
- Two questions: how much memory to offload (answered by PSI + Senpai) and what memory to offload (answered by kernel reclaim changes) (p. 2).
- The old kernel reclaim "skewed heavily towards file cache", so swap was only an "emergency overflow" (p. 2).
- Sidecar containers (routing, proxy, logging, service discovery) are also offload targets (p. 2).
- Savings split: 7-19% from application containers, about 13% from sidecar/tax containers (p. 2).
- Contributions (p. 2): PSI; Senpai; swap at a "subliminal memory-pressure level"; production experience; PSI upstreamed and Senpai open source (inside the oomd repo, footnote p. 2).

### 2. Memory offloading opportunities and challenges (pp. 2-4)

- **2.1 Cost trends (p. 3, Fig. 1).** DRAM cost as a share of server cost is expected to reach 33%; DRAM power to reach 38%. Compressed memory cost assumes a 3x compression ratio. NVMe SSD is under 3% of server cost; at the same capacity as DRAM, SSD is under 1% (about 10x cheaper per byte than compressed memory).
- **2.2 Cold memory (p. 3, Fig. 2).** Share of memory not touched in the last 5 minutes. Average about 35%, range 19-62% across 7 apps. Example: Feed uses 50% in last 1 min, +8% in 2 min, +12% in 5 min, 30% cold. Cache B is 81% active in 5 min; Web only 38%. Meaning: one fixed offload amount cannot fit all apps.
- **2.3 Memory tax (p. 3, Fig. 3).** "Datacenter memory tax" = memory for packages, profiling, logging and other support functions. "Microservice memory tax" = memory needed because the app is split into microservices (routing, proxy). Tax = 20% of total memory on average: 13% datacenter tax (uniform), 7% microservice tax (varies). Tax has a more relaxed SLA, so it was offloaded first.
- **2.4 Anonymous vs file-backed (pp. 3-4, Fig. 4).** The split varies widely. From the image: microservice tax is mostly file-backed (about 20% anonymous); Ads B, Feed and Cache are almost all anonymous. So the offloader must handle both kinds.
- **2.5 Backend heterogeneity (p. 4, Fig. 5).** 7 SSD types (A-G). IOPS fairly stable, but latency varies "from 9.3ms to 470us". Compressed memory 4KB read p90 about 40us, an order of magnitude faster than SSD with small variance, and no endurance limit.

### 3. TMO design (pp. 4-8)

- **3.1 Architecture (p. 4, Fig. 6).** Workload in a container → kernel memory management. Senpai (userspace) reads PSI and writes cgroup control files that trigger kernel reclaim. The kernel's reclaim decides *which* pages go. Backends: zswap (in DRAM), swap on SSD, and dropping file cache to the file system.
- **3.2 Defining resource pressure (pp. 4-6).**
  - Why not major faults: high major-fault counts can come from app start-up or a working-set change, not from memory shortage. A given fault rate can be bad on a slow device and harmless on a fast one (p. 4).
  - **3.2.1 PSI metrics (p. 5).** Only non-idle tasks count. Each task's time is runnable or stalled. "Compute potential" = number of non-idle tasks capped at the number of CPUs. PSI = share of compute potential lost to stalls. Two indicators per resource: **some** = % of time at least one task in the domain is stalled; **full** = % of time all tasks are stalled at once. Worked example (Fig. 7): first quarter 12.5% some; second quarter 6.25% full plus 18.75% some. "some aims to capture added latencies to individual processes ... while full indicates the amount of completely unproductive time" (p. 5).
  - **3.2.2 Comparison and cost (p. 5).** RSS does not show performance impact. Promotion rate ignores device speed and misses gains when offloading frees memory. PSI's cost is scheduling latency (work on each context switch); "In real applications in our fleet the overhead is negligible" (p. 5) - no number given. PSI is on by default in major distributions including Android (p. 5).
  - **3.2.3 PSI across resources (pp. 5-6).** Memory stall time counts only events that happen *because* memory is short. Three cases (p. 5):
    1. a task does reclaim itself when memory is full and it tries to allocate (direct reclaim);
    2. a task waits on IO for a **refault** (major fault on a recently evicted file page);
    3. a task blocks reading a page from swap.
    - IO: any wait on block IO completion counts as IO stall, because hardware cannot tell overload from normal device latency (pp. 5-6).
    - CPU: runnable but waiting for a CPU. CPU "full" is only possible inside a container, from outside competition or a cgroup CPU limit (p. 6).
  - **3.2.4 Use cases (p. 6).** Per-container breakdown lets you "root-cause performance problems or SLO violations" (p. 6). Real-time, microsecond resolution, plus 10s/1m/5m averages. High **full** = urgent loss, e.g. "long before the kernel's out-of-memory killer triggers, applications can be functionally out of memory" (p. 6); userspace OOM killers watch full. TMO uses only **some**, kept "low but non-zero" (p. 6). Before PSI, operators had to correlate kernel time, throughput, reclaim counters, file re-reads and swap-ins, and read-ahead can hide re-reads (p. 6).
- **3.3 Senpai (pp. 6-7).**
  - Apps hold cold allocations and use-once file cache; the kernel only reclaims these when free memory is low, so footprints look larger than needed. "most developers notice when their applications run out of memory, but are rarely made aware when memory is (vastly) overprovisioned" (p. 6).
  - Rule (p. 6): `reclaim_mem = current_mem × reclaim_ratio × max(0, 1 − PSI_some / PSI_threshold)`. No reclaim when PSI some is above threshold. Fig. 8 is a sketch, not data.
  - Early Senpai lowered `memory.high`-style limits; this could **block a fast-growing container until Senpai raised the limit** (pp. 6-7). So they added the stateless **`memory.reclaim`** file: reclaim N bytes with no limit left behind (p. 7).
  - Production config: `reclaim_ratio = 0.0005`, `PSI_threshold = 0.1%`, every 6 seconds; max step 1% of workload size per period; reaction to shrinking is minutes, to growth immediate (p. 7).
  - "TMO's effectiveness is not very sensitive to these parameters" (p. 7) - asserted, no sensitivity data except Fig. 13.
  - Senpai also watches **IO PSI**, because refaults can slow the SSD and hurt the app indirectly. CPU cost of refaults not significant in practice (p. 7). It also slows down on SSD endurance thresholds or swap exhaustion.
- **3.4 Kernel optimizations (p. 7).**
  - Reclaim uses the kernel's active/inactive LRU lists for file and anon pages; Senpai-driven reclaim costs 0.05% of all CPU cycles (p. 7).
  - Old kernel: substantial parts of file cache were reclaimed before any cold anon page was swapped.
  - **Non-resident cache tracking (workingset shadow entries):** on file page eviction, a per-cgroup counter is stored in a shadow entry. On fault, reuse distance = current count − stored count. If smaller than resident memory size, the fault is a **refault** (p. 7).
  - Two uses: (1) memory PSI counts stalls on refaults but not first-time file reads; (2) reclaim takes only file cache while there are no refaults; once refaults start, it balances file vs swap by refault rate vs swap-in rate (p. 7). Upstreamed.
- **3.4.1 zswap (p. 8).** Compressed anon pages stay in RAM; access is still a page fault but no disk IO. Senpai needs no change: faster backend → lower PSI → more offload.

### 4. Evaluation (pp. 8-11)

Five questions: savings, impact on memory-bound apps, PSI vs promotion rate, tuning, SSD wear (p. 8).

- **4.1 Fleet savings (p. 8, Figs. 9-10).** Compressed backend: 7-12% of resident memory across five apps (text). SSD backend for poorly compressible apps: 10-19%. Ads ML models compress only 1.3-1.4x. Tax: 9% of server memory from datacenter tax, 4% from "application"/microservice tax, 13% total.
- **4.2 Memory-bound Web (pp. 8-9, Fig. 11).** Skylake 64GB hosts, "often 10s of hosts" per tier. Metric is RPS at a target tail latency; servers throttle themselves near memory limits. Baseline loses ">20% over a two-hour period" (p. 9). With TMO the RPS drop is "eliminated over time", "20% of capacity savings for Web" (p. 9). Web compresses 4x: zswap saves about 13% at peak; SSD only about 4% "because Web is sensitive to memory-access slowdown" (p. 9).
- **4.3 PSI vs promotion rate (pp. 9-10, Fig. 12).** Fast SSD = SSD C, slow SSD = SSD B. Fast SSD offloads 1.6-3GB more anon memory (10-15% of RSS), has a **higher** promotion rate, and **higher** RPS. So a promotion-rate cap would wrongly restrict the faster device. PSI tracks real impact on each device (p. 9-10).
- **4.4 Tuning (p. 10, Fig. 13).** Non-memory-bound Web hosts, zswap backend. Config A (mild) vs Config B (aggressive). B saves more but drops RPS. Memory PSI stayed near baseline for both; **IO PSI** rose under B. Tracing SSD reads showed they came from **application bytecode** in file cache; Web is CPU front-end bound, so bytecode misses cut RPS (p. 10). Production runs Config A. Config A/B exact values are not given.
- **4.5 SSD endurance (pp. 10-11, Fig. 14).** 1 MB/s write is the safe fleet threshold; Senpai holds P50 and P90 swap-out near 1 MB/s once regulation is on.

### 5. Discussion (p. 11)

- **5.1 Deployment.** Order: memory tax first → file-only mode (no swap) for all apps → swap for the largest apps. Before TMO, tax memory was measured ad hoc or with "unreliable per-process metrics such as RSS" (p. 11). Case: an app ate lots of file cache because it ran a self-extracting binary again and again; extracting ahead of time gave "70% memory savings" (p. 11). Chose zstd and zsmalloc.
- **5.2 Limits/future.** Backend (zswap vs SSD) is still picked by hand per app; want a kernel-managed hierarchy of backends (p. 11).
- **5.3 Hardware.** LRU order kept by software sampling, overhead grows with paging rate; hope for hardware compression and CXL hot/cold hints (p. 11).

### 6. Related work (pp. 11-12)

- g-swap [18] is closest: target swap-in rate + ML tuning from offline profiling. TMO instead uses high-level real-time pressure (p. 11).
- Remote memory (Infiniswap, Fastswap): no fine-grained control of slowdown (p. 11).
- NVM tiering and page migration; persistent-memory file systems could use PSI (pp. 11-12).
- Cold page detection: PTE accessed bit, idle page tracking, DAMON-style region sampling [28], Thermostat. TMO uses kernel LRU and measures loss directly (p. 12).

### 7. Conclusion (p. 12)

Restates PSI + Senpai + reclaim changes. No new claims.

### References (pp. 12-13)

43 references. Key ones for us: [18] Lagar-Cavilla et al. 2019 (g-swap, ASPLOS '19); [10] idle memory tracking; [28] Park et al. 2019 (data access monitoring).

## Tables and figures explained

All figures were viewed as page images (pp. 3-11). There are no tables.

- **Fig. 1 (p. 3), cost trends.** DRAM line rises from ~15% to ~33% of infrastructure cost over Gen 1-6; compressed memory ~5-11%; SSD flat near 1%. Meaning: the motivation is economic; for us only background.
- **Fig. 2 (p. 3), coldness.** Stacked bars per app. Web's bar is short (~38% used in 5 min); Cache A/B tall. Average about 35% cold. Meaning: how much memory a service "needs" differs a lot from what it holds.
- **Fig. 3 (p. 3), memory tax.** 13% + 7% = 20% of server memory. Sidecars and infra agents are a fifth of memory.
- **Fig. 4 (p. 4), anon vs file.** Big spread. Memory caps on a file-heavy service will act mostly through file cache eviction and refaults; on an anon-heavy service mostly through swap (or OOM if no swap). This is my reading, not the paper's claim.
- **Fig. 5 (p. 4), SSD metrics (log scale).** Write latency bars differ by about 100x across devices. The text says "p99 latency" but the legend says Read (us) / Write (us) with no percentile; small mismatch.
- **Fig. 6 (p. 5), architecture.** Control loop: Senpai reads PSI → writes cgroup files → kernel reclaim → offload backend → stalls feed back into PSI.
- **Fig. 7 (p. 5), some vs full.** Toy example, two tasks; numbers 12.5%, 6.25%, 18.75% are illustrative only.
- **Fig. 8 (p. 6), Senpai sketch.** Illustrative curve: reclaim volume is large when pressure is under the threshold, zero above it. No data.
- **Fig. 9 (p. 8), app savings.** From the image (stacked anon/file): Ads A ~20% (mostly file-backed), Ads C ~13%, Web ~13%, Warehouse ~11%, Feed ~6% (compressed group); Ads B ~21%, RE ~4%, ML Reader ~20% (SSD group). **The text says 7-12% (compressed) and 10-19% (SSD), but the bars show Ads A near 20%, Feed near 6%, RE near 4% and Ads B near 21%.** The text ranges do not match the figure. These are % of each app's resident memory, not of the server.
- **Fig. 10 (p. 8), tax savings.** Datacenter tax 13% → ~4% (saves 9 points of server memory); microservice tax 7% → ~3% (saves 4); total 20% → ~7% (saves 13). Units are percent of total server memory, so these are percentage points. That is roughly two-thirds of tax memory offloaded.
- **Fig. 11 (p. 9), memory-bound Web, ~10 hours.** (a) RPS: baseline sags between restarts (e.g. ~600 → ~450-500 between hours 7-9), TMO tier stays near ~600 after offloading starts. (b) Normalized resident memory: SSD phase barely below baseline (~0.96-0.98); zswap phase drops to ~0.86-0.87. So the "20% capacity savings" (p. 9) is a mix of memory saved and RPS kept; the paper does not give the arithmetic. Single A/B pair, no error bars, code-push restarts mixed in.
- **Fig. 12 (p. 9), fast vs slow SSD, 2 hours.** (a) slow SSD P90 read latency ~1-2 ms with a 6 ms spike; fast ~0.5 ms. (b) fast SSD: lower resident memory, more swap. (c) promotion rate: fast SSD ~500-1700/s, slow ~100-500/s. (d) RPS about the same (~1300) for both, slow SSD dips around minute 95. (e,f) slow SSD has higher memory and IO pressure. Meaning: the controller keeps pressure near target, and how much it offloads follows device speed. Note: the text says the fast-SSD host "actually processes more requests per second" (p. 9), but in (d) the two RPS lines mostly overlap; the gap is small and only visible in a dip. The claim is weaker than written.
- **Fig. 13 (p. 10), Config A vs B on non-memory-bound Web.** (a) resident memory: A gives a modest drop from ~42GB, B drops to ~15GB. (b) RPS neutral under A, drop under B. (c) memory PSI: tiny for both, "notably higher but absolute value is low" under B (~0.01-0.05). (d) IO PSI: sustained higher under B. (e) SSD read rate up under B ("file cache refault"). (f) file cache size: B pushes it to near zero ("too aggressive"). **Key lesson for diagnosis: the harm showed up in IO PSI and file refaults, not memory PSI.** Memory PSI alone would have missed it.
- **Fig. 14 (p. 11), swap-out rate over 14 days.** Without regulation P90 swings 2-9 MB/s; with regulation P50 and P90 hold at ~1 MB/s from day 8. Shows the controller can hold a write budget.

## Key findings to cite (with page numbers)

- TMO saves 20-32% of total memory across millions of servers (p. 1); 7-19% from apps, about 13% from sidecar/tax containers (p. 2).
- Memory tax is 20% of server memory: 13% datacenter tax, 7% microservice tax (p. 3).
- Cold memory (untouched for 5 min) averages about 35%, range 19-62% (p. 3).
- Memory PSI counts three stall types: direct reclaim on allocation, IO wait on a file refault, and blocking on swap-in (p. 5).
- PSI "some" = time at least one task stalls; "full" = time all tasks stall (p. 5).
- Applications can be "functionally out of memory" long before the OOM killer (p. 6).
- Major-fault counts can rise from start-up or working-set changes, not memory shortage (p. 4).
- `memory.reclaim` was added because limit-based reclaim could block a growing container (pp. 6-7).
- Senpai production settings: reclaim_ratio 0.0005, PSI threshold 0.1%, every 6 s, max 1% per step (p. 7).
- Refault = fault on a file page whose reuse distance is smaller than resident memory, detected via shadow entries (p. 7).
- Senpai-driven reclaim costs 0.05% of CPU cycles (p. 7).
- Fast SSD host offloaded 1.6-3 GB more (10-15% of RSS) with higher swap-in rate and no performance loss (p. 9).
- Aggressive config hurt RPS through file-cache refaults of bytecode, visible in IO PSI, while memory PSI stayed low (p. 10).
- Baseline memory-bound Web loses more than 20% RPS over two hours (p. 9).

## Quotable sentences

> "TMO introduces a new Linux kernel mechanism that directly measures in realtime the lost work due to resource shortage across CPU, memory, and I/O." (p. 1)

> "elevated major fault counts could be due to a workload starting up or a working set transition, and not due to a shortage of memory." (p. 4)

> "some aims to capture added latencies to individual processes due to lack of a resource while full indicates the amount of completely unproductive time in the container or system." (p. 5)

> "long before the kernel's out-of-memory killer triggers, applications can be functionally out of memory when the lack of it causes delays that prevent the application from meeting its SLO." (p. 6)

> "Before PSI, operators relied on correlating indirect metrics such as kernel time, variations in application throughput, event counters for reclaim activity, file re-reads, and swap-ins, in order to estimate the resource health of workloads." (p. 6)

> "if a container is under rapid memory growth and its size is actively expanding, it may become blocked until Senpai can raise its limit further." (p. 7)

> "A higher IO PSI pressure doesn't always direclty translate into application performance loss unless the data is critical." (p. 10, typo as printed)

## Methodology weaknesses and things glossed over

- **Text and figure disagree on Fig. 9.** Text ranges (7-12%, 10-19%) do not match the bars (Ads A ~20%, Feed ~6%, RE ~4%, Ads B ~21%) (p. 8). Cite the abstract-level numbers with care.
- **"20-32%" headline arithmetic not shown.** It seems to be 7-19% + 13%, but these use different denominators (% of app resident memory vs % of server memory) (pp. 2, 8). Adding them is loose.
- **"Without any noticeable application performance degradation" (p. 8)** is not backed by fleet-wide performance data; only Web gets a performance study.
- **Single application for all deep experiments** (Web). "most of the conclusions are representative" (p. 8) is asserted.
- **No error bars, no repeats reported**, "often 10s of hosts" is vague (p. 8). Single A/B time series with code-push restarts inside them (Figs. 11, 13).
- **PSI overhead "negligible" with no number** (p. 5).
- **Fig. 12 RPS claim is weaker than the text**: lines mostly overlap.
- **Config A and B values not given** (p. 10), so the tuning study cannot be reproduced. Sensitivity claim "not very sensitive" (p. 7) has no sweep.
- **IO stall attribution is coarse**: any block-IO wait counts as IO pressure, device overload and normal latency are not separated (pp. 5-6). PSI cannot tell *which* file or *why* by itself; the authors had to trace SSD reads to find bytecode (p. 10). This is exactly the gap a kernel trace fills.
- **g-swap is not run as a baseline.** The comparison is against the promotion-rate *metric* on TMO's own hosts, not against Google's system.
- Industry paper: data, apps and fleet are not available, so nothing is independently checkable.
- Small typos ("hypthetical" p. 7, "direclty" p. 10), and "application tax" vs "microservice tax" used for the same thing (p. 8).

## Open questions the paper leaves

- How to pick a PSI threshold per workload or SLO (left as future work, p. 7) — partly. Our blueprints need a decision rule for "memory pressure is the cause"; we could report what PSI-like stall share separates our memory-cap runs from normal runs.
- Can PSI alone say *which* resource cause is behind a slowdown when memory and IO interact (Fig. 13)? — Yes, our kernel traces can split stall time by cause (reclaim vs refault vs swap vs plain IO). This is a real point for our paper.
- How do memory limits (hard `memory.max`) behave vs the stateless `memory.reclaim`? The paper only notes limits can block growth (p. 7). Our `service-memory-cap` fault is a hard limit, so our data shows what that blocking looks like in a trace.
- How much PSI overhead is there? — Not our question.
- Automatic backend choice (p. 11) — no.

## How we can use it

- **Related-work sentence (draft):** "Weiner et al. (2022) introduced Pressure Stall Information (PSI) in the Linux kernel, which measures the share of time tasks stall on CPU, memory or IO, and showed at Meta that it reflects application slowdown better than raw counters such as major faults or swap-in rates. PSI summarises how much time is lost; our blueprints use kernel traces to show where it is lost (direct reclaim, file refaults, swap-ins) and in which service."
- **Method to borrow:**
  - Use PSI's definition of memory stall as the *mechanism* text of the `service-memory-cap` blueprint: memory shortage hurts through (1) direct reclaim on allocation, (2) waiting on refaults of recently evicted file pages, (3) waiting on swap-in (p. 5).
  - Borrow the "some vs full" idea for a decision rule: share of a service's thread time stalled in reclaim/refault/swap (some), and windows where all its threads are stalled (full).
  - Borrow the warning: major faults alone are not proof (start-up, working-set change) (p. 4). Our rule must require reclaim or refault evidence inside the faulting service's cgroup, not just fault counts.
  - Borrow Fig. 13's lesson: a memory cap can show up as **IO** stalls on file refaults (code/bytecode re-read), not as swap. Sock Shop Java services load bytecode/JARs from file cache, so a cap can cause exactly this.
- **Kernel events and signals this implies a `service-memory-cap` blueprint should check** (my mapping from the paper's mechanism to our LTTng profile v5.1 in `dataset/preparation/microservice-lttng-data-collection-scripts/kernel_profile.sh`. The paper itself names no tracepoints):
  - **Direct/memcg reclaim (stall type 1):** `mm_vmscan_memcg_reclaim_begin/end` (cgroup limit reclaim), `mm_vmscan_direct_reclaim_begin/end` (global), `mm_vmscan_lru_shrink_inactive` / `mm_vmscan_lru_shrink_active` (how many pages scanned vs freed), `mm_vmscan_writepage`. Signal: time between begin/end per thread of the capped service, and that it happens in that service's tasks, not others.
  - **Swap-in waits (stall type 3):** kprobes `kp_do_swap_page`, `kp_swap_read_folio`; swap-out `kp_swap_writeout`. Page-fault tracepoints `x86_exceptions_page_fault_*` are in the profile but the module is not built on the VM kernel, so kprobes are the real source.
  - **Refault waits (stall type 2):** `kp_filemap_fault` followed by block IO (`block_rq_issue` / `block_rq_complete`) for the same task; `sched_switch` with the task leaving in D state and the matching `sched_wakeup`. Repeated reads of the same file (JAR, binary) point to refaults. The kernel's own refault decision (shadow entries) has no tracepoint I know of; to be exact, `memory.stat` `workingset_refault_file` / `workingset_refault_anon` is the counter. **I'm not sure** if any LTTng event exposes it.
  - **Block IO stalls caused by memory:** `block_rq_*` from the capped service's threads + D-state time in `sched_switch` (this is what IO PSI counts, pp. 5-6).
  - **End of the road:** `oom_*`, `mark_victim`, `signal_*` (SIGKILL) if the cap is hard and reclaim fails.
  - **Not in the trace, but worth recording as metrics/meta:** `/sys/fs/cgroup/<svc>/memory.pressure` (PSI some/full avg10/avg60/total), `memory.events` (`high`, `max`, `oom`, `oom_kill`), `memory.stat` (`pgmajfault`, `workingset_refault_*`, `pgscan`, `pgsteal`), `memory.current` vs `memory.max`. PSI has no mainline tracepoint as far as I know (**to verify**), so PSI must come from these files or be rebuilt from sched_switch/reclaim events.
  - **Negative control** (from p. 4): a burst of major faults at start-up or after a restart without reclaim events is *not* a memory cap.
- **Compare with our results:** Our blueprint can report "memory-stall share" per service, which is a trace-built version of PSI some. We could check whether it rises under `service-memory-cap` and stays near zero in baselines, mirroring the paper's "low but non-zero" target (p. 6).
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not just read PSI or cgroup memory.events instead of kernel traces?" Answer from this paper: PSI tells that time was lost and on which resource class, but the authors themselves had to trace SSD reads to find the cause (bytecode refaults, p. 10), and IO PSI cannot separate overload from normal latency (pp. 5-6). Kernel traces give per-thread, per-cause attribution. Also: a reviewer could say our memory-cap signal is "just major faults"; this paper gives the reason we must not rely on that (p. 4). No PLAN.md IDs checked (to verify).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to kernel performance analysis: PSI is a kernel-level, per-cgroup "lost work" metric, and the paper says it can "root-cause performance problems or SLO violations" (p. 6). It is the mechanism reference for our `service-memory-cap` blueprint and also useful for CPU-cap blueprints (CPU "full" pressure from cgroup CPU limits, p. 6).
- Expert knowledge encoding: none in the RCA sense. Knowledge is encoded as a fixed control rule (Senpai formula, one global config) chosen by manual tuning. No SOPs, runbooks or LLMs.
- Modality: kernel-derived aggregate metrics (PSI, swap rates, RSS, file cache size) plus app RPS. No raw kernel traces in the main loop; one manual trace of SSD reads (p. 10).
- Evaluation style: production A/B on one app, no repeats, no held-out data. Not a model for our evaluation, but the "same signal means different things on different hardware" point (Fig. 12) is a threat we should mention: our thresholds are calibrated on one VM shape.
- Microservice link: memory tax of sidecars is 7% of server memory (p. 3), relevant only as background.

## To verify

- Proceedings page range for ASPLOS '22 (not printed in the PDF).
- Whether mainline Linux has any PSI tracepoint (I believe not; check `include/trace/events/` in the kernel).
- Whether an LTTng event exposes workingset refault decisions; otherwise rely on `memory.stat`.
- Whether `memory.reclaim` landed in mainline Linux 5.19 (not stated in the paper; my recollection, to verify).
- PLAN.md reviewer-comment IDs this note maps to.

## Terms

- PSI (Pressure Stall Information): a Linux kernel metric that reports the share of time tasks are stalled waiting for CPU, memory or IO, per cgroup or system-wide.
- PSI some: the share of time at least one task in a group is stalled on a resource.
- PSI full: the share of time all non-idle tasks in a group are stalled at once, so no useful work happens.
- Memory offloading: moving rarely used memory pages from DRAM to a cheaper, slower place such as compressed RAM or an SSD.
- Senpai: Meta's userspace controller that reads PSI and asks the kernel to reclaim a bit of a container's memory every few seconds.
- memory.reclaim: a cgroup v2 file that asks the kernel to reclaim a given amount of memory from a cgroup once, without setting a lasting limit.
- Reclaim: the kernel freeing memory pages by dropping file cache, writing dirty pages out, or swapping anonymous pages.
- Direct reclaim: reclaim done by the task that is trying to allocate memory, so that task waits.
- Refault: a fault on a file page that was recently evicted from the page cache, which means the cache was too small for the working set.
- Shadow entry: a small marker the kernel leaves in place of an evicted file page so it can later tell if a new fault is a refault.
- Reuse distance: how many evictions happened between a page leaving memory and being needed again.
- Anonymous memory: memory not backed by a file, such as heap and stack; it can only be moved out by swapping.
- File-backed memory (page cache): memory holding file contents; it can be dropped and re-read from disk.
- zswap: a Linux feature that compresses swapped-out pages and keeps them in RAM instead of writing them to disk.
- Promotion rate: the number of pages swapped back in per second; g-swap uses it as its control target.
- g-swap: the paper's name for Google's large-scale zswap-based far-memory system (Lagar-Cavilla et al., 2019).
- Memory tax: memory used by infrastructure and sidecar services (logging, profiling, proxies) rather than by the application itself.
- Major fault: a page fault that needs IO (disk or swap) to bring the page into memory.
- RSS (resident set size): how much of a process's memory is currently in RAM.
- SSD endurance: the limited total amount of data that can be written to an SSD before it wears out.
