# ASFC: Autonomous selection of fault classification models for diagnosing microservices

## Citation

- **APA:** Song, Y., Xin, R., Chen, P., Zhang, R., Chen, J., & Zhao, Z. (2024). Autonomous selection of the fault classification models for diagnosing microservice applications. *Future Generation Computer Systems*, 153, 326–339. https://doi.org/10.1016/j.future.2023.12.005
- **In-text:** (Song et al., 2024)
- **PDF:** `research-docs/papers/blueprint-references/prof-recommendation/3ASFC.pdf`
- **Version:** Published journal version (Elsevier FGCS, available online 12 December 2023; received 24 July 2023, revised 3 December 2023, accepted 9 December 2023) (p. 1). Page numbers below are PDF pages 1-14; the journal pages are 326-339 (PDF p. 1 = journal p. 326).
- **Cite key:** song2024asfc
- First author confirmed: Yujia Song. Song and Ruyue Xin are marked as equal co-first authors (p. 1, footnote 1). Year: volume 153 is 2024 (p. 1).

```bibtex
@article{song2024asfc,
  author  = {Song, Yujia and Xin, Ruyue and Chen, Peng and Zhang, Rui and Chen, Juan and Zhao, Zhiming},
  title   = {Autonomous selection of the fault classification models for diagnosing microservice applications},
  journal = {Future Generation Computer Systems},
  year    = {2024},
  volume  = {153},
  number  = {},
  pages   = {326--339},
  doi     = {10.1016/j.future.2023.12.005}
}
```

## Why it matters for our paper (2–4 lines)

It is a non-LLM, metrics-only pipeline that (1) picks the best specialised detector per fault type from a pool, then (2) localises the faulty service. It runs on the **same two apps we use (Sock Shop, Train Ticket)** and the same basic faults (CPU hog, memory leak, network delay/loss). Use it in related work as the "classic ML: library of detectors + automatic selection" counterpart to our "library of blueprints + selector", and as an example of the label-leakage and tiny-sample problems our frozen protocol avoids.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (ML pipeline: fault-type classification + root-cause service ranking) |
| Data source | Own Sock Shop runs (Prometheus metrics every 5 s) and the public Eadro Train-Ticket dataset (p. 6) |
| Scope (country, system, domain) | Microservice benchmarks on Kubernetes; cloud operations / AIOps |
| Period | Not stated. Paper received July 2023 (p. 1) |
| Sample size (N, unit) | 7 Sock Shop services and 6 Train-Ticket services, each treated as a "dataset" (p. 6, 7). 3 fault types per app. Each fault repeated "at least five times" on Sock Shop (p. 6); 50 instances of each fault in the Train-Ticket test sets (p. 6). RCA: 7 cases per fault on Sock Shop and 6 on Train-Ticket (inferred from PR values being multiples of 1/7 and 1/6, Tables 3-4, p. 10-11) |
| Main method | Pick best of 8 unsupervised deep anomaly detectors per fault type; cascade them in F1 order; then PC causal graph + PageRank, mixed 50/50 with a threshold-based "fault degree" score (p. 4-5) |
| Evaluation (metric, baseline) | Diagnosis: macro-precision/recall/F1 vs 3 clustering methods and 8 "cascade one model for all faults" variants. RCA: PR@1-5 and Avg@5 vs PC-, GES-, LiNGAM-based + PageRank (p. 7) |
| Main finding (one line, with number) | Average macro-F1 0.829 (Sock Shop) and 0.886 (Train-Ticket); RCA Avg@5 0.857 and 0.525 (p. 1, 7, 8) |

## Section-by-section notes

### Abstract

- Problem: microservices have many dependencies, so faults spread; supervised diagnosis needs expensive labels (p. 1).
- Proposal: ASFC automatically selects, from a candidate pool of unsupervised detection models, the best model for each fault and cascades them. It then locates the root-cause service (p. 1).
- Claimed results: average macro-F1 82.9% (Sock Shop) and 88.6% (Train-Ticket), "an average improvement of 34.4% and 24.7% over baseline methods"; Avg@5 of 0.857 and 0.525 (p. 1). The paper does not say which baseline set the 34.4% and 24.7% are averaged over (see To verify).

