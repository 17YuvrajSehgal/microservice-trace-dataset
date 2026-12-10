# RCACopilot, early preprint (v2): "Empowering Practical Root Cause Analysis by LLMs for Cloud Incidents"

## Citation

- **APA:** Chen, Y., Xie, H., Ma, M., Kang, Y., Gao, X., Shi, L., Cao, Y., Gao, X., Fan, H., Wen, M., Zeng, J., Ghosh, S., Zhang, X., Zhang, C., Lin, Q., Rajmohan, S., & Zhang, D. (2023). *Empowering practical root cause analysis by large language models for cloud incidents* (arXiv:2305.15778v2). arXiv.
- **In-text:** (Chen et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_Empowering Practical Root Cause Analysis by Large Language Models for Cloud Incidents.pdf`
- **Version:** Preprint. arXiv:2305.15778v2 [cs.SE], 29 May 2023 (p. 1 margin). 15 pages. The page header says "EuroSys'24, April 2024, Athens, Greece" (p. 2 onward), but there is no DOI and no ACM block. This looks like the submitted version. The same arXiv id later became v4 (13 Nov 2023), published as "Automatic Root Cause Analysis via Large Language Models for Cloud Incidents", EuroSys '24, DOI 10.1145/3627703.3629553 (our notes: `research-docs/notes/rcacopilot-2024.md`). **Cite the EuroSys '24 version (chen2024rcacopilot), not this one.** Use this file only to see what changed.
- **Cite key:** chen2023empowering

```bibtex
@misc{chen2023empowering,
  author        = {Chen, Yinfang and Xie, Huaibing and Ma, Minghua and Kang, Yu and Gao, Xin and Shi, Liu and Cao, Yunjie and Gao, Xuedong and Fan, Hao and Wen, Ming and Zeng, Jun and Ghosh, Supriyo and Zhang, Xuchao and Zhang, Chaoyun and Lin, Qingwei and Rajmohan, Saravan and Zhang, Dongmei},
  title         = {Empowering Practical Root Cause Analysis by Large Language Models for Cloud Incidents},
  year          = {2023},
  eprint        = {2305.15778},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note          = {Version 2, 29 May 2023. Published version: EuroSys '24, doi 10.1145/3627703.3629553, under a different title}
}
```

## How this version differs from the EuroSys '24 version (rcacopilot-2024.md)

Short answer: **same system, same data, same numbers.** The changes are title, authors, layout and a few wording/method details. Nothing in the results tables changed.

| Item | This v2 (May 2023) | v4 / EuroSys '24 (per rcacopilot-2024.md) |
| --- | --- | --- |
| Title | "Empowering Practical Root Cause Analysis by Large Language Models for Cloud Incidents" (p. 1) | "Automatic Root Cause Analysis via Large Language Models for Cloud Incidents" |
| Venue | arXiv v2; EuroSys'24 header but no DOI (p. 1-2) | EuroSys '24, ACM, DOI 10.1145/3627703.3629553 |
| Authors | 17; ends with Dongmei Zhang (p. 1) | 18; adds Tianyin Xu (UIUC) as last author |
| Data, split | 653 Transport incidents, 75/25 (p. 10) | same |
| Table 2 results | 0.766 / 0.533 (GPT-4), 0.761 / 0.505 (GPT-3.5), all baselines (p. 10) | identical |
| Table 3 ablation | 0.689 / 0.510 raw ... 0.440 / 0.349 all three (p. 11) | identical |
| Insights | 93.80% recur within 20 days; 24.96% (163/653) new categories (p. 4, 6) | identical |
| Section 4.2 order | 4.2.1 embedding, 4.2.2 summary, 4.2.3 neighbour search, 4.2.4 prompt (p. 8-9) | 4.2.1 embedding, 4.2.2 similarity, 4.2.3 summary, 4.2.4 prompt |
| Neighbour selection | "we select the top K incidents as demonstrations" (p. 9). No rule that they come from different categories | notes say "top K incidents from different categories" (v4 p. 9). Method change; to verify against v4 text |
| Prediction deployment claim | root-cause prediction "prototyped and tested by some incident teams at Microsoft before its final rolling in production" (p. 2) | "deployed by one incident team for a period spanning several months" (v4 p. 2) |
| Figure numbering | Fig. 10 = explanation, Fig. 11 = K/alpha sweep, Fig. 12 = GUI (appendix, p. 15) | Fig. 10 = GUI in body, Fig. 11 = explanation, Fig. 12 = sweep |
| Table 4 (teams) | in Appendix A (p. 15) | in Section 5.5 body (p. 12) |
| Leftovers | "CompanyX" in the appendix (p. 15); "serviceA, serviceB, and serviceC" (p. 10) | anonymised names cleaned (to verify) |
| References | 50 refs; TraceArk listed once [43] | TraceArk listed twice [53]/[54] |
| Typos kept in both | "Tustworthiness" (p. 12); runtime "15 to 841 seconds" vs table minimum 22 s (p. 12, p. 15) | same |

## Why it matters for our paper (2–4 lines)

It is an earlier copy of RCACopilot, the closest industry prior work to our blueprints (expert-built per-alert handlers + LLM). We should not cite it separately. Its only use for us: it confirms the EuroSys numbers were already fixed in May 2023, so no new experiments were added for the camera-ready, and the neighbour-selection rule seems to have changed between versions without re-running the results.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + deployed industry system (Microsoft) |
| Data source | 653 incidents from one year of the Microsoft "Transport" email service, labelled by OCEs (p. 10). Diagnostic info = probe logs, exception stack traces, socket metrics, thread-stack groupings collected by handlers (p. 7-8) |
| Scope (country, system, domain) | Cloud incident management; one email service, about 150 billion messages per day (p. 3, p. 10) |
| Period | One year; dates not given (p. 4, p. 10). Example incident dated 11/21/2022 (p. 8) |
| Sample size (N, unit) | 653 incidents; 75% train / 25% test (p. 10). Number of categories not stated |
| Main method | Alert type -> OCE-built handler (decision tree of scope-switch, query, mitigation actions) collects data; GPT summarises to 120-140 words; FastText embedding + time-decayed similarity picks top K=5 past incidents; GPT-4 chooses a neighbour's category or "Unseen incident" and explains (p. 6-9) |
| Evaluation (metric, baseline) | Micro-F1, Macro-F1; FastText, XGBoost, fine-tuned GPT-3.5, GPT-4 Prompt, GPT-4 Embed. (p. 10) |
| Main finding (one line, with number) | Micro-F1 0.766, Macro-F1 0.533 (GPT-4), best baseline 0.257 / 0.144 (Table 2, p. 10) |

## Section-by-section notes

### Abstract
- Matches incidents to handlers by alert type, collects runtime diagnostic info, predicts root-cause category, explains it (p. 1).
- "RCA accuracy up to 0.766" (p. 1). This is micro-F1 (Table 2, p. 10). For single-label tasks micro-F1 equals accuracy.
- Collection component "in use at Microsoft for over four years" (p. 1).

### 1. Introduction
- Incident life cycle: detection, triage, diagnosis, mitigation (p. 1).
- "Information spectrum": RCA is hard with too little data and with too much (p. 1).
- TSGs are too many to search, go out of date, miss details of a specific incident (p. 1-2).
- Against fine-tuning (Ahmed et al. [1]): title and summary miss signals; fine-tuning needs many samples ("we only have access to a few hundred high-quality manually labeled category information", p. 2); hard to update; more hallucination over time (p. 2).
- Handlers: "automated workflows tailored to each alert type defined by monitors, made up of reusable actions defined by their expertise" (p. 2).
- Deployment wording differs from v4: prediction is "prototyped and tested by some incident teams ... before its final rolling in production" (p. 2). So in May 2023 prediction was not yet in production.
- Three contributions: tool for OCE-built workflows; LLM prediction with explanation; adoption at Microsoft (p. 2).

### 2. Background and Motivation
- 2.1: RCA = data collection, data analysis, hypothesis verification (p. 3).
- 2.2: multi-source data (traces, logs, metrics) helps but is large, noisy and can conflict (p. 3).
- Figure 1 (p. 3): TSG for poisoned messages: dashboard, exception table, poison message logs.
- 2.2.3 TSG limits: manual data integration; outdated ("Exception Table" not added at release); missing detail and common checks such as disk space (p. 3-4).
- 2.3: LLMs can automate the interpretation step (p. 4).
- 2.4: unlike AutoTSG [36], which builds workflows from TSGs with AI, here experienced OCEs build the pipeline (p. 4).

### 3. Insights from Incidents
- One-year study, incidents "carefully reviewed and categorized" by OCEs; "our insights were indeed intuitively derived" (p. 4). No protocol, no agreement measure.
- Insight 1: one data source is not enough. Hub port exhaustion: alert says front-door connection failure, not DNS or UDP ports (p. 4).
- Insight 2: 93.80% of recurring incidents recur within 20 days (Figure 2, p. 4). InvalidJournaling 11 times in 15 days; DispatcherTaskCancelled 22 times in a week; DeliveryHang 6 times in a month (p. 5).
- Insight 3: 24.96% (163 of 653) incidents are a new root-cause category (p. 6).

### 4. RCACopilot
- Two stages: collection, prediction (Figure 4, p. 7).
- 4.1: one handler per alert type. Same alert type = similar symptoms, "though they may stem from different root causes" (p. 6). Handler = decision-tree workflow; root node = alert type; actions reusable; handlers versioned; OCEs edit them as the system changes (p. 6).
- 4.1.2 Actions (p. 6-7):
  - Scope switching: forest <-> machine, e.g. "Busy Hub" narrows to one server.
  - Query: query a source into a key-value table, or run a team script with fixed parameters. Can return an enum that picks the next node. Example: "Known issue?" DB lookup; else Get-ThreadStackGrouping.ps1, which groups thread stacks to find "potential deadlocks/blocking code paths" (p. 7).
  - Mitigation: "restart service", "engage other teams". If unsure, only hand data to OCEs (p. 7).
- 4.1.3: Figure 6 output: probe failures, WinSock 11001, exception stack, "Total UDP socket count: 15276", 14923 held by Transport.exe (p. 8). Logs and stacks alone do not show the cause; the socket metric does (p. 7). For new incidents: "common checks" such as provisioning status or thread stacks (p. 7).
- 4.2: target task = categorise root cause (p. 7).
  - 4.2.1: FastText trained on historical incidents, chosen for cost and internal data (p. 8).
  - 4.2.2: raw diagnostic info can exceed 2000 tokens; GPT summarises to about 120 words, max 140 (Figure 7, p. 9). Figure 8 summary is 113 tokens, counted with tiktoken (p. 9).
  - 4.2.3: Similarity(a,b) = 1/(1 + ||a-b||2) × e^(-α|T(a)-T(b)|), T = incident date (p. 9, seen as image). "we select the top K incidents as demonstrations" (p. 9). The text claims this gives "a diverse and representative set" (p. 9), but nothing in the formula enforces diversity. α = 0.3, K = 5 from "empirical evaluation" (p. 9).
  - 4.2.4: prompt (Figure 9, p. 9): "select the incident information that is most likely to have the same root cause and give your explanation ... If not, please select the first item 'Unseen incident'". Options = A: Unseen incident, then neighbour summaries with category labels. Framed as Auto-CoT (p. 9).
- 4.3: 58,286 lines (56,129 C#, 2,157 Python); handler GUI in Appendix A (p. 9).

### 5. Evaluation
- RQs: effectiveness/efficiency; component contribution; deployability and trust (p. 9-10).
- Hardware: i7-9700, 32 GB, Windows 11 Enterprise (p. 10). LLM via OpenAI, so times are mostly API latency.
- 5.1: 653 incidents, OCE labels, 75/25 split; GPT-3.5-turbo and GPT-4 (8K) (p. 10).
- 5.2 Baselines: XGBoost, FastText, fine-tuned GPT-3.5 (temperature 0), GPT-4 Prompt (summaries, no demos), GPT-4 Embed. (GPT embeddings instead of FastText) (p. 10).
- 5.3: results in Table 2 (p. 10). Baselines fail due to long tail; GPT-4 alone "lacks domain-specific knowledge" (p. 11). FullDisk incident predicted as new category "I/O Bottleneck", OCEs later said "DiskFull"; authors call it close (p. 11, Figure 10).
- 5.4: ablation on inputs (Table 3), summarisation (+0.077 micro, +0.023 macro), K and α (Figure 11) (p. 11-12).
- 5.5: collection module in "over 30 teams" for "over four years"; run time per incident "15 seconds to 841 seconds"; "most OCEs expressed satisfaction" via email feedback (p. 12). No numbers on feedback.
- 5.6 "Tustworthiness" [sic]: three rounds; micro-F1 "consistently above 0.70", macro-F1 "above 0.50" (p. 12). No mean, no spread.

### 6. Discussion
- Only OpenAI GPT models (p. 12).
- One service; label quality depends on OCEs; other services are future work (p. 12).
- Monitors that miss an incident means no handler match (p. 12).
- Threats: LLM instability; implementation checked by two authors; baselines on "matured frameworks" (p. 12).
- Note: this version does not have the "100% handler activation" claim that the v4 notes mention (v4 p. 13). I did not find it in v2.

### 7. Related Work
- RCA usually uses one source: metrics, logs or traces (p. 12). They claim to integrate all three with LLMs. In fact the shown data is logs, stacks, probe results and socket metrics; no distributed traces appear in any example.
- LLMs for SE; Ahmed et al. [1] fine-tune GPT for root cause and mitigation (p. 12-13).

### 8. Conclusion
- Restates handlers + LLM prediction; calls it "a pioneering tool" (p. 13).

### References (p. 13-14)
- 50 references. Leads: AutoTSG [36], TSG recommendation [17], Ahmed et al. [1], Auto-CoT [50], DeCaf [4], TraceArk [43].

### Appendix A (p. 15)
- Figure 12: GUI node editor. Node "Get-ThreadStackGrouping.ps1", scope switcher "Switcher.ForestToQmbaHotDelivery", scope type Machine, node type Default, target "Action.GetThreadStackGrouping".
- Table 4: top 10 of "30 teams within CompanyX" (p. 15).

## Tables and figures explained

All figures and tables below were viewed as page images (pages 4, 5, 7, 8, 9, 10, 11, 15).

- **Figure 2 (p. 4):** density of recurrence gap. Peak about 0.07 at 0 days, near zero after about 20 days. Meaning: categories cluster in time. With a split that is not by time, a test incident often has a same-category twin a few days away in training.
- **Table 1 (p. 5):** 10 example categories. Occurrences 2 (MaliciousAttack, FullDisk) to 27 (HubPortExhaustion). Performance/resource ones: HubPortExhaustion (UDP ports), DeliveryHang (queue limit), CertForBogusTenants (connection limit), FullDisk, DispatcherTaskCancelled (network made auth unreachable).
- **Figure 3 (p. 5):** count of categories by how often they occur. My reading of bar heights: about 160 at 1, 67 at 2, 25 at 3, 12 at 4, 8 at 5, 7 at 6, near 0 for 7-9, about 8 at ≥10. Adding these gives roughly 290 categories for 653 incidents (my estimate, not printed). Meaning: more than half the categories appear once. A singleton category can never be matched by a neighbour, so it can only be right through "Unseen incident" or an invented label. This caps macro-F1 and explains 0.766 vs 0.533.
- **Figure 4 (p. 7):** architecture: incident (ID, title, owning tenant, owning team, severity) -> parsing -> handler matching (from DB) -> info collection -> LLM summary -> embedding + K nearest from vector DB -> LLM category + explanation -> OCEs.
- **Figure 5 (p. 8):** handler for "too many messages stuck in the delivery queue". Determine issue type: Busy Hub -> switch scope to single server -> analyze busy server; Others -> get top error msg -> regex on exception text -> report to a team or engage other teams; Busy Delivery/Recipient -> Known issue? True -> mitigation; Default -> Get-ThreadStackGrouping.ps1 -> check delivery health -> restarted recently? True -> collect logs; False -> restart service. A fixed flowchart run by the system, not by the LLM. It routes and collects; it does not name a root cause.
- **Figure 6 / Figure 8 (p. 8-9):** raw info and its 113-token summary. The summary keeps 15276 UDP sockets and Transport.exe but ends "requires further investigation". So the LLM summary does not diagnose; the label comes from neighbours.
- **Table 2 (p. 10):** micro / macro F1, train s, infer s.
  - FastText 0.076 / 0.004 (10.592 / 0.524); XGBoost 0.022 / 0.009 (11.581 / 1.211); Fine-tune GPT 0.103 / 0.144 (3192 / 4.262); GPT-4 Prompt 0.026 / 0.004 (- / 3.251); GPT-4 Embed. 0.257 / 0.122 (1925 / 3.522); RCACopilot GPT-3.5 0.761 / 0.505 (10.562 / 4.221); RCACopilot GPT-4 0.766 / 0.533 (10.562 / 4.205).
  - Meaning: the gain comes from neighbour retrieval, not model strength. GPT-3.5 vs GPT-4 inside RCACopilot: +0.005 micro only. GPT-4 with no demos (0.026) cannot know private label names, so it is a label-guessing test, not a reasoning test.
  - Swapping FastText for GPT embeddings drops micro-F1 from 0.766 to 0.257 with no explanation. Odd.
  - "Train" for RCACopilot (10.562 s) is only FastText training.
- **Figure 11 (p. 11):** micro and macro F1 vs α at points 0, 0.1, 0.3, 0.7, 0.9 for K = 3, 5, 9, 12, 15. At α = 0 micro is about 0.60-0.67 and macro about 0.30-0.36. At α = 0.3, K = 5 peaks at 0.766 / 0.533. Meaning: the time term adds about 0.1 micro and about 0.15-0.2 macro. With α = 0.3 per day (assuming T is in days, not stated), a 10-day-old incident is down-weighted by e^-3 ≈ 0.05, a 20-day-old one by e^-6 ≈ 0.0025 (my arithmetic). So in practice the neighbours are "same text, last week or so". Much of the score is recurrence. No validation set is mentioned, so the peak is picked on test data.
- **Table 3 (p. 11):** micro / macro. Diag raw 0.689 / 0.510; Diag summarised 0.766 / 0.533; Alert only 0.379 / 0.245; Alert+Diag 0.525 / 0.511; Alert+Action 0.431 / 0.247; Diag+Action 0.501 / 0.449; all three 0.440 / 0.349. Meaning: handler-collected data beats alert-only by +0.31 micro (0.689 vs 0.379). That is the paper's best evidence that expert-designed collection matters. Adding more inputs hurts; the authors say "an excess of information can negatively impact the LLM" (p. 11). Another reading: extra text changes the FastText embedding and so the neighbours. Not separated.
- **Figure 10 (p. 11):** one explanation for "I/O Bottleneck", based on System.IO.IOExceptions and crashes on backend machines. One example only, not scored.
- **Figure 12 (p. 15):** GUI node schema (see Appendix A).
- **Table 4 (p. 15):** top 10 teams. Avg exec time 22-841 s; enabled handlers 18-213. Team1 213 handlers, 841 s; Team2 204, 378 s. Meaning: handler authoring is a large, ongoing expert effort per team. The text's "15 seconds" (p. 12) is not in the table.

## Key findings to cite (with page numbers)

Cite these from the EuroSys '24 version; the numbers are the same.
- RCACopilot (GPT-4) micro-F1 0.766, macro-F1 0.533 (Table 2, p. 10).
- GPT-4 with no demonstrations: micro-F1 0.026 (Table 2, p. 10).
- Handler diagnostic info 0.689 vs alert-only 0.379 micro-F1 (Table 3, p. 11).
- Summarisation: +0.077 micro, +0.023 macro (p. 11).
- 93.80% of recurring incidents recur within 20 days (p. 4).
- 24.96% (163/653) incidents have a new category (p. 6).
- Up to 213 enabled handlers per team; 22-841 s per incident (Table 4, p. 15).
- Prediction was only "prototyped and tested" at the time of v2 (p. 2).

## Quotable sentences

> "Incidents sharing the same alert type exhibit similar symptoms, though they may stem from different root causes." (p. 6)

> "we only have access to a few hundred high-quality manually labeled category information" (p. 2)

> "While our insights were indeed intuitively derived, they were firmly grounded in empirical data and analysis." (p. 4)

> "After calculating similarities, we select the top K incidents as demonstrations for the LLM. This approach ensures a diverse and representative set of incidents for effective LLM reasoning." (p. 9)

> "This demonstrates that an excess of information can negatively impact the LLM's prediction performance." (p. 11)

## Methodology weaknesses and things glossed over

- **Split not described.** Random or by time is not said (p. 10). With 93.80% recurrence within 20 days (p. 4) and a time-decayed similarity, test incidents can borrow labels from near-twins, possibly even later ones. Inflates scores.
- **Tuned on test.** K and α picked by "empirical evaluation" (p. 9) and shown on the test metric (Figure 11, p. 11). 0.766 is the best of about 25 settings.
- **Scoring of unseen and invented labels not defined.** "Unseen incident" option (p. 9) and invented labels ("I/O Bottleneck" vs "DiskFull", p. 11) have no stated scoring rule, yet about 25% of incidents are new categories (p. 6).
- **Number of categories not given.** My Figure 3 reading suggests about 290 for 653 incidents.
- **Diversity claim unsupported.** "ensures a diverse and representative set" (p. 9) but plain top-K. The v4 change to "from different categories" suggests reviewers or authors noticed, yet Table 2 numbers did not change between versions. Either the v2 text was wrong or results were not re-run. To verify.
- **Weak baselines, no LLM-free kNN.** A FastText kNN with the same time term and no LLM would show what the LLM adds. Missing.
- **Handlers not evaluated.** No coverage, correctness, authoring time. Deployment evidence is counts and "most OCEs expressed satisfaction" (p. 12).
- **Repeats weak.** Three rounds, thresholds only (p. 12).
- **"Integrate metrics, logs, and traces"** (p. 12) is not shown; examples have no distributed traces.
- **Anonymisation leftovers** ("CompanyX", p. 15; "serviceA/B/C", p. 10) show a rushed draft.
- **Private data, no artifacts.** Not reproducible.

## Open questions the paper leaves

- How much accuracy is recurrence vs diagnosis? Our fault-injection runs have no "seen last week" shortcut, and our test set is held out. Yes, we can answer the analogue.
- Would a time-ordered split hold up? Not answerable on their data; our frozen dev/test protocol avoids the issue.
- Does giving the LLM the expert procedure itself help, not only its output? Our correct / wrong / no-blueprint conditions answer this.
- What if the wrong handler runs? Not possible in RCACopilot (alert-type lookup). Our wrong-blueprint and selector tests measure it.
- Did the neighbour-selection change between v2 and v4 affect results? Only the authors can answer.

## How we can use it

- **Related-work sentence (draft):** Do not cite this version. Use the EuroSys '24 sentence in rcacopilot-2024.md (Chen et al., 2024).
- **Method to borrow:** same as v4: action vocabulary (scope switch, query, mitigation); Table 3 style input ablation; summary step as a baseline for long tool output.
- **Compare with our results:** setups only, not numbers. Their 0.766 is closed-set label matching with recent neighbours; ours is diagnosis of injected faults without retrieval.
- **Weakness or reviewer comment of ours it helps fix:** (PLAN.md ids not checked; to map later)
  - The v2 -> v4 change in neighbour selection with identical numbers is a reminder: freeze method text and results together. Our frozen-version protocol covers this; say so.
  - Report repeats with mean and spread, not thresholds.
  - Define scoring for "unknown problem" answers before running the selector.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Same links as rcacopilot-2024.md. Handlers = expert-written per-alert diagnosis workflows, closest to our blueprints, but keyed by symptom, run by the system, with no root-cause decision rule; the LLM only labels by analogy (p. 6-9).
- Get-ThreadStackGrouping.ps1 (deadlock/blocking finder, p. 7) and the UDP socket count (p. 8) are host-level runtime evidence. Kernel traces give the same evidence directly (futex waits, socket syscalls, scheduler states). No kernel traces in the paper.
- No new link beyond the EuroSys version.

## To verify

- That v4 really says "top K incidents from different categories" (taken from rcacopilot-2024.md, not checked by me against the v4 PDF).
- That the "100% activation" claim exists only in v4 (I did not find it in v2).
- Whether v4 removed "CompanyX" and "serviceA/B/C".
- Unit of T in the similarity formula (days assumed in my arithmetic).
- Number of categories (my Figure 3 estimate about 290).
- Whether v1 (earlier than 29 May 2023) differs again; not read.

## Terms

- OCE (on-call engineer): the engineer on duty who diagnoses and fixes an incident.
- Incident handler: an expert-built workflow per alert type that runs actions to collect diagnostic data and may route or mitigate.
- TSG (troubleshooting guide): a written document of manual steps for a known incident type.
- Alert type: a label for alerts from the same monitor; same symptom, possibly different root causes.
- Scope switching action: a handler step that changes the collection level, for example from a forest to one machine.
- Forest: a large group of servers in Microsoft's email service, used as an incident scope.
- Thread stack grouping: collecting the call stacks of all threads in a process and grouping identical ones to spot deadlocks or blocked code paths.
- Few-shot chain-of-thought (CoT) prompting: giving the LLM a few worked examples and asking it to reason before answering.
- Auto-CoT: building the few-shot examples automatically instead of writing them by hand.
- FastText: a light model that turns text into vectors or classifies text.
- Time-decayed similarity: a similarity score multiplied by a factor that shrinks as two incidents get further apart in time.
- Micro-F1: F1 over all test items together; equals accuracy for single-label tasks.
- Macro-F1: F1 per class then averaged, so rare classes count as much as common ones.
- Long-tail distribution: most categories occur only a few times; a few occur often.
- arXiv version (vN): a numbered revision of a preprint; text and claims can change between versions.
