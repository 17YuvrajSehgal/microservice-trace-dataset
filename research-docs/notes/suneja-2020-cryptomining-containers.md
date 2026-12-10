# Cryptomining detection in Kubernetes pods from syscall n-grams with explainable ML (Karn et al., 2021)

> File name note: the file is named `suneja-2020-...` as instructed. The real first author is **Rupesh Raj Karn**. Suneja is the 4th of 5 authors. The paper appeared online 6 Oct 2020 and is in the March 2021 issue (p. 1). Cite it as Karn et al., 2021.

## Citation

- **APA:** Karn, R. R., Kudva, P., Huang, H., Suneja, S., & Elfadel, I. M. (2021). Cryptomining detection in container clouds using system calls and explainable machine learning. *IEEE Transactions on Parallel and Distributed Systems, 32*(3), 674–691. https://doi.org/10.1109/TPDS.2020.3029088
- **In-text:** (Karn et al., 2021)
- **PDF:** `research-docs/papers/blueprint-references/future-blueprints/Cryptomining Detection in Container Clouds Using System Calls and Explainable Machine Learning.pdf`
- **Version:** Published journal version (IEEE TPDS, open access, CC BY 4.0, p. 1). Page numbers below are PDF pages 1–18; the printed journal pages are 674–691 (PDF p. 1 = journal p. 674). The appendix with the perf collection scripts is an online supplement, not in this PDF (p. 5).
- **Cite key:** karn2021cryptomining

```bibtex
@article{karn2021cryptomining,
  author  = {Karn, Rupesh Raj and Kudva, Prabhakar and Huang, Hai and Suneja, Sahil and Elfadel, Ibrahim M.},
  title   = {Cryptomining Detection in Container Clouds Using System Calls and Explainable Machine Learning},
  journal = {IEEE Transactions on Parallel and Distributed Systems},
  year    = {2021},
  volume  = {32},
  number  = {3},
  pages   = {674--691},
  doi     = {10.1109/TPDS.2020.3029088}
}
```

## Why it matters for our paper (2–4 lines)

It is the mechanism reference for a future `resource_abuse` blueprint: a hidden process in a container burns CPU (here, a cryptominer) and steals it from the real service. It shows that kernel-level data (syscalls via `perf`) can separate miners from other CPU-heavy apps, and it lists the syscalls only miners used. It is a black-box classifier plus post-hoc explanation (SHAP/LIME), so it is a clean contrast to our written, expert-style blueprint with a verdict rule. Use in related work (kernel-trace security/anomaly detection) and in the blueprint's mechanism and limits sections.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + empirical (security anomaly detection) |
| Data source | Linux syscall traces collected with `perf` on pods (p. 5) |
| Scope (country, system, domain) | Single-node Kubernetes (minikube) on an Ubuntu 16.04 VM; container cloud security (p. 3) |
| Period | Not stated. Docker images accessed Aug 2019 (refs, p. 17) |
| Sample size (N, unit) | 16 pods: 8 "cryptominer" images + 8 benign CPU-heavy workloads (p. 4); one 1-minute capture per pod (p. 7, p. 9); 312,497 non-overlapping 35-syscall frames (135,686 normal + 176,811 anomalous, p. 8) |
| Main method | Syscall IDs cut into non-overlapping 35-grams; frames classified by decision tree, XGBoost, feed-forward ANN, LSTM; explained by LIME, SHAP and an LSTM autoencoder (pp. 5, 7–13) |
| Evaluation (metric, baseline) | Frame-level accuracy, precision, recall, F1, Cohen's kappa, ROC AUC on a random 70/30 split (p. 8); no external baseline run |
| Main finding (one line, with number) | Default decision tree reaches 97.1% validation accuracy, kappa 0.94 (p. 9); 12 syscalls appear only in miners (p. 15) |

## Section-by-section notes

### Abstract
- Goal: detect pods that run a hidden cryptominer in Kubernetes by monitoring Linux syscalls, and explain the decision to the admin, because the admin must justify a disruptive action such as deleting or restarting the pod (p. 1).
- Several miner images and "numerous healthy cloud workloads" (p. 1). In reality there are 8 of each (p. 4).
- Explanations: SHAP, LIME, and a new autoencoder scheme for the LSTM. "Seven evaluation metrics" compare the models (p. 1). Note: these seven metrics rate the classifiers, not the explanations.

