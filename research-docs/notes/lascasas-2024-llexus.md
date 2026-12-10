# LLexus: turning troubleshooting guides into executable plans with an LLM agent

## Citation

- **APA:** Las-Casas, P., Kumbhare, A. G., Fonseca, R., & Agarwal, S. (2024). LLexus: an AI agent system for incident management. *SIGOPS Operating Systems Review*, 58, 23–36. (Venue, volume and pages come from the PDF file metadata "SIGOPS Oper. Syst. Rev. 2024.58:23-36" and the printed page numbers 23–36. Issue number and DOI are not printed in the paper. To verify.)
- **In-text:** (Las-Casas et al., 2024)
- **PDF:** `research-docs/papers/round1/LasCasas_2024_LLexus.pdf`
- **Version:** Appears to be the published version (journal page numbers 23–36 are printed at the foot of each page). The paper itself does not print a venue name, DOI or copyright block. To verify.
- **Page numbers in these notes:** "p. X" = PDF page (1–14). Printed page = PDF page + 22 (PDF p. 1 = printed p. 23).
- **Cite key:** lascasas2024llexus

```bibtex
@article{lascasas2024llexus,
  author  = {Las-Casas, Pedro and Kumbhare, Alok Gautum and Fonseca, Rodrigo and Agarwal, Sharad},
  title   = {LLexus: an AI agent system for incident management},
  journal = {SIGOPS Operating Systems Review},
  year    = {2024},
  volume  = {58},
  number  = {},
  pages   = {23--36},
  doi     = {}
}
```
(journal/volume/pages from PDF metadata, number and doi unknown: to verify)

## Why it matters for our paper (2–4 lines)

LLexus is the closest "expert procedure document -> LLM -> executable flowchart" work from Microsoft. Its troubleshooting guides (TSGs) play the same role as our blueprints: written expert knowledge that guides diagnosis. It is useful for the related-work section (knowledge encoding: TSG/runbook vs blueprint), the method section (why we use deterministic tools with a verdict line plus an LLM, and why tools are fixed in advance), and the discussion of cost (offline plan vs online ReAct agent). Its evaluation is very weak (3 case studies, no accuracy), which is a contrast we can use.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method / system paper with case studies (early-stage, "not a comprehensive evaluation", p. 8) |
| Data source | 54 internal TSGs of one Microsoft team (characterisation only, p. 3); 2 public Azure Service Fabric TSGs + 1 internal TSG (case studies, p. 8–11) |
| Scope (country, system, domain) | Cloud incident management at Microsoft; a hybrid-cloud SaaS product (p. 2); Azure Service Fabric |
| Period | Not stated. LLM prices checked May 5, 2024 (p. 10) |
| Sample size (N, unit) | 3 TSGs turned into plans; 10 repeated plan generations for 1 TSG (p. 9) |
| Main method | Offline LLM planner (tool selection, plan schema extractor, step details extractor, LLM self-validation + rule-based plan compiler) turns a TSG into a BPMN-like flowchart; a deterministic executor runs it per incident (p. 3–8) |
| Evaluation (metric, baseline) | Qualitative plan inspection; token cost per planner component; a modelled cost curve vs an "online" LLM approach (p. 10–12). No accuracy, no MTTM, no executed incidents |
| Main finding (one line, with number) | Generating a plan costs $0.60 and $1.71 for the two public TSGs with GPT-4-Turbo; modelled offline planning beats per-incident online LLM use after about 3 incidents (p. 10–12) |

## Section-by-section notes

### Abstract
- TSGs help engineers mitigate incidents but are long, rely on "tribal knowledge" and vary in quality (p. 1).
- LLexus uses LLM agents to turn TSGs into executable plans in a planning phase. Plans are flowcharts with tasks and decision points. An executor runs them when an incident occurs; humans are needed only for physical actions (p. 1).
- Claimed key findings: LLexus improves readability of TSGs, and using LLMs only at planning time cuts LLM cost and the effect of errors (p. 1). Note: readability improvement is never measured in the paper (see weaknesses).

