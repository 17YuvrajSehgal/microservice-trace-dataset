# SoK: Agentic Skills — Beyond Tool Use in LLM Agents

## Citation

- **APA:** Jiang, Y., Li, D., Deng, H., Ma, B., Wang, X., Wang, Q., & Yu, G. (2026). SoK: Agentic skills — Beyond tool use in LLM agents. *arXiv preprint* arXiv:2602.20867v1 [cs.CR].
- **In-text:** (Jiang et al., 2026)
- **PDF:** `research-docs/papers/round1/Anon_2026_SoKAgenticSkills.pdf`
- **Version:** Preprint (arXiv v1, dated 24 Feb 2026, printed on p. 1). Not peer reviewed as far as the PDF shows. Page numbers may differ in any later published version.
- **Cite key:** jiang2026sokskills

```bibtex
@article{jiang2026sokskills,
  author  = {Jiang, Yanna and Li, Delong and Deng, Haiyu and Ma, Baihe and Wang, Xu and Wang, Qin and Yu, Guangsheng},
  title   = {SoK: Agentic Skills -- Beyond Tool Use in LLM Agents},
  journal = {arXiv preprint arXiv:2602.20867},
  year    = {2026},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

Affiliations (p. 1): University of Technology Sydney; Qin Wang also CSIRO Data61. The file name says "Anon" but the PDF names the authors, so first author is Yanna Jiang, year 2026 (confirmed).

## Why it matters for our paper (2–4 lines)

This is the first survey that treats "skills" (reusable procedures given to an LLM agent) as its own topic. It gives us a vocabulary and a taxonomy to place our blueprints in: a skill is S = (C, π, T, R), and our blueprint maps onto all four parts. It also reports (via SkillsBench) that curated skills help and self-generated skills do not, and it lists open problems (verification at admission, conflict between skills, cost of the skill layer) that our evaluation measures directly. Use it in related work and in the discussion. It has no RCA, no observability data and no kernel traces.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Review / Systematization of Knowledge (SoK) |
| Data source | Literature: ~180 candidate papers, 65 retained, 24 systems analysed in depth (p. 4); plus blog/industry reports for the ClawHavoc case (p. 13) |
| Scope (country, system, domain) | LLM agents in general: web, OS/desktop, software engineering, games, robotics (p. 9) |
| Period | Search window Jan 2020 to Feb 2025, plus SkillsBench (Feb 2026) as an exception (p. 3). In practice many 2026 sources are cited (see weaknesses). |
| Sample size (N, unit) | 65 papers; 24 systems "in depth" (p. 4); Table 5 actually lists 19 systems (p. 10) |
| Main method | Bottom-up feature matrix, three revision cycles, two taxonomies (7 design patterns; representation x scope) (p. 4) |
| Evaluation (metric, baseline) | None of its own. Reports SkillsBench numbers: pass rate with no skills vs curated vs self-generated skills (p. 15-16) |
| Main finding (one line, with number) | Curated skills raise average pass rate by +16.2 pp (24.3% to 40.6%), self-generated skills change it by −1.3 pp (p. 15-16, from SkillsBench, not their own experiment) |

## Section-by-section notes

### Abstract
- Skills = callable modules that package procedural knowledge with applicability conditions, execution policies, termination criteria, and reusable interfaces (p. 1).
- Two taxonomies: seven system-level design patterns, and a representation x scope taxonomy (p. 1).
- Security analysis anchored by the ClawHavoc campaign: "nearly 1,200 malicious skills" in an agent marketplace (p. 1). Note: the body says 1,184 (p. 13).
- Evaluation section anchored by benchmark evidence that curated skills help and self-generated skills may hurt (p. 1).

### 1. Introduction
- Problem: agents re-derive procedures every task; "The procedural knowledge gained from experience disappears at the end of every context window" (p. 1).
- Skills differ from tools (atomic), plans (one-time), episodic memory (stored observations): skills are "simultaneously executable, reusable, and governable" (p. 1).
- Roots: ACT-R and Soar procedural memory, RL options (p. 1).
- Claims no previous survey takes a skill-centric lifecycle view (p. 1).
- Six contributions: definition, lifecycle, 7 patterns, representation x scope taxonomy, security/governance, evaluation framework (p. 1).

### 2. What Is an Agentic Skill?
- **2.1 Formal definition** (p. 2). S = (C, π, T, R):
  - C: applicability condition, O x G -> {0,1}. In practice often a soft score in [0,1] with a threshold.
  - π: executable policy, may call primitive actions or other skills (hierarchy). Can be NL, code, learned controller, or hybrid.
  - T: termination condition (done, success or failure).
  - R = (name, params, returns): callable interface.
  - In orchestrator-managed systems, C and T may live outside the skill (p. 2). This matters for us: our selector is an external C.
  - Argument for minimality: drop C and the skill cannot self-select; drop T and it cannot compose; drop R and it cannot be called; drop π and it is metadata only (p. 2).
  - Maps to RL options (I, π, β): C ~ initiation set, T ~ β. R is new: options are chosen implicitly by a meta-policy (p. 2).
- **Figure 1** (p. 2, seen as image): box diagram. Observations -> Applicability C -> Policy π -> Termination T -> Actions, with "continue" loops back from T to π, and "done" out. Interface R wraps the whole box. Purely conceptual.
- **2.2 Skills vs related abstractions** (p. 2-3): tool (atomic, no decisions), plan (session-scoped), memory (knowing-that vs knowing-how), prompt template (no C, no T, no R). Analogy: tool vs skill is like system call vs library routine (p. 2).
- Also links to HTN methods, BDI plan recipes, STRIPS/PDDL preconditions and effects (p. 3).
- **2.3 Skills as procedural memory** (p. 3): skills save context tokens and add reliability, "for the same reason that a tested library function is more reliable than inline code" (p. 3). First mention of SkillsBench +16.2 pp / −1.3 pp (p. 3).

### 3. Methodology
- Six databases (Google Scholar, Semantic Scholar, DBLP, ACM DL, IEEE Xplore, arXiv), keyword queries, forward/backward snowballing from Voyager, ReAct, Reflexion, SWE-agent (p. 3).
- Window Jan 2020 to Feb 2025; SkillsBench (Feb 2026) included as an exception (p. 3).
- Inclusion: introduces/evaluates reusable procedural capabilities, or addresses a lifecycle stage, or is a benchmark where skills can be measured (p. 3).
- Exclusion: single-turn tool calling, pure prompt engineering without persistence, multi-agent work without skills, plain instruction fine-tuning (p. 3).
- Corpus: ~180 candidates -> 65 retained -> 24 in-depth systems (p. 4).
- Taxonomy built bottom-up from a feature matrix, three revision cycles "until every deeply-analyzed system could be classified without forcing" (p. 4). Orthogonality checked only by "examples exist across most cells" (p. 4).
- Patterns are deliberately non-exclusive (p. 4).
- No inter-rater agreement, no second coder reported.

### 4. Skill Lifecycle Model
- Seven stages: Discovery, Practice/Refinement, Distillation, Storage, Retrieval/Composition, Execution, Evaluation/Update (p. 4).
- **Figure 2** (p. 4, seen as image): two rows. Top "Skill Formation": Discovery -> Practice/Refinement -> Distillation (trajectory to S=(C,π,T,R)) -> Storage. Bottom "Skill Deployment": Retrieval/Composition -> Execution (sandboxed runtime) -> Evaluation/Update (labelled "Governance", "Verify or retire"). Dashed feedback: "New skill needed" (execution to discovery), "Underperforms" (to practice), "Re-index" (retrieval to storage). Conceptual only.
- **Table 2** (p. 5): 19 systems x lifecycle stages (✓/∼/✗) plus environment, signal, representation. All systems are games, web, mobile, SWE, robotics, social, or "multi". No operations, monitoring, or RCA system appears.
- 4.1 Discovery: Voyager (curriculum), DEPS (plan decomposition), AppAgent (demonstrations), SayCan (affordances), DECKARD (p. 4-5). Open: unsupervised discovery; current systems need curricula or demonstrations (p. 5).
- 4.2 Practice and distillation: Reflexion, AgentTuning, FireAct, Inner Monologue, Eureka. Practice improves reliability; distillation changes representation (p. 5).
- 4.3 Storage and retrieval: Voyager embedding index; CRADLE; MemGPT; Generative Agents. Challenge = precision vs recall of retrieval (p. 5-6).
- 4.4 Execution and evaluation: CodeAct; deterministic harnesses preferred; SkillsBench has 86 tasks, each with a deterministic verifier, 7,308 trajectories (p. 6).

### 5. Design Patterns and Taxonomy
- Seven system-level patterns (p. 6-8), Table 3 (p. 7):
  1. Metadata-driven progressive disclosure (name + description loaded, full skill loaded on demand). Example: Claude Code skills, Semantic Kernel. Risk: metadata poisoning; wrong description -> wrong skill (p. 6).
  2. Code-as-skill (Voyager, CodeAct, SWE-agent). Deterministic, testable; brittle to API change (p. 6-7).
  3. Workflow enforcement (TDD agents, LATS, "systematic debuggers"). Hard-gated steps, e.g. "diagnosis-before-fix ... reproduce the bug, identify root causes, and verify the fix" (p. 7). Authors say P3 is a controller-level pattern, not a skill artifact (p. 7).
  4. Self-evolving libraries (Voyager, DEPS, CRADLE). Quality control is the issue; "skill debt" (p. 7).
  5. Hybrid NL+code macros (Claude skills, ReAct). Human-readable and executable; risk of conflict between NL and code (p. 7-8).
  6. Meta-skills (skills that make skills): Self-Instruct, CREATOR, Eureka as precursors; risk of recursive error amplification (p. 8).
  7. Plugin/marketplace (GPT Store, MCP, ClawHub, npm/pip); OpenClaw's ClawHub grew to >10,700 skills within weeks (p. 8).
- **Figure 3** (p. 6, seen as image): P1 to P6 left to right on a "Human-Controlled -> Autonomous" arrow; P7 as a bar under all of them. Dashed links "load + execute" (P1 to P5), "code + evolve" (P2 to P4), "discover + distribute" (P1 to P7). Placement on the autonomy axis is the authors' judgment, not measured.
- **Table 4** (p. 8): H/M/L ratings for context cost, determinism, composability, governance. E.g. code-as-skill L/H/H/H; meta-skill H/L/L/L. These are qualitative ratings with no stated procedure.
- Pattern co-occurrence (p. 8): median 2 patterns per system (range 1-4); P1+P7 most common (4 systems); Claude Code and OpenClaw use 4 each; 5 systems single-pattern, 12 use two. I checked this against Table 5: 5 + 12 + 2 = 19 rows, which matches Table 5 but not the "24 systems" in §3.2.
- Overhead: "quantifying the latency-accuracy tradeoff of skill-based versus skill-free agents ... remains an open empirical question" (p. 8).
- **5.10 Representation x scope** (p. 9):
  - Representation: NL (SOPs, playbooks; "cannot be verified through traditional testing"), code, tool macros, policy (fine-tuned weights), hybrid (p. 9). Note §3.2 and §5.10.1 say "five representation categories" (p. 4, 9), and the list has five.
  - Scope: single-tool, multi-tool orchestration, web, OS/desktop, SWE, robotics (p. 9). No category for operations, monitoring, or diagnosis.
  - SkillsBench domain gains: healthcare +51.9 pp, manufacturing +41.9 pp, SWE +4.5 pp, math +6.0 pp (p. 9). Authors read this as: skills help most where pretraining is thin on procedure.
- **Table 5** (p. 10): master table. Claude Code = patterns 1, 3, 5, 7; hybrid; SWE/Multi; human-authored; "User verify"; "Trust tiers". Footnote marker "1" next to Claude Code; I could not find its footnote text in the PDF. Most systems have "None" governance.
- Sparse space claim: most systems are code-as-skill with SWE or web scope and self-evolving pattern; "natural-language skills with workflow enforcement" is called unexplored (p. 9).

### 6. Acquisition, Composition, Orchestration
- Five acquisition modes from most to least human: human-authored, demonstration distillation, self-practice, curriculum/feedback, meta-skills/self-evolving (p. 9-11).
- Human-authored: "Human authorship scales poorly but produces high-reliability skills" and is easier to validate and assign accountability (p. 9-10).
- Self-practice risk: agents may succeed "through exploitation of environment quirks rather than genuine task completion" (p. 10).
- Feedback signals: human (good, expensive), LLM judge (scalable, misses subtle errors), reward model (reward hacking) (p. 10).
- Self-evolving quality ceiling: library cannot exceed the meta-skill (p. 11).
- **Figure 4** (p. 11, seen as image): Task -> Skill Retrieval (Embedding Match or LLM Routing) -> High-Level Skill "Deploy Web App" -> sub-skills Setup DB / Config Server / Run Tests; dashed "Failure (T=0)" arrows go back to retrieval; a "Recovery" loop. Conceptual.
- Routing (p. 11): embedding-based retrieval (Voyager, AppAgent) vs LLM-mediated routing over metadata; hybrid two-stage (embedding narrows, LLM picks).
- Conflict resolution: when C1 = C2 = 1, systems use similarity or ad hoc LLM judgment; a principled policy "remains an open research problem" (p. 11).
- Failure recovery as a skill; recovery skill must be at least as trusted as the failed skill (p. 11).
- Multi-agent skill sharing (MetaGPT, AutoGen, ProAgent) brings cross-agent security risk (p. 11).

### 7. Security, Trust, and Governance of Skills
- Six threats (p. 12): poisoned retrieval, malicious payloads, cross-tenant leakage, skill drift exploitation, confused deputy via environmental injection, applicability-condition (C) poisoning.
- Four trust tiers (p. 12): T1 metadata only, T2 instructions loaded (only isolating if the runtime is read-only during loading), T3 supervised execution, T4 autonomous. Promotion should be earned, one violation should demote. Tier changes must be enforced by the runtime, not by skill metadata (p. 12).
- **Figure 5** (p. 13, seen as image): nested boxes T1 ⊃ T2 ⊃ T3 ⊃ T4. Red attacks: poisoned retrieval (into T1), malicious payload (code/harmful, into T2/T3), supply-chain attack (into T4), drift exploitation (from below into T4). Green defenses: metadata validation, sandbox + approval, provenance + monitoring. Conceptual.
- 7.3 Sandboxing: per-skill, per-session, or per-tier granularity open; for NL skills the "sandbox" is the instruction-following boundary, which prompt injection shows is permeable (p. 12).
- 7.4 Supply chain: provenance signing, dependency auditing, continuous monitoring, version pinning (p. 13).
- **Table 6** (p. 14): risk per pattern with severity. Marketplace = Critical; code, self-evolving, meta-skills = High; metadata, workflow, hybrid = Medium; confused deputy (cross-cutting) High; C-poisoning Medium. Severity ratings have no stated method.
- 7.6 ClawHavoc case study (p. 13-15):
  - 1,184 malicious skills; Snyk: 36.8% of all published skills had at least one security flaw; 12 publisher accounts, one with 677 packages (57% of malicious listings); top skill had 9 vulnerabilities (2 critical) and 4,000 faked downloads (p. 13).
  - VirusTotal analysed >3,016 skills; Snyk: 283 of 3,984 skills (7.1%) exposed credentials in plaintext; >135,000 exposed instances in 82 countries (p. 13).
  - Payload AMOS stole API keys, 60+ wallet types, browser passwords, SSH keys; 91% of malicious skills had prompt-injection payloads (p. 13).
  - Mapping to threats and patterns; P3 (workflow enforcement) said to be less exposed (p. 14).
  - Tuple-level argument: VirusTotal checks binaries; it misses attacks in R (names), C (overbroad scope), π_NL (text instructions), T (exit cleanly to hide) (p. 14).
  - Skill-native auditors (Agent Skills Guard, SkillGuard): rule/AST layer, LLM semantic layer, reputation score 0-100 (above 80 safe, below 30 malicious); evaluated on 39 test cases, including 4 adversarial ones VirusTotal said were benign, with no false positives on legitimate skills (p. 15). This is a tiny, author-reported test set from a GitHub README.

### 8. Evaluating Agentic Skills
- Five dimensions: correctness, robustness, efficiency (tokens, wall-clock, tool calls, API cost), generalization (needs out-of-distribution tests), safety (p. 15).
- 8.2: advocate deterministic, outcome-based harnesses: check whether the outcome was reached, not judge reasoning quality (p. 15).
- **Table 7** (p. 16, seen as image): 8 benchmarks x 5 dimensions. Every benchmark has correctness ✓. SkillsBench: correctness ✓, robustness ∼, efficiency ✓, generalization ✓. The Safety column is empty for all 8 benchmarks. Meaning: no listed benchmark measures safety of skills, even though §7 is the paper's biggest section. Also no benchmark is about operations or diagnosis.
- 8.4 SkillsBench anchor case (p. 15-16). Authors say it is "a single, non-peer-reviewed benchmark" (p. 15).
  - 86 tasks, 11 domains, 7 agent-model configurations, 7,308 trajectories; three conditions: no skills, curated, self-generated (p. 15).
  - Curated: +16.2 pp average, 24.3% -> 40.6% (p. 15). In relative terms that is about 1.67x the baseline pass rate, but still below half of tasks pass.
  - Domain: healthcare +51.9, manufacturing +41.9, cybersecurity +23.2, SWE +4.5, math +6.0 pp (p. 15-16). Authors admit task construction, verifier strictness and skill authoring quality may confound this (p. 16).
  - Self-generated: −1.3 pp; Claude Opus 4.6 +1.4 pp; Codex + GPT-5.2 −5.6 pp (p. 16). On p. 7 they say "only one of five tested configurations" improved, so self-generation was tested on 5 of the 7 configurations.
  - Quantity: 2-3 skill modules +18.6 pp; 4+ skills +5.9 pp. "Detailed" skills +18.8 pp; "comprehensive" skills −2.9 pp (p. 16). Meaning: shorter, focused skills beat long reference dumps.
  - Compute equalizer: Haiku 4.5 with skills 27.7% > Opus 4.5 without 22.0% (p. 16). A 5.7 pp gap; small absolute numbers.
  - Negative-delta: 16 of 84 tasks got worse with skills, worst −39.3 pp, where the base model already did well and skills gave "conflicting guidance" (p. 16). Note 84 here vs 86 tasks elsewhere, not explained.
  - They call these "interpretive hypotheses ... not causal conclusions" (p. 16).

### 9. Discussion and Limitations
- Representation-governance coupling: NL is easiest to write and hardest to govern; code is the reverse; hybrid is a compromise with boundary ambiguity (p. 16).
- Sparse design space; "NL skills with formal workflow enforcement" listed as unexplored (p. 16).
- Marketplace growth outpaces governance; ClawHub "36.8% malicious-skill rate" (p. 16). This conflicts with p. 13, where 36.8% is skills with "at least one security flaw", not malicious skills.
- Curation vs scalability tradeoff: curated +16.2 pp vs self-generated −1.3 pp; verification-gated self-generation works only in constrained settings with deterministic feedback (Voyager, Eureka) (p. 17).
- Limitations they admit (p. 17): corpus recency (mostly 2023-2024), coverage (24 systems of 65 papers; industry and non-English may be missed), no external validation of the taxonomy, production frameworks (LangChain/LangGraph, DSPy) and safety benchmarks (AgentHarm, InjectAgent) under-represented, reliance on benchmark results.

### 10. Open Problems and Research Roadmap
- 10.1 Verified autonomous skill generation: the obstacle is "verification at the point of admission into the skill library"; treat skills like CI artifacts, "evaluated against held-out task distributions before becoming reusable components" (p. 17).
- 10.2 Unsupervised skill discovery from interaction traces (p. 17).
- 10.3 Formal verification across representations; layered checks; move from static checks to runtime verification (p. 17-18).
- 10.4 Robustness under environmental drift: drift detection is "largely absent"; monitor execution statistics and retire skills (p. 18).
- 10.5 Governance economics and liability: who is responsible when a third-party skill causes harm; certification (p. 18).

### 11. Conclusion
- One paragraph: skills are reusable procedural modules; skill quality strongly affects performance; open problems are discovery, verification, governance (p. 18).

### References (p. 18-20)
- 76 references. Several key sources are blogs or GitHub READMEs: OpenClaw repo [59], ClawHavoc Koi blog [60] (its title says 341 malicious skills, with a Feb 16 update reporting 824), VirusTotal blog [70], Agent Skills Guard [71], SkillGuard [72] (p. 20). SkillsBench is an arXiv preprint [32] (p. 19).

## Tables and figures explained

- **Table 1 (p. 3):** compares tool, plan, episodic memory, prompt template, skill on five properties. Skill's verification surface = "Outcome correctness, safety"; governance = "Trust tier, sandboxing, provenance". Purely definitional.
- **Table 2 (p. 5):** lifecycle coverage of 19 systems. Only CRADLE has ✓ in all seven stages. Most systems are weak on Evaluation. No ops/RCA system.
- **Table 3 (p. 7):** seven patterns with strength, weakness, risk. Qualitative.
- **Table 4 (p. 8):** H/M/L tradeoffs. No measurement behind it. Treat as the authors' opinion.
- **Table 5 (p. 10):** systems x pattern x representation x scope x acquisition x execution x evaluation x governance. Shows that governance is "None" for 9 of 19 rows. It is the table to point at when we say "our setting is not covered": no scope row for diagnosis or observability.
- **Table 6 (p. 14):** risk matrix with severity. Qualitative.
- **Table 7 (p. 16, viewed as image):** benchmark coverage. Safety column empty for every benchmark. Efficiency is ✓ only for SkillsBench.
- **SkillsBench numbers (p. 15-16, text, no table):** all in percentage points (pp) of pass rate, averaged over configurations. +16.2 pp is the headline. The interesting ones for us are the negative ones: self-generated −1.3 pp, comprehensive skills −2.9 pp, 16 of 84 tasks worse, worst −39.3 pp. These show skills can hurt when applied where they do not fit.
- **Figures 1-5 (p. 2, 4, 6, 11, 13, all viewed as images):** all conceptual diagrams. None carries a measured result.

## Key findings to cite (with page numbers)

- Skill defined as S = (C, π, T, R): applicability, policy, termination, interface (p. 2).
- Curated skills raise SkillsBench pass rate by +16.2 pp, from 24.3% to 40.6% (p. 15), reported from SkillsBench [32].
- Self-generated skills: −1.3 pp vs no skills (p. 16).
- Focused skills (2-3 modules) +18.6 pp; 4+ skills +5.9 pp; "comprehensive" skills −2.9 pp (p. 16).
- 16 of 84 tasks degrade with skills; worst −39.3 pp (p. 16).
- Haiku 4.5 with skills 27.7% vs Opus 4.5 without skills 22.0% (p. 16).
- Domain gains range from +4.5 pp (SWE) to +51.9 pp (healthcare) (p. 15-16).
- Conflict resolution between simultaneously applicable skills is an open problem (p. 11).
- Latency/accuracy cost of a skill layer vs no skills is an open empirical question (p. 8).
- Verification at the point of admission, against held-out tasks, is the key open problem (p. 17).
- No surveyed benchmark assesses skill safety (Table 7, p. 16).
- ClawHavoc: 1,184 malicious skills; 36.8% of skills had at least one security flaw (p. 13).

## Quotable sentences

> "The procedural knowledge gained from experience disappears at the end of every context window." (p. 1)

> "Removing C yields a policy that cannot self-select; removing T produces a policy that cannot compose" (p. 2)

> "Human authorship scales poorly but produces high-reliability skills." (p. 9-10)

> "Natural-language skills are easy to author and audit but are subject to interpretation ambiguity and cannot be verified through traditional testing." (p. 9)

> "a skill should activate only when its procedural knowledge is beneficial." (p. 16)

> "This shows that the key obstacle is no longer skill generation itself, but verification at the point of admission into the skill library." (p. 17)

> "quantifying the latency-accuracy tradeoff of skill-based versus skill-free agents across deployment scenarios remains an open empirical question." (p. 8)

## Methodology weaknesses and things glossed over

- **Main evidence is borrowed and single-source.** All quantitative claims about skill value come from SkillsBench, a non-peer-reviewed preprint from the same month (p. 15). The authors say so, but they still build their headline conclusions on it (p. 1, 3, 17).
- **Search window does not match the content.** The window is Jan 2020 to Feb 2025 with one exception (p. 3), yet the paper relies on OpenClaw, ClawHavoc, Claude Opus 4.6, GPT-5.2 and other 2026 sources (p. 8, 13, 16, 20). Either the window is wrong or the "one exception" rule is not followed.
- **Counts do not agree.** "24 systems analyzed in depth" (p. 4, 17) vs 19 rows in Table 2 and Table 5 (p. 5, 10). "86 tasks" (p. 6, 15) vs "16 of 84 tasks" (p. 16). "Nearly 1,200" (p. 1) vs 1,184 (p. 13) vs the cited blog title of 341 and update of 824 (p. 20).
- **36.8% is used two ways.** On p. 13 it is skills with "at least one security flaw"; on p. 14 and p. 16 it becomes a "malicious-skill rate". That inflates the severity claim.
- **Taxonomy is not validated.** No inter-rater agreement, no second coder, no expert survey (they admit the last, p. 17). Tables 4 and 6 ratings (H/M/L, severity) have no stated procedure.
- **Security evidence is grey literature.** ClawHavoc facts come from blogs, a vendor audit (Snyk), and READMEs (p. 13, 20). The auditor result (39 test cases, p. 15) is tiny and self-reported.
- **Possible bias toward one vendor's design.** Claude Code is the example for Pattern 1 and Pattern 5 and has four patterns in Table 5 (p. 6, 7, 10), backed only by product docs, no paper. Footnote "1" on Claude Code in Table 5 has no visible footnote text.
- **Skill-free baselines and cost are not surveyed.** They call the latency/accuracy cost question open (p. 8) and Table 7 shows almost no benchmark measures efficiency (p. 16).
- **"NL skills with workflow enforcement is unexplored" (p. 9, 16)** is odd, since their own Pattern 3 examples (TDD skills, systematic debugging, p. 7) are NL rule sets with hard gates.
- **Domain effect interpretation.** "Skills help where pretraining is thin" is one reading; they list confounders (task construction, verifier strictness, author quality) but do not resolve them (p. 16).
- **No operations domain at all.** AIOps, incident runbooks, SOP-based RCA agents are absent from the scope axis and from Tables 2 and 5, though SOP-based agents exist in that area.

## Open questions the paper leaves

- How to resolve conflicts when two skills' C are both true (p. 11)? — **Yes, partly.** Our selector picks one blueprint among 74 when the problem is unknown; our evaluation of selector accuracy and of "agent with wrong blueprint" is a direct measurement of the cost of choosing wrong.
- What is the latency/accuracy/cost tradeoff of skill-based vs skill-free agents (p. 8)? — **Yes.** We have agent with no blueprint vs correct blueprint vs wrong blueprint, plus a cost evaluation.
- How to verify a skill before admitting it to the library, against held-out tasks (p. 17)? — **Yes, for human-authored skills.** Our tools-only sweep plus frozen dev/test protocol with held-out test set is close to the CI-style admission check they propose.
- When does a skill hurt (negative-delta tasks, p. 16)? — **Yes.** The wrong-blueprint condition measures harm directly; we could report per-problem negative deltas in the same style.
- Do skills help most where pretraining is thin (p. 16)? — **Possibly.** Kernel-trace RCA is a domain with little procedural pretraining data; our no-blueprint vs blueprint gap is a data point. We cannot claim causality either.
- How to detect environmental drift (p. 18)? — Partly: our blueprints are tested across two apps plus controlled programs and an industry case; that is a form of transfer test, not drift monitoring.
- Unsupervised skill discovery from traces (p. 17)? — No, our blueprints are hand-written.
- Liability and certification of marketplace skills (p. 18)? — No.

## How we can use it

- **Related-work sentence (draft):** "Jiang et al. (2026) systematize agentic skills as tuples of an applicability condition, a policy, a termination condition and a callable interface, and survey systems in web, desktop, software-engineering and robotics settings. Their taxonomy has no scope for operations or diagnosis, and the evidence they cite on skill value comes from general task benchmarks. Our blueprints are human-authored hybrid skills for root-cause analysis from kernel traces, and we measure their value, the harm of a wrong skill, and selection accuracy on a held-out test set."
- **Placing our blueprints in their taxonomy (the brief's request):**
  - *Representation:* **hybrid** (p. 9). The written procedure (mechanism, signal, procedure, evidence, limits) is the NL part of π; the trace-analysis tools are code; the decision rule as a tool with a verdict line is a code-checked step.
  - *Patterns:* **P5 hybrid NL+code** (main), **P2 code-as-skill** (the tools), **P3 workflow enforcement** (the procedure and decision rule fix the order and the verdict), and **P1-style LLM-mediated routing** via our selector (p. 6-7, 11). **Not** P4 (self-evolving), P6 (meta-skills), or P7 (marketplace).
  - *Acquisition:* human-authored (§6.1, p. 9), but calibrated against labelled runs, which is closer to "practice/refinement with deterministic feedback" (p. 5) than to pure expert writing.
  - *Tuple mapping:* C = the blueprint's "signal" + the selector's choice (an external C, allowed on p. 2); π = procedure + tools; T = the verdict line of the decision-rule tool; R = blueprint name + tool signatures.
  - *Scope:* none of their six scopes fits. Closest is "multi-tool orchestration" (p. 9). We can say our work fills an empty scope: diagnosis over observability data / kernel traces.
  - *Verification (their §8):* correctness = labelled root cause (deterministic, outcome-based, as they advocate p. 15); efficiency = our cost evaluation; generalization = held-out test set, second app, industry case. Safety: our tools are read-only over recorded traces, so the trust-tier risk (p. 12) is low; we should say so in one sentence.
  - *Governance (their §7):* blueprints are human-written, versioned in git, with a frozen-version protocol. That is version pinning and provenance in their terms (p. 13).
- **Method to borrow:** report results in their SkillsBench style: pp change vs no-skill baseline, count of problems with negative delta, worst negative delta (p. 16). Also report blueprint length vs benefit, to answer the "comprehensive skills hurt" finding (p. 16).
- **Compare with our results:** their curated-skill gain +16.2 pp average (p. 15) and domain range +4.5 to +51.9 pp (p. 15-16) are the only published numbers we can put our blueprint gain next to. Different tasks and verifiers, so compare only in discussion, not as a baseline.
- **Weakness or reviewer comment of ours it helps fix:** (no PLAN.md ids given in the brief)
  - Reviewer threat 1: "Human authorship scales poorly" (p. 9-10). With 74 hand-written blueprints, a reviewer will ask how a new problem gets a blueprint. We need an answer (cost to write one; what happens with no blueprint).
  - Reviewer threat 2: "comprehensive" skills hurt (−2.9 pp, p. 16). If our blueprints are long, a reviewer may ask whether shorter ones would do better. An ablation on blueprint sections would answer it.
  - Reviewer threat 3: negative-delta tasks where skills give "conflicting guidance" (p. 16). We must show wrong-blueprint harm honestly and show the selector limits it.
  - Reviewer threat 4: curated skills may encode the answer (a form of leakage). Their curated-vs-self-generated framing does not address leakage; our frozen dev/test split and held-out problems do. Say this explicitly.
  - Reviewer threat 5: "NL skills cannot be verified through traditional testing" (p. 9). Our decision rule as a tool with a verdict line is exactly a way to make the NL skill testable; we can claim this.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- No kernel tracing, no observability data, no RCA in the paper. The scope axis (p. 9) and Tables 2, 5, 7 (p. 5, 10, 16) contain no operations or diagnosis domain.
- Real link is at the agent design level: our blueprints are "skills" in their exact sense (S = (C, π, T, R), p. 2), and our selector is "LLM-mediated routing" (p. 11). Their open problems on conflict resolution (p. 11), skill-layer cost (p. 8), and admission verification against held-out tasks (p. 17) are things our evaluation measures in the RCA-from-kernel-traces setting.
- Their "systematic debugging" example of Pattern 3, "reproduce the bug, identify root causes, and verify the fix" (p. 7), is the nearest thing to RCA in the paper.

## To verify

- Publication venue: only arXiv v1 is shown; check whether a later version or venue (e.g. a security conference, since "SoK" and cs.CR) exists.
- Footnote "1" on Claude Code in Table 5 (p. 10): footnote text not found in the PDF text; check on the printed page.
- SkillsBench numbers should be checked against the SkillsBench preprint itself (arXiv:2602.12670) before we quote them as SkillsBench results, not only via this survey.
- Whether "24 systems" (p. 4) refers to a larger set than the 19 rows in Tables 2 and 5.

## Terms

- Agentic skill: a reusable, callable procedure an LLM agent can load and run, with rules for when to use it and when it is finished.
- SoK (Systematization of Knowledge): a survey paper type from the security community that organizes a field into taxonomies and open problems.
- Applicability condition (C): the test that decides whether a skill fits the current situation.
- Termination condition (T): the test that decides when a skill is done, either succeeded or failed.
- Callable interface (R): the skill's name, inputs and outputs, so other code or the agent can call it.
- Options framework: a reinforcement-learning idea where an "option" is a multi-step action with a start condition and a stop condition.
- Procedural memory: memory of how to do things, as opposed to memory of facts or events.
- Progressive disclosure: showing the agent only a short description of each skill and loading the full text only when the skill is chosen.
- Workflow enforcement: forcing the agent to follow fixed steps in a fixed order, e.g. reproduce, diagnose, then fix.
- Self-evolving skill library: a library where the agent writes and updates its own skills from experience.
- Meta-skill: a skill whose job is to create or change other skills.
- Skill marketplace: a public registry where people publish skills for others to install, like npm for agents.
- Embedding-based retrieval: picking skills by comparing vector representations of the task and the skill descriptions.
- LLM-mediated routing: letting the LLM itself read skill descriptions and pick which one to use.
- Trust tier: a level of permission a skill gets, from "only its description is visible" up to "runs actions without approval".
- Confused deputy: an attack where untrusted input tricks a trusted component into misusing its own permissions.
- Prompt injection: hidden instructions in text the agent reads that change what the agent does.
- Supply-chain attack: attacking users by publishing a harmful package that they install as a dependency.
- Provenance signing: a cryptographic signature that proves who wrote a package and that it was not changed.
- Version pinning: using a fixed version of a package instead of always taking the latest one.
- Deterministic verifier: an automatic check that decides pass or fail from the final state, with no human or LLM judging.
- Percentage points (pp): the plain difference between two percentages, e.g. 24.3% to 40.6% is +16.3 pp (the paper reports +16.2).
- Negative-delta task: a task where adding a skill made the agent do worse than without it.
- Skill drift: a skill that used to work stops working because the environment around it changed.
- ClawHavoc: a 2026 campaign that published over a thousand malicious skills on the OpenClaw skill registry.
