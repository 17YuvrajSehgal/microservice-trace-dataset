# ReAct: interleaving reasoning and tool actions in LLMs

## Citation

- **APA:** Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023). ReAct: Synergizing reasoning and acting in language models. In *International Conference on Learning Representations (ICLR 2023)*. arXiv:2210.03629v3.
- **In-text:** (Yao et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_ReAct-Synergizing-Reasoning-and-Acting-in-Language-Models.pdf`
- **Version:** arXiv preprint v3 (10 Mar 2023), with the header "Published as a conference paper at ICLR 2023" (p. 1). 33 pages: 13 main + references, 20 appendix. Page numbers below are the arXiv PDF pages. ICLR has no printed page numbers; the OpenReview version may differ slightly.
- **Cite key:** yao2023react

```bibtex
@inproceedings{yao2023react,
  author    = {Shunyu Yao and Jeffrey Zhao and Dian Yu and Nan Du and Izhak Shafran and Karthik Narasimhan and Yuan Cao},
  title     = {{ReAct}: Synergizing Reasoning and Acting in Language Models},
  booktitle = {International Conference on Learning Representations (ICLR)},
  year      = {2023},
  note      = {arXiv:2210.03629}
}
```

Affiliations: Princeton University and Google Research, Brain team (p. 1). First author did the work during a Google internship (p. 1).

## Why it matters for our paper (2–4 lines)

ReAct is the loop our agent and most LLM-RCA baselines run: Thought, then Action (a tool call), then Observation, repeated. We cite it in the method section as the base agent pattern, and in related work as the root of tool-using agents. Its own error analysis names the failure modes we also see in trace RCA: repeating the same step, derailing after an unhelpful tool result, and hallucinated thoughts. ReAct encodes no expert procedure at all, only a few hand-written example runs; our blueprints add the missing "what to check and how to decide" layer on top of the same loop.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (prompting paradigm) + empirical evaluation |
| Data source | Public benchmarks: HotpotQA, FEVER (with a 3-action Wikipedia API), ALFWorld (text game), WebShop (shopping website) (pp. 3–4, 7) |
| Scope (country, system, domain) | Question answering, fact checking, text-based household game, web shopping. No software operations data |
| Period | Paper v3 dated 10 Mar 2023 (p. 1) |
| Sample size (N, unit) | ALFWorld: 134 unseen games (p. 7). WebShop: 500 test instructions (p. 7). HotpotQA/FEVER main test size not stated in main text; GPT-3 check uses 500 HotpotQA validation questions (p. 14). Error analysis: 200 hand-labelled trajectories (p. 6) |
| Main method | Few-shot prompt a frozen PaLM-540B with human-written trajectories that mix free-text "thoughts" and environment actions (p. 3). Also finetune PaLM-8B/62B on 3,000 ReAct trajectories (p. 5) |
| Evaluation (metric, baseline) | Exact match (HotpotQA), accuracy (FEVER), success rate (ALFWorld, WebShop), WebShop score. Baselines: Standard, CoT, CoT-SC, Act-only, ReAct-IM, BUTLER, IL, IL+RL (pp. 5, 7–8) |
| Main finding (one line, with number) | Adding thoughts to actions raises ALFWorld success from 45% (best Act) to 71% (best ReAct), and WebShop success from 30.1% to 40.0% (p. 8); on HotpotQA, ReAct alone (27.4 EM) is slightly worse than CoT (29.4) (p. 5) |

## Section-by-section notes

### Abstract (p. 1)

- Reasoning (chain-of-thought) and acting (action plan generation) were studied apart. ReAct makes the LLM produce both, interleaved (p. 1).
- Reasoning helps the model "induce, track, and update action plans as well as handle exceptions"; actions let it gather outside information (p. 1).
- On HotpotQA and FEVER, ReAct reduces hallucination and error propagation of CoT by calling a simple Wikipedia API (p. 1).
- On ALFWorld and WebShop, ReAct beats imitation and reinforcement learning by 34 and 10 absolute points of success rate, with only one or two in-context examples (p. 1).

### 1. Introduction (pp. 1–3)

- Motivation from human behaviour: people think in words between actions to track progress, handle exceptions, and notice when they need outside information (cooking example, p. 1).
- CoT is "a static black box": it reasons from internal knowledge only and is "not grounded in the external world", so it hallucinates facts and errors spread (p. 2).
- Earlier LLM-for-action work maps observations to actions but does not reason about high-level goals or keep a working memory (p. 2). Inner Monologue (Huang et al., 2022b) is the partial exception.
- Figure 1 (p. 2) contrasts four prompt styles on one HotpotQA question and two on one ALFWorld game. Only ReAct gets both right.
- Contributions (p. 3): (1) the ReAct paradigm; (2) experiments on four benchmarks in a few-shot setup; (3) ablations on the role of acting in reasoning tasks and reasoning in interactive tasks; (4) limits under prompting, plus first finetuning results.
- Claim of interpretability: humans can tell what came from the model's own knowledge and what came from the environment, and can inspect the reasoning behind each action (p. 3).

### 2. ReAct: synergizing reasoning + acting (pp. 3–4)

- Formal setup: at step t the agent sees observation o_t and picks action a_t from a policy over context c_t, which is the full history (p. 3).
- Core idea: enlarge the action space to A ∪ L, where L is free language. A "thought" is an action in L. It does not change the environment and gives no observation. It only adds text to the context to help later steps (p. 3).
- Thought types listed (p. 3): decompose the goal and plan; inject commonsense; extract the important part of an observation; track progress; handle exceptions and adjust the plan.
- Model: frozen PaLM-540B, prompted with few-shot human trajectories (p. 3). GPT-3 results in Appendix A.1.
- Two thought densities (pp. 3–4): for reasoning-heavy tasks, thought and action strictly alternate ("dense"). For long decision tasks, thoughts are "sparse" and the model decides when to think.
- Claimed features (p. 4): (A) easy to design, annotators "just type down their thoughts"; "No ad-hoc format choice, thought design, or example selection is used"; (B) general; (C) robust, learning from one to six examples; (D) human-aligned and controllable, a human can edit thoughts mid-run.

### 3. Knowledge-intensive reasoning tasks (pp. 4–6)

**3.1 Setup (p. 4).**
- HotpotQA: multi-hop QA needing two or more Wikipedia passages. FEVER: claims labelled SUPPORTS / REFUTES / NOT ENOUGH INFO (p. 4).
- Question-only setup: no supporting paragraphs given. The model must use its own knowledge or retrieve (p. 4).
- Action space (p. 4): `search[entity]` returns the first 5 sentences of the page or top-5 similar titles; `lookup[string]` returns the next sentence containing the string (like Ctrl+F); `finish[answer]` ends the task.
- The authors admit this API is "significantly weaker than state-of-the-art lexical or neural retrievers" on purpose, to force retrieval through explicit reasoning (p. 4).

**3.2 Methods (pp. 4–5).**
- ReAct prompts: 6 (HotpotQA) and 3 (FEVER) training cases, chosen at random and written by hand as ReAct trajectories (p. 4). Footnote: more examples did not help (p. 4).
- Baselines are built by deleting parts of the same trajectories (p. 5): Standard (no thoughts, actions or observations), CoT (no actions or observations), CoT-SC (21 CoT samples at temperature 0.7, majority vote), Act (no thoughts; loosely like WebGPT).
- Combination heuristics (p. 5): ReAct → CoT-SC, back off to CoT-SC if ReAct gives no answer within 7 (HotpotQA) or 5 (FEVER) steps. CoT-SC → ReAct, back off to ReAct if the majority answer gets fewer than n/2 votes. Footnote: of correct trajectories, only 0.84% (HotpotQA) and 1.33% (FEVER) used that many steps (p. 5).
- Finetuning: 3,000 correct trajectories generated by ReAct (and likewise for other methods) used to finetune PaLM-8B and 62B, bootstrapping like STaR (p. 5).

**3.3 Results and observations (pp. 5–6).**
- ReAct beats Act on both tasks (Table 1, p. 5). Reasoning helps mostly in synthesising the final answer.
- ReAct beats CoT on FEVER (60.9 vs. 56.3) but trails on HotpotQA (27.4 vs. 29.4) (p. 6).
- Error analysis on HotpotQA: 50 correct and 50 wrong trajectories each from ReAct and CoT, 200 total, labelled by hand (p. 6, Table 2). Main points:
  - A) CoT hallucinates: false positive rate 14% vs. 6% for ReAct, and hallucination is 56% of CoT failures (p. 6).
  - B) The fixed think-act-observe structure "reduces its flexibility in formulating reasoning steps", so ReAct has more reasoning errors (47% vs. 16%). A common ReAct error is looping: "the model repetitively generates the previous thoughts and actions" (p. 6). Footnote 4 blames greedy decoding and suggests beam search (p. 6).
  - C) Non-informative search is 23% of ReAct failures and "derails the model reasoning and gives it a hard time to recover" (p. 6).
- Best prompting methods: ReAct → CoT-SC on HotpotQA (35.1), CoT-SC → ReAct on FEVER (64.6) (p. 6). They reach CoT-SC's 21-sample score with only 3 to 5 samples (Figure 2, p. 6).
- Finetuning (Figure 3, p. 6–7): with prompting, ReAct is worst at 8B and 62B. After finetuning on 3,000 examples, ReAct is best; finetuned 8B ReAct beats all 62B prompting methods, and finetuned 62B ReAct beats all 540B prompting methods (p. 6). Finetuning Standard or CoT teaches memorising facts; finetuning Act or ReAct teaches how to look things up (p. 6).
- All prompting methods remain far below supervised state of the art (67.5 EM, 89.5 acc) (pp. 5–6).

### 4. Decision making tasks (pp. 7–8)

- ALFWorld (p. 7): text game with 6 task types; a game can have 50+ locations and need 50+ expert steps. Needs commonsense on where items usually are. 3 trajectories annotated per task type with sparse thoughts that decompose the goal, track subgoals, pick the next subgoal, and use commonsense. Evaluated on 134 unseen games.
- Prompt robustness design (p. 7): 6 prompts per task type, one for each ordered pair of 2 out of the 3 annotated trajectories. Act uses the same trajectories with thoughts removed, which the authors call "a fair and controlled comparison".
- BUTLER baseline: imitation learning trained on 10^5 expert trajectories per task type (p. 7). A stronger GPT-2 finetuned baseline (Micheli & Fleuret) was excluded because it trains on all task types (footnote 5, p. 7).
- WebShop (p. 7): 1.18M real Amazon products, 12k human instructions; score = average share of desired attributes matched; success rate = share of episodes where all attributes match; 500 test instructions. Baselines IL (1,012 human trajectories) and IL+RL (plus 10,587 instructions) (pp. 7–8).
- Results (p. 8): best ReAct 71% vs. best Act 45% vs. BUTLER 37% on ALFWorld. Even the worst ReAct prompt (48%) beats the best of the others. ReAct beats Act across all six controlled prompts, relative gain 33% to 90%, average 62%. Act "fails to correctly decompose goals into smaller subgoals, or loses track of the current state" (p. 8).
- WebShop (p. 8): one-shot Act already matches IL and IL+RL. ReAct adds 10 points of success rate. Humans are still far ahead (59.6% success) because they explore more products and reformulate queries more (p. 8).
- Internal reasoning vs. external feedback (p. 8): ReAct-IM uses Inner-Monologue-style dense thoughts that only restate the goal and current subgoal. ReAct beats it 71 vs. 53 (best prompts), winning 5 of 6 task types. ReAct-IM fails at knowing when a subgoal is finished, what comes next, and where items are likely to be (p. 8).

### 5. Related work (p. 9)

- Reasoning line: CoT, least-to-most, zero-shot CoT, self-consistency, Selection-Inference, STaR, Faithful reasoning, Scratchpad. ReAct differs by putting actions and observations into the reasoning stream (p. 9).
- Decision line: WebGPT (uses human-feedback RL, no explicit reasoning), BlenderBot, Sparrow, SimpleTOD (API calls learned from costly data), SayCan and Inner Monologue (robot planning) (p. 9). The authors say IM was the first closed-loop system and ReAct builds on it, but IM "does not truly comprise of inner thoughts" (p. 9).

### 6. Conclusion (pp. 9–10)

- Restates the claims. Main admitted limit: "complex tasks with large action spaces require more demonstrations to learn well, which unfortunately can easily go beyond the input length limit of in-context learning" (p. 9).
- Future work: more human-annotated data for finetuning, multi-task training, combining with reinforcement learning (p. 10).

### Acknowledgments, reproducibility, ethics (p. 10)

- Main experiments use PaLM, "not an openly accessible model yet". All prompts are in Appendix C; GPT-3 runs and code are given to help reproduction (p. 10).
- Ethics: tool-using LLMs could look up private data or take harmful actions. The authors limit actions to Wikipedia and WebShop, with no real buying or editing (p. 10).

### References (pp. 10–13)

Standard reference list. Nothing to note.

### Appendix A. Additional results (pp. 14–15)

- A.1 GPT-3 (text-davinci-002, greedy) beats PaLM-540B with ReAct: HotpotQA 30.8 vs. 29.4 EM (500 random validation questions), ALFWorld 78.4 vs. 70.9 (all 134 games, best PaLM prompt set) (Table 5, p. 14). Authors suggest instruction tuning is the reason.
- A.2 Outdated labels (Figure 4, p. 14): a HotpotQA question about hotel room count; the label (2,664) is outdated. ReAct finds the current number (3,104) through live search. Standard, CoT and Act are wrong. So some "errors" are label problems.
- A.3 Human-in-the-loop (Figure 5, pp. 14–15): a human deletes one hallucinated thought (Act 17) and adds a hint (Act 23), and a failing ALFWorld run then succeeds. Only one example; "more systematic study" is left to future work (p. 15).

### Appendix B. Experiment details (p. 15)

- B.1 Finetuning: batch size 64. ReAct and Act finetuned for 4,000 steps; Standard and CoT for 2,000 (8B) or 1,000 (62B) steps, because those "degrade soon after finetuning" (p. 15).
- B.2 ReAct-IM: same expert trajectories re-annotated with dense thoughts limited to goal decomposition and the current subgoal. It lacks thoughts on subgoal completion, next subgoal, and commonsense item location (p. 15).

### Appendix C. Prompts (pp. 16–25)

- C.1 HotpotQA (pp. 16–19): the same 6 questions written in Standard, Act, CoT and ReAct form. Shows how the baselines are true ablations of one source.
- C.2 FEVER (pp. 20–21): 3 claims in each format. Note the Act prompt has a typo ("Action2" before Action 1, p. 20).
- C.3 WebShop (p. 22, Table 6): one instruction; ReAct adds two `think[...]` steps to the Act prompt. In WebShop and ALFWorld, thinking is implemented as an action whose observation is "OK." (pp. 22–24).
- C.4 ALFWorld (pp. 23–25): Act prompt (Table 7), ReAct prompt (Table 8), ReAct-IM prompt (Table 9) for the "clean" task. Small inconsistency: the Act prompt in Table 7 still contains one `think:` step (p. 23), even though the caption says "No thoughts are provided".

### Appendix D. Trajectories (pp. 25–31)

- D.1 FEVER (pp. 25–27): four examples. In example 1951, CoT reasons its way into a wrong SUPPORTS; ReAct and Act say NOT ENOUGH INFO (gold REFUTES) (p. 26). In 3208, CoT and Act say SUPPORTS; ReAct reads "2007" and correctly refutes (p. 27).
- D.2 ALFWorld (pp. 27–30): one game in three styles. ReAct succeeds. Act tries to clean the knife before going to the sink, then repeats the same 4 commands until the step limit (p. 28–29). ReAct-IM writes "I need to find a clean knife", seems to believe the knife is already clean, and repeats `put knife 1` forever (pp. 29–30).
- D.3 WebShop (p. 31, Table 10): Act buys the first item (score 0.125); ReAct reasons about why each listing does not match, picks the right one and options (score 1.0).

### Appendix E. More analysis (pp. 32–33)

- E.1 gives one example per success and failure type from Table 2 (pp. 32–33). Two are worth noting:
  - A ReAct "false positive" (p. 32): search for "About Time" fails, the model invents "About Time is a 2013 film" and still answers. So ReAct also hallucinates when the tool returns nothing useful.
  - The "search error" example (p. 33): `search[goddess frigg]` fails and the model must re-query; this is the "derailed by non-informative search" mode.

## Tables and figures explained

- **Figure 1 (p. 2, seen as image).** Two worked examples. HotpotQA: Standard answers "iPod", CoT hallucinates "Apple TV", Act searches correctly but answers "yes" because it cannot combine the facts, ReAct reformulates the search after a miss and answers correctly. ALFWorld: Act tries to take the pepper shaker from a sink where it is not, twice; ReAct plans where to look and succeeds. The point: thoughts are what let the agent combine observations and recover from a failed search.
- **Table 1 (p. 5, seen as image).** PaLM-540B, HotpotQA EM / FEVER accuracy. Standard 28.7 / 57.1, CoT 29.4 / 56.3, CoT-SC 33.4 / 60.4, Act 25.7 / 58.9, ReAct 27.4 / 60.9, CoT-SC → ReAct 34.2 / 64.6, ReAct → CoT-SC 35.1 / 62.0, supervised SoTA 67.5 / 89.5. Meaning: the differences are small, about 1 to 7 points. ReAct alone is worse than plain Standard prompting on HotpotQA (27.4 vs. 28.7). The gain over Act is +1.7 EM and +2.0 accuracy. The headline wins come from combining with self-consistency, which costs up to 21 extra samples. Everything is about half the supervised state of the art on HotpotQA. FEVER has three classes, so random guessing is about 33%. No variance or significance test is given.
- **Figure 2 (p. 5, seen as image).** Score vs. number of CoT-SC samples (0 to 21). Both combined methods are above plain CoT-SC at every sample count. On HotpotQA ReAct → CoT-SC reaches about 34 with 3 to 5 samples, where CoT-SC needs 21 to reach 33.4. The ReAct and CoT lines are flat dashed references. Meaning: grounding saves sampling cost.
- **Table 2 (p. 6, seen as image).** Hand-labelled modes, percentages within each group of 50. Success: true positive ReAct 94% / CoT 86%; false positive (right answer, hallucinated path) 6% / 14%. Failure: reasoning error 47% / 16%; search result error 23% / n.a.; hallucination 0% / 56%; label ambiguity 29% / 28%. Meaning: ReAct moves failures from "made up facts" to "got stuck or misled by the tool". About 29% of "failures" for both are really label mismatch, so true accuracy is higher than EM says. Each percentage rests on 50 cases, so one case is 2 points.
- **Figure 3 (p. 7, seen as image).** HotpotQA EM by model size, prompting vs. finetuning. The text gives no exact bar values; read from the bars, roughly: prompting at 8B, Standard about 16, CoT about 14, Act about 6, ReAct about 5; at 62B, about 21, 23, 23, 17. Finetuned at 8B, about 16, 14, 24, 25; at 62B, about 24, 25, 31, 32. No 540B finetuning. Meaning: small models cannot learn ReAct from a prompt, but learn it well from 3,000 examples. Finetuned 62B ReAct (about 32) is above the best 540B single prompt (29.4).
- **Table 3 (p. 8, seen as image).** ALFWorld success (%) per task type. All: Act best-of-6 45, ReAct average 57, ReAct best-of-6 71, ReAct-IM average 48, ReAct-IM best-of-6 53, BUTLER best-of-8 37. Meaning: the fair comparison is average vs. average, but the table only gives Act's best, not its average. ReAct's average (57) is 12 points above Act's best (45). The spread across ReAct prompts is large: worst 48, best 71, a 23-point range from changing only which 2 example runs are in the prompt. On "Pick 2", ReAct best equals Act best (41). Per task type ReAct-IM wins "Clean" (68 vs. 58).
- **Table 4 (p. 8, seen as image).** WebShop score / success rate: Act 62.3 / 30.1, ReAct 66.6 / 40.0, IL 59.9 / 29.1, IL+RL 62.4 / 28.7, human expert 82.1 / 59.6. Meaning: +9.9 points success over Act and about +11 over IL+RL, with one example in the prompt instead of thousands of training trajectories. Still 20 points below humans.
- **Table 5 (p. 14, seen as image).** ReAct with PaLM-540B vs. GPT-3: HotpotQA 29.4 vs. 30.8; ALFWorld 70.9 vs. 78.4. Note: 29.4 is the CoT number in Table 1, not ReAct's 27.4. The GPT-3 run is on a 500-question subset, so the HotpotQA PaLM numbers may come from a different sample. The paper does not explain this.
- **Figure 4 (p. 14, seen as image).** Outdated-label example: label 2,664 rooms; ReAct answers 3,104 (2,884 rooms + 220 suites) from current Wikipedia.
- **Figure 5 (p. 15, seen as image).** ALFWorld run fails after the thought "I can find the second keychain (2) later in drawer 4" (a hallucination). Editing two thoughts makes it succeed.
- **Tables 6–10 (pp. 22–31).** Prompts and example trajectories; read as text, not results.

## Key findings to cite (with page numbers)

- ALFWorld: best ReAct 71% vs. best Act 45% vs. BUTLER 37%; worst ReAct prompt 48% (p. 8).
- ReAct beats Act on all six controlled prompt pairs, relative gain 33% to 90%, average 62% (p. 8).
- WebShop success: ReAct 40.0% vs. Act 30.1% vs. IL+RL 28.7% vs. human 59.6% (p. 8).
- HotpotQA EM: ReAct 27.4 vs. CoT 29.4 vs. Act 25.7; FEVER accuracy: ReAct 60.9 vs. CoT 56.3 (pp. 5–6).
- Best combos: ReAct → CoT-SC 35.1 EM; CoT-SC → ReAct 64.6 FEVER (p. 5).
- CoT hallucination is 56% of its failures; ReAct 0% (p. 6).
- ReAct reasoning errors (including loops) are 47% of failures vs. 16% for CoT; non-informative search is 23% (p. 6).
- Dense IM-style thoughts (ReAct-IM) 53% vs. ReAct 71% on ALFWorld (p. 8).
- Finetuned PaLM-62B ReAct beats all PaLM-540B prompting methods on HotpotQA (p. 6).
- GPT-3 with ReAct: 78.4% on ALFWorld (p. 14).

## Quotable sentences

> "reasoning traces help the model induce, track, and update action plans as well as handle exceptions, while actions allow it to interface with and gather additional information from external sources" (p. 1)

> "this “chain-of-thought” reasoning is a static black box, in that the model uses its own internal representations to generate thoughts and is not grounded in the external world" (p. 2)

> "such a structural constraint also reduces its flexibility in formulating reasoning steps, leading to more reasoning error rate than CoT" (p. 6)

> "the model repetitively generates the previous thoughts and actions, and we categorize it as part of “reasoning error” as the model fails to reason about what the proper next action to take and jump out of the loop" (p. 6)

> "Non-informative search, which counts for 23% of the error cases, derails the model reasoning and gives it a hard time to recover and reformulate thoughts." (p. 6)

> "complex tasks with large action spaces require more demonstrations to learn well, which unfortunately can easily go beyond the input length limit of in-context learning" (p. 9)

## Methodology weaknesses and things glossed over

- **No test-set size for the main HotpotQA and FEVER results.** Only the GPT-3 check states 500 questions (p. 14). We cannot judge whether a 1.7-point gap is real.
- **No variance, no confidence intervals, no significance tests** anywhere. Greedy decoding gives one run per prompt. The ALFWorld spread across prompts (48 to 71) shows prompt choice alone moves results by 23 points (p. 8).
- **Best-of-6 reporting.** The headline 71% is the best prompt chosen on the evaluation games themselves (p. 8). This is selection on the test set. Act's average is not reported, so the fair average-vs-average gap is unknown.
- **Table 5 mismatch.** The PaLM ReAct HotpotQA value is 29.4 there (p. 14) but 27.4 in Table 1 (p. 5); 29.4 is CoT's value. Either a typo or a different subset; not explained.
- **Small, hand-picked error analysis.** 50 cases per group, one labelling pass, no inter-rater agreement reported (p. 6).
- **Weak tool by design.** The Wikipedia API is admitted to be weak (p. 4), so the reasoning-vs-acting result may change with a better retriever. Search errors (23%) are partly an artifact of this.
- **Baselines are uneven.** ReAct uses PaLM-540B with prompts; BUTLER and IL are much smaller trained models; the stronger GPT-2 ALFWorld baseline is excluded (p. 7). BUTLER uses beam search, others greedy (p. 8).
- **"No ad-hoc ... example selection" (p. 4)** but the thought style is designed by the authors, and the thought types (goal decomposition, subgoal tracking, commonsense location) are exactly what ALFWorld needs. ReAct-IM is weaker partly because its thoughts were written to leave those out (p. 15). The ablation shows that good thought content matters, not only that thinking matters.
- **Small prompt inconsistencies.** Act prompt for ALFWorld contains a `think:` step (p. 23); FEVER Act prompt labels "Action2" first (p. 20). Minor, but these are the "thought-free" controls.
- **Loop failure is named but not fixed or measured.** It is folded into "reasoning error" (p. 6) and blamed on greedy decoding, with no experiment.
- **Cost not reported.** No token counts, number of LLM calls, or latency, although CoT-SC uses 21 samples and ReAct runs up to 7 steps.
- **Closed model.** PaLM was not public (p. 10), so main results are not reproducible as run.
- **Interpretability and human editing** are shown with single examples only (pp. 14–15), not a user study.

## Open questions the paper leaves

- How to detect and break repeated thought-action loops? Could our work answer it: yes, partly. Our agent logs give loop counts per run; we can report how often loops happen with and without a blueprint.
- How does ReAct behave when the tool returns large, noisy, numeric output (not 5 sentences of Wikipedia)? Yes: kernel trace tools return dense numbers; our tools-only sweep and agent runs measure this.
- Does the content of thoughts (domain procedure) matter more than the act of thinking? ReAct-IM hints yes (p. 8). Yes: our correct / wrong / no blueprint conditions test exactly this, in a real domain.
- How much does prompt choice move results, measured with repeats? Yes: we can report variance across seeds and repeats, which ReAct did not.
- What do long tasks with large action spaces need beyond few-shot examples (p. 9)? Partly: blueprints are a structured, reusable alternative to more in-context examples.
- How should a weak or misleading tool result be handled (23% search errors, p. 6)? Partly: our tools return explicit verdict lines, which reduces ambiguous observations.

## How we can use it

- **Related-work sentence (draft):** "Our agent follows the ReAct pattern, which interleaves free-text reasoning with tool calls and their observations (Yao et al., 2023). ReAct supplies the loop but no domain procedure: its prompts contain only a few example runs, and its own error analysis shows that most failures come from looping and from unhelpful tool results (Yao et al., 2023). Blueprints add the missing procedure and decision rules on top of this loop."
- **Method to borrow:**
  - Build baselines as ablations of one source, the way ReAct derives Standard, CoT and Act from the same trajectories (p. 5). Our "no blueprint" condition should keep the same tools, prompt skeleton and model, only removing the blueprint text.
  - Hand-label a sample of agent runs into failure modes (Table 2 style, p. 6): wrong reasoning, loop, tool error, hallucination, label ambiguity. Report inter-rater agreement, which ReAct did not.
  - Report average and spread across prompts and repeats, not only the best.
- **Compare with our results:**
  - ReAct-IM vs. ReAct (53 vs. 71, p. 8) is the closest prior evidence that thought content matters. Our wrong-blueprint and no-blueprint conditions extend this to a real operations domain.
  - Our failure-mode counts can be placed next to Table 2: do kernel-trace runs show the same shift from hallucination to loop/tool errors?
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may say "your gains come from the ReAct loop, not the blueprints". Our no-blueprint condition runs the same ReAct-style loop, so the gap isolates the blueprint. A reviewer may also ask for variance and cost; ReAct sets a low bar here, but we should not copy that. No PLAN.md ids checked; to verify.

**Threats a reviewer could raise against us based on this paper:**
- Best-of-N selection on the test set (as ReAct does on ALFWorld) would be a leakage issue. Our frozen dev/test protocol must show that blueprints and prompts were fixed before the held-out test.
- Prompt sensitivity: a 23-point spread from example choice (p. 8) means our blueprint wording could matter as much as the blueprint idea. We should test paraphrased or reordered blueprints if time allows.
- Thought content tuned to the benchmark (ReAct's ALFWorld thoughts mirror the task types) has a parallel in blueprints written while looking at our own runs. The held-out set and the industry case address this.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- No kernel, trace, log or metric data in this paper. The link is the agent architecture: our RCA agent is a ReAct-style loop where actions are trace-analysis tool calls and observations are tool outputs.
- The three ReAct failure modes map directly to trace RCA: (1) loops, where the agent reruns the same tool; (2) "non-informative search", where a tool returns nothing useful for this fault and the agent cannot recover (p. 6); (3) hallucinated thoughts after an empty result (example on p. 32). Blueprints aim at (1) and (2) by fixing the order of checks and giving each tool a verdict line.
- ReAct's sparse thoughts for long tasks (p. 4) and its finding that goal decomposition and subgoal tracking are what make Act fail without thoughts (p. 8) support writing the blueprint "procedure" as ordered subgoals.
- The human thought-edit result (p. 14–15) is a light precedent for giving engineers editable, readable reasoning in an RCA tool.

## To verify

- Official ICLR 2023 / OpenReview citation details (no page numbers or DOI printed in this PDF).
- Test-set sizes for the main HotpotQA and FEVER results (not stated in this version).
- Why Table 5 reports 29.4 for PaLM-540B ReAct on HotpotQA when Table 1 gives 27.4.
- Figure 3 bar values above are read by eye from the image; exact values are not in the text.
- PLAN.md reviewer-comment ids for the "How we can use it" section.

## Terms

- ReAct: a prompting method where an LLM writes a reasoning step ("thought"), then a tool action, then reads the result, and repeats.
- Chain-of-thought (CoT): prompting an LLM to write out its reasoning steps before the answer, without any tool use.
- Self-consistency (CoT-SC): sample many CoT answers at a higher temperature and take the majority answer.
- Few-shot prompting: putting a small number of worked examples in the prompt instead of training the model.
- In-context example (exemplar): one full worked example run placed in the prompt to show the model the format.
- Act-only baseline: the same agent with all thoughts removed, so it only issues actions.
- Inner Monologue (IM): an earlier agent method where the "thoughts" mainly restate environment feedback and the current goal.
- Trajectory: the full sequence of thoughts, actions and observations in one task run.
- Greedy decoding: the model always picks the single most likely next token, so each run is deterministic.
- Exact match (EM): the answer counts as correct only if it equals the gold label string after normalisation.
- HotpotQA: a question-answering benchmark where each answer needs facts from two or more Wikipedia pages.
- FEVER: a benchmark where a claim must be labelled supported, refuted, or not enough information.
- ALFWorld: a text-based household game where an agent must complete chores by typing actions.
- WebShop: a simulated shopping website where an agent must buy a product that matches a text instruction.
- Imitation learning (IL): training a model to copy expert action sequences.
- Bootstrapped finetuning: training a model on its own correct outputs generated earlier (as in STaR).
- Hallucination: the model states facts that are not true or not supported by any source.
- Best-of-N reporting: running several prompt variants and reporting only the best score, which can overstate performance.
