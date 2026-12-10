# Multi-level host-based intrusion detection system for IoT (LTTng kernel traces + ML)

## Citation

- **APA:** Gassais, R., Ezzati-Jivan, N., Fernandez, J. M., Aloise, D., & Dagenais, M. R. (2020). Multi-level host-based intrusion detection system for Internet of things. *Journal of Cloud Computing: Advances, Systems and Applications*, 9, 62. https://doi.org/10.1186/s13677-020-00206-6
- **In-text:** (Gassais et al., 2020)
- **PDF:** `research-docs/papers/blueprint-references/16 data-exfiltration/Multi-level host-based intrusion detection system for Internet of things.pdf`
- **Version:** published journal article (Open Access, CC BY 4.0). Page numbers are the article's own "Page X of 16". Received 29 Jan 2020, accepted 1 Oct 2020 (p. 14).
- **Cite key:** gassais2020hostids
- First author and year confirmed: Robin Gassais, 2020 (p. 1).

```bibtex
@article{gassais2020hostids,
  author  = {Gassais, Robin and Ezzati-Jivan, Naser and Fernandez, Jose M. and Aloise, Daniel and Dagenais, Michel R.},
  title   = {Multi-level host-based intrusion detection system for Internet of things},
  journal = {Journal of Cloud Computing: Advances, Systems and Applications},
  year    = {2020},
  volume  = {9},
  number  = {},
  pages   = {62},
  doi     = {10.1186/s13677-020-00206-6}
}
```

## Why it matters for our paper (2–4 lines)

It is the closest prior work that uses **LTTng kernel traces** (syscalls, net_dev_queue, sched events) to detect security problems on a Linux host, including a **data-exfiltration "spying tool"** (p. 8). It is the mechanism reference for our `data-exfiltration` blueprint: it shows which kernel events carry the signal (process name, file path, destination address/port). It uses ML classifiers, not a written procedure, so it is a contrast point for our blueprint approach in related work.

## At a glance

| Item | Detail |
| --- | --- |
| Type | method + small empirical evaluation |
| Data source | LTTng kernel traces (snapshot mode) from one Raspberry Pi 3 home-automation controller running Home Assistant (p. 11) |
| Scope (country, system, domain) | Smart home / IoT host intrusion detection; one device; Z-Wave sensors and a smart plug (p. 11) |
| Period | 1 hour of normal tracing (snapshot every 30 s) + one tracing session per attack (snapshot every 1 s) (p. 8) |
| Sample size (N, unit) | Number of events not reported. 7 attack types (p. 8). 58% benign / 42% intrusion events after undersampling (p. 9) |
| Main method | Babeltrace -> feature extraction -> FSM merge of syscall entry/exit -> one-hot encoding -> scikit-learn / Keras classifiers per event (p. 6-7, 9-11) |
| Evaluation (metric, baseline) | Accuracy, precision, recall, F1; 5-fold cross-validation; 66/34 split; no external baseline (p. 9, 11-12) |
| Main finding (one line, with number) | Tree models reach about 99.99% on all metrics (GBT accuracy 100%), MLP and SVM fail (accuracy 57.85% and 53.32%) (Table 6, p. 12) |

## Section-by-section notes

### Abstract
- Network-based IDS dominate IoT, but "on many systems, intrusions cannot easily or reliably be detected from network traces" (p. 1).
- Proposal: a host-based framework that combines user and kernel space trace data with ML, with "little overhead" (p. 1).

### Introduction (p. 1-2)
- Motivation: IoT devices are weak and varied; Mirai botnet example (p. 1).
- Existing HIDS (OSSEC, Sagan) cannot run analysis on small devices and may not support ARM (p. 2).
- Goal: a lightweight HIDS for smart home devices, and a study of ML on tracing data (p. 2).
- Contributions (p. 2): (1) tracing architecture where the user picks tracepoints and snapshot interval; (2) automatic trace-to-feature tool; (3) automatic labelling; (4) comparison of ML and deep learning models.

