# MicroRCA: root cause localization of performance issues in microservices

## Citation

- **APA:** Wu, L., Tordsson, J., Elmroth, E., & Kao, O. (2020). MicroRCA: Root cause localization of performance issues in microservices. In *NOMS 2020 - 2020 IEEE/IFIP Network Operations and Management Symposium*. IEEE. (Page range and DOI not printed in the PDF. To verify.)
- **In-text:** (Wu et al., 2020)
- **PDF:** `research-docs/papers/claude-recommendations/MicroRCA_Root_Cause_Localization_of_Performance_Issues_in_Microservices.pdf`
- **Version:** Published version (IEEE Xplore download, NOMS 2020 footer on every page, ISBN line "978-1-7281-4973-8/20/$31.00 © 2020 IEEE" on p. 1). The PDF has no printed proceedings page numbers. Page numbers below are PDF pages 1 to 9.
- **Cite key:** wu2020microrca

First author confirmed: Li Wu (Elastisys and TU Berlin). Year confirmed: 2020 (NOMS 2020 footer and IEEE line, p. 1).

```bibtex
@inproceedings{wu2020microrca,
  author    = {Wu, Li and Tordsson, Johan and Elmroth, Erik and Kao, Odej},
  title     = {{MicroRCA}: Root Cause Localization of Performance Issues in Microservices},
  booktitle = {NOMS 2020 - 2020 IEEE/IFIP Network Operations and Management Symposium},
  year      = {2020},
  publisher = {IEEE},
  pages     = {},
  doi       = {}
}
```

## Why it matters for our paper (2-4 lines)

MicroRCA is one of the classic metric-based, graph-based RCA methods, and it was evaluated on Sock Shop, the same app we use. It gives us a non-LLM baseline and a related-work anchor: it ranks the faulty *service* from metrics with no expert knowledge written down. Our blueprints name the *mechanism* (why), not just the service (where). Use in related work and, possibly, as a baseline in the results comparison.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (system + evaluation) |
| Data source | Own testbed: Sock Shop on Kubernetes on Google Cloud (GCE), Istio + Prometheus + node-exporter metrics every 5 s (p. 5) |
| Scope (country, system, domain) | Container microservices, one benchmark app (Sock Shop, 13 services) (p. 5) |
| Period | Not stated (paper 2020) |
| Sample size (N, unit) | 95 fault cases = 19 fault/service pairs x 5 repeats; each fault lasts 1 minute (pp. 5-6) |
| Main method | BIRCH anomaly detection on response times, then an attributed graph (service + host nodes), Pearson-correlation edge weights, anomaly scores from container metrics, then Personalized PageRank to rank services (pp. 2-5) |
| Evaluation (metric, baseline) | PR@1, PR@3, MAP; baselines Random Selection, MonitorRank, Microscope (p. 6) |
| Main finding (one line, with number) | PR@1 0.89 and MAP 0.97 overall, vs 0.79 / 0.85 for Microscope, the best baseline (Table V, p. 7) |

## Section-by-section notes

### Abstract (p. 1)

- MicroRCA locates root causes "in real time" by correlating app symptoms (response time) with system resource use, "without any application instrumentation" (p. 1).
- Uses an attributed graph for anomaly spread over services and machines.
- Headline: 89% precision and 97% MAP on Sock Shop with injected faults (p. 1). Here "precision" means PR@1: the true faulty service is ranked first.

### I. Introduction (pp. 1-2)

- Four challenges: complex dependencies (Uber 4000 services), very many metrics (Netflix 2 million, Uber 500 million), heterogeneous tech stacks, frequent updates (pp. 1).
- Earlier work needs instrumentation or many metrics. Graph methods based on app metrics rank causes by correlation with the front-end, so they "may fail to identify faulty services that have little or no impact on front-end services" (p. 1). This is the gap they target.
- Their idea: add host nodes and correlate service slowdowns with resource usage, so a quiet back-end service (e.g. payment) can still be found (p. 1).
- Contributions (p. 2): the attributed graph; the correlation-with-resources scoring; evaluation on 95 cases with "13% precision improvement over the baseline methods". Note: 13% is a relative gain over Microscope (0.79 to 0.89), not 13 points.

