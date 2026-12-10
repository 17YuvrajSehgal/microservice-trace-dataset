# TSGuard: user-centric multi-agent incident diagnosis for AI workloads (Azure)

## Citation

- **APA:** Yang, Y., Deng, Y., Xiong, Y., Li, B., Xu, H., & Cheng, P. (2026). TSGuard: Automated User-Centric Incident Diagnosis for AI Workloads in the Cloud. *Proceedings of the ACM on Software Engineering*, 3(FSE), Article FSE012, 24 pages. https://doi.org/10.1145/3797149
- **In-text:** (Yang et al., 2026)
- **PDF:** `research-docs/papers/round1/Yang_2026_TSGuard.pdf`
- **Version:** The PDF is the arXiv copy (arXiv:2506.01481v2, 7 May 2026, p. 1), but it carries the final PACMSE/FSE 2026 layout and page labels FSE012:1 to FSE012:24. Page numbers below are the PDF pages 1-24, which match FSE012:1-24. Received 2025-09-05, accepted 2025-12-22 (p. 24).
- **Cite key:** yang2026tsguard

```bibtex
@article{yang2026tsguard,
  author  = {Yang, Yitao and Deng, Yangtao and Xiong, Yifan and Li, Baochun and Xu, Hong and Cheng, Peng},
  title   = {TSGuard: Automated User-Centric Incident Diagnosis for AI Workloads in the Cloud},
  journal = {Proceedings of the ACM on Software Engineering},
  year    = {2026},
  volume  = {3},
  number  = {FSE},
  pages   = {FSE012:1--FSE012:24},
  doi     = {10.1145/3797149}
}
```

## Why it matters for our paper (2–4 lines)

TSGuard is the closest FSE-published example of "encode on-call expert knowledge, then let LLM agents run verification tools to confirm a hypothesis". It is a direct related-work and design comparison for our blueprints + selector. Its knowledge is a LLM-built taxonomy (6 / 28 / 97 nodes) with expert-assigned verification scripts per node, and the agent walks the tree by DFS. Our blueprints are richer per problem (mechanism, signal, decision rule as a tool), and our data are kernel traces, not ticket text. It also gives reviewers a template for questions about label quality, retrieval, and cost that we must answer.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool, evaluated on industrial data |
| Data source | Microsoft Azure production incident tickets from GPU clusters (descriptions, logs, OCE postmortem discussion, resolution steps) (p. 3, p. 12) |
| Scope (country, system, domain) | Cloud AI infrastructure (GPUs, NVLink, InfiniBand, CUDA, NCCL, PyTorch) at Microsoft Azure |
| Period | 2023-04 to 2024-03 (p. 3, p. 12) |
| Sample size (N, unit) | ~1,300 incidents for the motivation study (p. 3); 778 filtered tickets for the system; chronological split: earlier 75% for knowledge base, last 25% = 208 test tickets (p. 12) |
| Main method | Offline: LLM labels tickets into a triplet label, builds a vector incident DB, a hierarchical taxonomy (experts attach verification tools), and a text rulebase. Online: 3 tiered pipelines (quick retrieval, slow taxonomy DFS with planning/execution/reflection agents, deep exploration) (pp. 7-11) |
| Evaluation (metric, baseline) | Micro/Macro F1, precision, recall; verification time; LLM calls/tokens/USD. Baselines: RCACopilot, TGD (taxonomy only), DID-o1 (o1-preview direct), CVD (run all scripts, then one LLM call). 5 repeats (pp. 13-15) |
| Main finding (one line, with number) | Micro F1 0.854 and Macro F1 0.816 vs RCACopilot 0.656 / 0.380 (p. 14), with 63.4% less verification time than running all checks (304 s vs 830 s, p. 17) at $0.102 per incident (p. 18) |

## Section-by-section notes

