# RCD: Root Cause Analysis of Failures in Microservices through Causal Discovery

## Citation

- **APA:** Ikram, A., Chakraborty, S., Mitra, S., Saini, S. K., Bagchi, S., & Kocaoglu, M. (2022). Root cause analysis of failures in microservices through causal discovery. In *Advances in Neural Information Processing Systems 35 (NeurIPS 2022)*. Pages and DOI: to verify.
- **In-text:** (Ikram et al., 2022)
- **PDF:** `research-docs/papers/claude-recommendations/2022_RCD-Root-Cause-Analysis-of-Failures-in-Microservices-through-Causal-Di.pdf`
- **Version:** Conference version. The footer says "36th Conference on Neural Information Processing Systems (NeurIPS 2022)" (p. 1). The PDF has 13 pages (main text + references) and **no appendix**, although the text points to the appendix many times (pseudo-code details, Theorem 1 proof, Sock Shop execution times, "more detailed experiments"; pp. 3, 5, 6, 9). The appendix lives in the supplementary file. Proceedings page numbers may differ from the 1-13 used here.
- **Cite key:** ikram2022rcd

```bibtex
@inproceedings{ikram2022rcd,
  author    = {Ikram, Azam and Chakraborty, Sarthak and Mitra, Subrata and Saini, Shiv Kumar and Bagchi, Saurabh and Kocaoglu, Murat},
  title     = {Root Cause Analysis of Failures in Microservices through Causal Discovery},
  booktitle = {Advances in Neural Information Processing Systems (NeurIPS 2022)},
  year      = {2022},
  volume    = {},
  pages     = {},
  doi       = {}
}
```

## Why it matters for our paper (2–4 lines)

RCD is one of the most-cited classic (non-LLM) metric-based RCA methods, and it was evaluated on **Sock Shop**, our own application, with CPU hog and memory leak faults. It is a natural baseline for our related work and possibly our evaluation. It only answers "which metric / service" from metrics. It has no expert knowledge at all, by design. Our blueprints answer "what mechanism and why" from kernel traces. Use in: literature (classic causal RCA), evaluation (baseline candidate), discussion (localization vs. diagnosis).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (causal discovery algorithm for RCA) + empirical evaluation |
| Data source | Synthetic random DAGs (pyAgrum); Sock Shop testbed metrics; 3 real outages from a production AWS system (Grafana metrics) (pp. 6, 8-9) |
| Scope (country, system, domain) | Cloud microservices; metric time series only |
| Period | Real outages: "the last 6 months" before writing (p. 9); exact dates not given |
| Sample size (N, unit) | Synthetic: 10 to 2500 nodes, 10K samples per mode, 100 runs (pp. 6-7). Sock Shop: 50 datasets = 5 services x 2 faults x 5 repeats, each 5 min normal + 5 min fault (p. 9). Real: 3 outages, 137-150 metrics, 25 services (pp. 9-10) |
| Main method | Treat the fault as a soft intervention; add a binary F-node (0 = normal, 1 = fault); find the F-node's neighbours with conditional independence (CI) tests (Ψ-PC); do it on small random subsets of metrics, merge, repeat (hierarchical + localized) (pp. 4-6) |
| Evaluation (metric, baseline) | Top-k recall (k = 1, 3, 5; top-7 for real data) and execution time; baselines ε-Diagnosis, AutoMAP, CIRCA, Ψ-PC (p. 7) |
| Main finding (one line, with number) | Synthetic: about 98% top-1 recall, 500 nodes in about 22 s where Ψ-PC took over 150 min (pp. 7-8). On Sock Shop the numbers are much lower: top-1 recall per service 0.11 to 0.71 (Table 1, p. 9) |

## Section-by-section notes

### Abstract
- Proposes a scalable RCA algorithm for microservices (p. 1).
- Three ideas: (1) a failure is an intervention on the root cause; (2) learn only the part of the causal graph around the root cause, so fewer CI tests; (3) explore the graph hierarchically (p. 1).
- Claims to be "application agnostic", relying "only on the data collected for diagnosis" (p. 1).
- Compared against a modified PC algorithm and state of the art. Claims better top-k recall and much lower run time (p. 1).