### II. Related work (p. 2)

- Log-based methods: hard in real time, need the anomaly to show in logs.
- Trace-based methods: need source instrumentation, which they call "a daunting task".
- Metric-based: Seer (deep learning, needs instrumentation), Loud (needs anomaly detection on all metrics, costly), MonitorRank, Microscope, CloudRanger (app metrics only; weak on back-end services that barely affect the front-end).
- No kernel-trace methods are discussed at all.

### III. System overview (pp. 2-3)

- Pipeline (Fig. 1, p. 3): data collection, anomaly detection, attributed graph, anomalous subgraph, faulty service localization.
- Data: app metrics (response time between each pair of services, from a service mesh) and system metrics (container and host resource use) in a time-series DB (p. 2).
- Anomaly detection: BIRCH online clustering on response time. An anomaly is defined as slow response time (p. 3). Few details: no window, feature or parameter given except a threshold later (p. 8).

### IV. Root cause localization (pp. 3-5)

- **A. Graph construction (p. 3).** Service nodes and host nodes. Edge si to sj if si calls sj; edge si to hj if si runs on hj. Built from metrics of a time frame before the anomaly; they "assume all microservices run reliably during this time frame" (p. 3).
- **B. Anomalous subgraph (p. 3).** Anomaly detection runs on each caller-callee response time (each edge). If an edge is anomalous, the *origin* of the edge becomes an anomalous node. Note: in the example of Fig. 2, the anomalous nodes are s2, s3, s4 for edges (s1,s2), (s2,s3), (s2,s4); so "origin" seems to mean the callee, not the caller. The text and the example disagree in wording. Each anomalous node gets rt_a, its average anomalous response time. Neighbours are added.
- **C. Localization (pp. 3-5).** Edge weights by Pearson correlation:
  - anomalous edge: constant alpha in (0,1] (detection confidence);
  - anomalous service to normal service: corr of the two response times;
  - anomalous service to host: max corr between rt_a and host CPU, memory, I/O, network, times the average in-edge weight (Eq. 1, p. 4).
  - Anomaly score (Eq. 3, p. 4): average node weight times max corr between rt_a and the container's own resource metrics. So a service whose slowdown tracks its own CPU or memory scores high.
  - Personalized PageRank (Eq. 4, p. 5) with the anomaly scores as the preference vector, c = 0.15. Edges are reversed first. Host nodes are dropped from the final list (p. 5). So the output is only "which service", never "which resource" or "why".

### V. Experimental evaluation (pp. 5-8)

**A. Setup (pp. 5-6).**
- GCE Kubernetes: 1 master (1 vCPU, 3.75 GB), 4 workers (4 vCPU, 15 GB), 3 workers for services and 1 for data collection; separate workload machine (6 vCPU, 12 GB) (Table I, p. 5). Kubernetes 1.14.1, Istio 1.1.5, Prometheus 2.3.1, node-exporter v0.15.2.
- Sock Shop, 13 services; each limited to 1 vCPU and 1 GB; 1 replica each (p. 5).
- Locust load: 500 users, about 600 queries/s total; per-service rates front-end 200/s, catalogue 300/s, user 50/s, carts 50/s, orders 20/s (Table II, p. 5). Note Table II sums to 620 and shows 100 users each, which is 500 users.
- Metrics every 5 s: pairwise response time; container and host CPU, memory, total sent bytes (p. 5). Note: the method text mentions I/O for hosts (p. 4), but the collected list has no disk I/O.
- Faults (Table III, p. 5): latency 200 ms via tc on 7 services; CPU hog via stress-ng (2 workers at 95%, payment 99%) on 6 services; memory leak via stress-ng (2x1024 MB or 1x2048 MB for carts and orders) on 6 services. Faults are baked into custom Docker images. Each lasts 1 minute, 5 repeats, 95 cases (pp. 5-6).
- Baselines (p. 6): Random Selection; MonitorRank (without its pseudo-anomaly clustering); Microscope (re-implemented). All baselines are fed MicroRCA's own anomaly detection output, because their own detectors "fail to detect anomalies" for quiet services like payment (p. 6).
- Metrics: PR@k (Eq. 5) and MAP (Eq. 6) (p. 6). Eq. 6 as printed sums PR@k over k = 1..N without dividing by N; it must be an average to stay in [0,1]. Likely a typo.

