# CloudIR-Bench: a public benchmark of cloud incident reports for LLM RCA and mitigation

## Citation

- **APA:** Tran, H., Ha, H., Dang, T. T., Chan, J., & Zhang, H. (2026). CloudIR-Bench: A Benchmark for Root Cause Analysis and Mitigation of Cloud Incidents. *arXiv preprint* arXiv:2610.29185v1 [cs.SE].
- **In-text:** (Tran et al., 2026)
- **PDF:** `research-docs/papers/round1/Tran_2026_CloudIRBench.pdf`
- **Version:** preprint (arXiv:2610.29185v1, dated 21 Oct 2026, p. 1). IEEE two-column layout, but no venue is printed. Page numbers may differ from any published version. The appendix (Sections A1 to A3, Tables VIII and IX) is NOT in the PDF; it is only on the GitHub repo (ref [39], p. 4, 9).
- **Cite key:** tran2026cloudirbench

```bibtex
@misc{tran2026cloudirbench,
  author  = {Tran, Hoang and Ha, Huong and Dang, Tran Tri and Chan, Jeffrey and Zhang, Hongyu},
  title   = {CloudIR-Bench: A Benchmark for Root Cause Analysis and Mitigation of Cloud Incidents},
  year    = {2026},
  eprint  = {2610.29185},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {Preprint, v1}
}
```

Author order and affiliations as printed (p. 1): Hoang Tran, Huong Ha, Tran Tri Dang, Jeffrey Chan (RMIT University), Hongyu Zhang (Chongqing University). First author and year confirmed: Tran, 2026.

## Why it matters for our paper (2–4 lines)

It is the newest "LLM RCA benchmark" and a reviewer will hold it up as the evaluation baseline style. It is the opposite of us on almost every axis: text input (public incident reports) instead of kernel traces, free-text generation scored by BLEU/ROUGE/BERTScore instead of a verdict checked against an injected fault, and public data that is very likely in LLM training sets instead of private, freshly collected traces. Use it in related work (incident-report RCA line) and in the discussion of contamination and of why text-similarity metrics are not enough.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Dataset + benchmark + empirical evaluation |
| Data source | Public post-incident reports scraped from status pages of Azure, Google Cloud, Google Workspace, Atlassian, GitHub (p. 3-4) |
| Scope (country, system, domain) | Large public cloud/SaaS providers; incident management |
| Period | Not stated as a range. The example incident is April 2022 (p. 5) and another is July 2022 (p. 10). Collection period: to verify in the repo |
| Sample size (N, unit) | 950 incident reports; 911 have a root cause, 832 have a mitigation (p. 5) |
| Main method | Scrape, de-duplicate, keyword screen, two-annotator manual labelling, then prompt 8 LLMs (zero-shot and 5-shot ICL) to generate root cause and mitigation text |
| Evaluation (metric, baseline) | BLEU-4, ROUGE-L, METEOR, BERTScore at Top1 and Top5 out of 10 samples; plus a manual correctness study of 375 + 375 predictions (p. 6-10) |
| Main finding (one line, with number) | Manually judged correctness is only 26.4% for root cause and 25.87% for mitigation, even though BERTScore sits around 77-83 (p. 8-10) |

## Section-by-section notes

### Abstract

- Claims to be "the first publicly available benchmark" for incident-report based RCA and mitigation prediction (p. 1).
- Five cloud systems, an open-source evaluation framework, eight LLMs, zero-shot and ICL runs, and a qualitative failure analysis (p. 1).
- Repo: https://github.com/hoangtnm/CloudIR-Bench (p. 1).

### I. Introduction

- Motivation: downtime is costly; cites "$100 million" per hour for Amazon at peak (p. 1, from a Business Insider article, ref [5]).
- Two lines of RCA work: telemetry-based (logs, metrics, traces) and the newer incident-report based line using LLMs (Ahmed et al. ICSE 2023, Zhang et al. FSE 2024, Chen et al. EuroSys 2024) (p. 1).
- Problem 1: all prior incident-report work uses private Microsoft-style data, so nobody can reproduce it (p. 1-2).
- Problem 2: building such a dataset is hard because formats differ and root causes are "often implicit or loosely defined" in reports (p. 2).
- Three contributions: dataset, evaluation framework, evaluation of recent LLMs (p. 2).