### 1. Introduction
- Each microservice exposes many metrics, giving "thousands of metrics to monitor" (p. 1, citing a Netflix blog).
- Cites a figure that manual RCA takes on average 3 hours without tools (p. 1, citing CloudRanger [30]).
- Causal-discovery RCA builds a graph where nodes are metrics and edges show cause and effect (p. 1). Plain PC does not scale to many metrics (p. 1).
- Earlier work cuts the metric set by feature selection. Two problems: the root-cause metric may be dropped, and dropped metrics can become hidden confounders, which breaks PC's assumptions (p. 2).
- Two observations: a fault changes the "generative mechanism" of the failing node, so fault-period data is interventional data; and you do not need the full graph to find the target (p. 2).
- Evaluated on synthetic data, Sock Shop, and three real outages (p. 2).
- Code: github.com/azamikram/rcd (p. 2, p. 6).

### 2. Background and Motivation
- Causal graph basics: DAG, structural causal models, causal Bayesian networks (p. 2).
- Hard intervention (do-operator) cuts incoming edges. Soft intervention keeps the edges but changes the conditional distribution P(X | parents) (pp. 2-3).
- Constraint-based causal discovery has two phases: build a skeleton with CI tests, then orient edges with rules (p. 3).
- Mapping to RCA (p. 3): fault at time t on service X = soft intervention on X; data before t = normal dataset D; data from t onward = anomalous dataset D*.
- Note: this mapping needs the **fault start time t to be known**. The paper takes it as given.

### 3. Root Cause Analysis
- Formal setup: n services, at least m metrics each; D covers times 1..t-1, D* covers t..T where T is when the bug was fixed (p. 3).
- **All metrics are assumed discrete** ("continuous values can be discretized if needed") (p. 3). The discretization method is not described in the main text.
- Failure propagation makes the culprit hard to see: a failing service affects its callers (p. 3).
- Critique of earlier work (pp. 3-4):
  - Parametric assumptions (e.g., linear) do not hold. Example: latency grows linearly with CPU use, then exponentially once context-switch cost dominates (pp. 3-4).
  - Domain-knowledge graphs (Sage, CIRCA) are fragile. CIRCA's rule "callee's traffic load affects the caller's latency" only holds for blocking calls (p. 4).
  - ε-Diagnosis uses a pairwise coefficient-of-variation test. It does not condition on other variables, so it gives many false positives (p. 4).
  - PC-based methods use only observational data and try to learn the full graph, which needs too many CI tests (p. 4).
- RCD's claim: use invariances within and across normal/fault data, and skip the full graph (p. 4).

### 4. Hierarchical Learning for RCA
- Root-cause variable R defined as one whose P(R | parents) differs between normal and fault mode (p. 4).
- **Ψ-PC**: their simplification of Ψ-FCI [8] (which handles hidden confounders). They **assume no confounders**, so they use PC instead of FCI (p. 4).
- **F-node**: concatenate normal and fault data, add a column F = 0/1. The invariance P_N(X|Pa_X) = P_A(X|Pa_X) becomes the CI statement X ⊥ F | Pa_X. With the rule that F has no incoming edges, PC leaves exactly the root causes as F's neighbours (p. 5).
- **Hierarchical learning** (Fig. 1, Algorithm 1; pp. 5-6): randomly split the metrics into subsets of size γ; run Ψ-PC in each; take the union of F's neighbours; repeat on that union until at most k candidates remain. A subset may wrongly keep a descendant of the root cause when the root cause sits in another subset; later rounds remove such false positives (p. 5).
- **Theorem 1** (p. 6): with a perfect CI oracle, causal sufficiency (no hidden confounders) and "extended faithfulness", Algorithm 1 returns the true root causes. Proof is in the appendix, which is not in this PDF.
- **Localized learning** (p. 6): only run CI tests that involve the F-node. The rest of the graph stays fully connected and is never learned. This is the version used in all experiments (p. 6).

### 5. Evaluation
- Two questions: how effective, and how fast (p. 6).
- Implementation (p. 6): a finite-sample version that ranks top-k candidates by CI-test p-values (details in the appendix, not here). Python, causal-learn package, **chi-squared** CI test, synthetic data from pyAgrum random DAGs, γ = 5 by default, every experiment run 100 times and averaged.
- Baselines (p. 7): ε-Diagnosis (pairwise COV), AutoMAP (modified PC + random walk), CIRCA (call graph + regression test), Ψ-PC (full graph). CIRCA needs a call graph; they **fed it the output of PC** as the call graph (p. 7).
- Metric: recall at top-k = probability the true root cause is in the top k outputs (p. 7).
- Synthetic setup (p. 7): max in-degree 3, 6 states per node, 10K samples for normal and for fault mode.
- Results (pp. 7-8): RCD about 98% top-1 recall; Ψ-PC similar but not run beyond 100 nodes; AutoMAP top-5 recall "just above 50%" at 10 nodes, then near 0; ε-Diagnosis and CIRCA low.
- Time (p. 8): RCD finds the root cause in the top 5 for 500 nodes in "just above 22 seconds"; one Ψ-PC run on 500 nodes took "more than 150 minutes". CIRCA timing excludes the PC call-graph step (footnote 4, p. 8), so CIRCA looks faster than it really is.

