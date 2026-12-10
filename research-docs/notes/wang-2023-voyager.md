# Voyager: an LLM agent in Minecraft that grows a library of verified code skills

## Citation

- **APA:** Wang, G., Xie, Y., Jiang, Y., Mandlekar, A., Xiao, C., Zhu, Y., Fan, L., & Anandkumar, A. (2023). Voyager: An open-ended embodied agent with large language models. *arXiv preprint* arXiv:2305.16291v2.
- **In-text:** (Wang et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_Voyager-An-Open-Ended-Embodied-Agent-with-Large-Language-Models.pdf`
- **Version:** preprint, arXiv:2305.16291v2 [cs.AI], dated 19 Oct 2023 (p. 1). The PDF names no venue. 42 pages: main text pp. 1-11, references pp. 11-18, appendices pp. 19-42. If a peer-reviewed version exists, its page numbers will differ.
- **Cite key:** wang2023voyager
- First author and year confirmed: Guanzhi Wang (NVIDIA, Caltech), 2023 (p. 1). Affiliations: NVIDIA, Caltech, UT Austin, Stanford, UW Madison (p. 1). Project page: https://voyager.minedojo.org (p. 1).

```bibtex
@article{wang2023voyager,
  author  = {Wang, Guanzhi and Xie, Yuqi and Jiang, Yunfan and Mandlekar, Ajay and Xiao, Chaowei and Zhu, Yuke and Fan, Linxi and Anandkumar, Anima},
  title   = {{Voyager}: An Open-Ended Embodied Agent with Large Language Models},
  journal = {arXiv preprint arXiv:2305.16291},
  year    = {2023},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {},
  note    = {v2, 19 Oct 2023}
}
```

## Why it matters for our paper (2-4 lines)

Voyager is the classic "skill library" paper: the agent writes code skills, checks them, stores them, and retrieves them by embedding search. It is the closest well-known analogue to our blueprint library. Use it in related work (agent memory / skill libraries) and in the discussion of how our blueprints differ: ours are written by experts and checked against labelled runs; Voyager's are written by the LLM and checked by another LLM call on one execution. It also gives us an evaluation pattern to copy (component ablations, "library given to another agent", top-k retrieval accuracy, model-version robustness).

## At a glance

| Item | Detail |
| --- | --- |
| Type | method (LLM agent architecture) with empirical evaluation |
| Data source | Live Minecraft simulation (MineDojo + Mineflayer JavaScript API) (p. 6) |
| Scope (country, system, domain) | Video game (Minecraft); embodied agents; no software systems or observability data |
| Period | Runs done with gpt-4-0314 (main) and gpt-4-0613 (extra check) (p. 6, p. 42) |
| Sample size (N, unit) | 3 trials per method, 160 prompting iterations each (exploration); 4 unseen tasks x 3 trials, 50 iterations cap (generalization); 309 samples for retrieval accuracy (pp. 7-8, 39, 42) |
| Main method | Three parts: automatic curriculum (GPT-4 proposes next task), skill library (verified JS functions indexed by embedding of a GPT-3.5 description), iterative prompting (environment feedback + execution errors + GPT-4 self-verification, max 4 rounds) (pp. 3-6) |
| Evaluation (metric, baseline) | Distinct items found, prompting iterations to reach tech-tree levels, map coverage, success on unseen tasks; baselines ReAct, Reflexion, AutoGPT (all re-implemented by the authors) plus 6 ablations (pp. 6-9) |
| Main finding (one line, with number) | 63 unique items in 160 iterations, 3.3x the best baseline; the only method to reach the diamond tool level (1/3 trials) (p. 7) |

## Section-by-section notes

### Abstract

- Claims "the first LLM-powered embodied lifelong learning agent in Minecraft" (p. 1).
- Three components: automatic curriculum, "ever-growing skill library of executable code", iterative prompting with environment feedback, execution errors and self-verification (p. 1).
- No fine-tuning. GPT-4 is used as a black box through prompts (p. 1).
- Headline numbers: 3.3x more unique items, 2.3x longer distances, tech-tree milestones up to 15.3x faster than prior state of the art (p. 1).
- Claims the learned skill library transfers to a new Minecraft world for new tasks (p. 1).

### 1. Introduction

- Problem: earlier LLM agents are not "lifelong learners" that "progressively acquire, update, accumulate, and transfer knowledge" (p. 2).
- Minecraft is used because it has no fixed end goal and a tech tree to unlock (p. 2).
- Three wanted abilities: propose tasks that fit the current skill and world state; refine skills from feedback and "commit mastered skills to memory"; explore on its own (p. 2).
- Design choice: code as the action space, not low-level motor commands, because programs express long, composable actions (p. 2).
- Each program is "indexed by the embedding of its description" and retrieved in similar situations later. Complex skills are built by composing simpler ones (p. 3).
- Iterative prompting loop: run the program, collect game observations and interpreter errors, feed them back to GPT-4, repeat "until a self-verification module confirms the task completion", then store the program (p. 3).

### 2. Method

#### 2.1 Automatic curriculum (pp. 3-4)

- GPT-4 is asked for the next task, with the goal "discovering as many diverse things as possible". The authors call this "an in-context form of novelty search" (p. 2).
- Prompt has four parts (p. 4): (1) directives such as "The next task should not be too hard"; (2) agent state (inventory, equipment, nearby blocks and entities, biome, time, health, hunger, position); (3) completed and failed tasks; (4) extra context: GPT-3.5 asks itself questions and answers them. GPT-3.5 is used here "due to budgetary considerations" (p. 4).
- Fig. 3 (p. 3) shows example proposals: e.g. hunger 0 and pigs nearby gives "Kill 1 pig".

#### 2.2 Skill library (pp. 4-5)

This is the part most relevant to us.

- **What a skill is:** an executable JavaScript function that completes one task proposed by the curriculum (p. 4).
- **How it is created:** GPT-4 writes code. The prompt includes code-writing guidelines (e.g. "Your function will be reused for building more complex functions. Therefore, you should make it generic and reusable."), the control primitive APIs, retrieved relevant skills, last round's code with feedback, errors and critique, the agent state, and chain-of-thought (pp. 4-5).
- **How it is stored:** in a vector database. Key = embedding of a description of the program; the description is written by GPT-3.5. Value = the program code (Fig. 4, p. 4).
- **How it is retrieved:** for a new task, GPT-3.5 first writes a general suggestion for solving it. This is combined with environment feedback to form the query. The top-5 most similar skills are put into the prompt (Fig. 4, p. 4; p. 5).
- **When it is stored:** only after self-verification says the task succeeded (p. 5-6; pseudocode p. 19).
- Note: the paper says nothing about deduplication, versioning, pruning, or re-checking a stored skill later. One example skill is named `smeltFiveRawIronV2` (p. 32), which hints at name-clash handling in the code, but the paper does not explain it.

#### 2.3 Iterative prompting mechanism (pp. 5-6)

- Three feedback types (p. 5):
  1. Environment feedback: progress messages printed with `bot.chat()` inside the primitives, e.g. "I cannot make an iron chestplate because I need: 7 more iron ingots".
  2. Execution errors from the JavaScript interpreter (e.g. "No item named acacia_axe", Fig. 5).
  3. Self-verification: "we instantiate another GPT-4 agent for self-verification". It gets the agent state and task, says if the task succeeded, and gives a critique if not (p. 5). The authors say this is "more comprehensive than self-reflection" because it both checks success and reflects on mistakes (p. 5).
- Stop rule: if stuck after 4 rounds of code generation, ask the curriculum for a different task (p. 6).
- Fig. 6 (p. 6) shows the critic judging from inventory, e.g. rotten flesh in inventory means a zombie was killed.

### 3. Experiments

#### 3.1 Setup (p. 6)

- gpt-4-0314 and gpt-3.5-turbo-0301 for text; text-embedding-ada-002 for embeddings (p. 6).
- Temperature 0 everywhere except the curriculum (0.1, for diversity) (p. 6).
- MineDojo simulator; Mineflayer JavaScript APIs for motor control (p. 6).

#### 3.2 Baselines (pp. 6-7)

- "there is no LLM-based agents that work out of the box for Minecraft", so the authors re-interpret ReAct, Reflexion and AutoGPT for this setting (p. 6).
- ReAct gets environment feedback and agent state. Reflexion adds execution errors and Voyager's own self-verification module. AutoGPT is re-implemented with GPT-4 task decomposition and gets state, feedback and errors (p. 6).
- AutoGPT lacks skill library, self-verification and automatic curriculum (p. 6).
- They do not compare with pixel-input agents (VPT etc.), since Voyager uses the high-level Mineflayer API; they call that comparison not "apple-to-apple" (p. 6).

#### 3.3 Evaluation results (pp. 7-8)

- **Exploration:** 63 unique items in 160 iterations, "3.3x many novel items compared to its counterparts" (p. 7). ReAct and Reflexion "struggle to make significant progress" given the abstract goal (p. 7).
- **Tech tree:** wooden level 15.3x faster, stone 8.5x, iron 6.4x; only Voyager reaches diamond (Table 1, p. 7).
- **Map traversal:** 2.3x longer distances (Fig. 7, p. 7).
- **Zero-shot generalization:** clear inventory, new world, 4 unseen tasks (diamond pickaxe, golden sword, lava bucket, compass). For both Voyager and AutoGPT, GPT-4 breaks the task into subgoals (p. 8). Voyager solves all four in 3/3 trials; plain AutoGPT, ReAct and Reflexion solve none within 50 iterations (Table 2, p. 8).
- The skill library "gives a boost to AutoGPT" and is called "a plug-and-play asset" (p. 8).

#### 3.4 Ablation studies (pp. 8-9)

Six choices ablated: automatic curriculum, skill library, environment feedback, execution errors, self-verification, GPT-4 for code (p. 8). Details in B.3 (p. 39).

- Random curriculum: item count "drops by 93%" (p. 8).
- Manual curriculum (10 fixed steps to diamond) is worse than automatic (p. 8; list on p. 39).
- Without skill library: the agent tends "to plateau in the later stages" (p. 8).
- Without self-verification: "-73%" items; called "the most important among all the feedback types" (p. 9).
- GPT-3.5 instead of GPT-4 for code: GPT-4 gets "5.7x more unique items" (p. 9).

#### 3.5 Multimodal feedback from humans (p. 9)

- GPT-4 API was text only at the time, so no vision (p. 9).
- Humans can act as the critic (visual critique) or as the curriculum (break a building task into steps). Shown qualitatively by building a Nether Portal and a house (Fig. 10, p. 9). No numbers.

### 4. Limitations and future work (p. 10)

- **Cost:** GPT-4 "is 15x more expensive than GPT-3.5", but Voyager needs GPT-4's code quality (p. 10). No token or dollar totals are given anywhere.
- **Inaccuracies:** the agent still gets stuck; self-verification sometimes fails, e.g. "not recognizing spider string as a success signal of beating a spider" (p. 10).
- **Hallucinations:** curriculum proposes items that do not exist ("copper sword"); code uses cobblestone as fuel; code calls functions not in the API (p. 10).

### 5. Related work (pp. 10-11)

- Minecraft agents: low-level RL controllers (VPT, DreamerV3, MineDojo) versus LLM high-level planners (DEPS, Plan4MC, DECKARD) (p. 10).
- LLMs for planning: Inner Monologue, Code as Policies, ProgPrompt, ReAct, Reflexion, AutoGPT, Generative Agents (memory, but actions are not executable), SPRING (game manual knowledge) (p. 10). Claim: "All these works lack a skill library" (p. 10).
- Code generation with execution feedback: execution-guided synthesis, majority voting, LEVER (trained verifier), CLAIRIFY (rule-based verifier) (p. 11). Voyager differs by combining env feedback, errors and self-verification (p. 11).

### 6. Conclusion, 7. Broader impacts, 8. Acknowledgements (p. 11)

- Restates claims. Calls Voyager "a starting point to develop powerful generalist agents without tuning the model parameters" (p. 11).
- Robotics use would need human safety constraints (p. 11).

### Appendix A. Method details (pp. 19-37)

- **A.1 Pseudocode (p. 19):** loop: curriculum proposes task; up to 4 rounds of (retrieve skills using task + env feedback, generate code, run it, critic checks success); on success add skill and mark task completed, else mark failed. Note: retrieval is redone every round with the new environment feedback.
- **A.2 Prompting (pp. 19-20):** to save tokens, they concatenate a system prompt and a user prompt per call, not multi-turn chat (p. 20).
- **A.3 Curriculum (pp. 20-24):** full state fields listed (p. 20). GPT-3.5 self-asks questions, each tied to a "concept" used to fetch a wiki page; the wiki is "optional" because GPT-3.5 already knows Minecraft (p. 20). Warm-up schedule (Table A.1, p. 21) adds state fields gradually: core inventory, equipment, nearby blocks and position from task 0; nearby entities at 5; full inventory at 7; biome and recently seen blocks at 10; health, hunger, time and extra context at 15. Full prompts 1-3 (pp. 21-24). The curriculum prompt bans tasks that need visual verification ("All the placing, building, planting, and trading tasks should be avoided", p. 22). So the curriculum is shaped to fit what the text-only critic can check.
- **A.4 Skill library (pp. 24-34):** the authors hand-wrote control primitives (`exploreUntil`, `mineBlock`, `craftItem`, `placeItem`, `smeltItem`, `killMob`, chest helpers) plus Mineflayer calls (pp. 24-25). Full code-generation prompt (Prompt 4, pp. 26-31) includes rules like "Reuse the above useful programs as much as possible", "make it generic and reusable", "Do not write infinite loops", "maxDistance should always be 32 ... Do not cheat" (p. 30). Prompt 5 (pp. 31-32) writes the skill description: no function name, at most 6 sentences, one line. Five example skills (pp. 32-34), e.g. `craftWoodenPlanks`, `catchFiveFishSafely`.
- **A.5 Self-verification (pp. 35-37):** critic sees the agent state minus recently seen blocks and nearby entities, the task, the task context, chain-of-thought, and few-shot examples (p. 35). Output is JSON with reasoning, success boolean and critique (p. 35). Few-shot rules are domain heuristics: "For mining and smelting tasks, you only need to check inventory"; eating succeeds if hunger is 20.0 (pp. 35-37).
- **A.6 System comparison (pp. 37-38):** Table A.2 says Voyager is the only one with automatic curriculum, iterative planning and a self-generated skill library, and gradient-free. Plan4MC has a "pre-defined" skill library (p. 38).

### Appendix B. Experiment details (pp. 38-42)

- **B.1 (p. 38):** many `bot.chat()` calls and try-catch blocks were added to Mineflayer functions. If the bot dies, it respawns and "its inventory is preserved". It recycles crafting table and furnace after each program. These are environment conveniences that help every method but are central to Voyager's feedback.
- **B.2 Baselines (p. 38):** ReAct and Reflexion: one round from scratch plus three refinement rounds, repeated. AutoGPT: a subgoal counts as done if no execution error; replan if three subgoals in a row give no new item. Task for all baselines: "explore the world and get as many items as possible" (p. 38). Table A.3 (p. 39) lists which feedback each gets.
- **B.3 Ablations (p. 39):** manual curriculum = 10 fixed steps to a diamond; random curriculum = random choice among 101 items Voyager had obtained; w/o self-verification = refine 3 rounds with no success check; GPT-3.5 variant keeps GPT-4 for curriculum and critic.
- **B.4.1 (pp. 39-40):** item lists per trial. Voyager trial 3 includes 'diamond' and 'diamond_sword'. ReAct trials got 4, 4 and 2 items; Reflexion 5, 5, 5; AutoGPT 11, 22, 25 (p. 40).
- **B.4.2 (p. 41):** trajectories (Fig. A.2) are plotted from positions where the agent called GPT-4. Fig. 7 is "the smallest circle enclosing each trajectory". Biome lists per trial.
- **B.4.3 (pp. 41-42):** Fig. A.3 for diamond pickaxe and compass, same pattern as Fig. 8.
- **B.4.4 Skill retrieval accuracy (p. 42):** 309 samples; top-1 80.2 +/- 3.0, top-5 96.5 +/- 0.3 (Table A.4). How the "correct" skill was labelled is not explained.
- **B.4.5 Model variation (p. 42):** gpt-4-0613 gives "roughly the same" curve as gpt-4-0314 (Fig. A.4).

## Tables and figures explained

All result figures and tables were viewed as page images (pp. 1, 4, 7, 8, 9, 41, 42).

- **Fig. 1 (p. 1): distinct items vs prompting iterations.** Voyager rises steadily to about 63 at 160 iterations. Voyager without skill library rises in step until about 30-40 iterations, then flattens near 37. AutoGPT reaches about 19. ReAct and Reflexion stay flat at about 4-5. Shaded bands are shown but the paper does not say if they are std or min-max. Meaning: most of the early gain (first 25 iterations) is the same with and without the library. The library matters after the easy items are taken.
- **3.3x (p. 7):** from the per-trial lists on p. 40, AutoGPT averages (11+22+25)/3 = 19.3 items. 63 / 19.3 = 3.3. So "prior SOTA" here is the authors' own AutoGPT re-implementation. (Division is my own check.)
- **Table 1 (p. 7): iterations to reach each tech level, mean +/- std over 3 trials, cap 160.**
  - AutoGPT: wooden 92 +/- 72, stone 94 +/- 72, iron 135 +/- 103, diamond 0/3.
  - Voyager w/o skill library: 7 +/- 2, 9 +/- 4, 29 +/- 11, diamond 0/3.
  - Voyager: 6 +/- 2, 11 +/- 2, 21 +/- 7, diamond 102 (1/3).
  - The "15.3x faster" is 92 / 6 (wooden); 8.5x is 94 / 11; 6.4x is 135 / 21 (my arithmetic matches the text).
  - Meaning: the big speedups come from comparing with AutoGPT, whose std is almost as big as its mean (72 on 92), so with 3 trials those ratios are very noisy. Against its own no-library ablation, Voyager is no faster on wood and stone (stone: 11 vs 9, i.e. slightly slower) and modestly faster on iron (21 vs 29). The diamond result is one success out of three. So the skill library's benefit on the tech tree is small; the curriculum and feedback loop do most of the work.
- **Fig. 7 / Fig. A.2 (p. 7, p. 41): map coverage.** Circles enclosing each trajectory; Voyager's circle is clearly the largest in both maps. "2.3x longer distances" is not defined precisely (path length? circle diameter?). Trajectory points are only where GPT-4 was called, so it is coarse.
- **Table 2 (p. 8): unseen tasks, iterations to success, cap 50, 3 trials.**
  - Voyager: 19 +/- 3, 18 +/- 7, 21 +/- 5, 18 +/- 2, all 3/3.
  - Voyager w/o library: 36 (2/3), 30 +/- 9, 27 +/- 9, 26 +/- 3.
  - AutoGPT w/ Voyager's library: 39 (1/3), 30 (1/3), 0/3, 30 (2/3).
  - Plain AutoGPT, ReAct, Reflexion: 0/3 on all.
  - Meaning: this is the clearest evidence for the library. With the library, Voyager needs about 30-45% fewer iterations than without it (e.g. 18 vs 30 on golden sword), and success goes from 11/12 to 12/12 trials. Giving the library to AutoGPT lifts it from 0/12 to 4/12 successes. That shows the stored skills carry real know-how, but also that the library alone is not enough without Voyager's feedback loop.
- **Fig. 8 / Fig. A.3 (p. 8, p. 42):** step plots of subgoal progress (wood log, crafting table, ... target). AutoGPT plateaus early (e.g. at crafting table or stone pickaxe). Voyager reaches the goal first in all four tasks.
- **Fig. 9 (p. 9): ablations, distinct items vs iterations (read off the plot, approximate).**
  - Left: full Voyager about 63; w/o skill library about 37; manual curriculum about 17 (dashed line after it stops rising); GPT-3.5 about 11; random curriculum about 4-5.
  - Right: w/o execution errors about 27; w/o environment feedback about 25; w/o self-verification about 16.
  - The text numbers fit: -93% for random (63 to about 4.4), -73% for no self-verification (63 to about 17), 5.7x for GPT-4 vs GPT-3.5 (63 / 11) (pp. 8-9).
  - Meaning: every component matters for this "count new items" metric. The largest single loss is the curriculum and the code model. Removing self-verification hurts more than removing the library, because without a success check the agent cannot decide when to move on.
- **Table A.4 (p. 42): retrieval accuracy.** Top-1 80.2%, top-2 89.3%, top-3 93.2%, top-4 95.2%, top-5 96.5%. Meaning: in 1 of 5 cases the best match is not the right skill, which is why they pass five skills to the prompt. They rely on the LLM to pick the right one from five.
- **Fig. A.4 (p. 42):** gpt-4-0314 and gpt-4-0613 curves overlap within the bands, both near 60-62 items at 160 iterations.
- **Table A.1 (p. 21):** warm-up schedule (see A.3 above). It is a hand-tuned design choice with no ablation.
- **Figs. 2, 3, 5, 6, 10, A.1** are illustrations or examples, not results. Fig. 10 is qualitative only.

## Key findings to cite (with page numbers)

- 63 unique items in 160 prompting iterations, 3.3x the baselines (p. 7).
- Wooden, stone, iron tech levels reached 15.3x, 8.5x and 6.4x faster than AutoGPT; only Voyager reached diamond, in 1 of 3 trials at 102 iterations (Table 1, p. 7).
- On 4 unseen tasks in a new world, Voyager succeeded in all 12 trials; ReAct, Reflexion and AutoGPT in none; AutoGPT with Voyager's skill library in 4 of 12 (Table 2, p. 8).
- Removing the skill library makes the agent "plateau in the later stages" (p. 8).
- Random curriculum: -93% items; no self-verification: -73%; GPT-3.5 instead of GPT-4 for code: GPT-4 gets 5.7x more items (pp. 8-9).
- Skill retrieval top-1 accuracy 80.2%, top-5 96.5% on 309 samples (p. 42).
- GPT-4 is "15x more expensive than GPT-3.5" (p. 10).
- Self-verification can be wrong, e.g. missing spider string as evidence of a kill (p. 10).

## Quotable sentences

> "an ever-growing skill library of executable code for storing and retrieving complex behaviors" (p. 1)

> "Each program is indexed by the embedding of its description, which can be retrieved in similar situations in the future." (p. 3)

> "Instead of manually coding success checkers for each new task proposed by the automatic curriculum, we instantiate another GPT-4 agent for self-verification." (p. 5)

> "This demonstrates that the skill library serves as a versatile tool that can be readily employed by other methods, effectively acting as a plug-and-play asset to enhance performance." (p. 8)

> "Self-verification serves as a critical mechanism to decide when to move on to a new task or reattempt a previously unsuccessful task." (p. 9)

> "Occasionally, self-verification module may also fail, such as not recognizing spider string as a success signal of beating a spider." (p. 10)

## Methodology weaknesses and things glossed over

- **Only 3 trials per method, no statistical tests** (pp. 7-8). AutoGPT's std (72 on a mean of 92) shows how noisy single runs are. The "up to 15.3x" headline rests on this.
- **Skills are verified by an LLM, not by ground truth.** The critic is GPT-4 reading the inventory (p. 5, pp. 35-37). The paper never measures the critic's accuracy, and admits it fails sometimes (p. 10). A wrongly accepted skill goes into the library and is reused. There is no count of wrong or broken skills in the final library.
- **No library maintenance.** No dedup, no versioning, no deletion, no re-verification of old skills when reused in a new world (pp. 4-5). Long-run library quality is untested.
- **Retrieval accuracy ground truth is not described** (p. 42). Who decided which skill was "relevant" for the 309 samples is not said.
- **"Unseen tasks" overlap heavily with learned skills.** The library was built in lifelong runs that already crafted iron pickaxes, furnaces, etc. (p. 40). The four test tasks reuse those steps (Fig. 8, Fig. A.3). Also GPT-4 decomposes the test task into subgoals for Voyager and AutoGPT (p. 8). This is transfer to a new world, not to new kinds of tasks.
- **Weak, re-implemented baselines.** ReAct, Reflexion and AutoGPT were built for NLP tasks and re-interpreted by the authors (p. 6, p. 38). They get only the abstract goal "explore the world and get as many items as possible" (p. 38). Comparing a curriculum agent with agents that have no curriculum on an "items found" metric favours Voyager by design.
- **Cost measured in "prompting iterations", not tokens or money.** One Voyager iteration also includes curriculum calls, GPT-3.5 question/answer calls, description writing, embedding and a GPT-4 critic call (pp. 4-5, 19-20). Baselines make fewer calls per iteration. No total cost is reported, only "15x" per-token pricing (p. 10).
- **Much expert knowledge is hidden in the hand-written API.** The control primitives (`mineBlock`, `craftItem`, `smeltItem`, ...), the `bot.chat()` progress messages, try-catch handling, respawn with inventory kept, and auto-recycling of tables (pp. 24-25, 38) are written by humans. The critic's few-shot rules are domain heuristics (pp. 35-37). So "without human intervention" (p. 1) holds during the run, not in the setup.
- **Curriculum is restricted to what the critic can check.** Building, placing, planting and trading tasks are banned (p. 22). The task space is shaped to fit the verifier.
- **Warm-up schedule (Table A.1, p. 21) and the 4-round limit (p. 6) are not ablated.**
- **Distance metric undefined.** "2.3x longer distances" (p. 7) vs "smallest circle enclosing each trajectory" (p. 41), sampled only at GPT-4 calls.
- **Reproducibility:** gpt-4-0314 is a dated model snapshot. The B.4.5 check with gpt-4-0613 helps, but only for the exploration curve (p. 42).
- **Shaded bands in curves are not defined** (Figs. 1, 9, A.4).

## Open questions the paper leaves

- How accurate is the LLM critic, and how many stored skills are wrong? — Yes, our setting can answer the analogue: our tools have labelled runs, so we can measure verdict accuracy directly (tools-only sweep, false-alarm rate).
- What happens when retrieval returns a wrong or misleading skill? Voyager never tests a "wrong skill" condition. — Our "agent with wrong blueprint" condition answers this directly for diagnosis.
- Does the library stay useful as it grows to hundreds of skills (retrieval noise, duplicates)? — Partly: we have 74 blueprints and a selector; we can report selector top-k accuracy as the library grows.
- Can skills transfer to genuinely new task types, not just a new world? — Our held-out test set and second application (Train Ticket) plus the industry case are closer to this.
- Can a self-generated library match an expert-written one? — Open for us too; we could test a Voyager-style auto-generated blueprint against our expert ones as future work.
- How much of the gain comes from the hand-written primitives versus the LLM? — Not answered; analogous to asking how much our per-blueprint tools carry versus the agent.

## How we can use it

- **Related-work sentence (draft):** "Voyager (Wang et al., 2023) showed that an LLM agent can grow a library of executable skills, each written by the model, accepted after an LLM self-check, and retrieved by embedding similarity. Our blueprints are also reusable, executable procedures, but they encode expert diagnosis knowledge, and each decision tool is checked against labelled runs rather than by the model's own judgement."
- **Method to borrow:**
  - Report selector accuracy like Table A.4: top-1 through top-k on a labelled sample (p. 42).
  - The "library given to another agent" test (AutoGPT w/ library, Table 2, p. 8): run our blueprints with a different harness or model to show the blueprints, not our agent loop, carry the knowledge.
  - Model-version robustness check like B.4.5 (p. 42): rerun a subset with another model snapshot.
  - Per-component ablation curves (Fig. 9): tools only vs blueprint text only vs both.
- **Compare with our results:**
  - Creation: Voyager = LLM writes the skill during exploration (p. 4). Ours = expert writes the blueprint, refined with an agent-feedback loop, evidence-first on our data.
  - Verification: Voyager = one execution, GPT-4 critic, inventory heuristics (p. 5, pp. 35-37). Ours = tools run on many labelled runs; verdict line; false-alarm counts; frozen dev/test split.
  - Storage: Voyager = vector DB, key = GPT-3.5 description embedding, value = code (p. 4). Ours = one folder per problem with blueprint text, skill, scripts, results and evidence.
  - Retrieval: Voyager = top-5 by embedding similarity of task + GPT-3.5 suggestion + env feedback, re-done every round (p. 4, p. 19). Ours = an LLM selector picks one blueprint from the trace evidence.
  - Content: Voyager skills are action procedures (how to do X). Ours are diagnostic procedures with mechanism, signal, decision rule and limits (how to tell if X is the cause).
  - Data: Voyager uses game state text only; no metrics, logs, app traces or kernel traces.
  - Evaluation: Voyager has 3 trials, no held-out split, no leakage control, cost only as iterations. Ours has a held-out test set and measured cost.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer: "Why hand-write 74 blueprints? Voyager learns skills automatically." Answer: Voyager's verifier is an LLM with no measured accuracy (p. 10); diagnosis needs ground-truth verification, which we have. Consider a small auto-generated blueprint baseline as future work.
  - Reviewer: "Is the gain from the blueprints or from the hand-built tools?" Voyager has the same confound (hand-written primitives, pp. 24-25). We can separate them with our tools-only sweep vs agent conditions.
  - Reviewer: "Selector errors?" Report top-k accuracy, as Voyager does.
  - (No PLAN.md ids given in the brief; map to ids later.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

No direct link to kernel tracing or observability data. The link is on the agentic side only: Voyager's verified, reusable, retrievable code-skill library is the best-known precedent for our blueprint library, and its iterative loop (run code, read execution errors and feedback, refine) is close to how our agent runs trace-analysis tools and reads their output.

## To verify

- Whether a peer-reviewed version exists and its venue, volume and pages. The PDF (arXiv v2) names no venue (p. 1).
- How the 2.3x distance number was computed (path length or enclosing-circle size) (p. 7, p. 41).
- What the shaded bands in Figs. 1, 9, A.4 mean (std or min-max).
- The numbers I read off Fig. 9 are approximate, from the plot image.

## Terms

- Embodied agent: an agent that acts inside a world (real or simulated) through a body, here a Minecraft character.
- Lifelong learning: an agent keeps learning new things over a long time and reuses what it learned before, without forgetting it.
- Catastrophic forgetting: when a model learns something new and loses what it knew before.
- Automatic curriculum: the system itself picks the next task, at the right difficulty, instead of a human writing a fixed list.
- Skill library: a store of reusable procedures (here, code functions) that the agent saved after they worked, to use again later.
- Vector database: a store where each item is saved with a list of numbers (an embedding) so you can find items with similar meaning.
- Embedding: a list of numbers that represents the meaning of a text, so similar texts get similar numbers.
- Top-k retrieval accuracy: how often the correct item is among the k best matches returned by a search.
- Self-verification: the agent (here, a second LLM call) checks whether its own action achieved the task and, if not, says what went wrong.
- Iterative prompting: run the generated code, feed results and errors back to the LLM, and ask it to fix the code, several rounds in a row.
- Code as action space: the agent acts by writing programs that call an API, not by pressing single keys or moving joints.
- Control primitives: small hand-written API functions (e.g. "mine this block") that the LLM's code is allowed to call.
- Novelty search: an exploration strategy that rewards doing new things rather than reaching one fixed goal.
- Zero-shot generalization: solving a new task without extra training or examples for that task.
- Ablation study: removing one part of a system at a time to see how much each part contributes.
- Tech tree: in Minecraft, the ordered chain of tools (wooden, stone, iron, diamond) where each level needs the one before.
- MineDojo / Mineflayer: a Minecraft research framework and a JavaScript library for controlling a Minecraft bot.
- ReAct / Reflexion / AutoGPT: earlier LLM agent methods: reason-then-act loops, a version that adds self-reflection on mistakes, and a tool that splits a goal into subgoals.
