# Which Agent Causes Task Failures and When? (Who&When, automated failure attribution)

## Citation

- **APA:** Zhang, S., Yin, M., Zhang, J., Liu, J., Han, Z., Zhang, J., Li, B., Wang, C., Wang, H., Chen, Y., & Wu, Q. (2025). Which agent causes task failures and when? On automated failure attribution of LLM multi-agent systems. *Proceedings of the 42nd International Conference on Machine Learning (ICML)*, PMLR 267. arXiv:2505.00212v3.
- **In-text:** (Zhang et al., 2025)
- **PDF:** `research-docs/papers/claude-recommendations/2025_Which-Agent-Causes-Task-Failures-and-When-Automated-Failure-Attributio.pdf`
- **Version:** arXiv preprint v3 (2 Jun 2025, p. 1), which prints the ICML 2025 / PMLR 267 footer (p. 1). Page numbers here are the arXiv PDF pages; the PMLR version may paginate differently. Running header says "Title Suppressed Due to Excessive Size" (template leftover).
- **Cite key:** zhang2025whichagent

First author confirmed: Shaokun Zhang (equal contribution with Ming Yin; Zhang is corresponding author) (p. 1).

```bibtex
@inproceedings{zhang2025whichagent,
  author    = {Zhang, Shaokun and Yin, Ming and Zhang, Jieyu and Liu, Jiale and Han, Zhiguang and Zhang, Jingyang and Li, Beibin and Wang, Chi and Wang, Huazheng and Chen, Yiran and Wu, Qingyun},
  title     = {Which Agent Causes Task Failures and When? On Automated Failure Attribution of {LLM} Multi-Agent Systems},
  booktitle = {Proceedings of the 42nd International Conference on Machine Learning},
  series    = {PMLR},
  volume    = {267},
  year      = {2025},
  pages     = {},
  note      = {arXiv:2505.00212}
}
```

## Why it matters for our paper (2–4 lines)

It defines "failure attribution" for agent systems: find the agent (who) and the step (when) whose mistake caused the failure. That is exactly the question we face when our RCA agent gets a run wrong: was it the selector, the blueprint, a tool, or the LLM's reasoning? Use it in related work (agent evaluation) and in the discussion/error-analysis section. Its central definition is counterfactual ("fix this step and the run succeeds"), which our correct / wrong / no blueprint ablation actually runs, while they only approximate it with human judgment.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Dataset + problem definition + baseline methods (empirical) |
| Data source | Failure logs of LLM multi-agent systems on GAIA and AssistantBench questions (p. 3) |
| Scope (country, system, domain) | General web/file question answering agents; CaptainAgent-built teams (AG2) and Magentic-One (p. 3-4) |
| Period | Not stated; GPT-4o 2024-08-01-preview used to build systems (p. 3) |
| Sample size (N, unit) | 184 annotated failure tasks: 126 algorithm-generated + 58 hand-crafted (Table 5, p. 13). "127 systems" = 126 generated + 1 Magentic-One |
| Main method | LLM-as-judge with three strategies: all-at-once, step-by-step, binary search; plus a hybrid (p. 5, 8) |
| Evaluation (metric, baseline) | Agent-level accuracy, step-level accuracy, step accuracy with tolerance; random baseline (p. 3, 6) |
| Main finding (one line, with number) | Best agent-level accuracy 53.5%, best step-level only 14.2%; some methods below random (p. 1) |

## Section-by-section notes

### Abstract

- Defines a new task: automated failure attribution in LLM multi-agent systems, meaning find the agent and the "decisive error step" behind a failure (p. 1).
- Introduces the Who&When dataset: failure logs from 127 multi-agent systems with agent, step and plain-language reason labels (p. 1).
- Best method: 53.5% agent accuracy, 14.2% step accuracy. Some methods fall below random. o1 and DeepSeek R1 are not practically usable either (p. 1).
- What 53.5% and 14.2% are: unweighted means over the four cells of Table 1. All-at-once agent: (54.33+55.17+51.12+53.44)/4 = 53.5. Step-by-step step: (25.51+7.02+15.31+8.77)/4 = 14.15 (p. 6). The abstract does not say these are averages across settings.