### Abstract
- Today incidents are "provider-centric": users file tickets, the provider troubleshoots, which takes days (p. 1).
- TSGuard is a "user-centric multi-agent system" that diagnoses on the user side first (p. 1).
- Two ideas: mine historical on-call experience into knowledge bases offline; mimic expert diagnosis online with "structured reasoning and iterative trial-and-error" (p. 1).
- Claims +19.8% diagnostic accuracy over SOTA and 63.4% less verification time than sequential execution (p. 1).

### 1. Introduction
- Motivation number: Meta saw 466 job interruptions in a 54-day Llama 3.1 405B pre-training run, which they translate to over 2.12M H100 GPU hours and over $18M at Azure prices (p. 2). This is their own cost conversion of a cited number.
- Users here include internal first-party teams and external renters. Users lack hardware control and stack knowledge; providers cannot see task settings (p. 2).
- One-year Azure analysis: median time to mitigate (TTM) 52.5 hours, mean 83.0 hours (p. 2).
- Prior LLM incident work is mostly provider-side and "one-shot" description to root cause mapping, without intermediate reasoning or feedback (p. 2).
- AI workload root causes skew to hardware: GPU issues over 50% of incidents, with high recurrence. In contrast, over 60% of traditional cloud failures come from code and dependencies (citing Ghosh et al. 2022) (p. 2).
- Hardware faults need physical interaction and metrics to diagnose, which provider-side LLM systems do not use (p. 3).
- Two challenges: LLMs lack internal domain knowledge; symptoms alone are not enough, root cause needs verification evidence (p. 3).
- Headline: Micro F1 0.854, Macro F1 0.816, which they phrase as 19.8% and 43.6% better than RCACopilot (p. 3). Note: 0.854 vs 0.656 is a 19.8-point absolute gap; 0.816 vs 0.380 is a 43.6-point gap. So these "%" are percentage points of F1, not relative improvement (relative would be ~30% and ~115%).

### 2. Background and Motivation
**2.1 AI workload incidents in the wild (pp. 3-5)**
- ~1,300 incidents from production GPU clusters, 2023-04 to 2024-03 (p. 3).
- Root cause split (Fig. 2, p. 4): GPU 52.47%, System Software 27.79%, User 8.83%, Networking 8.18%, Framework 1.17%, Others 1.30%. Inside GPU: ECC error 34.90%, missing GPU 19.31%, GPU execution error 14.60%, NVLink failure 4.95%, PCIe underperformance 4.95%, power error 3.47%, others 17.82%.
- Recurrence rate = incidents in a category / distinct fault types in it (p. 4). GPU 8.78, networking 3.15, system software 2.34, user apps 1.86, framework 1.12, other 1.11 (Table 1, p. 5). Meaning: each distinct GPU fault type shows up almost 9 times per year. This is why retrieval of past cases can work for GPU issues.
- Symptoms are weak indicators: many-to-many symptom to cause relation (p. 4). Example: CUDA "invalid device ordinal" plus Xid 119 in kern.log, CPU and NIC drops; reboot helped briefly; true cause was a CUDA driver version mismatch between Docker image and VM (pp. 4-5).

**2.2 Limitations of current workflow (pp. 5-6)**
- OCEs reproduce issues with NCCL tests and perftests, read logs, check hardware counters (p. 5).
- L1 reporting quality: 10 random incidents per root cause, cosine-similarity clustering of descriptions gives 4.8 to 7.6 semantically distinct descriptions per 10 incidents (Table 2, p. 5): ECC 5.6, NVLink 5.2, IB networking 7.6, illegal memory access 4.8. Meaning: the same cause is described in very different ways, so text retrieval is fragile. The sample is tiny (10 per category) and the clustering threshold is not given.
- L2 hidden cost of user mistakes: provider does full troubleshooting even for user errors (p. 5).
- L3 user potential is unused (pp. 5-6).

