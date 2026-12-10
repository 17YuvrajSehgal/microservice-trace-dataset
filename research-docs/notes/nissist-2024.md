# Nissist: incident mitigation copilot based on troubleshooting guides (TSGs)

## Citation

- **APA:** An, K., Yang, F., Lu, J., Li, L., Ren, Z., Huang, H., Wang, L., Zhao, P., Zheng, L., Kang, Y., Ding, H., Lin, Q., Rajmohan, S., Zhang, D., & Zhang, Q. (2024). Nissist: An incident mitigation copilot based on troubleshooting guides. *arXiv preprint* arXiv:2402.17531v2.
- **In-text:** (An et al., 2024)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/nissist-2024/paper.pdf`
- **Version:** preprint (arXiv:2402.17531v2 [cs.SE], 10 May 2024, p. 1). The paper calls itself "Work in progress, code will be released later" (p. 1, footnote). The page layout looks like a conference demo track, but no venue is printed. If a published version exists, page numbers may differ.
- **Cite key:** an2024nissist

```bibtex
@article{an2024nissist,
  author  = {An, Kaikai and Yang, Fangkai and Lu, Junting and Li, Liqun and Ren, Zhixing and Huang, Hao and Wang, Lu and Zhao, Pu and Zheng, Lingling and Kang, Yu and Ding, Hua and Lin, Qingwei and Rajmohan, Saravan and Zhang, Dongmei and Zhang, Qi},
  title   = {Nissist: An Incident Mitigation Copilot based on Troubleshooting Guides},
  journal = {arXiv preprint arXiv:2402.17531},
  year    = {2024},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest prior work on "written expert procedure + LLM agent". Microsoft turns free-text TSGs into a graph of small JSON nodes (intent, action, linker) and an agent walks that graph, running queries and following the linker to the next node. Our blueprints are also written procedures with tools, so a reviewer will ask "how is this different from Nissist?". Use it in related work and in the method section to state the difference: our procedure ends in a tested decision rule over kernel-trace evidence, and we evaluate it on 1079 labelled runs with a held-out test set, while Nissist reports one small user study with 5 incidents.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Tool / system demo (short, 3 pages of text + references) |
| Data source | Microsoft internal TSGs and incident mitigation history from Microsoft's incident management platform (p. 1-2) |
| Scope (country, system, domain) | Microsoft cloud services, incident mitigation by on-call engineers (OCEs) |
| Period | Motivating analysis: ~1000 high-severity incidents "in the recent twelve months" (p. 1). User study period not given |
| Sample size (N, unit) | User study: 20 OCEs, 5 incidents (p. 3). Size of the knowledge base (number of TSGs, nodes) not given |
| Main method | LLM converts unstructured TSGs into structured TSGs, then into JSON knowledge nodes; multi-agent loop (intent interpreter, node retriever + selector, action planner, execution engine, expert-model post processor) |
| Evaluation (metric, baseline) | Success rate (SR), human intervention (IR), turns, TTM reduction vs manual mitigation (p. 3) |
| Main finding (one line, with number) | TTM reduced by 98.93% (simple) and 94.85% (hard) vs manual; full-automation SR 77.19% (simple) and 52.63% (hard) (p. 3, Table 1) |

## Section-by-section notes

### Abstract

- Problem: TSGs exist, but they are "often unstructured and incomplete" and need manual reading by OCEs, which causes on-call fatigue, worst for new hires (p. 1).
- Proposal: Nissist uses an LLM to pull knowledge out of unstructured TSGs and incident mitigation history into a knowledge base, and a multi-agent system to read OCE intent, retrieve knowledge and give step plans (p. 1).
- Claim: user experiments show Nissist "significantly reduce[s]" TTM (p. 1). Demo at aka.ms/nissist_demo (p. 1).

### 1. Introduction

- Setting: automated pipelines fix frequent, easy incidents. High-severity ones still need a human OCE. Teams write down common steps in TSGs (p. 1).
- Motivating number: across ~1000 high-severity incidents in the last 12 months, incidents that had a TSG had a 60% shorter average TTM than those without (p. 1). This is a correlation only. Incidents with a TSG are probably also the more common, better-understood kinds, so the 60% is not the causal effect of the TSG.
- Problems with TSGs: unstructured format, varying quantity, written for internal use, hard for new hires, hard when several teams are involved, and some are outdated (p. 1).
- Second knowledge source: the incident mitigation history that OCEs write on the internal platform (p. 1).
- Prior work they position against: AutoTSG [18] fine-tunes models to extract knowledge from TSGs; [9, 2] (Xpert, RCACopilot) find relevant TSGs for RCA. Their critique: unstructured TSGs limit fine-tuning, and hard incidents still need people (p. 1).
- Contributions (p. 1): (1) rigorous TSG criteria, used by the LLM to rewrite TSGs into a structured form, and also as a writing guide for OCEs; (2) a knowledge base of "discrete executable nodes" taken from TSGs and mitigation history; (3) a multi-agent system (built on the AutoGen idea [24]) that interprets queries, retrieves nodes and plans actions "in a semi-automated manner".

### 2. System Overview

- Flow (Fig. 1, p. 2): incident arrives, automation tools try first. If not solved, the OCE chats with Nissist. Nissist is "designed to mitigate incidents in a fully automated manner", but actions with no matching execution function are handed to the OCE. Executable actions go to the execution engine, whose output ("insights") starts the next round. This is the "automative iteration" loop (p. 2).
- Each module is an LLM agent. They "concurrently communicate" (p. 2). Which LLM is used for the main agents is not stated. GPT-4 is only mentioned as an example of a general LLM that lacks domain knowledge (p. 3).

### 2.1 Constructing the Knowledge Base

How TSGs are structured (the core detail for us):

- Step 1, rewrite. They wrote "quality criteria" and use an LLM to reformat each raw TSG into a structured TSG with five parts: **background, terminology, FAQ, flow, appendix**. "Flow" is the ordered list of action steps (p. 2). The criteria themselves are not shown.
- Step 2, parse into nodes. A parser LLM turns structured TSGs into **knowledge nodes**. Each node is JSON with four fields: **type, intent, action, linker** (p. 2).
  - **intent**: what the node is for. It is the only field that is indexed for retrieval ("indexing context", citing FAISS [4]); a match returns the whole node (p. 2).
  - **action**: in the example, a code block, a Kusto query with parameter placeholders (p. 3, Fig. 2).
  - **linker**: conditional text that maps the outcome of the action to the intent of the next node, e.g. "If the monitor shows consistent zeros in last 30 minutes ... you should check if other clusters are affected" (Fig. 2, p. 3).
  - **type**: listed but never explained. Values are not given.
- So the graph is implicit: edges are natural-language "if outcome X, then go to intent Y" statements, resolved by retrieval at run time, not stored pointers.
- Why nodes and not chunks: the right action may not be lexically or semantically similar to the query, and chunking breaks the step order, especially when one flow spans several TSGs (p. 2).
- Claimed benefit: node granularity lets the system find links between TSGs, including cross-team flows that no single raw TSG contains (p. 2; Fig. 2 case 3b).
- Enhancer: an LLM module reads incident mitigation history (OCE discussions) to add steps that are missing or outdated in TSGs (p. 2). How conflicts between a TSG and history are resolved is not said.

### 2.2 Multi-Agent System (title spelled "Muti-Agent" in the paper, p. 2)

How nodes are retrieved and executed:

- **Intent Interpreter**: decides if Nissist should step in, steers the OCE to a troubleshooting topic, rewrites the query into a clear intent, and asks the OCE to confirm if needed (p. 2).
- **Node Retriever**: the clarified intent is the query; it is compared against the indexed "intent" field of every node; top-k nodes come back (p. 2). The value of k, the embedding model and the similarity measure are not given (FAISS is cited, so likely dense vectors; to verify).
- **Node Selector**: an LLM picks the most relevant nodes from the top-k, because "semantic discrepancies may exist despite specific matched keywords" (p. 2). It can keep several nodes to enrich context. If none fits, Nissist says the incident is out of scope and hands back to the OCE (p. 2). This is an explicit abstain path.
- **Action Planner**: the "central and critical component" (p. 2). It recommends actions from the selected nodes plus memory (chat history, incident info; Fig. 1). They reject a fully automatic ReAct-style loop [26, 21, 7] because tools cannot cover every incident and a wrong plugin call or skipped step is a risk; so planning is semi-automated "for the security purpose" (p. 2-3). For incidents covered by TSGs it emits sequences that the execution engine can run without OCE input (p. 3).
- **Execution engine**: plugins, APIs, or an LLM code generator such as TaskWeaver [16]. It runs the action and analyses the output to produce insights (p. 3). In the example the planner fills service parameters into the Kusto query placeholder (p. 3).
- Next step: the insight is matched against the node's linker, which produces a new intent, which is retrieved again (p. 3). So execution is: retrieve node, fill action, run, compare result with linker text, form next intent, repeat until mitigated or a human is needed.
- **Post Processor**: they say self-reflection [19, 25] with a general LLM risks hallucination in this domain. They add a LLaMA2 model fine-tuned (SFT) on Microsoft Cloud documentation [23] as an "expert model" that corrects the output (p. 3). Where exactly it sits (Fig. 1 puts it on the non-executable action path to the OCE) and how often it changes anything is not reported.

### 3. User Experiments and Case Study

- Design (p. 3): 20 OCEs (mix of new-hire and experienced, footnote 1), 5 incidents, labelled simple or hard "based on their mitigation history". Simple does not mean automatable. Each OCE handles all 5. Each OCE does each incident with only one method (Nissist or manual). Assignment is balanced so each incident gets the same number of Nissist and manual attempts. Each session took about 30 min to 1 hour per OCE (footnote 2).
- Metrics (p. 3): SR = incident mitigated without human intervention; IR = share of steps needing human intervention; Turns = number of mitigation turns; TTM reduction vs manual.
- Results: see Table 1 below.
- Case study (Fig. 2, p. 3): "Service A to Service B connection is lost." Node 1 runs a network-monitor Kusto query; output "mostly zeros in the last 30 minutes"; linker says genuine problem, check other clusters. Node 2 counts incidents in other clusters. Branch 3a (inner TSG): count > 1, check TCP connectivity of all virtual IP endpoints. Branch 3b (cross TSG): failover to a new monitor, using a node from a different TSG. Note: in the figure both 3a and 3b start from "The incident count is more than one", while node 2's linker says the new-monitor path is for count = 1. This looks like an error in the figure, or the figure is simplified.
- They say OCEs used to struggle to find such knowledge in other TSGs, which "often did not list such knowledge in their titles" (p. 3).

### 4. Conclusion

- Restates the system and claims reduced TTM and "significantly alleviated OCE workload" (p. 3). No limitations section, no future work section beyond "work in progress" (p. 1).

### References (p. 4)

- Key related works it cites: AutoTSG [18] (ESEC/FSE 2022), TSG recommendation [8] (ESEC/FSE 2020), Xpert [9], RCACopilot-style RCA [2], TaskWeaver [16], AutoGen [24], ReAct [25, 26 are the same paper listed twice].

## Tables and figures explained

- **Figure 1 (p. 2), viewed as image.** Left: incident, automation tools, "Solved?" check, OCE fallback. Middle: the online loop (intent interpreter, node retriever, node selector, action planner, execution engine with plugins/APIs/tools; insights feed back to the interpreter). Below: expert model (Microsoft Cloud) on the non-executable action path, memory (chat history, incident info). Right: offline processing (unstructured TSGs, parser, knowledge base, enhancer, incident mitigation history). Pink boxes are LLM modules: interpreter, retriever, selector, planner, parser, enhancer, expert model. Meaning: almost every step is an LLM call; only the execution engine is deterministic.
- **Figure 2 (p. 3), viewed as image.** Shows the JSON node with intent/action/linker, the linker text driving the next intent, and the cross-TSG jump (right panel: nodes from TSG A and TSG B, with an edge from a TSG A node to a TSG B node). Meaning: the "graph" emerges from linker text plus retrieval. See the count > 1 inconsistency noted above.
- **Table 1 (p. 3), viewed as image.**

  | Category | SR | IR | Turns | TTM ↓ |
  | --- | --- | --- | --- | --- |
  | Simple | 77.19% | 11.28% | 2.56 | 98.93% |
  | Hard | 52.63% | 15.79% | 5.74 | 94.85% |

  What the numbers mean:
  - SR: about 3 in 4 simple-incident sessions and about 1 in 2 hard ones finished with no human step. So in about half the hard cases the OCE still had to act.
  - IR: about 1 step in 9 (simple) and 1 in 6 (hard) needed a human.
  - Turns: hard incidents take about twice as many rounds (5.74 vs 2.56).
  - TTM reduction of 98.93% means Nissist took about 1% of the manual time (a 60-minute manual mitigation would become about 40 seconds). With 2.56 turns that include running queries, this is very hard to believe. It probably counts only some part of the time, or the manual baseline includes long search time. The paper does not say how TTM was measured.
  - The percentages do not fit simple fractions of the design. With 20 OCEs, 5 incidents and a 50/50 split, there are about 50 Nissist sessions. 77.19% = 44/57 and 52.63% = 10/19 or 20/38, which do not match obvious counts. The number of simple vs hard incidents is not given. So the unit of SR is unclear.
  - No variance, no confidence intervals, no significance test, no per-incident breakdown.

## Key findings to cite (with page numbers)

- Incidents with TSGs had 60% shorter average TTM than those without, over ~1000 high-severity incidents in 12 months (p. 1).
- Structured TSG format: background, terminology, FAQ, flow, appendix; "flow" is the ordered steps (p. 2).
- Knowledge node = JSON with type, intent, action, linker; only intent is indexed; linker connects action outcomes to next-step intents (p. 2).
- Retrieval: clarified intent vs node intent, top-k, then an LLM selector; no relevant node means out of scope, hand to OCE (p. 2).
- Semi-automated planning chosen over ReAct-style full automation for safety (p. 2-3).
- Expert model: LLaMA2 fine-tuned on Microsoft Cloud docs as post processor (p. 3).
- 20 OCEs, 5 incidents; TTM reduction 98.93% (simple), 94.85% (hard); SR 77.19% / 52.63%; IR 11.28% / 15.79%; turns 2.56 / 5.74 (p. 3, Table 1).

## Quotable sentences

> "TSGs are often unstructured and incomplete, which requires manual interpretation by OCEs, leading to on-call fatigue and decreased productivity, especially among new-hire OCEs." (p. 1)

> "Chunking TSGs in retrieval methods can result in the disruption of this sequence, particularly when certain steps are spread across multiple TSGs and collectively represent the entire flow of steps." (p. 2)

> "“Linker” connects the outcomes of taking current actions to the intents of next step nodes." (p. 2)

> "If no relevant node is found, it indicates current incident exceeds Nissist's scope and informs OCEs for intervention." (p. 2)

> "Fully automated plugins or tools cannot handle all incidents due to their complexity, risking wrong plugin invocation or omission of execution steps by the planning module." (p. 2)

## Methodology weaknesses and things glossed over

- Tiny evaluation: 5 incidents, 20 OCEs (p. 3). No list of incidents, no fault types, no split between simple and hard counts. Results cannot generalise.
- No ablation. We do not learn what the structured TSG, node format, selector, enhancer or expert model each add. The most interesting claim (nodes beat chunks) is never tested.
- No retrieval metrics (accuracy of node retrieval/selection, how often the wrong node is picked).
- Only baseline is manual mitigation. No comparison with plain RAG over raw TSGs, or an LLM with no TSG, or AutoTSG / prior TSG recommenders.
- TTM reduction of ~95-99% is not explained (how timed, live vs replay, whether manual time includes TSG search). It is likely inflated.
- SR "without human intervention" is measured in a user study where a human is present; how the human was kept out is not described.
- Possible bias: the TSGs used to build nodes may be the ones written for these exact incidents. No held-out or leakage discussion. Incidents chosen by the authors.
- Which LLM runs the agents is not stated. No cost, latency or token numbers.
- The "quality criteria" for TSGs are not given. The quality of the LLM rewrite of TSGs (errors, dropped steps) is not checked.
- "type" field never explained; k never given; embedding model never given.
- Expert model contribution not measured.
- The 60% TTM motivation is correlational (p. 1).
- Fig. 2 branch 3b condition contradicts node 2's linker (count > 1 vs count = 1).
- Work in progress, code not released (p. 1). Not reproducible.

## Open questions the paper leaves

- Do structured nodes beat chunked RAG over the same TSGs? — Our wrong / no-blueprint conditions are a related test: we measure how much the written procedure helps, on labelled data.
- How often does retrieval pick the wrong node, and what happens then? — Our "agent with wrong blueprint" condition measures exactly the cost of a wrong procedure.
- Can the procedure be checked against ground truth, not just user time? — Yes in our setting: 1079 labelled runs and a frozen held-out test.
- How good is the LLM's automatic rewrite of TSGs? — We write blueprints by hand from evidence; we could report the effort, but we do not test automatic extraction.
- Does it work beyond Microsoft and beyond metric/Kusto queries? — Our work covers kernel traces, which TSG systems do not touch.
- How much do the runs cost? — We report cost; they do not.

## How we can use it

- **Related-work sentence (draft):** "Nissist (An et al., 2024) converts Microsoft's troubleshooting guides into JSON nodes with an intent, an action and a linker to the next step, and lets an LLM agent retrieve and run these nodes; it was evaluated in a user study with 20 engineers on five incidents. Our blueprints also encode expert procedure, but each ends in a tool with a decision rule over kernel-trace evidence, and we score them on 1079 labelled runs with a held-out test set."
- **Method to borrow:**
  - The explicit out-of-scope path (no relevant node, hand back) is like a selector "abstain". If our selector has no abstain, a reviewer may point to this.
  - The intent / action / linker split is a clean way to describe our procedure steps. Our "verdict line" plays the linker role, but it is computed by a tool, not matched by an LLM.
  - Cross-guide linking (3b) maps to a question for us: can one blueprint hand off to another (e.g. CPU cap leads to throttling then to latency)?
- **Compare with our results:**
  - Their knowledge is in metrics/log queries (Kusto) over a live cloud; ours is kernel traces (LTTng) of microservices and controlled programs. Different modality, different depth.
  - They measure time saved for humans; we measure correctness of root cause against labels. Our numbers are not directly comparable, but ours are checkable.
  - Their retrieval is per-step (one node at a time); our selector picks one whole blueprint per problem. Granularity differs; a reviewer may ask why we do not retrieve at step level.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me; to map. Threats a reviewer could raise based on this paper:
  - "Blueprints are just TSGs/runbooks; what is new?" Answer: tested decision-rule tools, evidence from kernel traces, and a labelled benchmark with held-out test.
  - "Who writes the blueprints, and how much effort?" Nissist automates TSG extraction with an LLM; we write by hand. We should report authoring effort and whether blueprints could be generated.
  - "Blueprints were written while looking at the same data" (leakage). Nissist ignores this; we must show our frozen dev/test protocol handles it.
  - "Industry relevance": Nissist has real OCEs; our anonymised line-card case is our answer.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA with encoded expert procedure: a direct link. Nissist is the TSG-graph version of our blueprint idea, at the mitigation stage rather than root-cause stage.
- Observability data: its actions are Kusto queries over monitoring data (network monitor values, incident counts) (p. 3). No traces, no kernel data.
- Kernel tracing: no link. The paper never uses kernel or app traces.

## To verify

- Whether this preprint was later published (venue, pages, DOI). Layout suggests a conference demo track, but no venue is printed.
- Which LLM runs the main agents (not stated; GPT-4 only mentioned as an example, p. 3).
- Retrieval details: k, embedding model, use of FAISS (only cited, p. 2).
- How SR/IR percentages were computed (denominators do not match 20 OCEs x 5 incidents).
- Whether the demo (aka.ms/nissist_demo) or code were ever released.

## Terms

- TSG (troubleshooting guide): a team-written document telling on-call engineers how to investigate and fix a known kind of incident.
- OCE (on-call engineer): the engineer who is paged and must handle an incident while on duty.
- TTM (time to mitigate): time from incident start to when its impact is stopped, not necessarily when the root cause is fixed.
- Incident mitigation: actions that stop the customer impact of an incident, such as failover or restart, which may come before root-cause analysis.
- Knowledge node: in Nissist, one small JSON record (type, intent, action, linker) taken from a TSG step.
- Linker: the part of a node that says which next step to take depending on the result of the current action.
- Intent (in retrieval): a short statement of what a step is for, used as the search key to find the step.
- Top-k retrieval: returning the k most similar items to a query from an index.
- Kusto query: a query in KQL, Microsoft's query language for log and telemetry data stores.
- Execution engine: the part that actually runs a suggested action (plugin, API call, generated code) and returns the output.
- Expert model: a smaller LLM fine-tuned on domain documents, used here to correct the main LLM's answers.
- SFT (supervised fine-tuning): training a pre-trained model further on labelled examples from one domain.
- Semi-automated planning: the agent runs steps it has tools for and hands the other steps to a human.
- Cross-TSG flow: a fix path whose steps come from more than one troubleshooting guide.