### Related work: Smart home and associated threats (p. 2-3)
- Threat taxonomy (p. 3): **data exfiltration** (eavesdropping, theft, inference of private data), data alteration, denial of service, network intrusion via the controller, physical safety.
- Note: exfiltration is named as a class, but no exfiltration-specific detection rule is given anywhere later.

### Related work: Intrusion detection in IoT context (p. 3-4)
- NIDS vs HIDS; misuse (signature/rules) vs anomaly detection (p. 3). Misuse is accurate on known threats but blind to new ones; anomaly detection needs a model of normal behaviour (p. 3).
- Tracing can catch intrusions as "incoherent events (for instance, the execution of /bin/bash on systems that are not supposed to) or from sequences of events that are unusual" (Eskandari et al., cited p. 4). This is the core idea for a rule-based blueprint too.

### Related work: Anomaly detection (p. 4)
- Classification vs clustering vs statistics (thresholds on CPU, latency, memory) (p. 4).
- Murtaza et al. showed kernel traces help anomaly detection; prior syscall-only work did not measure overhead (p. 4).

### Related work: Tracing and debugging embedded device (p. 4-5)
- Tracing vs profiling; tracepoints; LTTng traces kernel and user space and writes CTF; barectf for bare-metal (p. 4-5).

### Proposed solution: Architecture (p. 5, Fig. 2)
- Devices run the tracer. An analysis system (home server or cloud) receives snapshots and runs four engines: trace aggregation, data processing, automated analysis, alert raising (p. 5).
- "Hybrid placement": collection on device, analysis off device (p. 5).

### Trace collection (p. 5-6)
- LTTng gives syscalls, scheduler, user-space, network, and some hardware events (p. 5).
- They use **snapshot mode**, not live mode, because sensors talk at fixed intervals (p. 6).
- A config file generates an activation script that enables the chosen events and ships snapshots over SSH at a user-set frequency (p. 6).

### Data processing (p. 6-7, Fig. 3, Table 1)
- Babeltrace Python API turns CTF into dicts (p. 6).
- Feature selection to keep dimensionality manageable (p. 6).
- FSM merges `entry_syscall_X` and `exit_syscall_X` into one synthetic event, following Ezzati-Jivan and Dagenais (p. 6). New features: event duration from timestamps, current process name recovered from scheduler events (p. 6).
- One-hot encoding for strings (filename becomes `is_X`) (p. 6-7).
- Final 13 features (Table 1, p. 7): filename, source_port, dest_port, p_name, protocol, parent_comm, child_comm, pathname, ret, saddr, daddr, d_timestamp (duration), event name.
- Note: no byte count or packet length feature. So data **volume** is not used.

### Automated analysis (p. 7)
- Labelling method (p. 7): trace the device in normal use and store every processed event's information (process, file, addresses, ports, return value, duration) in a database. Then trace under attack. Each attack-phase event whose information **is in** the normal database is labelled benign; otherwise it is labelled intrusion.
- Example: Home Assistant reading `/etc/passwd` is normal; a bash script reading `/etc/passwd` is not in the DB, so it is labelled intrusion (p. 7).
- On p. 8 the text says matching events are **removed** from the attack set, while p. 7 says they are labelled benign. The two descriptions differ.

### Alert raising (p. 7-8)
- Only prints an alert on the analysis system. Correlation and response (e.g. reboot a Mirai-infected device) are "not yet implemented" (p. 7-8).

### Use case: Attacks (p. 8)
Seven attacks on the controller:
1. Mirai-like infection: brute-force login, `busybox wget` from C&C, rename, `chmod`, run. Payload replaced by a script that echoes "Infected" (p. 8).
2. nmap scan of the network (p. 8).
3. Metasploit "Hail Mary" (all exploits failed because the system was patched; only the traces of the attempt are used) (p. 8).
4. DirBuster directory listing on the web UI (p. 8).
5. Nikto vulnerability scan (found nothing) (p. 8).
6. Ransomware: AES-256 ECB encryption of a directory; only the encryption phase traced (p. 8).
7. **Spying tool (the exfiltration case):** "records all the information sent to the home assistant controller via its API and resends that information to another server through the Internet". The authors say it "does not change the device behavior much, unlike to the other intrusions" (p. 8).

