# Mining root-cause knowledge from cloud incident investigations (ICA, Salesforce)

## Citation

- **APA:** Saha, A., & Hoi, S. C. H. (2022). Mining root cause knowledge from cloud service incident investigations for AIOps. In *44th International Conference on Software Engineering: Software Engineering in Practice (ICSE-SEIP '22)*, May 21–29, 2022, Pittsburgh, PA, USA. ACM. https://doi.org/10.1145/3510457.3513030 (page range: to verify)
- **In-text:** (Saha & Hoi, 2022)
- **PDF:** `research-docs/papers/blueprint-references/misc/Mining root cause knowledge from cloud service incident investigations for AIOps.pdf`
- **Version:** The PDF is the arXiv copy (arXiv:2204.11598v1 [cs.IR], 21 Apr 2022, p. 1 margin) of the ICSE-SEIP '22 paper. It carries the ACM header and DOI. Page numbers here are the PDF's own pages 1–10. Proceedings page numbers may differ.
- **Cite key:** saha2022mining

```bibtex
@inproceedings{saha2022mining,
  author    = {Saha, Amrita and Hoi, Steven C.H.},
  title     = {Mining Root Cause Knowledge from Cloud Service Incident Investigations for AIOps},
  booktitle = {44th International Conference on Software Engineering: Software Engineering in Practice (ICSE-SEIP '22)},
  year      = {2022},
  address   = {Pittsburgh, PA, USA},
  publisher = {ACM},
  pages     = {},
  doi       = {10.1145/3510457.3513030}
}
```
Note: the paper's ACM reference line prints "44nd" (p. 1). That is a typo; the bibtex above uses "44th". Pages left empty (to verify).

## Why it matters for our paper (2–4 lines)

This is the main "learn the root-cause knowledge from past incident reports" paper. It is the opposite design choice to our blueprints. ICA mines symptom -> root cause -> resolution links from free text written by SREs. We write the knowledge by hand as mechanism-level procedures with executable trace tools. Use it in related work (knowledge sources for RCA) and in the discussion, to answer the reviewer question "why not mine blueprints from incident history?".

## At a glance

| Item | Detail |
| --- | --- |
| Type | Industry method paper with deployment case study (ICSE-SEIP) |
| Data source | Problem Review Board (PRB) documents: free-text incident investigation reports written by SREs at Salesforce |
| Scope (country, system, domain) | Salesforce cloud services; Sev0/1/2 incidents (p. 2) |
| Period | "a few years" (p. 1); Fig. 2(a) shows 8 quarters (p. 2). Exact dates not given |
| Sample size (N, unit) | About 2000 PRB documents (p. 2, p. 6); 50 post-deployment real incidents in the case study (p. 8) |
| Main method | Pretrained NLP (topic models, extractive QA with BERT family, extractive summarization) to pull symptom, root cause, resolution out of each PRB; clustering into a "Causal Knowledge Graph" (Neo4j); GCN link prediction symptom -> root cause; FAISS neural search over past incidents (pp. 3–6) |
| Evaluation (metric, baseline) | Human annotation of extracted spans (exact match, bag-of-words F1); leave-one-out search with BLEU-4 and bag-of-words recall vs. symbolic search (Pyserini) and random; SRE judgement on 50 live incidents (pp. 6–9) |
| Main finding (one line, with number) | In the live pilot, a top-10 predicted root cause "closely matches" the SRE's true root cause in 28 of 50 incidents, mean rank 3.07; the other 22 were judged novel (p. 9) |

## Section-by-section notes

### Abstract
- RCA usually uses logs and call traces. The authors say a "rich goldmine" of root-cause information sits in natural-language reports of past investigations, called PRB data (p. 1).
- They build ICA (Incident Causation Analysis): NLP extraction plus a structured Causal Knowledge Graph (CKG). On top of it they run retrieval-based RCA: given a new symptom, find similar past incidents and rank likely root causes (p. 1).
- Built at Salesforce over "2K" documented incidents. Evaluated with benchmarks, qualitative analysis, expert validation and post-deployment case studies (p. 1).

### 1. Introduction
- Manual RCA has 5 documented steps: incident detection (KPIs such as Average Page Time), symptom detection (e.g. "High App CPU"), investigation (back-and-forth between SRE teams), immediate resolution (e.g. restart node), root cause investigation by the service owner (p. 1).
- Each step is written as long, open-ended text with evidence from logs, traces, email and chat (pp. 1–2). Fig. 1 shows a raw PRB and its extracted structured form (symptom "Connpool", topics, summary, root cause "<DB>/Vendor bug", "Process gap in PSU patching", resolution "shutdown", "rolling restart") (p. 1).
- Research question: "Can AI assist ongoing incident analysis by extracting and mining relevant RCA information from past investigations and reusing this knowledge to quickly resolve repeating incidents?" (p. 2).
- Contributions: (1) neural extraction of RCA fields per PRB; (2) aggregation into a domain CKG; (3) neural search over past incidents; (4) retrieval-based root cause and resolution prediction (p. 2).
- They also pitch ICA as an onboarding tool so novice SREs get the knowledge of experienced SREs (p. 2). This is the same motivation as our blueprints (encode expert knowledge for reuse).

### 2. Problem setting and motivation
- Dataset: over 2000 investigations, severities Sev0/1/2 = catastrophic / critical / high impact (p. 2).
- Motivation 1, prior work: closest are Shetty et al. [27] (named-entity tagging on incident descriptions), Jiang et al. [12] (troubleshooting-guide recommendation with CNN/LSTM, trained on parallel data), Hu et al. [10] (bug triage). They say those need simpler models or labelled data and do no targeted extraction or causal mining (p. 2).
- Motivation 2: PRBs are an "Oracle Root Cause Knowledge Source" because experts write explicit cues linking symptom to root cause and fix (p. 2).
- Motivation 3, repeated incidents: "repeatedness" = maximum word overlap of the concatenated (symptom, root cause, resolution) with any past incident (p. 3). Fig. 2 claims repeated incidents keep appearing each quarter, have similar severity, and similar resolution time as new incidents. The authors read the similar resolution time as evidence that past knowledge is not being reused (p. 3). This is an interpretation, not tested.
- Challenge 1: documents are long and noisy (Table 1). Challenge 2: no labels, so everything must be unsupervised or pretrained (p. 3).
- Why not write PRBs in structured form from the start? Because fields are copied from email and chat during agile triage. They call it "impossible" (p. 3). This is a strong claim with no evidence.

### 3. Our approach
Raw PRB structure: subject (primary symptom), timestamp and host, sequence of investigation updates, immediate resolution, root cause investigation (p. 3). Pipeline in Fig. 3 (p. 3).

**3.1 Neural information extraction (pp. 3–4)**
- Symptom: rule-based, taken from the PRB subject after removing host details. At inference, the symptom is "observed from the KPI metrics" and given as input (p. 3). So ICA itself never reads metrics, logs or traces; a separate workflow produces the symptom text.
- Key topics: ensemble of unsupervised keyphrase models (TextRank, SingleRank, TopicRank, TopicalPageRank, PositionRank, MultipartiteRank, YAKE, SIFRank with ELMo) (p. 3).
- Root cause and resolution: extractive QA models fine-tuned on SQuAD (DistilBERT, BERT-base, BERT-large, RoBERTa, SpanBERT) asked hand-written questions like "What was the root cause of SYMPTOM?" and "What action resolved the incident?" Spans are merged by an ensemble with lexical de-duplication (pp. 3–4). No domain fine-tuning.
- Summary: RoBERTa extractive summarizer trained on CNN-DailyMail (p. 4).

**3.2 Neural knowledge mining (p. 4)**
- Per document: nodes for symptom, root causes, resolutions; edges symptom–root cause and symptom–resolution. Node vector = TF-weighted average of GloVe word vectors (p. 4).
- Step 1: hierarchical agglomerative clustering of symptoms into symptomType nodes; cluster count by elbow and silhouette (p. 4).
- Step 2: Affinity Propagation clustering of root causes and resolutions, both globally and locally inside each symptom cluster (p. 4).
- Step 3: cluster labels via greedy n-gram (n ≤ 3) selection by pointwise mutual information (p. 4).
- Stored in Neo4j. Fig. 4 shows a random subgraph (p. 4).
- Important: the "causal" edges are just co-occurrence in the same report. Nothing in the method tests causality. The name "Causal Knowledge Graph" oversells it.

**3.3 Using the CKG for RCA (pp. 4–5)**
- Uses: global post-mortem view, incident-specific subgraph, and root cause / resolution prediction from a symptom (p. 4).
- Prediction is link prediction on a bipartite graph: symptom cluster graph on one side, root-cause cluster graph on the other, symptom–root-cause edges from shared incidents (pp. 4–5).
- They assume the cluster graphs over all symptoms and root causes are "completely known" during training and inference; only the symptom–root-cause edges are hidden (p. 5). This is a leakage risk (see weaknesses).
- Data augmentation: "noisy" edges join one-hop cluster neighbours of true pairs. True edges are only 5% of all (true + noisy) edges (p. 5).
- Two training setups: All Edge sampling and Noisy Edge sampling, with x ∈ {1, 2, 5, 10, 20}% of edges for train+validation (p. 5).
- Model: GCN layer on each cluster graph, then dot-product scoring with n sampled negatives and a softmax negative log-likelihood loss. Inference: pick the root-cause node with the highest dot product (p. 5).
- Claim: training with symptom–root-cause links from only 1% of incidents gives "appreciable" link prediction (p. 5).

**3.4 Incident search and retrieval-based RCA (pp. 5–6)**
- Search: every sentence or topic is a mean-pooled RoBERTa vector, indexed in FAISS. Sentence scores are max-pooled to a document score (p. 5).
- Neural search handles spelling variants such as "conpool" vs "connection pool" (p. 5).
- Retrieval-based RCA, two variants: (a) merge root-cause spans of top-k results, weight by search score; (b) take the symptoms of the top-k results, predict root causes via the CKG, multiply by search score, aggregate, L1-normalise (pp. 5–6).

### 4. Evaluation and analysis
Goal stated as feasibility: can generic NLP models mine PRBs (p. 6).

**4.1 Information extraction (p. 6, Table 2)**
- Topics: 1320 annotated; 1276 well-formed, 1009 informative (about 76%), 248 uninteresting, 60 unclear, 15 with extra words (p. 6).
- Summaries: 525 annotated; 435 informative (about 83%), 46 too specific, 43 too generic (p. 6). Some summaries are generic because the source PRB is incomplete (p. 6).
- Root cause spans: 320 documents; exact match 79.07%, bag-of-non-stop-words F1 87.97%, bag-of-all-words F1 88.44% (p. 6).
- Resolution spans: 175 documents; exact match 70.34%, F1 81.57% / 81.69% (p. 6).
- Annotators edited the model's highlighted spans, so they saw the model output first. This anchors them and probably inflates agreement. Number of annotators and inter-annotator agreement are not reported.
- Qualitative (Fig. 5, p. 7): extracted spans like "the blocking foreground session (not in wait) encounters a deadlock", "CPU spike caused by poor SOQL framed by optimizer", "A one-line error ... uncontrolled file accumulation ... cluster unavailability". They claim no position bias, but give no measurement (p. 6).

**4.2 Knowledge mining (p. 6, Fig. 6)**
- 1072 unique symptoms, 1915 root causes, 2250 resolutions; 60 symptom clusters (p. 6).
- t-SNE plot is offered as proof of "well-separated" clusters (p. 6). t-SNE is a visual, not a cluster-quality metric. No silhouette value is reported.
- Fig. 6 left: top symptom cluster "connection pool, high, active requests" covers 20.65% of incidents; top root-cause clusters cover only 2.7–4.7% each (p. 7). So symptoms are concentrated but root causes are spread out. One symptom maps to many causes. That is exactly why symptom-only retrieval is hard.

**4.3 Incident search and retrieval-based RCA (pp. 6–8)**
- Protocol: leave one PRB out, use its symptom as the query, search the other PRBs, compare top-10 with the target (p. 6). No gold result set, so metrics are precision-like: BLEU-4 between target and retrieved lists, F1 exact match and bag-of-words recall for topics (p. 7).
- RCA is scored by BLEU-4 and bag-of-words recall between predicted root causes and the root cause extracted from the target PRB (p. 7). The "true" root cause is the model's own extraction, not a human label.
- Baselines: symbolic (BM25-style via Pyserini) and a random baseline mentioned only in text (p. 7, p. 8).
- CKG training data split 70:30 train/validation; test = remaining true edges (p. 7). In the Noisy Edge setup the test set is all 2000 PRBs (p. 7).
- Observations (p. 8):
  - Raw-document BLEU is meaningless: random search already gets average BLEU 41.0 on documents (only 3.94 on subjects) because PRBs share template text (p. 8). Good honest point.
  - Symbolic search is 1–2 points worse on some metrics, 3–7 on others (p. 8). Removing from neural results all documents that symbolic search also found drops precision by only 0.93% (avg) and 1.6% (max) (p. 8). So neural search finds different but equally relevant documents.
  - CKG "far supercedes" search alone (p. 8). With 1% noisy edges only, CKG adds 15% (max BLEU) for root cause and 11% for resolution (p. 8).
  - More training edges help, but "not drastic" (p. 8).
  - Only repeated incidents can score: about 6% of incidents have at least 50% word overlap with a past one, and 4% are near-identical repeats (p. 8).

**4.4 Human validation and case studies (pp. 8–9)**
- 50 hand-written queries checked by experts: 32% had 1 clause, 56% had 2, 12% had 3. All top-10 results matched at least one clause; 53% matched 2 clauses and 40% matched 3 (p. 8). Unclear whether 53%/40% are over all results or only over queries with that many clauses.
- Deployment pilot: symptom text comes from hand-crafted workflows triggered by anomaly detection (p. 8). Example "Connpool issues": true cause "performance tests being run by a vaccine cloud customer", top predicted "Customer opened vaccine appointment causing DB contention"; top resolution "throttle the URI" (p. 9, Fig. 8).
- 50 real incidents: 28 of 50 had a top-K prediction that the SRE judged a close match; mean rank of the closest match 3.07. The SRE judged the other 22 "novel with previously unknown root causes" (p. 9). Table 3 lists 11 of the 28 (p. 9).
- Usability: minimal assumptions about PRB format, default hyperparameters, open-source models (p. 9).
- Threats to validity: mostly qualitative and proxy evaluation; 50 real incidents cannot cover real complications; knowledge drift (old incidents become obsolete), handled only by warning the user when a result is old (p. 9).

### 5. Conclusion
- PRBs are a "rich goldmine" for RCA; ICA is effective "at least for repeated incidents" (p. 10). Future: multimodal multi-source RCA combining this with logs, traces and metrics (p. 10).

## Tables and figures explained

All figures and tables were viewed as page images.

- **Fig. 1 (p. 1):** raw PRB on the left (investigation updates, resolution, long root-cause narrative mentioning LGWR, log file switch, DB vendor bug) and the extracted structured fields on the right. Shows how much text is boiled down to a few short spans.
- **Fig. 2 (p. 2):** (a) quarterly incident counts over 8 quarters, roughly 170–320 per quarter for all incidents; repeats at ≥10% overlap are a large share, while ≥50% and ≥90% repeats are a small flat band (roughly 10–30 per quarter, read from the plot). (b) severity histogram vs. overlap, log scale. (c) resolution time vs. overlap, mean line flat. Meaning: high-overlap (true) repeats are rare. "Repeat at ≥10% word overlap" is a very weak notion of repeat.
- **Table 1 (p. 2):** investigation docs average 309.7 ± 732.2 non-stopwords; extracted root cause 5.9 ± 4.1 words. Sev0 is 3.61% of incidents with 1479 ± 2680-word investigations; Sev2 is 65.15% with 193 ± 300. The std is larger than the mean for most rows, so lengths are very skewed. The extracted root cause is about 6 words: a label, not a mechanism.
- **Fig. 3 (p. 3):** pipeline diagram. Example output distributions: resolutions "Throttle URI", "Suspend/Kill jobs", "LDG Failover"; root causes "Customer induced SQL execution load", "Expensive SOQL".
- **Fig. 4 (p. 4):** Neo4j subgraph. Edges are "has_child", "has_symptom", "has_root_cause", "has_resolution". No directed cause chain between root causes.
- **Table 2 (p. 6):** extraction quality, numbers in section 4.1 above. 79% exact match for root-cause spans is good for zero-shot QA, but only 320 documents and annotators saw the model spans.
- **Fig. 5 (p. 7):** highlighted spans. Some are real mechanisms (deadlock from non-async-signal-safe malloc in a signal handler), but the extractor keeps only the short span.
- **Fig. 6 (p. 7):** top clusters with % coverage. Cluster labels are word salad in places ("a bug in, packet loss latency, db psu"; "app tier, ops sfdc net, appeals restore access"). This shows the limit of automatic labels: they are not usable as a diagnosis by themselves.
- **Fig. 7a (p. 8):** BLEU and BOW over top-10, average and max.
  - Subject BLEU avg: symbolic 24.79, neural 32.31 (random 3.94 per text). A real gain of about 7.5 points.
  - Document BLEU avg: 52.1 vs 54.69, but random is 41.0. So only about 11–14 points above random.
  - Root cause max BLEU: symbolic 28.52, neural 29.11, neural+CKG 45.14. Root cause avg BOW: 6.43, 6.87, 22.34.
  - Resolution max BLEU: 29.38, 29.63, 41.27.
  - Meaning: search alone barely predicts the root cause (avg BOW recall about 7% of the target's words). CKG triples average BOW. The "15%" gain quoted in text (p. 8) is in BLEU points (29.11 -> 45.14 is +16 points, about +55% relative). BLEU is a word-overlap score, not a correctness score.
- **Fig. 7b/7c (p. 8):** max BLEU-4 over top-10 vs. % training edges. Root cause: neural search flat at about 33.7 (All Edge test set) and about 29.2 (Noisy); neural+CKG about 45–49 (All Edge rises from about 45.5 to 48.8; Noisy about 45–46.5). Resolution: neural flat about 29–30; neural+CKG between about 37.5 and 42.3, not monotonic (Noisy Edge is highest at 1%, drops at 2%). Error bars are shown on CKG points but the number of runs is not stated. The flat trend with more data and the non-monotonic resolution curve suggest the gain comes from the cluster structure (built on all data), not from learning.
- **Fig. 8 (p. 9):** live output for "Connpool issues": top root cause "Customer induced load .. high execution of SQLs .. DBCPU throttle" at 23.3%; top remediation "suspended message type and killed existing jobs" at 20.5%.
- **Table 3 (p. 9):** 11 incidents with true and predicted root cause and rank. Ranks: two at 1, one at 2, four at 3, five at 4 (counted from the table). Several "matches" are loose: "2 of 3 brokers were down and rebooted" vs "mq mgmt broker call timeout issue, resolved by bounced mq broker 1,2"; "network switch crosslink failure" vs "network inbound limit issue". The SRE decided what "match" means.

## Key findings to cite (with page numbers)

- About 2000 PRB documents of Sev0/1/2 incidents at Salesforce (p. 2).
- Zero-shot QA extraction of root-cause spans: 79.07% exact match, 87.97% bag-of-non-stop-word F1 on 320 human-checked documents; resolutions 70.34% and 81.57% on 175 (p. 6).
- Random search already scores average BLEU 41.0 on raw documents, so raw-document BLEU is not meaningful (p. 8).
- CKG raises max BLEU for root-cause prediction from 29.11 (neural search) to 45.14, and resolution from 29.63 to 41.27 (p. 8, Fig. 7a).
- Only about 6% of incidents have at least 50% word overlap with a past incident; about 4% are near-identical repeats (p. 8).
- Live pilot: 28 of 50 incidents had a close-matching predicted root cause, mean rank 3.07; 22 judged novel (p. 9).
- Knowledge drift is acknowledged and only handled by flagging old results (p. 9).

## Quotable sentences

> "a rich goldmine of root cause information is also hidden in the natural language documentation of the past incidents investigations by domain experts." (p. 1)

> "Can AI assist ongoing incident analysis by extracting and mining relevant RCA information from past investigations and reusing this knowledge to quickly resolve repeating incidents?" (p. 2)

> "Both for Incident Search and Retrieval based RCA, only repeated incidents will contributing to the precision metrics." (p. 8, typo as printed)

> "The SRE judged that the remaining 22 incidents were indeed novel with previously unknown root causes." (p. 9)

> "historical knowledge can potentially suffer from knowledge drift and become obsolete." (p. 9)

## Methodology weaknesses and things glossed over

- **Ground truth is model output.** For the 2000-PRB benchmark, the "true" root cause is the span extracted by the same QA ensemble (p. 7). Errors in extraction count as truth. Human validation covered only 320 documents (p. 6).
- **Leakage in the CKG evaluation.** Cluster graphs over all symptoms and root causes are assumed "completely known" at training and inference (p. 5). In the Noisy Edge setup the test set is all 2000 PRBs (p. 7). So the target incident's own root-cause node, and its cluster, exist in the graph when it is predicted. The search step excludes the target document (p. 7), but the paper does not say the CKG step does. Part of the 29 -> 45 BLEU jump may come from this.
- **No time-ordered split.** "Repeatedness" is defined against past incidents (p. 3), but the benchmark searches "all the remaining" PRBs (p. 6), including future ones. A real deployment can only see the past.
- **Word-overlap metrics, not correctness.** BLEU-4 and bag-of-words recall reward shared words. A wrong cause with the same jargon scores well. No accuracy or top-k hit rate against a human label is given for the benchmark.
- **Weak baselines.** Symbolic search and random only. No comparison with the troubleshooting-guide recommender [12] or other incident-similarity methods they cite. Random baseline numbers only in text, not in the table (p. 8).
- **Case study judged by one party, no baseline.** The SRE decides "match" with no rubric (p. 9). No symbolic-search baseline on the same 50 incidents. Number of SREs not stated.
- **Convenient split of the 50.** All 22 non-matches are "novel" (p. 9). That means the system missed no incident that had a known cause. This is possible but unverified. Also 28/50 = 56% repeat rate is far above the 4–6% repeat rate measured on the corpus (p. 8). The paper does not explain the gap; likely the loose "close match" standard.
- **"Causal" is co-occurrence.** Edges link spans that appear in the same report (p. 4). No causal test. One root cause per symptom cluster ignores multi-cause incidents.
- **No repeats or variance.** Error bars in Fig. 7b/c, but number of seeds and spread not reported.
- **No cost, latency or time-to-resolve impact.** The motivation is faster resolution (p. 3), but resolution time with and without ICA is never measured.
- **Symptom is assumed given.** ICA starts from a symptom string produced by other hand-crafted workflows (p. 8). Errors upstream are outside the evaluation.
- **Data and code not released.** Proprietary PRBs, so nothing is reproducible. Not stated as a limitation.

## Open questions the paper leaves

- How much of the CKG gain survives a strict time-ordered split with the target removed from the graph? Not answerable by us (no PRB data).
- Does mined knowledge help for novel incidents at all? The paper says no by design (22/50 novel). Our blueprints encode mechanisms, so a new instance of a known mechanism (new service, new intensity) is still covered. We can partly answer this: our held-out test set and Train Ticket transfer test whether mechanism-level knowledge generalises beyond "seen before".
- What does a short extracted root cause (about 6 words, Table 1, p. 2) leave out? The mechanism and the evidence. Our blueprints keep both. We can show the difference qualitatively.
- How to keep a knowledge base fresh (drift, p. 9)? Our blueprints are versioned and frozen for evaluation; we do not solve drift either.
- Can incident text and telemetry be combined (p. 10)? Our work does the telemetry side (kernel traces) with hand-written knowledge; combining with incident text is future work for us too.

## How we can use it

- **Related-work sentence (draft):** "Saha and Hoi (2022) mine past incident reports at Salesforce into a symptom, root cause and resolution graph and retrieve likely root causes for a new symptom; their approach helps only for repeated incidents and never inspects telemetry. Our blueprints instead encode the mechanism of each problem class and come with tools that check it directly in kernel traces."
- **Method to borrow:**
  - The honest "random baseline" check on their metric (random gets BLEU 41 on documents, p. 8). We should report a trivial baseline (e.g. always predict the most common blueprint, or a random blueprint) for the selector and agent.
  - The split of results into "repeated / known" vs "novel" incidents (p. 9). We can report agent results separately for problems a blueprint covers vs problems it does not (our no-blueprint and wrong-blueprint arms already do this).
  - The structured output view (symptom, root cause, resolution with scores, Fig. 8) is a reasonable target for our agent's final report.
- **Compare with our results:**
  - Knowledge source: ICA = past free-text incident reports, mined automatically, about 6-word root-cause labels (pp. 2–4). Ours = written blueprints with mechanism, signal, decision rule as an executable tool with a verdict line, procedure, evidence and limits.
  - Modality: ICA uses no telemetry; symptom text comes from KPI workflows (p. 3, p. 8). Ours reads LTTng kernel traces directly.
  - Evaluation: ICA uses word-overlap against model-extracted truth and an SRE's "close match" on 50 incidents. Ours uses injected, labelled faults (1079 runs) with exact root-cause labels, a frozen dev/test protocol and a held-out test set. That is a stronger and leakage-controlled setup; say so.
  - Their selector-like step (symptom -> retrieve knowledge) is similar to our selector picking a blueprint. Their top-10 retrieval with mean rank 3.07 (p. 9) is a loose comparison point for selector top-k accuracy, but tasks and data differ, so do not compare numbers directly.
- **Weakness or reviewer comment of ours it helps fix:** (no PLAN.md ids given in the brief; map later)
  - Reviewer: "Hand-writing 74 blueprints does not scale; why not mine them from incident history?" Answer: (1) mined knowledge in ICA is a short label without mechanism or test; (2) it only helps for repeats (4–6% of incidents are near repeats, p. 8); (3) there is no incident history for kernel-level problems in our setting. But we should admit the authoring cost and report how long a blueprint takes to write.
  - Reviewer: "Your evaluation could leak blueprint knowledge into the test set." ICA's leakage risk (p. 5, p. 7) is an example of what to avoid; point to our frozen protocol.
  - Reviewer: "Lab faults are not real incidents." ICA has real incidents; we have the anonymised industry line-card case. Cite ICA as the real-incident, text-only end of the spectrum.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on knowledge encoding for RCA: ICA is an automatic, retrieval-based way to reuse expert RCA knowledge; our blueprints are a manual, mechanism-based way. Both target the same goal of reusing expert knowledge (p. 2).
- Many of their root causes are performance problems that kernel traces could confirm: DB CPU saturation, thread starvation, log writer (LGWR) blocked on a deadlock, disk IOPS micro-bursting, network packet processing pinned (Fig. 5–6, p. 7; Table 3, p. 9). ICA can only name them from text; a blueprint can test them in a trace.
- No use of kernel tracing, logs, metrics or traces as input. No LLM agent (pre-LLM pipeline with BERT-family models).

## To verify

- Proceedings page range of the ICSE-SEIP '22 version (not printed in the arXiv copy).
- Exact booktitle wording in the ACM Digital Library (the PDF prints "44nd International Conference on Software Engineering: Software Engineering in Practice").
- Whether the CKG used in the benchmark excluded the target incident's nodes (paper does not say).
- Values read from plots (Fig. 2a counts, Fig. 7b/c curves) are approximate readings from the image, not printed numbers.

## Terms

- Problem Review Board (PRB) data: written reports of past incident investigations, with symptom, investigation updates, temporary fix and root cause.
- Incident Causation Analysis (ICA): the authors' pipeline that turns PRB text into structured fields and a graph, then retrieves likely root causes for a new symptom.
- Causal Knowledge Graph (CKG): here, a graph whose nodes are clustered symptoms, root causes and resolutions, linked when they appear in the same incident report (co-occurrence, not tested causality).
- Extractive question answering: a model that answers a question by highlighting a span of the given text.
- SQuAD: a public reading-comprehension dataset used to train extractive QA models.
- BLEU-4: a score of how many 1- to 4-word sequences two texts share; measures word overlap, not correctness.
- Bag-of-words recall: the share of a target text's words (here non-stopwords) that appear in the predicted text.
- FAISS: a library for fast nearest-neighbour search over vectors.
- Neural (dense) search: search that compares text by embedding vectors instead of exact words.
- Symbolic search (BM25 / Pyserini): classic keyword search that scores documents by exact word matches.
- Graph Convolutional Network (GCN): a neural network layer that updates each node's vector using its neighbours' vectors.
- Link prediction: predicting whether an edge should exist between two nodes in a graph.
- Affinity Propagation: a clustering method that picks example points as cluster centres by passing messages between points.
- Hierarchical agglomerative clustering: clustering that starts with each item alone and repeatedly merges the closest groups.
- t-SNE: a method to draw high-dimensional vectors on a 2-D plot; useful for looking, not for measuring cluster quality.
- Pointwise mutual information (PMI): a score for how much more often words appear together than by chance.
- Repeated incident: here, an incident whose symptom, root cause and resolution text overlaps strongly with a past one.
- Knowledge drift: stored knowledge becoming wrong or out of date as systems change.
- Sev0/Sev1/Sev2: incident severity levels; catastrophic, critical, high impact.
