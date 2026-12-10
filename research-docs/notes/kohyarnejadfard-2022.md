# LSTM next-event anomaly detection on LTTng span sequences (Ciena microservices)

## Citation

- **APA:** Kohyarnejadfard, I., Aloise, D., Azhari, S. V., & Dagenais, M. R. (2022). Anomaly detection in microservice environments using distributed tracing data analysis and NLP. *Journal of Cloud Computing, 11*, 25. https://doi.org/10.1186/s13677-022-00296-4
- **In-text:** (Kohyarnejadfard et al., 2022)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/kohyarnejadfard-2022-anomaly/paper.pdf`
- **Version:** Published, open access (CC BY 4.0). Journal of Cloud Computing: Advances, Systems and Applications (Springer Open). Received 17 March 2022, accepted 13 July 2022 (p. 15). Page numbers are the article's own "Page X of 16".
- **Cite key:** kohyarnejadfard2022anomaly

```bibtex
@article{kohyarnejadfard2022anomaly,
  author  = {Kohyarnejadfard, Iman and Aloise, Daniel and Azhari, Seyed Vahid and Dagenais, Michel R.},
  title   = {Anomaly detection in microservice environments using distributed tracing data analysis and {NLP}},
  journal = {Journal of Cloud Computing},
  year    = {2022},
  volume  = {11},
  number  = {},
  pages   = {25},
  doi     = {10.1186/s13677-022-00296-4}
}
```
(The paper prints "(2022) 11:25". 25 is the article number. No issue number is printed. See "To verify".)

## Why it matters for our paper (2–4 lines)

It is the closest prior work that does anomaly detection on LTTng traces of a real industry microservice system (Ciena), from the same lab group (Dagenais, Polytechnique Montreal) and with a Ciena co-author. It is a learned, unsupervised detector. It only flags "unexpected events". Root cause is left to a human who looks at Trace Compass views. Our blueprints encode the diagnosis knowledge that this paper leaves to the human. Use it in related work (learned detection on kernel/LTTng traces) and in the discussion (detection versus diagnosis).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (framework + case study) |
| Data source | LTTng traces of a proprietary Ciena distributed (microservice) application, collected through lttng-relayd, merged in Trace Compass (p. 5, p. 9) |
| Scope (country, system, domain) | One industrial system (Ciena), telecom/networking software, 2-node VM testbed (p. 9) |
| Period | Not stated. Traces from "previous stable releases" and one newer release (p. 9, p. 10) |
| Sample size (N, unit) | Training: 12 traces of 5 to 10 min, 61,709 spans, about 5 million windows, 4,028 unique keys (p. 9, p. 10). Test: 3 scenario traces, about 450k to 520k predictions each (p. 11) |
| Main method | Spans rebuilt from request/response tags; each span becomes a sequence of "keys" (event name + arguments); 2-layer LSTM predicts the next key from the last 17 keys; key is "unexpected" if its predicted probability < 0.5 (p. 6 to 9) |
| Evaluation (metric, baseline) | 10-fold CV of next-key prediction (macro precision/recall/F) on normal data; qualitative plots for 3 scenarios (new release, CPU stress, disk stress). No baseline method compared (p. 10 to 14) |
| Main finding (one line, with number) | Next-key prediction F_score 0.9759 (p. 10, p. 11, Table 2); unexpected-key rate rises from 6.2% (new release, no fault) to 13.4% (CPU) and 14.8% (disk) (p. 11, Table 3, our arithmetic) |

## Section-by-section notes

### Abstract
- Proposes an NLP-based method to detect performance anomalies in spans and find "release-over-release regressions" (p. 1).
- Claims "the whole system needs no prior knowledge" (p. 1). Meaning: trained only on normal traces, no labels.
- Headline number: "F_score of 0.9759" (p. 1). This number is next-event prediction quality on normal data, not anomaly-detection quality (see weaknesses).
- Claims it "speeds up root cause analysis" through Trace Compass visualizations (p. 1). No time measurement backs this.

### Introduction
- Motivation: microservices are distributed, change often (many releases per day), and changes cause many false alarms from monitoring tools (p. 2).
- Key idea: events in a span follow a "grammar", like words in a sentence. So a language model of events can spot sequences that break the grammar (p. 2).
- Point anomalies and metric-based methods "cannot always identify the root cause" (p. 2).
- Contributions (p. 2 to 3):
  - LTTng instead of OpenTracing. OpenTracing gives only a DAG of spans; LTTng gives kernel and userspace events "with higher resolution" (p. 2).
  - A hand-made data extraction module in Trace Compass that rebuilds spans and sub-spans from request/response tags (p. 2).
  - LSTM model that predicts the next event name plus its arguments (event type, tag, process name) (p. 2).
  - System view and service (span) view of anomalies; visualizations said to "considerably reduce troubleshooting time" (p. 2 to 3).
  - Release-over-release regression detection (p. 3).

### Previous work
- APM tools, Jaeger, Zipkin: high-level, "do not offer kernel events" (p. 3).
- Statistical/threshold methods need a live threshold "practically impossible to set in real-time" (p. 3).
- HHMM on CPU/memory/network metrics; clustering (hard to interpret); supervised SVM, fuzzy logic (labels hard to get) (p. 3).
- LSTM on distributed tracing data [31, 32] ignore event arguments (p. 3).
- DeepLog [35] models logs as language; Wang et al. [38] build call trees from OpenTracing (p. 3 to 4).
- Their differences (p. 4): tracing data not metrics; no threshold needed (but see weaknesses: they use two 0.5 thresholds); LTTng not OpenTracing; unsupervised; uses event arguments (citing Fournier et al. MSR 2021 [39]); Trace Compass for output analysis.

### Anomaly detection framework
Three modules: tracing, data extraction, analysis (Fig. 1, p. 4).

**Tracing module (p. 4 to 5).**
- LTTng on each node streams to a manager running lttng-relayd (Fig. 2, p. 5).
- Trace Compass merges node traces into one time-sorted event list per trace T_i (p. 5).
- Dataset built from many releases of a Ciena application, chosen because public datasets "do not inherently contain information needed to extract spans" (p. 5).
- "spans can not be directly retrieved using LTTng" (p. 5).

**Data extraction module (p. 5 to 8).**
- Implemented in Trace Compass scripting (EASE) plus Python (p. 5, p. 9).
- Extracting spans: each span starts with a request event and ends with a response event with the same tag. Sub-span tags embed the parent tag, e.g. 00/01 under 00 (Fig. 4, p. 6 to 7). These request/response events are application tracepoints in Ciena's code, not kernel events.
- Construction of sequences: all other "userspace and kernel events" are assigned to a span by matching TID and PID with events already in that span, then placed by timestamp (p. 6 to 7).
- Arguments used (Table 1, p. 8):
  - Request/Response key = event name + event type + tag + procname.
  - Other events key = event name + procname + message.
- Keys are text strings; the vocabulary V has d unique keys (p. 8).
- They note a vocabulary blow-up: each added argument with β values multiplies the key count by β (p. 8). This is why they stop at a few arguments.
- **Which events exactly?** The paper never lists the tracepoints or kernel events enabled. It says the common fields are name, procname, TID, PID, timestamp, message, event type (p. 7). A "message" field and a "tag" field are not standard LTTng kernel fields. This suggests most keys come from Ciena's own userspace tracepoints. See weaknesses.

**Analysis module (p. 8 to 9).**
- Next-key prediction as multi-class classification. Each of the d keys is a class (p. 8).
- Input: a window of α consecutive keys; output: probability of each possible next key (Fig. 5, p. 8).
- Sequences shorter than α are dropped as "light operations that are often not prone to performance anomalies" (p. 8).
- Model: 2 hidden LSTM layers, α blocks per layer, softmax output, categorical cross-entropy loss (Fig. 6, p. 9).
- Detection rule: the real next key is "unexpected" if its predicted probability is "less than the confidence threshold of 0.5" (p. 9). Different from DeepLog, which uses top-g candidates.

### Evaluation
**Experimental setup and dataset generation (p. 9).**
- Two VMs, each 2 cores (Intel Broadwell), 4 GB RAM, Oracle Linux; a manager VM runs lttng-relayd (p. 9).
- Training: 12 traces of 5 to 10 min from previous stable releases; 61,709 spans after removing incomplete spans; 4,028 unique keys (p. 9).
- PyTorch; trained on 2x Xeon Bronze 3104 + NVIDIA TITAN V (p. 9).
- Code released: github.com/kohyar/LTTng_LSTM_Anomaly_Detection (p. 9, footnote). Data only "on reasonable request" (p. 15).

**Evaluation of the anomaly detection framework (p. 10).**
- About 5 million training windows from the 61,709 spans; 4,028 classes (p. 10).
- Metrics: per-class precision, recall, F, then averaged over the 4,028 classes (macro average) (p. 10, Eq. 1 to 3).
- α searched over 8 to 30. 8 is the minimum sequence length in the training data. F drops for α > 19. α = 17 chosen as best F per training time (Fig. 7, p. 10 to 11).
- 10-fold CV: precision 0.9774, recall 0.9760, F 0.9759 (Table 2, p. 11).
- Note: "sequences smaller than α are very rare" (p. 8) but the minimum length is 8 (p. 10), so with α = 17 every span of length 8 to 17 is ignored. They do not say how many spans that removes.

**Analysis of practical use-cases (p. 10 to 13).**
- Test on a newer release in three scenarios (p. 10):
  1. Normal run of the new release, no fault.
  2. CPU stress: compress/decompress random data in a loop ("zip bombs").
  3. Disk stress: create a file and copy it repeatedly in a loop.
- Table 3 (p. 11): unexpected keys / predictions.
- Anomalies are not flagged on one unexpected key; they look at the frequency of unexpected keys over time (p. 11). No exact rule given for "high frequency".
- System-based view: 1-second bins over a 5-minute trace; plot of unexpected/predictions per bin (Fig. 8, p. 12 to 13). "The peaks ... correspond exactly to the moments the anomalies were injected" (p. 13). No injection times are shown on the plot.
- Service-based view: a span is anomalous if its rate of unexpected keys > 0.5 (p. 13). Fig. 9 shows anomalous spans in the CPU-stress trace (p. 13).

**Root cause analysis (p. 14).**
- Model output converted to Google Trace Event format with three added fields: unexpected or not, span tag, span abnormal or not (p. 14).
- A Trace Compass script draws a per-process time chart (Fig. 10, p. 14).
- Filtering on one anomalous span's tag pointed to a process (PROC-X) "that caused this problem"; it "was present in many other abnormal spans as well" (p. 14). Process names were changed for Ciena security rules (p. 14).
- This is the whole RCA evidence: one case, shown by one screenshot, read by the authors.

### Conclusion (p. 14 to 15)
- Restates: general, no prior knowledge, easy to deploy, "no particular assumptions and settings" (p. 15).
- Future work: "we will examine the impact of employing kernel tracing on the proposed approach"; use more event arguments; try other NLP techniques (p. 15).
- This future-work line is odd: the paper claims kernel events throughout, but the future work says kernel tracing is still to be examined. Most likely the experiments used mainly or only userspace tracepoints.

### Back matter (p. 15 to 16)
- Funding: NSERC, Ciena, Ericsson, EfficiOS (p. 15). EfficiOS maintains LTTng; Ciena owns the system under test.
- Data and materials: on request (p. 15).
- 41 references; DeepLog, Fournier et al. (MSR 2021, syscall arguments), Nedelkoski et al. (multimodal tracing) are the most relevant.

## Tables and figures explained

- **Fig. 1 (p. 4):** pipeline. Tracing module, then data extraction (span trees, key sequences), then analysis (model, anomaly detection and root cause identification). Note "root cause identification" is a box in the analysis module, but in the text it is a human reading Trace Compass.
- **Fig. 2 (p. 5):** LTTng on each node, relay daemon on a manager. Standard LTTng streaming setup.
- **Fig. 3 (p. 6):** many traces, each split into spans, each span into a key sequence S_i. Training set is the union.
- **Fig. 4 (p. 7):** span tree from tags (00, 00/01, 00/02). This only works because Ciena's software already puts hierarchical tags in its request/response tracepoints. Not general LTTng behaviour.
- **Table 1 (p. 8):** the key recipe. Request/Response: name, type, tag, procname. Others: name, procname, message. All strings. Including "tag" in the key is surprising: if tags are unique per request, the vocabulary would explode. With only 4,028 keys, tags must come from a small fixed set (span type codes). The paper does not explain this.
- **Fig. 5, Fig. 6 (p. 8 to 9):** standard 2-layer LSTM next-token model. Nothing new in the architecture. No hidden size, embedding, learning rate, epochs given.
- **Fig. 7 (p. 11):** (A) macro F of next-key prediction vs α from 8 to 22. All bars sit between about 0.964 and 0.976. So α changes F by about one point only. Peak is α = 17 (about 0.976). (B) F / training time for α 11 to 19, α = 17 highest (about 1.085). Training time units are not given, so the ratio has no clear unit. The selection is done on the same data later used for 10-fold CV.
- **Table 2 (p. 11):** P 0.9774, R 0.9760, F 0.9759. Meaning: on normal held-out windows, the model's top prediction matches the real next key about 97.6% of the time (macro-averaged over classes). This is how well it learned the "grammar". It says nothing about how often real anomalies are caught or how many false alarms appear.
- **Table 3 (p. 11):** unexpected keys / predictions.
  - Scenario 1 (new release, no fault): 32,043 / 518,503 = 6.2%.
  - Scenario 2 (CPU stress): 65,507 / 489,593 = 13.4%.
  - Scenario 3 (disk stress): 66,978 / 453,781 = 14.8%.
  - Meaning: stress roughly doubles the rate of unexpected keys versus the no-fault run. But the no-fault new release already has 6.2% unexpected keys. Compare with the ~2.4% error implied by Table 2 on old releases. So about 4 points of the baseline come from release changes (or drift), and stress adds about 7 to 9 points. One trace per scenario, no variance.
- **Fig. 8 (p. 12):** unexpected/predictions per 1-second bin. Caption order: (A) CPU, (B) disk, (C) new release no fault. (A) and (B) each show 4 clear plateaus at about 0.6 to 0.7, with background near 0 to 0.15. (C) shows 2 peaks at about 0.3. I looked at it as an image. So the detector separates stress periods well in time, by a large margin. But (C) shows a no-fault run can reach 0.3, so a fixed alarm level would need care. No injection timestamps are overlaid, so "correspond exactly" (p. 13) is not checkable from the figure. Also, the caption labels (A = CPU, B = disk, C = no fault) do not follow the text's scenario numbering (1 = no fault, 2 = CPU, 3 = disk).
- **Fig. 9 (p. 13):** anomalous spans (rate > 0.5) for the CPU-stress trace, spans 0 to 2500 by start time. Clusters around spans 545 to 600, 800 to 830, 1220 to 1270, 1460 to 1500, which match four stress windows. Very few isolated bars elsewhere. Y-axis label in the image is "Number of predictions" (0 to 3000), while the text says the y-axis is "the rate of unexpected keys" (p. 13). So the bar height is likely the span length in predictions, not the rate. Text and figure disagree.
- **Fig. 10 (p. 14):** Trace Compass time chart. (A) a normal span: one BUSY state of PROC-A inside a request of about 14 ms. (B) an anomalous span of about 300 ms: many PROC-A threads (7290 to 7299) firing, PROC-X (7664) holds a long REQ/SPAN-B row. The caption says PROC-X caused the problem. From the image alone I cannot see why PROC-X is the cause and not a symptom; the paper does not explain the reasoning.

## Key findings to cite (with page numbers)

- Next-key prediction on normal traces: precision 0.9774, recall 0.9760, F 0.9759, 10-fold CV (p. 11, Table 2).
- Training data: 12 traces (5 to 10 min), 61,709 spans, about 5 million windows, 4,028 unique keys (p. 9, p. 10).
- Window size α = 17 chosen from 8 to 30; F > 0.97 for α 11 to 19 (p. 10, Fig. 7 p. 11).
- Unexpected-key threshold 0.5 on predicted probability (p. 9); anomalous-span threshold 0.5 on the span's unexpected-key rate (p. 13).
- Unexpected keys: 32,043 of 518,503 (no fault), 65,507 of 489,593 (CPU stress), 66,978 of 453,781 (disk stress) (p. 11, Table 3).
- Testbed: 2 VMs, 2 cores and 4 GB RAM each, Oracle Linux, LTTng relayd (p. 9).
- RCA is manual through Trace Compass, shown on one anomalous span (p. 14, Fig. 10).

## Quotable sentences

> "similar to words in natural language processing, events as elements of a sequence follow specific patterns and grammar rules." (p. 2)

> "Even if a tracer can record all the execution details, it is still hard to detect the source of the problem inside the trace files." (p. 2)

> "Without such visualizations, manually tracking the performance of systems within low-level tracing data, possibly including thousands of events from different spans, is indeed a very exhausting task." (p. 3)

> "Notably, the whole system needs no prior knowledge, which facilitates the collection of training data." (p. 1)

> "In the future, we will examine the impact of employing kernel tracing on the proposed approach." (p. 15)

## Methodology weaknesses and things glossed over

- **The headline F_score is not an anomaly-detection score.** 0.9759 is next-key prediction on normal data (p. 10 to 11). There is no labelled anomaly test, no precision/recall of detection, no false-alarm rate. The abstract presents it as if it shows detection quality (p. 1).
- **Leakage in 10-fold CV.** Windows of length 17 slide by one key, so neighbouring windows share 16 keys. A random split puts near-copies in train and test. Spans from the same trace also share patterns. This inflates Table 2. A split by trace or by release would be fair. Not discussed.
- **α tuned on the same data as the CV** (p. 10). No separate validation set.
- **No baseline.** Not compared with DeepLog, n-gram models, simple frequency counts, or plain latency/CPU metrics. With CPU and disk stress, a CPU-utilisation or span-latency threshold would probably catch these windows too. The paper does not show what the LSTM adds.
- **Only two crude faults** (CPU stress, disk stress), one run each, injected on a 2-core VM where stress saturates the box. Easy cases. No network, memory, lock, or code-level faults.
- **No ground truth for "regressions".** Scenario 1's 6.2% unexpected keys are called release changes, but nothing checks whether they are real regressions or just new code paths (false alarms). Release-over-release detection is claimed (p. 3) but not evaluated.
- **"Kernel events" claim is unclear.** Keys use "message", "tag", "event type" fields (Table 1, p. 8), which are application tracepoint fields. The list of enabled tracepoints is never given. Future work says kernel tracing is still to be examined (p. 15). A reader cannot tell if any kernel events were used.
- **"No prior knowledge" and "no threshold" are overstated.** Span extraction needs Ciena's request/response tags with hierarchical structure (p. 6), and events are tied to spans by TID/PID. Two 0.5 thresholds are used (p. 9, p. 13), and a "high frequency" rule that is never specified (p. 11).
- **Event-to-span assignment by TID/PID** (p. 6 to 7) is weak for thread pools, async I/O, or kernel work done in other contexts (softirq, kworkers). Not discussed.
- **Short spans dropped.** Spans shorter than α = 17 are ignored (p. 8), but the minimum length is 8 (p. 10). The share of dropped spans is not reported.
- **RCA claim rests on one screenshot** (Fig. 10, p. 14) read by the authors. No count of cases, no time saving measured, no user study, even though the paper claims it "considerably reduce[s] troubleshooting time" (p. 2 to 3).
- **Figure/text mismatches:** Fig. 8 panel order vs scenario numbers; Fig. 9 y-axis label "Number of predictions" vs text "rate of unexpected keys" (p. 12 to 13).
- **Missing model details:** hidden size, embedding, epochs, learning rate, training time units, inference cost, tracing overhead. Not reproducible from the text, though code is public (p. 9).
- **Closed data.** One proprietary system; data only on request (p. 15). Generality ("applicable to any microservice") is asserted, not tested.

## Open questions the paper leaves

- How good is detection itself (precision, recall, false alarms) on labelled faults? Our 1079 labelled runs with fault windows could measure this for a learned detector of this type.
- Does the LSTM beat a metric threshold or a simple n-gram model for these faults? We could run such baselines on our kernel traces.
- Do kernel events add anything over userspace events? Our runs have kernel traces plus app traces, so a modality ablation could answer it.
- How does a detector say *why* (CPU contention vs disk vs lock)? This paper stops at "unexpected"; our blueprints give a named root cause and mechanism.
- Does the model survive release changes without retraining? 6.2% baseline unexpected rate on a new release suggests heavy drift. Our approach has no training step, so it does not have this problem, but our tools have hand-set thresholds that may drift in other ways.
- How many spans or events are lost by TID/PID assignment and by dropping short spans?

## How we can use it

- **Related-work sentence (draft):** Kohyarnejadfard et al. (2022) train an LSTM on sequences of LTTng events grouped into spans of an industrial microservice system and flag events with low predicted probability as anomalies; root-cause analysis is then left to an engineer who inspects Trace Compass views. Our work targets that second step: blueprints encode the diagnosis procedure and an agent applies it to the kernel trace.
- **Method to borrow:**
  - Their two views (system-level rate per time bin, span-level rate) are a simple way to show *where* in a trace a problem sits. A selector or a first tool could produce a similar "hot window" view before blueprint tools run.
  - Building a key from event name + procname + a small set of arguments, and the warning about vocabulary blow-up (p. 8), is useful if we ever add a learned baseline.
  - The Trace Event format export with extra fields (p. 14) is a cheap way to show tool verdicts in Trace Compass or Perfetto for the demo.
- **Compare with our results:**
  - Expert knowledge: they claim "no prior knowledge" (p. 1); all knowledge is in the learned grammar and in the engineer who reads Fig. 10. We encode knowledge explicitly as written blueprints with a decision rule and a verdict line. This is the main contrast for our intro.
  - Data: LTTng, mostly userspace tracepoints with app-specific tags (unclear kernel use) vs ours: kernel traces (sched, syscalls, block, net, power) as the primary modality.
  - Evaluation: they have no labelled detection test, no baseline, one run per fault, CV with window overlap. We have 79 problems, 1079 labelled runs, tools-only sweep, agent with correct/wrong/no blueprint, a frozen dev/test protocol and held-out test set. We can state this difference plainly.
  - Output: theirs is "unexpected key / anomalous span"; ours is a named root cause plus evidence.
- **Weakness or reviewer comment of ours it helps fix:**
  - A reviewer may ask "why not a learned anomaly detector on kernel traces?" This paper is the answer to cite: it detects "something is off" but does not name the cause, needs retraining across releases, and needs app-specific span tags.
  - A reviewer may also say "learned methods need no expert knowledge, your blueprints do". We should answer with the cost of writing blueprints vs the cost of training data and retraining, and with the fact that their RCA step still needed an expert (p. 14).
  - Threat for us: they show CPU and disk stress are easy to spot in kernel/LTTng data. A reviewer may say our easy fault families are also trivially detectable. We should report per-family difficulty and include a simple threshold baseline.
  - (No PLAN.md ids were given in my brief; to map later.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link. Same tool chain (LTTng, relayd, CTF, Trace Compass), same domain (microservices), an industrial system, and the same lab lineage (Dagenais).
- It covers detection; our work covers diagnosis. Their final RCA step is a human reading a Trace Compass time chart (p. 14). Our agent + blueprint does that step in a structured, checkable way.
- Their CPU and disk stress scenarios overlap with our CPU-cap / noisy-neighbour and disk families, so we can say those are detectable with learned models and then show that we also name the mechanism.
- No agent, no LLM, no written procedures in this paper.

## To verify

- BibTeX `pages`/`number`: the paper prints "(2022) 11:25" (p. 1). 25 is the article number; whether to put it in `pages` or an `articleno` field depends on the citation style. No issue number is printed.
- Whether kernel events were actually enabled in the experiments (paper text says yes on p. 2 and p. 6; future work on p. 15 suggests not). Check the GitHub repo (github.com/kohyar/LTTng_LSTM_Anomaly_Detection) if this matters.
- Units of "training time" in Fig. 7(B) are not given.

## Terms

- LTTng: a low-overhead Linux tracer that records kernel and userspace events to files.
- lttng-relayd: the LTTng daemon that receives trace data streamed over the network from other machines.
- CTF (Common Trace Format): the binary file format LTTng writes traces in.
- Trace Compass: an Eclipse-based tool for viewing and analysing traces, with scripting support.
- Tracepoint: a fixed hook in code that, when enabled, records an event with its fields.
- Span: one unit of work in a distributed request, from its start (request) to its end (response).
- Sub-span: a smaller span inside a parent span, for example a call to another service.
- Key: in this paper, a text label made of an event name plus a few of its arguments; the "word" the model learns.
- LSTM (long short-term memory): a type of recurrent neural network that learns patterns in sequences.
- Next-event (next-key) prediction: training a model to guess the next item in a sequence; a low-probability real next item counts as unexpected.
- Unexpected key: an event whose predicted probability, given the previous 17 events, was below 0.5.
- Macro-averaged F-score: the F-score computed for each class separately and then averaged, so rare classes count as much as common ones.
- 10-fold cross-validation: splitting data into 10 parts and testing on each part once while training on the other 9.
- Release-over-release regression: a slowdown or behaviour change introduced by a new software version compared with the previous one.
- Google Trace Event format: a JSON trace format that tools like Chrome tracing and Trace Compass can open.
- DeepLog: an earlier LSTM method that treats system logs as a language and flags log lines the model did not expect.