### 1. Introduction
- Threat: attackers swap a healthy image for an infected one on Docker Hub; miners share the CPU and memory of the pod with the real app, so the app slows down (p. 1). This "victim slowdown" is the performance angle relevant to us.
- Industry numbers cited from vendor reports: mining attacks up 29% from Q4 2018 to Q1 2019 (McAfee, p. 1); over 50,000 servers hijacked in the Nansh0u campaign (p. 1); +83% cryptomining attacks in 2018 (Kaspersky, p. 2). These are vendor figures, not measured by the authors.
- **1.1 Cryptomining signatures (p. 2).** Prior signals: power use, network traffic (miners contact a pool/botnet server and download files before mining; the traffic is unencrypted), OS process behaviour, Windows registry changes, and hardware performance counters (`perf`: page faults, instructions, cache misses). Tahir et al. [12] claim one common signature across all miners versus SPEC, CloudSuite, Parboil, Rodinia.
- **1.2 Motivation (p. 2).** In public cloud, tenants cannot read hardware counters. Syscalls are a proxy. Miners loop the same Proof-of-Work algorithm, so they should repeat particular syscall patterns. Admins need explanations, not black boxes. They also mention explanations could help "fault tracing" across pods (p. 2), but never do this.

### 2. Problem statement and contributions
- Prior syscall methods: histograms per time window [18], syscall semantics [19], flow graphs [20], Markov chains [21], weighted graphs [22] (p. 3).
- Claimed problems of these: manual work to interpret syscalls, trouble with many distinct syscalls in a short window, and platform dependence (32 vs 64-bit, distro) (p. 3).
- They argue ML finds a "sub-signature" more cheaply than extracting the longest common syscall sub-sequence (p. 3).
- Five contributions: automated detection in Kubernetes; real-time syscall extraction for pods; statistical and rule-based ML; two explanation mechanisms; comparison with metrics (p. 3).
- Fig. 1 (p. 3, seen as image): pods are scanned "through CPU usage, syscalls extraction, feature generation", ML classifies, an explanation is shown, then kubectl takes an automated action (disable, delete, rollback).

### Table 1 (literature comparison, p. 4)
- Prior works mostly report 93–100% accuracy with no explanation. "This work" is listed with **99.2%** accuracy and features "Syscalls, CPU usage" (p. 4). No result in the paper shows 99.2% (best is 97.1%, p. 9), and CPU usage is never a model feature. See weaknesses.

### 3. Proposed methodology
- Setup: minikube single-node cluster on Ubuntu 16.04 VM (p. 3).
- Miners: bitcoin, bytecoin, dash, litecoin, ethereum, zcash, ripple, vertcoin, chosen to cover SHA256, CryptoNight, X11, Lyra2RE, Equihash (pp. 3–4).
- They confirmed miners are CPU-heavy with `docker stats` (p. 4). They say CPU usage is a "good first-order metric" but causes false alerts on CPU-heavy healthy apps; syscalls are a "second-order metric" (p. 4).
- Benign: deep-learning image classification, MySQL stress, Cassandra stress, Spark (CloudSuite), single-node Hadoop map-reduce, Docker bench for security, graph analytics, media streaming. 8 benign to match 8 miners and avoid class imbalance (p. 4).
- Features: syscall list per pod cut into n-gram frames; 70:30 train/validation split (p. 5). PCA rejected as too slow for real time (p. 5).
- Four models: feed-forward NN, LSTM RNN, decision tree, XGBoost. Explanations: LIME for NN and tree, autoencoder for RNN, SHAP for XGBoost (p. 5). They claim to be the first to use these tools for container anomaly detection (p. 5).
- Fig. 2 (p. 5, seen): 16 workloads → `perf` → n-gram → miner frames label 1, normal frames label 0 → ML.
- Proposed remediation ladder (not implemented): restart pod; if mining persists, roll back to base image; if rollback fails, the base image is infected, so disable or remove (p. 5). Managing these actions is left as future work (p. 5).