### 6. Case Study
- **Sock Shop** (p. 8): 13 microservices, each in its own container; Locust load with a sinusoidal user count, mean 50 users per second; each user signs up, browses, orders.
- Faults (p. 8): CPU hog and memory leak, both via **stress-ng installed inside the target container's image**. Targets: carts, catalogue, orders, payment, user.
- Protocol (p. 9): 5 min normal, then inject, then 5 min fault. 5 repeats x 2 fault types (x 5 services) = 50 datasets. Each algorithm run 100 times per dataset.
- Which metrics were collected, at what sampling interval, and how they were discretized: **not stated** in the main text. The text only says services give "CPU and memory utilization, latency, and the number of errors" (p. 8).
- Result (p. 9): RCD "performs better than the baselines in general". Ψ-PC fails because there are too few normal samples. ε-Diagnosis beats RCD in a few cases; the authors blame the small number of services.
- **CIRCA is missing from Table 1** and the text does not say why.
- **Real data** (pp. 9-10): part of a production system on AWS; 25 services, 150 metrics from Grafana (throughput, memory, latency, I/O, system load). Three outages. SREs gave start and fix times. Normal data = 2 days before the failure; anomalous data = the outage window. Ψ-PC did not finish within an hour; AutoMAP and CIRCA could not run (they need a front-end service, the same metrics on all services, metric categories, a call graph). Only ε-Diagnosis is compared (p. 9).
- Outage A (pp. 9-10): DB maintenance + autoscaling could not provision in the same zone. RCD put the memory of database tiers in the top 2; the message-queue DB resource use was in the top 7.
- Outage B (p. 10): stuck event-consumer queue. RCD found heap size and system load of the event queue in the top 3, but its top-1 (Memcached hit ratio) was **wrong**. Authors suspect a hidden confounder and leave it as future work.
- Outage C (p. 10): a faulty AWS component update outside the monitored system. RCD flagged disk space, error rate and heap size of the affected service M. Authors count this as useful because M is "directly affected".

### 7. Conclusion
- Uses invariances across normal and fault data; avoids the full graph; faster and needs fewer anomalous samples (p. 10).
- No limitations section and no threats-to-validity section. Future work appears only once: root causes with hidden variables (p. 10).

### 8. Acknowledgement
- Funded in part by Adobe Research, ARO and NSF (p. 10). Two authors are at Adobe Research; the real data comes from an unnamed production system (p. 1, p. 9).

### Appendix
- Not included in this PDF. Referenced for: full background, detailed Ψ-PC algorithm, finite-sample implementation, Theorem 1 proof, Sock Shop execution times ("Table 1 of appendix"), more experiments (pp. 3, 5, 6, 9). To verify from the supplementary file.

## Tables and figures explained