**B. Results (pp. 6-7).**
- All services get MAP 0.8 to 1.0; PR@1 above 0.8 on average except shipping and payment (p. 6). Table IV also shows user latency PR@1 = 0.6, which the text does not mention.
- Reasons given for shipping and payment (p. 6): payment is not compute-heavy, so stress barely changes its response time; both get few requests and call no one; a small detection threshold causes false alarms.

**C. Comparisons (pp. 6-7).**
- MicroRCA beats all baselines overall (Table V). Gains over Microscope are small for CPU hog and memory leak (+3.5% relative PR@1) and large for latency (+34.8%). So almost all of the advantage comes from the latency faults.
- Per service (Fig. 4, p. 8): MonitorRank is good on high-degree nodes (orders) and bad on leaves (payment). Microscope is the reverse. MicroRCA is good on both.
- Sensitivity to detection quality (Fig. 5, p. 8): with detection F1 below 0.4, MicroRCA puts the root cause first in 13 of 18 cases (p. 7). Microscope misses the root cause entirely (rank 10) in some cases.

**D. Discussion (pp. 7-8).**
- Overhead (Table VI, p. 7): data collection 0.6 vCPU and 1511 MB RAM; detection 0.01 s; graph build 3.3 s; localization "0.03" (unit missing, probably s). Authors admit collection overhead is "a little high" (p. 7). Note this is the cost of Istio + Prometheus, not of the algorithm.
- Alpha sensitivity (Fig. 6, p. 8): PR@1 best at alpha = 0.55; PR@3 = 1 for alpha below 0.55; MAP stays above 96%. They choose 0.55.
- Threshold sensitivity (Fig. 7, p. 8): MicroRCA works well for thresholds 0.02 to 0.065; threshold 0.045 used "for all above analysis" (p. 8).

### VI. Conclusions (p. 8)

- Restates 89% precision and 97% MAP; claims better results on both "dominating services with large degrees and leaf services" (p. 8). No limitations section and no threats-to-validity section. The only future work: lighter monitoring tools (p. 7).

### Acknowledgment and references (pp. 8-9)

- EU Horizon 2020 FogGuru project, grant 765452 (p. 8). 31 references; Microscope [12], MonitorRank [13], CloudRanger [11], Loud [10], Seer [9].

## Tables and figures explained

