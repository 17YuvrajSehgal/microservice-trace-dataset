# NetPoirot: blaming client, network or server from client-side TCP statistics

## Citation

- **APA:** Arzani, B., Ciraci, S., Loo, B. T., Schuster, A., & Outhred, G. (2016). Taking the blame game out of data centers operations with NetPoirot. In *SIGCOMM '16* (August 22-26, 2016, Florianopolis, Brazil). ACM. https://doi.org/10.1145/2934872.2934884
- **In-text:** (Arzani et al., 2016)
- **PDF:** `research-docs/papers/blueprint-references/2 network-path-degradation (anomaly_net, svc_net)/Taking the Blame Game out of Data Centers Operations with NetPoirot.pdf`
- **Version:** Published conference version (ACM copyright block and DOI on p. 1). The PDF pages are numbered 1-14 by the file; the proceedings page range is not printed.
- **Cite key:** arzani2016netpoirot

```bibtex
@inproceedings{arzani2016netpoirot,
  author    = {Arzani, Behnaz and Ciraci, Selim and Loo, Boon Thau and Schuster, Assaf and Outhred, Geoff},
  title     = {Taking the Blame Game out of Data Centers Operations with NetPoirot},
  booktitle = {Proceedings of the 2016 ACM SIGCOMM Conference (SIGCOMM '16)},
  year      = {2016},
  pages     = {},
  publisher = {ACM},
  isbn      = {978-1-4503-4193-6},
  doi       = {10.1145/2934872.2934884}
}
```

First author and year confirmed from p. 1: Behnaz Arzani (University of Pennsylvania), SIGCOMM 2016. The booktitle wording "Proceedings of the 2016 ACM SIGCOMM Conference" is not printed in the PDF (only "SIGCOMM '16"); see To verify.

## Why it matters for our paper (2–4 lines)

This is the mechanism reference for the **network-path-degradation** blueprint (anomaly_net, svc_net). It shows, with injected faults in production, that the *client* end of a TCP connection alone can tell "network fault" from "slow server" from "client resource fault", because each one bends TCP differently (zero-window probing, duplicate ACKs, RTT, bytes received, connection duration) (p. 2, p. 7). Network faults were the easiest class: 99% precision from client TCP stats only (p. 8, Fig. 3 p. 9). Use in: method (blueprint mechanism and signals), related work (learned rules vs. hand-written rules), and discussion (blame attribution as the operational goal).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool + empirical evaluation (systems/networking) |
| Data source | Windows ETW TCP events aggregated by an agent on client VMs/hypervisors in Microsoft Azure (p. 4); syslog and resolved tickets for the real EX case (p. 11) |
| Scope (country, system, domain) | Azure production data centers in West/Central USA, North/West Europe (p. 6); cloud data-center networking |
| Period | July-December 2015 (6 months) (p. 6) |
| Sample size (N, unit) | 30 VMs in 4 data centers, 2 synthetic apps, 12 fault types (p. 2, p. 6); test and train sets each hold aggregated info on "over 37 million connections" (p. 8); EX case: 175 machines, 162 for training (p. 11); YouTube: 9 VMs in 3 DCs (p. 11) |
| Main method | 30 s epochs of ~130 aggregated TCP features per destination; random forests in a 3-round "tournament" (Network, then Server, then Client) trained on injected faults (pp. 4-5) |
| Evaluation (metric, baseline) | Precision/recall per class from confusion matrices; held-out machines from different DCs; no head-to-head baseline tool, only a "client CPU/mem only" argument (p. 9) and a NetProfiler counter-example (p. 13) |
| Main finding (one line, with number) | Duplex app, client TCP stats only: Network precision 99.2%, recall 90%; Server recall 81.89%; Client recall 87.32% (Fig. 3, p. 9) |

## Section-by-section notes

### Abstract

- Question: how much can you infer about a data-center failure from TCP statistics at *one* endpoint (p. 1).
- An agent collects TCP stats; a classifier names the root-cause entity; the decision trees also show which TCP metrics mark each failure (p. 1).
- Validated on 6 months of Azure production data (p. 1).

