# Agent Skills Can Be Harmful: skill-induced failures in LLM agents

## Citation

- **APA:** Dong, G., Gao, Y., Li, L., Xu, T., Hua, Y., & Yang, F. (2026). Agent skills can be harmful: An empirical study of skill-induced failures in LLM agents. *arXiv preprint* arXiv:2608.11888v1.
- **In-text:** (Dong et al., 2026)
- **PDF:** `research-docs/papers/round1/Dong_2026_SkillsHarmful.pdf`
- **Version:** Preprint, arXiv:2608.11888v1 [cs.AI], 12 Aug 2026 (p. 1). Not peer reviewed as far as the PDF shows. Page numbers are from the 12-page arXiv PDF and may differ in any published version.
- **Cite key:** dong2026skillsharmful <!-- citation tooling comes later; keep the key stable -->

```bibtex
@misc{dong2026skillsharmful,
  author        = {Dong, Gen and Gao, Yanjie and Li, Liqun and Xu, Tianyin and Hua, Yu and Yang, Fan},
  title         = {Agent Skills Can Be Harmful: An Empirical Study of Skill-Induced Failures in {LLM} Agents},
  year          = {2026},
  eprint        = {2608.11888},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI}
}
```

Affiliations (p. 1): Huazhong University of Science and Technology; Microsoft Research; Microsoft; University of Illinois Urbana-Champaign. Work done during the first author's internship at Microsoft Research. Corresponding author: Yanjie Gao.

## Why it matters for our paper (2–4 lines)

This is the closest published evidence that a topically relevant skill (our blueprint is a kind of skill) can make an agent worse, not only "no better". It gives us a ready failure taxonomy and a paired "with skill vs no skill vs other skill" measurement design, which is exactly our correct / wrong / no-blueprint test. Use it in related work, in the method (justify the wrong-blueprint and no-blueprint arms and the cost metrics), and in the discussion (selector risk, blueprint length and mandatory checklists).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study + small tool (SkillTriage) |
| Data source | Two skill benchmarks: SkillsBench (84 tasks, 11 domains) and SWE-Skills-Bench (490 repo tasks), augmented with public skills from smithery.ai and skillsmp.com (p. 3-4) |
| Scope (country, system, domain) | General agent tasks (software engineering, healthcare, finance, science, etc.) (p. 10). Not ops, not RCA, no observability data |
| Period | Not stated. Preprint dated 12 Aug 2026 (p. 1) |
| Sample size (N, unit) | 20,664 potential paired comparisons (p. 4); 665 labeled candidates; 307 confirmed skill-induced failures = 125 functional + 182 efficiency (p. 5) |
| Main method | Differential (paired) runs: same task, model, harness, container; only the skill changes. Reference run (no skill or a matched skill) is a "pseudo-oracle". Manual root-cause labeling by group consensus. Then an LLM tool (GPT-5.5, 3 runs, 2-of-3 vote) re-predicts labels |
| Evaluation (metric, baseline) | Pass/fail from deterministic verifiers; cost = token ratio and wall-time ratio; SkillTriage scored by exact-subcategory and category accuracy vs manual labels. No baseline for SkillTriage |
| Main finding (one line, with number) | Harm comes mostly from relevant skills, not wrong ones: Applicability Mismatch is 2/125 functional failures (1.6%) while Task-Implementation Fault is 86/125 (68.8%); cost blow-ups are mostly Excessive Procedure, 114/182 (62.6%) (p. 1, 6, 8) |

## Section-by-section notes

### Abstract

- Skills are "the de facto mechanism" for extending agents (p. 1). Prior benchmarks show mixed results.
- They attribute failures to a skill by comparing a skill run with a no-skill or semantically matched-skill run that solved the same task (or solved it cheaper) (p. 1).
- 307 skill-induced failures: 125 functional, 182 efficiency regressions (p. 1).
- Three headline findings (p. 1): (1) TIF 86/125 (68.8%); wrong artifact location 24, environment mismatch 13. (2) Context overhead comes almost all from mandatory skill-body text (43 of 46), but Excessive Procedure dominates overall (114/182, 62.6%). (3) Inside Excessive Procedure: excessive verification 67, heavy implementation pipelines 30.

### I. Introduction