### 1. Introduction
- TSGs reduce time to mitigation (TTM). Cites Shetty et al. [27]: over 50,000 TSGs used by over 60,000 engineers at Microsoft, and a strong correlation between having a TSG and TTM (p. 1).
- Footnote: run books, playbooks and MOPs are the same kind of document (p. 1).
- TSGs look like flowcharts: instructions, tools, examples, decision points, cross-references to other TSGs (p. 1).
- Writing TSGs as code (e.g. notebooks) raises the bar so much that understaffed on-call teams may abandon it (p. 1).
- Shetty et al. found quality problems in over 4,000 TSGs: incomplete info, broken links, wrong or missing info (p. 1).
- A naive approach (prompt an LLM to solve the incident with the TSG) "did not work reliably" (p. 1). Three reasons: TSG quality (imprecise language, assumed knowledge, ill-specified tools, missing inputs/outputs, outdated info); LLM variability and hallucination, which makes teams unwilling to trust it; and LLM cost per incident (p. 1–2). No numbers are given for this naive failure.
- Their approach: use the LLM in a planning phase, with a human, to improve the TSG until it can become a precise plan. Plan execution "does not require an LLM" except inside steps (e.g. extracting an ID from a log) (p. 2).
- Two claimed advantages: better TSGs for humans and machines; lower LLM cost and less hallucination impact by front-loading the LLM (p. 2).

### 2. Background: TSGs and incident management
- Two incident kinds: human-generated and machine-generated (monitor thresholds) (p. 2).
- Machine-generated incidents usually map directly to a TSG by name (e.g. "network interface down"). LLexus relies on this existing mapping and does not do TSG selection (p. 2). Prior work [12] maps incidents to TSGs.
- A TSG has steps, some run commands, some depend on earlier results (p. 2).
- Mitigation comes first; root cause is "usually a separate process" that can take longer (p. 2). So LLexus is about mitigation, not RCA as we do it.
- Engineers annotate the incident log with steps and outcomes (p. 2).
- Being deployed for a Microsoft hybrid-cloud SaaS product. Team reasons: TSGs are long; TSGs change often so code automation is too costly; many incidents cause high MTTM and stress (p. 2).

#### 2.1 Examining TSGs
- 54 TSGs of one team (p. 3).
- Length: median 815 words, largest over 5,500 words (p. 3, Fig. 1).
- Readability: some need up to about 20 years of education by Flesch-Kincaid grade level (p. 3, Fig. 2).
- Edits: median 8 commits, some over 60; median 19 days between commits (p. 3, Fig. 3).
- Argument: for a young, fast-changing product, editing a human-readable TSG is easier than rewriting automation code weekly (p. 3).

### 3. Overview of LLexus
- Two parts: offline Planner (Plan Extractor), run when a TSG is created or changed; online Executor, run per incident (p. 3, Fig. 4).
- Executor fetches the plan, gathers incident info, runs tools, makes decisions, annotates the incident log for auditing (p. 3).
- Plus a Plan Compiler and Plan Validator to check completeness and executability (p. 3).
- Design choices (p. 3–4):
  - Plans made at TSG authoring time, not incident time (cost and MTTM).
  - Plans made iteratively: high-level first, then step details (to limit hallucination).
  - Engineers audit the plan when it is generated.
  - "The TSG is the source of truth" (p. 4): if the plan is wrong, edit the TSG and rerun, never edit the plan.
  - Execution uses existing team-specific tools (log retrieval, reboot host), not generic SSH. Reasons: cost, fewer hallucinations, and no unrestricted production access (p. 4).
- Toy TSG for web server latency with CPU > 60% rule, scale up, wait an hour, loop (p. 4).

#### 3.1 Planner
- Runs in rounds with a human in the loop; after each round the engineer may update the TSG using the plan and feedback (p. 4).
- 3.1.1 Plan: a directed graph inspired by BPMN. Solid edges = control flow, dashed edges = data flow. Step types: action (runs a tool, exactly one next step), condition (2+ next steps with expressions, e.g. CPU > 60), event (external action or timer). Cycles allowed. Every step except the last needs a next step (p. 4–5, Fig. 5).
- 3.1.2 Tools: script tools (Python, PowerShell, Azure commands, log queries), split into retrieval tools and action tools; and semantic tools, which are LLM prompts for things like extracting info from logs or routing decisions (p. 5).
- 3.1.3 Plan Compiler: rule checks, e.g. every action has a tool, all steps reachable, condition expressions valid, every step input comes from a previous step, the incident, or a fixed value (p. 5). They argue these failures are also problems a human following the TSG would hit (p. 5).