### Resulting dataset (p. 8-9, Table 2, Fig. 4)
- Normal phase: switch a light via Z-Wave, power a smart plug from the web panel, trigger a motion sensor that sends notifications (p. 8). 1 hour, snapshot every 30 s (p. 8).
- Frequent events were undersampled to reduce imbalance; the authors admit undersampling can bias naturally imbalanced data (p. 8).
- Attack phase: snapshot every second; a new tracing session per attack so snapshots do not mix attacks (p. 8-9).
- Enabled tracepoints (Table 2, p. 9): about 108 syscalls (text says 108 on p. 11), `net_dev_queue`, `sched_switch`, `sched_process_fork`, `sched_process_exec`, `sched_process_exit`, `module_load`, `power_cpu_frequency`.
- Final split: 58% benign, 42% intrusion events (p. 9).

### Learning methodology (p. 9)
- 66% train / 34% test, k-fold cross-validation, grid search for hyper-parameters (p. 9). Split unit is the event; no split by attack or by session is described.

### Classification algorithm (p. 9-11, Table 3)
- Supervised per-event: DT, RF, GBT, SVM, MLP. Semi-supervised: One-Class SVM (per event) and LSTM (sequences) (Table 3, p. 10).

### Evaluation: Set up (p. 11)
- Controller: Raspberry Pi 3 running Home Assistant (Debian-based), Aeotec Z-Stick Gen5, Multisensor 6, Smart Switch 6 (p. 11).
- Rules: light above 166 "Lumix" sends a Pushbullet notification; motion turns on the plug (p. 11).
- Analysis machine: Intel i7-3770, 8 cores, 16 GB RAM, same VLAN (p. 11).

### Metrics (p. 11)
- Accuracy, precision, recall, F1 (Eq. 1-2). "We computed our metrics 5 times with 5-fold validation" (p. 11).

### Tracing overhead (p. 11-12, Tables 4-5)
- sysbench CPU (`--cpu-max-prime=20000`) and memory (`--memory-total-size=20G`) with and without tracing, while sending snapshots at intervals 0.5 s to 10 s. 10 repeats, means reported (p. 11-12).
- CPU: +1.52% total time at 0.5 s snapshots, falling to +0.25% at 10 s. p95 per-request time is worse: +7.49% at 0.5 s, +1.24% at 10 s (Table 4, p. 12).
- Memory: +1.82% to +2.73%, no clear trend with snapshot frequency; text says "about 2.21%" (p. 12), which matches the mean of the seven rows.
- The text says "we traced a powerful device connected to an electrical outlet" (p. 12). It is not clear if the benchmark ran on the Pi or on another machine.

### Training efficiency (p. 12)
- MLP training took 8x longer and GBT "more than 6 000 times the duration" (p. 12). Longer than which model is not said. The text promises "The testing phase results are presented in the next table", but no training-time table exists.

### Analysis efficiency: precision, recall, F1 (p. 12-13, Table 6, Fig. 5)
- Tree models near perfect; MLP and SVM fail (Table 6, p. 12).
- Authors blame heterogeneous events: different event types have different fields (Fig. 5, p. 13), which trees handle and MLP/SVM do not (p. 12).
- They claim device behaviour is narrow, so anomalies are easy to learn, and that this prevents mimicry attacks (p. 12-13). The mimicry claim is not tested.

### Analysis latency (p. 13, Table 7)
- New snapshots with a basic attack (a downloaded bash script echoing "Infected" every 0.5 s), not used in train or test (p. 13).
- Latency = mean time to classify one event: DT 1.23 ms, RF 1.68 ms, GBT 9.28 ms, One-Class SVM 6.79 ms, MLP 2.16 ms (Table 7, p. 13). GBT is about 7.5x slower than DT (p. 13).
- Detection latency formula: network latency + (time of intrusion event − time of first event) (Eq. 3, p. 13).