- A skill "may be topically relevant but operationally wrong for the concrete task" (p. 1). Four ways: wrong path, over-prescribed workflow, incompatible dependency or runtime state, unnecessary verification (p. 1).
- Two outcome types: functional failure (task fails) and efficiency regression (passes but costs much more) (p. 1).
- Prior numbers they cite: SkillsBench saw pass-rate drops on 16 of 84 tasks; SWE-Skills-Bench saw token overhead up to 451% (p. 1). These are from the cited papers, not this one.
- Four gaps (p. 1): (1) a failed with-skill run alone cannot separate skill harm from base-agent limits, verifier scope, run variance, or environment; you need contrastive evidence. (2) Benchmarks measure utility, so few negative cases. (3) Pass rates and cost ratios do not explain how the trajectory changed. (4) Manual attribution does not scale to skill marketplaces.
- RQ1-RQ4 (p. 2): build the contrastive dataset; root causes of functional failures; root causes of efficiency regressions; automatic attribution (SkillTriage: 111/125 = 88.8% and 132/182 = 72.5% exact match).

### II. Background

- Skill = structured package of procedural knowledge added at inference time, usually a SKILL.md (p. 2). Cites the Anthropic Agent Skills blog post [8].
- Four parts of a skill (p. 2): metadata (name, description, when-to-use), main body (steps, rules, checklists), supplementary files (examples, templates, scripts), validation guidance (tests, completion criteria).
- Fig. 1 (p. 3) shows a toy SKILL.md with each part labelled. The point: each part can push the agent somewhere (description = applicability; module wording = where files go; install lines = environment; "run full test suite" = cost).
- RCA in this paper is done on the agent's execution trajectory (tool calls, edits, commands), not only on the final outcome (p. 3).

### III. Methodology

**A. Study design (p. 3).**
- Paired runs fix task, verifier, agent framework, model, repo/container, input data. Only the skill setup changes.
- Target run = the run being audited. Reference run = same task, no skill or a semantically matched skill.
- Two audit settings: with/no-skill and cross-skill.
- Reference run is a "pseudo-oracle, not ... a ground-truth solution" (p. 3): it only shows the task was solvable (or cheaper) under the same conditions.
- Functional failure = target FAIL, reference PASS. Efficiency regression = both PASS, target much more costly.
- Fig. 2 (p. 3, viewed as image): grid of No Skill / Skill #1..#N with PASS/FAIL and High/Low cost. Orange box = no-skill PASS vs Skill #1 FAIL (functional failure). Yellow box = Skill #2 PASS low cost vs Skill #N PASS high cost (efficiency regression).
- Fig. 3 (p. 4, viewed): four stages: benchmark selection (task, skill, deterministic verifier, executable environment) -> skill collection (similarity-based) -> evaluation (no skill / with skill, agent execution, verification) -> data labeling (functional failures, efficiency regressions, dataset refinement).

**B. Study subjects (p. 3).**
- SkillsBench: 84 tasks, 11 domains, no-skill / curated-skill / self-generated-skill settings.
- SWE-Skills-Bench: 490 repo-based SE task instances, no-skill / curated-skill.
- Both have deterministic programmatic verifiers.
- Original settings rarely give an alternative skill that succeeds on the same task, which is needed to localize a failure to skill content (p. 3-4).

**C. Data collection (p. 4).**
- Query smithery.ai and skillsmp.com with each curated skill's name and description. Embed metadata with all-MiniLM-L6-v2. Keep top-5 with cosine similarity >= 0.7.
- Matching is on metadata only (name + description), not on body content. So a "matched" skill can say very different things inside.
- Skills are offered, not forced: the agent may choose to load the skill or not (p. 4). This is like a real selector, but it also means the "skill" condition partly measures the agent's choice to load.
- Up to six skill variants per task (curated + up to 5 public). For k variants: k with/no-skill pairs and k(k-1) ordered cross-skill pairs (p. 4).
- Table I (p. 4): potential pairs grow from 826 to 20,664 (about 25x).
- Agent: OpenCode 1.15.1 with Claude Opus 4.6 (p. 4). One model, one harness.
- Recorded per run: loaded skill, trajectory, verifier outcome, tokens, execution time (p. 4).