### 1. Introduction

- Most anomaly detection only says "something is wrong", not the fault type (e.g. CPU hog). Operators still spend time finding the type (p. 1).
- Three stated limitations (p. 2): (1) one deep model trained on one data set is not robust when data distributions change; (2) causal RCA ignores "the characteristics of service failures"; (3) most methods do only diagnosis or only localisation.
- RQ1: keep accuracy robust in a dynamic cloud. RQ2: use failure characteristics to improve localisation. RQ3: improve operator troubleshooting efficiency (p. 2).
- Contributions: auto-selection + cascade; fault patterns combined with causal RCA; experiments on "seven microservice datasets" (p. 2). Note: the contribution list says seven datasets, but the experiments use 7 Sock Shop + 6 Train-Ticket = 13.

### 2. Related work

- 2.1 Fault diagnosis from monitoring data (p. 2-3): supervised (1D-GAPCNN-SVM, PreMise) need labels. Unsupervised clustering (BIRCH, K-means) defines a "normal" region. Deep unsupervised methods (ST-CatGAN, MRC) come mostly from machine-vibration diagnosis, not software.
- 2.2 Causal RCA (p. 3): AutoMAP (PC + random walk), CauseInfer (PC + BFS), MicroDiag (LiNGAM + PageRank). Authors argue these ignore fault patterns in the entity metrics.
- They argue diagnosis and localisation are usually treated separately and should be joined (p. 3).
- No LLM, runbook or knowledge-based diagnosis is discussed. No tracing (kernel or app) based RCA is discussed except one citation [13] on execution traces (p. 1).

### 3. Methodology

**3.1 Overall architecture (p. 3-4, Fig. 3).** Five modules: model auto-selection, model training, fault diagnosis, root cause inference, root cause localisation. Inputs are service-level metrics (latency) and resource metrics (CPU, memory). Data split 7:3 train/test (p. 3). The split method (random or time-ordered) is not stated.

**Cascade idea (p. 3-4, Fig. 2).** Model M1 only recognises fault 1. Whatever M1 calls normal flows to M2, and so on. What is left after M_m is "normal".

**3.2 Model auto-selection (p. 4).**
- Motivation: the same fault looks different in different services ("CPU hog in the front-end versus CPU hog in the user").
- Sampling: training subset = 500 consecutive normal instances; testing subset = 100 instances of *each fault*, concatenated. Five random sampling rounds. For each fault type pick the model with best average detection accuracy (p. 4).
- Important: this step uses **labelled fault samples** to choose models. So the method is not fully unsupervised. Only the detector training is unsupervised.

**Model training (p. 4).** Selected models are ordered by their average F1 (a1 > a2 > ... > am). Each model is trained on normal data of the *related component*. The Sock Shop example (p. 6) makes this concrete: M1 (CPU hog) trained on CPU usage in fault-free periods, M2 (memory leak) on memory usage, M3 (network delay) on transmitted bytes. So the fault type is decided by **which metric group a detector watches**. This is a hand-coded mapping "fault type -> metric", i.e. expert knowledge hidden inside the design.

**Fault diagnosis (p. 4-5, Fig. 4).** Threshold for each trained model is chosen by "best-F1": the threshold that gives the best F1 (p. 4). Best-F1 needs labels, and the text does not say which labelled data it is tuned on. If it is tuned on the test set, the reported F1 is optimistic. Cascade order = descending F1 order, so that "data flowing into the next-level model does not match this level fault features as accurately as possible" (p. 4-5). The authors still call the diagnosis unsupervised because the detectors train only on normal data (p. 5).

**Root cause inference (p. 5).** PC algorithm (alpha = 0.05) on the service latency KPIs S = s0...sk builds a DAG with k nodes. PageRank on unweighted edges (w_ij = 1 if i -> j), damping a = 0.85, gives score v_i (Eq. 1-2, p. 5).

**Fault degree (p. 5, Eq. 3).** For service i and fault type gamma: eta = max over the fault period T of |s_i^t - thred_gamma| / mean(s_i). In words: how far the metric goes past the detection threshold, scaled by its mean. T is "the duration when fault gamma occurs" (p. 5). It is not clear if T is the detected window or the ground-truth injection window.

