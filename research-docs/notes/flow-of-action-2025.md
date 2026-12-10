# Flow-of-Action: SOP-enhanced multi-agent LLM system for RCA (Pei et al., 2025)

## Citation

- **APA:** Pei, C., Wang, Z., Liu, F., Li, Z., Liu, Y., He, X., Kang, R., Zhang, T., Chen, J., Li, J., Xie, G., & Pei, D. (2025). Flow-of-Action: SOP enhanced LLM-based multi-agent system for root cause analysis. In *Companion Proceedings of the ACM Web Conference 2025 (WWW Companion '25)*. ACM. https://doi.org/10.1145/3701716.3715225 (arXiv:2502.08224v1)
- **In-text:** (Pei et al., 2025)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/flow-of-action-2025/paper.pdf`
- **Version:** arXiv preprint 2502.08224v1 [cs.SE], 12 Feb 2025 (p. 1). The PDF prints the published WWW Companion '25 header and the DOI 10.1145/3701716.3715225 (p. 1), so it looks like the camera-ready text. Page numbers below are the PDF's 1-10. Page numbers in the ACM proceedings will differ.
- **Cite key:** pei2025flowofaction

Note: the old reading tracker had the DOI as 10.1145/3701716.3715485. That is wrong. The PDF prints 3715225 (p. 1). The old PDF file under `claude-recommendations/` with this paper's name is a different paper (FaGSP, a recommender-system paper, arXiv 2402.08426).

```bibtex
@inproceedings{pei2025flowofaction,
  author    = {Pei, Changhua and Wang, Zexin and Liu, Fengrui and Li, Zeyan and Liu, Yang and He, Xiao and Kang, Rong and Zhang, Tieying and Chen, Jianjun and Li, Jianhui and Xie, Gaogang and Pei, Dan},
  title     = {Flow-of-Action: SOP Enhanced LLM-Based Multi-Agent System for Root Cause Analysis},
  booktitle = {Companion Proceedings of the ACM Web Conference 2025 (WWW Companion '25)},
  year      = {2025},
  address   = {Sydney, NSW, Australia},
  publisher = {ACM},
  pages     = {},
  doi       = {10.1145/3701716.3715225},
  note      = {arXiv:2502.08224}
}
```
Pages in the proceedings are not printed in the PDF: to verify.

## Why it matters for our paper (2-4 lines)

This is the closest prior work to our blueprints. It puts written diagnosis procedures (SOPs) into an LLM agent for microservice RCA, retrieves them per incident, and shows a big drop without them. We must cite it in related work and say clearly how blueprints differ: hand-written mechanism-level procedures with fixed, validated verdict tools on kernel traces, versus short step lists retrieved by embedding, turned into code by an LLM, and judged by another LLM. Its "w/o SOP knowledge" ablation is the same idea as our "no blueprint" condition. It has no "wrong SOP" condition, which we have.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (industry track, ByteDance + CAS + Tsinghua) |
| Data source | Self-built fault-injection dataset on Google Online Boutique on Kubernetes; metrics (Prometheus, DeepFlow), logs (Elastic), traces (Jaeger) (p. 6) |
| Scope (country, system, domain) | Microservice RCA; one demo app (Online Boutique, "over 10 services") (p. 6) |
| Period | Not stated |
| Sample size (N, unit) | 90 incidents, 9 fault types, injected with ChaosMesh (p. 6) |
| Main method | Multi-agent ReAct variant: SOP knowledge base + "SOP flow" (match / generate SOP, SOP to code, run, match historical incidents), an "action set" before each action, and helper agents (ActionAgent, JudgeAgent, ObAgent, CodeAgent) (pp. 3-6) |
| Evaluation (metric, baseline) | Root-cause Location Accuracy (LA), Type Accuracy (TA), Average Path Length (APL); baselines K8SGPT, HolmesGPT, CoT, ReAct, Reflexion on GPT-3.5-Turbo and GPT-4-Turbo (pp. 7-8) |
| Main finding (one line, with number) | Average of LA and TA 64.01 vs 35.50 for ReAct, both on GPT-4-Turbo (Table 3, p. 8). Removing SOP knowledge drops the average from 54.06 to 15.39 on GPT-3.5 (Table 4, p. 8) |

## Section-by-section notes

### Abstract (p. 1)

- Problem: ReAct-style agents fit how SREs work (thought, action, observation), but hallucinations lead to "irrelevant actions" that spoil later steps. The many changing clues in an incident make it worse (p. 1).
- Proposal: SOPs, "explicitly summarizing the diagnosis steps of SREs", put constraints on the LLM "at crucial junctures" (p. 1).
- The "SOP flow" has tools to find relevant SOPs, generate SOPs when none match, and convert SOPs into code (p. 1).
- Helper agents remove noise, narrow the search space, and tell the main agent when to stop (p. 1).
- Headline: 35.50% (ReAct) to 64.01% accuracy (p. 1). They call this "meeting the accuracy requirements for RCA in real-world systems" (p. 1). No requirement is defined anywhere in the paper.

### 1. Introduction (pp. 1-2)

- Motivation: microservices bring frequent incidents. Example: the Alibaba outage of 12 Nov 2023, nearly three hours (p. 2).
- Criticism of older deep-learning RCA: it needs retraining for new scenarios, and it gives only the root cause with no diagnostic process, so SREs distrust it (p. 2).
- Challenge 1: randomness and hallucination. Wrong parameter extraction makes tool calls fail. One bad step derails the rest (p. 2).
- Challenge 2: many tools (APIs "can escalate to hundreds") and many plausible next actions for the same observation (p. 2). Figure 1 example: the SOP code fails with "Service name not found". If traffic of `adservice` was anomalous, regenerate the code. If all services look normal, revise the SOP document (p. 2).
- Answer: SOPs in the knowledge base plus the SOP flow. The main agent "loosely follows the SOP flow in the absence of unexpected circumstances", enforced only "through prompt engineering" (p. 2).
- New loop: thought, action set, action, observation, instead of thought, action, observation (p. 2).
- Contributions (p. 3): (1) "the first agent-based fault localization process centered around SOPs"; (2) SOPs inject expert experience, can be matched automatically and generated automatically, "extending the limited set of human-generated SOPs"; (3) JudgeAgent and ObAgent; (4) localization accuracy from 35% to 64% vs ReAct.

### 2. Flow-of-Action (pp. 3-6)

Built on ReAct, with three parts: SOP flow, action set, multi-agent system (p. 3).

#### 2.1 Knowledge base of agents (p. 3)

- They argue plain chunk-and-embed RAG does not work well for RCA, so they build a knowledge base of SOPs plus historical incidents (p. 3).
- **How SOPs are written (2.1.1, p. 3):** SOPs are "either authored by engineers based on domain expertise or extracted through automation tools". Each SOP has only two fields: **name** and **steps**. The name "encapsulates essential information about the SOP" and is turned into a vector for retrieval (p. 3).
  - Figure 3 shows an example SOP: "Name: SOP of Pod Issue. Steps: 1. Analyze pod status 2. Find anomalous pod 3. Collect trace" (p. 4, viewed as image).
  - Figure 4 shows a matched SOP: "Name: Network Issue. 1. Check rtt of all services. 2. Check retrans_ratio of all services. 3. Answer is the results of former steps", with "SOP Score = 0.9" (p. 5, viewed).
  - So an SOP is a short list of tool calls or checks. There is no threshold, no decision rule, no expected signal, no mechanism, and no limits.
  - The paper does not say how many SOPs there are, who wrote them, or how many were hand-written vs generated.
- **Historical incidents (2.1.2, p. 3):** each has a **manifestation** and a **type**. Retrieval compares the embedding of the current observation with the embedding of past manifestations. They admit embeddings alone "can introduce significant errors", so ObAgent checks the matches (p. 3). Where these historical incidents come from is not stated.

#### 2.2 Tools of agents (pp. 3-4)

- **Data tools (2.2.1, pp. 3-4):** LLMs handle metrics badly, so the data is denoised and turned into text before the LLM sees it. Three tools (Figure 2, p. 3, viewed):
  - `whether_is_abnormal_metric`: time-series anomaly detection, output as text such as "Traffic of service A is anomalous and increase from xxx to xxx".
  - `collect_trace`: abnormal spans along the call chain, as text such as "Trace of frontend is anomalous and error information is: TCP failed".
  - `kubectl_logs`: abnormal log lines per pod.
- **SOP flow tools (2.2.2, Table 1, p. 4):**
  - `match_sop`: fault type/info in, SOP out, no LLM.
  - `generate_sop`: fault type/info in, SOP out, uses the LLM.
  - `generate_sop_code`: SOP in, code out, uses the LLM.
  - `run_sop`: code in, result out, no LLM.
  - `match_observation`: observation in, similar incidents out, no LLM.
  - Helper tools such as `get_relevant_metric` support `generate_sop` (p. 4).
- **Other tools (2.2.3, p. 4; Table 5, p. 10):** Kubernetes status tools (`pod_analyze`, `node_analyze`, `service_analyze`, `deployment_analyze`, `statefulset_analyze`), `run_kubectl_command` (runs kubectl commands written by the LLM), `get_all_namespace`, `get_relevant_metric`, and `Speak` to report the root cause. They state the flow is meant to be "devoid of service- or business-specific components within the tools themselves" (p. 4).

#### 2.3 SOP flow (pp. 4-6)

- The SOP flow is a fixed chain of tool steps, but it is given to the MainAgent and the ActionAgent only as a **prompt** (Figure 5) (p. 5). These are "soft constraints". Unlike FastGPT, there is no strict workflow enforcement (p. 5).
- Figure 5 (p. 5, viewed as image, small print) is an if/elif rule list:
  - At the start, call `match_sop`.
  - After `match_sop`, call `generate_sop_code` on the highest-scoring SOP not yet run ("you shouldn't excute one SOP twice"). If nothing matched or nothing is relevant, call `generate_sop`.
  - After `generate_sop_code`, call `run_sop`.
  - After `run_sop`: on error, regenerate the code; otherwise call `match_observation` with the whole observation.
  - After `match_observation`, call `match_sop` for the possible anomaly class.
  - After `generate_sop`, call `generate_sop_code`.
- **How SOPs are selected (2.3.1, p. 5):** embedding similarity between the current query and all SOP **name** embeddings, ranked, top k, with a filter threshold. Neither k nor the threshold is given, and neither is the embedding model.
- **When no SOP fits (p. 5):** `generate_sop` asks the LLM to write a new SOP, with existing SOPs as few-shot examples. Figure 6 (p. 5, viewed) shows a generated "SOP for IO Error": get relevant metrics, check if IO metrics are abnormal, collect traces for the anomalous service, answer with the observations. The authors admit it is "not highly precise" but say "the general direction of analysis is correct" (p. 5). No evaluation of generated SOPs is given.
- **Hierarchical SOPs (p. 5):** diagnosis goes from macro to micro, "we first address network issues before delving into network partition problems" (p. 5). In practice the SOP tree mirrors the fault-type list.
- **How SOPs are followed (2.3.2, pp. 5-6):** asking the agent to run the steps one by one "often leads to errors", because the LLM focuses on nearby text (p. 5). So `generate_sop_code` turns the whole SOP into code that runs in one go (p. 6). Their three reasons: code execution is more accurate than text reasoning (citing Chain-of-Code); SOP steps are "atomic" (all or nothing); and one tool call for many actions saves tokens (p. 6). The token saving is claimed but never measured.
- **Code errors (2.3.3, p. 6):** generated code can have syntax errors or wrong variables. The flow re-matches parameters and regenerates the code. No retry limit or failure rate is reported.
- **After running (2.3.4, p. 6):** the result is matched against historical incidents (`match_observation`), and ObAgent proposes a likely fault type, which feeds the next `match_sop`. So the next SOP is chosen by similarity to past incidents, not by a rule inside the current SOP.

#### 2.4 Action set (p. 6)

- Before acting, the system builds a set of candidate actions, each with a short reason (CoT-inspired) (p. 6).
- Sources: the ActionAgent (prompt with flow info and examples), plus a hard rule from the flow. For example, after `generate_sop` the action `generate_sop_code` is always added. If JudgeAgent thinks the root cause is found, `Speak` is added (p. 6).
- The claim is a balance between randomness and determinism (p. 6). This is asserted, not measured beyond Figure 7.

#### 2.5 Multi-agent system (p. 6)

- MainAgent decides. The others only advise (p. 6).
- ActionAgent proposes the action set. ObAgent proposes fault types after `match_observation`. JudgeAgent says whether the root cause is found. CodeAgent knows all tools and writes the SOP code (p. 6).
- The MainAgent may ignore JudgeAgent and keep going (p. 6). So stopping is an LLM judgement on top of an LLM judgement.

### 3. Evaluation (pp. 6-8)

#### 3.1 Setup (pp. 6-7)

- **Dataset (3.1.1, p. 6):** Google Online Boutique on Kubernetes. Prometheus, Elastic, DeepFlow and Jaeger collect metrics, logs and traces. ChaosMesh injects faults into pods. 9 fault types (Table 2, p. 7): CPU stress, memory stress, pod failure, and six network faults (delay, loss, partition, duplicate, corrupt, bandwidth). 90 incidents in total. The per-type count is not stated (90 / 9 = 10 each would fit, but that is my guess). More data at benchmark.aiops.cn (p. 7).
- Six of nine types are network faults. All are injected at the pod level.
- **Metrics (3.1.2, p. 7):**
  - LA = (Lc - σ·Li) / Lt and TA = (Tc - σ·Ti) / Tt, with σ = 0.1 (p. 7). Correct answers count +1. Wrong extra answers cost only 0.1, following mABC's view that redundant causes hurt less than missing ones (p. 7).
  - Up to three root causes are allowed for LLM methods (p. 7). With σ = 0.1, guessing three locations costs at most 0.2 if two are wrong, so the metric rewards hedging. It is close to a top-3 hit rate.
  - APL = mean diagnosis path length over samples that finished within the maximum path length (p. 7). Samples that hit the limit are left out of APL. The limit is 20 steps (p. 8).
- **Baselines (p. 7):** K8SGPT and HolmesGPT (open-source Kubernetes tools), and the authors' own CoT, ReAct and Reflexion. They say published RCA agents are not open-source and are hard to port (p. 7). So no RCA-specific agent (RCAgent, mABC, RCACopilot, etc.) is compared. The paper does not say which tools or data the CoT, ReAct and Reflexion baselines could use.

#### 3.2 RQ1: overall performance (pp. 7-8)

- Flow-of-Action "surpasses the SOTA by 23% in the LA metric and 28% in the TA metric" (p. 7). From Table 3 these are percentage points against the best baseline per metric: LA 70.89 vs 47.67 (ReAct GPT-4) = +23.2 points; TA 57.12 vs 29.22 (CoT GPT-4) = +27.9 points.
- K8SGPT and HolmesGPT score 11.11 because "they can handle only one type of fault" (Table 3 caption, p. 8). 11.11 = 1/9. So they are not real competitors on this task.
- They explain CoT's weakness by the complexity of RCA, ReAct's by too many tools and observations, and Reflexion's by "reflecting on a wealth of erroneous knowledge" (p. 7). These are explanations, not measured.
- APL: ReAct's is low because it stops early on a wrong root cause, and Reflexion's is high because of its reflection loops (p. 7).

#### 3.3 RQ2: action set size (p. 7)

- Run on "a subset of the dataset". Its size is not given (p. 7).
- Figure 7 (p. 7, viewed): LA about 0.52, 0.58, 0.61, 0.61, 0.49 for set sizes 2-6. TA about 0.43, 0.43, 0.42, 0.50, 0.38. These values are my reading of the plot.
- The authors call it "relatively stable" and pick 5 as the default (p. 7). LA is the same at 4 and 5, and TA peaks at 5. With an unknown subset size and one run, a 0.08 TA bump may be noise.

#### 3.4 RQ3: ablation (p. 8)

- Table 4, GPT-3.5-Turbo only (p. 8). Removing SOP knowledge is the largest drop. Removing SOP knowledge also removes the SOP flow, because the flow has nothing to work on (p. 8).
- Without the SOP-flow prompt, LA drops a lot but TA holds up. Their reason: `match_sop` and `match_observation` still give the type, but without the flow the SOP is not fully executed, so the location is lost (p. 8).
- Without the action set, accuracy drops a bit and APL falls to 11.48, because the model sticks to the flow's tools (p. 8).
- Removing any one helper agent costs about 19-21 points on the average (p. 8).
- Other ablations have similar APL "due to the imposed limit of 20 steps" (p. 8).

### 4. Conclusion (p. 8)

It restates the three parts (SOP flow, action set, MAS). There is no limitations section, no threats-to-validity section and no future work.

### 5. Acknowledgment (p. 8)

Funded by CAS and NSFC grants. Several authors are at ByteDance (p. 1), but there is no ByteDance production evaluation in the paper.

### Appendix A: Multimodal data collection (pp. 9-10)

- Prometheus collects pod- and node-level metrics. DeepFlow collects business metrics such as traffic (p. 9).
- **Metric anomaly detection is "traditional rule-based methods because they are fast and convenient" (p. 9).** This differs from p. 4, which cites learned detectors (TranAD, VAE).
- Trace anomalies: error messages in failed spans are extracted directly (p. 9-10).
- Log anomalies: keyword matching (p. 10).
- Figures 8-11 (p. 10, viewed) are dashboard screenshots of Prometheus (pod network transmit and receive packets), DeepFlow, Jaeger and Elastic. They show no results.

### Appendix B: Tools (p. 10)

Table 5 lists 8 tools: pod/node/service/deployment/statefulset analyze, run_kubectl_command, get_all_namespace, get_relevant_metric (p. 10).

## Tables and figures explained

- **Figure 1 (p. 2, viewed):** the same code error ("Service name not found") can call for two different next actions, depending on earlier observations. This is a motivating example, not a result.
- **Figure 2 (p. 3, viewed):** the three data tools turn a traffic chart, raw pod logs and a service call graph into one-line "Alert Report" texts. The LLM only ever sees these text summaries, never the raw data.
- **Figure 3 (p. 4, viewed):** ReAct loop vs Flow-of-Action. The SOP flow (match_sop, then generate_sop if none, generate_sop_code, run_sop, match_observation, back to match_sop) feeds the MainAgent through prompt engineering. JudgeAgent and ObAgent fire only after `match_observation`.
- **Table 1 (p. 4):** two of the five flow tools use the LLM (`generate_sop`, `generate_sop_code`). So every SOP run depends on LLM-written code, even for hand-written SOPs.
- **Figure 4 (p. 5, viewed):** a walk-through. The alert says "Network Issue", match_sop returns the Network Issue SOP (score 0.9), the code checks rtt and retrans_ratio, and the observation is "RTT of service A is anomalous, retrans_ratio of all services is normal". JudgeAgent says the type is still unclear. ObAgent, from historical incidents, proposes "network loss". Note: the alert already says "Network Issue", so the first SOP match is easy in this example.
- **Figure 5 (p. 5, viewed, small print):** the flow written as if/elif prompt rules (summarised in 2.3 above).
- **Figure 6 (p. 5, viewed):** an LLM-generated SOP for IO error, four generic steps. The authors admit it is "not highly precise".
- **Table 2 (p. 7):** 9 fault types, 6 of them network. No application-level, code-level or OS-level faults (locks, fds, scheduling, disk).
- **Table 3 (p. 8), all values are percentages:**

  | Method | Base | LA | TA | Avg | APL |
  | --- | --- | --- | --- | --- | --- |
  | K8SGPT | GPT-3.5 | 11.11 | 11.11 | 11.11 | - |
  | HolmesGPT | GPT-3.5 | 11.11 | 11.11 | 11.11 | - |
  | CoT | GPT-3.5 | 20.89 | 15.56 | 18.26 | - |
  | CoT | GPT-4-Turbo | 36.00 | 29.22 | 32.61 | - |
  | ReAct | GPT-3.5 | 13.11 | 25.22 | 19.17 | 9.41 |
  | ReAct | GPT-4-Turbo | 47.67 | 23.33 | 35.50 | 10.76 |
  | Reflexion | GPT-3.5 | 21.56 | 22.22 | 21.89 | 22.38 |
  | Reflexion | GPT-4-Turbo | 33.67 | 24.44 | 29.06 | 28.09 |
  | Flow-of-Action | GPT-3.5 | 54.22 | 53.89 | 54.06 | 18.83 |
  | Flow-of-Action | GPT-4-Turbo | 70.89 | 57.12 | 64.01 | 15.10 |

  What it means:
  - With GPT-3.5, Flow-of-Action (54.06) beats every baseline on GPT-4 (best 35.50). So the procedure adds more than the stronger model does.
  - Going from GPT-3.5 to GPT-4 adds 10 points for Flow-of-Action, mostly in LA (+16.7). TA barely moves (+3.2).
  - The 64.01 headline is the mean of LA and TA. It is not a single "accuracy", even though the abstract calls it one (p. 1).
  - With 90 incidents, one incident is about 1.1 points. There is a single run per cell, with no variance or confidence intervals.
  - Reflexion's APL (22.38, 28.09) is above the 20-step limit stated on p. 8. Either the limit differs for Reflexion (perhaps reflection rounds count as steps) or the numbers mean something else. This is not explained.
- **Table 4 (p. 8), GPT-3.5:** full 54.06. w/o SOP knowledge 15.39 (LA 8.56, TA 22.11). w/o SOP flow 27.50 (LA 15.11, TA 39.89). w/o action set 42.34 (APL 11.48). w/o ActionAgent 33.67. w/o ObAgent 34.39. w/o JudgeAgent 35.00.
  - Removing the SOPs costs 38.7 points, the largest effect. This is the paper's main evidence that procedures matter.
  - "w/o SOP knowledge" is said to be "essentially reverting to ReAct" (p. 8). But its LA (8.56) is below plain ReAct on GPT-3.5 (13.11), and its APL 20.00 equals the step limit. So this variant is not the same as ReAct, and most runs likely hit the cap.
  - Removing one advisor agent costs about as much (19-21 points) as removing the whole SOP flow prompt (26.6). That is surprising for an "advisor" role and suggests the system is fragile, with every part needed.
- **Figure 7 (p. 7, viewed):** see RQ2 above. Small differences, unknown subset, one run.

## Key findings to cite (with page numbers)

- Flow-of-Action reaches LA 70.89, TA 57.12, average 64.01 on GPT-4-Turbo, vs 35.50 average for ReAct (Table 3, p. 8).
- With GPT-3.5, Flow-of-Action (54.06) beats all GPT-4 baselines (best 35.50) (Table 3, p. 8).
- Removing SOP knowledge cuts the average from 54.06 to 15.39 on GPT-3.5 (Table 4, p. 8).
- Removing only the SOP-flow prompt cuts LA from 54.22 to 15.11, while TA stays at 39.89 (Table 4, p. 8).
- SOPs have two fields, name and steps. Retrieval embeds the name only (p. 3, p. 5).
- SOP selection: embedding similarity, top k, threshold. If nothing matches, an LLM generates a new SOP with few-shot examples (p. 5).
- Each SOP is converted into code by the LLM and run as one unit, because step-by-step execution by the LLM "often leads to errors" (pp. 5-6).
- The flow is a soft constraint given as a prompt, not enforced (p. 5).
- Dataset: 90 incidents, 9 fault types, Online Boutique, ChaosMesh (p. 6-7).
- Metric anomalies in practice use rule-based detection. Logs use keywords. Traces use span error messages (pp. 9-10).

## Quotable sentences

> "By explicitly summarizing the diagnosis steps of SREs, SOP imposes constraints on LLMs at crucial junctures, guiding the RCA process towards the correct trajectory." (p. 1)

> "each SOP constitutes a self-contained unit comprising two attributes: name and steps." (p. 3)

> "Through prompt engineering, we ensure that the orchestration of the main agent loosely follows the SOP flow in the absence of unexpected circumstances." (p. 2)

> "directly instructing the agent to execute all steps of the SOP one by one often leads to errors." (p. 5)

> "Although not highly precise, the general direction of analysis is correct." (p. 5, on the LLM-generated SOP)

> "Unlike methods like FastGPT [10], we do not enforce strict workflow constraints on LLM orchestration." (p. 5)

## Methodology weaknesses and things glossed over

- **No SOP inventory.** There is no count of SOPs, no authorship, no hand-written vs generated split, and no example beyond three short ones. A reader cannot rebuild the knowledge base, and the main ablation (SOP knowledge) depends entirely on it.
- **Possible leakage.** The SOP hierarchy follows the fault types ("network issues before ... network partition", p. 5), and the evaluation has exactly 9 known fault types. If SOPs were written with those 9 types in mind, the test checks recall of a known list. Historical incidents for `match_observation` have no stated source. If they come from the same 90 incidents, the type answer leaks. No train/test split is mentioned.
- **Single small benchmark.** One app, 90 incidents, 9 pod-level fault types, 6 of them network. No real production incidents, although ByteDance is a co-author.
- **No repeats or variance.** LLM outputs are random. One run per cell, no temperature, no seeds, no confidence intervals. One incident is about 1.1 points.
- **Metric is soft and composite.** Up to three answers with a 0.1 penalty for wrong extras, which is close to top-3. The headline "accuracy" is the mean of LA and TA. What Lt and Tt count is not fully defined.
- **APL excludes runs that hit the step limit** (p. 7), so it hides failures. Reflexion's APL is above the 20-step limit with no explanation.
- **Baselines are weak or mismatched.** K8SGPT and HolmesGPT handle one fault type. CoT, ReAct and Reflexion are the authors' own builds, with no statement of which tools they had. No RCA-specific agent is compared.
- **No wrong-SOP or retrieval-error analysis.** How often does `match_sop` pick the wrong SOP, and what happens then? Not reported. There is no accuracy for SOP selection by itself.
- **Generated SOPs and generated code are not evaluated.** There are no numbers on code failure rate, retries, or the quality of generated SOPs.
- **Cost claimed, not measured.** They say SOP-as-code saves tokens (p. 6) but report no tokens, money or time.
- **"Accuracy requirements for RCA in real-world systems"** (p. 1) is never defined.
- **Inconsistent detector description.** Learned anomaly detectors on p. 4, rule-based on p. 9.
- **No limitations or threats section.**
- **Model choice.** Only closed GPT-3.5/4-Turbo. No open model.

## Open questions the paper leaves

- How accurate is SOP retrieval by name embedding alone, and how bad is a wrong match? Our wrong-blueprint condition and selector evaluation answer the equivalent question for blueprints.
- Does an SOP help on faults outside its hierarchy, and does a generated SOP help at all? Our held-out test set and no-blueprint condition speak to the second part. Generated blueprints are not in our study.
- Is LLM-generated SOP code reliable? Our fixed, pre-validated tools avoid this question by design. We could report it as a reason for the design.
- Does an LLM judge (JudgeAgent) stopping the search beat a deterministic verdict line? We could compare our tools-only sweep (verdict lines alone) with agent runs.
- Do SOPs work when the signal is in kernel events (scheduling, locks, I/O waits) rather than in metric, log or trace alerts? Our work answers this. Their data tools cannot see these signals at all.
- How much variance is there across repeated runs? Our protocol can report repeats.

## How we can use it

- **Related-work sentence (draft):** "Flow-of-Action (Pei et al., 2025) adds standard operating procedures (SOPs) to a multi-agent ReAct system for microservice RCA. Each SOP is a named list of steps, retrieved by embedding similarity, generated by an LLM when none matches, and converted by the LLM into code at run time. Removing the SOPs cut its accuracy from 54.06 to 15.39 on 90 injected incidents. Our blueprints differ in three ways. Each blueprint states a mechanism and a decision rule. That rule is a fixed, pre-validated tool that prints a verdict, not LLM-written code. And the evidence comes from kernel traces rather than text alerts from metrics, logs and spans."
- **Method to borrow:**
  - Their ablation layout (remove knowledge, remove flow, remove each helper) is a clean template. Our no-blueprint vs correct-blueprint condition matches their "w/o SOP knowledge".
  - Their idea of turning a procedure into one executable unit supports our choice to put the decision rule inside a tool.
  - Report the step limit and how many runs hit it. They did not, and we should.
- **Compare with our results:**
  - Their SOP effect is +38.7 points on the LA/TA average, GPT-3.5 (p. 8). We can set our correct-vs-no-blueprint gap next to it, with a caveat: different metric, data and model.
  - Their selection is embedding top-k on SOP names. Our selector accuracy is the comparable number, and they report none.
  - They have no wrong-procedure condition. Ours shows what happens when guidance is wrong, which is a new result relative to this paper.
- **Weakness or reviewer comment of ours it helps fix:** no PLAN.md ids given to me, so ids are to verify.
  - Reviewer threat 1: "Blueprints are just SOPs, already done by Flow-of-Action." Answer: mechanism and decision rule, verdict tools validated on labelled runs, kernel-trace evidence, wrong-blueprint test, frozen held-out test set, and 74 blueprints over 79 problems vs 9 fault types.
  - Reviewer threat 2: "Why hand-write 74 blueprints when an LLM can generate SOPs?" Answer: their own generated SOP is "not highly precise" (p. 5) and is never evaluated. We could add a small generated-blueprint baseline if time allows.
  - Reviewer threat 3: "Your gains may come from leakage between blueprints and the test faults." Flow-of-Action has the same risk and does not address it. Our frozen dev/test protocol with a held-out test set is the answer, and we should state it plainly.
  - Reviewer threat 4: "Single run, no variance." We should avoid repeating their gap and report repeats.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to **agentic RCA with encoded expert knowledge**. This is the nearest published design to our blueprints plus selector. SOP = blueprint (much thinner). `match_sop` = our selector (embedding only). `generate_sop_code` + `run_sop` = our blueprint tools (theirs are LLM-written at run time, ours are fixed). JudgeAgent = our verdict line (theirs is an LLM opinion, ours is a deterministic tool output).
- **Observability data:** they use metrics, logs and traces, but only as text alerts produced by rules, keywords and span errors (pp. 3-4, 9-10). There are no kernel traces and no OS-level signals. Faults are pod-level CPU/memory stress, pod failure and network faults (p. 7). Most of these would show up in kernel events (scheduling delay, TCP retransmits), which their pipeline cannot see in that form.
- **Performance analysis:** CPU and memory stress and network delay or bandwidth are performance faults. So the task overlaps with ours, but the evidence layer differs.

## To verify

- Page range of the paper in the WWW Companion '25 proceedings (not printed in the PDF).
- Whether a later arXiv version (v2+) exists with changes. I read v1 (p. 1).
- The dataset at https://benchmark.aiops.cn/ (p. 7): is it public, and how are the 90 incidents split per type?
- The values read from Figure 7 are approximate readings from the plot.
- Why Reflexion's APL exceeds the stated 20-step limit (Table 3 vs p. 8).

## Terms

- SOP (Standard Operating Procedure): a written list of steps that engineers follow to diagnose or fix a known kind of incident.
- SOP flow: Flow-of-Action's fixed order of tool steps for using SOPs (match, generate if missing, turn into code, run, match past incidents), given to the LLM as a prompt.
- ReAct: an LLM agent loop that alternates a thought, an action (tool call) and an observation (tool result).
- Reflexion: a ReAct variant where the agent reflects in words on failed attempts and retries.
- Chain-of-Thought (CoT): prompting an LLM to write out its reasoning steps before the answer.
- Action set: in Flow-of-Action, a short list of candidate next actions with reasons, built before the agent picks one.
- Multi-agent system (MAS): several LLM agents with different roles that work together on one task.
- RAG (retrieval-augmented generation): fetching relevant documents by similarity search and adding them to the LLM prompt.
- Embedding: a vector of numbers that represents text, so similar texts have nearby vectors.
- Top-k retrieval: returning the k most similar items from a search.
- ChaosMesh: an open-source tool that injects faults (CPU stress, network delay, pod kill) into Kubernetes workloads.
- Online Boutique: Google's open-source demo e-commerce app made of about 10 microservices, used as a test system.
- DeepFlow: an eBPF-based observability tool that collects network-level traces and metrics without code changes.
- LA / TA (Location / Type Accuracy): Flow-of-Action's scores for naming the right faulty component and the right fault type, with a small penalty for wrong extra answers.
- APL (Average Path Length): the average number of agent steps per diagnosis, counted only over runs that finished within the step limit.
- K8SGPT / HolmesGPT: open-source LLM tools that diagnose Kubernetes problems, used here as baselines.
- SRE (Site Reliability Engineer): an engineer responsible for keeping production services running and fixing incidents.