### 1. Introduction

- Agent systems are improved by a loop: benchmark, then manual failure attribution, then refine (p. 1). Manual attribution means reading long logs and needs domain expertise (p. 1).
- Finer benchmarks (DevAI vs SWE-Bench) only give more metrics; they do not say which component to fix (p. 2).
- Idea: borrow LLM-as-a-judge and use it to attribute failures (p. 2).
- The agent is the unit of attribution; step is a stricter, finer target (p. 2).
- Headline pessimism: best method gets 8.77% step accuracy on the hand-crafted system (p. 2).

### 2. Problem formulation

- Turn-based multi-agent model: exactly one agent acts per time step; trajectory tau = (s0, a0, ..., sT) (p. 2).
- A mistake is a pair (i, t). Z(tau) = 1 if the run fails (p. 2).
- Decisive error (p. 3): replace agent i's action at step t with a correct one, keep steps before t, let later steps adjust "to ensure correctness". If the run now succeeds, (i, t) is decisive.
- If several decisive errors exist, take the earliest one in time (Eq. 5, p. 3).
- Note: this is a counterfactual definition. Nobody actually performs the intervention in the paper. Labels come from human judgment (Section 3.2). Also, "later steps adjust to ensure correctness" makes the definition loose: almost any wrong step could pass if later steps are allowed to be fixed too.

### 3. The Who&When dataset

- Each instance: query (GAIA or AssistantBench), full failure log, system info (prompts, tools, agent names for generated systems), and annotation (agent, step, reason) (p. 3).
- Three metrics: agent-level accuracy, step-level accuracy, step-level accuracy with tolerance (p. 3).

#### 3.1 Agentic system construction

- Algorithm-generated: CaptainAgent (AG2) builds a team per query, all on GPT-4o; only the final optimised configuration and its log are kept; only failing runs retained (p. 3-4).
- Hand-crafted: Magentic-One (five agents, e.g. web browser, file navigation) on AssistantBench validation, plus 30 random GAIA tasks. Rest of GAIA excluded because Magentic-One logs were too long to annotate (p. 4).
- Gloss: the selection drops the hardest-to-annotate logs, so the hand-crafted subset is biased toward shorter runs.

#### 3.2 Decisive error annotation

- Three "AI agent experts", anonymised (p. 4).
- Round I: logs split equally, each expert labels agent, step and reason, and marks each label as certain or uncertain (p. 4).
- Round II: group discussion on the uncertain labels until all are persuaded, not majority vote (p. 4).
- Round III: each expert cross-checks another expert's labels, re-annotate on disagreement (p. 4).
- Guideline (Fig. 10, p. 15): pick a single agent "in your mind", "allow for some subjectivity"; if no obvious mistake, still pick one; if many, pick "the most serious"; step must be the first mistake by that agent.
- Gloss: the guideline says "most serious mistake" for the agent but Section 2 says "earliest decisive error". These two rules can disagree. Also the agent is chosen first, then the step within that agent, so the label is not the earliest decisive error over all agents.

#### 3.3 Analysis