### 1. Introduction

- Motivation: "the knee-jerk reaction is to first blame the network" (p. 1). Teams (DevOps, network) cannot see each other's logs, and faults are intermittent (p. 1).
- Running example "Event X (EX)": a VM triggers a hypervisor request to a remote service; if latency rises the hypervisor errors and the VM panics and reboots (p. 1). The ticket bounced between service team and network team, because network engineers "observed normal RTT times" (p. 1). Same symptom, different causes per occurrence (p. 2).
- Key insight (p. 2): different failures make TCP react differently.
  - Slow-reading remote service fills the receive window, which triggers zero-window probing.
  - Router packet drops raise duplicate ACKs.
  - High client CPU gives fewer send opportunities, so TCP sends less data.
- Contributions (p. 2): lightweight agent (132 numbers checked every 30 s); decision-tree learning; prototype with a training phase (fault injection) and runtime phase; evaluation on a DC with 170K web servers and 10 Tbps (p. 2).
- Argues against SNAP [28], Microsoft's earlier hand-written rule tool: manual rules "are limited in scope, cannot capture the dependency between the various metrics ... and are prone to human error" (p. 2). Many metrics NetPoirot picks are "not even monitored by SNAP" (p. 2).
- Trade-off: names the entity (client / network / server), not the exact device (p. 2-3). EX takes "from 1 hour (high severity) to days to diagnose" (p. 3). Output tells *who* should pick up which heavy tool (gdb/top for client; tcpdump/EverFlow for network) (p. 3).

### 2. Overview

- Two phases (Fig. 1, p. 3). Training: agent on training nodes sends normal data; a fault injector injects Table 1 faults; a learning agent builds a "diagnosis function" and broadcasts it to all VMs. Runtime: each VM runs the function on local digests when a failure is detected (p. 3).
- Note: NetPoirot does not detect failures. It assumes something else says "a failure is happening", then it attributes blame (p. 3, "Whenever failures are detected").
- Table 1 (p. 3) lists 12 faults: server CPU, slow-reading server (random delay added before read), server I/O (SQLIO), server memory (Testlimit); same three on client; network: bandwidth throttling (A10 load balancer rules), sporadic packet drops, packet reordering, high latency (SoftPerfect), random connection drops (NEWT).

### 3. Description of NetPoirot

**3.1 Monitoring agent (p. 3-4).**
- Runs at the hypervisor or inside VMs, only on clients (p. 3).
- Built on Windows ETW TCP events; one event per TCP happening (e.g. a duplicate ACK) (p. 4). Linux is said to be possible but is not built (p. 2, p. 4).
- Per 30 s epoch, per 5-tuple hash table; rate-dependent metrics normalized by bytes posted by the app; then each metric is summarised (mean, sd, min, max, p10, p50, p95) across all connections to the same destination IP/port (p. 4).
- Table 2 features (p. 4): NumFlows, max/change/last cwnd, last and change in remote receive window, max/sum/count of smoothed RTT, connection duration, fraction open/closed/new, DupAcks, triple DupAcks, timeouts, RSTs, time in zero-window probing, socket error codes, bytes posted / sent / received / delivered and two ratios.
- Assumption: within one epoch, all connections between the same endpoints see the same failure or none (p. 4). Epoch = 30 s "found to work well in practice", tuning left to future work (p. 4).
- Overhead: at 500,000 events/s without aggregation, 4% CPU on an 8-core machine and <20 MB memory (p. 4).

**3.2 Learning agent (p. 4-6).**
- Decision trees chosen because the tree shows *which* attributes identify a failure (p. 5). Fig. 2 (p. 5) is an example tree for packet reordering vs normal: root MCWNDmean, then MCWNDsd, TDupAcks95, BDeliveredmax, BDeliveredsd, BPosted10.
- Three enhancements (p. 5):
  - Random forests (R randomForest 4.6-10) with a user cutoff (e.g. 20% of trees).
  - Multi-round "tournament": forest 1 = Network vs rest; remove network data, forest 2 = Server vs rest; remove server data, forest 3 = Client vs Normal. At runtime stop at the first positive (p. 5).
  - Per-application training, because apps react differently (open more connections vs retry) (p. 5).