**D. Data labeling (p. 4-5).**
- Efficiency regression rule (p. 4): min(r_tok, r_time) > 1.0 AND max(r_tok, r_time) > T, with T = 2.0. In words: both tokens and time must go up, and at least one must more than double. This removes token-vs-time tradeoffs.
- Each regression is tagged token-dominant, time-dominant, or joint (p. 5). These tags are never reported later.
- Refinement (p. 5): drop cases with insufficient evidence, likely verifier false positives ("verifier-narrow"), and duplicates of the same task/same skill effect. If a failure shows in both audit settings, keep the with/no-skill one.
- Each remaining case gets exactly one root-cause label, finalized by "group consensus" (p. 5). No inter-rater agreement number is given.
- Table II (p. 5): 665 candidates -> 307 analysis cases. Functional: with/no-skill 70 -> 38; cross-skill 245 -> 87. Efficiency: with/no-skill 159 -> 128; cross-skill 191 -> 54.
- Functional with/no-skill candidates: 50 from SWE-Skills-Bench, 20 from SkillsBench. Cross-skill candidates: 131 SWE-Skills-Bench, 114 SkillsBench (p. 5).

### IV. Root causes of functional failures (RQ2)

Taxonomy (Table III, p. 6, viewed as image): 4 categories, 7 leaf labels.

- **Applicability Mismatch (APM): 2 (1.6%)** (p. 5-6). Skill metadata gives a wrong "this applies" signal. Example: a skill for app-level RAG backends makes the agent treat a LangChain library-maintenance task as outside scope, so it does not create required example files (p. 5). Failure starts at the skill-loading decision.
- **Environment Mismatch (EM): 13 (10.4%)** (p. 5-6).
  - Broken Dependency or Runtime (BDR): 5 (4.0%). Skill explicitly needs a package/binary/runtime that fails here.
  - Environment-State Mismatch (ESM): 8 (6.4%). Skill indirectly makes the agent change package resolution, working dir, versions, or tool state, so the agent's self-check runs in a different state than the verifier. Example (p. 5): openpyxl task; target run pip-installs a modern openpyxl, cds to /tmp, strips the repo path from sys.path, so it validates against an external install; reference run patches the repo instead.
- **Task-Implementation Fault (TIF): 86 (68.8%)** (p. 6).
  - Obstructive Workflow Guidance (OWG): 4 (3.2%). Skill adds so much exploration/setup/audit that the artifact is not produced within budget.
  - Incorrect Required-Element Fill (IRF): 46 (36.8%). Required element implemented with wrong method/API/value/policy/format. Example: net exports as % of GDP computed without *100, "values are about 100x too small" (p. 6).
  - Required-Element Omission (RRO): 36 (28.8%). Required element missing. Example: skill example showed chunk size/overlap/top-k but not model parameters; target followed the partial example and omitted the model-parameter field (p. 6).
  - Mechanism (p. 6): agent "over-trusts a topically matched skill and treats its reusable defaults, examples, or templates as task-specific requirements".
- **Artifact Misplacement (AM): 24 (19.2%)** (p. 6-7). Plausible artifact written to the wrong place. Example: task says write under libs/langchain/langchain/; the agent decides the "real package" is langchain_classic and writes there; path tests fail (p. 7).
- Finding 1 (p. 6): only 2/125 are Applicability Mismatch; IRF + RRO = 82 cases. Implication: separate mandatory requirements from examples and defaults.
- Finding 2 (p. 7): execution-surface boundaries (EM 13 + AM 24 = 37, about 30%). Implication: treat task paths, package state, working dirs as guarded constraints.

### V. Root causes of efficiency regressions (RQ3)

Taxonomy (Table IV, p. 8): 3 categories, 6 leaf labels, at T = 2.0.

- **Context Bloat (CO): 46 (25.3%)** (p. 7-8). Same trajectory shape as reference, but each call is more expensive.
  - Skill-Body Context Bloat (SBCB): 43 (23.6%). Always-loaded body text.
  - Supplementary-Material Bloat (SMB): 3 (1.6%). Agent reads linked templates/docs.
  - Finding 3 (p. 7): context overhead is almost all mandatory body text. Implication: short bodies, lazy-load the rest.
- **Excessive Procedure (EP): 114 (62.6%)** (p. 7-8). Skill changes the trajectory by adding steps.
  - Excessive Exploration (EE): 17 (9.3%).
  - Heavy Implementation Pipeline (HIP): 30 (16.5%). Multi-stage conversion, subprocesses, runtime simulation.
  - Excessive Verification (EV): 67 (36.8%). Repeated tests, rebuilds, debugging, checklists after the artifact is done.
  - Finding 4 (p. 8): skills "turn validation checklists and construction recipes into mandatory work" (p. 1).