### Discussion (p. 13-14)
- Trees are best but cannot find unseen attacks; One-Class SVM can, but is slow (p. 13).
- Only LSTM uses sequences (p. 13).
- Exfiltration claim: tracing the controller "can detect attempts to eavesdrop information with a malware similar to the one tested. This attack can be very difficult to detect when only relying on the network information, if the covert channel is efficient enough" (p. 13).

### Limitation (p. 14)
- Tracers need TCP/IP; Z-Wave / ZigBee devices cannot ship traces (p. 14).
- Supervised models only find known attacks; few attacks; no real malware, only mimics (p. 14).
- They cite Pendlebury et al. (TESSERACT): cross-validation "can introduce positive bias due to similarities between malware attacks" (p. 14).
- No misuse (rule) engine; framework is a single point of failure (p. 14).

### Conclusion and future work (p. 14)
- Future: LTTng over IoT protocols, scalability of the analysis engine, faster retraining, choose a model per device, ensembles (p. 14).
- Data availability: "Not applicable" (p. 14). No data or code released.

## Tables and figures explained

All tables and Figures 2-5 were viewed as page images (pages 5, 6, 9, 10, 12, 13). Fig. 1 (p. 3) is a smart-home schematic with no results; it was read from text only.

- **Fig. 2 (p. 5):** Z-Wave devices -> Raspberry Pi controller -> SSH trace snapshot -> analysis system; pipeline trace collection -> data processing -> automated analysis -> alert raising. Design only.
- **Fig. 3 (p. 6):** CTF -> Babeltrace -> feature selection -> feature creation -> categorical encoding -> numeric arrays. Design only.
- **Table 1 (p. 7):** the 13 features. Key for us: per event, the model sees process name, parent/child names, file path, ports, IP addresses, return value, duration. No byte counts.
- **Table 2 (p. 9):** enabled tracepoints. Mostly syscalls; only one network event (`net_dev_queue`). No `sendto/sendmsg/recvfrom` in the list, though `write`, `writev`, `connect`, `socket`, `setsockopt`, `listen`, `shutdown` are.
- **Fig. 4 (p. 10):** event mix of the dataset: syscall_open 38%, syscall_read 18%, net_dev_queue 13%, syscall_close 12%, other 8%, syscall_access 7%, syscall_getpid 3%, syscall_getdents64 1%. So the dataset is mostly file opens and reads. Network packets are 13%. The figure does not split benign vs intrusion or show the share per attack.
- **Table 3 (p. 10):** which models are supervised / semi-supervised, event / sequence.
- **Table 4 (p. 12):** CPU overhead. Baseline 371.51 s total, 37.15 ms average per request. At 0.5 s snapshots the mean cost is +1.5% but the 95th percentile is +7.5%: tracing hurts tail latency about 5x more than the mean. At 10 s snapshots both drop (+0.25% mean, +1.24% p95). Meaning: snapshot shipping, not event recording, drives much of the CPU cost. This is a sysbench prime loop, not the Home Assistant workload, so it says little about syscall-heavy load.
- **Table 5 (p. 12):** memory benchmark time +1.8% to +2.7%; no trend with snapshot rate. Baseline is 3.75 s (a time, not memory size). So "memory overhead" means memory benchmark slowdown, not RAM used.
- **Table 6 (p. 12):** DT 99.97% acc; RF 99.99%; GBT 100% acc, 99.99% F1; MLP 57.85% acc, 23.07% F1; SVM 53.32% acc, 99.99% F1, 47.33% precision, 99.99% recall.
  - What it means: with 42% intrusion events, a model that says "intrusion" for everything gets about 42% precision and 100% recall. SVM (47% precision, 99.99% recall) is close to that trivial model. MLP is below a majority-class guess (58% accuracy).
  - **The F1 values for SVM and MLP do not match their own precision and recall.** From P = 47.33% and R = 99.99%, F1 should be about 64%, not 99.99%. From P = 46.78% and R = 27.25%, F1 should be about 34%, not 23.07%. Likely a reporting error, or F1 averaged per fold (the paper does not say).
  - The tree results near 100% are expected given the labelling rule (see weaknesses): the label is defined as "this event's field tuple was not seen in normal use", and trees can learn that lookup almost exactly.
  - One-Class SVM and LSTM are described but have **no rows** in Table 6.
