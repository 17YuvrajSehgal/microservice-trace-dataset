# RCACopilot: LLM root-cause category prediction for cloud incidents, driven by expert-built incident handlers

## Citation

- **APA:** Chen, Y., Xie, H., Ma, M., Kang, Y., Gao, X., Shi, L., Cao, Y., Gao, X., Fan, H., Wen, M., Zeng, J., Ghosh, S., Zhang, X., Zhang, C., Lin, Q., Rajmohan, S., Zhang, D., & Xu, T. (2024). Automatic root cause analysis via large language models for cloud incidents. In *EuroSys '24, April 22–25, 2024, Athens, Greece*. ACM. https://doi.org/10.1145/3627703.3629553
- **In-text:** (Chen et al., 2024)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/rcacopilot-2024/paper.pdf`
- **Version:** Preprint. arXiv:2305.15778v4 [cs.SE], 13 Nov 2023 (p. 1 margin). It is typeset in the EuroSys '24 format with the ACM DOI, so it looks like the camera-ready text, but page numbers in the proceedings may differ (this PDF has pages 1-15). The proceedings title and page range are not printed in the PDF.
- **Cite key:** chen2024rcacopilot

```bibtex
@inproceedings{chen2024rcacopilot,
  author    = {Chen, Yinfang and Xie, Huaibing and Ma, Minghua and Kang, Yu and Gao, Xin and Shi, Liu and Cao, Yunjie and Gao, Xuedong and Fan, Hao and Wen, Ming and Zeng, Jun and Ghosh, Supriyo and Zhang, Xuchao and Zhang, Chaoyun and Lin, Qingwei and Rajmohan, Saravan and Zhang, Dongmei and Xu, Tianyin},
  title     = {Automatic Root Cause Analysis via Large Language Models for Cloud Incidents},
  booktitle = {EuroSys '24},
  year      = {2024},
  pages     = {},
  publisher = {ACM},
  doi       = {10.1145/3627703.3629553}
}
```

## Why it matters for our paper (2–4 lines)

RCACopilot is the best-known industry system where experts write a per-incident-type diagnosis workflow ("incident handler") and an LLM then reasons over what the workflow collected. That is the closest prior work to our blueprints. It belongs in related work and in the method section, where we must say clearly how a blueprint differs from a handler. Its evaluation (one split, closed label set, no leakage control) also shows what reviewers will expect us to do better.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + deployed system (industry, Microsoft) |
| Data source | 653 real incidents from one year of Microsoft's "Transport" email service (p. 10); diagnostic info = logs, exception stack traces, probe results, socket metrics collected by handlers (p. 7-8) |
| Scope (country, system, domain) | Cloud incident management; one large email service (about 150 billion messages per day, p. 3, p. 10) |
| Period | One year; exact dates not given (p. 4, p. 10). Example incident dated 11/21/2022 (p. 8) |
| Sample size (N, unit) | 653 incidents, split 75% train / 25% test (p. 10). Number of root-cause categories not stated |
| Main method | Alert type -> expert-built handler (decision tree of reusable actions) collects data; GPT summarises it to 120-140 words; FastText embedding + time-decayed nearest-neighbour search picks K=5 past incidents from different categories as few-shot CoT demos; GPT-4 picks the matching category or "Unseen incident" and explains (p. 6-9) |
| Evaluation (metric, baseline) | Micro-F1 and Macro-F1 on root-cause category; baselines FastText, XGBoost, fine-tuned GPT-3.5, GPT-4 zero-shot, GPT-4 with GPT embeddings (p. 10-11) |
| Main finding (one line, with number) | Micro-F1 0.766, Macro-F1 0.533 with GPT-4, against at best 0.257 / 0.144 for baselines (Table 2, p. 11) |

## Section-by-section notes

### Abstract
- RCACopilot matches incoming incidents to "incident handlers" by alert type, collects runtime diagnostic info, predicts the root-cause category and writes an explanation (p. 1).
- Data: a year of Microsoft incidents. "RCA accuracy up to 0.766" (p. 1). Note: this 0.766 is micro-F1 (Table 2, p. 11). For single-label classification micro-F1 equals plain accuracy, so the wording is fair.
- The data-collection part has been in use at Microsoft "for over four years" (p. 1).

### 1. Introduction
- Incident life cycle: detection, triage, diagnosis, mitigation (p. 1).
- "Information spectrum" idea: RCA is hard both when there is too little data and when there is too much (p. 1-2). Handlers are meant to collect just the right data.
- Troubleshooting guides (TSGs) are the current expert knowledge form. Problems: too many to search, go out of date, miss details, absent for new incident types (p. 2).
- Against fine-tuning (Ahmed et al., ICSE'23): title and summary alone miss signals; fine-tuning is costly and needs many samples; hard to keep updated; may hallucinate more over time (p. 2).
- The handler idea: "automated workflows tailored to each alert type, made up of reusable actions reflecting OCEs' expertise" (p. 2).
- Root-cause prediction was prototyped and then deployed by one incident team "for a period spanning several months" (p. 2).
- Three contributions: the end-to-end system with OCE-built workflows; the LLM prediction step; real adoption at Microsoft (p. 2-3).

### 2. Background and Motivation
- 2.1: RCA = data collection, data analysis, hypothesis verification (p. 3).
- 2.2: Multi-source data (traces, logs, metrics) gives a fuller view but is large, noisy and can conflict (p. 3).
- Figure 1 (p. 3): a real TSG for "poisoned messages". It is a short list of human steps: open a dashboard, look at an exception table, check logs.
- 2.2.3 TSG limits (p. 3-4): manual data integration; outdated (the "Exception Table" feature was not added to the TSG when released); not detailed enough ("check the Poison Message Logs" with no detail); may skip common checks like disk space.
- 2.3: LLMs could take over the interpretation step (p. 4).
- 2.4: Unlike AutoTSG [42], which turns existing TSGs into workflows with AI, here experienced OCEs build the automated pipeline themselves (p. 4). Goal is RCA "predominantly automated, requiring minimal manual verification" (p. 4).

### 3. Insights from Incidents
- One-year qualitative study of the email service's incidents, categorised by experienced OCEs (p. 4). The method is described only as "rigorous qualitative analysis" and "intuitively derived" (p. 4). No coding protocol, no agreement measure.
- Insight 1: one data source is not enough. Example: hub port exhaustion. The alert says "cannot connect to front door server", nothing about DNS or UDP ports (p. 4).
- Insight 2: same-cause incidents recur fast. 93.80% of recurring incidents reappear within 20 days (Figure 2, p. 4-5). InvalidJournaling recurred 11 times in 15 days; DispatcherTaskCancelled 22 times in a week; DeliveryHang 6 times in a month (p. 5).
- Insight 3: new root causes are common. 24.96% (163 of 653) of incidents have a new root-cause category (Figure 3, p. 6). No TSG exists for these.
- Table 1 (p. 5): 10 example categories with severity, scope, occurrence count, symptom, cause (see below).

### 4. RCACopilot
Two stages: diagnostic information collection, then root-cause prediction (Figure 4, p. 6-7).

**4.1 Collection stage (the incident handlers, our closest analogue to blueprints).**
- One handler per alert type. Alert types group alerts by monitor. Incidents with the same alert type share symptoms but "may stem from different root causes" (p. 6). So a handler is keyed by symptom, not by root cause.
- A handler is a workflow (decision-tree control flow) of actions. Root node = alert type (p. 6).
- Actions are reusable across handlers (e.g., a disk check or a database query) (p. 6).
- Handlers are versioned in a database; built manually first, then edited by OCEs as the system changes. A new metric means a new action added to the relevant handler (p. 6).
- Three action kinds (p. 6-7):
  - Scope switching: move the data scope, e.g., forest -> single machine for a "Busy Hub" problem, or wider.
  - Query: query a data source and return a key-value table, or run a team-internal script with fixed parameters. Can output an enum that picks the next node (branching).
  - Mitigation: suggested steps like "restart service" or "engage other teams". When the handler is unsure, it just hands intermediate diagnostic info to OCEs, no mitigation (p. 7).
- Figure 5 (p. 8): handler for "too many messages stuck in the delivery queue". Determine issue type -> Busy Hub (switch scope to single server, analyze busy server) / Others (get top error message, route to a team based on exception text) / Busy Delivery/Recipient (Known issue? True -> mitigation; Default -> run Get-ThreadStackGrouping.ps1, check delivery health, "Delivery is restarted recently?" True -> collect diagnose logs, False -> restart service).
- Get-ThreadStackGrouping.ps1 groups threads with the same stack trace to find deadlocks or blocking code paths (p. 7). This is a runtime-state probe, the closest thing in the paper to our lock/deadlock tools.
- 4.1.3: Figure 6 (p. 8) shows the output for hub port exhaustion: probe failures (WinSock 11001, "No such host is known"), exception stack, and the key metric "Total UDP socket count: 15276", 14923 of them held by Transport.exe. Logs and stack traces alone do not show the cause; the socket metric does (p. 7).
- For new incidents, handlers run "common checks" like provisioning status or thread stacks (p. 7).
- Important: the handler only collects data and may route or mitigate. It does not contain a decision rule that names the root cause. The diagnosis is left to the LLM step.

**4.2 Prediction stage (LLM).**
- Target task: pick the root-cause category that OCEs would assign (p. 7).
- 4.2.1: FastText trained on their own historical incidents as the embedding model, chosen for cost and because data is internal (p. 8).
- 4.2.2: Similarity = 1/(1 + Euclidean distance) × e^(-α|T(a)-T(b)|), where T is the incident date (p. 8). Recent incidents count more (Insight 2). Pick top K incidents "from different categories" as demos. α = 0.3, K = 5 chosen "through empirical evaluation" (p. 9).
- 4.2.3: Raw diagnostic info can exceed 2000 tokens and is hard to read (p. 9). GPT summarises it to about 120 words, max 140 (prompt in Figure 7, p. 9). Figure 8: summary of the Figure 6 example is 113 tokens and keeps the UDP count and the top process (p. 9).
- 4.2.4: Prompt (Figure 9, p. 9): input = summary of the current incident; options = "A: Unseen incident" plus the K neighbour summaries with their category labels; ask for one answer and an explanation. Embedding/search uses the raw info; demos use the summaries (p. 9).
- So the LLM is a few-shot nearest-neighbour classifier with an explanation. It does not call tools or query data itself.

**4.3 Implementation.** 58,286 lines of code: 56,129 C#, 2,157 Python (p. 9). A web GUI to build handlers (Figure 10, p. 10): each node has GUID, name, description, scope switcher ID, scope type (Machine), node type, target action ID.

### 5. Evaluation
- Three questions: effectiveness/efficiency; component contribution; deployability and trustworthiness (p. 10).
- Hardware: one i7-9700 machine, 32 GB, Windows 11 (p. 10). The LLM runs through OpenAI's API, so the times are mostly API latency.
- 5.1: 653 incidents from Transport, labelled by experienced OCEs, 75/25 train/test (p. 10). Models: GPT-3.5-turbo and GPT-4 (8K). GPT-4 is the default (p. 10).
- 5.2 Baselines (p. 10-11): XGBoost; FastText classifier; fine-tuned GPT-3.5 (temperature 0, raw diagnosis info, no CoT; GPT-4 could not be fine-tuned then); GPT-4 Prompt (summary only, no demos); GPT-4 Embed. (RCACopilot with GPT embeddings instead of FastText).
- 5.3 Results: see Table 2 below. Baselines fail because categories are long-tailed (Figure 3) and need more training data (p. 11). Example of an unseen incident: the FullDisk incident (Table 1 No. 8) was labelled by the model as a new category "I/O Bottleneck"; OCEs later said "DiskFull". Authors call this close (p. 11). Explanation text in Figure 11 (p. 11).
- 5.4 Ablation: Table 3 (data source), summarisation, and K/α sweep (Figure 12) (p. 11-12).
- 5.5 Deployment: collection module used by over 30 teams for over four years; Table 4 lists the top 10 teams by handler count (p. 12). Root-cause prediction rolled out in Transport (p. 12). Feedback via incident emails: "most OCEs expressed satisfaction" (p. 12). No numbers given.
- 5.6 Trustworthiness: three rounds per experiment; micro-F1 always above 0.70, macro-F1 above 0.50 (p. 12). No mean or standard deviation reported.

### 6. Discussion
- Only OpenAI GPT models tried (p. 12).
- Only one service (Transport) evaluated; label quality depends on human OCEs; evaluating other services is future work (p. 13).
- Handler activation is "100%" accurate when a handler exists for the alert type, but the system cannot help when monitors miss the incident or no handler exists (p. 13). Note: this 100% is true by construction (lookup by alert type), it is not a measured result.
- Threats: LLM instability across rounds; implementation correctness, checked by two authors (p. 13).

### 7. Related Work
- RCA work usually uses one data source: metrics (patterns, dependency graphs), logs, or traces (p. 13). They claim to integrate metrics, logs and traces with LLMs.
- LLMs for SE tasks; Ahmed et al. [1] fine-tune GPT for root cause and mitigation. RCACopilot instead summarises and uses CoT (p. 13).

### 8. Conclusion
Restates: handlers built by OCEs collect multi-source data; the LLM predicts and explains the root-cause category (p. 13).

### References (p. 13-15)
Useful leads: AutoTSG [42] (FSE'22, workflows from TSGs), TSG recommendation [20] (FSE'20), Ahmed et al. [1] (ICSE'23), Auto-CoT [60] (ICLR'23), DeCaf [4]. Note [53] and [54] are the same paper (TraceArk) listed twice.

## Tables and figures explained

All figures and tables below were viewed as page images.

- **Figure 2 (p. 4):** density of the gap between recurring incidents. Sharp peak near 0 days, almost nothing after 20 days. Meaning: if a category happened recently it will probably happen again soon. This is why they add the time-decay term. It also means a random train/test split leaks: a test incident usually has a near-twin in training from a few days earlier.
- **Table 1 (p. 5):** 10 example categories. Occurrence counts range from 2 (MaliciousAttack, FullDisk) to 27 (HubPortExhaustion). Several are performance/resource problems in our sense: HubPortExhaustion (UDP port exhaustion), DeliveryHang (queue limit), FullDisk, CertForBogusTenants (connection limit). Others are config, code, security. Severity 1-3, scope Forest or Machine.
- **Figure 3 (p. 5):** histogram of how many times each category occurs. About 163 categories occur once, about 67 twice, about 25 three times, then a few more; about 8 categories occur 10 or more times. Meaning: most categories are singletons. Macro-F1 is pulled down by these, which explains the gap 0.766 vs 0.533. Note: the text says 163 incidents (24.96%) are new categories (p. 6); I read the first bar as about 163 categories occurring once, which fits.
- **Figure 4 (p. 7):** architecture. Incident (ID, title, owning tenant/team, severity) -> parsing -> handler matching (handlers loaded from DB) -> info collection (stored in DB) -> LLM summary -> embedding + K-nearest search in an embedding vector DB -> LLM picks category and explains -> OCEs.
- **Figure 5 (p. 8):** the handler decision tree (described in 4.1 above). It shows branch labels "Busy Hub", "Others", "Busy Delivery/Recipient", "True/False/Default", and string matches on exception text to route to teams. It is a fixed expert-built flowchart, executed by the system, not by the LLM.
- **Figure 6 / Figure 8 (p. 8-9):** raw diagnostic info and its 113-token summary. The summary keeps the decisive number (15276 UDP sockets, mostly Transport.exe) but ends with "requires further investigation". So the summary does not state the root cause; the category comes from neighbour matching.
- **Figure 10 (p. 10):** GUI node editor. Shows the handler node schema (GUID, name, description, scope switcher, scope type, node type, target action).
- **Table 2 (p. 11):** micro / macro F1, train time, inference time (seconds).
  - FastText 0.076 / 0.004; XGBoost 0.022 / 0.009; fine-tuned GPT-3.5 0.103 / 0.144 (train 3192 s); GPT-4 zero-shot 0.026 / 0.004; GPT-4 Embed. 0.257 / 0.122 (train 1925 s); RCACopilot GPT-3.5 0.761 / 0.505; RCACopilot GPT-4 0.766 / 0.533. Inference about 4.2 s for RCACopilot.
  - Meaning: the gain comes from the nearest-neighbour few-shot design, not from the model. GPT-3.5 and GPT-4 inside RCACopilot differ by only 0.005 micro-F1. GPT-4 with no demos is near zero, because it cannot know the team's private category names; it has to invent labels, which never match exactly. So "zero-shot GPT-4" is not a fair test of reasoning; it is a test of guessing label strings.
  - The baselines are suspiciously weak. A FastText classifier at 0.076 micro-F1 on a dataset where many incidents recur within days is very low. With many singleton categories some failure is expected, but no detail is given on how classes unseen in training are handled for the baselines.
  - Swapping FastText for GPT embeddings drops micro-F1 from 0.766 to 0.257. The paper gives no explanation for such a large drop. This is odd and unexplored.
  - RCACopilot "training" time 10.562 s is just FastText embedding training.
- **Figure 12 (p. 11):** micro and macro F1 vs α (0 to 0.9) for K = 3, 5, 9, 12, 15. At α = 0 (no time term) micro-F1 is about 0.60-0.67 and macro-F1 about 0.30-0.36. At α ≈ 0.1-0.3 it jumps to about 0.72-0.766 micro and about 0.48-0.533 macro. K = 5, α = 0.3 is the peak. Meaning: the time-decay term adds roughly 0.1 micro-F1 and 0.15-0.2 macro-F1. A large part of the accuracy comes from "a similar incident happened recently". This is recurrence exploitation, not diagnosis. Also, the sweep appears to be done on the test set (no validation set is mentioned), so the 0.766 headline is the best of about 30 settings on test data.
- **Table 3 (p. 12):** input ablation (micro / macro). DiagnosticInfo raw 0.689 / 0.510; summarised 0.766 / 0.533; AlertInfo only 0.379 / 0.245; Alert + Diag 0.525 / 0.511; Alert + ActionOutput 0.431 / 0.247; Diag + ActionOutput 0.501 / 0.449; all three 0.440 / 0.349. Meaning: the handler-collected diagnostic info is worth about +0.31 micro-F1 over the alert alone (0.689 vs 0.379). That is the strongest evidence in the paper that expert-designed data collection matters. Adding more inputs hurts, which they read as "too much information hurts the LLM" (p. 12). Another reading: the alert and action-output text change the embedding and so change which neighbours are picked. The paper does not separate the two effects. Summarisation adds +0.077 micro and +0.023 macro (p. 12).
- **Table 4 (p. 12):** top 10 teams. Avg execution time per incident 22 to 841 s; enabled handlers 18 to 213 per team. Team 1 has 213 handlers and 841 s. Meaning: handlers are many and team-specific; authoring cost is real. The text says times range "from 15 seconds to 841 seconds" (p. 12), but the table minimum is 22 s; the 15 s may come from a team outside the top 10. Small inconsistency.

## Key findings to cite (with page numbers)

- RCACopilot with GPT-4 reaches micro-F1 0.766 and macro-F1 0.533 on 164-ish test incidents (25% of 653) (p. 10-11). [test size is my arithmetic, not printed]
- GPT-4 with no past examples scores micro-F1 0.026 (p. 11).
- Handler-collected diagnostic info: micro-F1 0.689 vs 0.379 for alert info alone (Table 3, p. 12).
- Summarising diagnostic info adds 0.077 micro-F1 and 0.023 macro-F1 (p. 12).
- 93.80% of recurring incidents recur within 20 days (p. 5).
- 24.96% (163 of 653) of incidents belong to a new root-cause category (p. 6).
- Diagnostic collection deployed in over 30 teams for over four years (p. 12); top team has 213 enabled handlers (Table 4, p. 12).
- Average handler execution 22-841 s per incident in the top 10 teams (Table 4, p. 12).
- Three repeated rounds: micro-F1 always > 0.70, macro-F1 > 0.50 (p. 12).

## Quotable sentences

> "empowering OCEs to construct 'incident handlers' - automated workflows tailored to each alert type, made up of reusable actions reflecting OCEs' expertise." (p. 2)

> "Incidents sharing the same alert type exhibit similar symptoms, though they may stem from different root causes." (p. 6)

> "TSGs, as static documents, often struggle to stay up-to-date with the evolving system changes and new insights about incident root causes." (p. 4)

> "It's important to note that handlers do not always provide exact mitigation strategies for every incident, due to handlers' predefined nature, which may not cover all possible situations." (p. 7)

> "This demonstrates that an excess of information can negatively impact the LLM's prediction performance." (p. 12)

> "RCACopilot's capabilities are constrained in scenarios where the monitors fail to detect an incident, or when there is an absence of a corresponding handler for a particular incident." (p. 13)

## Methodology weaknesses and things glossed over

- **Split type not stated.** "75% train / 25% test" (p. 10). Random or by time is not said. With 93.80% of recurrences within 20 days (p. 5) and a time-decay similarity, a random split lets test incidents use near-identical neighbours from days before or even after them. This can inflate scores a lot.
- **Hyperparameters tuned on test.** K and α "determined ... through empirical evaluation" (p. 9) and Figure 12 is shown on the same test metric. No validation split. The headline 0.766 is the maximum over the sweep.
- **Unseen categories scoring is unclear.** 24.96% of incidents are new categories (p. 6). The model can answer "Unseen incident" or invent a label like "I/O Bottleneck" (p. 11). How these count in F1 is never explained. Is "Unseen incident" counted as correct for a first-time category? Is "I/O Bottleneck" vs "DiskFull" correct or wrong?
- **Number of categories not reported.** Needed to judge macro-F1 and chance level.
- **Weak, unexplained baselines.** FastText 0.076 and GPT-embedding variant 0.257 are not explained. A simple kNN on FastText with the time term (no LLM) is missing; it would show how much the LLM itself adds.
- **Handlers themselves are not evaluated.** No measure of handler correctness, coverage, authoring time, or maintenance cost. The "100%" activation (p. 13) is a lookup, not a result. Deployment evidence is counts and "most OCEs expressed satisfaction" (p. 12), with no survey numbers.
- **No time-to-resolve or OCE-effort study.** The paper claims time saving (p. 12) but gives no measurement.
- **Repeats reported weakly.** Three rounds, only thresholds ("above 0.70"), no mean or spread (p. 12).
- **Single service, single company, private data.** Not reproducible; no release of data, handlers or code.
- **Explanations not evaluated.** Only one example explanation (Figure 11). No check of faithfulness or correctness.
- **Label task is shallow.** The output is a category name from past labels. Diagnosis of the mechanism is not asked or scored.
- **Qualitative study method thin.** Section 3 has no protocol or inter-rater agreement (p. 4).
- **Minor errors:** "Tustworthiness" heading (p. 12); runtime range 15-841 s vs table 22-841 s (p. 12); duplicate references [53]/[54].

## Open questions the paper leaves

- How much of the accuracy is just recurrence (recent similar incident) vs real diagnosis? Our work can speak to this: our runs are independent fault injections, so there is no "seen it last week" shortcut, and our held-out test set is fixed.
- Would accuracy hold with a time-ordered split? Not answerable by us for their data; but we can show our protocol avoids this.
- Does giving the LLM the expert procedure itself (not just its output) help? RCACopilot never shows the handler logic to the LLM. Our agent-with-correct / wrong / no-blueprint ablation answers this directly.
- What happens when the wrong handler is chosen? RCACopilot cannot fail here because matching is by alert type. Our wrong-blueprint condition and selector evaluation measure this.
- Can kernel-level evidence replace team-internal scripts? Their actions include socket counts and thread-stack grouping, close to what kernel traces show. Our work tests this on LTTng traces.
- How costly are handlers to write and keep current? Not measured. We could report blueprint authoring effort and size.

## How we can use it

- **Related-work sentence (draft):** "RCACopilot (Chen et al., 2024) lets on-call engineers encode expertise as per-alert-type incident handlers that collect diagnostic data, then has an LLM classify the root-cause category by analogy to similar past incidents. In contrast, our blueprints are written per root cause, include an explicit decision rule implemented as a trace-analysis tool, and are read and executed by the agent itself; diagnosis does not depend on a history of labelled incidents."
- **Method to borrow:**
  - Their three action types (scope switch, query, mitigation) are a clean vocabulary. Our blueprint "procedure" could be described in similar terms (narrow scope to a process/thread/CPU, run a tool, emit verdict).
  - Table 3 style input ablation (alert only vs collected evidence vs both) maps onto our no-blueprint vs blueprint-tools comparison.
  - Their summarisation step (raw > 2000 tokens to about 120 words) is a cheap baseline idea for long tool outputs.
- **Compare with our results:**
  - Their micro-F1 0.766 is on a closed, recurring label set with neighbour examples. Our accuracy numbers are on injected faults with no neighbour retrieval. We should not compare numbers directly; we should compare setups.
  - Their GPT-4 zero-shot 0.026 vs our no-blueprint agent: both show that a bare LLM without expert guidance fails. In their case partly because it cannot guess label names; we should make sure our no-blueprint condition is scored on root-cause meaning, not label strings, so a reviewer cannot say the same about us.
- **Weakness or reviewer comment of ours it helps fix:** (no PLAN.md ids checked; to map later)
  - "Blueprints are just runbooks/TSGs/handlers": answer with a clear difference table: keyed by root cause not alert; contains a decision rule as a tool with a verdict line; LLM reads and follows it; kernel-trace evidence; tested with a wrong blueprint.
  - "Leakage": cite their split issue to show why our frozen dev/test and held-out test are needed.
  - "Expert authoring cost": they report up to 213 handlers per team (Table 4, p. 12) and call creation a "manual effort" (p. 12). We should report blueprint count, size and writing time so a reviewer sees the cost.
  - Threat they raise that applies to us: only one LLM family tested (p. 12). We should test more than one model.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on the expert-knowledge side: incident handlers are expert-written, per-problem-type diagnosis workflows, the same idea as our blueprints, in an industry deployment (p. 6-8).
- Key differences from our blueprints:
  - Key: handler = per alert type (symptom), may cover many root causes (p. 6). Blueprint = per root cause.
  - Who runs it: handler is a fixed decision tree run by the system; LLM only sees its output. Blueprint is read and followed by the LLM agent, which calls the tools.
  - Decision rule: handler has none for the root cause; it collects and routes. Blueprint has an explicit decision rule implemented as a tool with a verdict line.
  - Diagnosis: RCACopilot's diagnosis is nearest-neighbour label matching over past incidents. Ours does not need past incidents.
  - Selection: handler chosen by exact alert-type lookup. Ours uses a selector when the problem is unknown.
- Data side: they use logs, exception stacks, probe results and host metrics (socket counts), plus team scripts such as thread-stack grouping for deadlocks (p. 7-8). No kernel traces. Several Table 1 categories (UDP port exhaustion, queue hang, full disk, connection limits) are resource/performance problems that kernel traces can show directly (socket syscalls, block I/O, scheduler waits).
- Evaluation side: real incidents but single random-or-unspecified split, test-set tuning, three repeats without spread, no cost per incident except about 4.2 s inference (p. 11). Our evaluation can be stronger on all of these.

## To verify

- Proceedings page range and exact booktitle string (not printed in the PDF).
- Whether the train/test split was random or chronological (check the published version or artifacts).
- Number of distinct root-cause categories in the 653 incidents.
- How "Unseen incident" and invented labels were scored.
- Test-set size: 25% of 653 ≈ 163; my arithmetic, not stated.
- My reading of Figure 3 bar heights (about 163, 67, 25, 12, 8, 7, then about 8 at ≥10) is approximate.

## Terms

- OCE (on-call engineer): the engineer on duty who must diagnose and fix an incident.
- Incident handler: in RCACopilot, an expert-built workflow per alert type that runs actions to collect diagnostic data and may suggest mitigation.
- TSG (troubleshooting guide): a written document of manual steps for handling a known type of incident.
- Alert type: a label for alerts coming from the same monitor; same symptom, possibly different root causes.
- Scope switching action: a handler step that changes the data collection level, for example from a whole cluster ("forest") to one machine.
- Forest: a large group of servers in Microsoft's email service, used as an incident scope.
- Few-shot chain-of-thought (CoT) prompting: giving the LLM a few worked examples and asking it to explain its reasoning before answering.
- FastText: a fast, lightweight model that turns text into numeric vectors (embeddings) or classifies text.
- Embedding: a vector of numbers that represents a text so that similar texts are close to each other.
- Nearest neighbour search: finding the stored items whose embeddings are closest to a new item.
- Micro-F1: F1 score computed over all test items together; for single-label tasks it equals accuracy.
- Macro-F1: F1 computed per class and then averaged, so rare classes count as much as common ones.
- Long-tail distribution: most categories occur only a few times while a few occur very often.
- Data leakage: when test information (or near-copies of test items) is available during training or tuning, making scores look better than they are.