- Two-phase build: N-fold CV to pick parameters (cutoff, min leaf size), then train on all data (p. 5).
- Leakage finding (p. 5-6): ordinary random-fold CV error 1.5%; when each fold holds one machine, error is 10.55%. So machine identity leaks between folds and inflates accuracy about 7x in error terms. The authors use the machine-held-out version.
- Normalization by bytes posted for the starred features (p. 6).

### 4. TCP behavior under faults

- Uses C5.0 decision trees (R) for the insight analysis; one tree per fault vs Normal; top 3 features by information gain; plus Pearson correlation (PC) of each feature with the 0/1 label (p. 6).
- PC is only to show whether a human could spot the link by eye; results show links are often non-linear, "meaning that a manual classification approach is not likely to work" (p. 6).

**4.1 Fault injection and workloads (p. 6).**
- 30 VMs in 4 production DCs. Training on a few machines is argued to be enough because DC networks are symmetric (p. 6).
- Two passive apps that do not react to faults, chosen as "worst case" (p. 6):
  - Duplex: 6 h recording of the hypervisor-to-remote-service traffic (the EX service), replayed both ways.
  - Simplex: 128 connections, constant bytes per second at 100, 500 or 10000 Bps, one direction only.
- Data July-December 2015, labelled with machine ID (p. 6).

**4.2 Results (p. 6-8).** Normalization is turned off here to see raw TCP effects (p. 6).
- PCA: for almost all failures the top 2 eigenvalues hold >95% of variance, so each failure lives in about 2 dimensions (p. 7).
- Server CPU: top feature is the sd of zero-window probing time. The busy server reads its receive buffer irregularly, so the client's probing time varies (p. 7).
- Slow-reading server (0-100 ms random delay before read): expected zero-window probing, but trees used congestion window (LCWNDmin, PC 0.78) and duration instead (p. 7).
- Client high I/O: looks like an application-limited connection; trees use BReceivedmax and BDToBRC95 (p. 7).
- Server memory: BDToBRC and BReceived, so less data comes back from the server (p. 7).
- Client memory: a separate filter picked zero-window probing; client Probingmean was zero on all machines under client memory load, positive when normal (p. 7).
- Packet drops (5, 10, 30% via SoftPerfect): throughput metrics win. BReceivedmax had "twice as high information gain" as any DupAck statistic, though both CDFs differ clearly from normal (p. 8).
- Connection drops: SYN / SYN-ACK events suffice; "identified with 100% accuracy" (p. 8). No table row is given for this fault.
- Takeaway: top features differ per failure; PC is a poor guide to importance (p. 8).

### 5. Evaluation

- Metrics: confusion matrix, precision, recall (p. 8).
- Train/test split: disjoint machines from different DCs; roughly equal size; >37 million connections each (p. 8).

**5.1 Overall accuracy (p. 8-9).**
- Duplex, TCP only (Fig. 3): recall Normal 97.94%, Client 87.32%, Server 81.89%, Network 90%; precision Normal 89.9%, Client 81%, Server 81.8%, Network 99.2% (p. 9).
- Table 5 (p. 8) breaks down the errors: server CPU is the worst single fault (24% misclassified, mostly as Normal); 96.06% of the network-class errors are bandwidth throttling, mainly at 50 and 1 Mbps, which "did not significantly disrupt application performance" (p. 9).
- Adding client CPU/IO/memory counters gives "near 100%" on Client and Server by elimination: check client, then network, else server (p. 9). Client counters alone would give 0% recall for non-client faults (p. 9).
- Simplex (Fig. 4): recall Normal 78%, Client 47%, Server 55%, Network 95.4%; precision Normal 72%, Client 37%, Server 69%, Network 99% (p. 9). Server CPU still 99.9% recall; server I/O and memory cause most errors because no data comes back from the server (p. 9).