- Rule to split CO from EP (p. 8): CO if per-call cost rises but steps are similar; EP if steps are added. If both, label by the larger cost driver.
- **Dependency Resolution (DO): 22 (12.1%)** (p. 8). Task passes but only after installing/repairing a fragile dependency. If unresolved, it would be BDR on the functional side.

### VI. Automated attribution (SkillTriage, RQ4)

- Post-confirmation triage only: input is a pair already confirmed as skill-induced. It does not detect failures (p. 8).
- Three stages (Fig. 4, p. 9, viewed): input construction (task view + target run view + reference run view; deterministic "evidence gates" flag Missing Evidence), differential evidence, attribution.
- Functional differential signals DS1-DS5 (p. 9): DS1 target-only environment change explains the failure? DS2 was that change prescribed or induced by the skill? DS3 task-required paths vs target write paths. DS4 artifact produced / stalled / refused. DS5 construction-difference check, wrong fill vs omission.
- Efficiency evidence (p. 9): split steps into phases (pre-implementation exploration, implementation pipeline, post-implementation verification/debugging, dependency/setup) and action tags (exploration, pipeline, verification, dependency repair, reference loading). Compute token/time deltas per phase and tag.
- Output: category, subcategory, reason, cited skill section or trajectory step, repair suggestion (p. 9).
- Setup (p. 9): GPT-5.5, 3 runs per case on the same stored evidence (no task reruns), 2-of-3 majority vote. Metrics: exact subcategory accuracy, category accuracy, within-TIF and within-EP subcategory accuracy.
- Results: functional 111/125 (88.8%) exact, 117/125 (93.6%) category, TIF 76/86 (88.4%); per-root recall in TIF: OWG 3/4, IRF 41/46, RRO 32/36 (p. 9). Efficiency 132/182 (72.5%) exact, 145/182 (79.7%) category, EP 78/114 (68.4%) (p. 9-10).
- Errors are at taxonomy boundaries: IRF vs RRO, EM vs "Wrong Artifact Location (WAL)"; for cost, dependency repair inside a verify loop, or build steps that are both pipeline and verification (p. 10). Note: "WAL" is not a label in Table III; it seems to mean Artifact Misplacement. Naming is inconsistent.

### VII. Discussion

- Future directions (p. 10): skill-task compatibility checks (extract required fields, APIs, paths, formats, constraints from the task and warn on conflicts); cost-aware packaging and selection (estimate marginal context cost, predict extra steps before selecting a skill); budget-aware execution policies (scale verification and pipeline depth to uncertainty, change risk, remaining budget).
- Threats, internal (p. 10): manual judgment is subjective (is the verifier narrow? is a cost change just variance?). Mitigation: exclude ambiguous cases, group consensus, and SkillTriage as an "independent consistency check".
- Threats, external (p. 10): one task distribution, harness, model, skill ecosystem. Mitigation is only "we sought to avoid drawing conclusions that are specific to these two benchmarks".

### VIII. Related work

- Agent Skills [8], skill libraries (Voyager), executable code actions, GPT4Tools (p. 10).
- SkillsBench and SWE-Skills-Bench measure utility; this paper asks which skill content and trajectory change causes harm (p. 10).
- Long/irrelevant context and prompt-format sensitivity (lost in the middle, distraction, prompt formatting) motivate the risk (p. 10-11).
- MAST taxonomy from agent traces, Agentless, SWE-agent, SWE-bench family (p. 11). Their target differs: attribution to the loaded skill under controlled pairs.
- Taxonomy style borrowed from performance-bug, ML-bug, configuration-bug studies (Jin et al. 2012, Nistor et al. 2013, Xu et al. 2015 "too many knobs", etc.) (p. 11).

### IX. Conclusion

- Skill loading should be "treated as a costed and validated configuration decision" (p. 11), with compatibility checks, cost prediction, and paired correctness/cost evaluation.

### Appendices

- None. References on p. 12.

## Tables and figures explained

