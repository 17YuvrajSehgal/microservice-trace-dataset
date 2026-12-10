# RCAEval: a benchmark for microservice RCA with metrics, logs and traces

## Citation

- **APA:** Pham, L., Zhang, H., Ha, H., Salim, F., & Zhang, X. (2025). RCAEval: A Benchmark for Root Cause Analysis of Microservice Systems with Telemetry Data. In *Companion Proceedings of the ACM Web Conference 2025 (WWW Companion '25)*, April 28-May 2, 2025, Sydney, NSW, Australia. ACM, New York, NY, USA, 4 pages. https://doi.org/10.1145/3701716.3715290
- **In-text:** (Pham et al., 2025)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/pham-2024-rcaeval/paper.pdf`
- **Version:** arXiv preprint arXiv:2412.17015v5 [cs.SE], 3 Feb 2025 (p. 1, side margin). It carries the WWW Companion '25 reference block and DOI, so it is probably the camera-ready text. Page numbers here are 1-4 of the PDF; the published page range in the proceedings is not printed and may differ.
- **Cite key:** pham2025rcaeval

```bibtex
@inproceedings{pham2025rcaeval,
  author    = {Pham, Luan and Zhang, Hongyu and Ha, Huong and Salim, Flora and Zhang, Xiuzhen},
  title     = {RCAEval: A Benchmark for Root Cause Analysis of Microservice Systems with Telemetry Data},
  booktitle = {Companion Proceedings of the ACM Web Conference 2025 (WWW Companion '25)},
  year      = {2025},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3701716.3715290}
}
```

## Why it matters for our paper (2-4 lines)

RCAEval is the most used public RCA benchmark for microservices, and it uses two of our apps (Sock Shop, Train Ticket). It gives us the standard non-LLM baselines (BARO, TraceRCA, RCD, CIRCA, PDiagnose ...) and the standard metric (AC@k, Avg@k). Reviewers will ask "why not compare with RCAEval baselines?" Use it in related work (datasets/benchmarks), in the evaluation (baselines and metric), and in threats (their data has no kernel traces, ours does).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Dataset + tool (benchmark), 4-page short paper |
| Data source | Fault injection in 3 open-source microservice apps on Kubernetes; metrics (Prometheus, cAdvisor, Istio), logs (Vector, Loki, Elasticsearch), traces (Jaeger) (p. 3) |
| Scope (country, system, domain) | Online Boutique (12 services, gRPC), Sock Shop (15 services, HTTP), Train Ticket (64 services) (p. 2) |
| Period | Not stated |
| Sample size (N, unit) | 735 failure cases: RE1 375, RE2 270, RE3 90; 11 fault types (p. 2) |
| Main method | Inject one fault in one random service; collect normal then abnormal telemetry; label root-cause service and root-cause indicator (p. 2-3) |
| Evaluation (metric, baseline) | AC@k and Avg@k (p. 4); 15 baselines in the library, 11 run in the paper, only on Train Ticket RE2 (p. 3-4) |
| Main finding (one line, with number) | Best average on TT RE2 is multi-source BARO (AC@1 0.69, Avg@5 0.81) and metric BARO (AC@1 0.67); BARO is perfect on DISK (1.0) but weak on DELAY (AC@1 0.47) (Table 6, p. 4) |

## Section-by-section notes

### Abstract
- Claims no standard RCA benchmark exists with large data and a full evaluation setup (p. 1).
- Offers 3 datasets, 735 failure cases, 3 systems, and 15 reproducible baselines; supports coarse-grained (service) and fine-grained (indicator) RCA (p. 1).

### 1. Introduction
- RCA = use metrics, logs, traces from the failure period to find the root-cause service and root-cause indicator (a specific metric or log line) (p. 1).
- Problems with prior work: studies use 1-2 systems with 2-3 fault types; Eadro uses an "unrealistic load (2-3 requests per second)"; PyRCA is metric-only and synthetic; AIOps 2020 has no logs; their own earlier work (Pham et al., ASE'24) is metric-only (p. 1).
- Table 1 positions RCAEval as the only resource with resource, network and code-level faults plus metrics, logs and traces (p. 1).
- Framework is an upgrade of their ASE'24 metric-only framework, now with trace-based and multi-source RCA (p. 1).
- Released at github.com/phamquiluan/RCAEval (p. 1).

### 2. Background & Related Work
- Defines failure (service cannot do its job) vs fault (underlying cause, e.g. memory leak) (p. 2).
- Says many works use private data (AWS, Oracle) (p. 2).
- Their earlier work showed results on synthetic data do not carry over to real systems (p. 2). This is a useful claim for us: it supports testing on real apps, not toy programs only.

### 3. Datasets
- **RE1** (from ASE'24): 375 cases, 125 per system = 5 fault types x 5 services x 5 repeats. Metrics only (49-212 metrics). Faults CPU, MEM, DISK, DELAY, LOSS (p. 2).
- **RE2** (new): 270 cases, 90 per system = 6 fault types x 5 services x 3 repeats. Metrics (77-327 in text; Table 2 says 77-376), logs 8.6-26.9 million lines, traces 39.6-76.7 million. Adds SOCKET fault (p. 2).
- **RE3** (new): 90 cases, 30 per system, 5 code-level faults F1-F5, metrics 68-322, logs 1.7-2.7 M, traces 4.5-4.7 M (p. 2, Table 2).
- Each case is labelled with root-cause service and root-cause indicator (p. 2).
- What this means: per system and per fault type, RE2 has only 15 cases (5 services x 3 repeats). So one case flips AC@1 by about 0.067. Every AC value in Table 6 is a multiple of ~1/15, which you can see (0.47 = 7/15, 0.93 = 14/15).

### 3.1 Microservice Systems
- Online Boutique (Google, 12 services, gRPC), Sock Shop (Weaveworks, 15 services, HTTP), Train Ticket (64 services, sync and async, "the largest benchmark microservice systems") (p. 2).
- Admits no single system captures real-world diversity (p. 2).

### 3.2 Fault Types
- 11 types: 4 resource, 2 network, 5 code-level (p. 3).
- Resource: stress-ng inside the container: CPU hog, memory leak, disk stress, socket stress. Root-cause indicator = the container resource metric (p. 3).
- Network: tc for delay (DELAY) and packet drop (called DROP here, LOSS elsewhere). Indicator = latency metric, or failed-request metric / error codes (p. 3).
- Code-level: source edits in random services: wrong parameter value (F1), missing parameter (F2), missing function call (F3), wrong return value (F4), missing exception handler (F5), taken from an OpenStack bug study (p. 3). Indicator = stack traces in logs, else error logs or response codes (p. 3).
- Claims to be the first to cover code-level faults for microservice RCA (p. 3).
- Note: these code faults are functional bugs (errors), not performance bugs. Our F_code family is performance code bugs (lock contention, event-loop block, N+1, regex backtrack). Little overlap.

### 3.3 Telemetry Data Collection Process
- Kubernetes; random load 10-200 requests/s across services (p. 3).
- Normal period first, then inject one fault in a random service (p. 3).
- A DevOps engineer with five years of experience helped with deployment, collection and verification (p. 3). No detail on what "verification" checked.

### 3.4 Data Format
- CSV files. Metrics as time series rows; logs as (time, service, message); traces as (time, trace_id, span_id, service, operation, duration, response code) (p. 3, Tables 3-5).
- No kernel or OS-level event data. No per-process or per-thread data beyond container metrics.

### 4. Evaluation Framework
- Python library on PyPI with docs and reproducibility instructions (p. 3).
- Supports coarse-grained (service) and fine-grained (indicator) evaluation (p. 3).

### 4.1 Evaluation Baselines
- Metric-based (9): RUN, CausalRCA, CIRCA, RCD, MicroCause, EasyRCA, MSCRED (causal); BARO, epsilon-Diagnosis (non-causal) (p. 3).
- Trace-based (2): TraceRCA, MicroRank (p. 3).
- Multi-source (4): PDiagnose, multi-source BARO, multi-source RCD, multi-source CIRCA (p. 3).
- Default hyperparameters from the original papers; correctness checked by reproducing original results (p. 3). The multi-source versions of BARO/RCD/CIRCA are the authors' own changes to take log and trace time series (p. 3). PDiagnose is re-implemented because no source code exists (p. 4).

### 4.2 Evaluation Metrics
- AC@k = mean over cases of (number of true root causes in top k) / min(k, number of true root causes) (p. 4). With one root cause per case this is just "is the right service in the top k".
- Avg@k = mean of AC@1 ... AC@k (p. 4). Avg@5 rewards ranking the answer high, not only inside the top 5.
- Both are ranking metrics. They need a ranked list of candidates. They do not score the fault type, mechanism or explanation.

### 5. Preliminary Experiments
- Only Train Ticket, only RE2, only coarse-grained (service-level) results in Table 6 (p. 4). Code-level demo is pushed to GitHub (p. 4).
- Text says "5 metric-based RCA methods (BARO, CausalRCA, CIRCA, MicroCause)" listing four; Table 6 also has RCD. Caption says "eight baselines" but the table has 11 rows (p. 4).
- Text says "CIRCA and RCD obtain the best average Avg@5 score of 0.46 and 0.54" (p. 4). This does not match the table: BARO (0.80, 0.81) and TraceRCA (0.77) are much higher. The sentence likely means something else (maybe CIRCA metric 0.46 and multi-source RCD 0.54), but as printed it is wrong.
- Main message: moderate results, BARO strong on resource faults and weaker on network faults (p. 4).

### 6. Conclusion
- Repeats the claim of being the first comprehensive microservice RCA benchmark (p. 4).
- No future work, no threats-to-validity, no limitations section (4-page format).

### Acknowledgments and References
- ARC Discovery Project funding, AWS credits (p. 4).
- References [6] and [15] are the same ASE'24 paper listed twice (p. 4).

## Tables and figures explained

- **Figure 1 (p. 2):** overview diagram. Datasets (3 apps, 3 fault classes, 3 modalities) feed a preprocessing step and three baseline families; output is a ranked list (e.g. "Service 1-CPU 0.73") and reports for effectiveness (AC@k) and efficiency (runtime). Note: runtime is shown in the figure but no runtime number is reported anywhere in the paper.
- **Figure 2 (p. 3):** collection setup. Load generators hit the front-end on Kubernetes; a fault injector puts CPU hog / memory leak into one service; a data collector gathers metrics, logs, traces. No new result.
- **Table 1 (p. 1):** comparison with PyRCA (synthetic, metrics only), AIOps 2020 (resource+network, metrics+traces), Pham et al. ASE'24 (resource+network, metrics). RCAEval ticks all three modalities. Missing from the comparison: Nezha, Eadro and other multi-modal datasets the paper itself cites, so the "first" claim is narrow.
- **Table 2 (p. 2):** dataset stats (see Section 3 above). Logs and traces volumes are in millions per system; RE3 is about 10 times smaller in traces than RE2.
- **Tables 3-5 (p. 3):** sample rows of the CSVs (metric columns like cart_cpu, cart_mem; log messages; span durations). Format only.
- **Table 6 (p. 4):** Train Ticket RE2, 15 cases per fault column, 90 cases in "AVERAGE".
  - Metric BARO: average AC@1 0.67, AC@3 0.82, Avg@5 0.80. Per fault AC@1: CPU 0.47, MEM 0.93, DISK 1.0, SOCKET 0.6, DELAY 0.47, LOSS 0.53.
  - TraceRCA: average AC@1 0.66, AC@3 0.79, Avg@5 0.77; best on DELAY (AC@1 0.85, the highest DELAY score in the table).
  - Multi-source BARO: average AC@1 0.69, AC@3 0.82, Avg@5 0.81, the best overall. It is almost the same as metric BARO; LOSS goes from 0.53 to 0.67 AC@1, other faults barely change. So logs and traces add very little for BARO here.
  - PDiagnose: AC@1 0.48, Avg@5 0.67; strong on DELAY (0.87) and CPU (0.6).
  - Weak ones: RCD metric AC@1 0.09, multi-source CIRCA 0.06, MicroCause 0.1, MicroRank 0.16, CausalRCA 0.22, CIRCA 0.32.
  - What it means: with about 64 services, a random guess gives AC@1 near 1/64 = 0.016. So even the weak methods beat chance, but the causal-discovery methods are far below a simple change-point method (BARO). Adding modalities naively (multi-source CIRCA 0.06 vs metric CIRCA 0.32) can even hurt. The "AVERAGE" column for MicroRank and TraceRCA does not always equal the mean of the six fault columns (e.g. MicroRank AC@1 values average to about 0.16, fine; check others before quoting derived numbers).
  - Typo: the LOSS column header says "Ag@5" (p. 4).

## Key findings to cite (with page numbers)

- 735 failure cases, 3 systems, 11 fault types (p. 1, p. 2).
- RE2: 270 cases, 6 fault types x 5 services x 3 repeats per system; logs 8.6-26.9 M lines; traces 39.6-76.7 M (p. 2).
- Load 10-200 requests per second; faults injected with stress-ng and tc (p. 3).
- 15 baselines in the framework (p. 3).
- On Train Ticket RE2, multi-source BARO average AC@1 0.69, Avg@5 0.81; metric BARO AC@1 0.67; TraceRCA AC@1 0.66 (Table 6, p. 4).
- BARO DISK AC@1 1.0 vs DELAY AC@1 0.47 (Table 6, p. 4).
- Earlier work found performance on synthetic data often does not reflect real systems (p. 2).

## Quotable sentences

> "there is still no standard benchmark that includes large-scale datasets and a comprehensive evaluation framework" (p. 1)

> "existing studies [8, 10, 13] typically evaluate their methods on only 1-2 systems with 2-3 fault types." (p. 1)

> "To the best of our knowledge, our datasets are the first to cover code-level faults for RCA in microservice systems." (p. 3)

> "Our preliminary results show that there is still ample room for further improvement." (p. 4)

## Methodology weaknesses and things glossed over

- Results only on one system (Train Ticket) and one dataset (RE2); no Sock Shop or Online Boutique numbers, no RE3 numbers, no fine-grained numbers. The paper's own complaint about "1-2 systems" applies to its own evaluation.
- 15 cases per fault cell. One case = 0.067 in AC@1. No confidence intervals, no repeats of the RCA methods, no significance tests.
- Text and table disagree: "best average Avg@5 of 0.46 and 0.54" for CIRCA and RCD vs 0.80-0.81 for BARO in the table; "5 metric-based" lists 4; caption says eight baselines, table shows 11 (p. 4).
- Table 2 metric range (77-376) and text (77-327) disagree for RE2 (p. 2).
- Fault names drift: LOSS vs DROP, SOCK vs SOCKET (p. 3-4).
- Fault injection is synthetic and coarse: stress-ng and tc inside the container. These faults make a loud signal on exactly the metric used as the label (e.g. container CPU), which favours metric change-point methods like BARO. Label and signal are almost the same thing, so "resource faults are easy" may be an artifact of the injection.
- Root-cause indicator labels are defined by rule (resource metric, latency metric, stack trace), not by independent diagnosis. Fine-grained scoring therefore rewards finding the injected metric, not understanding the mechanism.
- No runtime/cost numbers despite Figure 1 listing efficiency.
- "Data verification" by a DevOps engineer is not described: no check that the fault actually took effect per case.
- No train/test split or held-out protocol is discussed. Methods are unsupervised mostly, but any tuned method could overfit to 15 cases.
- Same authors made BARO, the benchmark, and the multi-source versions of BARO/RCD/CIRCA. The baseline that wins is theirs. Not wrong, but worth noting.
- Single fault per case, random service, normal period then fault. No compound faults, no faults that leave app-level telemetry quiet.
- No kernel, OS, or scheduler data at all.

## Open questions the paper leaves

- How do the methods do on Sock Shop and Online Boutique, and on RE3 code-level faults? Our work can partly answer for Sock Shop and Train Ticket, but with our own faults and data, not RE2.
- Do faults that leave metrics, logs and traces quiet (e.g. scheduler, lock, page-cache, DNS problems) defeat these baselines? Our kernel-trace problems target exactly these. Yes, we could answer this if we run BARO-style baselines on our metrics.
- Does adding modalities help, or hurt (multi-source CIRCA got worse)? Our modality ablation (metrics vs kernel trace) speaks to this.
- Can a method say *why* (mechanism), not only *where* (service)? AC@k cannot measure this. Our blueprint verdicts and explanations do.
- What does each RCA method cost to run? Not reported. We report cost.

## How we can use it

- **Related-work sentence (draft):** "RCAEval (Pham et al., 2025) offers 735 labelled failure cases from Online Boutique, Sock Shop and Train Ticket with metrics, logs and traces, and 15 non-LLM RCA baselines scored by AC@k. Its faults are injected with stress-ng, tc and source edits, and none of its data reaches below the container, so problems that appear only in kernel scheduling, locking or I/O events are out of its scope."
- **Method to borrow:**
  - Report AC@1, AC@3, Avg@5 for the service-localisation part of our task, so our numbers sit on the same scale as the field. Our task is also fault-type / mechanism identification, so keep our own verdict accuracy as the main metric and use AC@k as a secondary one.
  - Non-LLM baselines that fit our data: **BARO** (metric, multivariate Bayesian change-point; strongest and simplest, pip-installable via RCAEval), **epsilon-Diagnosis** (simple metric two-sample test, very cheap), **CIRCA** and **RCD** (causal, show the causal family), **TraceRCA** and **MicroRank** (need app spans; we have OTLP spans for Sock Shop Tier-1 services and Train Ticket, to verify coverage), **PDiagnose** (multi-source). BARO and epsilon-Diagnosis are the cheapest to run on our Prometheus metric exports. Note they output a ranked *service* list, not a problem type, so they only compare with the "which service" part of our diagnosis, and they cannot run on the small controlled programs (single process, no service graph).
  - A trivial "rank by biggest metric change" baseline in the spirit of BARO would answer "do you even need an agent?".
- **Compare with our results:**
  - Apps that overlap: Sock Shop and Train Ticket (both theirs and ours). Online Boutique is theirs only. Note their Train Ticket has 64 services; ours is the 67-container fork (to verify counting).
  - Fault types that overlap with ours: CPU hog (our anomaly_cpu, maybe noisy_neighbor), MEM leak (anomaly_mem), DISK stress (anomaly_disk), network DELAY (anomaly_net / net_latency / svc_net), packet LOSS (anomaly_net or svc_net, to verify which of ours uses loss). Our `anomaly_*` families look like they follow the same stress-ng/tc style; check the recipes before saying so. SOCKET stress has no clear match (maybe port_exhaustion / code_conn_churn, different mechanism). Their code-level F1-F5 are functional bugs (wrong params, missing handlers); our F_code family is performance bugs, so almost no overlap.
  - Most of our 79 problems (cgroup caps, cpuset, RT hog, priority inversion, futex locks, fsync storms, DNS delay, MTU blackhole, Nagle, listen overflow, fd/pid limits, security families) have no RCAEval counterpart. That is our gap to claim.
  - Scale: their 735 cases vs our 1079 runs; their 15 cases per fault cell vs our per-problem counts (check runs.csv).
- **Weakness or reviewer comment of ours it helps fix:** reviewer will ask for non-LLM baselines and standard metrics; this paper gives both. It also gives a threat against us: if we only show easy stress-ng-style faults, a reviewer can say BARO already solves them (DISK 1.0, MEM 0.93 AC@1). We should show where metric baselines fail and kernel-trace blueprints succeed. PLAN.md ids: to fill by main agent.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on observability-based RCA: same apps, same task (find the root cause), standard baselines and metrics.
- No kernel tracing: data stops at container metrics, app logs and Jaeger spans. This is the main contrast with our LTTng-based work.
- No LLM or agent, no encoded expert knowledge (no SOPs, runbooks, or blueprints). Methods are statistical/causal rankers. Expert knowledge appears only in the label rules (which metric is the indicator for each fault type), which is a small, implicit version of our blueprint "signal" field.
- Evaluation style differs from ours: no held-out test set, no repeats, no cost. Our frozen dev/test protocol and cost reporting are stronger, which is worth stating.

## To verify

- Published page range in the WWW Companion '25 proceedings (not printed in the arXiv PDF).
- Whether the arXiv v5 text matches the ACM version exactly.
- Exact Train Ticket service count in our fork vs their 64.
- Which of our families use stress-ng / tc in the same way (anomaly_cpu, anomaly_mem, anomaly_disk, anomaly_net) and whether any uses packet loss.
- Whether our metric exports have the per-container resource series that BARO needs.
- Meaning of the p. 4 sentence "CIRCA and RCD obtain the best average Avg@5 score of 0.46 and 0.54"; check the GitHub repo or a later version.

## Terms

- AC@k: share of cases where the true root cause is in the method's top k guesses.
- Avg@k: the mean of AC@1 to AC@k; it rewards putting the right answer near the top.
- Coarse-grained RCA: finding which service is the root cause.
- Fine-grained RCA: finding the exact signal (metric, log line) that shows the root cause.
- Root-cause indicator: the specific metric, log or response code that points at the fault.
- BARO: an RCA method that finds where many metrics change at once with Bayesian online change-point detection, then ranks services.
- Change-point detection: finding the moment a time series changes its behaviour.
- Causal-inference RCA: methods (CIRCA, RCD, RUN, CausalRCA ...) that learn a cause-effect graph between metrics and rank likely causes.
- TraceRCA / MicroRank: RCA methods that use distributed-trace spans to find which service makes requests slow or fail.
- PDiagnose: an RCA method that votes across metrics, logs and traces.
- epsilon-Diagnosis: a simple metric method that compares normal and abnormal windows with a two-sample test.
- stress-ng: a Linux tool that loads CPU, memory, disk or sockets to create resource faults.
- tc (traffic control): a Linux tool to add network delay or packet loss.
- Multi-source RCA: RCA that combines metrics, logs and traces.
- Online Boutique: Google's 12-service gRPC demo shop used as a microservice testbed.