**5.2 Individual failure classification (p. 9-10, Table 6).** Second-stage classifier for the exact fault. Server/client I/O and memory had to be merged into one class each, because TCP looks the same (p. 9). Network rows barely change when client stats are added (p. 10).

**5.3 Untrained failures (p. 10, Fig. 5).**
- "Dormant" (fault present but labelled Normal in training) → mostly classified Normal. So a "Normal" output may still hide a problem (p. 10).
- "Unknown" (fault class removed from training) → usually still mapped to the right entity, or to Normal (p. 10).

**5.4 Sensitivity (p. 10-11).**
- Cross-DC (Table 7): train on west coast + a southern state; test on southern and midwest machines (2 each). Server class is most location-sensitive (midwest recall 78.91%) (p. 10-11).
- Failure duration (Table 8): <30 s to 6 min; recall 96-100% (p. 11). But train and test VMs came from the same DCs here, which the authors say explains the higher server I/O accuracy (p. 11).
- Per-connection training (Table 9): 100x longer learning, so only 40% of training data; Server recall drops to 41.46% (p. 11).

**5.5 Real applications (p. 11-12).**
- YouTube streaming on 9 VMs, client and network faults only (server not controlled): precision/recall all ≥97.78% (Table 10, p. 11).
- Real EX failures: older agent version without zero-window probing (p. 11); 162/175 machines for training; labels from syslog reboots and resolved tickets; failure start assumed 3 min before reboot (p. 11). Labels then *refined by passing data through classifiers* and extending contiguous failure stretches (p. 12). Fig. 6: recall Normal 94.53%, Client 98.54%, Server 100%, Network 98.2% (p. 12). Failures were never confused with another failure type, only with Normal (p. 12).

### 6. Discussion

- Limits: no device-level localization; TCP only, so UDP failures are invisible (p. 12).
- Future: transfer learning across applications; training in a staging environment instead of production; rotating training machines, since machine-level CV error is ~11% vs 1.5% (p. 12).

### 7. Related work (p. 12-13)

- Anomaly detection detects *that* something failed; NetPoirot assigns *who* (p. 12).
- Inference/trace tools need non-local data, failure priors, heavy runtime, or dependency knowledge (p. 12).
- NetProfiler (consensus across clients): Fig. 7 shows a 5% drop rate on one machine for 6 h that caused only 3 EX events, each when data volume rose (p. 13). A consensus method would wrongly blame the client (p. 13).
- TCP-stat tools: Pathdiag (active probing), SVM on two-sided captures, T-RAT (packet captures, heavy), SNAP (needs topology and switch counters; manual rules) (p. 13).
- Learning approaches: Chen et al. decision trees need request-to-server mapping (p. 13).

### 8. Conclusion

- Restates: lightweight client TCP monitoring plus ML identifies the responsible entity, "above 96% accuracy for some failure types" (p. 13).

### 9. Acknowledgements and references (p. 13-14)

- Work done while first author interned at Microsoft (p. 13). References read; nothing beyond what is cited above.

## Tables and figures explained