- **Fig. 1 (p. 3), viewed.** Toy SKILL.md. Shows four parts (metadata, body, validation guidance, supplementary). No data.
- **Fig. 2 (p. 3), viewed.** The paired design in one picture. It is the core idea we can borrow: same task, many skill setups, compare PASS/FAIL and cost.
- **Fig. 3 (p. 4), viewed.** Pipeline diagram. No data.
- **Table I (p. 4), viewed.** Potential pairs: SkillsBench with/no 168 -> 504, cross 168 -> 2,520; SWE-Skills-Bench with/no 490 -> 2,940, cross 0 -> 14,700; total 826 -> 20,664. These are *potential* pairs. The paper never says how many runs were actually executed, so we cannot compute a failure rate (e.g. 307 out of how many executed pairs).
- **Table II (p. 5).** Candidate-to-final funnel. 665 -> 307, so 54% of candidates were dropped. The drop is largest for cross-skill functional (245 -> 87, 64% dropped) and cross-skill efficiency (191 -> 54, 72% dropped). Meaning: automatic paired labels are noisy; more than half needed removal before analysis. This tells us a simple "A failed, B passed" rule is not enough evidence on its own.
- **Table III (p. 6), viewed.** Functional taxonomy (counts above). The meaning: in 98.4% of functional failures the skill was right to load, but the agent copied its defaults, examples, paths, or environment habits over the task's real requirements. "Wrong skill selected" is rare in their data. But note the skills were all metadata-matched (cos >= 0.7) and the agent could refuse to load, so truly wrong skills were filtered out by design.
- **Table IV (p. 8).** Efficiency taxonomy (counts above). Meaning: prompt length is only one quarter of cost blow-ups (CO 25.3%). The bigger part is extra steps the skill asks for, mostly verification (36.8% of all regressions). These are cases where cost at least doubled on one axis.
- **Table V (p. 10).** SkillTriage functional: with/no-skill 35/38 exact, 37/38 category, TIF 15/17; cross-skill 76/87, 80/87, 61/69; combined 111/125 (88.8%), 117/125 (93.6%), 76/86 (88.4%). Cross-skill is harder than with/no-skill (87.4% vs 92.1% exact), which makes sense: two skills both change the trajectory, so the diff is less clean.
- **Table VI (p. 10).** SkillTriage efficiency: with/no-skill 98/128 (76.6%), 102/128 (79.7%), EP 49/69 (71.0%); cross-skill 34/54 (63.0%), 43/54 (79.6%), EP 29/45 (64.4%); combined 132/182 (72.5%), 145/182 (79.7%), 78/114 (68.4%). Cost attribution is clearly weaker than functional attribution (72.5% vs 88.8%). About 1 in 5 cost cases gets even the high-level category wrong.
- **Fig. 4 (p. 9), viewed.** SkillTriage workflow: Input (task, target run skill/result/trajectory, reference run skill/result/trajectory) -> Differential Evidence (functional: skill scope, environment, implementation, artifact location; efficiency: phase split, cost calculation) -> Attribution (definitions + evidence + reasoning) -> root cause and reason. Side outputs: "Missing Evidence" and "Narrow Test" flags.

## Key findings to cite (with page numbers)

- 307 confirmed skill-induced failures: 125 functional, 182 efficiency regressions (p. 1, 5).
- Applicability Mismatch is only 2 of 125 functional failures (1.6%) (p. 6).
- Task-Implementation Fault is 86 of 125 (68.8%); IRF 46 (36.8%) + RRO 36 (28.8%) (p. 6).
- Artifact Misplacement 24 (19.2%); Environment Mismatch 13 (10.4%) (p. 6-7).
- Excessive Procedure is 114 of 182 efficiency regressions (62.6%); Excessive Verification alone 67 (36.8%) (p. 8).
- Context Bloat 46 (25.3%), of which 43 are always-loaded skill body text (p. 7-8).
- Efficiency regression rule: both token and time ratios > 1.0 and one > 2.0 (p. 4).
- Expanding the skill set raised potential pairs from 826 to 20,664 (about 25x) (p. 4).
- 665 candidates reduced to 307 after refinement (p. 5).
- SkillTriage (GPT-5.5, 2-of-3 vote): 88.8% exact functional, 72.5% exact efficiency (p. 9-10).
- Cited prior result: SkillsBench pass-rate drops on 16 of 84 tasks; SWE-Skills-Bench token overhead up to 451% (p. 1).

## Quotable sentences

> "A skill may be topically relevant but operationally wrong for the concrete task" (p. 1)

> "A failed with-skill run alone cannot distinguish skill-induced harm from base-agent limitations, verifier scope, ordinary agent variance, or environmental artifacts." (p. 1)