**Root cause localisation (p. 5, Eq. 4).** score = beta * v + (1 - beta) * eta, with beta = 0.5. Rank services by score. beta and a are fixed; no sensitivity analysis.

### 4. Experiments and analysis

**4.1 Datasets (p. 5-6).**
- Sock Shop: 13 services, Kubernetes with 1 master + 3 workers (Ubuntu 18.04, 4 vCPU, 16 GB RAM, 80 GB disk). Prometheus + Grafana on master; Locust load generator on master (p. 6).
- Faults via Pumba: CPU hog, memory leak (memory allocated continuously), network delay (tc). Each fault lasts 1-5 min, then 10-30 min normal; at least five repeats per fault (p. 6).
- Metrics every 5 s: per-service latency; container CPU, memory, disk read/write, network rx/tx bytes (p. 6). Data link given (surfdrive) (p. 6).
- Train-Ticket: reused Eadro's collected data. KPIs: CPU total usage, rx bytes, tx bytes. Faults: CPU hog, network delay, network loss. Only 50 instances of each fault in test sets, "to simulate a scenario with rare faults" (p. 6).
- They chose 6 Train-Ticket services "with more varied fault manifestations" (p. 6). This is a selection step that can favour the method (cherry-picking risk).
- Fig. 5 (p. 6): four randomly picked features of the `assurance` service under each of the three faults. The shapes differ (spiky vs flat lines with single spikes). Purpose: show that faults look different, so different detectors may suit them.
- Walk-through on the `user` service (p. 6) confirms the per-metric training described above.

**4.2 Candidate models (p. 7).** Eight: WPS, CAE_M, CGNN-MHSA-AR, MAD_GAN, USAD, DAGMM, MTAD-GAT, OmniAnomaly. Reconstruction-based (OmniAnomaly, CAE_M, DAGMM), prediction-based (CGNN-MHSA-AR), hybrid (MTAD-GAT), GAN-based (MAD-GAN, WPS, USAD). Note: WPS [37] and CGNN-MHSA-AR [39] are the authors' own earlier models.

**4.3 Metrics (p. 7).**
- Diagnosis: macro-precision, macro-recall, macro-F1 (mean over classes; not affected by class imbalance) (Eq. 5-7).
- RCA: PR@k = chance the true root cause is in the top k; Avg@k = mean of PR@1..PR@k. They report k = 1..5 and Avg@5 (Eq. 8-10, p. 7).

**4.4 Settings (p. 7).** Python 3.7, PyTorch 1.11.0, sliding window 6 (= 30 s at 5 s sampling), 20 epochs, batch 32, learning rate 0.0001, Adam. No hardware, no seeds, no number of repeated runs for final results.

**4.5 Baselines (p. 7).**
- Diagnosis (11): K-means, GaussianMixture, Birch; and eight "CAS_X" variants where one model X is cascaded for all faults. The CAS_X variants act as an ablation of the auto-selection step (same cascade, no per-fault choice).
- RCA (3): PC + PageRank, GES + PageRank, LiNGAM + PageRank. No well-known microservice RCA systems (MicroRCA, CIRCA, RCD, Eadro itself) are compared.

**4.6.1 Diagnosis robustness (RQ1) (p. 7-8).**
- Sock Shop: average macro-F1 0.829, macro-recall 0.958, macro-precision 0.793 (p. 7). Best F1 0.930 on payment... but Table 1 shows payment 0.930 and orders 0.941, so the text's "highest macro-F1, 0.930, on the payment dataset" does not match Table 1 (orders is higher). Minor inconsistency.
- ASFC is beaten on 3 of 7 services: catalogue (CAS_MTAD-GAT 0.930 vs 0.921), orders (CAS_OmniAnomaly 0.979 vs 0.941), payment (CAS_CGNN-MHSA-AR 0.937 vs 0.930) (p. 8).
- Weak services: user, carts, front-end, error rates 0.16, 0.4, 0.2. Cause: memory leak "less impact" on these, so it looks like normal (p. 8).
- "Average false alarm rate of only 0.124" (p. 8). The term is not defined.
- Spread: ASFC macro-F1 range 0.64-0.94 across services; baselines have wider ranges (Fig. 8, p. 8).
- Train-Ticket: average macro-precision 83.7%, recall 98.4%, F1 88.6%. Gains: 69.4-82.7 vs clustering, 3.4-13.9 vs CAS variants (p. 8). My check: these are **percentage points**, not relative %. E.g. ASFC mean F1 = 0.887, best variant CAS_MTAD-GAT mean = 0.853, gap 3.4 points; Birch mean 0.059, gap 82.7 points (computed from Table 2, p. 9).
- On every Train-Ticket service ASFC has precision > 0.7, recall > 0.9, F1 > 0.8; no baseline achieves that (p. 8).