### 4. Syscalls collection and anomaly detection challenges
- **4.1 Collection (p. 5).** `perf` collects raw syscalls per time window after `kubectl create`. "313 distinct syscalls" in 64-bit Linux (p. 5). Scripts are in the online appendix (not in this PDF). They mention strace, ptrace, and Sysdig (Sysdig premium needs a licence) (pp. 5–6).
- **4.2 Issues (p. 6).**
  1. Scalability: round-robin sampling, period T_pod = N·Δt (Eq. 1). Δt = 1 minute is "typically sufficient" because mining runs for days (p. 6). So with N pods each pod is watched for 1 minute every N minutes.
  2. Storage: Table 2. Bitcoin produced 554 MB / 2,038,829 syscalls in one minute; MySQL only 5 MB / 14,756 (p. 6). `perf` itself also uses a lot of memory (p. 6).
  3. Runtime overhead: Table 3, about 5% (p. 6).
  4. Security of the monitor: an attacker could kill `perf` on the host. If no syscalls arrive in a period while pods run, raise an alert that the monitor is compromised (pp. 6–7).
- **4.3 Challenges (p. 7).** VMs run many apps, so models need many features and give more false positives. Containers usually run one program, so "the anomaly can be detected by simply verifying that only previously existing binaries are executed" (p. 7). This is a simple rule a blueprint could use directly.

### 5. Machine learning implementation
- **5.1 Feature extraction (p. 7).** Each pod sampled for 1 minute, N = 16, span 16 minutes. The authors say the average gap between syscalls (Table 2) cannot separate miners from benign apps, and timing would "confuse the model", so they drop timing, arguments, stack addresses and kernel name, and keep only the syscall ID sequence (p. 7). Non-overlapping n-grams are used because overlapping ones repeat frames, train slower and overfit (p. 7). n = 35 chosen as the value with maximum recall; metrics are flat between n = 25 and 45 (pp. 7–8). A dip at n = 50 is called overfitting and a "local maximum for the loss" (p. 8).
- Labels: 0 normal, 1 miner; frames concatenated into one table of 35 columns; 70:30 split (p. 8). The split is over frames, not over pods.
- **5.2 Metrics (p. 8–9).** Accuracy, loss, precision, recall, F1, Cohen's kappa, ROC AUC.
- **5.3 Decision tree (p. 9).** sklearn defaults. Train 99.6%, validation 97.1%.
- **5.4 XGBoost (p. 9).** Defaults. Train 89.3%, validation 89.4%.
- **5.5 Feed-forward ANN (p. 9).** 35-30-10-1, ReLU, sigmoid, Adam; tuned with AutoKeras. Train 81.1%, validation 79.7%. Neuron sweeps (Figs. 4–5) change little.
- **5.6 LSTM RNN (pp. 9–10).** One layer of 80 LSTM units; own search script (AutoKeras does not support RNN). Train 79.99%, validation 78.90%. Sweep 20–200 units (Fig. 6) changes little. Conclusion: NNs are worse than the tree models (p. 10).

### 6. Machine learning explainability
- **6.1 SHAP for XGBoost (pp. 10–12).** Force plots per frame (Fig. 7); 5000 frames from Vertcoin (Fig. 8) and MySQL (Fig. 9) stacked. Base value 0.6541. Pod-level rule: call the pod a miner if enough frames score above base value. "Typically" 60–70%, they use 75% (p. 12). No pod-level accuracy is reported for this rule.
- **6.2 LIME for ANN and decision tree (p. 12).** Top-10 feature rules shown (Figs. 10–11). They state that SHAP and LIME "give the same explainability result" for the same input (p. 12), with no evidence. They say a decision-tree picture has "little added value" because all features are syscalls (p. 13).
- **6.3 LSTM autoencoder (pp. 13–14).** One encoder, two heads: reconstruct input and classify (Figs. 12–14). Reconstructions in training are saved as signatures S_miner and S_normal. A pod is a miner if more than half its frames are predicted miner (p. 13) (a different threshold from the 75% in 6.1). If the classifier and the reconstruction agree, the result is "trusted". Training loss is unstable (Fig. 15). They admit convergence problems hurt the explanation (p. 13).

### 7. ML performance comparison (p. 14)
- Table 6 on an AWS m5d.xlarge (4 cores). CPU and memory taken from `htop` and `free -m`, max per second during training (p. 14). Tree models are faster and more accurate; SHAP and LIME recommended over the autoencoder (p. 14).

