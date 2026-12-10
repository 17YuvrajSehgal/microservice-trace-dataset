# DeathStarBench: an open-source microservice benchmark suite and its hardware/software implications

## Citation

- **APA:** Gan, Y., Zhang, Y., Cheng, D., Shetty, A., Rathi, P., Katarki, N., Bruno, A., Hu, J., Ritchken, B., Jackson, B., Hu, K., Pancholi, M., He, Y., Clancy, B., Colen, C., Wen, F., Leung, C., Wang, S., Zaruvinsky, L., Espinosa, M., Lin, R., Liu, Z., Padilla, J., & Delimitrou, C. (2019). An open-source benchmark suite for microservices and their hardware-software implications for cloud & edge systems. In *Proceedings of the 2019 Architectural Support for Programming Languages and Operating Systems (ASPLOS'19)* (pp. 3–18). ACM. https://doi.org/10.1145/3297858.3304013
- **In-text:** (Gan et al., 2019)
- **PDF:** `research-docs/papers/claude-recommendations/3297858.3304013.pdf`
- **Version:** Published ACM version (ASPLOS'19, April 13–17, 2019, Providence, RI, USA). Not a preprint.
- **Page convention in these notes:** page numbers are the printed proceedings page numbers (3–18). PDF page = printed page minus 2 (PDF p. 1 = printed p. 3).
- **First author confirmed:** Yu Gan, Cornell University (p. 3). Last author: Christina Delimitrou. 24 authors, all Cornell.
- **Cite key:** gan2019deathstarbench

```bibtex
@inproceedings{gan2019deathstarbench,
  author    = {Gan, Yu and Zhang, Yanqi and Cheng, Dailun and Shetty, Ankitha and Rathi, Priyal and Katarki, Nayan and Bruno, Ariana and Hu, Justin and Ritchken, Brian and Jackson, Brendon and Hu, Kelvin and Pancholi, Meghna and He, Yuan and Clancy, Brett and Colen, Chris and Wen, Fukang and Leung, Catherine and Wang, Siyuan and Zaruvinsky, Leon and Espinosa, Mateo and Lin, Rick and Liu, Zhongling and Padilla, Jake and Delimitrou, Christina},
  title     = {An Open-Source Benchmark Suite for Microservices and Their Hardware-Software Implications for Cloud \& Edge Systems},
  booktitle = {Proceedings of 2019 Architectural Support for Programming Languages and Operating Systems (ASPLOS'19)},
  year      = {2019},
  pages     = {3--18},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3297858.3304013}
}
```

## Why it matters for our paper (2–4 lines)

DeathStarBench (DSB) is the best-known microservice benchmark in the systems community, so a reviewer will ask "why Sock Shop and Train Ticket, not DSB?". The paper helps us answer: DSB's own E-commerce app is built from Sock Shop (p. 6, p. 7), and it cites Train Ticket's paper as related work [86] (p. 5, p. 18). It also gives kernel-level evidence we can cite in the intro/motivation: microservices spend a large share of cycles in the kernel (Fig. 14, p. 11), and CPU utilization misleads when finding the culprit of a QoS violation (Fig. 19–20, p. 13). Uses: intro, related work (benchmarks), threats to validity.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Tool (benchmark suite) + empirical characterization |
| Data source | Their own six apps, run on a local cluster, on Amazon EC2 / AWS Lambda, and a live deployment at Cornell with real users |
| Scope (country, system, domain) | Cloud and edge microservices; hardware, OS/network, cluster management, programming frameworks, tail at scale |
| Period | Not stated (paper 2019) |
| Sample size (N, unit) | 6 end-to-end apps (21–41 unique microservices each, Table 1, p. 6); 20 local servers; 24 drones; 40–200 EC2 instances; Social Network with "165 active daily users on average" (p. 14) |
| Main method | Run apps under load; measure with Intel vTune, RAPL frequency scaling, their own RPC-level distributed tracing, FPGA offload, EC2 vs Lambda |
| Evaluation (metric, baseline) | Tail latency, throughput (QPS), goodput (QPS under QoS), IPC, L1i MPKI, cycle breakdown, cost ($). Baselines: single-tier services (NGINX, memcached, MongoDB, Xapian, Recommender) and Java monolith versions of the same apps |
| Main finding (one line, with number) | Microservices shift time to the network/kernel (Social Network: 36.3% of execution time in network processing vs 5.3–19.8% for single-tier services, p. 5) and make performance less predictable (one bad dependency raises tail latency 10.4×, p. 5) |

## Section-by-section notes

### Abstract (p. 3)
- Cloud services moving from monoliths to "graphs of hundreds of loosely-coupled microservices" (p. 3).
- DSB has a social network, media service, e-commerce site, banking system, and IoT drone-swarm apps (p. 3–4).
- They study architecture, networking and OS, cluster management, application/framework design, and tail-at-scale effects with "hundreds of users" (p. 4).

### 1. Introduction (p. 4–5)
- Motivation: big providers (Amazon, Twitter, Netflix, Apple, eBay) use microservices; Netflix had "more than 200 unique microservices" by end of 2016 (p. 4).
- Claimed benefits: composable design, language heterogeneity, and simpler debugging since "bugs can be isolated in specific tiers" (p. 4). Note: the rest of the paper actually shows the opposite for performance bugs (cascading, misleading utilization).
- They built their own distributed tracing, "similar to Dapper and Zipkin", at RPC granularity (p. 4).
- Fig. 3 (p. 5): network share of execution time. NGINX 5.3%, memcached 19.8%, MongoDB 13.6%, Social Network 36.3%. End-to-end latency 1293 µs, 186 µs, 383 µs, 3827 µs.
- Headline claims: FPGA RPC offload improves network performance "by 10-60×" (p. 5); mismanaging one dependency hurts tail latency "by 10.4× for the Social Network" (p. 5); one slow server can degrade end-to-end latency "by several orders of magnitude" (p. 5).
- Note: the intro says 10-60× but Section 5 says 10-68× (p. 12). Small inconsistency.
- The 10.4× number appears in the intro but I could not find where it is measured in Section 6. It is not tied to a figure.

### 2. Related Work (p. 5–6)
- Earlier suites (CloudSuite, TailBench, Sirius, BigDataBench) are single-tier or 2–3 tiers. The authors say studying microservices with them "leads to fundamentally different conclusions altogether" (p. 5).
- Closest work: µSuite [78] (system call, context switch, OS overheads), Ueda et al. [79], and Zhou et al. [86] "Benchmarking Microservice Systems for Software Engineering Research" (ICSE'18 companion) which is the Train Ticket paper (reference list p. 18). DSB says its difference is "large-scale applications with tens of unique microservices" (p. 6).
- They do not compare against Train Ticket in any experiment.

### 3. The DeathStarBench Suite (p. 6–9)
**3.1 Design principles (p. 6).** Representativeness (NGINX, memcached, MongoDB, RabbitMQ, MySQL, "and the Sockshop microservices by Weave"), end-to-end operation, heterogeneity of languages, modularity (Conway's Law), reconfigurability. "Unless otherwise noted, all microservices run in Docker containers" (p. 6).

**Table 1 (p. 6).** Lines of code and microservice count per app (see table section below).

**3.2 Social Network (p. 6–7).** Broadcast-style network. nginx load balancer, php-fpm, then Apache Thrift RPCs downstream. memcached caches, MongoDB stores. Includes ML ads/recommender, Xapian search. Deployed at Cornell to "several hundred users" (p. 7).

**3.3 Media Service (p. 7).** Movie browsing, review, rent, stream. nginx-hls for streaming, NFS for movie files, sharded MySQL for movie info.

**3.4 E-Commerce (p. 7).** "The design draws inspiration, and uses several components of the open-source Sockshop application" (p. 7). Front-end node.js, catalogue in Go, cart in Java, orders, shipping, payment, invoice, QueueMaster. This matches Sock Shop's services closely. DSB adds recommender, wishlist, discounts, search, ads (Fig. 6, p. 8).

**3.5 Banking (p. 7–8).** node.js front-end, mostly Java and Javascript services, memcached + MongoDB + a relational BankInfoDB.

**3.6 Swarm Coordination (p. 8–9).** Drone swarm. Two versions: compute on the drones (Swarm Edge) or on the cloud (Swarm Cloud). 24 Parrot AR2.0 drones and a 20-server 40-core cluster (p. 8–9).

**3.7 Methodological challenges (p. 9).** "one cannot simply rely on the client to report performance" (p. 9). Finding the culprit of a QoS violation "typically happens through distributed tracing". Their tracer timestamps RPCs on arrival and departure, collects them with a Zipkin-like collector into Cassandra. They also split network processing from app computation "using a similar methodology to [58]" (Li et al., Tales of the Tail). Tracing overhead "less than 0.1% on end-to-end latency in all cases" (p. 9). No details of how the overhead was measured.

**3.8 Provisioning and query diversity (p. 9).** They upsize saturated services until "all tiers saturate at about the same load". This is a manual tuning step and the final resource ratios are not given. E-commerce: placing an order takes "1-2 orders of magnitude longer than browsing" (p. 9). Swarm: cloud gives "7.8x higher throughput for the same tail latency, or 20x lower latency for the same throughput" at high load (p. 9).

### 4. Architectural Implications (p. 9–11)
- Setup: 20 two-socket 40-core Xeon servers (E5-2699 v4 and E5-2660 v3), 128–256 GB RAM, 10 GbE, Ubuntu 16.04, power management and turbo off (p. 9).
- Cycle breakdown with Intel vTune (Fig. 10, p. 9). Most cycles are front-end stalls. Only "21% on average for Social Network" of cycles commit instructions (p. 10).
- I-cache (Fig. 11, p. 10). Small microservices have low L1i MPKI. nginx, memcached, MongoDB and the monoliths stay high. "Most L1i misses, especially in the Social Network happen in the kernel, and are caused by Thrift" (p. 10). LLC and D-TLB misses lower than classic cloud apps.
- Brawny vs wimpy cores (Fig. 12, 13, p. 10–11). RAPL frequency scaling: microservice apps "are much more sensitive to poor single-thread performance than traditional cloud applications" (p. 11). Social Network and E-commerce most sensitive; Swarm least (network-bound). Cavium ThunderX saturates much earlier than Xeon, and Xeon at 1.8 GHz still beats ThunderX (p. 11).

### 5. OS & Networking Implications (p. 11–12)
- Fig. 14 (p. 11): cycles and instructions split into kernel, user, libraries. "a large fraction of execution is at kernel mode", especially Social Network and Media Service, "skewed by the use of memcached ... and the high network traffic" (p. 11). Libraries (libc, libgcc, libstdc, libpthread) take an almost equal share.
- Kernel time goes to handling interrupts, TCP packets, and waking and scheduling idle interactive services (p. 11, citing [57]).
- Fig. 15 (p. 12): at low load, RPC processing is 5–75% of execution time per Social Network microservice and 18% of end-to-end tail latency (p. 11). At high load network processing grows because "long queues build up in the NICs"; Social Network tail latency rises 3.2× (p. 11–12). Holds for both RPC and HTTP apps.
- FPGA offload of the whole TCP stack (Virtex 7, bump-in-the-wire, Fig. 16, p. 12): network processing latency 10–68× faster, end-to-end tail latency improves "by 43% and up to 2.2x" (p. 12).

### 6. Cluster Management Implications (p. 12–13)
- Backpressure (Fig. 17, p. 12). Case A: nginx saturates, autoscaling at t = 14 s and 35 s fixes it. Case B: with HTTP/1 one outstanding request per connection, so a slow memcached makes nginx look saturated. A utilization-based autoscaler would scale out nginx, which "is busy waiting and appears saturated"; this can make it worse (p. 12).
- Fig. 18 (p. 12): dependency graphs of Netflix, Twitter, Amazon, and DSB Social Network.
- Fig. 19 (p. 13): cascading QoS violations. Back-end hotspot propagates up to the front-end. "Utilization in this case can be misleading" (p. 13). Some services have high utilization and no QoS violation; others have low utilization but are slow because they wait on a blocking call to a saturated tier.
- Fig. 20 (p. 13): after QoS violation detection, the monolith recovers in about 50 s, microservices take about 250 s (read from the figure, approximate). Reason: the autoscaler upsizes the most utilized services, which "are not necessarily the culprits of a QoS violation" (p. 13).

### 7. Application & Programming Framework Implications (p. 13–14)
- Per-microservice latency from their tracer, "confirm[ed] with Intel's vTune" (p. 13). Low load: nginx dominates; MongoDB is 8.5% (Social Network) and 10.3% (Media) of end-to-end latency. High load: back-end databases and services like writeGraph dominate (p. 13).
- E-commerce: orders, catalogue, payment take most latency; queueMaster is slow because it serializes orders with synchronization (p. 13). Banking: payments and authentication.
- Bottlenecks "change with load" (p. 14).
- Serverless (Fig. 21, p. 14): EC2 (20–64 m5.12xlarge instances) vs AWS Lambda with S3 or with in-memory state on four extra EC2 instances. Each run 10 minutes. Lambda is slower and more variable but costs about an order of magnitude less (e.g., Social Network $28.8 EC2 vs $2.85 Lambda-S3 vs $3.93 Lambda-mem, Fig. 21). Under a compressed diurnal load, Lambda scales faster than an EC2 autoscaler with a 70% utilization threshold (p. 14).

### 8. Tail At Scale Implications (p. 14–15)
- Social Network on 40–200 c5.18xlarge EC2 instances, real user traffic, "165 active daily users on average" (p. 14–15).
- Fig. 22a (p. 15): at t = 260 s, composePost and readPost saturate "due to a switch routing misconfiguration that overloaded one instance of each microservice". A second wave at t > 500 s. Fixed with rate limiting, which drops requests. This is a real, unplanned fault.
- Request skew (Fig. 22b): real traffic has ~5% of users making >30% of requests. When fewer than 20% of users generate most requests, goodput is almost zero (p. 15).
- Slow servers (Fig. 22c): slowed by aggressive power management. For >100 instances, 1% slow servers make goodput almost zero. Monolith is more robust because a slow server only hurts its own copy (p. 15).

### 9. Conclusions and Release (p. 15)
- Released at http://microservices.ece.cornell.edu "under a GPL licence" (p. 15). No future-work section beyond hoping for more research.

### Acknowledgements and References (p. 15–18)
- Funded by NSF, Facebook, and cloud credit donations (p. 15). References include Sock Shop [16] and Train Ticket paper [86].

## Tables and figures explained

All result figures (Fig. 3, 9–22) and Table 1 were viewed as page images. Architecture diagrams (Fig. 4–8) were read from the extracted text only; they carry no results.

- **Table 1 (p. 6).** Unique microservices: Social Network 36, Movie Reviewing 38, E-commerce 41, Banking 34, Swarm Cloud 25, Swarm Edge 21. New hand-written code is 11k–16k LoC per app; Thrift auto-generated code is much larger (e.g., 52,863 LoC for Social Network). Meaning: most new code is glue for RPC, the business logic is thin. **Error:** the Banking and Swarm Edge rows have the same Total LoC (13,876), same handwritten LoC (4,757) and the same language breakdown. This looks like a copy-paste mistake in the table.
- **Fig. 3 (p. 5).** Network share rises from 5.3–19.8% for single-tier services to 36.3% for Social Network. So in a microservice app, about one third of time is spent moving requests, mostly in the kernel network stack.
- **Fig. 9 (p. 9).** Swarm tail latency (log scale, ms) vs QPS. Edge saturates at about 30 QPS, cloud at 50–80 QPS. 7.8× throughput at same tail, 20× lower latency at same throughput (p. 9).
- **Fig. 10 (p. 9).** Cycle breakdown (front-end, bad speculation, back-end, retiring) and IPC per service. Social Network IPC is mostly 0.4–0.7. E-commerce varies; Search and qMaster reach about 1.2. Retiring averages 21% in Social Network. Meaning: CPUs mostly wait.
- **Fig. 11 (p. 10).** L1i MPKI: most microservices 5–25, memcached/mongodb about 35–45, monoliths about 70. So small services fit the i-cache, but the kernel (Thrift networking) still causes misses.
- **Fig. 12 (p. 10).** Heatmaps of tail latency normalized to QoS over QPS × frequency. Yellow means QoS violated. The microservice apps (bottom row) turn yellow at higher frequencies and lower loads than single-tier apps. Meaning: per-tier latency budgets are tight, so a CPU slowdown on any tier shows at the end.
- **Fig. 13 (p. 11).** Saturation throughput on Xeon, Xeon@1.8 GHz, ThunderX. ThunderX saturates earliest for all apps. Values read from the plot are rough; exact numbers not given in text.
- **Fig. 14 (p. 11).** OS share of cycles roughly 35–40% for Social Network and Media, roughly 20% for Swarm (read from the plot, approximate). Libraries take a similar share. Meaning: a large part of time is invisible to app-level traces and visible only to kernel/system tools.
- **Fig. 15 (p. 12).** (a) Per-service tail latency split into app vs TCP. End-to-end Social Network tail is about 4 ms at low load and grows mostly via TCP time at high load (3.2×, p. 12). Monolith shown for contrast. (b) Network share at low vs high load per app: Social Network about 20% to 55%, Swarm Cloud about 30% to 60% (approximate from figure).
- **Fig. 16 (p. 12).** Speedup over native TCP on a log scale: network processing 10–68×, end-to-end 1.43–2.2×. End-to-end gain is much smaller because network is only part of latency.
- **Fig. 17 (p. 12).** Two-tier nginx/memcached timelines. Case B shows nginx tail rising to about 10 ms while memcached stays low. The visible victim is not the cause.
- **Fig. 19 (p. 13).** Heatmaps (log colour scale) of per-service latency increase and CPU utilization over 300 s. The latency pattern spreads from back-end to front-end; utilization pattern does not match it.
- **Fig. 20 (p. 13).** Tail latency over time, monolith vs microservices, from QoS detection. Microservices stay above 10^2 ms for much longer. Approximate, read from figure.
- **Fig. 21 (p. 14).** Box plots (25–75 percentile box, 5–95 whiskers) of tail latency and cost per app for EC2, Lambda-S3, Lambda-mem. Bottom: compressed diurnal load (0 to ~400 QPS); EC2 has a latency spike when load jumps around t ≈ 130 s, Lambda stays flatter.
- **Fig. 22 (p. 15).** (a) Cascading hotspots in the 100-instance deployment from a routing misconfiguration. (b) Goodput falls steeply with skew; at skew 20% goodput is already about 0.35 of max (read from figure). (c) Goodput vs % slow servers for micro and mono at 40/100/200 instances; micro collapses near 1%.

## Key findings to cite (with page numbers)

- Social Network spends 36.3% of execution time on network processing vs 5.3% (NGINX), 19.8% (memcached), 13.6% (MongoDB) (p. 5).
- "a large fraction of execution is at kernel mode" for all DSB apps, especially Social Network and Media Service (p. 11).
- "Most L1i misses, especially in the Social Network happen in the kernel, and are caused by Thrift" (p. 10).
- Only 21% of cycles retire instructions on average in Social Network (p. 10).
- At high load, Social Network end-to-end tail latency grows 3.2× due to network queues in NICs (p. 11–12).
- High CPU utilization does not identify the culprit of a QoS violation; low-utilization services can be slow because they wait on a blocking call (p. 13).
- With >100 instances, 1% slow servers drive goodput near zero (p. 15).
- Tracing overhead claimed "less than 0.1% on end-to-end latency in all cases" (p. 9).
- DSB E-commerce "uses several components of the open-source Sockshop application" (p. 7).

## Quotable sentences

> "A major challenge with microservices is that one cannot simply rely on the client to report performance, as with traditional client-server applications." (p. 9)

> "Resolving performance issues requires determining which microservice(s) is the culprit of a QoS violation, which typically happens through distributed tracing." (p. 9)

> "Utilization in this case can be misleading." (p. 13)

> "services with the highest utilization are not necessarily the culprits of a QoS violation" (p. 13)

> "The design draws inspiration, and uses several components of the open-source Sockshop application." (p. 7)

## Methodology weaknesses and things glossed over

- **No repeats or variance for most results.** Only Fig. 21 shows a spread (box plots). Other numbers look like single runs. We cannot tell how stable 36.3% or 3.2× are.
- **Tracing overhead claim has no method.** "<0.1% in all cases" (p. 9) is stated without load level, number of runs, or a table.
- **The 10.4× number in the intro (p. 5) is not shown in Section 6.** No figure gives it.
- **Intro vs body mismatch:** 10-60× (p. 5) vs 10-68× (p. 12).
- **Table 1 error:** Banking and Swarm Edge rows are identical in LoC and language mix (p. 6).
- **Manual provisioning** (p. 9) to balance tiers is not documented. Results depend on these resource ratios, so others cannot reproduce them exactly.
- **Kernel analysis is coarse.** OS share comes from vTune cycle counts (Fig. 14). No syscall, scheduler, softirq or wait-time breakdown. "Kernel" is one bar. They say why kernel time is high by citing [57], not by measuring it.
- **No fault labels, no RCA ground truth.** The faults are load spikes, frequency drops, skew, one accidental routing misconfiguration. Nothing is a labelled dataset for root-cause evaluation.
- **Monolith baselines are their own Java rewrites** (p. 10), so microservice vs monolith comparisons mix architecture with implementation quality.
- **Old platform:** Ubuntu 16.04, 2019 kernels, HTTP/1 for some paths. The HTTP/1 backpressure case (Fig. 17) is partly an HTTP/1 artifact, as they admit (p. 12–13).
- **Live deployment** of "165 active daily users" (p. 14) is small. "Hundreds of users" is a modest scale for "tail at scale".
- **Swarm and Banking** are described but most deep analysis (Fig. 10, 11, 15a, 19, 20, 22) is only Social Network and E-commerce.

## Open questions the paper leaves

- What exactly happens inside the kernel share (scheduler waits, softirq, syscalls, futex) per microservice? Our LTTng kernel traces can answer this for Sock Shop and Train Ticket.
- How can the true culprit of a QoS violation be found when utilization misleads? This is RCA. Our blueprints use off-CPU and wait-based kernel signals, which directly target this gap.
- Does the backpressure pattern (victim looks saturated, cause does not) show up in kernel traces as a wait chain? Our data could show it (e.g., blocked threads in the front-end waiting on sockets to a slow back-end).
- Do these findings hold on modern kernels, HTTP/2, gRPC and Kubernetes? Not answered here; our VM uses kernel 7.0 and Docker, so we can only partly speak to it.

## How we can use it

- **Related-work sentence (draft):** "DeathStarBench (Gan et al., 2019) provides large microservice applications and shows that microservices spend a large share of cycles in the kernel and that CPU utilization often fails to point at the culprit of a QoS violation. It characterizes performance but provides no labelled faults or root-cause ground truth. We instead use Sock Shop, whose components DeathStarBench's own E-commerce app reuses, and Train Ticket, and collect labelled kernel traces for root-cause analysis."
- **Why Sock Shop / Train Ticket instead of DSB (defensible points from this paper):**
  - DSB E-commerce is built from Sock Shop components (p. 7), so Sock Shop is the upstream of one DSB app, not a weaker substitute.
  - DSB itself cites the Train Ticket paper as benchmark work for SE research (p. 5, ref [86] p. 18). Train Ticket is aimed at the SE community (our venue).
  - DSB's analyses are characterization, not RCA; the paper gives no fault catalog. Our choice is driven by labelled fault injection, which needs restart-free fault toggling and our existing collection rig.
  - Language mix: Sock Shop (Go, Java, node.js) and Train Ticket (Java) cover managed runtimes, while DSB Social Network is heavy in C/C++ Thrift (Table 1, p. 6). This changes kernel behaviour (GC threads, JIT, futex patterns). We should state this as a scope choice, not a claim of superiority.
- **Method to borrow:** their split of time into app vs network processing (Fig. 15) and kernel vs user vs libraries (Fig. 14). We can compute the same splits from LTTng (syscall + softirq + scheduler states) as a descriptive table for our dataset.
- **Compare with our results:** check whether our Sock Shop runs also show a large kernel share and network-processing share; if yes, cite DSB as consistent. Their "utilization misleads" (Fig. 19–20) supports our blueprints that look at wait/blocked time rather than CPU busy time.
- **Weakness or reviewer comment of ours it helps fix:** reviewer threat "results only on toy apps; why not DeathStarBench?" (no PLAN.md id known; to map). Also a threat: "DSB shows bottlenecks change with load" (p. 14), so a reviewer may ask whether our blueprints were tested across load levels.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct motivation for kernel-level data: large kernel share of cycles (Fig. 14, p. 11), kernel-side L1i misses from Thrift (p. 10), TCP/NIC queueing dominating tail at high load (p. 11–12). App-level distributed tracing alone does not see these.
- RCA motivation: "determining which microservice(s) is the culprit of a QoS violation" (p. 9) is exactly our task. Their observation that utilization misleads and that slow services can be waiting on a blocked call (p. 13) maps onto kernel off-CPU / sched_switch wait analysis.
- Their tracer is RPC-level only (p. 9). Our work adds the kernel layer and an LLM agent with written blueprints. DSB has no encoded expert knowledge, no runbooks, no agent. No link to agentic AI.
- Their fault-like scenarios (slow servers via power management, request skew, routing misconfiguration, backpressure) resemble our families (CPU frequency / cpu cap, noisy neighbor, network delay). Useful as prior evidence that these faults matter.

## To verify

- Pages 3–18 are taken from the printed page numbers in the PDF footer; confirm against the ACM DL record.
- The booktitle string is copied from the ACM Reference Format on p. 3; ACM DL may list it as "Proceedings of the Twenty-Fourth International Conference on Architectural Support for Programming Languages and Operating Systems". Check before final bibliography.
- Which DSB apps are actually in the public GitHub release today (the paper does not say; my understanding is that not all six were released, but I am not sure). Matters if we argue DSB lacks an e-commerce app.
- Where the 10.4× figure (p. 5) is measured.
- Whether DSB Social Network is commonly used in later RCA papers (would strengthen the reviewer threat); not in this paper.

## Terms

- Microservice: a small, single-purpose service that runs as its own process and talks to others over the network.
- Monolith: an application where all features run in one binary.
- QoS (quality of service): a target the service must meet, here usually a tail-latency limit.
- Tail latency: latency of the slowest requests, such as the 99th percentile.
- Goodput: throughput counted only for requests that meet the QoS target.
- Backpressure: a slow downstream service makes queues build up in the services that call it, so they look overloaded too.
- Cascading QoS violation: a hotspot in one tier spreading to the tiers that depend on it.
- RPC (remote procedure call): a call to a function in another process over the network.
- Apache Thrift: a framework that generates RPC code for many languages.
- IPC (instructions per cycle): how many instructions a CPU core finishes per clock cycle; low means the core is mostly waiting.
- MPKI (misses per kilo-instruction): cache misses per 1000 instructions.
- L1i cache: the small, fastest cache that holds instructions.
- Front-end stall: CPU cycles lost because the core cannot fetch or decode instructions fast enough.
- RAPL: an Intel interface used to cap power and frequency of a CPU.
- Brawny vs wimpy cores: fast, power-hungry cores vs slow, low-power cores.
- Bump-in-the-wire FPGA: an FPGA placed between the NIC and the switch that processes network traffic on the way.
- Autoscaler: a system that adds or removes instances based on a metric such as CPU utilization.
- Serverless (FaaS): running short functions on demand, billed per request, with no long-running server to manage.
- Request skew: a few users sending a large share of all requests.
- vTune: Intel's profiler for CPU cycle and cache analysis.