- **Fig. 1 (p. 3), seen as text only.** Pipeline diagram. Shows service nodes with response time and container metrics, host nodes with CPU and memory.
- **Fig. 2 and Algorithm 1 (p. 4), seen as image.** Step-by-step example: anomalous edges (s1,s2), (s2,s3), (s2,s4); s2, s3, s4 shaded as anomalous; final ranking s4, s2, s3. Good worked example of the weighting.
- **Table I-III (p. 5), seen as image.** Testbed, load and fault sizes. The faults are strong: 200 ms added to every packet path, or 2 stress workers at 95% on a 1 vCPU container. These are easy, loud faults.
- **Table IV (p. 6) and Fig. 3 (p. 7), seen as image.** Per service and fault. PR@3 is 1.0 in every cell: the root cause is always in the top 3 of about 7 candidate services. With only about 7 services that can be faulty, random top-3 would already hit often (RS PR@3 = 0.46, Table V). Weak cells: latency on user and shipping (PR@1 0.6), CPU hog on payment (0.6), memory leak on catalogue, shipping, payment (0.8). With 5 repeats per cell, 0.6 means 3 of 5 and 0.8 means 4 of 5. One run changes a cell by 0.2.
- **Table V (p. 7), seen as image.** Overall PR@1: RS 0.21, MonitorRank 0.41, Microscope 0.79, MicroRCA 0.89. In counts over 95 cases, that is about 75 vs 85 correct first picks against Microscope (my arithmetic, assuming equal weighting). The "118%" gain over MonitorRank is relative (0.41 to 0.89). For CPU hog and memory leak, MicroRCA and Microscope differ by 0.03 in PR@1, which is about one case out of 30. That is within noise for 5 repeats. Only the latency gap (0.66 vs 0.89, about 8 of 35 cases) is clear.
- **Fig. 4 (p. 8), seen as image.** Radar plots per service. MicroRCA (red) covers the largest area. But Microscope (green) is equal or slightly higher on PR@1 for user, carts and shipping. Microscope is near 0 on front-end, because it only lists anomalous child nodes. So MicroRCA is not best on every service.
- **Fig. 5 (p. 8), seen as image.** Bubble plots of rank vs detection F1. MicroRCA's bubbles stay at rank 1 to 3 even at F1 around 0.3. MonitorRank spreads to ranks 4 to 7 at low F1. Microscope has several rank-10 (missed) cases at F1 around 0.3 and one at F1 = 1.0. Meaning: MicroRCA is less hurt by false alarms.
- **Fig. 6 (p. 8), seen as image.** PR@1 rises from 0.80 (alpha 0.15) to about 0.89 (alpha 0.55 to 0.65), then falls to about 0.86. PR@2 slides from 0.95 to 0.91. The 0.89 headline is the peak of this curve.
- **Fig. 7 (p. 8), seen as image.** MAP vs detection threshold 0.01 to 0.10. MicroRCA peaks at about 0.97 around 0.04 to 0.05; Microscope about 0.85; MonitorRank about 0.74. The detection F1 itself (dashed) peaks at only about 0.7. So even the best detector setting has many false alarms or misses.
- **Table VI (p. 7), seen as image.** Run time is small (seconds). The monitoring stack costs 0.6 vCPU and 1.5 GB.

## Key findings to cite (with page numbers)

- MicroRCA: PR@1 0.89, PR@3 1.0, MAP 0.97 over 95 Sock Shop fault cases (Table V, p. 7).
- Best baseline Microscope: PR@1 0.79, MAP 0.85; MonitorRank PR@1 0.41; random 0.21 (Table V, p. 7).
- Gain over Microscope is mostly on latency faults: PR@1 0.89 vs 0.66; on CPU hog and memory leak 0.90 vs 0.87 (Table V, p. 7).
- With anomaly detection F1 below 0.4, MicroRCA ranks the root cause first in 13 of 18 faults (p. 7).
- Alpha = 0.55 and detection threshold 0.045 were picked from the same evaluation cases (pp. 7-8).
- Overhead: data collection 0.6 vCPU and 1511 MB RAM; graph construction 3.3 s (Table VI, p. 7).
- Faults: 200 ms latency, CPU hog 2x95%, memory leak 1-2 GB; each 1 minute, 5 repeats (Table III, pp. 5-6).

## Quotable sentences

> "MicroRCA infers root causes in real time by correlating application performance symptoms with corresponding system resource utilization, without any application instrumentation." (p. 1)

> "However, this may fail to identify faulty services that have little or no impact on front-end services." (p. 1)

> "Our method is applicable to any type of anomaly that manifests itself as increased microservice response time." (p. 5)

> "After ranking, we removed the host nodes from the ranked list as MicroRCA is designed to locate faulty services." (p. 5)