### 8. Syscalls analysis and discussion
- **8.1 (pp. 14–15).** Set analysis over all syscall IDs seen: |W_miner| = 100, |W_normal| = 116, |Sig_miner| = 12 (only miners), |Sig_normal| = 28 (only benign), |Sim_miner| = 7 (used by every miner), |Sim_normal| = 1 (used by every benign app), |Sig_confuse| = 88 (shared) (p. 15).
  - Sig_miner = {288, 98, 35, 293, 263, 264, 47, 23, 25, 187, 285, 286} (p. 15).
  - Sim_miner = {1, 3, 228, 41, 42, 55, 202}; Sim_normal = {1} (p. 15).
  - The paper gives only numbers. Our decoding with the x86_64 table (to verify against the table they cite, [71]): Sig_miner = accept4, getrusage, nanosleep, pipe2, unlinkat, renameat, recvmsg, select, mremap, readahead, fallocate, timerfd_settime. Sim_miner = write, close, clock_gettime, socket, connect, getsockopt, futex.
- **8.2 Discussion (p. 15).** The 12 miner-only syscalls could go into a seccomp profile, so a miner would be killed without ML; Falco (Sysdig) has mining rules based on commands and ports (p. 15). But fixed rules can kill a healthy app that later needs those syscalls, and a new miner may use no unique syscall (Sig sets empty); then only sub-sequence patterns separate them (p. 15). Adversaries can inject random syscalls to fool the model; training should include such noise and the model should learn continuously (p. 15). Concept drift: syscall mix of apps changes over time; they suggest progressive learning (p. 15).

### 9. Conclusion (p. 16)
- Restates: accuracy "more than 78 percent" across models, decision tree "more than 97 percent"; SHAP and LIME most efficient; LSTM autoencoder least usable (slow training, unstable convergence).

### Acknowledgments and author bios (pp. 16, 18)
- Joint Study Agreement between IBM Research and Khalifa University (p. 16). Nothing technical.

## Tables and figures explained

All figures and tables below were viewed as page images (pp. 3, 4, 5, 8, 9, 10, 11, 12, 13, 14).