### II. Background

- A. Incident lifecycle: detection, triage, diagnosis, mitigation (p. 2).
- B. They argue incident reports carry "service interactions, human reasoning, and customer impacts" that telemetry misses, and call this "a fundamentally different input modality" (p. 2).
- C. Prior LLM work: Ahmed et al. fine-tuned GPT-3.x on private Microsoft incidents; later work used ICL and chain-of-thought (p. 3). They say the closed vs open-weight gap for this task is unknown (p. 3).
- D. They list telemetry RCA datasets (LEMMA-RCA, OpenRCA, RCAEval) and say these "cannot be adapted for incident report analysis" (p. 3). No kernel-trace dataset is mentioned.

### III. The CloudIR-Bench dataset

- A. Criteria: real-world relevance, diversity, reproducibility/automation (p. 3).
- B. Nine candidate systems; CircleCI, Notion, Alibaba Cloud dropped for thin root-cause detail; AWS dropped because it had "only 17" reports despite high quality (p. 3-4). Five kept.
- Important design choice: summaries are cut down to "the information available at the time of initial incident reporting" (p. 3). So the input tries to simulate what an engineer knew at the start.
- C. Collection: custom Selenium + Beautiful Soup scrapers, about 1,500 lines of code, output in JSON (p. 4).
- D1. De-duplication: per-system rules; e.g. same incident ID, keep the earliest report (p. 4). Details in appendix A1 (not in PDF).
- D2. Screening: keyword filter with "predefined extraction patterns" (appendix A2, not in PDF), then manual review of the filtered reports (p. 4). Only the kept set is described as manually reviewed; it is not clear if dropped reports were sampled for false negatives.
- D3. Labelling: fields Title, Summary, Impact, Root Cause, Mitigation, Updates, Severity, Status, Timestamp (p. 4). Text kept in original form, not paraphrased (p. 5).
- "Information leakage": sentences in the summary that reveal the cause or fix are removed by annotators (p. 5). Two annotators with SE expertise per report, disagreements resolved by discussion (p. 5).
- Cohen's kappa: 0.89-0.91 for Azure, Google Cloud, Google Workspace on Summary/Root Cause/Mitigation; 0.63-0.64 for GitHub and Atlassian; 0.71-1.00 for time fields (p. 5). They call all of this "strong agreement" (p. 5). By the usual Landis-Koch scale, 0.63 is "substantial", not strong. Also, kappa is a statistic for categorical labels; how it was computed on free-text span extraction is not explained (maybe in appendix A3).
- E. Final counts: 950 reports, 911 root causes, 832 mitigations. Atlassian 429, Google Cloud 176, GitHub 144, Azure 120, Google Workspace 81 (p. 5). Failure categories named: configuration errors, service dependencies, cascading failures, resource exhaustion, software bugs, infrastructure issues (p. 5). No per-category counts are given.
- They claim the dataset is "comparable to or more representative than industry-private alternatives" (p. 5). No evidence is given for this.

### IV. Evaluation framework

- Framework uses standard LLM inference APIs, supports lexical and semantic metrics (p. 5).
- RQ1 RCA effectiveness; RQ2 mitigation; RQ3 ICL; RQ4 where and why LLMs fail (p. 5).

#### A. Baselines

- GPT-5.2, GPT-4.1 (closed); DeepSeek-R1-Distill-Qwen-32B, DeepSeek-R1-Distill-Llama-8B, Qwen3-32B, Qwen3-30B-A3B, Llama-3.1-8B-Instruct, Ministral-8B-Instruct-2410 (open) (p. 6). Open models were picked from SWE-bench rankings (p. 6).
- Input = title + summary + impact. Each report is first summarised by GPT-4.1, then title + GPT-4.1 summary go to the model under test (p. 6). They say leaked sentences were removed before summarisation, so no extra leak (p. 6).
- No agent, no tools, no retrieval in zero-shot. The input is one short paragraph.

