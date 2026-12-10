# Chain-of-Event (CoE): interpretable RCA by learning a weighted event-causal graph

## Citation

- **APA:** Yao, Z., Pei, C., Chen, W., Wang, H., Su, L., Jiang, H., Xie, Z., Nie, X., & Pei, D. (2024). Chain-of-Event: Interpretable root cause analysis for microservices through automatically learning weighted event causal graph. In *Companion Proceedings of the 32nd ACM International Conference on the Foundations of Software Engineering (FSE Companion '24)* (pp. 50–61). ACM. https://doi.org/10.1145/3663529.3663827
- **In-text:** (Yao et al., 2024)
- **PDF:** `research-docs/papers/claude-recommendations/3663529.3663827.pdf`
- **Version:** Published (ACM, open access, CC BY 4.0). First author confirmed: Zhenhe Yao (Tsinghua University & BNRist) (p. 1). The PDF has 12 pages. Printed proceedings page numbers are 50–61. In these notes "p. X" means the PDF page (PDF p. 1 = printed p. 50).
- **Cite key:** yao2024chainofevent

```bibtex
@inproceedings{yao2024chainofevent,
  author    = {Yao, Zhenhe and Pei, Changhua and Chen, Wenxiao and Wang, Hanzhang and Su, Liangfei and Jiang, Huai and Xie, Zhe and Nie, Xiaohui and Pei, Dan},
  title     = {Chain-of-Event: Interpretable Root Cause Analysis for Microservices through Automatically Learning Weighted Event Causal Graph},
  booktitle = {Companion Proceedings of the 32nd ACM International Conference on the Foundations of Software Engineering (FSE Companion '24)},
  year      = {2024},
  pages     = {50--61},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3663529.3663827}
}
```

## Why it matters for our paper (2–4 lines)

CoE is the clearest classic (non-LLM) example of the "expert knowledge vs learned knowledge" question we face. It learns event-to-event cause weights from labelled past incidents and reports that the learned graph beats a graph written by eBay experts (p. 9). That is a direct reviewer argument against hand-written blueprints. It belongs in related work (event-based, interpretable RCA) and in the discussion (why we write blueprints instead of learning weights). It is a possible, but awkward, baseline (see "How we can use it").

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (algorithm) with industrial evaluation |
| Data source | eBay (named via author affiliations and the Groot reference; the paper says "global top-5 e-commerce system") (p. 1, 8) |
| Scope (country, system, domain) | Production e-commerce, over 5,000 services, three data centers, 185 million active users (p. 8) |
| Period | Jan. 2020 to Apr. 2021 (p. 8) |
| Sample size (N, unit) | 952 incidents: 170 "Service" incidents and 782 "Business" incidents (p. 8, 10) |
| Main method | Events (what/when/where) from metrics, logs, traces and operation records; a naive graph links events in same or adjacent services; learned edge weights (Rs, Rd) and event importance (S) weight all event chains; the event with the highest chain-based score is the root cause (p. 4-7) |
| Evaluation (metric, baseline) | Top-1 and top-3 accuracy; baselines PageRank, GCN, GAT, GraphSAGE, Groot without and with a manual graph, CoE with a manual graph (p. 8-9) |
| Main finding (one line, with number) | CoE top-1 79.3% (Service) and 85.3% (Business) vs Groot 74% and 81%; CoE with learned weights beats CoE with the expert graph (79.3% vs 78.1%; 85.3% vs 78.7%) (p. 9) |

## Section-by-section notes

### Abstract

- CoE turns multi-modal observation data into events and learns a weighted event-causal graph from past incidents (p. 1).
- Its parameters have a "physical meaning": how likely one event causes another, and how important an event is. SREs can read and edit them (p. 1).
- Results: 79.30% top-1 and 98.8% top-3 on the Service dataset; 85.3% top-1 and 96.6% top-3 on the Business dataset (p. 1).
- Code is public at github.com/NetManAIOps/Chain-of-Event (p. 1). The data is not said to be public.

### 1. Introduction

- RCA sits between anomaly detection and remediation. The authors say RCA is the hard step for SREs (p. 1).
- Three challenges frame the paper (p. 2):
  - C1, multi-modal data integration (metrics, traces, logs).
  - C2, interpretability that matches SRE knowledge, so SREs can tune the model by editing parameters.
  - C3, automatic causality learning, so no manual configuration.
- Critique of prior work: Eadro is a black-box neural network; Nezha's "event patterns" are abstract; PDiagnose needs manual thresholds; Groot needs expert rules for which event can cause which (p. 2).
- Event-based RCA (from Groot and Nezha) is the base idea. Events let SREs choose how to make them (thresholds, anomaly detectors, log keyword counts) (p. 2). Fig. 1 shows metrics, traces, logs and operation activities (config change, code deployment, scaling) turned into JSON events with event type, service and timestamp (p. 2).
- Contributions: the algorithm, the interpretable parameters, an approximation with an error bound for summing all chains, and the eBay evaluation (p. 3).

### 2. Related Works

- Table 1 scores 18 prior methods on C1 (multi-modal), C2 (interpretable), C3 (no manual config) and RW (real-world validation) (p. 3).
- Only CoE gets all four ticks. PDiagnose and Groot are multi-modal and interpretable but need manual config. Eadro and Nezha are multi-modal but marked not interpretable. AlertRCA (2024) is multi-modal, not interpretable (p. 3).
- Note: the table is the authors' own grading. Blanks are left when an earlier column already fails (p. 3). The grading of Nezha as "not interpretable" is a judgement call; Nezha's own title says "interpretable".

### 3. Preliminaries

- **Event** (p. 4): three fields. WHAT (type, e.g. "CPU HIGH", "GC HIGH"), WHEN (time or period), WHERE (service). SRE actions such as "Code Deployment" and "Config Change" are also events. The eBay system produces over 10 TB of monitoring data a day; no algorithm can do RCA on all of it at acceptable cost, so they reduce it to events (p. 4).
- Event-based RCA = pick the event that most likely caused the others (p. 4). Example: "Code Deployment" causes "Latency Spike" and "API Call Timeout Error Spike"; the action is rollback or hotfix (p. 4).
- SRE knowledge about events is of two kinds: event A tends to cause event B; event A is important when it occurs (p. 4). These map directly to CoE's two parameter types.
- **Incident**: a set of related events inside a time window (p. 4).
- **Causal link**: a directed edge from the result event to the cause event. Weight = likelihood the first is caused by the second (p. 4). Note the direction: edges point toward the cause.
- **Event chain**: a path of causal links. A zero-length chain means the event is its own root cause (p. 4).
- **Event-causal graph (ECG)**: node weights = event importance; edge weights = cause likelihood. "Overall" ECG covers all event types in the system; "incident-specific" ECG is a subgraph for one incident (p. 4).
- **Naive event-causal graph (NEG)** (p. 5): connect every pair of events in the same service (both directions) or in adjacent services (direction from service call dependency). It contains true and false links. Three ways to weight it (p. 5):
  - Approach 1: equal weights (used with PageRank).
  - Approach 2: binary weights from manual rules (Groot).
  - Approach 3: continuous learned weights (CoE).
- **Problem statement** (p. 5): training input = past incidents with labelled root cause events; learn Rs, Rd, S. Inference = score every event in a new incident.

### 4. Architecture

#### 4.1 Workflow (p. 5-6)

- Labels come from historical SRE fault remediation tickets via "a keyword search within the tickets" (p. 5). The authors say this costs nothing extra since tickets already exist (p. 5).
- Training: build an NEG per incident, fill weights from the overall graph, rank, compute loss on the true root cause's score, update the overall graph (p. 5).
- Inference: build NEG for the new incident, look up weights, rank, highest score wins (p. 6).
- Fig. 3 shows an optional "SRE Knowledge" box that edits the overall graph (modified link weight, modified importance score) (p. 6).
- The section intro promises to explain how to "deal with events that have not been seen before" (p. 5). I could not find this anywhere in the paper. It is never explained.

#### 4.2 Input graph construction (p. 6)

- Service call relations come from traces and logs. Same service: bidirectional links. Adjacent services: one link, direction from the call dependency. No direct dependency: no link, but an indirect cause can still be expressed through a chain (p. 6).

#### 4.3 Root cause inference (p. 6-7)

- Trainable parameters: Rd (inter-service edge weights), Rs (intra-service edge weights), S (event importance) (p. 6). Weights are indexed by event type pair, so they are shared across services.
- T = maximum chain length; alpha = normalisation factor. Error bound (1/(1+alpha))^(T+1). With alpha = 0.2 and T = 100, error < 1e-8, while an average root-cause score is about 1e-2 (p. 6).
- Causal weight assignment (Alg. 1 lines 2-18, p. 7): sum[v] = total out-edge weight of v; k = alpha times the mean of these sums. k / (sum[v] + k) is the chance v is its own root cause; E(a,b) / (sum[a] + k) is the chance a is caused by b (p. 6-7).
- Root cause score (Eqn. 1-2, p. 7): P(v) = sum over all chains ending at v. Each chain's contribution = normalised importance of the start event x product of step probabilities x "out-edge bonus" (chance the end event is not caused by anything else) x "length bonus" LB(i) = min(1.0, 0.01 x 2^(i-1)) (p. 7).
- The length bonus rewards longer chains. The 0.01 and the doubling are fixed hand-picked numbers; the paper gives no reason for them (p. 7).
- Efficient calculation: sum chains grouped by length, like a power iteration. Proof is said to be in Appendix A (p. 7).
- Appendix A is not in this PDF. The PDF ends at the reference list on p. 12. The error-bound proof cannot be checked from this file.
- In plain words: it is a personalised random walk. A walker starts at an event (picked by importance), moves "toward the cause" along weighted edges, and at each step may stop. The score of an event is how often walkers stop there. Longer walks get a bonus.

#### 4.4 Training and testing (p. 7-8)

- Loss = minus the expected CoE score of the true root cause event (Eqn. 3, p. 8). Adam optimizer with L2 penalty (p. 7).
- "In online mode, training can be regularly conducted, with incidents accumulating over time" (p. 8). Not evaluated.

#### 4.5 Integration of human knowledge (p. 8)

- SREs can read and edit Rs, Rd and S. A large link weight means one event likely triggers another; a large importance means the event needs close monitoring (p. 8).
- The authors say the learned graph alone already beats a fully manual graph, and this section only says edits are possible (p. 8). No experiment tests SRE edits on top of the learned graph.

### 5. Evaluation

#### 5.1 Experimental design (p. 8-9)

- RQs: effectiveness (RQ1), ablation (RQ2), interpretability (RQ3) (p. 8).
- Dataset: 5,000+ services, three data centers, 185M users. Events from 46 monitoring signals per service, aggregated from 800,000 signals (p. 8). Two subsets: Service (service-level incidents, e.g. connection stacking) and Business (customer/business impact incidents, e.g. failed interactions) (p. 8). 170 and 782 incidents, Jan. 2020 to Apr. 2021, "evenly split for training and testing through multiple rounds of random splitting" (p. 8).
- How events are generated from the 46 signals is not described. The event extractor is the real "sensor" and it is not shown.
- Baselines (p. 8): Groot (manual graph), Groot with NEG, PageRank on NEG, GCN, GAT, GraphSAGE. The GNNs treat RCA as binary node classification, with BERT embeddings of event name and service name as node features (p. 9).
- Metric: top-1 and top-3 accuracy (p. 9).
- Cost (p. 9): i9-9980HK CPU, 11 GB GTX 1080 Ti, 32 GB RAM. Training about 45 minutes per dataset. Inference 4.06 s per Business incident (18.73 events on average) and 2.16 s per Service incident (14.70 events). Groot: 2.98 s and 3.16 s. Model size 52.06 KB (p. 9).

#### 5.2 RQ1 Effectiveness (p. 9)

- Learning rate 4e-5, "few parameters"; five repeated runs gave the same top-1 and top-3 (p. 9).
- Groot beats most baselines, but Groot without its manual graph drops a lot (p. 9).
- CoE vs Groot: +5.3 top-1 and +6.8 top-3 on Service; +4.3 top-1 on Business (p. 9). These are percentage points, not relative gains. On Business top-3 the gain is only 0.6 points (96.6 vs 96), which the text does not mention.
- CoE beats "CoE with MEG" (expert graph). The authors write that this "implies that CoE's ability to encapsulate causality surpasses that of human expertise" (p. 9). They credit continuous weights over binary expert edges (p. 9).

#### 5.3 RQ2 Ablation (p. 9-10)

- Removing a bonus term means setting it to 1 (p. 9).
- Learning S gives a large gain; Rd a modest gain; Rs is the big one on Service, which the authors read as "incidents within this dataset are typically associated with a single service" (p. 9).

#### 5.4 RQ3 Interpretability (p. 10)

- One real case (Fig. 2a, 10 events in several services) answers three SRE questions (p. 10):
  1. How do events influence each other? Edge 2→3 gets weight 0.07, much lower than 2→5, so event 2 is more likely caused by event 5. Irrelevant links get zero weight after training (p. 10).
  2. How did the model reach its answer? Table 6 shows per-step scores. Events 7, 8, 9 fade within one or two steps. Event 6 grows: its share is 42.4% at i=2, 42.5% at i=3, 96.1% at i=4. Final scores C[2] = 0.00035, C[4] = 0.00145, C[6] = 0.01214 (p. 10).
  3. How suspicious is a given chain? With k = 0.195: p(5→6) = 0.00018; p(0→1→2→5) = 0.000679; p(0→1→2→5→6) = 0.00595; p(0→1→2→3→4) = 0.00237; p(0→1→8) = 0; p(7→8) = 0.000722 (p. 10).
- No user study. No SRE was asked whether these numbers helped.

### 6. Conclusion

- CoE is a "white-box" algorithm; 952 real incidents from SRE records; future work = unsupervised or active learning (p. 10). No threats-to-validity or limitations section exists.

### Appendix A

- Referenced on p. 6 and p. 7 for the error-bound proof, but not present in this PDF (12 pages, ends with references on p. 12). To verify whether it is in an arXiv version or the code repo.

## Tables and figures explained

All figures and tables below were viewed as page images (p. 2, 5, 6, 9, 10).

- **Fig. 1 (p. 2):** metrics (CPU usage, GC frequency), a trace (service C to D, response 500), a log line (exception in service E) and operation activities become typed events (High CPU Usage, High GC, Service Client Error Spike, Exception Raised, Server Scaling, Code Deployment, Config Change). Shows the input format only; no result.
- **Fig. 2 (p. 5):** (a) the learned graph for one real case: 10 events in 7 service boxes; red edge weights 0.07 to 1.81; blue importance 0.02 to 0.15. Note weights above 1 (1.78, 1.81): they are not probabilities until normalised at run time, so calling them "likelihoods" is loose. (b) the naive graph, many more edges including bidirectional pairs inside services. (c) the manual graph with binary edges. Visually, (a) keeps roughly the same edges as (c) plus 2→3 with a low weight; so the learned graph mostly agrees with the expert graph and adds graded strengths.
- **Fig. 3 (p. 6):** training and inference pipeline; the "SRE Knowledge (Optional)" box feeds edits into the overall graph.
- **Table 1 (p. 3):** authors' checklist of 18 prior methods. A positioning table, not a measured result.
- **Table 2 (p. 9), main results.** Top-1 / top-3, Service then Business:
  - PageRank 16.1/25.3, 1.2/1.8
  - GraphSAGE 62.2/78.1, 81.1/93.7
  - GAT 12.2/47.6, 60.5/79.2
  - GCN 29.3/57.3, 69.2/85.3
  - Groot without manual graph 17.1/48.8, 23.2/45.5
  - Groot (manual graph) 74/92, 81/96
  - CoE with manual graph 78.1/93.9, 78.7/95
  - CoE 79.3/98.8, 85.3/96.6
  - What it means: (1) the weighting matters more than the ranking algorithm. Groot drops from 74% to 17.1% without expert edges. (2) A random guess among ~14.7 Service events gives about 6.8% top-1; among ~18.7 Business events about 5.3% (my arithmetic from p. 9 event counts). PageRank on Business (1.2% top-1) is far below random, which suggests PageRank was run with an unhelpful direction or setup rather than being a fair baseline. (3) GraphSAGE is strong on Business (81.1% top-1, only 4.2 points under CoE), so on the bigger dataset a plain GNN is close. (4) Service test set size: most Service percentages are multiples of 1/82 (79.3% = 65/82, 78.1% = 64/82, 62.2% = 51/82, 51.2% = 42/82), so the test half has about 82 incidents (my inference, not stated). Then "CoE beats the expert graph" on Service (79.3 vs 78.1) is one incident. On Business (85.3 vs 78.7, about 390 test incidents) the gap is real in size.
  - Groot numbers are printed rounded (74%, 92%, 81%, 96%) unlike all other rows. It is not said whether Groot was re-run on the same splits or the numbers were taken from the Groot paper.
- **Table 3 (p. 9), bonus terms.** Dropping the length bonus costs 0 top-1 / 2.5 top-3 on Service; dropping the out-edge bonus costs 3.7 top-1 on Service (= 3 incidents if test is 82). Effects are small, 0.5 to 4.9 points.
- **Table 4 (p. 9), add components one by one.** Naive CoE 31.7/64.6 (Service), 71.7/90.3 (Business). +bonus terms ~+1. +learn S: Service 51.2 (+18.2), Business 82.1 (+10.0). +learn Rd: no top-1 change on Service. +learn Rs: Service 79.3 (+28.1). Meaning: on Service, nearly all gain is from S and Rs (intra-service weights). On Business, naive CoE is already 71.7%, so the graph shape alone carries a lot; learning adds about 14 points.
- **Table 5 (p. 10), remove one component.** Without Rs, Service falls to 51.2% top-1 (-28.1). Without S, -3.7. Without Rd, -1.2 (one incident). On Business every single removal costs at most 1.9 points top-1. Meaning: components overlap; S looks big in Table 4 but small in Table 5, so its effect depends on the order. There is a typo "83.4s%" in the last row.
- **Table 6 (p. 10), per-step chain contributions for the Fig. 2a case.** Shows how the score mass moves. Event 6's Q values at i=1..4 are 0.018, 0.092, 0.104, 0.074. I can reproduce the 96.1% share at i=4 (0.074 / (0.074 + 0.003)) but not the 42.4% (i=2) and 42.5% (i=3) shares from the printed column values (I get about 29% and 53%). Either the shares use a different base or there is an error. Minor, but it weakens the "worked example" as an exact explanation.

## Key findings to cite (with page numbers)

- CoE: 79.3% top-1, 98.8% top-3 (Service); 85.3% top-1, 96.6% top-3 (Business) (p. 1, 9).
- Groot with expert graph: 74% / 92% (Service), 81% / 96% (Business); without it: 17.1% / 48.8% and 23.2% / 45.5% (p. 9).
- CoE with learned weights beats CoE with an expert-configured graph: 79.3 vs 78.1 (Service top-1), 85.3 vs 78.7 (Business top-1) (p. 9).
- 952 incidents (170 Service, 782 Business), Jan 2020 to Apr 2021, 5,000+ services, 46 signals per service (p. 8, 10).
- Labels from keyword search over SRE remediation tickets (p. 5).
- Inference 2.16 s (Service) and 4.06 s (Business) per incident; 45 min training; 52.06 KB model (p. 9).
- Learning intra-service weights Rs moves Service top-1 from 51.2% to 79.3% (p. 9-10).

## Quotable sentences

> "This finding implies that CoE's ability to encapsulate causality surpasses that of human expertise." (p. 9)

> "The labels are obtained via a keyword search within the tickets." (p. 5)

> "Its parameter structure should ideally have a clear and intuitive physical meaning that aligns with the knowledge of SREs, such that SREs can easily improve the performance of the algorithm model by modifying the parameters based on their operational experience." (p. 2)

> "the manual configuration required in these methods introduces an extra workload for SREs" (p. 2)

## Methodology weaknesses and things glossed over

- **"Beats human expertise" rests on thin evidence.** On Service the gap is 1.2 points, about one incident of ~82. Only Business shows a real gap. No significance test, no confidence interval (p. 9).
- **Random split, not time split.** Incidents from 2020-2021 are split at random (p. 8). Recurring incidents of the same type can appear in train and test. A learned per-event-type weight then memorises "this event type is usually the root cause". This inflates results compared with a forward-in-time split.
- **"Multiple rounds of random splitting" but one number.** No variance across splits is reported. The "same result in five repeats" is about training stability, not split variance (p. 8-9).
- **Label quality.** Root causes come from keyword search in tickets (p. 5). No check of label accuracy. If labels are noisy, both CoE and baselines are scored against noise.
- **Event extraction is hidden.** The 46 signals per service and the rules that make events are not described (p. 8). The root cause must already be one of the detected events; incidents where the root cause has no event are out of scope and are not counted.
- **Unseen events are not handled.** Section 4 promises it (p. 5) but no text addresses it. A new event type has no learned weight. This is the cold-start problem for any new fault type.
- **Baselines may be weak.** PageRank on Business is below random (1.2%) (p. 9). GNNs use BERT name embeddings on a few hundred graphs; tuning is not described. Groot numbers are rounded and their origin (re-run or copied) is not stated.
- **Appendix A missing.** The error-bound proof is cited but not in the published 12-page PDF (p. 6, 7).
- **Interpretability is shown, not tested.** One case (p. 10). No user study, no measure of whether SREs act faster or better. Learned "likelihoods" exceed 1 (Fig. 2a, p. 5), so their meaning is not a clean probability.
- **"Causal" is a naming choice.** Weights are fitted to rank the labelled root cause high. Nothing ensures they reflect true cause and effect; they could reflect co-occurrence plus label habits.
- **Hand-picked constants.** Length bonus 0.01 x 2^(i-1), alpha 0.2, T 100 (p. 6-7); only the bonus on/off is ablated.
- **No threats-to-validity section.** Single company, single system; no public data.
- **Output is only "which event".** It does not give the mechanism, the fix, or evidence beyond chain scores.

## Open questions the paper leaves

- Does CoE hold up on a time-ordered split, and on incident types never seen in training? Our frozen dev/test split by problem could test the second (held-out problem families).
- How accurate are keyword-derived ticket labels? Our injected faults have exact ground truth, so we avoid this question but cannot answer it for them.
- Does editing the learned graph by SREs improve accuracy? Not tested by them. Not something we test either.
- How sensitive is CoE to the event extractor? Partly answerable: with our kernel-derived signals we could vary the event thresholds and measure CoE.
- Can a learned graph explain the mechanism, not just rank an event? Our blueprints give mechanism + evidence + limits; a comparison could show the gap.
- What happens with few incidents per type? We have roughly 13 runs per problem (1079 runs / 79 problems); CoE was trained on 85 to 391 incidents per dataset.

## How we can use it

- **Related-work sentence (draft):** Event-based RCA methods turn multi-modal data into typed events and rank them on an event-causal graph, either written by experts (Groot) or learned from labelled past incidents (Chain-of-Event; Yao et al., 2024). These methods output a root-cause event; our blueprints instead encode a full diagnosis procedure over kernel traces, with a decision rule, evidence and stated limits, and they need no labelled incident history for a new problem type.
- **How it encodes expert knowledge, and how ours differs:**
  - CoE: expert knowledge = two number tables (event pair weights, event importance). Learned from tickets; editable. Knowledge is "event A tends to cause event B", with no mechanism.
  - Ours: expert knowledge = written procedure (root cause, mechanism, signal, decision rule as a tool, evidence, limits). Not learned; validated on data. Gives the "why" and the check.
  - CoE's strongest claim (learned > expert) is a threat to us. Our answer: (1) their gap on Service is one incident; (2) their expert graph is binary edges, not a procedure; (3) learning needs many labelled incidents per event type, which a new fault type does not have; (4) CoE cannot produce a mechanism or a remediation-ready explanation.
- **Could it serve as a baseline?** Possible, with work:
  - Code is public (p. 1). Input = per-incident event lists with service and timestamp + call graph + labelled root-cause event.
  - We would need an event extractor from our data: per-container events such as "high run-queue latency", "cgroup CPU throttle", "syscall error spike", "high futex wait", plus metric/log events. The extractor design would decide the result, so a reviewer may say we built a weak extractor. Using the same thresholds our blueprint tools use is fair, but then CoE inherits our expert signals.
  - Label mismatch: CoE picks one event; our ground truth is a problem type (and often a service). We would score "top-ranked event maps to the correct problem type/service".
  - Train on our dev split, test on held-out test split. Report top-1/top-3 next to the selector and the agent. A held-out-problem test (problem types not in training) would show CoE's cold-start limit directly.
  - Cheap: CPU-only, seconds per incident, 45 min training on their data (p. 9). Fits the laptop; no GPU job needed.
- **Method to borrow:** top-1/top-3 as a selector metric; the "with vs without expert knowledge" design (Groot with and without manual graph) is the same shape as our correct / wrong / no blueprint experiment; per-component ablation tables.
- **Compare with our results:** Their naive graph alone gives 31.7% (Service) and 71.7% (Business) top-1 (p. 9), and expert knowledge lifts Groot from 17.1% to 74% (p. 9). This is a classic-RCA data point that expert knowledge gives a large gain, which matches the direction of our "no blueprint vs correct blueprint" result.
- **Weakness or reviewer comment of ours it helps fix:** Reviewer: "why not learn the diagnosis instead of hand-writing 74 blueprints?" Cite CoE as the learned alternative and state what it needs (hundreds of labelled incidents, an event extractor, seen event types) and what it cannot give (mechanism, evidence, limits). Also use its leakage weakness (random split) to justify our frozen dev/test protocol. Plan ids: none given in my brief; to map in PLAN.md.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Observability data: yes. Metrics, logs, traces and operation records turned into events (p. 2, 4). No kernel traces. Kernel-level signals (scheduler, syscalls, page faults) are not mentioned; CPU and GC metrics are the lowest level shown (p. 2).
- Our kernel traces could feed the same event abstraction (WHAT/WHEN/WHERE per container), which is how CoE could become a baseline.
- Agentic RCA: no link. CoE is a non-LLM learned ranking model. It is relevant as the classic, interpretable counterpoint to LLM agents and as an argument about learned vs written expert knowledge.

## To verify

- Whether this paper is in the FSE 2024 industry track (the PDF says only "FSE Companion '24"; not stated which track).
- Whether Appendix A (error-bound proof) exists in an arXiv version or the GitHub repo.
- Whether the eBay incident data is released with the code (the paper does not say).
- Whether the Groot row in Table 2 was re-run on the same splits or copied from the Groot paper.

## Terms

- Event-based RCA: root cause analysis that first turns raw metrics, logs and traces into short typed events (what, when, where) and then reasons over those events.
- Event-causal graph (ECG): a graph where nodes are events and directed edges say which event may have caused which, with weights for strength.
- Naive event-causal graph (NEG): an unweighted graph linking every pair of events in the same or calling services; it includes many false links.
- Causal link weight (Rs, Rd): a learned number saying how likely one event type is caused by another, inside one service (Rs) or across services (Rd).
- Event importance score (S): a learned number saying how likely an event type is to start a fault chain.
- Event chain: a path of causal links from a symptom event back to a possible root cause event.
- Top-k accuracy: the share of incidents where the true root cause is among the k highest-ranked candidates.
- PageRank: a graph ranking method that scores nodes by how often a random walk visits them.
- GCN / GAT / GraphSAGE: three common graph neural network types that learn node features from neighbours; GAT adds attention weights, GraphSAGE generalises to unseen graphs.
- Groot: an earlier eBay event-graph RCA method that uses expert-written rules to decide which event can cause which.
- Remediation ticket: the record an SRE writes when fixing an incident, here used as the source of root-cause labels.
- Random vs time split: random split mixes past and future incidents across train and test; a time split trains only on older incidents, which is more realistic.