**2.3 User-centric incident diagnosis (p. 6)**
- Run diagnosis on the client side as soon as an incident appears.
- Ch1: one-shot RCA lacks iteration and self-verification. On their data RCACopilot (GPT-4o + RAG) gets 48.1% and DID-o1 (o1-preview) gets 62.0% accuracy (Fig. 3, p. 4; text p. 6).
- Ch2: semantic retrieval is unreliable; RCACopilot errors often come from retrieving incidents that are similar in text but causally irrelevant (p. 6). "semantic similarity is not a reliable proxy for causal relevance" (p. 6).
- Ch3: missing internal knowledge. Example: NCCL "Unable to open device mlx5_1". GPT-4o blamed hardware and suggested ibv_devinfo, which is blocked in containers on that VM type. The real cause was a user NCCL_IB_HCA setting that pointed at mlx5_1, the Ethernet control-plane NIC (p. 6).

### 3. TSGuard System
**Overview (p. 7, Fig. 4)**: offline knowledge consolidation + online tiered diagnosis with planning, execution, reflection, conclusion, summarization agents.

**3.1 Offline: knowledge consolidation (pp. 7-9)**
- Three knowledge types: historical incident database (for pipeline 1), hierarchical taxonomy (for pipeline 2), domain-specific rulebase used as prompt templates in all stages (p. 7).
- Labeling: an LLM reads incident description + postmortem discussion and outputs a triplet `<main_category>.<sub_category>.<detailed_error_msg>`. Main category is fixed to 6 values by prompt; the other two levels are free LLM text (p. 7).
- Historical DB: BGE embeddings of descriptions, ANN top-K retrieval, root cause labels as metadata (p. 8).
- Taxonomy (Algorithm 1, p. 8): phase 1, LLM classifies each label as EXIST (link to node), NEW (create node), NONE (skip as ambiguous). Phase 2, LLM writes a description per node from its grouped incidents; then experts manually assign verification tools per node: SuperBench, NVIDIA DCGM, NCCL-test, dmesg, Azure Health Check (p. 9). User-related incidents get no verification tools, because they are hard to check automatically (p. 9).
- Resulting taxonomy: 6 main categories, 28 subcategories, 97 detailed error categories. Main and detailed levels have verification steps; middle level is only grouping (p. 9).
- Rulebase: natural-language rules from on-call experience (system configs, internal software, common errors and explanations), embedded in prompts (p. 9). The paper does not show the rules or say how many there are.

**3.2 Online: tiered diagnosis pipelines (pp. 9-11)**
- 3.2.1 Quick path: embed description, retrieve top 5, LLM reranker keeps up to 2, their labels become hypotheses; execution agent runs matching scripts/benchmarks; reflection agent validates; if confirmed, conclusion agent writes report; else go to slow path (p. 10).
- 3.2.2 Slow path (Algorithm 2, p. 10): recursive DFS over the taxonomy. Planning agent ranks and picks up to 3 children per node; execution agent runs the node's predefined scripts (nodes without scripts skip execution); memory holds evidence; at a leaf, reflection agent uses the LLM to accept or reject; on reject, backtrack (p. 11).
- 3.2.3 Deep path: no new scripts. Uses evidence from the first two pipelines to propose extra possible root causes. If nothing works, escalate to the support team with an auto-written report of all actions (p. 11).

### 4. Implementation (p. 12)
- Python, ~5,200 LoC; LlamaIndex, BGE embeddings, LLM reranker; anytree for the taxonomy as JSON.
- Users may extend the taxonomy, but must give labels, error descriptions and verification scripts.

### 5. Evaluation
**RQs (p. 12)**: RQ1 vs baselines; RQ2 component contributions; RQ3 online cost/time; RQ4 offline cost.

**5.1 Setup (pp. 12-13)**
- Tickets filtered by keywords (GPU, CUDA, NCCL, PyTorch, TensorFlow, ...); tickets with no clear root cause manually removed; 778 incidents remain (p. 12).
- Chronological split: last 25% (208) test; first 75% build DB and taxonomy (p. 12). Good: time-ordered split limits leakage from future incidents.
- Test mix: 115 GPU, 53 system software, 22 interconnect/networking, 16 user, 2 framework (pp. 12-13). Over half is GPU, and framework has only 2 cases.
- Baselines (p. 13): RCACopilot without its info-collection stage (that stage is email-service specific); TGD = slow path only; DID-o1 = o1-preview direct prediction; CVD = run all scripts then one LLM judgment. All on GPT-4o except DID-o1.
- Metrics: precision, recall, Micro F1, Macro F1; verification time; LLM call overhead (p. 13).
- Label fidelity: 3 senior OCEs (3+ years) checked LLM-assigned labels of 50 random test tickets against postmortem root cause; 48/50 unanimously correct = 96% (p. 13). The 2 errors chose a close but wrong subcategory.
- They state the LLM-made taxonomy "still needs to be validated by domain experts" (p. 13).