**4.6.2 RCA effectiveness (RQ2) (p. 9-10).**
- Sock Shop (Table 3, p. 10): CPU hog PR@1 0.714, memory leak 0.571, network delay 0.429. Avg@5 0.886 / 0.886 / 0.800. Gains over best baseline: 31.4, 28.5, 37.1 (percentage points again).
- ASFC does badly on orders (CPU hog) and shipping (memory leak), "due to their high correlations with other metrics" (p. 9).
- Train-Ticket (Table 4, p. 11): ASFC loses on CPU hog (Avg@5 0.200 vs LiNGAM 0.433). Wins on network loss (0.667 vs 0.533) and network delay (0.700).
- Adding fault patterns to PC improves Avg@5 by 20 (CPU hog), 23.3 (loss), 43.3 (delay) points over plain PC (p. 9). This is the cleanest ablation in the paper: PC-based alone vs PC + fault degree.

**4.6.3 Time (RQ3) (p. 10, Table 5 p. 12).** Diagnosis about 3.7 s average on Sock Shop (fastest 3.446 s on shipping), RCA 0.137 s. Train-Ticket: 4.617 s and 0.047 s. These times exclude model selection and training. No hardware stated, and no comparison of time against baselines or against a human.

### 5. Conclusion and future work (p. 11-12)

- A single deep model only suits some scenarios; selection + cascade improves robustness (p. 11).
- Current RCA is service-level from KPIs; resource-level data could give finer localisation; combining with trace- and log-based methods could localise endpoints or modules (p. 11).
- Future: more fault types ("such as performance bottlenecks"), more real-world systems, automated remediation, learning dependencies from traces, logs and KPIs (p. 12).

### Back matter (p. 12-13)

- CRediT, no competing interests, funding (EU Horizon 2020 ARTICONF, ENVRI-FAIR, BLUECLOUD, LifeWatch ERIC, Chinese grants) (p. 13).
- **"Data will be made available on request"** (p. 13), while p. 6 gives a public surfdrive link. Inconsistent. No code link.

## Tables and figures explained