- **Fig. 1 (p. 3, image viewed):** fault injector sends faults to training VMs; VMs send normal and faulty data to the learning agent; agent broadcasts the diagnosis function. Purely architectural.
- **Table 1 (p. 3, image viewed):** the 12 injected faults and their tools. Important for us: network faults are emulated by host-side tools (SoftPerfect, NEWT) and a load balancer (A10), much like our tc/netem and Toxiproxy faults.
- **Table 2 (p. 4):** feature list. 23 metric rows, each with up to 7 statistics, giving ~130 numbers per destination per epoch (p. 4 footnote 3).
- **Fig. 2 (p. 5, image viewed):** a real tree for reordering vs normal. Splits on mean and sd of max cwnd, then p95 of triple duplicate ACKs (>4 goes straight to the reordering leaf). Meaning: reordering shows up as triple dup-ACKs plus odd cwnd behaviour. One leaf (leaf 2) is impure.
- **Table 3 (p. 7, duplex) and Table 4 (p. 7, simplex):** top 3 features per fault and the machine-held-out CV error in %. Meaning for the network family:
  - Latency is trivial: MRTTmean with PC 0.91 and 0% CV error (duplex), MRTTmax PC 0.94 and 0.02% (simplex). A single RTT threshold works.
  - Bandwidth throttling: BReceivedmax (PC -0.78), 0.05% CV error. Less data arrives.
  - Packet drops: BReceivedmax (-0.73), MRTTmax, BDelivered10; 3% CV error. Throughput loss, not dup-ACKs, is the top marker.
  - Reordering: TDupAcks95 (PC 0.79) and cwnd stats; 0.1% error.
  - Hardest: client memory (duplex, 15%), server memory/I/O and client I/O/memory in simplex (13-16%).
  - Note: low CV errors here are per-fault-vs-normal binary trees, not the multi-class task, so they look much better than Fig. 3.
- **Table 5 (p. 8):** among misclassified points, which fault they came from. Column 1 sums to ~100% within each class (server 99.5%, network ~100%). Meaning: in the network class nearly all errors are mild throttling; drops, reordering and latency almost never fail (P(error|fault) 0.13%, 1.52%, 0).
- **Fig. 3 (p. 9, image viewed):** duplex entity confusion matrix. Visually: server faults that are missed go mostly to Normal (~12%) and some to Client (~5%); network faults that are missed go to Server (~7%) and Client (~3%). Network precision 99.2% means a "Network" verdict is almost never a false blame. Server precision 81.8% means about 1 in 5 "Server" verdicts is wrong.
- **Fig. 4 (p. 9, image viewed):** simplex. Client and Server faults are about half classified as Normal (Client ~42% Normal, Server ~49% Normal). Network is still 95.4% recall, 99% precision. Meaning: network signals survive even one-way traffic; host-resource signals need return traffic.
- **Table 6 (p. 10, image viewed):** per-fault precision/recall. Network faults with TCP only: throttling P 91.4 / R 79.94; drops P 75.54 / R 97.72 (drops over-claimed: other things get called "drop"); reordering P 99.73 / R 66.53 (a third of reordering missed); latency P 99.47 / R 100. Adding client host stats changes network rows by ≤6 points; it fixes client rows to 100/100.
- **Fig. 5 (p. 10, image viewed):** dormant (left) and unknown (right) faults. Dormant: most bars are green (Normal), except client faults (still blue) and high latency (still red). Unknown: network faults mostly still red; throttling split between Normal (~40%), Client (~25%), Network (~35%); slow reading server about half Normal. Meaning: entity "fingerprints" generalise to unseen faults of the same entity; dormant contamination silently hides faults.
- **Table 7 (p. 11):** cross-DC. Midwest Normal precision drops to 83.34% (normal epochs blamed on something) and Server recall to 78.91%. Only 2 test machines per site.
- **Table 8 (p. 11):** recall by fault duration, all ≥96%. But same-DC train/test, so optimistic.
- **Table 9 (p. 11):** per-connection model much worse (Server P 48.16 / R 41.46), partly due to 40% data. The comparison mixes two changes, so the cause is not clean.
- **Table 10 (p. 11):** YouTube: ≥97.78% everywhere, but no server faults and few machines.
- **Fig. 6 (p. 12, image viewed):** EX real failures. Recall high; precision Server 85.6% and Network 87.65%. Since failures were never swapped between failure classes, the lost precision comes from Normal epochs flagged as Server/Network (small bars over Normal, about 1-3%). So the real-world false-blame rate on healthy periods is non-zero.
- **Fig. 7 (p. 13, image viewed):** BPostedmax per 30 s epoch for normal (blue) vs 5% drop (orange). The drop series sits lower overall; the 3 EX events (arrows) fall on spikes in posted bytes. Meaning: a constant network fault only causes visible failures when load rises. This is a load-fault interaction.

## Key findings to cite (with page numbers)