**5.2 Overall performance (pp. 13-17)**
- Fig. 8 (p. 14): Micro F1: TSGuard 0.854, TGD 0.780, RCACopilot 0.656, DID-o1 0.613, CVD 0.617. Macro F1: TSGuard 0.816, TGD 0.674, RCACopilot 0.380, DID-o1 0.412, CVD 0.427.
- CVD (run every check) still only 0.427 Macro F1: the LLM was misled by "trivial testing jitter results" and ignored key benchmarks (p. 14). Meaning: more evidence without structure hurts.
- 5 runs per experiment; TSGuard has small Micro F1 error bars; Macro F1 error bars are larger due to small categories (p. 15).
- Fig. 9 per category (p. 15): strong on GPU, networking, framework; weak on User (precision about 0.56, F1 about 0.65, read from the bars) and System Software precision about 0.68. Explanation: "user-related" tickets show infrastructure error messages but are caused by user actions, so TSGuard blames infrastructure (p. 15).
- Table 3 component contribution (p. 15): pipeline 1 alone resolves 107.0 of 208 (51.4%); +pipeline 2 gives 174.9 (84.0%, +32.6 points); +pipeline 3 gives 179.6 (86.3%, +2.3 points). Meaning: retrieval covers half, the taxonomy tree is where most gain comes from, the free exploration step adds little.
- Table 4 unseen incidents (p. 15): remove a label from the taxonomy and re-test. InfoROM corruption 100% to 75%; illegal memory access 100% to 93.8%; Host VM CUDA version mismatch 42.5% to 0%. Only 3 labels tested. Note the complex one was only 42.5% even with the label.
- They add: "most of the incidents were repetitive during our one-year observation, and no significant new incidents occurred in practice" (p. 16).
- Fig. 11 LLM swap (pp. 16-17): Qwen2.5 7B/32B/72B and Llama 3.1 8B/70B (GPTQ quantized, served with SGLang) vs GPT-4o. From the bars: Qwen-72B best (Micro about 0.90, Macro about 0.86), Llama-70B about 0.87/0.85, GPT-4o about 0.85/0.82, Qwen-7B about 0.77/0.70, Llama-8B collapses to about 0.35/0.27. Meaning: open 70B-class models match GPT-4o; 8B Llama fails the multi-agent loop.

**5.3 Cost efficiency (pp. 17-18)**
- Fig. 10 (p. 16): average verification time on one machine: TSGuard 304.0 s, TGD 568.6 s, CVD 830.0 s; RCACopilot and DID-o1 shown as 0 (no verification). 63.4% less than CVD, 46.5% less than TGD (p. 17).
- Table 5 offline cost (p. 17): labeling 775 GPT-4o calls, 1530.2 in / 120.8 out tokens avg, 60.8 s, $7.79; indexing 570 BGE calls, 25.4 s, $0; taxonomy 570 GPT-4o calls, 2898.1 in / 142.8 out tokens, 448.4 s, $9.89. Taxonomy is sequential (p. 17). Total offline LLM cost under $18.
- Table 6 online cost per incident (p. 18): TSGuard 10.2 calls, 31,801 in / 2,225 out tokens, $0.102; TGD 18.17 calls, $0.253 (2.5x TSGuard); RCACopilot 1.13 calls, $0.003; DID-o1 1 call, $0.051; CVD 1 call, $0.022. Meaning: the quick path saves about half the calls of a pure tree walk.

