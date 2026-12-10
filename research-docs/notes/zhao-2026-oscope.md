# OScope: LLM failure diagnosis for operating systems with mined TSGs and SOP templates

Page convention: "p. X" is the PDF page (1 to 12). The printed proceedings page is in brackets, e.g. p. 8 [53]. The PDF page 1 is printed page 46.

## Citation

- **APA:** Zhao, Y., Zhang, S., Sun, Y., Gu, W., Sun, Y., Wang, L., Shi, L., Huang, C., Yang, G., Zhang, L., & Pei, D. (2026). When LLMs listen to experts: Accurate failure diagnosis in operating systems. In *2026 IEEE/ACM 48th International Conference on Software Engineering: Software Engineering in Practice (ICSE-SEIP '26)* (pp. 46–57). ACM. https://doi.org/10.1145/3786583.3786852
- **In-text:** (Zhao et al., 2026)
- **PDF:** `research-docs/papers/round1/Zhao_2026_OScope.pdf`
- **Version:** Published (ACM, CC BY 4.0). Page numbers 46 to 57 are printed on the pages (p. 1 [46] to p. 12 [57]).
- **Cite key:** zhao2026oscope

```bibtex
@inproceedings{zhao2026oscope,
  author    = {Zhao, Yongxin and Zhang, Shenglin and Sun, Yuxin and Gu, Wenwei and Sun, Yongqian and Wang, Luping and Shi, Li and Huang, Cheng and Yang, Guodong and Zhang, Liping and Pei, Dan},
  title     = {When LLMs Listen to Experts: Accurate Failure Diagnosis in Operating Systems},
  booktitle = {2026 IEEE/ACM 48th International Conference on Software Engineering: Software Engineering in Practice (ICSE-SEIP '26)},
  year      = {2026},
  pages     = {46--57},
  publisher = {ACM},
  address   = {New York, NY, USA},
  doi       = {10.1145/3786583.3786852}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest published work to ours. It uses expert-written procedures (SOPs with branching "check X -> Root Cause A") plus mined troubleshooting guides (TSGs) to steer an LLM in diagnosing Linux OS failures, in an industry setting, at ICSE-SEIP. A reviewer will ask "how is a blueprint different from an OScope SOP?". We must cite it in related work and in the method section, and answer that question head-on: our procedures are executable tools over raw kernel event traces with a verdict line, we test correct / wrong / no blueprint, we have a selector, and we have a held-out test set. OScope has none of these.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + industry experience (SEIP track) |
| Data source | Production failure tickets at a large cloud/e-commerce company. Per failure: metrics, logs and stack traces from the company's monitoring platform, 3 h before the alert (p. 5 [50]) |
| Scope (country, system, domain) | Linux OS failures on standard distributions and the company's own Linux variant (p. 7 [52]) |
| Period | Not stated for the 101 eval cases. Deployment trial: "over three months" (p. 9 [54]) |
| Sample size (N, unit) | 101 labelled failure cases for RQ1/RQ2 (p. 7 [52]); 157 historical cases for the knowledge base (p. 5 [50]); 20 cases for the motivation retrieval study (p. 4 [49]); 30 cases for the user study (p. 9 [54]); 67 failures in deployment (p. 9 [54]) |
| Main method | Fine-tuned "Knowledge Aligner" LLM rewrites anomaly features into a standard symptom text -> BGE vector retrieval of historical TSGs -> "Diagnosis Analyst" LLM writes a report using SOP-template CoT prompts -> "Report Validator" checks each report step against retrieved SOP documents and rewrites it -> engineer can chat with it |
| Evaluation (metric, baseline) | AC@3, AC@5, Avg@5 for root cause; baselines ReAct and CoT (both given retrieved TSGs); 3 open 8B models; ablation of two components; 3-expert Likert rating of 30 reports |
| Main finding (one line, with number) | AC@5 = 0.901 with Qwen3-8B vs 0.703 for ReAct (about 20 points higher) (p. 8 [53], Table 3) |

## Section-by-section notes

### Abstract (p. 1 [46])

- OScope is an "automated, explainable failure diagnosis framework powered by LLMs" for OSes.
- Three ideas: use historical failure cases to improve the retrieval of troubleshooting guides; structure the diagnosis with SOP templates and check each step against SOP documents; let on-call engineers (OCEs) interact with the report.
- Headline: AC@5 of 90% on a real OS failure dataset from the company, "significantly outperforming baseline methods". Reports got positive feedback from OCEs. Deployed in production.

### 1. Introduction (p. 1–2 [46–47])

- Motivation: mean time to diagnosis of OS failures in their tickets is about two hours; complex cases take days (p. 2 [47]).
- Earlier automated RCA (metrics, logs, multimodal; mostly microservices) gives a label or root cause but no transparent process, so engineers do not trust it (p. 2 [47]).
- Three challenges (p. 2 [47]):
  1. LLMs lack troubleshooting knowledge. TSGs exist but are written by many engineers in different words, so normal retrieval fails.
  2. LLM answers are unreliable and not actionable. Same symptom can come from different root causes; general LLMs lack domain knowledge.
  3. Poor engineer-LLM interaction. Reports are too long or unclear.
- Their three fixes map 1:1 to the challenges: supervised fine-tuning for symptom alignment + TSG retrieval; SOP templates + chunk-wise SOP validation; OCE-LLM-in-the-loop (p. 2 [47]).
- Claims: AC@5 90%, "20% improvement over the best-performing baseline"; three-month deployment in three teams (p. 2 [47]).

### 2. Preliminaries (p. 2–3 [47–48])

2.1 Multimodal observability data. Three modalities only: metrics, logs, stack traces (Fig. 1, p. 3 [48]).
- Metrics: time series of resource use, workload, and "kernel-level activities". Warns that normal behaviour (cache eviction) can look anomalous (p. 3 [48]).
- Logs: semi-structured text; templates + variables. The Fig. 1 example is an `mce: [Hardware Error]` kernel message, so kernel logs (dmesg-like) are included (p. 3 [48]).
- Stack traces: "Stack traces (aka call stacks) utilized for CPU profiling" (p. 3 [48]). So these are sampled call stacks, like `perf` / flame graph data, not event traces. They say stack traces help for kernel panics, segfaults, deadlocks, but "are limited in their ability to convey temporal trends in resource consumption" (p. 3 [48]).
- What is NOT here: no kernel event tracing (no scheduler events, syscalls, block I/O events), no eBPF, no LTTng/ftrace, no distributed (request) traces. The word "trace" means stack samples.

2.2 Manual failure diagnosis (Fig. 2, p. 3 [48]). Alert -> collect metrics/logs/stacks -> extract anomalous features -> similarity search in historical cases -> read TSGs -> RCA guided by SOPs -> mitigation. OScope automates exactly this workflow.

### 3. Motivation (p. 3–4 [48–49])

3.1 How to integrate domain knowledge?
- Engineers describe the same symptom differently, which breaks keyword and vector retrieval (p. 3 [48]).
- Empirical study: 20 sampled failure cases, each with an expert-validated ground-truth TSG (p. 4 [49]). Table 1: plain vector retrieval AC@1/3/5 = 0.2/0.4/0.75; with LLM semantic alignment first = 0.45/0.7/0.9 (p. 4 [49]). With 20 cases, one case = 5 points, so 0.75 -> 0.9 is 3 more cases.
- SOPs are "authored by domain experts or generated through automated tools" and use "branching logic" to guide step by step (p. 4 [49]).
- Fig. 3 shows an SOP (seen as image, p. 4 [49]). Structure: "Failure Symptoms" (CPU load rising + disk read IOPS rising) -> "Diagnostic Process" (1. check memory utilization and direct memory reclaim latency -> Root Cause A; 2. check IOWait -> Root Cause B; ...) -> "Root Causes" each with "Resolution Steps" (e.g. tune `/proc/sys/vm/min_free_kbytes`, OS-version-specific value X; Java memory guide).
- This is very close in spirit to our blueprint: symptom, checks, root cause, fix. Differences: no explicit thresholds, no tool, no "evidence and limits" section, checks are natural language for a human or LLM to read.
- Motivating example: an LLM gives advice for mainstream Linux kernel parameters that do not apply to the company's own OS variant (p. 4 [49]).

3.2 How to facilitate interaction? Multi-turn dialogue with kept history (p. 4 [49]). No data given here.

### 4. Approach (p. 4–7 [49–52])

4.1 Overview (Fig. 4, seen as image, p. 5 [50]). Three modules. Three LLM roles: Knowledge Aligner (separately fine-tuned model), Diagnosis Analyst and Report Validator (one shared model via prompting with retrieval) (p. 5 [50]). The Analyst attaches confidence scores and hyperlinks to evidence (p. 5 [50]).

4.2.1 Knowledge base construction (p. 5 [50]).
- Failure documents are split into cases; "all 157 cases" are standardized by three senior OCEs: two rewrite each symptom with "a predefined set of terminology rules", a third resolves disagreements.
- These (original, standardized) pairs plus an instruction become the fine-tuning set for the Knowledge Aligner. More samples are "synthesized using semantic similarity heuristics" (no detail on how many or how).
- The fine-tuned Aligner then rewrites "the broader corpus" of historical documents; outputs are embedded with BGE and stored in a vector database. Size of that broader corpus is not given.

4.2.2 Data collection and preprocessing (p. 5 [50]).
- On an alert: pull metrics, logs and stack traces from the unified monitoring platform by timestamp and machine IP, from 3 h before the alert to the alert.
- About 200 KB of data per case, deleted after analysis. Overhead: memory +0.25%, CPU +3% (p. 5 [50]). It is not said of what machine or how measured. Note: this is the cost of pulling and analysing, not of collecting telemetry (the platform already collects it).
- Metrics: min-max normalization and time alignment. Logs: Drain templates. Stacks: extract call hierarchy.

4.2.3 Feature extraction and retrieval (p. 5–6 [50–51]).
- Metrics: 3-sigma rule + trend direction (increasing/decreasing).
- Logs: embed templates, cluster by cosine similarity, features = centroid + count, Isolation Forest flags anomalous clusters.
- Stacks: frequency of leaf functions (top of stack, like a flame graph's widest leaves), plus counts of keywords such as `do_anonymous_page` (a kernel page-fault function) (p. 6 [51]). So stacks include kernel frames. This is the only kernel-internal signal in the paper.
- The Aligner turns the features into a short symptom summary; BGE embedding; top-K similar historical cases retrieved.
- Fig. 5 (seen as image, p. 6 [51]): two human symptom texts (s1, s2) and one JSON feature output (s3). Before alignment, similarity s1-s3 = 0.329, s2-s3 = 0.348; after alignment 0.919 and 0.899 (p. 6 [51]). Meaning: raw machine features and human text live in different "languages"; rewriting both into one style makes them match. This is one hand-picked example.

4.3 SOP-guided RCA (p. 6 [51]). Inspired by Retrieval Augmented Thoughts (RAT).
- 4.3.1: The Analyst gets the anomaly features (and the retrieved TSGs, per §4.1) and, with "CoT prompts derived from SOP templates", writes a chain of steps C1..CN = draft report.
- 4.3.2: The Report Validator goes step by step. For step Ci it builds a query from Ci plus the already-validated C1..Ci-1, retrieves SOPs, and rewrites Ci to match the SOP.
- SOP selection: only the SOP **titles** are embedded and indexed; the SOP content is the reference used to check the step (p. 6 [51]). So "which SOP applies" is decided by vector similarity between a draft reasoning step and an SOP title. There is no explicit selector, no confidence threshold, and no "no SOP fits" outcome described.
- Number of SOPs, who wrote them, how many are auto-generated: not reported.
- Fig. 6 (seen as image, p. 7 [52]): draft report says "high CPU load + high disk reads, use iotop/iostat". Validated report says root cause is memory above threshold -> aggressive direct memory reclaim -> threads in uninterruptible sleep -> higher load and disk delay; fix = set `min_free_kbytes` to X for this OS version. Red = corrections, orange = added information. This is the SOP of Fig. 3 pasted into the answer. Note: the validator can only push the answer toward the SOP that retrieval found. If retrieval picks the wrong SOP, it will "correct" a right draft into a wrong one; the paper does not test this.
- Fig. 7 and Fig. 8 give the two prompts (seen as image, p. 7 [52]): (7) make a ≤20-word fact-check query from the step; (8) "Technical Knowledge Editor": rewrite the draft to match the SOP source text if wrong, add missing steps if incomplete, return unchanged if consistent.

4.4 OCE-LLM-in-the-loop (p. 6–7 [51–52]). Confidence score per inference, hyperlinks to sources, dialogue history per session, shared knowledge base of TSGs and SOPs. No evaluation of this module.

### 5. Evaluation (p. 7–9 [52–54])

RQ1 effectiveness, RQ2 ablation, RQ3 usefulness to OCEs (p. 7 [52]).

5.1.1 Dataset (p. 7 [52]). 101 production failure cases on Linux (standard + company variant). Root causes labelled by experienced OCEs. No list of failure types, no class counts, no split between crash vs performance failures. The text calls them "typical issues within the OS". In §6.4.2 each case was "independently reviewed by at least three experts" (p. 10 [55]).

5.1.2 Metrics (p. 7 [52]). AC@k = share of cases where the true root cause is in the top k outputs. Avg@k = mean of AC@1..AC@k. How a free-text report becomes a ranked top-5 list, and how a generated root cause is judged equal to the label (exact class? human judge? LLM judge?), is not explained. Usability: 5-point Likert for readability and usefulness, three experts, method from LogPrompt (Table 2, p. 8 [53]).

5.1.3 Baselines (p. 7 [52]). They exclude AIOps methods that need failure-free data, and say LLM RCA methods for other domains are not open source or not transferable. So baselines are only ReAct and CoT, both given retrieved historical TSGs (like COCA). No SOP-based baseline (Flow-of-Action and RCACopilot are cited in related work but not compared). ReAct's tools/environment are not described.

5.1.4 Implementation (p. 7 [52]). 4x NVIDIA H20, PyTorch 2.7.1, CUDA 12.1, LoRA rank 8, alpha 16, dropout 0.05. Which base model the Aligner uses in the experiments is not stated; §6.1 says "lightweight LLM (7B)".

5.2 RQ1 (Table 3, p. 8 [53]). See tables section. They say CoT does fine only on simple/common failures; ReAct suffers "prompt bias and hallucinations" without domain knowledge (p. 8 [53]). These are claims; no error analysis by failure type is shown.

5.3 RQ2 ablation (Table 4, Fig. 9, p. 8 [53]). Removing the Aligner or the Validator lowers scores. Fig. 9 case: memory leak; without Aligner the top similarities go to CPU cases (0.65, 0.72) over memory cases (0.54, 0.54); with Aligner memory cases score 0.82, 0.82, CPU 0.61, 0.58, network 0.32 (seen as image, p. 8 [53]).

5.4 RQ3 (Table 5, p. 9 [54]). Three company experts rate 30 random cases. Readability mean 4.14, usefulness 3.84.

### 6. Discussion (p. 9–10 [54–55])

6.1 Deployment (p. 9 [54]). Deployed in the company's O&M system for three teams. Over three months it "successfully diagnosed 67 OS failures". Average 1.5 min per diagnosis vs 112 min for OCEs. The Aligner fine-tune with a 7B model takes under 10 min for 1,000 instructions. In deployment the Analyst and Validator are called via API (a hosted, probably larger model; which one is not said). Footnote compares with RCACopilot's 653 incidents over one year (p. 9 [54]).

6.2 Case study (Fig. 10, seen as image, p. 9–10 [54–55]). Engineer sees disk usage rising on machine A, gives IP + timestamp. OScope finds rising memory metrics and many memory-allocation calls in stacks; retrieves TSGs such as "iLogtail memory leaks cause exceptions" and "memory allocation failure due to high number of Java threads". The engineer pushes back ("memory utilization has not exceeded the threshold"); the Analyst then points to rising "memory recovery time"; the engineer finds the memory leak. So the final diagnosis came from human + LLM together. Note the symptom (disk usage up) and root cause (memory leak) are in different resources.

6.3 Generalizability and scalability (p. 9 [54]).
- Generalizability claim rests on "broad spectrum of business scenarios" in one company. No other company, no public system.
- Robustness: says OScope "retains core diagnostic capabilities even without specific data modalities". No numbers support this; no modality ablation is reported.
- Flexibility: modular, Aligner reusable, works with stronger LLMs.

6.4 Threats to validity (p. 9–10 [54–55]).
- Internal: three independent runs for OScope and all baselines (p. 9 [54]); but tables show one number, no spread. Baselines followed original code, checked by two authors. Diagnosis is hard when no anomaly is observable. Prompts are hand-made; future work: automatic prompt optimization.
- External: labels from the Infrastructure and Stability Engineering team; at least three experts per case; dataset to grow (p. 10 [55]).

### 7. Related work (p. 10 [55])

- Traditional: metric-based, log-based, trace-based (here "trace" = microservice traces or stack traces for crashes), multimodal. Claim: none give explainable reasoning "within the OS context".
- LLM-based: ReAct agents (RCAgent etc.), mABC, RCACopilot, Flow-of-Action (SOP-guided), L4, ScalaLog, AutoFL, LasRCA. Claim: limited domain knowledge integration and no interaction.
- No mention of any kernel event tracing work (LTTng, ftrace, eBPF), except one citation of a tracer survey [5] used only to justify stack traces (p. 5 [50]).

### 8. Conclusion (p. 10–11 [55–56])

Restates: feature extraction + semantic alignment for TSG retrieval, SOP templates + chunk-wise SOP retrieval for correction, HITL reports. Evaluated on 101 failures; deployed in one O&M system. No future work beyond prompt optimization and a larger dataset.

### References and acknowledgments (p. 11–12 [56–57])

Funding: NSFC grants. 55 references. Useful to follow: Flow-of-Action [27] (SOP multi-agent RCA, WWW'25), RCACopilot [2], RAT [33], COCA [21], LogPrompt [24] (Likert/HIP method), Jiang et al. FSE'20 TSG recommendation [13], OpenRCA [39].

## Tables and figures explained

All figures and tables were viewed as page images (pages 3 to 10).

- **Table 1 (p. 4 [49]) retrieval, 20 cases.** Vector retrieval AC@1/3/5 = 0.20/0.40/0.75; with alignment 0.45/0.70/0.90. Effect: top-1 hit rate more than doubles (4 -> 9 cases out of 20). Small sample; one case = 5 points. Note: this table measures TSG retrieval, not final root cause. The abstract's "AC@5 of 90%" is the RCA number from Table 3 (0.901), which by coincidence equals this retrieval number.
- **Table 3 (p. 8 [53]) RCA, 101 cases.** Qwen3-8B: OScope 0.713/0.901/0.683 (AC@3/AC@5/Avg@5); ReAct 0.564/0.703/0.549; CoT 0.515/0.594/0.463. InternLM3-8B: OScope 0.683/0.861/0.618; ReAct 0.426/0.634/0.434; CoT 0.228/0.544/0.269. Llama3.1-8B: OScope 0.663/0.861/0.626; ReAct 0.287/0.574/0.349; CoT 0.297/0.505/0.255.
  - Meaning: with Qwen3-8B, the true cause is in OScope's top 5 for about 91 of 101 cases, vs about 71 for ReAct. That is +20 percentage points (absolute). The gap is bigger with weaker models (Llama: +29 points AC@5, +38 points AC@3), so the SOP/TSG scaffolding matters more when the model is weaker.
  - The text says Avg@5 0.683 is a "13% relative improvement compared to the second-best method" (p. 8 [53]). But 0.683 vs 0.549 is +0.134 absolute, which is +24% relative. So "13%" is percentage points, mislabelled as relative.
  - AC@1 is not reported in Table 3, though it is in Table 1. For an engineer the top-1 answer matters most. We cannot tell how often the first answer is right.
  - All numbers are single values; the three runs (p. 9 [54]) have no reported variance.
- **Table 4 (p. 8 [53]) ablation, Qwen3-8B.** Full 0.713/0.901/0.683; without Aligner 0.406/0.732/0.465; without Validator 0.525/0.782/0.525. Meaning: removing the Aligner costs 31 points at AC@3 and 17 at AC@5; removing the SOP Validator costs 19 at AC@3 and 12 at AC@5. Without the Aligner, OScope at AC@3 (0.406) is below ReAct (0.564). So most of the win is the retrieval of the right past case, not the SOPs. The SOP template in the first draft is never removed, so the pure value of SOPs is not isolated.
- **Table 5 (p. 9 [54]) expert ratings, 30 cases.** Readability means 4.13/4.03/4.27 (avg 4.14), HIP 87.78%; usefulness 3.83/3.77/3.93 (avg 3.84), HIP 75.56%. HIP = share of ratings ≥4. Meaning: about one in four reports was rated 3 or lower for usefulness. No baseline reports were rated, so we cannot say OScope reports are better than ReAct reports. No inter-rater agreement given; raters were from the company and likely knew which system made the report.
- **Table 2 (p. 8 [53])** is the Likert rubric only.
- **Fig. 3 (p. 4 [49])** SOP example; **Fig. 4 (p. 5 [50])** architecture; **Fig. 5 (p. 6 [51])** similarity before/after alignment (0.329 -> 0.919 etc.); **Fig. 6 (p. 7 [52])** draft vs SOP-corrected report; **Figs. 7–8 (p. 7 [52])** prompts; **Fig. 9 (p. 8 [53])** retrieval heatmap for one memory-leak case; **Fig. 10 (p. 10 [55])** deployment case. Figs. 5, 6, 9, 10 are single hand-picked examples, not aggregate results.

## Key findings to cite (with page numbers)

- OScope AC@5 = 0.901 vs ReAct 0.703 and CoT 0.594 with Qwen3-8B on 101 production OS failures (p. 8 [53], Table 3).
- OScope stays ahead on two other 8B models: AC@5 0.861 (InternLM3-8B, Llama3.1-8B) vs ReAct 0.634 / 0.574 (p. 8 [53]).
- Removing the SOP Report Validator drops AC@5 from 0.901 to 0.782; removing the Knowledge Aligner drops it to 0.732 (p. 8 [53], Table 4).
- LLM-based symptom alignment raises TSG retrieval AC@1 from 0.2 to 0.45 on 20 cases (p. 4 [49], Table 1).
- Data per case: metrics, logs, stack traces from 3 h before the alert, about 200 KB (p. 5 [50]).
- Knowledge base built from 157 historical cases standardized by three senior OCEs (p. 5 [50]).
- Expert ratings on 30 reports: readability 4.14/5, usefulness 3.84/5 (p. 9 [54], Table 5).
- Deployment: 67 OS failures in three months across three teams; 1.5 min per diagnosis vs 112 min for engineers (p. 9 [54]).
- Mean time to diagnosis in their tickets is about two hours (p. 2 [47]).

## Quotable sentences

> "Stack traces (aka call stacks) utilized for CPU profiling offer a hierarchical view of function call sequences" (p. 3 [48])

> "Nonetheless, stack traces are limited in their ability to convey temporal trends in resource consumption, which are often critical for detecting performance degradation." (p. 3 [48])

> "When diagnosing failures that present with similar symptoms, SOPs employ branching logic to guide engineers through step-by-step procedures that help identify the underlying cause." (p. 4 [49])

> "The domain structured reasoning capability is largely lacking in most LLMs." (p. 4 [49])

> "For the retrieval process, the titles of the SOP documents are encoded into vector representations and indexed within a vector database to facilitate efficient semantic retrieval." (p. 6 [51])

> "accurate diagnosis remains challenging when observable anomalies are absent, or all data sources are unavailable" (p. 10 [55])

## Methodology weaknesses and things glossed over

- **"OS failure" is never defined.** No taxonomy, no counts per type. Examples are all performance/resource problems (CPU load + disk IOPS, memory reclaim, memory leak, disk usage), but §2.1.3 also names kernel panics, segfaults, deadlocks. We cannot tell the mix. This matters because AC@5 on a few frequent classes is much easier than on many rare ones.
- **No train/test separation is described.** 157 historical cases form the knowledge base and the fine-tuning data; 101 cases are evaluated. It is not said whether the 101 are disjoint from the 157, or from the "broader corpus" that is indexed. If an evaluated case (or its twin) is in the TSG base, retrieval can just return its own answer. This is a possible leakage the paper does not address.
- **How AC@k is computed from a free-text report is not explained.** Who decides a match, and how the top-k list is produced, is missing.
- **No AC@1 in the main table.** Only AC@3/5 and Avg@5, which are kinder metrics.
- **"13% relative improvement" is wrong**: 0.683 vs 0.549 is 13.4 points absolute, 24% relative (p. 8 [53]).
- **Variance is hidden.** Three runs claimed (p. 9 [54]) but only one number per cell. No significance test.
- **Weak baselines.** Only generic CoT and ReAct with TSG retrieval. No SOP-based competitor (Flow-of-Action, RCACopilot), no "LLM given all SOPs" baseline, no non-LLM RCA method. ReAct's tool set is not described.
- **SOP corpus is a black box.** Number of SOPs, authorship, how many are auto-generated, coverage of the 101 cases: none reported. We do not know if every test case had a matching SOP.
- **SOP selection by title embedding** is not evaluated on its own (no SOP retrieval accuracy), and there is no wrong-SOP or no-SOP experiment. The Validator prompt tells the LLM to rewrite toward the SOP, so a wrong SOP should make things worse; this risk is untested.
- **Modality claims without data.** §6.3.2 says OScope works with any single modality; no modality ablation is shown. The contribution of stack traces vs metrics vs logs is unknown.
- **Usability study is weak.** 30 cases, three in-house raters, not blind, no baseline reports rated, no agreement statistic.
- **Deployment numbers are soft.** "Successfully diagnosed 67" has no accuracy definition; 1.5 min vs 112 min compares machine time with full human time (which includes data gathering, meetings, fixing). In the Fig. 10 case the engineer had to correct the LLM.
- **Model mismatch.** Experiments use local 8B models; deployment uses an unnamed API model for Analyst/Validator. Results may not transfer either way.
- **Overhead number (+0.25% memory, +3% CPU) has no setup**: which machine, measured how.
- **No data, code, SOPs or prompts released** beyond Figs. 7–8; not reproducible outside the company.

## Open questions the paper leaves

- How does SOP-guided diagnosis behave when the retrieved SOP is wrong or when no SOP covers the failure? — Yes, our correct / wrong / no blueprint conditions answer this directly.
- How accurate is the SOP selection step on its own? — Yes, our selector evaluation measures exactly this.
- Do SOPs work for problems that metrics and stack samples cannot see (short stalls, lock waits, scheduling delays, I/O ordering)? — Yes, kernel event traces are our modality.
- Is the gain from SOPs or from retrieving a similar past case? Their ablation suggests mostly retrieval. — Partly: our blueprints have no case retrieval, so our gains are from the procedure + tools alone.
- Does the method hold on a held-out set and with repeats + variance? — Our frozen dev/test protocol addresses it.
- Can an executable check replace the LLM's free-text "check if X is abnormal"? — This is our core design (tool with verdict line).
- Would results hold with frontier models (not 8B)? — We can report both.

## How we can use it

- **Related-work sentence (draft):** "OScope (Zhao et al., 2026) guides an LLM with standard operating procedures and retrieved troubleshooting guides to diagnose Linux OS failures from metrics, logs and sampled stack traces in production. Its procedures are natural-language text that the LLM uses to rewrite its own report, and SOPs are chosen by vector similarity to SOP titles. Our blueprints instead pair each procedure with executable tools over raw kernel event traces that return a verdict, and we evaluate procedure choice, wrong-procedure and no-procedure conditions on a held-out test set."
- **Method to borrow:**
  - Their SOP layout (Symptoms -> Diagnostic Process with branches -> Root Causes -> Resolution Steps, Fig. 3, p. 4 [49]) is a good external check that our blueprint fields cover what practitioners write. We could add a short "resolution" field if we do not have one.
  - Chunk-wise checking of the agent's reasoning against the procedure (RAT-style, p. 6 [51]) could be a cheap guard in our agent: verify each claim against the blueprint's decision rule.
  - The Likert rubric of Table 2 (p. 8 [53]) and HIP metric if we do a small human rating of agent reports, but we should add blind rating, baseline reports and an agreement statistic.
  - Report AC@k style metrics alongside our accuracy so numbers are comparable.
- **Compare with our results:**
  - Their "w/o Report Validator" drop (0.901 -> 0.782 AC@5) is the nearest thing to our "no blueprint" condition. Our correct vs no blueprint gap can be put next to this +12 points, while noting their condition still keeps SOP templates in the first draft.
  - Their model spread (Llama 8B gains most from scaffolding) can be compared with our cross-model results if we run small models.
  - Their per-case cost is not reported; our cost analysis fills a gap.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer: "SOP-guided LLM RCA for OS failures already exists (OScope)." Answer: (1) modality: they never read kernel events; stack samples and metrics cannot show causes like wakeup latency or lock waits; (2) executable tools with a verdict line, not text the LLM paraphrases; (3) explicit selector, measured; (4) wrong-blueprint and no-blueprint tests; (5) held-out test set, repeats; (6) controlled labelled runs where ground truth is injected, not engineer-labelled tickets; (7) public dataset. PLAN.md ids: to verify (no PLAN.md read in this task).
  - Threat they raise against us: we are not in production at scale. Our anonymised industry case is the answer; be honest it is smaller than a 67-failure deployment.
  - Threat: they have human-rated usefulness; we may not. Consider a small expert rating.
  - Threat: their SOP retrieval needs no selector training; a reviewer may ask why we need a selector over 74 blueprints rather than embedding retrieval. A retrieval baseline (embed blueprint titles/symptoms, pick nearest) would answer this and would directly mirror OScope's selection step.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Strong link on agentic RCA with encoded expert knowledge for Linux performance problems. Weak link on kernel tracing: their only kernel-internal signal is sampled stack traces (leaf function counts and keywords like `do_anonymous_page`, p. 6 [51]) and kernel log lines (MCE example, p. 3 [48]). They say stack samples cannot show "temporal trends" (p. 3 [48]), which is the gap event tracing fills. Their own key example, direct memory reclaim putting threads into uninterruptible sleep and raising load (Fig. 6, p. 7 [52]), is something LTTng kernel events show directly (`mm_vmscan_direct_reclaim_begin/end`, `sched_switch` with prev_state D) instead of being inferred from load average and an SOP. That example is a good motivating case for our paper.

## To verify

- Exact booktitle string as it will appear in ACM DL (the PDF prints "2026 IEEE/ACM 48th International Conference on Software Engineering (ICSE-SEIP '26)" in the reference format, p. 1 [46]); confirm "Software Engineering in Practice" wording in the DL.
- Whether the 101 evaluation cases overlap the 157 knowledge-base cases (not stated in the paper).
- Which base model the Knowledge Aligner fine-tunes in the experiments (only "7B" in §6.1).
- PLAN.md reviewer-comment ids to link in "How we can use it".

## Terms

- OCE (on-call engineer): the engineer on duty who must respond to alerts and fix failures.
- TSG (troubleshooting guide): a written note from a past incident that describes symptoms and how it was fixed.
- SOP (standard operating procedure): an expert-written step-by-step diagnosis procedure, often with branches that lead to different root causes.
- AC@k: the share of cases where the true root cause appears in the method's top k answers.
- Avg@k: the average of AC@1 through AC@k, one number that rewards getting the answer high in the list.
- HIP: in Likert studies, the percentage of ratings that are 4 or higher out of 5.
- Knowledge Aligner: OScope's fine-tuned LLM that rewrites symptom descriptions into one standard wording so retrieval works.
- Report Validator: OScope's LLM step that checks each step of a draft diagnosis against a retrieved SOP and rewrites it.
- Retrieval Augmented Thoughts (RAT): a prompting method that retrieves documents for each reasoning step and revises that step before moving on.
- BGE: an open text-embedding model family used to turn text into vectors for similarity search.
- LoRA: a cheap fine-tuning method that trains small added weight matrices instead of the whole model.
- Drain: a fast log-parsing algorithm that groups log lines into templates.
- Isolation Forest: an anomaly detection method that flags points that are easy to separate from the rest with random splits.
- 3-sigma rule: flag a value as anomalous if it is more than three standard deviations from the mean.
- Direct memory reclaim: when a process that asks for memory must itself free pages first, so it blocks and waits.
- Uninterruptible sleep (D state): a Linux task state where the thread waits (often on I/O or memory) and cannot be woken by signals; it counts toward load average.
- `min_free_kbytes`: a Linux setting for how much memory the kernel keeps free; raising it starts background reclaim earlier.
- HITL (human-in-the-loop): a design where a person reviews and steers the automated output.