- **Fig. 5 (p. 13):** four example events (`syscall_open`, `syscall_read`, `syscall_readlinkat`, `net_dev_queue`) with different fields, e.g. net_dev_queue from `sshd` with source_port 22, dst_port 41640, saddr/daddr as integers. Shows why per-event vectors are sparse and mixed.
- **Table 7 (p. 13):** per-event classification time, 1.23 ms (DT) to 9.28 ms (GBT). At 1 ms per event, a single core handles about 1000 events/s. A busy kernel trace emits far more than that (our runs have millions of events), so per-event ML on full traces would not keep up without filtering. The paper does not discuss this. LSTM has no row.

## Key findings to cite (with page numbers)

- Host-based kernel tracing can catch an exfiltration-like "spying tool" that "does not change the device behavior much" (p. 8, p. 13), but no per-attack result is reported.
- Tree classifiers on per-event kernel features: RF 99.99% accuracy/F1, GBT 100% accuracy (Table 6, p. 12).
- MLP and SVM fail on mixed-type events: accuracy 57.85% and 53.32% (Table 6, p. 12).
- LTTng snapshot tracing of ~108 syscalls plus sched/net events costs +0.25% to +1.52% mean CPU time and +1.24% to +7.49% p95 time, depending on snapshot interval 10 s to 0.5 s (Table 4, p. 12).
- Memory benchmark slowdown about 2.21% regardless of snapshot rate (p. 12, Table 5).
- Per-event classification takes 1.23 ms (DT) to 9.28 ms (GBT) (Table 7, p. 13).

## Quotable sentences

> "on many systems, intrusions cannot easily or reliably be detected from network traces." (p. 1)

> "intrusions can be detected via tracing from incoherent events (for instance, the execution of /bin/bash on systems that are not supposed to) or from sequences of events that are unusual." (p. 4, citing Eskandari et al.)

> "we developed a spying tool that records all the information sent to the home assistant controller via its API and resends that information to another server through the Internet. It is a specific malware that targets this device, and it does not change the device behavior much, unlike to the other intrusions." (p. 8)

> "This attack can be very difficult to detect when only relying on the network information, if the covert channel is efficient enough." (p. 13)

> "As noted by Pendlebury et al.[43], cross validation can introduce positive bias due to similarities between malware attacks." (p. 14)

## Methodology weaknesses and things glossed over