- **Table 2 (p. 6): raw syscall volume per pod in one minute.** Bitcoin 554 MB, 2,038,829 syscalls (one every 29 µs); Hadoop 480 MB, 1,656,599; Cassandra 246 MB, 910,472; Vertcoin only 8 MB, 28,850; MySQL 5 MB, 14,756. Meaning: syscall rate does not separate miners from benign apps. Miners span from the highest rate (Bitcoin) to near the lowest (Vertcoin). Only 10 of 16 pods are listed (no Ethereum, Zcash, Ripple, Spark, Docker-bench, media-streaming). Bitcoin at 34,000 syscalls/s is strange for a pure hash loop, which does few syscalls. It fits a blockchain node doing network and disk work better (see weaknesses).
- **Table 3 (p. 6): `perf` overhead on job time.** Docker-bench 30 → 31 s (3.33%), Hadoop 81 → 84 s (3.7%), Spark 18 → 20 s (11.11%), Graph-analytics 933 → 944 s (1.11%). The "approximately 5 percent" (p. 6) is the mean of these four single runs (4.8%). One run each, second-level resolution: a 1 s change on a 30 s job already makes 3.3%. The Spark 11% shows overhead depends on the syscall rate. These are weak numbers.
- **Fig. 3 (p. 8): LSTM metrics vs n (10 to 60).** Accuracy about 0.79, F1 about 0.84, recall about 0.95, precision about 0.74, kappa about 0.55, flat from n = 10 to 45. At n = 50 recall falls to about 0.66 and precision rises to about 0.84, then recovers at 55. Meaning: the window size hardly matters; the n = 50 spike looks like one unstable training run (no repeats), not a real effect.
- **Table 4 (p. 8): overlapping vs non-overlapping 35-grams, LSTM.** Overlapping gives about 35x more frames (4.7M vs 136K normal), validation accuracy 80.10% vs 78.90%, kappa 0.604 vs 0.549, AUC 0.903 vs 0.867, but training time 895 s vs 31 s. Meaning: overlapping is a little better on every metric, about 1–5 points; the authors call this "without any significant improvement" (p. 8), with no repeats or test. Class mix: 176,811 / 312,497 = 56.6% anomalous, so always guessing "miner" gives 56.6% accuracy. The RNN's 78.9% is only about 22 points above that.
- **Table 5 (p. 9): main validation results.** Decision tree 97.1% acc, P/R/F1 0.97, kappa 0.94, AUC 0.97. XGBoost 89.4%, kappa 0.78. ANN 79.7%, precision 0.746, recall 0.970, kappa 0.567. LSTM 78.9%, precision 0.737, recall 0.973, kappa 0.549. Meaning: the NNs call almost every miner frame a miner but about a quarter of their "miner" calls are benign frames. That is exactly the false-alarm problem the paper says syscalls should fix (p. 4). The tree's 97.1% is per 35-syscall frame on a random split of frames from the same 1-minute captures, so it may reflect memorising each app's frames rather than "miner-ness". Odd detail: default XGBoost (89.4%) is worse than a default single tree (97.1%). Usually boosting is at least as good, which hints the default XGBoost depth limit cannot memorise frames as the unlimited tree can.
- **Figs. 4–6 (pp. 9–10): neuron and LSTM-unit sweeps.** Lines are flat. Recall 0.9–0.98, precision 0.74–0.81, kappa 0.55–0.68. One LSTM point at 100 units drops recall to about 0.79. Meaning: model size is not the bottleneck. The features (raw syscall IDs as numbers) are.
- **Fig. 7 (p. 11): SHAP force plots for 3 frames.** Values shown are syscall IDs. Sample 1 (output 0.82, miner) is pushed up by many positions equal to 96 (gettimeofday by x86_64 numbering, our decoding). Sample 2 (0.76) is mostly 228 (clock_gettime) and 202 (futex). Sample 3 (0.24, normal) also contains many 96s but is pushed down. Meaning: SHAP explains "position F5 equals 96", which is not a human-readable reason. A frame position in a non-overlapping window has no meaning on its own.
- **Figs. 8–9 (p. 11): 5000 stacked SHAP explanations.** Vertcoin: most frames sit around 0.75–0.8, above the 0.6541 base, but the last roughly 1000 frames fall below the base. MySQL: all frames below about 0.6, falling to about 0.2. Meaning: MySQL is cleanly normal, but about 20% of Vertcoin frames look normal. That is why a pod-level vote (75% of frames) is needed. The figure is read by eye; the paper gives no counts.
- **Figs. 10–11 (p. 12): LIME bars.** Rules like "F1 <= 45", "96 < F7 <= 202", "F16 > 202", weights 0.02–0.09. Meaning: the models split on numeric ranges of syscall IDs. A rule like "ID between 96 and 202" groups unrelated syscalls only because their numbers are close. This shows the IDs are treated as ordered numbers, which is a modelling error.
- **Figs. 12–14 (p. 13): LSTM classifier, autoencoder, composite flowchart.** Architecture diagrams; no results.
- **Fig. 15 (p. 14): autoencoder training loss.** 57,000 at epoch 1, 87,000 at epoch 3, 2,000–22,000 afterwards, about 2,000 at epoch 10. Meaning: very unstable training in 10 epochs. It supports the authors' own claim that this explanation is not reliable.
- **Fig. 16 (p. 14): two reconstructions.** Input "3, 96, 96, ..." is reconstructed as roughly 95.8, 96.06, ..., with some misses (for example 45 → 45.23 but 2 → 2.04 and 0 → 0.2). Second input "232, 5, 1, 40, ..." is reconstructed close. Meaning: reconstruction of a 35-number sequence is easy; it says nothing about why a frame is a miner.
- **Table 6 (p. 14): cost.** Tree trains in 2.7 s and predicts in 0.02 s, CPU 97%, 243 MB. XGBoost 18.7 s / 0.25 s, 165%, 367 MB. ANN 35.1 s / 2.0 s, 335%, 182 MB. LSTM+AE 1340 s / 7.6 s, 385%, 242 MB. Meaning: the cheapest model is also the most accurate, so nothing here needs a neural net. The resource numbers are peak `htop`/`free` samples on a 4-core VM, one run.