- **Figure 1 (p. 5), seen as image.** (a) Pipeline: normal data D and fault data D* go into Split, many Ψ-PC runs in parallel, Merge, loop to the next level. (b) Worked example with 11 nodes, γ = 4: level 1 has three subsets, orange nodes survive (x1, x2, x5, x7, x9, x11), level 2 keeps x2, x7, x9, level 3 picks x9 (red). It shows that only edges to F are tested. It is an illustration, not a result.
- **Figure 2a (p. 7), seen as image.** Top-1/3/5 recall vs. number of nodes (10 to 2500, log x-axis). RCD and Ψ-PC sit near 1.0. From the plot, RCD top-1 drops to roughly 0.85 at 2500 nodes (my reading of the plot; the text only says "98%"). The orange shaded area (500+ nodes) is where Ψ-PC has no points. ε-Diagnosis, AutoMAP and CIRCA start around 0.1 (top-1) or 0.3-0.6 (top-5) at 10 nodes and fall to near 0 by 50-100 nodes. Meaning: on data built to match RCD's assumptions (discrete, no confounders, i.i.d. samples, one clean intervention), RCD is near perfect and the others are near useless. This is a best case for RCD, not a fair field.
- **Figure 2b (p. 7), seen as image.** Execution time, log y-axis. Ψ-PC: about 10 s at 10 nodes to about 300 s at 100 nodes. RCD: under 1 s at 10 nodes to about 100 s at 2500 nodes (plot reading). AutoMAP crosses RCD around 100 nodes and reaches about 10^4 s at 2500. ε-Diagnosis is fastest (about 0.01 s to a few s). Meaning: the hierarchy turns exponential growth into roughly polynomial growth in this setting.
- **Table 1 (p. 9), seen as image.** Top-k recall on Sock Shop per target service and fault type. Key numbers (top-1, CPU hog / memory leak): RCD carts 0.69 / 0.6, catalogue 0.17 / 0.11, orders 0.29 / 0.45, payment 0.17 / 0.17, user 0.46 / 0.71. ε-Diagnosis payment top-1 0.6 / 0.4 beats RCD. Top-5 RCD ranges 0.22 to 0.88.
  - My averages over the 5 services (computed by me from the table, not printed in the paper): RCD top-1 about 0.36 (CPU) and 0.41 (memory); ε-Diagnosis top-1 0.28 and 0.28. RCD top-5 about 0.56 and 0.59; ε-Diagnosis top-5 0.32 and 0.36; AutoMAP top-5 about 0.32 and 0.23.
  - Meaning: on a real 13-service app, RCD finds the right answer first only about one time in three. That is far from the 98% on synthetic data. The gain over a trivial pairwise test is real but modest.
  - ε-Diagnosis and Ψ-PC values are all multiples of 0.2. They are deterministic, and there are 5 repeats per cell, so each cell is "how many of 5 runs were right". RCD's values are not multiples of 0.2 because its random partitioning is rerun 100 times per dataset. So the RCD numbers average over algorithm randomness but still rest on only 5 datasets per cell.
  - CIRCA is absent with no explanation.
- **Table 2 (p. 10), seen as image.** Three real outages. Columns: metrics (137, 147, 150), duration (65, 72, 210 min), and "rank of services from top-7" as a vector: each entry is one flagged service, the number is how many of the top-7 metrics belong to it. Green = correct root-cause service, red = wrong (caption, p. 10). RCD: green on the first entry in all three ([3,1,1,1,1], [3,1,1,1,1], [4,1,1,1]), so its top-ranked service is the correct one. ε-Diagnosis: red on the 4th entry for B and the 2nd entry for C; for A no entry is coloured, so it is unclear what the table claims for ε-Diagnosis on A. Time: ε-Diagnosis about 0.15 s; RCD 112 s, 239.8 s, 22.57 s. Meaning: N = 3, scored at service level, with ground truth judged by the authors from incident reports. It is a sanity check, not a measurement. Note that for B the text says RCD's top-1 *metric* was wrong (Memcached), yet the table marks the first *service* green, so the table and the text use different levels of grain.

## Key findings to cite (with page numbers)

- RCD reaches 98% top-1 recall on synthetic data (p. 7).
- RCD finds the root cause in the top 5 for 500 nodes in about 22 s; one Ψ-PC run at 500 nodes took over 150 min (p. 8).
- On Sock Shop (CPU hog, memory leak via stress-ng), RCD top-1 recall per service ranges from 0.11 to 0.71 (Table 1, p. 9).
- On Sock Shop, ε-Diagnosis beats RCD on payment (top-1 0.6 vs 0.17 for CPU hog) (Table 1, p. 9).
- On three production outages, RCD ranked the correct service first in all three but took 22.57 to 239.8 s vs. about 0.15 s for ε-Diagnosis (Table 2, p. 10).
- Theorem 1: RCD is sound under a perfect CI oracle, causal sufficiency and extended faithfulness (p. 6).

## Quotable sentences

> "a fault can be modeled as an intervention on the failing node, and the data during the fault period as an interventional dataset." (p. 2)

> "our proposed solution does not make any parametric assumption nor requires any domain knowledge to find the root cause." (p. 4)

> "in our work we assume no confounder variables and therefore running FCI is not necessary." (p. 4)

> "Even though the faulty component was outside the system, RCD was able to find the directly affected service as the root cause." (p. 10)

## Methodology weaknesses and things glossed over