**5.4 Case studies (pp. 18-20)**
- Incident 1 (Fig. 12, p. 19): NCCL "Connection refused"; quick path failed; slow path explored Interconnect, System Software, User; confirmed NCCL Error and NVLink_Failure (Fig. 14a, p. 20). OCE summary: all links to GPU1 inactive.
- Incident 2 (Fig. 13, p. 19): uncorrectable ECC error in gpt2 pretraining; retrieval failed because other symptoms diluted the ECC signal; slow path confirmed ECC Error, Page Retirement, Xid 48. ECC was the trigger, the other two downstream (p. 18). Fig. 14b shows early-stopping pruning of CUDA_VERSION and OUT_OF_MEMORY branches (p. 20).
- Unsolved: 28 cases (~13.5%) not resolved in a single run. Their TTM: median 122.56 h, mean 164.39 h, vs all incidents median 52.50 h, mean 83.00 h (p. 18). Meaning: failures are on cases that were also hard for humans. This is correlation, not proof of "inherent" difficulty.

### 6. Discussion and Threats to Validity (pp. 18-19)
- Internal: 96% label agreement on 50 tickets; remaining errors may add noise. Single provider, keyword-filtered data may over-represent infrastructure incidents (pp. 18-19).
- External: taxonomy, rules and scripts depend on Azure hardware SKUs and processes; porting needs re-grounding; non-GPU workloads (CPU-only analytics, storage-heavy) may need new categories and tools (p. 19).
- Scope is diagnosis only, not mitigation, for safety (p. 19).
- Future work: add "Infrastructure Healthy" as an explicit conclusion; proving hardware/network/drivers fine is a "reverse proof" that the problem is on the user side (p. 19).

### 7. Related Work (pp. 19-20)
- Retrieval-based LLM RCA (Nissist, Xpert, PACE, Cloud Atlas etc.); LLM agents with tools for logs, config, physical env (RCAgent, L4, AgentFM); Flow-of-Action uses SOP-guided multi-agent RCA; Minder, MegaScale, Aegis use metrics for fail-stop/fail-slow in training; XPUTimer and FALCON trace communication; Nissist, AutoTSG, NetAssistant automate troubleshooting guides (p. 20).
- Their two claimed differences: pre-ticket interception on the user side, and active verification by running scripts (p. 20).

### 8. Conclusion (p. 20)
- Restates offline knowledge bases + sequential pipelines; no new claims.

### Acknowledgments and references (pp. 20-24)
- Funding from RGC Hong Kong and CUHK. References 1-76. Nothing else of content.

## Tables and figures explained

- **Fig. 2 (p. 4)**: root cause shares over ~1,300 incidents. GPU is 52.47%. Unit is % of incidents. Shows why hardware checks (DCGM, NCCL tests) are the core verification tools.
- **Fig. 3 (p. 4)**: motivation accuracy RCACopilot 0.481, DID-o1 0.620. "Accuracy" here, while main results use F1, so not directly comparable to Fig. 8.
- **Table 1 (p. 5)**: recurrence rate (incidents per distinct fault type). GPU 8.78 means a lot of repeats, so retrieval helps there.
- **Table 2 (p. 5)**: distinct description clusters per 10 incidents (4.8 to 7.6). Half or more of reports for the same cause look different in text.
- **Fig. 7 (p. 14)**: sunburst of the taxonomy, 6 / 28 / 97 nodes. Looked at as image; leaf labels are too small to read in full. Visible examples: XID_48_ERROR, ECC_DISABLED, NVLINK_FAILURE, PORT_DOWN, LINK_FLAPPING, CUDA_VERSION_MISMATCH, OUT_OF_MEMORY, DISK_ERROR.
- **Fig. 8 (p. 14)**: main result. Micro F1 gap TSGuard vs best baseline TGD = 0.074; vs RCACopilot = 0.198. Macro F1 gap vs RCACopilot = 0.436. Most of TSGuard's win over TGD comes from the quick retrieval path; the tree walk (TGD) alone already beats all one-shot methods. TGD's Macro F1 has a very wide error bar (roughly 0.57 to 0.79 from the image), so it is unstable.
- **Fig. 9 (p. 15)**: per-category P/R/F1 with error bars. User and System Software are weakest. Framework is 1.0 on only 2 test tickets, which means nothing statistically.
- **Table 3 (p. 15)**: cumulative resolved incidents, averaged over runs (hence decimals). Pipeline 2 adds 67.9 incidents, pipeline 3 adds 4.7.
- **Table 4 (p. 15)**: ablation by removing one taxonomy label. Shows the system depends on the taxonomy for complex, multi-factor causes.
- **Fig. 10 (p. 16)**: verification wall-clock seconds on one machine. TSGuard runs fewer scripts, so 304 s vs 830 s.
- **Fig. 11 (p. 16)**: model swap. Larger models are better; Llama 8B fails.
- **Table 5 (p. 17)** and **Table 6 (p. 18)**: offline (<$18 total) and per-incident online ($0.102) cost.
- **Figs. 12-14 (pp. 19-20)**: case-study inputs and DFS search paths with accept/reject marks.