#### B. Metrics

- BLEU-4, ROUGE-L, METEOR (lexical) and BERTScore (semantic) (p. 6-7).
- They reject LLM-as-a-judge for three reasons: self-preference bias, need for domain knowledge, and non-determinism (p. 6).
- They admit the metrics "do not always capture causal correctness" (p. 7).
- Top1 and Top5: 10 predictions per incident. Top1 = the prediction ranked first "based on the LLM's confidence scores"; Top5 = best metric among the top 5, averaged (p. 7). Top5 is an oracle upper bound because it picks using the reference (p. 7). How "confidence" was obtained for API models is not explained.

#### C. Results

- RQ1 (Table II, p. 8): GPT-4.1 has the best BERTScore@Top1 on Azure, Google Cloud, Google Workspace; Qwen3-32B is the best open model (p. 7). GitHub is hardest, with BLEU-4@Top1 below 1.3 for all models (p. 7). "absolute scores remain modest" (p. 7).
- RQ2 (Table III, p. 9): GPT-4.1 best on METEOR@Top1 on all five systems; Qwen3-30B-A3B beats GPT-4.1 on BERTScore on all five (p. 7). They guess the MoE design helps "multi-step reasoning" (p. 7). This is speculation; one model, no ablation.
- Mitigation BLEU-4 is near zero because models write generic steps (p. 7).
- RQ3 ICL (Table IV, p. 9): 70% of each system's reports as the example pool, 30% for evaluation; 5 nearest examples by semantic similarity "with OpenAI's GPT-OSS" (p. 8). Only GPT-4.1 and GPT-5.2 tested. ICL gives "consistent but modest" semantic gains for RCA; BLEU-4@Top1 drops to 0 on Google Cloud and GitHub (p. 8). ICL helps mitigation more (p. 8-9).
- RQ4 qualitative (Tables V, VI, p. 10): 25 random incidents per system x 5 systems = 125 incidents, 3 models, so 375 root-cause and 375 mitigation predictions (p. 9). Text says "700 predictions" (p. 9); 375 + 375 = 750, so 700 is a typo or an error.
- Categories: correct = Precise / Imprecise / Hallucination(correct but with factual errors); incorrect = Hallucination / Reasoning Error / Insufficient Evidence / Other (p. 10). Adapted from Roy et al. [11].
- RCA correctness 26.4%; mitigation correctness 25.87% (p. 10). I checked: RCA correct = 33+32+34 = 99 of 375 = 26.4%. Mitigation correct = 20+28+49 = 97 of 375 = 25.87%. Consistent.
- Fig. 4 (p. 10): GPT predicts "backend service, API, or database" for a file-upload outage that was really a Global Service Load Balancer config change, yet still scores high. Their explanation: lexical metrics reward shared words ("file upload", "users"), and root causes follow an "A due to B" pattern where models copy A (the symptom, which is in the input) and miss B (the cause) (p. 10).

### V. Threats to validity

- Annotators are not the system owners; labels may be subjective; mitigated by two annotators plus consensus (p. 11).
- Public reports are incomplete; labels reflect "what engineers choose to document under operational and disclosure constraints" (p. 11).
- Metrics measure similarity, not correctness; future work: LLM-as-a-judge (p. 11).
- Contamination: reports are crawled from public web pages, so models may have seen them in pretraining. Their only argument against it is that "the relatively low performance ... suggests that their predictions are unlikely to be primarily driven by memorization" (p. 11). They admit "we cannot entirely rule out potential data contamination" (p. 11).
- Fixed set of models (p. 11).

### VI. Conclusions

- Restates contributions. Future work: fine-tuning, RAG, "agent-based reasoning", LLM-as-a-judge (p. 11).

### Appendix

- Not included in this PDF. Sections A1 (de-dup), A2 (keyword patterns), A3 (annotation detail), Tables VIII and IX (GPT-4.1 Top5 ICL, GPT-5.2 ICL) are said to be on GitHub [39] (p. 4, 5, 9). I did not read them.

## Tables and figures explained