- **Synthetic data matches the method's own assumptions.** Discrete variables, 6 states, max in-degree 3, no hidden confounders, i.i.d. samples, a clean intervention, chi-squared tests (pp. 6-7). The 98% headline comes from here. Real Sock Shop drops to roughly 0.36-0.41 average top-1 (my averages from Table 1, p. 9).
- **Time series treated as i.i.d. samples.** Metrics are autocorrelated over time. CI tests on concatenated rows ignore this, which can inflate false dependencies. Not discussed.
- **Fault start time assumed known** (pp. 3, 9). In practice that comes from an anomaly detector, which can be late or wrong. The split point matters a lot for D vs D*.
- **No confounders assumed** (p. 4), but microservices share hosts, CPUs, memory and load. The load generator itself is a common cause of almost every metric. Outage B's wrong top-1 is blamed on exactly this (p. 10).
- **Sock Shop details missing in the main text:** which metrics, sampling interval, number of metrics, discretization, Docker resource limits (p. 8-9). This makes it hard to reproduce without the code.
- **Small Sock Shop sample.** 5 datasets per cell. "Run 100 times" only averages RCD's internal randomness, not data variance. No confidence intervals or significance tests anywhere.
- **Ground-truth grain is unclear.** Is a hit "any metric of the injected service" or a specific metric? For Sock Shop it is not stated. For real outages it is service level and judged by the authors.
- **Fault injection is crude.** stress-ng inside the container (p. 8) is a strong, obvious resource signal. Only two fault types, both resource-saturation faults. No latency, network, code or config faults.
- **Baseline handling is uneven.** CIRCA gets PC output instead of a real call graph (p. 7), timing excludes that step (p. 8), and CIRCA is dropped from Table 1 with no reason. AutoMAP is run without the historical/human input it is designed to use (p. 7). These choices push the baselines down.
- **Real-outage evaluation is N = 3** and only against ε-Diagnosis (pp. 9-10). Outage C's "success" is a service that was affected, not the true cause outside the system.
- **Speed claim is relative.** RCD is 100-1000x slower than ε-Diagnosis on real data (0.15 s vs 22-240 s, p. 10). Still fine for an operator, but "fast" means "faster than PC".
- **Output is a ranked metric list, not an explanation.** It says where, not why or what mechanism. The paper does not discuss how an SRE turns "heap size of M" into a fix.
- **No limitations or threats section** (pp. 1-10).

## Open questions the paper leaves

- How sensitive is RCD to the choice of split time t and to window length? Could our runs answer it? Yes. Our fault-state files give exact injection times, so we can shift t and measure.
- How does RCD behave when the fault is subtle (e.g., noisy neighbour, cgroup throttling at low intensity) instead of stress-ng saturation? Our 79 problems include many such cases.
- Does RCD still work when the true root cause is not a metric at all (lock contention, scheduler delay, a slow syscall)? Our kernel-trace problems are often of this kind. Likely answer: it localizes the service but cannot name the mechanism.
- Can kernel-trace-derived time series (per-container sched delay, syscall latency, page-fault rate) be fed to RCD as extra "metrics"? Our data could test this.
- Effect of hidden confounders (shared load, shared host) on ranking. Not tested by the paper.

## How we can use it