#### 3.2 Executor
- Triggered per incident; "all it does is to blindly follow each step defined by the plan" (p. 5).
- Handles infrastructure and authentication for PowerShell, Kusto, Python, etc. (p. 5).
- Semantic tools run an LLM inside one step only, "not across steps", to keep execution deterministic (p. 6).
- Stateful pause/resume via Azure Durable Functions for manual steps and long waits (p. 6).
- 3.2.1 Deterministic execution: contrasts with a ReAct RCA agent (Roy et al. [23], same group). ReAct can take unexpected paths, give wrong answers, and grow context and cost. LLexus moves most cost to plan extraction. Honest limit: "this approach can only be applied to known issues that have a well-defined set of steps" (p. 6). Unknown issues may still need a ReAct agent.

### 4. Multi-step plan generation
- Four LLM components, with validation after each (p. 6, Fig. 6).
- 4.1 Tool selection: given the TSG and the full tool list, pick relevant tools using chain-of-thought; output JSON (p. 6). "Our experiments have shown" that giving a tool set improves plans, but no data is shown (p. 6). Tool descriptions must have name, purpose, input parameters (name, description, required), outputs (name, description) (p. 6).
- A validation step checks the tool list and returns a valid flag plus reasons and fixes; retry until valid or a limit is reached; feedback goes to the TSG writer (p. 6–7). They admit self-validation of LLMs is an open question [31] but say it worked here "as the TSGs are fairly well-structured by design" (p. 6).
- 4.2 Plan schema extractor: first a high-level graph (step description, type, next steps, condition expressions). Validation checks rules (one next step for actions, valid expressions, all TSG paths covered, steps self-contained). On re-run, the previous plan, reasons for rejection and fixes go back in the prompt (p. 7).
- 4.3 Step details extractor: per step, picks the tool, inputs and their sources, outputs. Gets the TSG, tool list, step description and the plan path so far (p. 7). If no tool fits, the LLM proposes a new tool (script or semantic, with a prompt for semantic tools) (p. 7). Validation checks tool relevance and that inputs are sourceable (p. 7).
- 4.4 Validation: a general self-reflection component (Reflexion [28]) given the response, goals, the TSG, and the Plan Compiler output (p. 7).

### 5. Implementation
- Azure Functions in Python with REST APIs; Planner is three async Azure Functions orchestrated with Azure Queue and CosmosDB (p. 7).
- Semantic Kernel framework; GPT-4-Turbo via Azure OpenAI (p. 8).
- Each planner component makes one LLM request per call; total LLM calls scale with the number of plan steps (p. 8).
- Planner output is a JSON plan. Executor on Durable Functions; each step reads parameters from a state store, calls the tool (Kusto, PowerShell, Azure CLI), writes results back (p. 8).

### 6. Evaluation
- Openly says: "still in early phases", "we do not yet have a comprehensive evaluation" (p. 8). Wanted metrics (MTTM reduction, engineer hours, TSG quality at scale) are future goals (p. 8).
- Three case studies plus a cost analysis (p. 8).

#### 6.1 Case study: Service Fabric runtime upgrade fails due to BackupRestoreService
- Public TSG, PowerShell as the only tool. Linear 5-step plan generated in a single pass with no TSG edits (p. 8, Fig. 7).
- TSG gave commands for steps 2, 3, 5. For steps 1 and 4 (no command in TSG) the step details extractor proposed PowerShell commands from GPT-4's own knowledge of Service Fabric (p. 8–9). They suggest RAG or fine-tuning for other domains (p. 9).
- No check is reported that the invented commands for steps 1 and 4 are correct or were run.