> "In practise, as different anomaly detection methods have different performances, we need to tune the anomaly detection confidence(α) according to the anomaly detection module." (p. 7)

## Methodology weaknesses and things glossed over

- **Tuning on the test set.** Alpha = 0.55 (p. 7) and threshold 0.045 (p. 8) were chosen by looking at results on the same 95 cases, and threshold 0.045 is used "for all above analysis". No held-out split. The headline 0.89 is the peak of Fig. 6. A reviewer of our paper would never accept this; our frozen dev/test protocol is the direct contrast.
- **Baselines share MicroRCA's detector and its tuned threshold.** Fair in one way, but the threshold was chosen where all three work well (p. 8). Baselines were re-implemented by the authors; MonitorRank lost a component (p. 6). No code or settings for the re-implementations.
- **Small sample.** 5 repeats per cell; one run moves a cell by 0.2. No confidence intervals, no significance tests. The CPU hog and memory leak gains over Microscope (about one case) are inside noise.
- **Easy, loud faults.** 200 ms latency, 95% CPU stress on a 1 vCPU container, 1 to 2 GB memory stress on a 1 GB-limited container. These are exactly the faults resource correlation is built to catch. No code-level, lock, I/O, network-loss, or config faults. The paper's own scope sentence (p. 5) limits it to faults that raise response time.
- **Fault tools baked into images** (p. 5). Changed images may change behaviour; not discussed.
- **Only "which service", never "why".** Host nodes are dropped (p. 5); the resource that drove the score is not reported. CPU hog vs memory leak vs latency is not separated in the output.
- **Single fault, single root cause per case** (p. 7). No multi-fault cases, no faults on hosts or shared infrastructure, no noisy neighbour (even though the graph is built around co-location).
- **One app, one testbed, short runs.** No second system. Each fault 1 minute with 5 s metrics means about 12 points per correlation, which makes Pearson correlation noisy. Not discussed.
- **Graph built from a "reliable" pre-fault window** (p. 3). Assumes the call graph is fully seen in that window; rarely-called services may be missed.
- **Formula and text slips.** Eq. 6 lacks 1/N; "origin of the edge" vs the Fig. 2 example; Table VI "0.03" without unit; collected metrics list lacks disk I/O but the method mentions I/O.
- **No threats-to-validity or limitations section.** No code link in the paper (to verify whether an artifact was released elsewhere).

## Open questions the paper leaves

- Does it hold on faults that do not move resource metrics (lock contention, deadlock, queue backlog, DNS delay, code bugs)? Our 79 problems include many such; we could answer this directly.
- Does it still work with a held-out split for alpha and threshold? Yes, we could run it under our dev/test protocol.
- Can it tell the fault type, not just the service? Not in its design. Our blueprints give mechanism and evidence.
- How does it scale to Train Ticket (about 40+ services)? We have Train Ticket data.
- How sensitive is it to fault intensity? We have calibrated intensities in the fault catalog.

## How we can use it