- **Related-work sentence (draft):** "Causal-discovery methods such as RCD (Ikram et al., 2022) treat a failure as an intervention and rank the metrics whose distribution changes, without domain knowledge. They localize the faulty service from metrics, but they do not explain the mechanism, and on Sock Shop their top-1 recall stays below about 0.5 on average." (Check my averages before using the number.)
- **Contrast in knowledge encoding:** RCD's selling point is "no domain knowledge" (p. 4). Our approach goes the other way: expert knowledge is written down as blueprints (mechanism, signal, decision rule, procedure). That is a clear axis for our related-work table: knowledge-free statistical localization vs. knowledge-guided diagnosis.
- **Baseline on our data (inputs it needs):**
  - Inputs: a table of metric time series per run, a normal window and a fault window, split at the fault start time. Variables are discretized (the code does this). No call graph, no labels, no historical incidents needed (pp. 3, 5, 9).
  - We have this: every run has Prometheus metrics per container and an exact injection time in the fault-state ground truth. Per-container cAdvisor CPU, memory, network, plus service latency would give a few hundred variables for Sock Shop and more for Train Ticket (67 containers).
  - Fit: our runs need a clean normal segment before injection. Check that our run layout has enough pre-fault data (RCD's Ψ-PC failed on Sock Shop from too few normal samples, p. 9).
  - Scoring: RCD gives a ranked metric list; we can map it to service and compute top-k service recall. It cannot be scored on "mechanism" or "fix", only on localization. Our controlled single-program problems have one service, so RCD has nothing to localize there; only the microservice problems are fair targets.
  - Extra idea: also feed RCD kernel-trace features binned in time (per container) to test whether kernel-level variables help a knowledge-free method. This would be a cheap modality comparison.
  - Code: public at github.com/azamikram/rcd (pp. 2, 6). Python, causal-learn, pyAgrum. I did not check the repo state or licence (to verify). RCD is also included in RCAEval-style benchmark suites (to verify which ones and their versions), which would let us reuse a maintained implementation.
- **Method to borrow:** the "fault = intervention, compare normal vs. fault window" framing is a clean way to state what our blueprint tools do informally (many verdict lines compare a baseline window to a fault window). Worth one sentence in our method.
- **Compare with our results:** their Sock Shop CPU hog and memory leak are close to our cpu/memory problem families. We can report RCD top-1/top-3 on the same app next to our agent's accuracy. Note differences: their faults are stress-ng inside the container; ours use cgroup limits and other recipes.
- **Weakness or reviewer comment of ours it helps fix:** a reviewer may ask "why not a classic causal RCA baseline on the same app?" RCD on Sock Shop answers that directly. PLAN.md ids: to verify (I did not read PLAN.md).
- **Threats a reviewer could raise against us from this paper:**
  - "Your method needs expert-written blueprints; RCD needs none." We must show the gain is worth the authoring cost, and what happens with no or wrong blueprint (we have this arm).
  - "Your evaluation repeats are also small." RCD had 5 per cell; we should report per-problem run counts and confidence intervals.
  - Fault onset time: if our agent is told the fault window, a reviewer may say it gets the same advantage RCD gets. State clearly what the agent is given.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Same application (Sock Shop) and two of the same fault types (CPU hog, memory leak) (p. 8). Direct comparison point for our microservice problems.
- Metrics only. No logs, no app traces, no kernel traces. Its own motivating example (latency rises sharply once context-switch cost dominates, pp. 3-4) is a kernel-level mechanism that metrics cannot show directly but our kernel traces can (sched_switch, run-queue delay).
- Not agentic and not LLM-based. It is a knowledge-free classic baseline for our "agent with vs. without blueprint" story.

## To verify

- Proceedings volume, page range and DOI (not printed in the PDF).
- Appendix content: finite-sample ranking details, discretization, Sock Shop metric list and sampling interval, Sock Shop execution times, Theorem 1 proof. Not in this PDF.
- Whether an arXiv version exists and differs from this one.
- Repo github.com/azamikram/rcd: licence, last update, whether the Sock Shop data is released.
- Which public RCA benchmarks (e.g., RCAEval) include RCD and how it scores there.
- My reading of plot values in Figure 2 (approximate) and my averages from Table 1 (computed by me).
- Meaning of the uncoloured ε-Diagnosis entry for Outage A in Table 2 (p. 10).

## Terms

- Causal discovery: learning which variables cause which from data, as a directed graph.
- PC algorithm: a classic causal discovery method that removes graph edges using conditional independence tests, then orients the rest.
- FCI: a version of PC that also allows hidden (unmeasured) common causes.
- Conditional independence (CI) test: a statistical test of whether two variables are unrelated once you account for a set of other variables.
- Soft intervention: a change to how a variable is generated (its distribution) without cutting its causal links, used here to model a fault.
- Interventional target: the variable that the intervention changed; here, the root-cause metric.
- F-node: an extra 0/1 column marking normal vs. fault data, whose neighbours in the learned graph are the root causes.
- Ψ-PC: the authors' PC-based version of Ψ-FCI that finds the interventional targets, assuming no hidden confounders.
- Confounder (latent variable): a hidden common cause of two measured variables that can create false links.
- Causal sufficiency: the assumption that there are no hidden confounders.
- Faithfulness: the assumption that every independence seen in the data comes from the graph structure, not from coincidence.
- Top-k recall: the fraction of cases where the true root cause appears among the method's first k answers.
- ε-Diagnosis: a baseline that flags metrics whose coefficient of variation changes a lot between normal and fault windows, one pair at a time.
- Coefficient of variation (COV): standard deviation divided by mean; a simple measure of how much a metric moves.
- stress-ng: a Linux tool that loads CPU, memory or I/O on purpose, used here to inject faults.