#### 6.2 Case study: Service Fabric periodic backups stop
- Public TSG with conditions and a timer event (wait 2 minutes) (p. 9, Fig. 8).
- Needed one extra round. The first plan added an "Escalate issue" step the TSG did not intend; the authors added lines to the TSG saying what to do when the cluster version is different or no issue is found. The new plan replaced escalation with "Close the investigation" (p. 9).
- Side effect: regenerating reordered two steps whose order the TSG did not fix. "Unrelated changes in the TSG can lead to alterations in the generated plan" (p. 9).
- Determinism check: 10 plans generated from the updated TSG all had the same structure; only wording differed (p. 9). This is one TSG, structure judged by the authors, no metric.
- Note: the text refers to "Figure 9b" for this reordering, but the backup case is Figure 8; Figure 9 is the network case (p. 9–11). A figure-numbering error.

#### 6.3 Case study: Unexpected behavior in network link (internal)
- Internal Azure TSG, details not disclosed (p. 9).
- Process: check if resources are under maintenance; if not, check logs and metrics and escalate to the physical network team (p. 9).
- Initial TSG was poor; the first plan only covered maintenance checks and missed the no-maintenance path; 12 steps (p. 10).
- "After multiple rounds" the TSG was improved; final plan 21 steps, 9 more (p. 10, Fig. 9). The new branch uses DGrep (log/metric retrieval), a semantic "Analyze logs" step, and an "Is link down?" condition leading to close or escalate (Fig. 9b, p. 11).
- Who edited the TSG (authors or the service engineers), how many rounds, and how long it took is not stated.

#### 6.4 Cost analysis
- GPT-4-Turbo prices: $0.01 per 1K input tokens, $0.03 per 1K completion tokens (checked May 5, 2024) (p. 10).
- Table 1 (Upgrade Failure): total $0.60; step details plus validation about 85% of cost (p. 10–11).
- Table 2 (labelled "Backup Stopped"): total $1.71, almost 3x; 10 steps vs 5; six step-details validation failures vs one plan-schema failure in case 1 (p. 11).
- Cost driven by number of steps and validation failures; better TSGs mean fewer retries (p. 11).
- Figure 10: cost vs number of incidents for one TSG, LLexus vs "online" approach. Assumptions: $1.15 per TSG processing (average of the two cases), the online approach pays the same per incident, and both pay $0.50 per incident to process about 500 KB (about 50K tokens) of logs (p. 11). LLexus breaks even "after very small number of incidents" (p. 11).

#### 6.5 Learnings
- Clear TSGs give better plans; the iterative loop helps improve TSGs; LLexus adapts to linear and branching plans (p. 12). All three are qualitative.

### 7. Related work
- Incident lifecycle: triage [5, 6, 8], diagnosis [3], mitigation [12, 33] (p. 12).
- Mining knowledge from incident reports [14, 25, 26], root-cause docs [24], TSGs [12, 27]. AutoTSG (Shetty et al. [27]) uses ML plus program synthesis to make executable workflows from TSGs; closest prior work (p. 12).
- LLM incident work [1, 2, 7, 13, 23]: Roy et al. ReAct RCA agent [23]; Xpert for KQL query recommendation [13] (p. 12).
- Nissist (An et al. [2]) uses TSGs plus past incidents as knowledge for an interactive copilot; Transposit [30] is a chat copilot. LLexus differs: human interaction only at plan-generation time, then execution without a human (p. 12).

### 8. Conclusion and future work
- Focus of this paper is the plan-generation agent; plan execution works but needs more engineering for different environments (on-prem/cloud, auth levels) (p. 13).
- Future work: small language models as drop-in replacements; TSG selection for customer-generated incidents by mining past incidents; learning TSGs from resolved incidents; acting earlier when a metric trends bad before it crosses a threshold (p. 13).