## Key findings to cite (with page numbers)

- GPU failures are 52.47% of AI-infrastructure incidents at Azure over one year (p. 4).
- GPU incidents recur at 8.78 incidents per distinct fault type per year (p. 5).
- Median TTM 52.5 h, mean 83.0 h in Azure AI incidents (p. 2).
- One-shot LLM RCA reaches only 48.1% (RCACopilot) and 62.0% (o1-preview) accuracy on AI incidents (p. 6).
- TSGuard Micro F1 0.854, Macro F1 0.816 vs RCACopilot 0.656 / 0.380 on 208 chronologically held-out tickets (p. 14).
- Running all verification scripts and giving all output to the LLM (CVD) gives only 0.427 Macro F1; the LLM is misled by test jitter (p. 14).
- Retrieval alone resolves 51.4%; adding taxonomy search reaches 84.0%; free exploration adds 2.3 points (p. 15).
- Removing a complex label (Host VM CUDA mismatch) drops its accuracy from 42.5% to 0% (p. 15).
- Verification time 304 s vs 830 s for exhaustive checks (63.4% less) (p. 17).
- Cost $0.102 per incident, 10.2 LLM calls (p. 18); offline knowledge build under $18 (p. 17).
- LLM label fidelity 96% (48/50) by 3 senior OCEs (p. 13).

## Quotable sentences

> "semantic similarity is not a reliable proxy for causal relevance in the AI incident domain" (p. 6)

> "diagnosing AI incidents solely based on symptoms is insufficient, as root cause confirmation requires verification evidence" (p. 3)

> "By checking the results of CVD, we find that the LLM is easy to be misled by trivial testing jitter results and ignores the pivotal benchmarks" (p. 14)

> "Notably, user-related incidents are excluded from this step, as they are typically difficult to diagnose with automated verification tools." (p. 9)

> "For safety, TSGuard's scope is strictly diagnosis, not mitigation, as allowing LLM-based systems to perform unsupervised mitigation poses significant risks." (p. 19)

## Methodology weaknesses and things glossed over