- **Fig. 1 (p. 2), Fig. 2 (p. 3), Fig. 3 (p. 4), Fig. 4 (p. 5):** design diagrams. Fig. 3 shows the full pipeline: candidate pool -> auto-selection with sampled data -> training on normal data -> cascade with YES/NO per fault -> fault degree + causal scores -> ranked services. Fig. 4 is the same cascade as a flowchart. No results.
- **Fig. 5 (p. 6):** four metric traces of `assurance` under CPU hog, memory leak, network delay. Shapes differ visibly. Illustrative only; one service, randomly picked features.
- **Table 1 (p. 8), Sock Shop diagnosis:** per service macro-P/R/F1 for 12 methods. Clustering methods sit around 0.03-0.25 F1, i.e. near useless for 4-class problems. CAS variants swing a lot: CAS_WPS gets 0.891 on catalogue but 0.219 on shipping. ASFC is never the worst and usually top or near top. The "Rank" column is a normalised average rank where **0 = best, 1 = worst** (ASFC 0.000, Birch/GMM about 1.0). That is unusual and not explained in the text; I read it from Fig. 6.
- **Fig. 6 (p. 10):** bar charts of that normalised rank. ASFC 0.000 on all three metrics. MAD_GAN and MTAD next (about 0.16-0.24). Clustering at 0.9-1.0. It says ASFC is ranked first on average, not by how much.
- **Fig. 7 (p. 10), confusion matrices:** the key pattern I see is that **almost all errors are normal samples flagged as a fault**, not faults missed or confused. Carts: 582 normal samples predicted as memory leak (vs 24 true leaks). Front-end: 336 normal -> memory leak. User: 186 normal -> memory leak. Fault rows are almost perfectly diagonal (only 1-2 CPU hog samples go to network delay). So recall is near 1.0 and precision carries all the error. The "diagnostic accuracy for CPU hog 0.81 (catalogue) and 0.70 (orders)" (p. 8) matches precision computed from these matrices (70/86 and 72/102). The class sizes are small: 24-96 fault samples per class vs about 650-1200 normal.
- **Fig. 8 (p. 11), Fig. 9 (p. 11):** dot plots of per-service P/R/F1 for ASFC and the CAS variants. ASFC dots are more tightly grouped. This is the "robustness" claim: smaller spread across services, not higher peak.
- **Table 2 (p. 9), Train-Ticket diagnosis:** same layout. All CAS variants are already strong here (F1 mostly 0.7-0.99), so ASFC's gain over the best single model is small (3.4 points on average). The clustering baselines are near zero F1 (Birch 0.02).
- **Table 3 (p. 10), Sock Shop RCA:** PR values are multiples of 1/7 (0.143, 0.286, ...), so each fault type has **only 7 RCA cases** (one per service). A PR@1 of 0.714 means 5 out of 7. A "31.4% improvement" is about 2 more cases ranked right. PC-based PR@1 is 0.000 for CPU hog.
- **Table 4 (p. 11), Train-Ticket RCA:** multiples of 1/6, so **6 cases per fault**. ASFC CPU hog PR@1 0.167 = 1 of 6. For network delay the best baseline is actually **GES-based (Avg@5 0.633)**, not LiNGAM (0.567) as the text says (p. 9). So the real gain is 6.7 points, not 13.3.
- **Fig. 10 (p. 12), Fig. 11 (p. 12):** radar charts of Avg@5 per service. Sock Shop: ASFC area is largest for all three faults, with dips at orders (CPU hog) and shipping (memory leak). Train-Ticket CPU hog: ASFC is non-zero only at food_map (near 1), zero elsewhere; LiNGAM covers more services. Network loss: inside_payment is won by PC-based.
- **Table 5 (p. 12):** inference time per service. Diagnosis 3.4-5.2 s; RCA 0.04-0.22 s. It shows the pipeline is cheap at inference, nothing more.

## Key findings to cite (with page numbers)

- ASFC reaches average macro-F1 82.9% on Sock Shop and 88.6% on Train-Ticket (p. 1).
- RCA average Avg@5 of 0.857 (Sock Shop) and 0.525 (Train-Ticket) (p. 1).
- Over the best single-model cascade, the Train-Ticket F1 gain is only 3.4-13.9 points (p. 8); the large gains are over clustering baselines (69.4-82.7 points) (p. 8).
- ASFC loses to a single-model cascade on 3 of 7 Sock Shop services (catalogue, orders, payment) (p. 8).
- Memory leak in carts, front-end and user is hard to tell from normal; error rates 0.4, 0.2, 0.16 (p. 8).
- Adding the fault-degree score to PC + PageRank raises Train-Ticket Avg@5 by 20, 23.3 and 43.3 points (CPU hog, network loss, network delay) (p. 9).
- ASFC is worse than LiNGAM + PageRank for CPU hog on Train-Ticket (Avg@5 0.200 vs 0.433) (p. 11).
- Inference takes about 3.7 s (diagnosis) and 0.14 s (RCA) on Sock Shop (p. 10).

## Quotable sentences

> "There is no guarantee that a single deep-learning model can correctly diagnose the specific fault in different services." (p. 4)

> "most of these approaches only detect whether a fault has occurred without determining the specific type of fault, such as CPU hog." (p. 1)

> "focusing solely on the location of the faulty microservice necessitates operators to systematically check each potential cause for the failure." (p. 2)

> "The reason is that the Memory leak in carts, front-ends, and users have less impact on them, making them appear similar to normal data" (p. 8)

> "there are more faults in a microservice system, such as performance bottlenecks. In the future, we will also expand our method to diagnose more fault types." (p. 12)