- **Labels are circular.** An attack-phase event is labelled "intrusion" exactly when its field tuple is not in the normal database (p. 7-8). The classifier then learns "is this tuple in the normal DB". Near-100% scores mostly show the model can memorise that lookup. A simple set-membership check would do the same with no ML.
- **Label noise.** Benign background activity during an attack session that happens to have a new tuple (new PID-related path, new port) is labelled intrusion. Attack activity that reuses a normal tuple is labelled benign or removed. The two descriptions (labelled benign on p. 7, removed on p. 8) disagree.
- **Event-level random split, same attacks in train and test** (p. 9). No hold-out by attack type or by session. The authors themselves cite TESSERACT on this bias (p. 14) but do not fix it. For us: this is the leakage our frozen dev/test protocol is meant to avoid.
- **No per-attack results.** We cannot tell if the spying (exfiltration) tool was detected at all. It is the attack that changes behaviour least (p. 8), so it is the one most likely to be missed and hidden inside the average.
- **Dataset size not reported.** No count of events, snapshots, or events per attack.
- **Undersampling** to 58/42 (p. 8-9) makes accuracy unrepresentative of real base rates where intrusion events are rare. False positive rate on a long normal run is never measured.
- **Internal inconsistencies in Table 6**: SVM and MLP F1 do not match their precision and recall.
- **Promised results missing**: One-Class SVM and LSTM have no detection numbers; the training-time table promised on p. 12 is absent; the claims that trees "cannot detect intrusions that have not been previously learned" and that One-Class SVM can (p. 13) are not tested.
- **The unseen-data latency test** uses "a basic attack that every classifier studied was able to detect" (p. 13); detection quality on that novel data is not reported, only time.
- **Overhead benchmark is synthetic** (sysbench prime / memory), not the real controller workload; the device benchmarked is unclear ("a powerful device connected to an electrical outlet", p. 12). Event rate during the benchmark is not reported; a CPU-bound prime loop makes few syscalls, so overhead is likely understated for syscall-heavy work.
- **Mimicry resistance** is asserted (p. 13) but not tested.
- **No baseline** (no simple rule, no network-only IDS) to back the claim that host traces beat network data.
- **One device, one app, no repeats of the attack sessions**, no data or code released (p. 14).
- Odd values: Fig. 5 shows `d_timestamp: 1780004334` for an open/read (p. 13). If this is ns, an `open` took 1.78 s, which is implausible. Units are not stated.

## Open questions the paper leaves

- Is the exfiltration (spying) attack actually detected, and by which features (daddr, dest_port, p_name)? Our `data-exfiltration` blueprint can answer this with a per-run verdict and named evidence.
- How many false alarms on long normal runs, at real base rates? Our labelled normal runs could measure this.
- Does detection hold for attacks not seen in training? Our held-out test set protocol addresses this kind of question for RCA.
- Can a set-membership rule ("new (process, destination) pair") match the ML result? A blueprint decision rule is exactly that kind of test; we could show the rule is enough.
- What is the overhead under a syscall-heavy, real workload? Our VM collection with the full kernel profile gives real numbers.
- How does volume (bytes out per process per destination) help? The paper never uses packet length.

## How we can use it

- **Related-work sentence (draft):** "Gassais et al. (2020) trace an IoT controller with LTTng and train per-event classifiers on syscall and network fields, reaching near-perfect scores on seven attacks including a data-exfiltration tool; their labels come from set membership in a normal-behaviour database and their split is random over events, so the scores mainly show memorisation of known tuples. We instead encode the detection logic as a written blueprint with an explicit decision rule, and evaluate on held-out runs."
- **Method to borrow:**
  - The normal-baseline database idea: build per-process sets of (comm, parent comm, file path, destination addr:port) from normal runs, then flag tuples never seen before. This is a cheap, explainable blueprint tool.
  - The FSM merge of syscall entry/exit into one event with duration and return value (p. 6), which we already do in spirit with Babeltrace tools.
  - Recover process name from sched events (p. 6), as we do.