- **How were verification scripts run on historical tickets?** The test set is 208 past incidents. The execution agent "interacts with the environment by running predefined verification scripts" (p. 11) and Fig. 10 reports seconds "on one single machine" (p. 16). The paper never says how the faulty state of a past incident was reproduced, or whether script outputs were replayed from ticket logs or simulated. This is the biggest gap. The whole "active verification" claim depends on it.
- **Ground truth is LLM-made.** Labels are produced by GPT-4o from the postmortem (p. 7), and GPT-4o is also the diagnosing model. Only 50 of 208 test labels were human-checked (p. 13). Same-model labeling and diagnosing can inflate agreement.
- **Postmortem in the knowledge base.** The knowledge base is built from descriptions plus postmortem discussion (p. 7). Not a leak for the test set (chronological split), but recurring identical faults (GPU recurrence 8.78) make retrieval easy; results may not hold where faults are new.
- **Scoring level unclear.** It is not stated whether F1 is computed on the main category (6 classes), the subcategory, or the full triplet. The case studies return several confirmed leaves (e.g. 3 for Incident 2, p. 18) and it is not said how multiple answers are scored.
- **"%" improvements are F1 points**, not relative gains (p. 3 vs p. 14). Readers may misread them.
- **Small and skewed test set.** 208 tickets, 115 GPU, 2 framework (pp. 12-13). Macro F1 is moved a lot by tiny classes.
- **Number mismatches.** DID-o1 Macro F1 is 0.424 in the text (p. 14) but 0.412 in Fig. 8 (p. 14). Knowledge set: 75% of 778 should be about 584, but 570 are indexed (p. 17); labeling uses 775 calls, not 778 (p. 17). Small, but signs of loose reporting.
- **Baseline fairness.** RCACopilot is run without its info-collection stage (p. 13), so it sees less evidence than TSGuard. DID-o1 and RCACopilot cannot run scripts at all, so the comparison mixes "agent with tools" vs "text only".
- **Unseen-incident test is tiny**: 3 labels (p. 15). Plus the statement that "no significant new incidents occurred" (p. 16) means generalisation to new faults is basically untested.
- **Rulebase is not shown.** No count, examples, or ablation of the rulebase, though it is used in every prompt (p. 9).
- **No ablation of the reflection agent or of the expert-assigned tools**; no test of wrong or missing verification scripts.
- **User-centric claim is not evaluated with users.** No user study, no measured reduction in tickets or TTM after deployment. The TTM numbers are only from historical data.
- **Unsolved TTM argument** (p. 18) shows correlation with human difficulty, not that the cases are unsolvable.
- **Five repeats** are mentioned (p. 15) but seeds/temperature are not reported.

## Open questions the paper leaves

- How do verification scripts behave on replayed historical incidents? Could our labelled runs answer this? Yes: we have real recorded traces per run, so our tools truly run on the evidence of each case. That is a clear strength we can state.
- What happens when the agent is given the wrong taxonomy branch or wrong tools? Our "wrong blueprint" condition directly answers this kind of question; TSGuard only removes labels (Table 4).
- Does the rulebase matter? Unknown. Our "no blueprint" condition is the analogue of an ablation they did not do.
- Does user-side diagnosis actually cut tickets and TTM in deployment? Not answerable by us.
- How should "infrastructure healthy" negative conclusions be made? Our decision rules with verdict lines (including "not this problem") are a form of this.
- Can the same tree-walk work for non-GPU, CPU-scheduling or kernel-level performance faults? They say new categories and tools would be needed (p. 19). Our 79 problems are mostly in that space.

## How we can use it

- **Related-work sentence (draft):** "TSGuard (Yang et al., 2026) builds an LLM-generated root-cause taxonomy from one year of Azure GPU incident tickets, attaches expert-chosen verification scripts to each node, and lets planning, execution and reflection agents walk the tree; it reaches 0.854 Micro F1 on 208 held-out tickets. Unlike TSGuard, which works from ticket text and vendor health checks, our blueprints encode the full diagnosis procedure per problem and run trace-analysis tools over Linux kernel traces."
- **Method to borrow:**
  - Chronological train/test split as a leakage guard (p. 12). Our frozen dev/test protocol should say clearly how it compares.
  - The CVD baseline idea: "run every tool, hand all output to the LLM". For us: run all 74 blueprints' tools and give all verdicts to the agent without a selector. It tests whether the selector adds value and repeats their finding that unfiltered evidence misleads the LLM (p. 14).
  - Tiered quick path then structured path, and reporting cumulative resolution per tier (Table 3). We can report selector top-1 vs top-k vs fallback the same way.
  - Cost table per incident with calls, tokens, USD (Table 6) and offline build cost (Table 5). We should report blueprint authoring cost too (they report under $18 offline LLM cost but not expert hours).
  - Model swap across open models (Fig. 11). Our Qwen runs on Nibi fit this.
  - Expert fidelity check of labels with named counts (p. 13). Our labels come from injected faults, which is stronger; say so.
