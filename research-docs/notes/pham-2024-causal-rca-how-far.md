# Causal-inference RCA for microservices: how far are we? (Pham, Ha, Zhang, ASE 2024)

## Citation

- **APA:** Pham, L., Ha, H., & Zhang, H. (2024). Root Cause Analysis for Microservices based on Causal Inference: How Far Are We? In *39th IEEE/ACM International Conference on Automated Software Engineering (ASE '24)*, Sacramento, CA, USA. ACM. https://doi.org/10.1145/3691620.3695065
- **In-text:** (Pham et al., 2024)
- **PDF:** `research-docs/papers/claude-recommendations/2024_Root-Cause-Analysis-for-Microservices-based-on-Causal-Inference-How-Fa.pdf`
- **Version:** arXiv preprint 2408.13729v2 (8 Sep 2024), formatted with the ASE '24 header and ACM reference block (p. 1). Proceedings page numbers are not printed; the ACM block only says "13 pages" (p. 1). Page numbers in these notes are the PDF pages 1-13 and may differ from the published version.
- **Cite key:** pham2024causalrca

```bibtex
@inproceedings{pham2024causalrca,
  author    = {Pham, Luan and Ha, Huong and Zhang, Hongyu},
  title     = {Root Cause Analysis for Microservices based on Causal Inference: How Far Are We?},
  booktitle = {39th IEEE/ACM International Conference on Automated Software Engineering (ASE '24)},
  year      = {2024},
  pages     = {},
  publisher = {ACM},
  doi       = {10.1145/3691620.3695065}
}
```

## Why it matters for our paper (2–4 lines)

This is the standard "big comparison" of classic (non-LLM) metric-based RCA methods, run on Sock Shop and Train Ticket, the same two apps we use. Its main lesson: very simple statistical methods (NSigma, BARO) beat most causal-graph methods, and many causal-graph methods are no better than random. For us this decides the classic baselines (NSigma and BARO, via their RCAEval framework), and it is a warning: if a z-score beats our agent on easy resource faults, a reviewer will see it. Use in related work, baseline choice, and threats to validity.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study (benchmark comparison) |
| Data source | 6 synthetic datasets (CIRCA, RCD, CausIL generators) + 4 metric datasets from Sock Shop (2), Online Boutique, Train Ticket (pp. 4-5) |
| Scope (country, system, domain) | Microservice benchmark apps on a 4-node Kubernetes cluster on AWS (p. 4) |
| Period | Not stated (refs retrieved Oct 2023 / Aug 2024, p. 12) |
| Sample size (N, unit) | Synthetic: 100 faulty cases per CIRCA/RCD generator, 10 for CausIL (p. 4; Table 1 says 200 cases incl. fault-free, p. 4). Real: 50 + 125 + 125 + 125 = 425 failure cases (Table 2, p. 4) |
| Main method | Re-run 9 causal discovery methods and 21 RCA methods with default hyperparameters; repeat 10 times (5 for data length) (pp. 5-8) |
| Evaluation (metric, baseline) | Graph: F1, F1-S (skeleton), SHD. RCA: AC@k, Avg@5 at service level. Baseline: "Dummy" random pick (pp. 5-6) |
| Main finding (one line, with number) | Most causal-graph RCA methods score near random; simple NSigma/BARO reach Avg@5 of about 0.9-1.0 on Sock Shop/Online Boutique if failure time is known (Table 5, p. 7) |

## Section-by-section notes

### Abstract
- Evaluates 9 causal discovery methods and 21 RCA methods (p. 1).
- Claims: no method wins everywhere; synthetic-data results do not match real systems; large room for improvement (p. 1).

### 1. Introduction
- Scope is metric-only RCA: build a causal graph from metric time series, then score nodes to rank root causes (Fig. 1, p. 1).
- Cites claims that manual RCA takes "at least several hours" and Amazon downtime costs up to 100 million USD per hour (p. 1). These are second-hand numbers from [19, 22, 28, 57].
- Gap claimed: earlier evaluation (Wu et al. [61]) had 6 methods, no graph-quality check, no recent methods (RCD, CIRCA, CausalRCA, RUN), no hyperparameter or data-length study (p. 2).
- Five findings listed (p. 2): causal discovery fails on large graphs and edge direction; good methods trade off speed or sensitivity; synthetic data misleads; runtime grows with size; longer input helps.

### 2. Causal-inference RCA for microservices
- 2.1 Terms: failure = visible inability to work; fault = its root cause (CPU, workload, network) (p. 2). Problem: given metrics D from t0 to t_rca (after failure time t_F), output the root-cause service (p. 2).
- 2.2 Causal discovery methods: PC, PCMCI, FCI, Granger, NGCD, LiNGAM, GES/fGES, NTLR (p. 3). NTLR is new to RCA, added to test a recent method (p. 3).
- 2.3 Scoring: random walk, PageRank, DFS, hypothesis testing (p. 3).
- 2.4 RCA methods: PC-based family (CloudRanger, Microscope, AutoMap, MicroCause, MS-Rank), AirAlert (FCI), Granger-based, MicroDiag (LiNGAM), MicroCause (PCMCI), CIRCA (call graph + regression test), RCD (Ψ-PC, divide and conquer), CausalRCA (DAG-GNN + PageRank), RUN (neural Granger + PageRank), NSigma (z-score, no graph), ε-Diagnosis (two-sample test, no graph), BARO (median/IQR test, no graph), CausalAI (Salesforce library, PC) (pp. 3-4).
- Note: BARO is the authors' own method [42] (p. 12). The paper does not flag this.

### 3. Study design
- Four RQs: graph quality (RQ1), RCA accuracy (RQ2), efficiency (RQ3), input length (RQ4) (p. 4).
- 3.1.1 Synthetic: CIRCA generator = random DAG + vector auto-regression, fault = noise change for 2 timestamps; RCD generator = discrete values 0-5, fault = changed conditional probability; CausIL = domain-knowledge DAG with regressors trained on real metrics, cannot inject faults (p. 4). 10 DAGs per generator, 10-50 nodes (p. 4).
- 3.1.2 Real: Sock Shop, Online Boutique, Train Ticket on a 4-node AWS Kubernetes cluster; Istio + Prometheus + cAdvisor for resource and service metrics; load generators at 100-200 concurrent users; 5 faults (CPU hog, memory leak, disk IO stress, network delay, packet loss) on 5 services per system (p. 4). Sock Shop 1 is reused data from RCD [28], with only 2 fault types (Table 2, p. 4).
- Table 2 (p. 4): Train Ticket has 212 metrics, 64 services; Sock Shop 2 has 46 metrics, 15 services. Only 5 target services per system.
- 3.2 Metrics: F1 on directed edges, F1-S on skeleton, SHD (missing + extra + reversed edges) (p. 5). AC@k = share of cases where the root cause is in the top k; Avg@k = mean of AC@1..AC@k (p. 5). Root cause is judged at the **service** level, not the metric or fault type (p. 5).
- 3.3 Settings: code reused from original papers or libraries; default hyperparameters for RCA methods; CIRCA's call graph replaced by PC since no call graph was available (p. 5). Authors say they reproduced the original results to check code (p. 5). Machines: 8 CPUs, 16 GB RAM (p. 5).

### 4.1 RQ1: causal graph construction
- 10 repeats, averages reported (p. 5).
- PC best in 7 of 18 cases, FCI in 9 (p. 5).
- F1 (directed) always below F1-S (skeleton): methods find links but get direction wrong (p. 5).
- Best F1 values only 0.1 to 0.54 (p. 5). So even the best graph is about half right.
- Hyperparameter tuning by BIC helps on 10-node graphs but hurts on 50-node: tuned PC and FCI drop 23% and 10% on CIRCA50 (p. 5).

### 4.2 RQ2: RCA effectiveness
- Adds a **Dummy** random baseline; authors say they are the first to use it (p. 6).
- Tests failure-time error: t_Δ = 0 (perfect t_F) and t_Δ = 60 s (p. 6).
- Finding 1: CausalRCA, RCD, CIRCA, NSigma, BARO are best; PC/FCI/Granger/LiNGAM/fGES/NTLR with PageRank or random walk, CausalAI, RUN, MicroCause are about the same as Dummy (p. 6).
- Finding 2: CIRCA and NSigma drop sharply with a 60 s error, worst on Train Ticket; RCD, ε-Diagnosis, BARO are more robust (p. 6).
- Finding 3: synthetic results do not transfer. RCD good on its own generator, bad on CIRCA data; NSigma/BARO the reverse; CausalRCA good on real data, bad on synthetic (pp. 6-7).

### 4.3 RQ3: efficiency
- Causal discovery gets 7 to thousands of times slower from 10 to 50 nodes (p. 7). PC with kernel CI test takes over 1 hour per 10-node case (p. 7). Detailed numbers are in supplementary Table S1, which is not in this PDF (p. 7).
- NSigma and BARO about 0.01 s per case everywhere; RCD next; CausalRCA, MicroCause, RUN, NTLR slowest (Table 6, pp. 7-8).
- Train Ticket (212 metrics) takes minutes to an hour for most graph methods (p. 8).

### 4.4 RQ4: input data length
- Causal discovery: 125 to 4000 points (about 2 to 60 min); RCA: 60 to 600 points (1 to 10 min) (p. 8). This implies 1-second sampling.
- Only 5 repeats because each repeat takes over 400 hours on 8 CPU / 16 GB (p. 8).
- More data helps PC, FCI, ICALiNGAM, fGES (FCI F1 on RCD10: 0.25 to 0.5) (p. 8). Granger and NTLR flat; PCMCI gets worse (p. 8).
- RCA: NSigma, BARO, CIRCA good even with short data if t_F is exact (p. 8). RCD on Online Boutique rises from 0.13 to 0.79 Avg@5, 60 to 600 points (p. 8). CausalRCA on Sock Shop 1 rises 0.62 to 0.93 (p. 9). Longer data helps BARO recover from the 60 s time error, but not NSigma or CIRCA (p. 8).

### 5.1 Pros and cons per method
- Full-graph methods: no better or only slightly better than random on 10-212 nodes (p. 10).
- CIRCA needs a call graph and manual metric mapping; very sensitive to t_F (p. 10).
- RCD: fast, but needs enough data (p. 10).
- NSigma: fastest, very accurate with exact t_F, bad with 1-minute error (p. 10).
- BARO: accurate and robust to t_F with enough data (p. 10).
- CausalRCA: no t_F needed, but slow (p. 10).

### 5.2 Future directions
- Seven items (pp. 10-11): large systems (metric selection, divide and conquer, call graphs or engineer graphs); efficiency; t_F sensitivity; many datasets; better synthetic data; systematic tuning; end-to-end anomaly detection + RCA.
- Note item (1): "hand-crafted graphs from engineers" may help "albeit at a higher cost and risk of error" (p. 10). This is the only place expert knowledge appears.

### 5.3 Threats to validity
- Construct: default hyperparameters for RCA methods; standard metrics (p. 11).
- Internal: reused code, replicated, repeated runs (p. 11).
- External: says "four common faults" (p. 11) though the study uses five elsewhere (p. 4, p. 11). Claims benchmarks are representative because others use them (p. 11).
- Conclusion: five fault types vs 2-3 in prior work (p. 11).

### 6. Related work
- Survey by Soldani and Brogi [50] has no evaluation; Granger evaluations [13, 58] on logs only; Wu et al. [61] six methods, no graph check (p. 11).

### 7. Conclusion and 8. Data availability
- Framework **RCAEval** on GitHub, artifact and datasets on Zenodo (p. 11).

## Tables and figures explained

- **Fig. 1 (p. 1, viewed as image):** pipeline: monitoring metrics + anomaly detection time go into (1) causal graph construction, then (2) root-cause ranking gives a top-5 service list.
- **Fig. 2 (p. 4, viewed):** setup: load generators, fault injector (memory leak, CPU hog) into services, monitoring system, metrics collector inside Kubernetes. Only metrics are collected, no logs, no traces.
- **Table 1 (p. 4):** synthetic datasets: 10 or 50 nodes, 13-125 edges, 200 cases for CIRCA/RCD, 10 for CausIL. RCD data is discrete (0-5), others continuous.
- **Table 2 (p. 4):** real datasets. Only 5 target services and 5 fault types per system; 125 cases each (Sock Shop 1: 50 cases, 2 faults). Reading: 125 = 5 services x 5 faults x 5 repeats is likely, but the paper does not say so (to verify).
- **Table 3 (p. 6, viewed):** graph quality with defaults. Best directed F1 per dataset: 0.49 (CIRCA10, PC), 0.38 (CIRCA50, PC), 0.36 (RCD10, FCI), 0.3 (RCD50, FCI), 0.54 (CausIL10, DirectLiNGAM), 0.31 (CausIL50, FCI). Meaning: on 50 nodes, about 2 of every 3 learned directed edges or missing edges are wrong. SHD jumps from about 13-35 on 10 nodes to 86-1223 on 50 nodes. PCMCI is worst (F1 0.04 on CIRCA50, SHD 986).
- **Table 4 (p. 6):** with BIC tuning. Small gains on 10 nodes (FCI on RCD10: F1 0.36 to 0.49, F1-S 0.59 to 0.87). Losses on 50 nodes (PC on CIRCA50: F1 0.38 to 0.31). PC/FCI out of memory on RCD50; GES, DirectLiNGAM, NTLR excluded for over 1 hour per case.
- **Table 5 (p. 7, viewed; the key table):** Avg@5 for 21 methods on 21 dataset/fault columns.
  - Dummy (random) gives about 0.25 on Online Boutique, 0.33-0.38 on Sock Shop, 0.06-0.08 on Train Ticket. These are the floors. On Sock Shop a random guess already gets about one third, because only 5 services are targets and Avg@5 rewards a top-5 hit.
  - NSigma [t_Δ=0] on Sock Shop 2: 0.98, 0.98, 0.94, 0.98, 0.9; on Train Ticket: 0.81, 0.96, 0.85, 0.61, 0.7. A z-score on each metric nearly solves the small apps.
  - BARO [t_Δ=0] Sock Shop 2: 1, 0.98, 0.94, 0.98, 0.87; Train Ticket 0.90, 0.96, 0.84, 0.77, 0.66. With t_Δ=60 it stays high on Train Ticket (0.81, 0.99, 0.77, 0.82, 0.72).
  - NSigma [t_Δ=60] collapses: Train Ticket 0.03, 0, 0.03, 0.05, 0.12; Sock Shop 2 0.27, 0.22, 0.23, 0.37, 0.5. So a one-minute error in the failure time turns the best method into worse than random on Sock Shop. CIRCA [t_Δ=60] also falls to 0-0.1 on Train Ticket.
  - CausalRCA, the best graph method, gets 0.97/0.98 on Online Boutique CPU/MEM but only 0.11-0.53 on Train Ticket.
  - PC-PR on Sock Shop 2 MEM is 0.47 vs Dummy 0.38: only slightly better than random. Several cells are below Dummy (ICALiNGAM-PR on Sock Shop 2: 0.06, 0.01, 0.01, 0.00, 0.18).
  - Network faults (DELAY, LOSS) and DISK are generally harder than CPU and MEM, e.g. BARO [t_Δ=0] on Online Boutique LOSS 0.67 vs CPU 0.97.
  - Odd pattern I noticed: the random-walk rows for Granger-RW, ICALiNGAM-RW, NTLR-RW have the exact same values on Sock Shop 1 (0.56, 0.54) and Sock Shop 2 (0.48, 0.46, 0.49, 0.45, 0.36), and PC-RW and fGES-RW are almost identical too. FCI-RW gives 0.56 for all five Online Boutique faults and 0 on all Train Ticket faults. This suggests the random-walk scorer returns the same ranking whatever the graph, so these rows may measure the scorer, not the causal method. The paper does not discuss this.
- **Table 6 (p. 8, viewed):** seconds per case. NSigma and BARO 0.01 s everywhere. On Train Ticket: RCD 12.44 s, PC-PR 129.65 s, CausalRCA 1326.34 s, CIRCA 3792.29 s (because CIRCA's graph is built by PC here). RUN takes about 1078 s even on 10-node synthetic data. Meaning: 4-6 orders of magnitude separate the cheap statistical tests from the graph methods.
- **Fig. 3 (p. 9, viewed):** graph quality vs data length (125-4000 points), 6 synthetic sets. FCI rises clearly on RCD10 and RCD50 (F1-S near 0.75 on RCD50 at about 1000 points before results stop). Granger and NTLR flat; PCMCI flat or falling. PC/FCI/NTLR lines on RCD50 are cut short (OOM/time-out).
- **Fig. 4 (p. 9, viewed):** Avg@5 vs data length (60-600 points). On CIRCA10/50 and Sock Shop 1/2, NSigma/BARO/CIRCA [t_Δ=0] lines sit flat near 0.95-1.0 from the shortest window. On Train Ticket, BARO [t_Δ=60] climbs from near 0 at 60 points to about 0.85 at about 480-600 points, while CIRCA [t_Δ=0] starts near 0.2 and jumps to about 0.8 after 180 points. RCD [t_Δ=0] on Online Boutique rises steadily to about 0.8. Most other lines stay at 0.1-0.5. Many lines overlap; I could not separate every line by colour, so I only report the ones the text also describes.

## Key findings to cite (with page numbers)

- Best directed-graph F1 of all causal discovery methods is only 0.1 to 0.54 (p. 5).
- Hyperparameter tuning lowers tuned PC and FCI by 23% and 10% on CIRCA50 (p. 5).
- PC/FCI/Granger/LiNGAM/fGES/NTLR with PageRank or random walk, CausalAI, RUN and MicroCause perform about as well as a random Dummy (p. 6, Table 5 p. 7).
- NSigma [t_Δ=0] reaches Avg@5 of 0.94-0.98 on four of five Sock Shop 2 faults; with a 60 s time error it falls to 0.22-0.5 (Table 5, p. 7).
- On Train Ticket, NSigma falls from 0.61-0.96 to 0-0.12 Avg@5 with a 60 s time error (Table 5, p. 7).
- NSigma and BARO run in 0.01 s per case; CIRCA takes 3792 s and CausalRCA 1326 s on Train Ticket (Table 6, p. 8).
- RCD on Online Boutique: Avg@5 0.13 to 0.79 when input grows from 60 to 600 points (p. 8).
- Each repeat of the data-length study takes over 400 hours on 8 CPU / 16 GB (p. 8).

## Quotable sentences

> "no method stands out in all situations; each method tends to either fall short in effectiveness, efficiency, or shows sensitivity to specific parameters." (p. 1)

> "the performance of root cause analysis methods on synthetic datasets may not accurately reflect their performance in real systems." (p. 1)

> "To the best of our knowledge, we are the first to use Dummy as a baseline and discover this problem." (p. 6)

> "Future works should extensively evaluate RCA methods within integrated anomaly detection and RCA pipelines." (p. 10)

## Methodology weaknesses and things glossed over

- **Author's own method in the comparison.** BARO [42] is by the same three authors (p. 12) and comes out as the most robust method. Not disclosed as a conflict. Its default settings may fit these datasets best.
- **The task is easy for z-scores.** All real faults are resource injections (CPU, memory, disk, delay, loss) on 5 known target services (p. 4). Such a fault moves the target's own metric first. So "which service's metric moved most" almost solves it. That explains why NSigma wins, and it says little about faults whose symptom shows up elsewhere (noisy neighbour, lock contention, upstream slowness).
- **Service-level ground truth only.** Output is a service name, not the fault type or mechanism (p. 5). A method gets full credit without saying "why".
- **Low random floor not discussed.** With 5 target services on Sock Shop, Dummy already scores about 0.33-0.38 Avg@5 (p. 7). Unclear if Dummy picks from all services or the 5 targets.
- **Time-error test is a single point.** Only t_Δ = 0 and 60 s (p. 6). The 60 s choice is borrowed from 1-minute sampling in another work, but their own data seems to be 1-second (60-600 points = 1-10 min, p. 8). So a 60 s shift is 60 samples, which is the whole window at the shortest length. No early shift (t_Δ < 0) tested.
- **No real anomaly detector.** They say end-to-end evaluation is needed (p. 11) but do not do it themselves.
- **Default hyperparameters for RCA methods** (p. 5), while causal discovery methods got BIC tuning. Some methods may be under-tuned.
- **Suspicious identical random-walk rows** in Table 5 (p. 7): see the table notes. Possibly a scorer artefact.
- **Missing results.** RUN, MicroCause, NTLR have "-" on Train Ticket (2-hour limit) (p. 7). So "large-scale is hard" is partly "large-scale was not run".
- **No variance, no significance tests.** Only averages over 10 (or 5) repeats (pp. 5-6, 8). No standard deviations.
- **CIRCA modified.** Its call graph was replaced with a PC graph (p. 5), so CIRCA's real design is not tested.
- **Inconsistency:** "four common faults" (p. 11) vs five fault types (p. 4).
- **Metrics only.** Logs and traces are not used, even though Istio collects them (p. 4). The claim "how far are we" covers only metric-based causal RCA.
- **Cost of 8 CPU / 16 GB** is fixed; no GPU for CausalRCA/RUN neural parts, which may inflate their runtimes (p. 5).

## Open questions the paper leaves

- How do these methods do with a real anomaly detector giving t_F? — Partly: our runs have labelled injection times, so we could test time-error sensitivity, but this is not our main question.
- Do methods work on faults that do not show in the faulty service's own resource metric? — Yes, our dataset has such problems (noisy neighbour, CPU weight, lock/futex, kernel-level). We could show NSigma/BARO fail there while kernel-trace blueprints do not.
- Can RCA say the mechanism, not only the service? — Our blueprints output a root cause plus mechanism and evidence. This is our gap.
- Do results hold on non-benchmark (industry) systems? — We have one anonymised industry case.
- What is the variance across repeats? — Not answered here; we should report it for our own runs.

## How we can use it

- **Related-work sentence (draft):** "Pham et al. (2024) compared 21 metric-based causal RCA methods on Sock Shop, Online Boutique and Train Ticket and found that most causal-graph methods perform close to random, while simple statistical tests such as NSigma and BARO localise the faulty service well when the failure time is known. These methods output a service name from metrics only; they do not explain the mechanism and do not use kernel-level evidence."
- **Method to borrow:**
  - Add a **random (Dummy) baseline** to every table. Reviewers now expect it.
  - Add **NSigma and BARO** as classic baselines, run through the authors' open RCAEval framework (p. 11) on the metric modality of our runs. Cheap (0.01 s per case, p. 8), so no cost problem.
  - Report runtime per case next to accuracy, like Table 6.
  - Test robustness to a wrong failure time (t_Δ shift), since our tools also use a fault window.
- **Compare with our results:** On simple CPU/memory faults in Sock Shop, expect NSigma/BARO near 0.9-1.0 at service level (Table 5, p. 7). Our agent must match this on those families or explain that it answers a harder question (mechanism, not service). On the problem families where the symptom is not on the culprit's own metric, we should show the gap. Note their datasets and ours differ (their Kubernetes on AWS with Istio vs our Docker Compose on GCP), so numbers are not directly comparable.
- **Weakness or reviewer comment of ours it helps fix:** a reviewer will ask "does an LLM agent beat a z-score?" This paper gives the z-score baseline and its known failure mode (time error). It also supports our threat-to-validity text on benchmark apps and synthetic data. PLAN.md ids: to verify.
- **Expert knowledge:** None encoded, except CIRCA's call graph and the note that engineer-made graphs help "at a higher cost and risk of error" (p. 10). Our blueprints are a different kind of encoded knowledge: written procedures, not graphs.
- **Leakage / held-out:** No train/test split, because most methods are unsupervised; defaults are used. No held-out protocol. Our frozen dev/test split is stronger here.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Same apps (Sock Shop, Train Ticket) and similar fault types (CPU hog, memory leak, disk IO, delay, loss) as part of our problem set. So it is the most direct classic-RCA baseline paper for our evaluation.
- Modality: metrics only (Prometheus, cAdvisor, Istio). No kernel traces, no LLM, no agent. It shows the ceiling and limits of metric-only, service-level RCA, which is the gap our kernel-trace blueprints address.
- Finding that failure-time accuracy matters connects to how our tools choose the analysis window in a trace.

## To verify

- Proceedings page range for ASE '24 (not printed in the PDF).
- Whether 125 cases = 5 services x 5 faults x 5 repeats (not stated).
- Whether Dummy picks from all services or only from target services.
- Metric sampling interval (1 s is inferred from p. 8, not stated directly).
- Supplementary Table S1 and Sec. A, C are on GitHub, not in this PDF; not read.
- Our PLAN.md reviewer-comment ids for the "beat a z-score" threat.

## Terms

- Causal inference-based RCA: finding a root cause by first learning a cause-and-effect graph between metrics and then ranking nodes in that graph.
- Causal discovery: learning which variables cause which from data, giving a directed graph.
- PC algorithm: a classic causal discovery method that removes edges using conditional independence tests, then orients them by rules.
- FCI (Fast Causal Inference): a PC-like method that also allows hidden common causes (confounders).
- Granger causality: series A "causes" B if past values of A help predict future values of B.
- LiNGAM: causal discovery that assumes linear relations with non-Gaussian noise and no hidden causes.
- GES / fGES: causal discovery that greedily adds and removes edges to improve a score (BIC); fGES is a faster version.
- PCMCI: a PC variant for time series that handles time-lagged links.
- NTLR (NOTEARS low-rank): a gradient-based causal discovery method that learns the graph by continuous optimisation.
- DAG: directed acyclic graph, a graph with arrows and no loops.
- SHD (Structural Hamming Distance): number of missing, extra and wrongly directed edges versus the true graph; lower is better.
- F1-S (skeleton F1): F1 score on edges ignoring their direction.
- PageRank / random walk scoring: ways to rank graph nodes by how often a walk over the graph ends up there.
- NSigma: a baseline that ranks metrics by z-score (how many standard deviations post-failure values move from pre-failure).
- BARO: the authors' RCA method using median and interquartile range instead of mean and standard deviation, which makes it less sensitive to noise and timing errors.
- RCD: an RCA method that learns small causal graphs on chunks of metrics (divide and conquer) with the Ψ-PC algorithm.
- CIRCA: an RCA method that uses a call-graph-based causal graph and a regression-based hypothesis test.
- CausalRCA: an RCA method that learns a weighted causal graph with a neural network (DAG-GNN) and ranks with PageRank.
- AC@k: share of cases where the true root cause is in the top k answers.
- Avg@k: average of AC@1 to AC@k, one number for overall ranking quality.
- Dummy baseline: a method that picks the root cause at random, used as the floor.
- Failure occurrence time (t_F): the moment the failure starts; many methods need it to split normal and abnormal data.
- BIC (Bayesian Information Criterion): a score that rewards fit and penalises model size, used here to tune hyperparameters.
- RCAEval: the authors' open-source framework that runs these RCA methods on shared datasets.