## Key findings to cite (with page numbers)

- Default decision tree: 97.1% validation accuracy, Cohen's kappa 0.9403, ROC AUC 0.9701 on 35-syscall frames (p. 9).
- XGBoost 89.4%; feed-forward ANN 79.7%; LSTM 78.9% validation accuracy (p. 9).
- Neural models have recall about 0.97 but precision about 0.74 (p. 9).
- 12 syscalls are used only by miners and 28 only by benign apps; 88 are shared; 7 syscalls are used by every miner (p. 15).
- Syscall-level `perf` collection added about 5% to job completion time (4 workloads, 1.11–11.11%) (p. 6).
- Bitcoin pod produced 2,038,829 syscalls (554 MB) in one minute; MySQL 14,756 (5 MB) (p. 6).
- Syscall inter-arrival time could not separate miners from benign apps (p. 7).
- Pod verdict rule: 75% of frames above SHAP base value (p. 12); for the autoencoder variant, more than half of frames (p. 13).

## Quotable sentences

> "Although it is a good first-order metric, some healthy application might be CPU-intensive and show significant changes in CPU usage, creating false alerts or in the worst case, triggering the disabling of an important healthy workload. Syscalls provide a second-order metric." (p. 4)

> "In public cloud computing services, access to the hardware resources is typically not available to the customer. Instead, the Linux-kernel system calls at the operating system level can be used as a proxy to signal the possibility of threat in a running container." (p. 2)

> "the anomaly can be detected by simply verifying that only previously existing binaries are executed in those containers." (p. 7)

> "Note that it is not possible to differentiate between mining and benign applications using these time intervals." (p. 7)

> "In the scenario when we are given the sequence of syscalls from an unknown pod ... we use the more aggressive threshold of 75 percent" (p. 12)

## Methodology weaknesses and things glossed over

- **Leakage from a random frame split.** Frames from the same 1-minute capture of the same pod go to both train and validation (pp. 8–9). Adjacent frames of one app are near copies. So 97.1% can mean "recognises these 16 apps", not "recognises mining". There is no leave-one-miner-out or leave-one-app-out test, and no unseen benign workload. This is the main threat to every number in Table 5.
- **Tiny data.** One 1-minute capture per pod, 16 pods, one VM, one run (p. 9 table note, p. 7). No repeats, no variance, no confidence intervals.
- **Are the "miners" mining?** The image references are full-node or wallet repositories (for example `amacneil/docker-bitcoin`, `ethereum/go-ethereum`, `ripple-wallet`, `zcash/zcash`, refs [41]–[48], p. 17). Such images may sync a blockchain (network plus disk work) rather than run a proof-of-work loop. The miner-only syscalls (accept4, recvmsg, fallocate, renameat, readahead, by our decoding) fit a node writing a chain database better than a hash loop. The paper never shows that hashing was happening, only that the containers were CPU-heavy by `docker stats` (p. 4). To verify by looking at the images.
- **Syscall IDs used as numbers.** Trees and NNs split on numeric ranges of IDs, for example "96 < F7 <= 202" (p. 12). Syscall IDs are categories; their order means nothing. Bag-of-syscalls or one-hot encoding would be the normal choice.
- **Position features are arbitrary.** With non-overlapping windows, "feature F5" is just the 5th syscall of an arbitrary cut. SHAP and LIME attribute to these positions (pp. 11–12), so the "explanations" do not tell an admin anything they could act on.
- **Explanations are never evaluated.** No user study, no fidelity or stability test. The claim that SHAP and LIME give the same result (p. 12) has no evidence. The abstract's "seven evaluation metrics ... to compare ... the explainable models" (p. 1) measure classifier accuracy only.
- **Table 1 claims 99.2% accuracy and "Syscalls, CPU usage" features for this work (p. 4).** Neither appears in the results. The best reported accuracy is 97.1% (p. 9), and CPU usage is not a model feature.
- **No pod-level result.** The real decision is per pod, using a 75% vote (p. 12) or a 50% vote (p. 13). Both thresholds are stated but never scored. Detection delay is also not reported.
- **No baseline.** They argue CPU usage gives false alarms (p. 4), but never run a CPU-threshold baseline, a syscall-histogram baseline [18], or a seccomp/Falco rule baseline (p. 15). So we cannot tell how much the ML adds.
- **Overhead claim is thin.** 4 workloads, one run each, whole-second timing (p. 6). Spark at 11% is set aside in the 5% average. Sampling 1 minute in N also means a miner that pauses when watched, or a short-lived one, is missed. Mining "for days" is assumed (p. 6).
- **Weak NN tuning story.** Precision about 0.74 with recall about 0.97 for both NNs (p. 9) means a threshold problem. No precision/recall trade-off or threshold sweep is shown.
- **Old and toy platform.** minikube on Ubuntu 16.04, one node (p. 3). No multi-tenant noise and no co-located real service whose slowdown is measured, although victim slowdown is the motivation (p. 1).
- **Adversarial evasion is discussed but not tested** (p. 15).