- **Fig. 1 (p. 4), viewed as image.** The funnel: 9 systems -> 6 -> 5; reports 7,570 raw -> 6,247 after de-dup -> 964 after screening -> 950 final. Per system raw -> final: Atlassian 4,175 -> 429, Google Cloud 2,148 -> 176, GitHub 863 -> 144, Google Workspace 261 -> 81, Azure 123 -> 120. Meaning: screening throws away about 85% of de-duplicated reports (6,247 -> 964). The benchmark is the small slice of public reports that are detailed enough. Azure keeps almost all its reports because Azure publishes full post-incident reviews. So the dataset is biased toward incidents that companies chose to explain in depth.
- **Fig. 2 (p. 5).** A Gmail example. The "Reference root cause" text repeats the impact sentences word for word ("some customers experienced delays in receiving email. A subset of inbound emails ... rejected"). So part of the gold root cause is symptom text that is also in the input. That alone gives free lexical overlap to any model that echoes the input. The real cause is only "a configuration change ... adversely affected how Gmail manages traffic", which is vague.
- **Table I (p. 6), viewed as image.** Field coverage per system. Azure and GitHub have 0 "Impact" fields, so for them the input is title + summary only. Azure has only 20 "Updates". Mitigation is missing for many Google Cloud (148 of 176) and Atlassian (355 of 429) reports. Sums check: titles 950, root causes 911, mitigations 832 (p. 5-6).
- **Fig. 3 (p. 6), viewed as image.** Pipeline: dataset -> (title, summary, impact) -> summarisation -> preprocessing -> closed/open LLMs -> word-overlap and BERTScore reports. No ground-truth correctness step in the automated loop.
- **Table II, RCA (p. 8), viewed as image.** BLEU-4@Top1 is 0 to 3.08 (on a 0-100 scale). ROUGE-L@Top1 8.2 to 16.52. METEOR@Top1 8.33 to 22.93. BERTScore@Top1 77.45 to 82.02. What this means: all models are within about 4-5 BERTScore points of each other, from an 8B Ministral to GPT-5.2. BERTScore for any two English sentences on the same topic is already high (often near 80 without rescaling), so these gaps are small and no significance test or variance is reported. Ranking models from this table is weak. GPT-5.2 is below GPT-4.1 on almost every cell, which is surprising and not discussed.
- **Problems in Table II I found:** (1) Top5 is defined as the best of the top 5 (p. 7), so Top5 must be at least Top1. But BLEU-4 Top5 is lower than Top1 in many rows, e.g. GPT-5.2 Azure 1.57 vs 0.55, GPT-4.1 Azure 2.25 vs 1.74, Qwen3-30B-A3B Google Cloud 2.00 vs 0.71 (p. 8). Same in Table III, e.g. GPT-4.1 Azure 0.67 vs 0.25 (p. 9). This contradicts the definition. Possibly BLEU is computed at corpus level, but then Top5 "max per incident" is unclear. (2) Bold marks are wrong in places: Google Cloud ROUGE-L Top5 bolds Ministral 16.63 though GPT-4.1 has 18.46; Google Cloud METEOR Top1 bolds Qwen3-32B 18.30 though GPT-4.1 has 19.74 and Llama 19.63; Azure ROUGE-L Top5 bolds Llama 19.2 though GPT-4.1 has 19.48 (p. 8). So the text's "best on X" claims (p. 7) are partly built on wrong bolding.
- **Table III, mitigation (p. 9), viewed as image.** BLEU-4@Top1 0 to 0.86; many exact zeros. BERTScore@Top1 71.3 to 80.07. Qwen3-30B-A3B leads BERTScore on all five systems. 8B models are about 4-8 BERTScore points lower. Meaning: models produce generic "investigate, fix, communicate, post-mortem" steps (Fig. 4), and the metrics only weakly separate that from the right answer.
- **Table IV, ICL (p. 9), viewed as image.** GPT-4.1 Top1 with 5-shot ICL, only Azure, Google Cloud, GitHub. RCA BERTScore: Azure 82.42 (zero-shot 81.66, +0.76), Google Cloud 81.08 (81.02, +0.06), GitHub 80.86 (79.81, +1.05). Mitigation BERTScore: Azure 80.78 (78.38, +2.4), Google Cloud 79.61 (77.59, +2.0), GitHub 80.25 (76.88, +3.4). Meaning: gains under 1 point for RCA are noise-sized. Also the ICL numbers are on a 30% split while zero-shot numbers are on the full set, so the comparison is not on the same incidents. The text talks about Google Workspace and Atlassian ICL results (p. 8) that are not in Table IV (probably in the appendix).
- **Tables V and VI (p. 10), viewed as image.** Per model, 125 predictions each. RCA correct: DeepSeek-R1-Distill-Qwen-32B 33, Qwen3-32B 32, GPT-4.1 34. Almost all "correct" ones are "Imprecise" (only 1, 2, 4 Precise). Mitigation correct: 20, 28, 49; GPT-4.1 is clearly best here (39% vs 16-22%). Incorrect RCA is spread across Hallucination (22-36), Reasoning Error (20-31), Other (28-38). Meaning: only about 1 in 4 answers is right, and fewer than 1 in 30 is precise. The three RCA models are effectively tied (33/32/34), while the automatic metrics in Table II suggested GPT-4.1 was clearly ahead. The "Other (unknown error)" bucket is the largest or second-largest for RCA, so the taxonomy does not explain about 30% of failures.
- **Fig. 4 (p. 10), viewed as image.** Example of a wrong answer with high scores. Good evidence that BLEU/ROUGE/BERTScore reward echoing the symptom.