- **Related-work sentence (draft):** "Metric-based graph methods such as MicroRCA (Wu et al., 2020) rank the faulty service by correlating response-time anomalies with container and host resource metrics and running Personalized PageRank on an attributed service-host graph. They report which service is faulty but not why, and their parameters are tuned on the evaluation cases."
- **How expert knowledge is encoded:** none written down. Knowledge is built into the graph design (calls + co-location) and the assumption that slow response time correlates with resource use. No SOPs, runbooks or skills. Our blueprints make the diagnosis procedure explicit, per problem, with a decision rule and limits.
- **Data / modality:** metrics only (Istio pairwise response time, container and host CPU, memory, sent bytes at 5 s). No logs, no traces, no kernel data.
- **Can it run on our data as a baseline? Partly, with work.**
  - We have Sock Shop, Prometheus with cAdvisor (container metrics) and node-exporter (host metrics) (see `dataset/DATASET-v2-INVENTORY.md`, `dataset/preparation/CAMPAIGN-ISSUES.md`). That covers the resource side.
  - The main gap: MicroRCA needs response time per caller-callee pair (from Istio). We run Docker Compose, no service mesh. Sock Shop services expose a server-side `request_duration_seconds` histogram (per service, not per caller), and our OTel spans exist only for the instrumented services (front-end, catalogue). So the edges would have to be approximated: per-service latency on a static Sock Shop call graph, or caller-callee latency derived from spans or from kernel network events. This changes the method and should be reported as an adaptation.
  - Host nodes collapse: all our containers run on one VM, so there is one host node. The host part of the graph adds nothing. This is fine but should be stated.
  - Only for Sock Shop problems that raise response time. For the controlled programs (v4) and the partner bare-metal traces there is no service graph, so it does not apply.
  - Output is a service rank, our ground truth is root cause type plus location. We would score it only on the location part (PR@1, PR@3), and say our agent answers more.
  - Easy to implement: the paper gives full equations and Algorithm 1; PageRank via networkx. A few hundred lines. Must fix alpha and threshold on our dev split, not on test.
- **Method to borrow:** PR@k and MAP as location metrics for a service-ranking comparison; the bubble plot of rank vs detection F1 (Fig. 5) is a nice way to show robustness to noisy alarms.
- **Compare with our results:** a fair comparison is "which service" only, on Sock Shop resource faults (CPU cap, memory cap, latency). Expect MicroRCA to do well there. Our case is stronger on faults with no resource signature and on naming the mechanism.
- **Threat a reviewer could raise against us:** "Why not compare with a classic RCA baseline like MicroRCA on the same Sock Shop?" Running it, even in adapted form, closes this. Also: if our agent is only scored on mechanism, a reviewer may ask whether a cheap metric method already finds the service.
- **Weakness or reviewer comment of ours it helps fix:** baseline coverage (no PLAN.md id given in the brief; to map).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Same benchmark (Sock Shop) and same fault style (tc latency, stress-ng CPU and memory) as part of our dataset.
- Metrics-only, no kernel tracing. Its blind spot (faults that barely change response time or resource use, like payment, p. 6) is exactly where kernel traces can show the mechanism (e.g. throttling, scheduler waits, futex waits).
- Not agentic, no LLM. A clean classic baseline for the "where" part of our RCA.

## To verify

- Page range in the NOMS 2020 proceedings and the DOI (not printed in the PDF).
- Whether the authors released code (no link in the paper).
- Which Sock Shop services Istio exposes edges for (the paper lists 7 faulty services, Sock Shop has 13).
- Whether "origin of the edge" means callee (as Fig. 2 suggests) or caller.

## Terms

- Root cause localization: finding which component (here, which service) caused a performance problem.
- Attributed graph: a graph whose nodes and edges carry extra values, here response times, resource metrics and anomaly scores.
- Personalized PageRank: a random-walk ranking where the walker jumps back more often to chosen nodes, so nodes near suspicious ones rank higher.
- Preference vector: the list of weights that says which nodes the PageRank walker jumps back to; here, the anomaly scores.
- BIRCH: a fast clustering algorithm that can work online; used here to flag slow response times.
- Pearson correlation: a number from -1 to 1 that says how closely two time series move together.
- Service mesh (Istio): a layer of proxies next to each service that records calls between services, including response time, without changing the app code.
- PR@k (precision at top k): the share of cases where the true root cause is among the first k ranked answers.
- MAP (mean average precision): an average of PR@k over all k, giving one number for the whole ranking.
- stress-ng: a Linux tool that loads CPU, memory or I/O on purpose, used to inject resource faults.
- tc (traffic control): a Linux tool that can delay or drop network packets, used to inject latency.
- Dominating node vs leaf node: a service that many others call (high degree) vs a service that calls no one.
- Random Selection baseline: picking services in random order until the faulty one is found.