- Different failures make TCP react differently: slow reader → zero-window probing; router drops → more duplicate ACKs; client CPU → fewer bytes sent (p. 2).
- Duplex app, client TCP only: Network precision 99.2%, recall 90%; Client recall 87.32%; Server recall 81.89% (Fig. 3, p. 9).
- Random-fold CV error 1.5% vs machine-held-out CV error 10.55% (p. 5-6); ~11% (p. 12).
- Latency fault: MRTTmean alone, PC 0.91, 0% CV error (Table 3, p. 7).
- Packet drops: BReceivedmax had twice the information gain of any DupAck statistic (p. 8).
- Mild throttling (50 and 1 Mbps) causes most network misses because it "did not significantly disrupt application performance" (p. 9).
- One-way traffic: network recall 95.4% stays high; client recall 47%, server 55% (Fig. 4, p. 9).
- Client host counters + TCP give near 100% on client/server via elimination (p. 9).
- Agent overhead: 4% CPU on 8 cores and <20 MB at 500,000 events/s (p. 4).
- Real EX failures: recall Normal 94.53%, Client 98.54%, Server 100%, Network 98.2% (Fig. 6, p. 12).
- A 5% drop rate over 6 h caused only 3 EX failures, at moments of higher transmission (p. 13).

## Quotable sentences

> "Often times, the knee-jerk reaction is to first blame the network whenever performance issues surface." (p. 1)

> "The key insight of NetPoirot is that different types of failures, albeit not network related, will cause TCP to react differently." (p. 2)

> "Such manual inspections are limited in scope, cannot capture the dependency between the various metrics in the presence of failures, and are prone to human error." (p. 2)

> "NetPoirot does not eliminate the need for more heavyweight tools but instead helps pinpoint which tools to use and by whom." (p. 3)

> "N-Fold cross-validation, however, if used on our data set runs the danger of overestimating accuracy as models will learn specific machine/network characteristics when data from one machine leaks between folds." (p. 5)

> "This shows that even though a failure may be present in the network, not all clients will observe it at the same time or in the same way." (p. 13)

## Methodology weaknesses and things glossed over

- **Circular labels in the EX case.** Test labels are refined by "pass[ing] each class of failure in the test set through a classifier" and extending contiguous stretches (p. 12). The model's own kind of output shapes the ground truth. The near-perfect EX recall (Fig. 6) is therefore not independent evidence.
- **Failure detection is assumed.** NetPoirot runs "whenever failures are detected" (p. 3), but the detector is never described or evaluated. Normal-class precision (89.9% duplex, 72% simplex) shows false blame on healthy epochs is real.
- **No baseline.** No comparison with SNAP rules, simple thresholds (e.g. RTT > x), or another classifier. The claim that manual rules fail rests on low Pearson correlations (p. 8), but low linear correlation does not mean a simple threshold fails. Latency is solved by one feature at 0% error (p. 7).
- **Synthetic, passive apps.** Both apps do not react to faults (p. 6). Called "worst case", but they also lack retries, timeouts and backoff that would change TCP in real services. Fault intensities are given only for drops (5/10/30%), delay (0-100 ms) and throttling (50 and 1 Mbps mentioned, p. 9). Latency magnitude, reordering rate, CPU/IO/memory intensity are not stated.
- **Small machine counts in sensitivity tests.** Cross-DC uses 2 machines per test site (p. 10); duration test uses same-DC machines (p. 11).
- **Number inconsistencies.** 132 numbers per epoch (p. 2) vs 130 (p. 4). Machine-CV error 10.55% (p. 6) vs 11% (p. 12). "NLossRecovery95" appears in Table 4 (p. 7) but is not in the Table 2 feature list (p. 4). "Random connection drops" is in Table 1 (p. 3) but missing from Tables 3, 5 and 6; only a 100% claim in text (p. 8).
- **"96% accuracy" in the abstract and conclusion** (p. 2, p. 13) is not tied to a clear table entry. The closest 96% number in Table 5 (96.06%) is a share of errors, not an accuracy.
- **Single-failure-per-epoch assumption** (p. 4). Concurrent faults are not tested.
- **Repeat counts and variance** are not reported. No confidence intervals.
- **Windows ETW only.** Linux is "possible" but not built or tested (p. 4).
- **Per-connection comparison confounded:** the per-connection model got only 40% of the data (p. 11).