## Methodology weaknesses and things glossed over

- **Not really unsupervised.** Auto-selection needs 100 labelled instances of each fault (p. 4), and thresholds are set by best-F1 (p. 4), which needs labels. Only detector training uses unlabeled normal data. A reader of the title and abstract would think it is label-free.
- **Possible test-set leakage in thresholds.** Best-F1 thresholding is not tied to a validation split. If tuned on the test data, F1 is optimistic. The same threshold then feeds the RCA fault-degree score (Eq. 3), so the leak would spread to RCA too.
- **Fault type is hard-wired by metric choice.** M1 watches CPU, M2 memory, M3 tx bytes (p. 6). So "CPU hog" really means "anomaly in CPU usage". Any other fault that moves CPU (e.g. a busy loop in code, a noisy neighbour) would be labelled CPU hog. The method can only name faults it was built for (closed set of 3).
- **Very small RCA evaluation.** 7 cases per fault on Sock Shop and 6 on Train-Ticket (Tables 3-4). One case changes PR by 14-17 points. No confidence intervals, no repeats, no significance tests.
- **No variance anywhere.** Deep models trained once (20 epochs) with no seeds reported; no mean ± std over runs.
- **Weak RCA baselines.** Only generic causal discovery + PageRank. No microservice RCA tools (MicroRCA, CIRCA, RCD, Eadro) even though Eadro's data is used.
- **Fixed hyper-parameters with no sensitivity study:** beta = 0.5, PageRank a = 0.85, window 6, PC alpha 0.05 (p. 5, 7).
- **Cascade order effect untested.** The paper says order matters (p. 4) but never compares other orders.
- **Service selection.** Train-Ticket services were chosen for "more varied fault manifestations" (p. 6). Results may not hold for the other services.
- **"%" means percentage points** for most improvement claims, never stated. The abstract's "34.4% and 24.7%" baseline set is not defined.
- **Small internal inconsistencies:** "highest macro-F1 0.930 on payment" vs orders 0.941 in Table 1 (p. 7-8); "best-performing (LiNGAM)" for TT network delay where GES is better (p. 9 vs Table 4); TT Avg@5 mean of Table 4 is 0.522, abstract says 0.525 (p. 1); "seven microservice datasets" in contributions vs 13 used (p. 2); data "on request" (p. 13) vs public link (p. 6).
- **Fault window T in Eq. 3 unclear.** If T is the true injection window, RCA is given ground truth timing.
- **Timing claim (RQ3) is thin.** Only inference time, no hardware, no comparison to baselines or to operator time.
- **Only one fault at a time, short injections (1-5 min), easy resource faults.** No compound faults, no code-level faults, no faults without a resource signal.
- **Metrics only.** No logs, traces or kernel data, though future work mentions them (p. 11-12).

## Open questions the paper leaves

- How does ASFC behave on a fault type it was not built for (open set)? — **Yes, our work can speak to this:** our selector runs over 74 blueprints and 79 problems and we test wrong/no blueprint conditions.
- Does the "fault type = metric family" mapping survive faults that share symptoms (e.g. CPU hog vs CPU throttling vs noisy neighbour)? — **Yes:** kernel traces separate these (runqueue wait vs cgroup throttle vs own on-CPU time); our blueprints for CPU cap and noisy neighbour exist.
- Would results hold with thresholds tuned on a separate validation set? — Not answerable by us directly, but our frozen dev/test protocol is the fix.
- What are the confidence intervals with only 6-7 RCA cases? — Our 1079 runs give much larger n per problem.
- Do selection results transfer across apps (Sock Shop -> Train-Ticket)? — Partly: we have both apps and can test blueprint transfer.

## How we can use it