- **Compare with our results:** their per-incident cost $0.102 and 10.2 LLM calls (p. 18), and verification time ~5 min (p. 16), are reference points for our agent cost. Their retrieval-only 51.4% vs structured 84.0% (p. 15) is a parallel to our no-blueprint vs correct-blueprint gap.
- **Weakness or reviewer comment of ours it helps fix:** to verify against PLAN.md ids (not checked here). Likely reviewer questions it raises for us: (1) "Your blueprints are hand-written; TSGuard builds its knowledge semi-automatically for under $18. What does a blueprint cost to write and can it be generated?" (2) "TSGuard uses a real one-year production set; your problems are injected." Our industry line-card case partly answers this. (3) "Why not a taxonomy tree search instead of a selector?" We should compare or argue.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to agentic RCA: a multi-agent loop (plan, execute tool, reflect, backtrack) driven by encoded expert knowledge. This is the same family as our blueprint agent.
- Knowledge encoding differs. TSGuard: a tree of labels with node descriptions written by an LLM, verification tools attached by experts, and a free-text rulebase. Ours: one blueprint per problem with mechanism, signal, decision rule as a tool with a verdict line, procedure, evidence and limits. Theirs tells the agent *where to look*; ours also says *how to decide*.
- Data modality differs. TSGuard uses ticket text, logs (kern.log, dmesg, Xid codes) and health-check benchmarks (DCGM, NCCL-test, SuperBench). It does not use kernel traces. dmesg/kern.log Xid errors are the only kernel-side signal.
- Their CVD result (more raw evidence makes the LLM worse) supports our choice to have tools emit a short verdict line instead of giving raw trace data to the LLM.
- Their "recurring faults" premise matches our setting, where each problem type has a reusable blueprint.

## To verify

- The paper is cited from the arXiv v2 copy that carries the final ACM layout. Check the ACM Digital Library version for any page or number differences (for example the DID-o1 Macro F1 0.424 vs 0.412).
- Confirm whether F1 is scored on main category or full triplet labels (not stated in the paper).
- Map the "reviewer comment" items above to PLAN.md ids.

## Terms

- AI workload incident: a failure or slowdown in a cloud job that trains or serves AI models, for example a GPU error during training.
- Provider-centric vs user-centric diagnosis: whether the cloud provider's engineers diagnose a problem after a ticket, or a tool on the user's side diagnoses it first.
- OCE (on-call engineer): the engineer on duty who handles incident tickets.
- TTM (time to mitigate): time from an incident starting to the moment its impact is stopped.
- Postmortem: the written record after an incident that explains what happened and the confirmed root cause.
- Hierarchical taxonomy: a tree of categories, from broad (GPU) to specific (ECC error), used to organise root causes.
- Rulebase: a set of written rules from expert experience that are put into the LLM prompts.
- ECC error: a memory error detected by error-correcting code on GPU memory; uncorrectable ones crash the job.
- Xid error: an NVIDIA driver error code written to the kernel log that names a GPU fault type.
- NVLink / InfiniBand: fast links between GPUs inside a server (NVLink) and between servers (InfiniBand).
- NCCL: NVIDIA's library for moving data between GPUs in distributed training.
- DCGM: NVIDIA's tool for GPU health checks and metrics.
- RAG (retrieval-augmented generation): giving an LLM similar past documents found by search before it answers.
- ANN retrieval: a fast way to find the nearest vectors (most similar items) without comparing against all of them.
- Reranker: a second model that reorders search results by relevance.
- Depth-first search (DFS) with backtracking: exploring one branch of a tree fully, and going back up to try another branch when it fails.
- Micro F1 / Macro F1: F1 averaged over all samples (micro) or averaged per class with equal weight (macro), so macro punishes poor results on small classes.
- Recurrence rate (this paper): number of incidents in a category divided by its number of distinct fault types.
- GPTQ quantization: a method to compress an LLM's weights to fewer bits so it fits on smaller GPUs.