> "The reference run acts as a pseudo-oracle, not as a ground-truth solution" (p. 3)

> "In many cases, the agent over-trusts a topically matched skill and treats its reusable defaults, examples, or templates as task-specific requirements." (p. 6)

> "skills often turn validation checklists and construction recipes into mandatory work." (p. 1)

> "skill loading should be treated as a costed and validated configuration decision" (p. 11)

## Methodology weaknesses and things glossed over

- **One run per configuration, it seems.** The paper never says how many repeats per task/skill setup. A FAIL/PASS pair from single runs can be pure agent variance. They admit variance is a threat (p. 10) but handle it only by manual exclusion, not by repeats or statistics.
- **No denominator.** Table I gives potential pairs; the number actually executed is not given. So we cannot know how often skills cause harm vs help. All percentages are shares of failures, not failure rates.
- **No inter-rater agreement.** Labels come from "group consensus" (p. 5). No kappa, no count of disagreements. The taxonomy was built and applied by the same people on the same 307 cases.
- **SkillTriage is not independent and has no baseline.** It is checked against labels from the same data the taxonomy was derived from; no held-out set. No ablation (e.g. LLM without DS1-DS5 signals, or a single-run vote). Calling it an "independent consistency check" (p. 10) is too strong.
- **Heavy, vague filtering.** 54% of candidates dropped (p. 5). Criteria ("insufficient evidence", "verifier-narrow") are not defined in a reproducible way. This could bias the taxonomy toward easy-to-explain cases.
- **"Wrong skill" is filtered out by design.** Only metadata-similar skills (cos >= 0.7) were offered, and the agent could decline to load. So the low Applicability Mismatch rate (1.6%) is partly a result of the setup, not a general law.
- **Did the agent actually load the skill?** They record "loaded skill" (p. 4) but do not report how often an offered skill was not loaded, or how such runs were treated.
- **One model, one harness.** Claude Opus 4.6 + OpenCode 1.15.1 only (p. 4). Findings may not hold for weaker or open models.
- **Cross-skill logic is asymmetric.** If skill A fails and skill B passes, A is labeled harmful. But B may simply be unusually helpful. With/no-skill pairs are the cleaner evidence.
- **Token/time-dominant tags are defined (p. 5) but never reported.**
- **Naming inconsistency.** "Wrong Artifact Location (WAL)" (p. 9-10) vs "Artifact Misplacement" (p. 6); category acronyms CO and DO do not match their names. Minor, but signals a rushed preprint.
- **No cost of the attribution itself** (GPT-5.5 x 3 per case) is reported.

## Open questions the paper leaves

- How often does a skill hurt vs help, per task? Needs the executed denominator. Our correct / wrong / no-blueprint matrix over 1079 labelled runs can report actual rates, not just shares of failures.
- Is the harm stable across repeats? Our repeated runs per problem could show whether "blueprint-induced failure" is consistent or noise.
- What happens when a clearly wrong skill is forced in? They avoided this. Our wrong-blueprint test does exactly this, so we can measure the case they excluded.
- Does the taxonomy transfer to diagnosis tasks (no artifact to write, no verifier test, answer is a root-cause label)? Our RCA setting could test this.
- Does a stronger "this skill does not apply" check (a selector with an abstain option) cut harm? Our selector evaluation is the natural place.
- Would budget-aware verification reduce Excessive Verification without hurting pass rate? Not tested.

## How we can use it

- **Related-work sentence (draft):** "Reusable skills do not only fail to help; they can harm. Dong et al. (2026) found 125 functional failures and 182 cost regressions caused by skills in coding and general tasks, and most came from skills that were on topic but whose defaults, examples or checklists overrode the task's real requirements. We test the same risk for diagnosis: our agent runs with the correct, a wrong, and no blueprint on the same labelled traces."
- **Method to borrow:**
  - The paired design: fix task, trace, model, harness; vary only the blueprint (correct / wrong / none / selector-chosen). Treat the no-blueprint or correct-blueprint run as the reference.
  - Their failure categories as a coding scheme for our wrong-blueprint and selector failures. A possible mapping for RCA:
    - Applicability Mismatch -> selector picks a blueprint whose scope does not match (our selector risk).
    - Incorrect Required-Element Fill -> agent outputs the blueprint's root cause or decision rule instead of the true one (wrong verdict driven by the blueprint).
    - Required-Element Omission -> agent skips evidence the problem needs because the blueprint does not mention it.
    - Environment / Artifact categories -> mostly not applicable (we produce a diagnosis, not files), but "tool run on wrong trace slice or wrong process" is an analog.
    - Excessive Exploration / Verification / Heavy Pipeline -> blueprint procedures that make the agent run every tool even when the verdict is clear.
    - Skill-Body Context Bloat -> long always-loaded blueprint text; check token cost per blueprint length.
  - The efficiency rule min(r_tok, r_time) > 1 and max > 2 to flag cost regressions per run pair. Simple and defensible.
  - Phase split + action tags (explore / tool run / verify) on our agent trajectories, to explain where cost goes.