## Open questions the paper leaves

- Can hand-written, mechanism-based rules match the learned forests if they use the right metrics? Our blueprints are exactly such rules, tested on held-out runs. We can answer this for network faults.
- How do network faults look when the application *does* react (retries, timeouts, connection pools)? Sock Shop and Train Ticket services react. Our data can answer this.
- How to tell network faults from host faults on the *same* machine (e.g. netem on a container vs CPU throttling of the server)? Our kernel traces see both sides (scheduler and network), so partly yes.
- What happens with concurrent faults within one window? Not in our current design.
- Does a "Network" verdict survive in containerised setups where the "network" is a veth/bridge on the same host? Our svc_net (per-container netem) is close to this.

## How we can use it

- **Related-work sentence (draft):** NetPoirot (Arzani et al., 2016) showed that client-side TCP statistics alone can attribute data-center failures to the client, the network or the remote server, by learning random-forest rules from injected faults. Unlike NetPoirot, which learns opaque rules per application and uses aggregated Windows ETW TCP counters, our blueprints write the mechanism and decision rule down explicitly and check it on Linux kernel traces.
- **Method to borrow:**
  - **Machine-held-out evaluation.** Their 1.5% vs 10.55% CV result (p. 5-6) is a clean citation for why we split dev/test by run and environment, not by random windows. Same leakage threat for us if windows from one run land in both dev and test.
  - **Entity-first blame.** Their client/network/server split maps well to a first selector step for our network blueprint: is the delay on the host (scheduling, CPU), on the wire (retransmits, RTT), or at the peer (peer slow to read, zero window)?
  - **Dormant/unknown fault test** (p. 10): we can run the network blueprint on runs of other families to measure false alarms, and on unseen network variants.
  - **Fault-intensity reporting:** their mild-throttling misses (p. 9) suggest we report intensity next to each miss.