- **Related-work sentence (draft):** "Song et al. (2024) select, for each fault type, the best of eight unsupervised metric anomaly detectors and chain them into a cascade, then combine causal-graph scores with a threshold-based fault degree to rank services on Sock Shop and Train-Ticket. Their fault types are tied to the metric each detector watches and are limited to three resource faults; our blueprints instead state the mechanism and decision rule explicitly and read kernel-level evidence, which lets the agent separate faults that share the same metric symptom."
- **Method to borrow:** (1) the "CAS_X" style ablation: same pipeline, but force one fixed component everywhere, to show that selection itself adds value. Our analogue is "agent with one fixed blueprint for all problems" vs "selector". (2) Reporting spread across services (Figs. 8-9) as a robustness view, not only means. (3) The PC-alone vs PC + fault-degree ablation shows one clean way to measure the value of fault-specific knowledge.
- **Compare with our results:** same apps and overlapping faults (CPU hog, memory leak, network delay/loss). Their RCA is service-level with 6-7 cases per fault; ours is root-cause mechanism with many runs per problem. Their diagnosis takes about 4 s at inference; our agent cost and time per case will be much higher, so a reviewer may ask about cost vs a cheap ML pipeline. We should report cost and explain what the extra cost buys (named mechanism, evidence, open set of 79 problems).
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not a classic per-fault classifier like ASFC?" Answer: ASFC is closed-set (3 faults), needs labelled faults for selection and thresholds, and its fault names are just metric families. A reviewer may also raise label leakage against us (our blueprints' decision rules are calibrated on labelled runs). ASFC shows how easy it is to leak via best-F1 thresholds; our frozen dev/test split with a held-out test set is the defence, and we should say so explicitly. (PLAN.md ids: to map by the main agent.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Selector analogy.** ASFC's "pick the best specialised model per fault, then cascade" is the ML version of our blueprint library + selector. Difference: their library is detectors with no written mechanism; ours is written diagnosis procedures with tools and verdict lines. Their selection is offline per service; ours is per incident.
- **Expert knowledge is hidden in their design.** Mapping CPU detector -> CPU hog, memory detector -> memory leak, tx bytes -> network delay is a tiny, implicit runbook. Our blueprints make this knowledge explicit and testable.
- **Modality.** Metrics only (Prometheus, 5 s). They name the metric-confusion problem themselves (memory leak looks normal in carts/front-end/user, p. 8). Kernel traces (page faults, mm events, syscalls, scheduler events) are a natural way to catch weak memory leaks and to tell apart faults that move the same metric. This is a direct argument for our modality.
- **Same benchmarks and fault injector family** (Pumba/tc style faults on Sock Shop; Train-Ticket from Eadro). Useful for positioning, but their Sock Shop is Kubernetes on 4 VMs; ours is Docker Compose on one VM. A reviewer may compare numbers directly; we should warn that setups differ.
- No kernel tracing and no LLM/agent in this paper.

## To verify

- Issue number for FGCS vol. 153 is not printed in the PDF; left empty.
- What baseline set the abstract's "average improvement of 34.4% and 24.7%" refers to (p. 1). My computed gap vs best clustering on Sock Shop is about 63.4 points, the text says 64.7 (p. 7); not reproducible exactly from Table 1.
- Whether best-F1 thresholds are tuned on the test split (p. 4).
- Whether T in Eq. 3 is the ground-truth injection window (p. 5).
- Whether the surfdrive data link (p. 6) is still live.

## Terms

- Macro-F1: the F1 score computed for each class separately, then averaged, so small classes count as much as big ones.
- Cascade model: a chain of detectors where each one catches one fault type and passes everything else to the next.
- Best-F1 threshold: picking the alarm threshold that gives the highest F1 on labelled data; it needs labels, so it can leak test information.
- PC algorithm: a causal discovery method that removes graph edges between variables that are statistically independent given others, then orients the rest.
- GES (Greedy Equivalence Search): a causal discovery method that scores whole graphs and searches greedily for the best one.
- LiNGAM: a causal discovery method that assumes linear relations and non-Gaussian noise, which lets it find edge directions.
- PageRank: a graph ranking algorithm (from web search) that scores nodes by how much "flow" reaches them; used here to rank likely root-cause services.
- PR@k: the share of cases where the true root cause is in the method's top k answers.
- Avg@k: the average of PR@1 to PR@k, one number for ranking quality.
- Reconstruction-based anomaly detection: a model learns to rebuild normal data and flags points it rebuilds badly.
- Pumba: a chaos tool that injects faults (CPU stress, network delay/loss) into Docker containers.
- Fault degree: in this paper, how far a service's metric goes past the detection threshold during a fault, scaled by its mean.