- **Kernel events and signals a `data-exfiltration` blueprint should check** (derived from this paper's features, Table 1-2, plus the gaps it leaves):
  - `net_dev_queue` (and in our profile any `net_*`/`skb` events with length): per process, new destination IP or port not seen in the normal baseline; sum of bytes sent per (process, daddr). The paper uses address/port only; we should add volume and rate, which it ignores.
  - Socket syscalls `socket`, `connect`, `setsockopt`, `sendto/sendmsg/write/writev` on socket fds: a process that does not normally open outbound connections now does. `connect` return value and destination.
  - File access syscalls `open/openat`, `read`, `getdents64`, `access`, `readlinkat`: reads of sensitive or data paths (e.g. `/etc/passwd`, app data) by an unexpected process or parent (p. 7 example).
  - Read-then-send pattern: the same TID reads a file or local socket and then writes to an outbound socket soon after. The paper only does per-event classification, so this sequence check is an addition.
  - Process lineage: `sched_process_fork`, `sched_process_exec`, `execve`, `clone` with parent/child comm; new binaries such as `wget`, `busybox`, `bash` spawned from a service (Mirai pattern, p. 8). `chmod` on a freshly written file is a strong drop-and-run sign.
  - Optional: `module_load` (rootkit-style persistence), `kill/tgkill`.
  - Limits to state in the blueprint: kernel events alone do not show payload content, TLS hides data, and an exfiltrator that reuses a normal process and destination (the "covert channel is efficient enough" case, p. 13) will not trip a new-tuple rule; only volume/timing anomalies remain.
- **Compare with our results:** their overhead numbers (+0.25% to +1.52% mean CPU, up to +7.49% p95, Table 4) are a reference point for our LTTng overhead, but measured with sysbench and snapshot mode, so not directly comparable to our full-profile session tracing.
- **Weakness or reviewer comment of ours it helps fix:** IDs to be matched against PLAN.md by the main agent. Threats a reviewer could raise using this paper: (1) "Your blueprints are hand-written rules; ML on kernel events already gives 99.99%." Answer: their labels are circular and split leaks; our held-out protocol is stricter. (2) "Per-event analysis cost": their 1-9 ms per event shows ML per event does not scale to millions of events; our tools aggregate first, then the LLM reads a summary.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on kernel tracing: LTTng kernel traces, Babeltrace processing, syscall entry/exit merging, process attribution from sched events, and LTTng overhead measurement with snapshot mode (p. 5-6, 11-12).
- Knowledge encoding: none written down. Expertise lives in the feature selection (Table 1), the chosen tracepoints (Table 2), and the trained model. No SOP, runbook or procedure. This is the main difference from our blueprints, which state mechanism, signal and decision rule in text plus a tool.
- Modality: kernel traces only (no metrics, logs, app traces).
- Evaluation style: random event-level 5-fold CV, no held-out attack types, no cost of analysis beyond per-event latency. Our frozen dev/test protocol and per-run verdicts are stronger on leakage.
- Security, not performance RCA: it detects intrusions, not root causes of slowdowns. Useful only for our security-style blueprint (data exfiltration) and as a kernel-trace-ML contrast.

## To verify

- Issue number: not printed in the PDF; the journal uses article numbers (9:62). Left empty.
- Whether the overhead benchmark (Tables 4-5) ran on the Raspberry Pi or another machine; the paper is unclear (p. 12).
- Whether Table 6 F1 values are fold-averaged (which could explain the mismatch with precision/recall) or simply wrong.
- Units of `d_timestamp` in Fig. 5 (p. 13).

## Terms

- HIDS (host-based intrusion detection system): a security monitor that looks at what happens inside one machine (system calls, processes, files) instead of only its network traffic.
- NIDS (network-based intrusion detection system): a security monitor that looks only at network packets between machines.
- Misuse detection: finding attacks by matching known attack signatures or rules.
- Anomaly detection (security sense): finding attacks by flagging behaviour that differs from a learned normal profile.
- Data exfiltration: an attacker secretly copying data out of a system to a place they control.
- LTTng snapshot mode: the tracer keeps events in a memory ring buffer and writes out only the current buffer content when asked, instead of streaming everything.
- net_dev_queue: a Linux kernel tracepoint hit when a network packet is queued for sending on a network device; it carries packet details such as length and addresses.
- One-hot encoding: turning a text value (like a file name) into many 0/1 columns, one per possible value.
- One-Class SVM: a model trained only on normal data that flags anything outside the learned normal region.
- Mimicry attack: an attack designed to produce the same system-call pattern as normal behaviour so a host IDS cannot see it.
- Mirai: a 2016 IoT botnet that logged into devices with default passwords and used them for large DDoS attacks.
- Hail Mary attack (Metasploit): launching many known exploits at once, hoping one works.
- Undersampling: removing some examples of the common class so the classes are more balanced for training.