- **Signals the network-path-degradation blueprint should check (from the paper's mechanisms, mapped to our Linux LTTng kernel profile).** Our profile records `tcp_*`, `skb_*`, `sock_*`, `net_*`, `netif_*`, `napi_*`, `irq_*`, `softirq_*` groups and all syscalls (kernel_profile.sh line 28 and 45). Exact LTTng event names must be checked in our traces.
  - Latency (paper: MRTT, p. 7): request/response gap per connection from send/recv syscalls (`sendto`/`sendmsg`/`write` then `recvfrom`/`read`) between services; RTT from `tcp_probe` if present (it carries srtt, cwnd, snd_wnd). Rule shape: one-feature threshold works.
  - Packet drops (paper: BReceived falls, MRTT rises, DupAcks rise, p. 8): `tcp_retransmit_skb` count per flow; `skb_kfree_skb` (drop reasons on newer kernels); fewer bytes returned by `recv*` per second. The paper says throughput loss was a stronger marker than dup-ACKs, so the blueprint should not rely only on retransmits.
  - Reordering (TDupAcks95, p. 7): triple dup-ACKs lead to fast retransmits, so `tcp_retransmit_skb` bursts without a big RTT jump.
  - Bandwidth throttling (BReceivedmax down, p. 7): bytes per second in `net_dev_xmit` / `netif_receive_skb` lengths and in recv syscalls drop to a plateau; mild throttling is near invisible (p. 9), expect misses.
  - Connection drops (SYN / SYN-ACK, p. 8): `tcp_send_reset` / `tcp_receive_reset`, `inet_sock_set_state` transitions (SYN_SENT → CLOSE), connect() errors in syscall exit return values (ECONNREFUSED, ETIMEDOUT).
  - **Ruling out the server and client (key for the blueprint's "evidence against" part):** zero-window probing = peer slow to read (p. 2, p. 7); on Linux the receiver side shows a full socket buffer, and `sock_exceed_buf_limit`/`sock_rcvqueue_full` may fire. Client CPU faults = fewer bytes posted (p. 2); our `sched_*` events show run-queue wait and CPU throttling directly, which the paper could not see. So the blueprint can do the paper's "check client first, then network, else server" elimination (p. 9) with kernel evidence instead of a forest.
- **Compare with our results:** Their network class was the easiest (99% precision, p. 9). If our network blueprint is weaker than host-resource blueprints, we should explain why (e.g. app retries, Toxiproxy in path). Their EX case says faults show only under load (Fig. 7, p. 13); our load generator settings matter for anomaly_net visibility.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me; to map by main agent. Threats a reviewer could raise from this paper: (1) "a learned classifier on simple TCP counters already does entity-level blame at 90%+; why do you need an LLM and blueprints?" Our answer has to be: device/cause-level detail, written evidence, no per-app retraining, and kernel signals beyond TCP. (2) "Your faults are emulated with host tools" applies to them too, but they used production DCs and real EX failures; we have the industry line-card case as our counterpart. (3) Leakage across machines/runs (p. 5-6).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Real link. NetPoirot's agent is an OS-event tracer: it consumes kernel-emitted TCP events (Windows ETW) per connection and aggregates them per 30 s (p. 4). That is the Windows analogue of what we get from LTTng `tcp_*`/`sock_*`/`net_*` tracepoints. It is evidence that kernel network events at one endpoint carry enough signal to separate network faults from host faults.
- Overhead number (4% CPU of 8 cores at 500K events/s, p. 4) is a useful comparison point for tracing cost.
- Expert knowledge encoding: NetPoirot replaced hand-written SNAP rules with learned trees and argues manual rules miss metric interactions (p. 2). Our blueprints go back to written rules, but with an explicit mechanism and validation on held-out data. This is the direct contrast we should state.
- No LLM or agent. Data modality: aggregated kernel TCP statistics only (plus host CPU/IO/memory counters as an add-on); no logs, no app traces.

## To verify

- Proceedings page range for SIGCOMM '16 (not printed in the PDF).
- Exact booktitle wording for BibTeX (PDF prints only "SIGCOMM '16, August 22-26, 2016, Florianopolis, Brazil", p. 1).
- Exact LTTng event names in our traces for `tcp_probe`, `skb_kfree_skb`, `sock_exceed_buf_limit`, `inet_sock_set_state` (check one run with babeltrace 2.1.2 before writing tools).
- Source of the "96% accuracy" claim (p. 2, p. 13); not traceable to one table cell.

## Terms

- ETW (Event Tracing for Windows): the Windows kernel's built-in event tracing system, similar in role to LTTng or ftrace on Linux.
- Blame attribution: deciding which party (client, network, or remote server) is responsible for a failure, without finding the exact device.
- Zero-window probing: when the receiver's buffer is full it advertises a zero window, and the sender sends small probes until space frees up; a sign the receiver reads too slowly.
- Duplicate ACK / triple duplicate ACK: repeated acknowledgements for the same byte, sent when packets arrive out of order or are lost; three in a row triggers fast retransmit.
- Congestion window (cwnd): the sender's limit on unacknowledged data in flight; it shrinks after loss.
- Smoothed RTT (SRTT): TCP's running average of round-trip time for a connection.
- Epoch: a fixed time window (here 30 s) over which statistics are aggregated.
- Random forest: many decision trees trained on random subsets of data that vote on the label.
- Tournament classification: a chain of classifiers where each stage removes one class (here network, then server, then client).
- Machine-held-out cross-validation: each fold contains data from only one machine, so the model is never tested on a machine it saw in training.
- Dormant failure: a fault that is present in training data but wrongly labelled as normal.
- Pearson correlation (PC): a number from -1 to 1 measuring how linearly two variables move together.
- Simplex / duplex application: traffic in one direction only vs in both directions.