## Key findings to cite (with page numbers)

- 950 incident reports from 5 systems; 911 root causes and 832 mitigations (p. 5).
- Funnel 7,570 raw -> 950 final reports (Fig. 1, p. 4).
- Inter-annotator kappa 0.89-0.91 (Azure, Google Cloud, Google Workspace) and 0.63-0.64 (GitHub, Atlassian) for Summary/Root Cause/Mitigation (p. 5).
- Manually judged RCA correctness 26.4% and mitigation correctness 25.87% across GPT-4.1, Qwen3-32B, DeepSeek-R1-Distill-Qwen-32B (p. 10).
- Among correct RCA answers, only 1-4 per model (of 125) were "Precise" (Table V, p. 10).
- GitHub hardest: BLEU-4@Top1 below 1.3 for every model on RCA (p. 7).
- ICL gives small, inconsistent RCA gains and larger mitigation gains for GPT-4.1 (Table IV, p. 9).
- Authors cannot rule out pretraining contamination of the public reports (p. 11).

## Quotable sentences

> "Existing work relies exclusively on private data, which is not publicly shared due to confidentiality and privacy constraints." (p. 1)

> "A prediction can achieve a high similarity score while misidentifying the underlying root cause and actual mitigation steps." (p. 7)

> "Models tend to reproduce A, which is usually mentioned in the incident summary, while failing to identify B." (p. 10)

> "as the incident reports are crawled from public web pages, there could be a chance that some evaluated LLMs may have seen the same or similar reports during pretraining." (p. 11)

> "we cannot entirely rule out potential data contamination, as the pretraining data of the LLMs are not fully disclosed." (p. 11)

## Methodology weaknesses and things glossed over