### References
- 35 references (p. 13–14). Relevant to us: [2] Nissist, [7] RCACopilot (EuroSys'24), [1] Ahmed et al. ICSE'23, [23] Roy et al. FSE'24 ReAct RCA, [27] AutoTSG, [12] TSG recommendation (ESEC/FSE 2020), [31] Valmeekam et al. on LLM self-critique.

## Tables and figures explained

All figures and tables below were viewed as page images.

- **Figure 1 (p. 3): length of 54 TSGs.** Bars are medians, error bars 5th–95th percentile. Word count axis is x10, so the bar near 80 is about 815 words (text) and the top whisker near 460 is about 4,600 words at the 95th percentile. Meaning: a typical TSG is a 3-page read; the long tail is a 15–20 page document. Letter count is x100. Image count is near zero, so TSGs are mostly text.
- **Figure 2 (p. 3): readability.** Flesch Reading Ease median about 56 (higher = easier; 50–60 is "fairly difficult"), with a 5th percentile near 10 (very hard). Grade-level indices (SMOG, Flesch-Kincaid, Coleman-Liau, ARI, Gunning Fog) have medians about 9–11 and whiskers to about 20. Meaning: the median TSG is not extreme; the problem is the hard tail. Standard readability formulas are poor measures of technical text with commands and identifiers, so this is a rough signal.
- **Figure 3 (p. 3): commit history.** Median 8 commits (whisker up to about 39); median 19 days between commits (whisker up to about 73). The text says "some have been updated over 60 times", but the 95th-percentile whisker for commit count is near 39, so the 60+ ones are above the 95th percentile. Meaning: TSGs change about every three weeks, which is the main argument against hand-coded automation.
- **Figure 4 (p. 3): architecture.** Offline planner loop with human and plan compiler; online executor triggered by the incident.
- **Figure 5 (p. 5): toy plan.** Shows action boxes with tool names, condition diamonds, a timer circle ("wait for an hour"), a loop back, and dashed data-flow edges from "Active Incident". Note: the diagram's first condition is "Is latency above threshold?", which is not in the toy TSG text. The planner added it from the tool list.
- **Figure 6 (p. 6): planner architecture.** Tools DB + TSG -> Tools Selection <-> Tools Validator; Plan Schema Extractor <-> Plan Validator; per step Step Details Extractor <-> Step Validator; outputs Final Plan and "Missing Tools Description".
- **Figure 7 (p. 8): plan for "Fabric upgrade fails".** Five PowerShell steps in a line, each with the exact command, inputs Partition Id, Node Name, Code Version from the incident or earlier steps.
- **Figure 8 (p. 10): backup failure plan, initial vs final.** Initial: "Identify Backup Issue" first; red edge goes to "Escalate issue" when backups are happening. Final: "Check SF Cluster Version" moved first (the reorder), and the "Yes, backups are happening" branch goes (green) to Close Incident. Meaning: one small TSG edit changed both a branch and the step order.
- **Table 1 (p. 10): Upgrade Failure cost.** Tool selector 1 call $0.02; plan schema 2 calls $0.07; step details 5 calls $0.25; validator 8 calls $0.26; total $0.60. I checked the arithmetic with the stated prices and it matches (e.g. 5 x (3,705 x $0.01 + 435 x $0.03)/1000 = $0.25). Step details plus validation = $0.51 of $0.60 = 85%.
- **Figure 9 (p. 11): network link plan, initial vs final.** Initial plan shows only maintenance-type branches (Type 1/2/3, contents hidden as "..."). Final adds the "No maintenance" branch: DGrep retrieval, semantic log analysis, "Is link down?", close or escalate. The figure hides the step contents, so the claimed 12 and 21 steps cannot be checked from it.
- **Table 2 (p. 11): labelled "TSG: Backup Stopped".** Tool selector $0.02; plan schema 1 call $0.03; step details 16 calls $0.93; validator 18 calls $0.73; total $1.71. Step details plus validation = 97% of cost. 16 step-detail calls for 10 steps fits the "six failures" in the text. Label problem: the text calls this "the second case study (Unexpected Behavior in Network Link)" (p. 11), but the table title, the "10 steps" (the network plan has 21) and "public TSGs" (p. 10) all point to the Backup case. Most likely a text error.
- **Figure 10 (p. 12): cost vs incidents.** Online (dashed) starts about $1.65 at 1 incident and reaches about $25 at 15: that matches $1.15 + $0.50 per incident. LLexus (solid) starts about $4 at 1 incident and reaches about $11 at 15, slope about $0.50 per incident. So the LLexus fixed cost in the plot is about $3.5, not the stated $1.15. The paper does not explain the gap (maybe several planning rounds are assumed). Lines cross near 3 incidents. Meaning: the result is a model built from assumptions, not a measurement. The online baseline is never run; its per-incident cost is simply set equal to one plan generation.

## Key findings to cite (with page numbers)

- Prior Microsoft study: over 50,000 TSGs used by over 60,000 engineers (p. 1, citing [27]).
- A naive "prompt the LLM with the TSG" approach "did not work reliably" (p. 1), but no numbers.
- 54 TSGs of one team: median 815 words, max over 5,500 words (p. 3).
- Median 8 commits per TSG, median 19 days between commits (p. 3).
- Plan cost $0.60 (5-step linear TSG) and $1.71 (10-step branching TSG) with GPT-4-Turbo (p. 10–11).
- Step details plus validation take about 85% of plan cost in case 1 (p. 11).
- 10 repeated plan generations for one TSG gave the same structure (p. 9).
- Network-link plan grew from 12 to 21 steps after multiple TSG revision rounds (p. 10).
- Modelled break-even against an online LLM approach after a small number of incidents (about 3 in Fig. 10) (p. 11–12).
- Approach limited to known issues with well-defined steps (p. 6).

## Quotable sentences

> "The TSG is the source of truth. If there are issues with the plan, the engineer edits the TSG and reruns the planner, rather than editing the plan." (p. 4)

> "While great for optimizing cost, it is important to note that this approach can only be applied to known issues that have a well-defined set of steps to be taken." (p. 6)

> "LLexus is still in early phases of development and deployment, as as such we do not yet have a comprehensive evaluation." (p. 8)

> "The use of LLMs is limited within a given step, and not across steps. This is to ensure that the executor remains deterministic and does not introduce non-determinism in the execution." (p. 6)

> "due the non-deterministic nature of large language models, unrelated changes in the TSG can lead to alterations in the generated plan." (p. 9)

## Methodology weaknesses and things glossed over

- No accuracy evaluation at all. No incidents are reported as executed end to end, no mitigation success rate, no MTTM, no comparison with engineers. The paper evaluates plan generation only, by the authors' eye.
- N = 3 TSGs, two of them short public ones. No claim generalises from this.
- The abstract says LLexus improves TSG readability, but readability is only measured on the original 54 TSGs (Fig. 2), never before vs after LLexus.
- "Our experiments have shown" that tool selection helps (p. 6): no data shown.
- The online baseline is not run. Its cost is assumed equal to a plan generation per incident (p. 11). A real ReAct agent could cost much more or much less. The 500 KB log figure is also assumed.
- Figure 10 does not match the stated $1.15 assumption (LLexus line starts near $4). Unexplained.
- Table 2 is described in the text as the network-link case but is titled and sized as the backup case. Section 6.2 points to Figure 9b instead of 8b. Sloppy reporting reduces trust in the details.
- Determinism test: one TSG, 10 runs, "same structure" judged informally, no metric (e.g. graph edit distance).
- Generated commands not in the TSG (case 1, steps 1 and 4) come from GPT-4's own knowledge. No check that they are correct. This is exactly the hallucination risk the design is meant to avoid.
- The human-in-the-loop TSG edits in case studies 2 and 3 were done by the authors, who know the system. The human effort (rounds, minutes) is not measured, yet it is the main cost of the method.
- Self-validation by the same LLM is acknowledged as an open question [31]; no ablation without validators.
- No data modality analysis: tools are Kusto, PowerShell, DGrep logs. The executor quality depends on these tools, which are not evaluated.
- Scope: mitigation of known, machine-generated incidents with a TSG already mapped. Not RCA of unknown problems. No TSG selection.

## Open questions the paper leaves

- Does executing the plan actually mitigate incidents correctly, and how often? Our work could answer the analogous question for diagnosis: we measure verdict accuracy on 1079 labelled runs.
- How much does the expert-procedure document help compared with no document? LLexus never tests "no TSG" or "wrong TSG". Our correct / wrong / no blueprint conditions answer this for RCA.
- How do you pick the right TSG when the incident does not name it (customer incidents)? Our selector addresses the same problem for blueprints.
- Is a deterministic plan as accurate as a free ReAct agent, at what cost? Our blueprint agent sits between: fixed tools with verdict lines, but the LLM still reasons. We could report cost and accuracy side by side.
- How does plan quality degrade with TSG quality? Not measured. We could test blueprint quality ablations (partial blueprints), but this is not in our current plan.
- Can a small language model replace GPT-4 (p. 13)? Our local Qwen runs touch this.

## How we can use it

- **Related-work sentence (draft):** "LLexus converts natural-language troubleshooting guides into flowchart plans offline with an LLM and then executes them deterministically, keeping the LLM inside single steps to limit cost and hallucination (Las-Casas et al., 2024). It targets mitigation of known, machine-generated incidents and is shown on three case studies without an accuracy evaluation. Our blueprints also encode expert procedures with fixed tools, but they target root-cause diagnosis from kernel traces and are evaluated on labelled runs with a held-out test set."
- **Method to borrow:**
  - The tool description schema (name, purpose, inputs with required flag, outputs) (p. 6) is a clean checklist for our blueprint tool specs.
  - Rule-based compiler checks (every step has a tool, every input has a source, all paths reachable) (p. 5) could become a lint for our blueprints (every decision rule has a tool with a verdict line).
  - "Source of truth is the document, not the generated artefact" (p. 4) matches our rule that blueprints are written docs and tools follow them.
  - Repeated-generation determinism check (10 runs, p. 9) is a cheap test we can do properly, with a metric, for our agent verdicts.
- **Compare with our results:** Their cost per plan ($0.60–$1.71, GPT-4-Turbo, 2024 prices) is a reference point for our per-diagnosis cost. Their offline vs online cost argument maps to our blueprint (fixed knowledge) vs no-blueprint agent; we have real measured cost for both, they only have a model.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may say "blueprints are just runbooks/TSGs; LLexus, Nissist and AutoTSG already automate those". Our answer: (1) they do mitigation of known incidents from metrics/logs, we do RCA from kernel traces; (2) our blueprints carry a mechanism and a decision rule as code with a verdict line, not only steps; (3) we evaluate accuracy with correct/wrong/no blueprint on held-out data, which none of these do in LLexus. It also warns us of a threat: if our blueprints are written after looking at the test data, a reviewer can say they are "the answer written down". The frozen dev/test protocol is the defence. (No PLAN.md ids checked; to map later.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link on the design side. LLexus is an LLM agent that turns expert procedures into executable steps with tools, the same family as our blueprint agent. Its deterministic-plan vs ReAct discussion (p. 6) is the cost/reliability trade-off we also face.
- Observability data: it uses logs and metrics through existing team tools (Kusto, DGrep, PowerShell). No traces, no kernel traces. Kernel tracing: no direct link.
- Performance: the toy example is a web-server latency/CPU case (p. 4), but no performance analysis is done.

## To verify

- Venue name, volume, issue number and DOI: taken from PDF metadata ("SIGOPS Oper. Syst. Rev. 2024.58:23-36"), not printed on the pages. Issue number and DOI unknown.
- Whether Table 2 is the backup case (title) or the network case (text). Most evidence says backup.
- Why the LLexus line in Fig. 10 starts near $4 when the stated per-TSG cost is $1.15.

## Terms

- TSG (troubleshooting guide): a written document that tells on-call engineers step by step how to investigate and fix a known kind of incident.
- Runbook / playbook / MOP: other names for the same kind of step-by-step operations document (MOP = method of procedure).
- MTTM / TTM (mean time to mitigate): how long it takes, on average, to stop the customer impact of an incident.
- DRI (designated response individual): the engineer on call who is responsible for an incident.
- Tribal knowledge: know-how that team members share but never write down.
- BPMN (Business Process Model and Notation): a standard way of drawing process flowcharts with tasks, decisions and events.
- Script tool: a normal program or command (e.g. PowerShell, Kusto query) that runs without an LLM.
- Semantic tool: a step done by an LLM with a fixed prompt, such as reading a log and pulling out an ID.
- Plan compiler: a rule checker that makes sure a generated plan can actually run (every step has a tool, every input has a source, every step is reachable).
- Self-reflection / self-validation: asking an LLM to check its own output against goals and retry if it fails.
- ReAct agent: an LLM agent that alternates between reasoning and calling a tool at every step, choosing its path as it goes.
- Durable Functions: an Azure service for long-running serverless workflows that can pause and resume with saved state.
- Kusto (KQL): Microsoft's query language for logs and telemetry data.
- Flesch-Kincaid grade level: a readability score that estimates the years of schooling needed to understand a text.