## Open questions the paper leaves

- Does the detector work on a miner or benign app it has never seen? Our work could not answer this directly (we have no miners yet), but our held-out test split is the protocol that would.
- How much does the miner hurt co-located services (latency, run-queue wait, CPU throttling)? Not measured. **Our kernel traces could answer this**: `sched_switch` / `sched_wakeup` latency of the victim service while a CPU hog runs in a neighbour container.
- Does scheduler data (time on CPU, voluntary vs forced context switches) separate miners from CPU-heavy apps better than syscall IDs? The paper never used scheduler events. Our LTTng profile records them, so a `resource_abuse` blueprint could test this.
- Would a simple rule (new binary exec'd in a container plus sustained CPU plus outbound connect) match the ML? Not tested. A blueprint decision rule could be scored against it.
- What is the per-pod detection delay with round-robin sampling (N·Δt)? Not measured.

## How we can use it

- **Related-work sentence (draft):** Karn et al. (2021) detect cryptominers in Kubernetes pods by classifying fixed-size windows of syscall IDs collected with `perf`, and explain the decision afterwards with SHAP and LIME. Their explanations are attributions to positions in a syscall window; our blueprints instead state the mechanism and a checkable decision rule in advance, and the agent reports the kernel evidence behind each verdict.
- **Method to borrow:**
  - The set-difference idea (Sig_miner, Sim_miner, Sig_confuse, Eqs. 8–14, p. 14–15) is a cheap, readable check: which syscalls does the suspect process use that the service's baseline never uses?
  - "Only previously existing binaries should run in a single-app container" (p. 7) as a first blueprint check via `sched_process_exec`.
  - The "monitor went silent" alert (p. 7): if a run's kernel trace has no events for a running container, flag the trace, not the app.
- **Compare with our results:** Not directly; different task (security detection vs performance RCA) and no shared data. We can contrast evaluation: they use a random frame split with no held-out workloads, while we use a frozen dev/test protocol with held-out runs.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask why we write blueprints instead of training a classifier on kernel events. This paper is a direct example of the classifier route: high frame accuracy, but explanations that are syscall positions an admin cannot act on, and no held-out test. It supports our argument for explicit mechanisms. It also warns us: if we add a `resource_abuse` blueprint, we must show it does not flag legitimate CPU-heavy services (their false-alarm concern, p. 4). PLAN.md ids: none known, to verify.

### What a `resource_abuse` blueprint should check (kernel events and signals)

Derived from this paper's mechanism plus what our LTTng profile already records. Items marked (paper) are from the paper; the rest are our inferences and must be proven on our data before use (evidence-first rule).

1. **Who is using the CPU, per container.** `sched_switch` (prev/next tid, comm) and `sched_stat_runtime` grouped by cgroup / container. Look for a process whose CPU share is high and steady for the whole run. (paper: CPU-heavy, `docker stats`, p. 4; paper says CPU alone gives false alarms.)
2. **Is the CPU use "pure compute"?** Ratio of CPU time to syscalls for that process. A real hash loop does very few syscalls per CPU-second and is mostly preempted (`prev_state` = R in `sched_switch`), not sleeping. Benign CPU-heavy services (DB, Spark) make many I/O syscalls and sleep often. (our inference; the paper's Table 2 says raw syscall rate alone does not separate them, p. 6–7.)
3. **Unknown process in the container.** `sched_process_exec` / `sched_process_fork` with a binary name not in the service's baseline. (paper, p. 7.)
4. **Syscall mix vs baseline.** Syscalls used by the suspect process that the service never uses in normal runs (paper's Sig_miner idea, pp. 14–15). Miner-common set in the paper: write, close, clock_gettime, socket, connect, getsockopt, futex (our decoding, to verify). Heavy futex and clock_gettime/gettimeofday mixes appear in the SHAP examples (p. 11).
5. **Outbound connection to a pool.** `connect` syscall plus `inet_sock_set_state` / net events to an unusual remote port, early in the process life (paper: miners contact a pool/botnet server before mining, p. 2).
6. **Victim effect on the real service.** Run-queue wait of the service threads (`sched_wakeup` → `sched_switch` in), CPU migrations, and cgroup CPU throttling if a limit is set. This is what turns a security problem into a performance root cause. (our inference; paper names the slowdown, p. 1, but does not measure it.)
7. **Optional:** `power_cpu_frequency` / `power_cpu_idle` (available on our VM) to show cores never going idle.

Limits for the blueprint: a legitimate batch job looks like 1–2; the rule needs 3 or 4 or 5 to call it abuse. A miner that throttles itself (low CPU) will pass check 1.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on data: kernel-level syscall tracing of containers with `perf` (p. 5), the same layer as our LTTng kernel traces. Their overhead table (about 5%, p. 6) is a point of comparison for kernel tracing cost, though weak.
- Direct link on goal: explaining a kernel-data verdict to an operator before a disruptive action (p. 2). Our blueprints do this with a written mechanism and evidence; they do it with post-hoc ML attributions.
- Gap we fill: they ignore scheduler events and never measure the slowdown of the real service. A `resource_abuse` blueprint built on `sched_*` events can diagnose the performance effect, not just the presence of a miner.
- No LLM or agent link.

## To verify

- First author is Karn (not Suneja); the notes file name keeps "suneja-2020" as instructed. Year: online 2020-10-06, issue March 2021 (p. 1).
- Our decoding of the syscall numbers into names assumes the x86_64 table; the paper only cites a web table [71]. Check.
- Whether the "miner" images in refs [41]–[48] actually run proof-of-work mining or are full nodes/wallets.
- The online appendix with the `perf` scripts (link on p. 5) was not part of this PDF; not read.
- PLAN.md reviewer-comment ids this note supports.

## Terms

- Cryptomining / cryptojacking: using someone else's computer to compute cryptocurrency puzzles without permission.
- Proof-of-Work (PoW): the repeated hashing puzzle a miner must solve; it keeps the CPU busy in a tight loop.
- Pod: the smallest unit Kubernetes runs; one or more containers that share network and storage.
- minikube: a tool that runs a one-node Kubernetes cluster on a single machine for testing.
- Syscall (system call): a request a program makes to the Linux kernel, such as read, write or connect.
- n-gram (non-overlapping): cutting a long sequence into back-to-back chunks of n items; here chunks of 35 syscalls.
- Frame: one chunk of 35 syscall IDs, the unit the models classify.
- Decision tree: a model that classifies by a chain of if-then splits on feature values.
- XGBoost: a popular method that combines many small decision trees, each fixing the previous ones' errors.
- LSTM: a type of recurrent neural network that reads sequences and keeps a memory of earlier items.
- Autoencoder: a neural network trained to compress its input and rebuild it; the rebuild error shows how familiar an input is.
- SHAP: a method that gives each input feature a share of a model's prediction, based on game theory.
- LIME: a method that explains one prediction by fitting a simple model on slightly changed copies of the input.
- Cohen's kappa: agreement between predictions and labels after removing the agreement expected by chance; 0 means no better than chance, 1 means perfect.
- ROC AUC: the chance that the model scores a random positive above a random negative; 0.5 is guessing, 1 is perfect.
- seccomp profile: a Linux list of syscalls a process may use; a call outside the list is blocked or kills the process.
- Falco: an open-source runtime security tool (from Sysdig) that raises alerts from syscall rules.
- Round-robin sampling: watching each container in turn for a fixed time, so each one is seen once every N periods.
- Data leakage (frame-level split): when near-identical samples from the same run end up in both training and test sets, making accuracy look better than it is.