- **Contamination is argued away, not tested.** The reports are public status-page posts from 2022 and similar, well before the training cutoffs of GPT-4.1, GPT-5.2 and Qwen3. Their defence is "low scores, so no memorisation" (p. 11). That is weak: the scores are lexical/BERTScore, which do not measure recall of the cause well, and models can partly recall a famous outage without reproducing its wording. No cutoff-date split (incidents before vs after each model's cutoff), no verbatim-completion probe, no canary test. This is the main threat for any benchmark built from public incident reports.
- **Metrics do not measure the task.** Their own manual study shows about 26% correctness while BERTScore stays near 80 for every model (p. 8-10). Yet all four RQ1-RQ3 conclusions rest on these metrics. The ICL conclusions in particular are drawn from sub-1-point BERTScore changes.
- **No variance, no significance tests.** 10 samples per incident exist (p. 7) but no standard deviation or confidence interval is reported. Model ranking claims are made from small differences.
- **Table inconsistencies.** Top5 below Top1 for BLEU-4 in many rows (Tables II and III), against the stated definition (p. 7). Wrong bolding in Table II (p. 8). "700 predictions" vs 375 + 375 = 750 (p. 9). Text mentions ICL results for Google Workspace and Atlassian that Table IV does not show (p. 8-9).
- **"Confidence scores" for Top1 ranking undefined** (p. 7). Many API models do not return sequence probabilities in an easy way. Unclear how ranking was done, so Top1 may be close to a random sample.
- **GPT-4.1 is both the summariser and a model under test** (p. 6). Its own summary style may favour it. Not discussed.
- **Input is a GPT-4.1 summary, not the report.** So the benchmark really tests "RCA from a GPT-4.1 paraphrase of a sanitised summary". The summariser could also add or drop hints.
- **Leakage removal is manual and not audited.** No count of how many sentences were removed or a check of residual leakage. Fig. 2's gold root cause contains the impact text verbatim (p. 5), so overlap is partly free.
- **The task may be under-specified by design.** Input is a short symptom description with no telemetry. Many root causes ("a configuration change") cannot be deduced from symptoms at all. The paper does not estimate how many incidents are answerable in principle. Low scores may reflect missing information, not weak models.
- **Kappa on free text is not explained**, and 0.63 is called "strong" (p. 5).
- **ICL compared on different test sets** (30% split vs full set) and only for two closed models (p. 8-9).
- **ICL retrieval "with OpenAI's GPT-OSS"** (p. 8) is odd; GPT-OSS is a generative model, not an embedding model. How similarity was computed is unclear.
- **De-duplication is per system only.** Fig. 4's incident affects both Google Cloud and Google Workspace (p. 10), so the same incident may appear in two subsets. For ICL, near-duplicate incidents in the 70% pool would also leak answers into the 30% split. Not checked.
- **Qualitative labels by whom?** Annotator count and agreement for Tables V-VI are not reported (p. 9-10).
- **No cost, latency or token numbers** for any model.
- **"Hallucination" appears both as a correct and an incorrect category** (p. 10), which is confusing.
- **No agent, no tools.** The paper calls the area "RCA", but the setup is single-shot text generation. "Agent-based reasoning" is only future work (p. 11).

## Open questions the paper leaves

- How much of the score is memorisation? A before/after cutoff split would answer it. Our work: yes, partly. Our traces are private and freshly collected, so they cannot be in any pretraining set. We can state this as a design property.
- What fraction of incidents is answerable from the input at all? Our work: our faults are injected, so every case has a known, observable cause in the trace. We can measure answerability.
- Would an LLM judge or a structured label (category of cause) agree with the manual correctness? Our work: we avoid free-text scoring by having a verdict line per blueprint and an exact label per run. That is a cleaner answer to "is the root cause right".
- Does tool use or agent investigation help over one-shot text? Our work: yes, directly. Our agent reads kernel traces through tools; we have correct / wrong / no blueprint conditions.
- Does structured expert knowledge (runbooks) help more than ICL examples? Our work: our blueprints are structured expert procedures; the "no blueprint vs blueprint" comparison is close to their "zero-shot vs ICL" comparison but with procedures instead of past incidents.

## How we can use it

- **Related-work sentence (draft):** "A separate line of work predicts root causes from incident reports written by engineers (Ahmed et al., 2023; Tran et al., 2026). CloudIR-Bench releases 950 public post-incident reports and finds that LLMs reach about 26% manually judged correctness, while text-similarity scores stay high (Tran et al., 2026). These reports describe symptoms in prose; they give the model no system data to inspect. Our agent works from raw kernel traces instead, and each run has an injected, known cause."
- **Method to borrow:**
  - Their failure taxonomy (Precise / Imprecise / Hallucination / Reasoning Error / Insufficient Evidence) is a good template for labelling our agent's wrong answers, especially for wrong-blueprint runs. Report counts per category per condition.
  - Their Fig. 4 lesson: the model repeats the symptom (A) and misses the cause (B). We should check that our scoring cannot be satisfied by restating the symptom (e.g. "high latency in catalogue") without the mechanism.
  - Keep a separate manual correctness check on a sample even if our main score is automatic, and report agreement.
- **Compare with our results:** Not on the same task. Do not put their 26% next to our accuracy as if comparable: their input is a prose summary with no data; ours is a full trace with an exact label and a fixed set of problem types. Better to use them as the contrast: free-text scoring vs label scoring.
- **Weakness or reviewer comment of ours it helps fix:**
  - Contamination threat: a reviewer may ask "could the LLM just know the answer?". Our reply: traces are private and newly collected; problem names are not in the trace. But note that our 79 problem types are textbook performance problems (CPU cap, lock contention, fd exhaustion), so the model knows the *categories* from training. Contamination of the category prior is possible even if the data is clean. A reviewer could say the blueprint list hands the model a closed label set. Be ready with the no-blueprint and selector conditions as the answer.
  - Metric validity: they show text-similarity metrics overrate wrong answers. We should state we do not use BLEU/ROUGE/BERTScore and why.
  - Held-out data: their ICL pool vs test split is per system with no near-duplicate check. Our frozen dev/test protocol should explicitly say how we stop near-duplicate runs (same problem, same environment, same intensity) from crossing the split, or a reviewer will raise the same issue against us.
  - Repeats: they sample 10 outputs but report no variance. We should report variance over agent repeats; this is a cheap way to look stronger than this benchmark.
  - Cost: they report none. Our cost evaluation is a plus.
  - Expert knowledge: they encode no expert knowledge except past incidents as ICL examples. Our blueprints are the structured version (mechanism, signal, decision rule, procedure). This is a clean point of difference.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Weak, mostly as a contrast. The paper uses no telemetry at all; it explicitly frames incident reports as "a fundamentally different input modality" from logs, metrics and traces (p. 2). No kernel data, no performance measurements, no agent. It is useful for us in three ways: (1) as the public-text, contamination-prone counterpoint to our private kernel-trace data; (2) as evidence that free-text similarity metrics overrate RCA answers, which supports our label-and-verdict scoring; (3) as evidence that one-shot LLMs without system data reach only about one in four correct root causes, which motivates giving the agent tools over real trace data.

## To verify

- Publication venue (none printed; arXiv only as of v1, 21 Oct 2026).
- Collection period of the incident reports (not stated in the PDF; check repo).
- Appendix A1-A3 and Tables VIII-IX (only on GitHub, not read).
- How Top1 "confidence" ranking was computed, and why BLEU-4 Top5 < Top1 in many rows (ask or check code).
- Whether BERTScore was rescaled with baseline (affects how to read the ~80 values).
- What exactly "OpenAI's GPT-OSS" was used for in ICL retrieval.

## Terms

- Incident report (post-incident review / postmortem): a document engineers write after an outage that describes what happened, why, and how it was fixed.
- Mitigation: the action taken to stop the damage of an incident, like rolling back a change, which may differ from fixing the root cause.
- BLEU-4: a score from 0 to 100 that counts how many 1- to 4-word sequences in the generated text also appear in the reference text.
- ROUGE-L: a score based on the longest sequence of words that appears in the same order in both the generated and reference text.
- METEOR: a word-overlap score that also counts word stems and synonyms as matches.
- BERTScore: a score that compares the meaning of two texts using word embeddings from a BERT model; unrelated sentences on the same topic can still score high.
- Top1 / Top5 score: Top1 scores the model's first-ranked answer; Top5 takes the best of its first five answers, so it is an optimistic upper bound.
- In-context learning (ICL): putting a few solved examples in the prompt so the model copies the pattern, without changing its weights.
- Cohen's kappa: a number from -1 to 1 that measures how much two annotators agree beyond what chance would give.
- Data contamination: when test examples (or close copies) were in the model's training data, so a good score may come from memory, not reasoning.
- LLM-as-a-judge: using an LLM to grade another model's answers instead of a fixed metric or a human.
- Mixture-of-Experts (MoE): a model design where only a few sub-networks are active for each token, e.g. 3B active parameters out of 30B total.
- Information leakage (in this paper): sentences in the input that already reveal the root cause or the fix.