- Annotators spent 30.9, 30.2 and 23.2 hours (p. 4). About 84 person-hours for 184 tasks, roughly 27 minutes per task.
- Uncertain labels: 15% to 30% per annotator (p. 5; bars 16.7% to 26.3% in Fig. 2b, p. 4).
- Initial disagreement rates up to 50% between one annotator pair (Fig. 2c, p. 4).
- Several agents often make mistakes; choosing the decisive one is "subtle and even subjective" (p. 5).
- Meaning: the ground truth itself is noisy. No inter-annotator agreement statistic (e.g., Cohen's kappa) is reported, only on the uncertain subset.

### 4. Can LLMs identify when and which agent causes failures?

#### 4.1 Methods (p. 5)

- All-at-once: give the full log, ask for agent + step + reason.
- Step-by-step: feed the log one step at a time; at each step ask "is this step a mistake?"; stop at first yes.
- Binary search: ask whether the error is in the upper or lower half; recurse to one step.
- Algorithms in Appendix A, prompts in Appendix G.

#### 4.2 Settings (p. 5)

- With ground truth (the final correct answer is shown to the judge) vs without. Results are averaged over both unless stated.
- Main model GPT-4o; also GPT-4-turbo, GPT-4o-mini, Llama-3.1-8b/70b, Qwen-2.5-7b/72b; reasoning models o1 and R1.

#### 4.3 Overall performance (Table 1, p. 6)

- Agent level: all-at-once best (51 to 55%), binary search middle, step-by-step worst (26 to 35%). All beat random (29.10% generated, 12.00% hand-crafted) (p. 6).
- Finding 1: more context helps agent-level attribution (p. 6).
- Step level: all-at-once is worst, its average is below random. Step-by-step is best in 3 of 4 cells (p. 6).
- Finding 2: incremental processing helps step-level attribution; they blame long-context retrieval ("space-in-the-needle", sic) (p. 6).
- Ground truth helps all methods in all metrics (p. 6). Check against Table 1: true for agent level and for most step cells, but hand-crafted step-by-step step accuracy is 7.02 with ground truth vs 8.77 without, so "in all cases in all metrics" is not true as printed (p. 6).
- Finding 3: method ranking holds across six other LLMs, tested only on the hand-crafted systems because of cost (p. 7; Fig. 3, p. 6).

#### 4.4 Context length (p. 7)

- Hand-crafted logs split into five length levels: 5-17, 19-29, 31-49, 51-91, 93-130 steps (p. 7).
- All methods drop with length; step-level is more sensitive; step-by-step drops most (p. 7).
- At the longest levels all step-level accuracies reach about 0% (p. 7; Fig. 4b).
- Finding 4 (p. 7).

#### 4.5 Tolerance (Table 2, p. 7)

- With tolerance ±1, step-by-step best (14.66%). From ±2 up, all-at-once is best, reaching 43.10% at ±5 (p. 7).
- Finding 5: tolerance makes broad-context methods competitive (p. 8).
- Generated systems excluded because max 10 steps would inflate accuracy (p. 7).

#### 4.6 Statistical viewpoint (Fig. 6, p. 8)

- For Magentic-One, all methods agree with ground truth that WebSurfer (agent 3) causes most failures; top-2 agents match in 2 of 3 methods (p. 8).
- Finding 6: methods are more useful at dataset level than instance level (p. 8).

#### 4.7 Hybrid (Table 3, p. 8)

- All-at-once picks the agent, then step-by-step scans only that agent's steps (p. 8).
- Step accuracy 12.28% (best), agent accuracy 57.02% (same as all-at-once by construction), cost 149,177 tokens, the highest (p. 8).
- Finding 7 (p. 8).

#### 4.8 Reasoning models (Table 4, p. 9)

- o1 and R1 do not beat GPT-4o reliably. R1 is worse than GPT-4o in 3 of 4 cells. o1 improves step-level (10.34 and 13.79) but drops all-at-once agent accuracy to 41.38 (p. 9).
- The o1 prompt had to be changed because OpenAI flagged it for policy (p. 9). So o1 is not run with the same prompt as the others.
- Asking for an explicit reason in the prompt helps more than switching model (p. 9; Fig. 7, p. 13).

### 5. Related work (p. 9)

- Multi-agent LLM systems (MetaGPT, CAMEL, AutoGen).
- LLM-as-judge (MT-Bench, G-Eval, Agent-as-a-judge / DevAI, Reflexion).
- Process reward models (Math-Shepherd, ProcessBench: find the earliest wrong step in math solutions). They argue these target single LLM outputs, not multi-agent logs.
- No mention of AIOps, RCA, or software fault localisation, even though the task is a form of fault localisation over a log.

### 6. Conclusion (p. 9)

- Restates the new area, the dataset and that the task is hard. No concrete future-work list.

### Impact statement (p. 10)

- Generic. Mentions risk of agents changing the environment (running code).

### Appendix A. Algorithm details (p. 12)

- Step-by-step: for i = 1..n, give the query and l1..li; stop at the first "error" (Alg. 1).
- Binary search: give the lower half; if the LLM says the error is there, keep it, else take the upper half (Alg. 2).
- Gloss: the Appendix version asks "is the error in this segment", while the prompt in G.2 asks "upper or lower half". These are slightly different questions.

### Appendix B. Ablation of reasoning prompts (Fig. 7, p. 12-13)

- Removing the "give a reason" part lowers all four panels. Example: generated, all-at-once, agent level 52.7 to 45.3 (-7.4 points); generated, step-by-step, step level 20.4 to 16.0 (-4.4 points) (p. 13).
- Binary search is left out because it is a plain classification prompt (p. 13).

### Appendix C. Dataset details (Table 5, Fig. 8, Fig. 9, p. 13-14)

- Counts: generated GAIA 98, generated AssistantBench 28, hand-crafted GAIA 30, hand-crafted AssistantBench 28; total 184 (p. 13).
- Agents per system: 1 to 5. Log length: 5 to 10 for generated, 5 to 130 for hand-crafted (p. 13).
- Fig. 9: one generated example where DataAnalysis_Expert invents synthetic data at step 7; one Magentic-One example where Assistant steers the team to "contact the offices" at step 82 (p. 14).

### Appendix D. Cost analysis (p. 14-15)

- Input tokens only. All-at-once C + n·Tl (cheapest, one call). Step-by-step grows quadratically with the error step i* (Eq. 7). Binary search is about log2(n) calls with shrinking segments (Eq. 8).
- No measured dollar cost or wall time; Table 3 gives token counts only for the hand-crafted set.

### Appendix E. Hyperparameters (p. 15)

- Default settings of CaptainAgent and Magentic-One. CaptainAgent max 10 iterations, Magentic-One up to 30 rounds; agent "thoughts" not counted, so logs are longer. LLM inference uses default settings (temperature not stated).

### Appendix F. Annotation guideline (Fig. 10, p. 15)

- See Section 3.2 notes. Steps indexed from 0.

### Appendix G. Prompts (p. 16-17)

- All-at-once: if no agent makes an obvious mistake, "decide one single agent in your mind" (p. 16). Forced choice, no "no error" option.
- Step-by-step prompt tells the judge: "Please avoid being overly critical in your evaluation" (p. 17). This pushes the judge to say "no" early, which delays detection and shapes the step-level numbers.
- Binary search: output only "upper half" or "lower half" (p. 17).

## Tables and figures explained

All figures and tables were viewed as page images (pages 4, 6, 7, 8, 9, 13, 14, 15). Figure 1 (p. 1) is a concept sketch; I read its caption only.

- **Figure 2 (p. 4), annotation effort.** (a) Hours per annotator split by system type: 18.4+12.5, 16.2+14.0, 12.4+10.8. (b) Share of uncertain labels: 16.7% to 26.3%. (c) Pairwise disagreement on uncertain items: 9.1% to 50.0%. Meaning: even experts disagree often, so any accuracy number later has a noisy ceiling below 100%.
- **Table 1 (p. 6), main result, GPT-4o.** Values are % accuracy. Random agent-level is 29.10 (generated) and 12.00 (hand-crafted). How random was computed is not explained; 12% for a 5-agent system is lower than 1/5, so it is likely not uniform over agents. Key comparisons:
  - All-at-once agent 51 to 55% vs random 12 to 29%: a real gain, about 25 to 43 points.
  - Step level, all-at-once 12.50 and 13.53 vs random 19.06 on generated logs: worse than guessing. On logs of at most 10 steps, a judge that sees everything still picks the wrong step most of the time.
  - Hand-crafted step-level best is 8.77%. With 57 to 58 instances, that is about 5 correct cases. One instance is about 1.7 points, so differences like 6.90 vs 7.02 are noise.
- **Figure 3 (p. 6), other models (radar charts).** Only hand-crafted systems. Agent-level: orange (all-at-once) is the outer polygon for most models. Step-level: green (step-by-step) is outer, near 15 to 17% for GPT-4-turbo, others below 10%. No numbers printed, so values are read by eye.
- **Figure 4 (p. 7), accuracy vs log length.** Agent-level: all-at-once falls from about 63% (level 1) to about 43% (level 5); step-by-step from about 50% to about 22-27%. Step-level: all methods start at 13.5-17% at level 1 and hit 0% by level 4. Meaning: for logs over about 50 steps, no method finds the exact step at all.
- **Figure 5 (p. 7), distance between predicted and true step (box plots).** Generated: medians about 2 steps on a 5-10 step log, which is large relative to the log. Hand-crafted: medians roughly 10-20 steps, whiskers to 60-80, outliers to 120. Step-by-step box is slightly lower.
- **Table 2 (p. 7), tolerance, hand-crafted.** ±1: 12.07 / 14.66 / 13.79. ±5: 43.10 / 33.62 / 36.21 (all-at-once / step-by-step / binary). Meaning: all-at-once is often "near" the right step but rarely exact. Even at ±5 steps, more than half the predictions miss. No ±0 row in this table; ±0 values (4.39 / 7.90 / 6.90) are in Table 3.
- **Figure 6 (p. 8), distribution of blamed agents, Magentic-One.** Ground truth: WebSurfer about 55%, Orchestrator about 31%, Assistant about 7%, FileSurfer about 5%. All-at-once blames WebSurfer about 77%, so it over-predicts the most common culprit. Step-by-step and binary search bars (about 38% WebSurfer, 31% Orchestrator, about 3% FileSurfer, 0% Assistant) sum to roughly 72%, not 100%. The paper does not explain the gap; my guess is runs where no error was flagged, but this is not stated (bars read by eye).
- **Table 3 (p. 8), hybrid and cost.** Tokens: all-at-once 17,106; binary 34,659; step-by-step 87,720; hybrid 149,177. Step accuracy: hybrid 12.28 vs step-by-step 7.90, so about +4.4 points (roughly 2-3 more correct instances out of 57-58) for 1.7x the tokens of step-by-step. Inconsistency: all-at-once agent 57.02 and step-by-step agent 35.96 here do not match Table 1's hand-crafted averages (54.3 and 33.6) or Table 4 (54.31 and 33.62); the step-level and binary values do match. Not explained.
- **Table 4 (p. 9), reasoning models, hand-crafted.** All-at-once agent / step: GPT-4o 54.31 / 4.39; o1 41.38 / 10.34; R1 56.90 / 3.45. Step-by-step: GPT-4o 33.62 / 7.90; o1 36.21 / 13.79; R1 32.76 / 6.90. Meaning: o1 doubles step-level accuracy but from a tiny base (about 4-8 cases correct). Not usable either way.
- **Figure 7 (p. 13), reasoning-prompt ablation.** Every bar drops without the reason request; drops 0.9 to 7.4 points. On the hand-crafted step level the drop is 4.4 to 3.5 and 7.9 to 6.9, which is about 1 instance each, so within noise.
- **Table 5 and Figure 8 (p. 13), data stats.** Generated logs cluster at 3-4 agents and 5-10 steps; hand-crafted logs at 2-3 agents and up to 130 steps.
- **Figure 9 (p. 14), examples.** Shows the label format (agent, step, reason).
- **Figure 10 (p. 15), guideline.** Text box; see Section 3.2 notes.

## Key findings to cite (with page numbers)

- Best agent-level accuracy 53.5%, best step-level accuracy 14.2% (p. 1).
- Best step-level accuracy on the hand-crafted system only 8.77% (p. 2, Table 1 p. 6).
- All-at-once step accuracy below random on generated systems (12.50 / 13.53 vs 19.06) (p. 6).
- Step-level accuracy falls to near 0% for long logs (p. 7, Fig. 4).
- Three expert annotators needed 30.9, 30.2 and 23.2 hours (p. 4); 15-30% of labels were uncertain (p. 5).
- Hybrid (all-at-once then step-by-step) gives best step accuracy 12.28% at 149,177 tokens (p. 8).
- o1 and R1 do not reliably beat GPT-4o (p. 9).
- Explicit reasoning in the prompt helps, e.g. +7.4 points agent-level for all-at-once on generated systems (p. 13).
- Aggregated over a dataset, the methods identify the most failure-prone agent correctly (p. 8).

## Quotable sentences

> "Failure attribution in LLM multi-agent systems—identifying the agent and step responsible for task failures—provides crucial clues for systems debugging but remains underexplored and labor-intensive." (p. 1)

> "In words, ∆i,t(τ) = 1 ⇐⇒ Fixing agent i's mistake at time t changes Z(τ) from 1 (fail) to 0 (success)." (p. 3)

> "The three baseline methods are more effective at performing failure attribution at a statistical level than at an instance level." (p. 8)

> "This demonstrates that replacing the base model alone does not guarantee better outcomes." (p. 9)

## Methodology weaknesses and things glossed over

- **Counterfactual definition, but no counterfactual test.** Decisive error is defined by "fix it and the run succeeds" (p. 3), yet no run is replayed with the fix. Labels are human opinion. This matters: they could have tested at least some labels by replay.
- **Definition and guideline disagree.** Section 2 says earliest decisive error (p. 3); the guideline says choose the agent with the "most serious mistake", then that agent's first mistake (p. 15). Accuracy is measured against the guideline label, not the formal one.
- **Noisy labels, no agreement statistic.** 15-30% uncertain labels and up to 50% initial disagreement (p. 4-5); no kappa over the full set.
- **Small N, no repeats, no confidence intervals.** 57-58 hand-crafted cases; one case is about 1.7 points. Each experiment appears to be one run with default sampling settings (p. 15). Many claimed differences (Fig. 7 hand-crafted, Table 4) are 1-3 cases.
- **"127 systems" inflates scale.** 126 are auto-generated teams for one query each, plus one real system (p. 3, 13). Only one hand-crafted system is tested.
- **Same model family on both sides.** Agents and CaptainAgent use GPT-4o (p. 3), and the main judge is GPT-4o (p. 5). Possible self-preference or shared blind spots; not discussed.
- **Selection bias.** Long Magentic-One GAIA logs excluded as too hard to annotate (p. 4).
- **Unclear random baseline.** How 29.10 / 12.00 / 19.06 / 4.16 were computed is not stated (p. 6).
- **Prompt choices shape results.** Step-by-step prompt says "avoid being overly critical" (p. 17); all-at-once forces a choice even without an obvious error (p. 16). o1 got a different prompt (p. 9).
- **Number inconsistencies.** Table 3 agent-level values differ from Tables 1 and 4 (p. 6, 8, 9). "Ground truth helps in all cases in all metrics" (p. 6) is contradicted by 7.02 vs 8.77 in Table 1.
- **Abstract numbers are averages across settings** without saying so (p. 1 vs p. 6).
- **Cost is tokens only**; no latency, no money (p. 14-15).

## Open questions the paper leaves

- Does a replay (actually fixing the step and re-running) agree with human labels? Our work can partly answer this: swapping a wrong blueprint for the correct one and re-running is a real intervention on one component.
- How to attribute when components are not agents but stages (router, retrieved procedure, tool, reasoning)? Our selector / blueprint / tools / LLM pipeline is such a case.
- Would structured, machine-checkable step outputs (like our tool verdict lines) make step-level attribution much easier than free-text conversation logs? Likely yes; we could report it.
- Is attribution easier when the domain has a checkable ground truth per step (e.g. a tool says "cpu throttling: YES")? Not tested in the paper.
- How stable are judge outputs across repeated samples? Not tested; we can measure with repeats.

## How we can use it

- **Related-work sentence (draft):** "Zhang et al. (2025) define failure attribution for LLM multi-agent systems as finding the agent and step whose correction would turn a failed run into a success, and show that LLM judges reach only about 54% agent-level and 14% step-level accuracy on human-labelled logs. Instead of judging logs after the fact, we attribute errors by controlled intervention: we re-run the agent with the correct, a wrong, or no blueprint, and separately score the selector and the tools."
- **Method to borrow:**
  - Their two-level target (who, then when) maps to our error taxonomy: component level (selector / blueprint / tool / LLM reasoning) and step level (which tool call or which reasoning turn first went wrong).
  - The hybrid idea: first pick the component, then scan only its steps.
  - Report attribution both per instance and aggregated over the dataset (their Finding 6): e.g. "X% of end-to-end failures trace to selector misroutes".
  - Their annotation protocol (certain / uncertain flag, discussion, cross-check) if we hand-label agent transcripts; but report an agreement statistic, which they did not.
- **Compare with our results:** our ablation (correct vs wrong vs no blueprint, plus tools-only sweep and selector accuracy) gives attribution by design: a failure with the correct blueprint and a correct tool verdict is a reasoning error; a failure fixed by giving the correct blueprint is a selector error; a wrong tool verdict is a tool error. This is the counterfactual test they define but do not run.
- **Weakness or reviewer comment of ours it helps fix:** a reviewer may ask "when the end-to-end agent fails, why does it fail?" This paper gives the vocabulary and shows that an LLM judge alone is weak at this, which justifies our intervention-based breakdown over LLM-judged error analysis. A reviewer could also use it against us: if we label our agent's error causes by hand or by LLM judge, they will ask for agreement statistics and replay checks. (PLAN.md ids: to verify.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. Failure attribution is root-cause analysis applied to the agent itself. Our agent's transcripts are the "failure logs" here.
- Their finding that step-level accuracy drops to 0% on long logs (p. 7) mirrors why we hand the LLM tool verdicts instead of raw kernel traces: long raw context hurts localisation.
- Kernel tracing and observability data: no direct link. The paper uses conversation logs only, no system telemetry.

## To verify

- PMLR page range for the ICML 2025 version (not printed in the arXiv PDF).
- How the random baseline values in Table 1 were computed.
- Why Table 3 agent-level values differ from Tables 1 and 4.
- Exact number of hand-crafted instances used in evaluation (Table 5 says 58; some percentages fit 57).
- PLAN.md reviewer ids this maps to.

## Terms

- Failure attribution: finding which part of a system (agent) and which moment (step) caused a task to fail.
- Decisive error: a mistake that, if corrected, would turn the failed run into a successful one.
- Failure-responsible agent: the agent that made the decisive error.
- Decisive error step: the time step where the decisive error happened.
- Who&When: the paper's dataset of 184 annotated failure logs from LLM multi-agent systems.
- LLM-as-a-judge: using a language model to evaluate or grade outputs instead of a human.
- All-at-once: a judge method that reads the whole log in one prompt and names the agent and step.
- Step-by-step: a judge method that reads the log one step at a time and stops at the first step it calls a mistake.
- Binary search (attribution): a judge method that repeatedly asks which half of the log holds the error until one step is left.
- Step-level accuracy with tolerance: a prediction counts as correct if it is within k steps of the true error step.
- CaptainAgent: an AG2 tool that automatically builds a team of LLM agents for a given task.
- Magentic-One: a hand-built five-agent generalist system from Microsoft (web browsing, files, coding, orchestration).
- GAIA / AssistantBench: benchmarks of real-world questions that need web search and tool use.
- Process reward model: a model that scores each intermediate reasoning step, not just the final answer.
- Counterfactual intervention: changing one thing in a run and re-running to see if the outcome changes.