- **Compare with our results:** If our wrong-blueprint arm mainly produces confident wrong verdicts (IRF-like) rather than ignored blueprints, that matches their "over-trust" finding. If our agent rejects wrong blueprints (as their agent could decline to load), that is a point of contrast worth reporting. Report cost ratios for correct vs no blueprint with their T = 2 rule.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me (to verify). It supports (a) why we need a wrong-blueprint arm and a no-blueprint arm, (b) why we must report cost (tokens and time) and not only accuracy, (c) why selector errors matter. Reviewer threat it creates for us: "your blueprints may help on the right problem but hurt badly on the wrong one; show the harm rate and the cost." Also: "do you repeat runs, and is your wrong-blueprint harm beyond run-to-run variance?" We should answer with repeats, which they lack.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- No kernel traces, no observability data, no RCA of systems. The tasks are coding and general knowledge tasks.
- Real links are on the agentic side: (1) skills = our blueprints as encoded expert procedure; (2) paired with/without-skill evaluation = our correct / wrong / no-blueprint arms; (3) Applicability Mismatch = our selector failure mode; (4) Excessive Verification and Context Bloat = cost risks of long blueprints with mandatory tool checklists; (5) they do "root-cause analysis" of agent failures over execution trajectories, which is itself a trace-analysis problem (agent trajectory as a trace). Their SkillTriage phase split is close to how we could profile our own agent runs.

## To verify

- Venue: preprint only (arXiv:2608.11888v1). Check whether a peer-reviewed version exists later.
- Number of repeats per configuration and number of executed pairs: not stated in the PDF.
- PLAN.md reviewer ids to attach under "How we can use it": not provided to me.
- "Wrong Artifact Location (WAL)" (p. 9-10) is assumed to equal "Artifact Misplacement" (p. 6-7); the paper does not say so.

## Terms

- Agent skill: a reusable instruction package (usually a SKILL.md file plus optional files) that is loaded into an agent's context to guide how it does a task.
- SKILL.md: the main file of an agent skill, with a name, a description of when to use it, and the procedure text.
- Skill-induced failure: a failure or large cost increase that happens because of a loaded skill, shown by comparing with a run that differs only in the skill.
- Differential testing: checking a system by running the same input through two versions and treating differences as signs of a bug.
- Pseudo-oracle: a reference result used to judge another result when no true answer is available; here, a run that solved the same task.
- Target run / reference run: the run being audited and the comparison run that differs only in skill setup.
- With/no-skill comparison: a pair where the target run has the skill and the reference run has no skill.
- Cross-skill comparison: a pair where the target and reference runs use two different but similar skills.
- Functional failure: the skill run fails the task check while the reference run passes.
- Efficiency regression: both runs pass but the skill run uses much more tokens or time (here both higher and one more than double).
- Deterministic verifier: an automatic test that always gives the same pass/fail for the same output.
- Execution trajectory: the ordered log of an agent's model calls, tool calls, edits and commands during one task.
- Applicability Mismatch: a failure where the skill's description made the agent apply it to a task it does not fit.
- Task-Implementation Fault: a failure where an on-topic skill made the agent build a required part wrongly or leave it out.
- Context Bloat: extra cost because skill text stays in the prompt and makes every model call bigger.
- Excessive Procedure: extra cost because the skill makes the agent take more steps (exploring, building, or re-testing).
- SkillTriage: the authors' LLM tool that reads a confirmed failure pair and predicts its root-cause label with evidence.
- Majority vote (2-of-3): run a model three times and keep the answer that at least two runs agree on.
- all-MiniLM-L6-v2: a small sentence-embedding model used to measure how similar two texts are.
- Cosine similarity: a score from -1 to 1 for how close two embedding vectors point; here 0.7 or more counts as a match.
