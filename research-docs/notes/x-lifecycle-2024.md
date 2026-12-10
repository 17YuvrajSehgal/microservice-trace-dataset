# X-lifecycle Learning for Cloud Incident Management using LLMs

## Citation

- **APA:** Goel, D., Husain, F., Singh, A., Ghosh, S., Parayil, A., Bansal, C., Zhang, X., & Rajmohan, S. (2024). X-lifecycle learning for cloud incident management using LLMs. *arXiv preprint arXiv:2404.03662*.
- **In-text:** (Goel et al., 2024)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/claude-recommendations/2024_X-lifecycle-Learning-for-Cloud-Incident-Management-using-LLMs.pdf`
- **Version:** Preprint. arXiv:2404.03662v1 [cs.NI], dated 15 Feb 2024 (p. 1). It uses the ACM template but prints no venue, no DOI, no page range. A published version (if one exists) may have different page numbers. All page numbers below are for this arXiv PDF (12 pages).
- **Cite key:** goel2024xlifecycle

```bibtex
@misc{goel2024xlifecycle,
  author  = {Goel, Drishti and Husain, Fiza and Singh, Aditya and Ghosh, Supriyo and Parayil, Anjaly and Bansal, Chetan and Zhang, Xuchao and Rajmohan, Saravan},
  title   = {X-lifecycle Learning for Cloud Incident Management using LLMs},
  year    = {2024},
  eprint  = {2404.03662},
  archivePrefix = {arXiv},
  primaryClass  = {cs.NI},
  note    = {Preprint, v1}
}
```

## Why it matters for our paper (2-4 lines)

This is a Microsoft industry study showing that giving an LLM extra context (service descriptions, upstream dependency lists, similar past incidents) improves root-cause text for dependency-failure incidents. It is a clean example of the "context = text metadata, input = incident ticket" family of LLM RCA. We use it in related work to contrast: they add descriptive context to a ticket; we give the agent a structured diagnosis procedure (blueprint) plus tools that read raw kernel traces. Its weak evaluation (BLEU/ROUGE against GPT-summarized ground truth, 30-incident author-scored human study) also shows what reviewers will not accept from us.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical industry study (prompt-ablation of context sources) |
| Data source | Microsoft internal: IcM incident tickets from the IC3 service (Teams back end), dependency tracking system (DTS), service directory, monitor metadata (p. 2, 4, 6) |
| Scope (country, system, domain) | Microsoft cloud; IC3 service for RCA; monitors from several services (not named) for classification |
| Period | Incidents 1 Jan 2023 to 10 Jan 2024 (p. 4); retrieval/fine-tune corpus covers 3 years (p. 5, 6) |
| Sample size (N, unit) | 353 incidents (about half dependency failures) for RCA; 30 incidents for human eval; 260 monitors labelled for resource class, 180 for SLO class (p. 2, 6, 7) |
| Main method | GPT-4 (temperature 0) prompt with top-5 FAISS-retrieved similar incidents + upstream dependency descriptions (InC DEP); GPT-4 prompts with 4 context combinations for monitor classification (p. 4-6) |
| Evaluation (metric, baseline) | RCA: BLEU-4, METEOR, ROUGE-L, BERTScore, NUBIA vs. ground-truth root-cause text; human 1-5 score; binary dependency-failure F1. Baselines: fine-tuned GPT-3 (Ahmed et al.), zero-shot, DEP only, in-context only (Zhang et al.). Monitors: per-class precision/recall/F1/accuracy, C1 (metadata only) vs. C2-C4 (p. 5-6) |
| Main finding (one line, with number) | InC DEP gets the best lexical scores (BLEU 9.43 vs 6.86 for in-context only) and the best human score (2.77/5 vs 2.67 for in-context only, 1.8 for fine-tuned GPT-3) (p. 7-8); service descriptions lift SLO accuracy from 0.75 to 0.79 (p. 8) |

## Section-by-section notes

### Abstract

- On-call engineers (OCEs) use data from many stages of the software development lifecycle (SDLC): code, config, monitors, service properties, dependencies, troubleshooting documents (p. 1).
- Claim: past LLM work is "silo-ed", using data from one stage only. Adding cross-stage ("X-lifecycle") context helps two tasks: root-cause recommendation for dependency-failure incidents, and classifying monitors into an ontology (p. 1).
- Data: 353 incidents and 260 monitors from Microsoft (p. 1). The abstract says it beats state of the art but gives no number.

### 1. Introduction

- Motivation: outage cost. Cites one hour of Amazon downtime at about US$100 million (p. 1). This is a press-article figure, not their data.
- Prior LLM RCA work (Ahmed et al. ICSE 2023 fine-tuning; Zhang et al. 2024 in-context; Chen et al. 2023 RCACopilot) uses only incident metadata, title and summary (p. 1).
- Two scenarios: (1) RCA for dependency failures, where the model needs upstream service info; (2) monitor categorization by resource class (what) and SLO class (which metric), following Srinivas et al. ICSE 2024 (p. 1).
- Three RQs (p. 1-2): RQ1 how lifecycle data influences decisions; RQ2 how upstream dependencies and service properties help RCA; RQ3 how architecture and functionality affect monitor SLO/resource categorization.
- Setup preview: 353 high-impact incidents from IC3, which backs Teams with "more than 250 million users" (p. 2). Root causes and summaries are summarized first to cut noise and tokens (p. 2).
- Monitor preview: 13 resource classes, 9 SLO classes; claim of 4% gain in accuracy and F1 for SLO classification (p. 2). In the results this is 0.75 to 0.79 accuracy and 0.73 to 0.77 macro F1 (p. 8), so it is 4 percentage points, not 4 percent.
- Contribution claim: "first work" to show X-lifecycle info improves incident tasks on real Microsoft data (p. 2).

### 2. Background

- 2.1 Incident lifecycle at Microsoft has four stages (Fig. 1, p. 2): detection (monitor-reported MRIs and customer-reported CRIs), triaging in the IcM system, root cause analysis (OCEs use troubleshooting guides (TSGs) and similar past incidents), mitigation.
- 2.2 Monitors are made by trial and error and "tribal knowledge" (p. 2). Monitor metadata is unstructured and full of org-specific tokens (Fig. 2 sample, p. 3). Srinivas et al. defined the ontology; this paper lists resource classes (API, Dependency, CPU, Compute cluster, Storage, Ram-memory, Cache-memory, Container, Certificates, IO, Service level, Paging memory) and SLO classes (Success Rate, Capacity, Latency, Availability, Throughput, Success Rate-QoS, Interruption Rate) (p. 3). Note: the SLO list here (7 names) does not match the 9 rows of Table 4 (which has Freshness, Reliability, Others and no Success Rate-QoS) (p. 9).
- 2.3 RCA: incident text often lacks the real cause. Fig. 3 (p. 3) shows a Teams Auth incident whose summary says nothing specific, while the true cause was an Azure networking outage that raised Redis latency. This is the motivating example for adding dependency info.

### 3. Methodology

#### 3.1 Root causing for dependency failures

- 3.1.1 Problem: RCA needs domain knowledge and intra/inter-service architecture understanding (p. 3). They restrict to dependency failures because it is "one of the most frequently encountered causes" (p. 4). No frequency number given.
- To "emulate the strategy of OCEs", they retrieve top-5 similar incidents and add all upstream services and their properties to the prompt (p. 4).
- 3.1.2 Data collection (p. 4): 353 resolved/mitigated incidents, 1 Jan 2023 to 10 Jan 2024, from IC3. Each has title, initial summary, owning service, ground-truth root cause. Upstream service IDs come from the internal DTS tool, which links services using shared subscriptions, DNS communication logs, shared resources. Service properties come from another database. RAG: historical incidents in a vector store, FAISS top-5 retrieval.
- Data cleaning (p. 4): strip HTML, tables, long stack traces, images; then summarize root causes and initial summaries with GPT-3.5-turbo; also summarize verbose service descriptions with GPT-3.5-turbo (prompt in Fig. 4: 2-3 sentences, third person).
- Important: the ground-truth root cause itself is rewritten by GPT-3.5 before scoring. So all metrics compare GPT-4 output to a GPT-3.5 summary, not to the engineers' text.
- 3.1.3 Five methods (p. 4-5). All except the fine-tuned model use GPT-4 at temperature 0 (footnote 2, p. 4):
  1. InC DEP (theirs): task description + 5 in-context examples + answer format + incident details + upstream service list with summarized descriptions (prompt in Fig. 5, p. 5). Output is JSON with two objectives: explain the root cause, and Yes/No whether it is an upstream dependency failure.
  2. NoDEP: incident metadata only, zero-shot.
  3. DEP: incident metadata + upstream dependencies.
  4. InC NoDEP: Zhang et al. style, metadata + 5 retrieved examples + owning service description.
  5. FtGPT: GPT-3 fine-tuned on 3 years of incidents from all Microsoft services (Ahmed et al. style).
- 3.1.4 Metrics (p. 5): lexical BLEU-4 (smoothed), ROUGE-L, METEOR; semantic BERTScore and NUBIA.

#### 3.2 Monitor management

- 3.2.1 Problem: given monitor metadata, add context from silo databases to predict resource class and SLO class (p. 5-6). Fine-tuning is avoided as costly in labels.
- 3.2.2 Data (p. 6): an internal service directory gives service functionality and component descriptions. They "manually labeled 260 monitors for resource classes and 180 monitors for SLO Classes". Who labelled, how many labellers, and agreement are not reported.
- 3.2.3 Four cases with GPT-4 (p. 6): C1 metadata only; C2 metadata + service description; C3 metadata + service + component descriptions; C4 metadata + component descriptions. Prompt (Fig. 6, p. 6) is a two-step question: identify the tracked entity, then pick a class. Fig. 6 lists 12 options and has no "Certificate", but Table 5 has a Certificate row (p. 9). Unclear which prompt was really used.
- 3.2.4 Metrics: per-class precision, recall, F1, accuracy (p. 6).

### 4. Experimental results

#### 4.1 Dependent-service descriptions for RCA

- Split (p. 6): 3-year corpus; 353 recent incidents for evaluation; the rest for the vector database and fine-tuning. This looks like a time split, which is good against leakage, but it is not stated that the fine-tune set of "all services" excludes the 353.
- Dependency-failure classification F1 (p. 6-7): NoDEP 0.4; InC NoDEP 0.16; DEP and InC DEP 0.58. No precision, recall, or per-class counts. With about 50% positives, a trivial "always Yes" classifier would get precision 0.5, recall 1.0, F1 about 0.67, which is higher than 0.58. So these F1 values are weak, and the paper does not discuss this.
- Table 1 (p. 7), see below. InC DEP is best on BLEU, METEOR, ROUGE, BERTScore. FtGPT is best on NUBIA (20.63 vs 20.37).
- Authors' reading (p. 7): FtGPT is weaker because it is GPT-3 (GPT-4 fine-tuning too costly) and trained on all services. DEP alone does not help and sometimes hurts. In-context examples help a bit. In-context + dependencies is best "by a huge margin". They claim 5-38% gain on lexical metrics (lowest METEOR, highest BLEU) and 54.67% on NUBIA "over other prompting strategies".
- Checking these numbers: BLEU 9.43/6.86 = 1.37, so 38% vs InC NoDEP matches. NUBIA 20.37/13.17 = 1.55, so 54.67% is vs InC NoDEP, not vs FtGPT (which is higher). METEOR 26.72 vs 26.54 is under 1%, so "5%" does not match InC NoDEP; I could not find which baseline gives 5%. The percentages are relative gains on small absolute scores.
- Table 2 (p. 8): split into SD (dependency failure) vs NoSD. InC DEP is best on SD for all metrics except NUBIA (FtGPT NoSD 23.05 is highest overall). They say the gain also generalizes to NoSD incidents (p. 7). Group sizes are not given.
- Human evaluation (p. 7): 30 recent incidents (20 dependency failures), scored 1-5 by three authors separately, then discussed to consensus. Table 3 (p. 8). They claim InC DEP beats FtGPT by 53.89% and InC NoDEP by 3.6%. These are ratios of mean scores (2.77/1.8, 2.77/2.67).

#### 4.2 Service architecture and functionality for monitor categorization

- 4.2.1 SLO (Table 4, p. 9): service descriptions (C2) help most for Availability and Freshness (recall up). Less effect on Interruption Rate and Success Rate (p. 7). Fig. 7 (p. 8) shows two example GPT outputs that reason about "Freshness" using the service description. Overall SLO accuracy 0.75 (C1) to 0.79 (C2); macro precision/recall/F1 0.78/0.75/0.73 to 0.83/0.79/0.77 (p. 8). These overall numbers appear only in text, not in a table. C3 (adding components) is not consistently better; C4 (components only) does not help much (p. 8).
- 4.2.2 Resource (Table 5, p. 9): mixed. Dependency and API improve; Storage and Service level do not (p. 8). They admit the overall micro/macro/weighted change is "modest", with a trade-off in micro-average recall (p. 8). The micro/macro numbers are not shown.
- Component descriptions do not add much; they reason that monitors are set at service level so component detail is redundant (p. 9).
- Summary insights (p. 9): (1) service description helps; (2) more for SLO than resource classes; resource classes might need code snippets; (3) component descriptions are not useful. "additional irrelevant information sometimes tends to reduce the performance" (p. 9).

### 5. Lessons learned and threats

- Context helps in both tasks; best RCA is upstream info + in-context examples; outputs "more readable and concise" (p. 9). They also say summarizing service descriptions "further improved the model output" (p. 9), but no experiment compares summarized vs raw descriptions.
- What context to add depends on the task: service descriptions for SLOs, code for resource classes, dependencies for dependency RCA, and maybe "source codes or logs" for other failure types (p. 10). Not tested.
- Threats (p. 10): subset of Microsoft data only; lexical/semantic metrics use pre-trained models not tuned on incident text; small human eval; monitor results may not transfer to other orgs. Missing from threats: single run at temperature 0, no significance tests, author-raters, GPT-summarized ground truth, possible fine-tune overlap.

### 6. Related work

- 6.1 LLMs in SE: Copilot, code generation, docstrings, repair, Jigsaw, LANCE, VulRepair (p. 10).
- 6.2 Incident management: empirical outage studies; ML for triage, incident linking, diagnosis, mitigation; Ahmed et al. (fine-tune), Chen et al. (RAG for root-cause categories), Zhang et al. (in-context). All use only incident metadata; this paper adds service and dependency context (p. 10).
- 6.3 Monitor management: cloud monitoring surveys, hierarchical monitoring (Nair et al.), SLO definition challenges. These assume "what" and "which" to monitor are known (p. 10).

### 7. Conclusion

- Restates both findings: dependency info "can significantly boost the accuracy" of RCA recommendations; service architecture/properties improve monitor classification (p. 10). No future-work list beyond hoping others will use X-lifecycle data.

### References (p. 11-12)

- 53 references. Key ones for us: [3] Ahmed et al. ICSE 2023; [11] Chen et al. 2023 (RCACopilot, arXiv); [52] Zhang et al. 2024 in-context RCA with GPT-4 (arXiv); [45] Srinivas et al. ICSE 2024 monitoring; [26] Jiang et al. FSE 2020 troubleshooting-guide recommendation; [7] DeCaf ICSE-SEIP 2020.

## Tables and figures explained

- **Fig. 1 (p. 2), viewed as image:** lifecycle diagram. Cloud system feeds monitors and engineers/customers, who report to IcM; triage to OCEs; RCA; mitigation. Side stores: documents/TSGs, service information, code/config/certificates, service dependencies. Shows where each data source plugs in. No results.
- **Fig. 2 (p. 3):** a sample monitor (name, metric "missedSLA", alert title, alert conditions JSON). Shows why metadata alone is unclear. Read as text only.
- **Fig. 3 (p. 3):** sample dependency incident (Teams Auth availability, true cause Azure networking outage hitting Redis). Read as text.
- **Fig. 4, 5, 6 (p. 4-6):** prompts. Fig. 5 is the full InC DEP prompt: role "on-call engineer", explanation of upstream dependency, 5 historical incidents, JSON answer with root-cause text + Yes/No dependency flag, incident details, upstream list. Read as text.
- **Table 1 (p. 7), viewed as image:** mean ± std over 353 incidents. BLEU: FtGPT 5.64, NoDEP 6.26, DEP 6.14, InC NoDEP 6.86, InC DEP 9.43. METEOR: 20.14 / 26.41 / 26.03 / 26.54 / 26.72. ROUGE: 17.72 / 16.32 / 16.03 / 17.59 / 21.14. BERTScore: 85.60 / 85.83 / 85.73 / 86.11 / 86.65. NUBIA: 20.63 / 12.32 / 11.68 / 13.17 / 20.37.
  - What it means: BLEU of 9 out of 100 means very little word overlap for all methods. The gain from 6.86 to 9.43 is about 2.6 points, while the std is 4.23, so the distributions overlap heavily. BERTScore differences are about 1 point on a scale where unrelated sentences already score in the 80s; this is close to noise. METEOR is flat across all four GPT-4 prompts (26.0-26.7). NUBIA std (about 15-22) is as large as the means, so NUBIA cannot separate methods. The one clear signal: FtGPT (GPT-3) is weaker on METEOR (about 6 points), and adding retrieved examples + dependencies lifts BLEU/ROUGE by a few points. No paired test is reported.
- **Table 2 (p. 8), viewed as image:** same metrics split NoSD vs SD. InC DEP SD: BLEU 9.551, METEOR 27.605, ROUGE 21.577, BERTScore 86.772, NUBIA 18.072. InC DEP NoSD: 9.285, 25.708, 20.644, 86.508, 22.982. FtGPT NoSD NUBIA 23.050 is the highest NUBIA cell.
  - What it means: InC DEP is a bit better on SD than NoSD (BLEU +0.27, ROUGE +0.9), a tiny gap. The method also helps NoSD incidents almost as much, which suggests the gain comes mostly from the prompt/in-context examples, not specifically from dependency reasoning. No std or N per group.
- **Table 3 (p. 8), viewed as image:** human correctness 1-5 on 30 incidents. Mean ± std: FtGPT 1.8 ± 1.1, NoDEP 2.27 ± 1.17, DEP 2.63 ± 1.13, InC NoDEP 2.67 ± 1.24, InC DEP 2.77 ± 1.36. Median: 1, 2, 2, 2, 2. Mode: 1, 1, 2, 2, 2.
  - What it means: even the best method has a median of 2 out of 5, meaning the typical recommendation is mostly wrong. InC DEP vs InC NoDEP is 0.1 points with std 1.3 on 30 items: not distinguishable. The "53.89%" headline is vs the old GPT-3 fine-tune. The real effect of dependency info in human scores is DEP (2.63) vs NoDEP (2.27), about 0.36 points.
- **Fig. 7 (p. 8), viewed as image:** two GPT-4 outputs that classify monitors as "Freshness", citing the metric name and the service description. Qualitative only.
- **Table 4 (p. 9), viewed as image:** SLO per-class P/R/F1/acc for C1-C4. Examples: Availability recall 0.85 (C1) to 1.00 (C2); Freshness F1 0.80 to 0.86; Interruption Rate F1 0.38 (C1), 0.47 (C2), 0.27 (C3), 0.13 (C4); Others F1 0 everywhere except C3 0.22; Latency F1 0.90 to 0.94; Success Rate recall 0.55 flat.
  - What it means: C2 is best or tied in most rows. Adding component descriptions (C3, C4) often hurts (Interruption Rate drops to 0.13). The per-class "accuracy" column equals recall in every row, so it is not a separate measure. Class sizes are not given, so a jump like 0.85 to 1.00 may be one or two monitors in a 180-monitor set.
- **Table 5 (p. 9), viewed as image:** resource per-class P/R/F1/acc for C1-C4. Examples: API recall 0.72 (C1) to 0.91 (C3) but precision falls 0.44 to 0.32; Dependency F1 0.55 (C1), 0.60 (C2), 0.48 (C3); Service level F1 0.39 to 0.30 (C2) - worse; Storage F1 0.81 to 0.67 (C2) - worse; Paging memory recall 0.88 to 0.56 (C3); None-of-the-above F1 0.00 (C1) to 0.35 (C4).
  - What it means: adding context moves errors around between classes; no setting wins across the board. This matches the authors' own "modest" wording (p. 8). Again accuracy column mostly equals recall, and class sizes are missing.

## Key findings to cite (with page numbers)

- InC DEP (GPT-4 + top-5 similar incidents + upstream dependency descriptions) gives BLEU 9.43 vs 6.86 for in-context only and 5.64 for fine-tuned GPT-3 (p. 7, Table 1).
- Dependency-failure Yes/No F1: 0.4 zero-shot, 0.16 with in-context examples, 0.58 with dependency info (p. 6-7).
- Human correctness (1-5, 30 incidents, 3 authors): InC DEP 2.77, InC NoDEP 2.67, FtGPT 1.8; median 2 for all GPT-4 variants (p. 8, Table 3).
- Service descriptions raise SLO-class accuracy 0.75 to 0.79 and macro F1 0.73 to 0.77 (p. 8).
- Component descriptions do not help; irrelevant context can lower performance (p. 9).
- Ground-truth root causes and incident summaries were summarized with GPT-3.5-turbo before use (p. 4).

## Quotable sentences

> "existing research typically takes a silo-ed view for solving a certain task in incident management by leveraging data from a single stage of SDLC." (p. 1)

> "in practice, OCEs refer to several other contextual information (e.g., logs, codes, service information, monitor reports, dependency information, etc.) while identifying root causes of an incident." (p. 3)

> "In order to emulate the strategy of OCEs, we first retrieve top 5 similar incidents that can be used as in-context examples" (p. 4)

> "It is interesting to note that additional irrelevant information sometimes tends to reduce the performance. Additional contextual information should align with the task to achieve better performance." (p. 9)

> "For other types of failures, we might need to retrieve additional contextual information such as source codes or logs." (p. 10)

## Methodology weaknesses and things glossed over

- Ground truth is GPT-3.5-summarized text (p. 4). Scores measure closeness to an LLM rewrite, not to engineer-verified causes. Style match can inflate scores for LLM outputs.
- Text-overlap metrics as the main RCA measure. BLEU around 9 and BERTScore differences under 1 point do not show the cause was correct. No exact-match or category-level correctness on all 353 incidents.
- No significance tests, no confidence intervals beyond std; single run at temperature 0 (p. 4). Std values are often as large as the gaps (Table 1, p. 7).
- Human evaluation: 30 incidents, raters are three of the authors, consensus after discussion, no inter-rater agreement, no mention of blinding to method (p. 7). Median 2/5 for the best method.
- Dependency F1 0.58 is below the trivial always-Yes baseline (about 0.67 at 50% positives). No precision/recall reported (p. 6-7).
- Unfair baseline: FtGPT is GPT-3 while all others use GPT-4 (p. 7). The 53.89% gain mixes model generation with method.
- Possible leakage: FtGPT trained on "last 3 years of historical incidents ... from all the services" (p. 5); not stated that the 353 test incidents are excluded. The retrieval corpus split is described only as "rest are used" (p. 6).
- Incident selection: "high impact" incidents, but the selection rule is not given (p. 2). Exact SD/NoSD counts are not given ("roughly 50%").
- Monitor labels: who labelled 260/180 monitors, with what guide, and agreement are not reported (p. 6). Class sizes per row are missing, so per-class jumps cannot be judged.
- Inconsistent class lists: SLO list in Sec. 2.2 (p. 3) differs from Table 4 rows (p. 9); resource prompt in Fig. 6 has 12 options without Certificate (p. 6) but Table 5 has Certificate (p. 9).
- Overall SLO/resource micro and macro numbers are claimed in text but not shown in any table (p. 8).
- Claim "summarizing the service descriptions further improved the model output" (p. 9) has no experiment behind it.
- No cost, latency, or token numbers for any method, although they use GPT-4 with long prompts.
- No released data or prompts beyond figures; not reproducible outside Microsoft.

## Open questions the paper leaves

- Does dependency context help find the actual faulty component, or only produce text that sounds closer? Our work can answer this kind of question because our labels are injected faults with known root cause, so correctness is exact, not text overlap.
- Which context type matters for which failure type? They guess code for resource classes and logs for other failures (p. 9-10), untested. Our per-blueprint and wrong/no-blueprint ablations test the effect of the given knowledge per problem type.
- How much does wrong or irrelevant context hurt? They observe it in passing (p. 9). Our "wrong blueprint" condition measures this directly.
- Would the gains hold with repeated runs and significance tests? Not answered here; our frozen protocol with held-out test set and repeats can show how to do it.
- Can low-level data (kernel traces, logs, metrics) replace ticket text? Not studied; this is our core setting.

## How we can use it

- **Related-work sentence (draft):** "Goel et al. (2024) show that adding upstream dependency descriptions and retrieved similar incidents to a GPT-4 prompt improves root-cause recommendations for dependency-failure incidents at Microsoft, but their input is incident ticket text and their evaluation uses text-similarity scores against summarized root causes. In contrast, our agent reads raw kernel traces through per-problem tools, and we score whether the named root cause matches an injected, known fault."
- **Method to borrow:** their context ablation design (NoDEP / DEP / InC NoDEP / InC DEP) is a 2x2 of knowledge sources. We already have the parallel design (no blueprint / correct blueprint / wrong blueprint, selector). We can cite it as the prompt-context ablation tradition and show ours goes further with the "wrong context" arm.
- **Compare with our results:** their best method gets a median human score of 2/5 (p. 8) and dependency F1 0.58 (p. 7). We can report exact root-cause accuracy instead. Do not compare numbers directly; tasks and data differ.
- **How expert knowledge is encoded vs ours:** they encode knowledge as (a) retrieved past incidents and (b) natural-language service/dependency descriptions, summarized by GPT-3.5. There is no explicit procedure, no decision rule, no tool. TSGs are mentioned in Fig. 1 and Sec. 2.1 (p. 2) but are not used. Our blueprints are the missing piece: a written diagnosis procedure with a decision rule implemented as a tool with a verdict line.
- **Data/modality:** text only (tickets, service directory, dependency graph from DTS, monitor metadata). No metrics, logs, traces, or kernel data are fed to the model. Our input is kernel traces (LTTng).
- **Evaluation contrast:** one model, one run, temperature 0, no held-out protocol described beyond a time split, no cost. Our frozen dev/test protocol, repeats and cost reporting answer each gap.
- **Weakness or reviewer comment of ours it helps fix:** (PLAN.md ids to verify) A reviewer could argue "just add more context to the prompt" is enough; this paper shows such context gives only small gains (InC DEP vs InC NoDEP: +0.1 human score, p. 8), which supports the need for structured procedures. A reviewer could also raise against us the same threats we list against them: author-built ground truth, small sample, single-model results, and that our blueprints are "irrelevant context" when wrong. We should report the wrong-blueprint condition and per-problem results to answer this.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: partial link. It is LLM RCA but not agentic (single prompt, no tools, no multi-step). It sits in the same Microsoft line as Ahmed et al. 2023 and Zhang et al. 2024 that our related work must cover.
- Observability data: weak link. Monitors are discussed as metadata to classify, not as signals to analyze. Dependency graph comes from DTS, partly built from DNS communication logs (p. 4), but the model sees only text descriptions.
- Kernel tracing: no direct link.
- Useful framing: their Sec. 5 suggests failure types need task-matched context (code, logs) (p. 10). This supports our idea of per-problem blueprints with per-problem tools, and of a selector that matches the problem to the right knowledge.

## To verify

- Published venue: the PDF prints no venue. It may have appeared in a 2024 ACM venue (possibly an FSE 2024 companion/industry track), but this is not printed in the PDF. Check before citing a venue, pages, and DOI.
- Which baseline gives the "5%" METEOR gain (p. 7); none of the GPT-4 baselines matches.
- Whether the fine-tune corpus excludes the 353 test incidents.
- Ids in our PLAN.md for the reviewer-concern mapping.

## Terms

- On-call engineer (OCE): the engineer on duty who handles incidents for a service when they happen.
- IcM (Incident Management system): Microsoft's central system where incidents are reported, routed and tracked.
- SDLC (software development lifecycle): the stages of building and running software, from code and config to deployment and operations.
- X-lifecycle data: data from several SDLC stages (code, config, dependencies, service descriptions) used together.
- Upstream service dependency: a service that another service relies on; if it fails, the dependent service can fail too.
- MRI / CRI: monitor-reported incident (raised by an automatic watchdog) / customer-reported incident (raised by a person).
- Monitor (watchdog): an automatic check that watches a service metric and raises an alert when a threshold is crossed.
- SLO (service level objective): a target for a service metric, such as availability or latency, that the service promises to meet.
- Resource class / SLO class: the two labels in the monitor ontology; what part of the system is watched (CPU, API, storage) and which kind of metric is watched (latency, availability).
- In-context learning: giving the LLM a few example cases inside the prompt instead of training it.
- RAG (retrieval-augmented generation): finding related documents (here, similar past incidents) and putting them in the prompt.
- FAISS: a library for fast similarity search over vectors, used to find similar past incidents.
- BLEU / ROUGE-L / METEOR: scores that measure word overlap between a generated text and a reference text.
- BERTScore: a score that compares two texts using BERT embeddings, so it counts similar meaning, not only same words.
- NUBIA: a learned score that combines similarity, logical inference and fluency from several pre-trained language models.
- Fine-tuning: further training a pre-trained model on task data (here, GPT-3 on past incidents).
- TSG (troubleshooting guide): a written document that tells engineers how to diagnose and fix a known kind of problem.
- Macro / micro average: macro averages a metric over classes equally; micro pools all predictions so large classes count more.
