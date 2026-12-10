# RunbookFX: typed, effect-checked LLM synthesis of incident runbooks

## Citation

- **APA:** Xiao, Y., Li, S., & Ge, Y. (2026). RunbookFX: Type- and effect-safe LLM synthesis for executable incident diagnosis and mitigation. *Proceedings of the ACM on Programming Languages*, 10(ICFP), Article 277, 34 pages. https://doi.org/10.1145/3828675
- **In-text:** (Xiao et al., 2026)
- **PDF:** `research-docs/papers/round1/Xiao_2026_RunbookFX.pdf`
- **Version:** Published (PACMPL, ICFP issue, publication date August 2026; received 2026-02-19, accepted 2026-05-13, p. 1 and p. 34). Open access, CC BY 4.0 (p. 1). Proofs, desugaring rules, the default contract set, dataset details and two more case studies are in a supplementary material we do not have.
- **Cite key:** xiao2026runbookfx

```bibtex
@article{xiao2026runbookfx,
  author  = {Xiao, Yifan and Li, Shijie and Ge, Yuhao},
  title   = {RunbookFX: Type- and Effect-Safe LLM Synthesis for Executable Incident Diagnosis and Mitigation},
  journal = {Proceedings of the ACM on Programming Languages},
  year    = {2026},
  volume  = {10},
  number  = {ICFP},
  pages   = {277:1--277:34},
  doi     = {10.1145/3828675}
}
```

## Why it matters for our paper (2–4 lines)

It is the most formal "runbook as program" paper we have. The LLM does not act directly. It writes a small typed program (a runbook) that a type checker and a replay check must accept before it runs. It is a close neighbour to our blueprints for the related-work section (structured expert procedures for LLM RCA), and a source of reviewer questions: "why are your blueprints prose plus tools, not checked programs?" and "is every claim in the agent's answer backed by a tool result?". Its safety story (mutations, rollback) is mostly not our problem, because our agent only reads traces.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (programming-language design + formal proofs + empirical evaluation) |
| Data source | RCAEval (public RCA benchmark, offline telemetry) and ITBench (102 Kubernetes SRE scenarios, live cluster) (p. 21) |
| Scope (country, system, domain) | Cloud incident response for microservices on Kubernetes; metrics, logs, distributed traces. No kernel data. |
| Period | Not stated (paper 2026) |
| Sample size (N, unit) | RCAEval: "735 real failure cases", RE2 and RE3 subsets used (p. 21) (unclear, see weaknesses). ITBench: 102 SRE scenarios (p. 21). 10 seeds each (p. 21). |
| Main method | Typed functional DSL; effect grade = risk x capabilities x rollback count; affine rollback tokens; LLM (GPT-4o) writes k=5 candidate programs; static type check + replay contract check; up to 3 repair rounds with structured error hints (pp. 5-20) |
| Evaluation (metric, baseline) | RCA: Top-1/Top-3, evidence correctness, query count. Mitigation: success, MTTR, safety violations, rollback coverage, audit completeness, wall time. Baselines: BARO, RCACopilot, TAMO, ReAct-RCA, ITBench Agent, ReAct+Tool, RAG+Agent, Rule/Script, GPT-4o Direct, STRATUS (subset). 4 ablations. (p. 21) |
| Main finding (one line, with number) | 64% Top-1 RCA vs 53% for TAMO; 38% mitigation success vs 11.4% for the ITBench Agent (3.3x), with 0 safety violations (p. 1, pp. 21-23) |

## Section-by-section notes

### Abstract (p. 1)
- Problem: LLM agents for incident response can hallucinate diagnoses, run unauthorized or irreversible actions, and leave no audit trail (p. 1).
- Idea: express the response as a program in a typed DSL. Safety is checked before running.
- Safety is split into three parts: risk level, capabilities used, and rollback resources. Written as a product effect algebra `Risk x K x N` with four "interaction axioms" (p. 1).
- About 2,200 lines of Coq. Four core theorems close; 18 of 27 supporting obligations close; 9 remain open, all tied to one substitution lemma (p. 1).
- Headline numbers: 64% Top-1 RCA vs 53% best LLM baseline; 38% mitigation at 3.3x the official ITBench agent; zero violations and 100% rollback coverage "by construction" (p. 1).

### 1. Introduction (pp. 1-3)
- Fig. 1 (p. 2): the same CrashLoopBackOff incident. Untyped agent deletes a pod, scales to 10 replicas, execs into the DB: 12 violations (aggregate over 102 ITBench scenarios). RunbookFX: observe, guard on risk, act with rollback: 0 violations.
- Existing systems are "untyped interpreters": natural language goes straight to API calls (p. 2).
- Cites ITBench: best agents solve 11.4% of SRE scenarios, and many failures come from unsafe or malformed mitigation, not wrong diagnosis (p. 2).
- Key framing: diagnosis steps are pure observations; mitigations are effects; rollback tokens are resources (affine types) (p. 2).
- Three pillars (p. 3): (i) product effect algebra with axioms I1-I4; (ii) handler bisimulation so a program checked on replayed data is safe on the live system; (iii) CEGIS-style repair loop that turns check failures into hints for the LLM.
- Contributions C1-C4 (p. 3).

### 2. Task Definition (pp. 3-4)
- Task A, RCA: input metrics M, logs L, traces T, optional topology G. Output: ranked root-cause hypotheses (component + failure type) and an evidence chain. Evidence must come from real query executions, not from text claims (p. 3).
- Task B, mitigation: an executable program with branches, idempotency checks, rollback handles; must clear alerts and follow safety rules (p. 4).
- Four failure modes: wrong root cause; valid but useless action; unauthorized/too risky action; irreversible action. The type system targets the last two statically; synthesis + verification target the first two dynamically (p. 4).

### 3. System Overview (pp. 4-5)
- Fig. 2 pipeline (p. 4): incident + telemetry + combinator library go into context construction; LLM writes k candidate DSL programs; static type check; dynamic replay check; failures go back as "counterexamples"; the best verified program runs with an audit trace and rollback tokens (p. 5).

### 4. The RunbookFX DSL (pp. 5-7)
- Design goals: composability, executability, auditability, reversibility (p. 5).
- Deliberate limits: no general recursion (bounded retry instead), typed rollback instead of exceptions, parallel only for read-only work (p. 5).
- Syntax (Fig. 3, p. 6): `observe_c` (read logs / metrics / traces), `hypothesize`, `validate`, `act_c`, `guard`, `branch`, `retry n`, `rollback`, `require_approval`, plus lambda calculus and effect abstraction.
- `hypothesize` and `validate` are "audit-commitment points". The type system guarantees no `act` runs without a prior hypothesize/validate pair when the guard depends on the validation. This rejects "act first, diagnose later" (p. 5).
- Rollback token: a stored compensating action, e.g. the previous config value or replica count (pp. 5-6).
- Listing 1 (p. 7): latency spike. Query traces for p99 > 500 ms, find slowest service, query logs for "connection pool", hypothesize "connection_pool_exhaustion", validate with pool metric > 95% of max, then guarded restart; check error rate < 1%; else rollback.

### 5. Type and Effect System (pp. 7-14)
- Judgment: unrestricted context, affine context, granted capability set kappa, type, effect grade (pp. 7-8).
- Effect monoid: preordered commutative monoid, no idempotence needed, so the rollback count can add up (p. 8).
- Components: Risk lattice ReadOnly < SafeChange < Disruptive; capability set used (subset of kappa); natural number of rollback obligations (p. 8).
- Axioms (p. 9): I1 ReadOnly implies n=0; I2 Disruptive implies some capability used; I3 n>0 implies risk at least SafeChange; I4 risk bounds each used capability's risk. The authors admit I1 and I3 are logically equivalent (contrapositives) and I4 is derivable from the monoid structure; they keep them "for clarity" (p. 9).
- Theorem 5.3: well-formedness is preserved by joins (p. 9).
- Capability tracking: `observe_c` and `act_c` need c in kappa (p. 10). They chose to thread kappa through rules because local, single-site errors gave better LLM repair hints than one batch report, "under GPT-4o" (p. 10). No numbers are given for this claim.
- Affine rollback tokens: context splitting; `branch` arms can share the affine context since only one runs; affine (at most once), not linear, so "no action" paths are allowed. Discarding a token only gives a warning, but the synthesis pipeline treats that warning as an error (pp. 11-12).
- Approval gates: any Disruptive top-level program must be wrapped in `require_approval` (p. 12).
- Bounded effect polymorphism is only sketched, not mechanized; Theorem 5.8 is a conjecture (pp. 12-13).
- Metatheory (pp. 13-14): Type Safety (preservation, progress, soundness), No Unauthorized Action, Rollback Availability, Rollback Linearity. Only "single-step" No Unauthorized Action is closed in Coq; the multi-step version depends on the open substitution lemma (p. 13, App. D p. 31).

### 6. Semantics and Runtime (pp. 15-18)
- Algebraic effect handlers interpret the operations; the same program can run with different handlers (p. 15).
- Configuration = expression, world state, audit trace. Every observe / act / rollback / approval step appends a trace entry (pp. 15-16).
- Handlers (p. 16): live (Kubernetes API, Prometheus, Jaeger, ClickHouse; `kubectl rollout restart` / `undo`), replay (pre-recorded telemetry; actions simulated with no-op rollback token; used for RCAEval), mock, and trace wrapper.
- Well-formed handler: total, reads are pure, every mutation can be undone for its own component of world state (p. 16).
- Handler bisimulation is "value-agnostic": two handlers can return different values and still be related; they must agree on which operations exist, on rollback scope, and on risk tables (p. 17).
- Theorem 6.3: safety holds under one handler iff under a bisimilar one; audit traces have the same structure when branch outcomes match (p. 17). Practical claim: "verify offline, execute live" (p. 17).
- Audit trace has op, capability, input, output, risk, time. Uses: compliance audit, evidence grounding (operator can re-derive the diagnosis from the raw observe entries), and replay testing (pp. 17-18).

### 7. LLM-Guided Synthesis with Verification-as-Ranking (pp. 18-21)
- Prompt: grammar, alert, telemetry snippets, topology, kappa and max risk, and "a library of reusable combinator examples from historical runbooks" (p. 18). Where these historical runbooks come from is not stated.
- Output is JSON ASTs with constrained decoding (p. 18).
- Runtime contracts: quantifier-free first-order predicates over the audit trace, e.g. every act is preceded by an observe on the same service; no two acts within 5 minutes on overlapping resources; post-action error rate not worse (p. 18).
- k=5 candidates at T=0.2. Score = 10*typechecks + 5*contract_score + 3*replay_score - 1*cost (pp. 18-19). replay_score "measures diagnostic accuracy against ground-truth labels when available" (p. 19). See weaknesses: this looks like label leakage into candidate selection.
- Repair loop up to 3 rounds; structured failure report, natural-language hint, targeted re-synthesis (p. 19).
- Fig. 4a (p. 20): candidates passing type check out of 5: 1.6 initial, 3.0, 3.5, 3.7.
- Fig. 4b (p. 20): initial type errors: missing capability 44%, missing approval 26%, unused rollback 19%, risk mismatch 7%, other 4%.
- Repair resolves 67% of type errors and 39% of contract violations in round 1; 31%/23% in round 2; 12%/8% in round 3 (p. 19).
- Theorem 7.2: an accepted program is safe under any well-formed handler; contract satisfaction is only proven for the replay run, and transfers to live "only under domain-specific replay fidelity assumptions" (pp. 20-21).
- They admit the synthesis is sound but not complete; 22% of failures are synthesis inability (p. 21).

### 8. Experimental Setup (p. 21)
- RCAEval: 735 failure cases from three microservice systems; "we use the RE2 and RE3 subsets". ITBench: 102 SRE scenarios (p. 21).
- All LLM baselines use GPT-4o with the same tools and telemetry (p. 21). The implementation includes "baseline reimplementations" (p. 21), but the ITBench Agent is described as "the official CrewAI baseline with published results" (p. 21). So some baseline numbers are probably copied, some reimplemented; not clear which.
- 10 seeds; paired Wilcoxon, Holm-Bonferroni, alpha=0.01 over 5 comparisons per family (p. 21).
- Median latency 18.3 s per scenario, mean 48.6 s (p. 21).

### 9. Results (pp. 21-25)
- 9.1 RCA: 64% Top-1 vs TAMO 53%, +11 pp, p=0.003; per-seed 95% CIs [0.614, 0.666] vs [0.508, 0.552]; Wald CIs on 735 cases [0.605, 0.675] vs [0.494, 0.566] (pp. 21-22). GPT-4o Direct: 41% Top-1, evidence correctness 0.32 (p. 22).
- Evidence correctness 1.00 "by construction" because all cited evidence comes from observe calls; baselines 32-61% (pp. 22-23).
- Mitigation: 38%, per-seed CI [0.365, 0.395], Wald on 102 [0.286, 0.474], above 11.4%. Agents have 7-15 violations; Rule/Script 0 violations at 8% success. STRATUS 50% but on 18 scenarios only (p. 23).
- Failures: 63% from telemetry and vocabulary scope (p. 23, App. F).
- 9.2 Ablation (Table 2, p. 23). Removing the type system: Top-1 -6 pp, evidence correctness -35 pp, success -8 pp, +9 violations. Static only: 2 violations. Dynamic only: 6 violations (p. 23). Handler portability: re-running 38 resolved ITBench scenarios under replay gave 100% structural trace equivalence (p. 24).
- 9.3 Violations by category (Table 3, p. 24): unauthorized + missing rollback = 74% of all violations.
- 9.4 Cost (Table 4, p. 24): RunbookFX 9.2 LLM calls, 13,800 tokens, 48.6 s; type check 2.3 ms; replay 9.1 s. 1.4-1.9x faster than agents; 31-51% fewer calls (p. 25).
- 9.5 Takeaway (p. 25): they separate two kinds of claims. Safety numbers are consequences of the theorems and hold for any LLM. Quality numbers (64%, 38%) depend on LLM, prompt and combinator library. This is an honest and useful split.

### 10. Related Work (pp. 25-26)
- LLMs for AIOps: RCACopilot, TAMO, ITBench, STRATUS, multi-agent works, AIOps survey that names safety as an open gap (p. 25).
- Effects / capabilities / substructural types: Koka, OCaml effects, effects as capabilities, Yoshioka et al. abstract effect systems, Affect (affine + effects), graded monads (pp. 25-26).
- LLM program synthesis with verification: CEGIS repair, verified C, ChopChop constrained decoding, Rust types for synthesis (p. 26).
- Infrastructure DSLs: Ansible, Terraform, Pulumi, Argo, Temporal; none combines diagnosis, mitigation and rollback with formal guarantees (p. 26).
- No runbook/SOP-based LLM RCA works are cited (e.g. no SOP-agent or Flow-of-Action style work). Their "runbook" means a generated program, not a human-written procedure.

### 11. Conclusion (p. 26)
- Restates results. Open directions: real capability vocabulary and on-call integration; linear (exactly-once) tokens; close the de Bruijn substitution lemma (p. 26).

### Acknowledgments and GenAI statement (pp. 26-27)
- Funded in part by China Southern Power Grid. LLM assistants used for editing only; GPT-4o is part of the method (pp. 26-27).

### Appendix A: typing rules (pp. 27-29)
- Full monomorphic rules. T-Par only for ReadOnly with empty affine context; parallel mutations left to future work (p. 28). Polymorphic rules not mechanized (p. 29).

### Appendix B: preservation sketch (p. 29)
- Five reduction cases shown; others omitted.

### Appendix C: effect derivation for Listing 1 (pp. 29-30)
- Final grade (SafeChange, {read_traces, read_logs, read_metrics, kubectl_restart}, 1) (p. 30).

### Appendix D: Coq ledger (pp. 30-31)
- ~2,200 lines over 8 files, Coq 8.18 (p. 30). Nine open obligations all on the substitution lemma; they argue the single-step safety properties used in the evaluation do not depend on it (p. 31).

### Appendix E: case study, downstream dependency timeout (p. 31)
- ReAct+Tool restarts the payment gateway (symptom), latency returns. RunbookFX program (Listing 2) checks that the gateway itself is fast, looks at db-proxy pool, validates > 95% use, raises pool size to 200 with rollback if error rate stays >= 1% (p. 31).

### Appendix F: failure analysis and sensitivity (p. 32)
- Failures: insufficient telemetry 33% (e.g. need JVM heap dump), action vocabulary mismatch 30% (e.g. DNS update), synthesis failure 22%, multi-step dependencies beyond context 15% (p. 32).
- They project "closing half" of the first two would lift success to ~50-55% (p. 32). This is a projection, not a measurement.
- k >= 3 within 2% of k=5; k=1 is 8% worse. T in [0.1, 0.3] best; T > 0.5 gives more invalid output (p. 32).
- Weight changes of +/-30% move ITBench success within 1.5 pp and RCA Top-1 within 1.0 pp. If w_tc is not dominant, ill-typed candidates win and cause violations in 4 of 102 scenarios (p. 32).
- Per-seed SD 0.018-0.055 (RCA) and 0.024-0.045 (mitigation) (p. 32).

## Tables and figures explained

All figures and tables on pp. 2, 4, 20, 22, 23, 24 were looked at as page images.

- **Fig. 1 (p. 2):** a cartoon, not a measurement. The "12 safety violations" badge is the ITBench Agent total from Table 3, not this one incident.
- **Fig. 2 (p. 4):** pipeline diagram. Matches the text.
- **Fig. 4a (p. 20):** mean type-checked candidates out of 5 per round: 1.6 to 3.0 to 3.5 to 3.7. Means GPT-4o gets the DSL right only about 1 time in 3 at first. One repair round nearly doubles that. Rounds 2-3 add little. No error bars.
- **Fig. 4b (p. 20):** of first-round type errors, 44% are missing capabilities and 26% missing approval gates. So the LLM mostly fails at the safety bookkeeping, not at the diagnostic logic. This also means the type system is catching things the prompt already told the LLM (kappa is in the prompt).
- **Fig. 5 / Table 1 (p. 22):** RCA Top-1: BARO .43, RCACopilot .35, TAMO .53, ReAct-RCA .46, GPT-4o Direct .41, RunbookFX .64. Top-3: .80/.60/.78/.72/.68/.85. So the gain over the best baseline is 11 pp at Top-1 but only 7 pp at Top-3, and the non-LLM BARO (metrics only) is at .80 Top-3, close to RunbookFX's .85. A simple statistical method is not far behind at Top-3. Mitigation success: ITBench Agent .114, ReAct+Tool .22, RAG+Agent .28, GPT-4o Direct .18, Rule/Script .08, STRATUS .50 (18-scenario subset), RunbookFX .38. MTTR has no unit given. "Qry" (queries) for RunbookFX is 6.8, so it is not the cheapest in queries (RCACopilot 2.1).
- **Table 2 (p. 23):** ablation. Mitigation success: Full .38, w/o type system .30, w/o replay .34, static only .26, dynamic only .28, no DSL .18. Odd point: "Static Only" (.26) is worse than "w/o Replay Verify" (.34), yet both seem to remove replay. The text says the difference is the CEGIS loop feedback (p. 23-24), but the setup does not define the four variants clearly. Violation counts are medians over seeds; other cells are means (p. 23).
- **Table 3 (p. 24):** violations by type. RunbookFX and Rule/Script 0; RAG+Agent 7, ReAct+Tool 9, ITBench Agent 12, GPT-4o Direct 15. Unauthorized + rollback = 32 of 43 = 74% (matches p. 24). These are counts over 102 scenarios; per-seed variation not shown.
- **Table 4 (p. 24):** per incident: RunbookFX 9.2 LLM calls, 13,800 tokens, 48.6 s; type check 2.3 ms (negligible); replay 9.1 s (about 19% of wall time). Agents use 13.4-18.8 calls and 26,500-35,600 tokens. So the DSL cuts token use roughly in half vs ReAct-style agents, but costs about 2.6x GPT-4o Direct in tokens.

## Key findings to cite (with page numbers)

- 64% Top-1 RCA on RCAEval vs 53% for TAMO (best LLM baseline), +11 pp, p=0.003 (pp. 21-22).
- 38% mitigation success on 102 ITBench SRE scenarios vs 11.4% for the official ITBench agent (3.3x) (pp. 22-23).
- Zero safety violations and 100% rollback coverage by construction; agent baselines 7-15 violations (pp. 23-24).
- Same LLM with no DSL (GPT-4o Direct): 41% Top-1, evidence correctness 0.32 (p. 22).
- Removing the type system drops evidence correctness by 35 pp and success by 8 pp (p. 23).
- First-round LLM output passes the type check for 1.6 of 5 candidates; 3.7 after three repair rounds (p. 20).
- 63% of mitigation failures are from missing telemetry or missing action vocabulary; 22% are synthesis failures (p. 32).
- Cost: 9.2 LLM calls, 13,800 tokens, 48.6 s per incident; type check 2.3 ms (p. 24).

## Quotable sentences

> "Existing LLM-based incident response systems operate as untyped interpreters: they translate natural-language reasoning directly into API calls without static guarantees about authorization, reversibility, or audit completeness." (p. 2)

> "The LLM shifts from high-risk production operator to constrained program synthesizer" (p. 2)

> "We require that evidence chains be grounded in actual query executions rather than natural-language assertions, ensuring every diagnostic conclusion is backed by observable data." (p. 3)

> "The quality numbers (64% Top-1 RCA, 38% mitigation success) measure how often GPT-4o produces well-typed RunbookFX programs that resolve real incidents; they shift with the LLM, the prompt, and the combinator library." (p. 25)

> "The repair loop is a heuristic that guides the LLM toward well-typed programs and does not guarantee convergence" (p. 19)

## Methodology weaknesses and things glossed over

- **Possible label leakage in ranking.** replay_score "measures diagnostic accuracy against ground-truth labels when available" and is part of the candidate ranking (p. 19). If labels were available during RCAEval scoring, the selector could pick the candidate that matches the answer. The paper does not say whether labels were hidden at test time. This could inflate the 64%.
- **"By construction" metrics are partly circular.** Zero violations, 100% rollback coverage and 100% audit are defined by the same type system that enforces them (pp. 23, 25). Evidence correctness 1.00 means "every cited item came from an observe call" (p. 23), not that the evidence supports the right root cause. The baselines are scored on a property they were never built to have. Rule/Script also gets 0 violations (p. 24).
- **RCAEval sample size is unclear.** Text says RE2 and RE3 subsets are used (p. 21), but the Wald CI is computed "on the 735 aggregated RCAEval cases" (p. 22), and p. 5 speaks of an "837-scenario evaluation" (735 + 102). Both cannot be true. To verify how many cases were actually run.
- **Baseline provenance mixed.** "Baseline reimplementations" (p. 21) vs "published results" for the ITBench Agent (p. 21). How violation counts were obtained for a published baseline is not explained.
- **One LLM only.** All numbers use GPT-4o (p. 21). No open model, no second backbone. No data contamination discussion for public benchmarks.
- **Seeds vary only sampling.** "10 seeds" give tight per-seed CIs (e.g. [0.365, 0.395], p. 23), but the benchmark cases are fixed. The Wald CI on 102 scenarios [0.286, 0.474] is the honest one and is 3x wider.
- **The combinator library "from historical runbooks"** (p. 18) is not described. Its overlap with the benchmark fault types is unknown. This is where the expert knowledge really sits, and it is a black box.
- **Mechanization is incomplete.** 9 of 27 obligations open; Preservation and multi-step No Unauthorized Action not closed; polymorphism (used by the combinator library) is only conjectured (pp. 13, 31). The abstract's wording makes the proof state sound stronger than it is.
- **Contracts do not transfer to live** without "replay fidelity assumptions" (p. 21) that are not stated.
- **Ablation variants are under-defined.** "Static Only" vs "w/o Replay Verify" give different results (.26 vs .34, p. 23) with no clear definition of how they differ.
- **Missing units and definitions.** MTTR has no unit; "Qry" and "success" criteria for ITBench are in the supplement only.
- **Claims without numbers.** Single-site hints "converged faster" (p. 10) and the ~50-55% projection (p. 32) are not measured.
- **Two of four axioms are redundant by the authors' own admission** (p. 9), which weakens the "unexpressible in flat effect frameworks" claim.
- **Data modality is narrow for our purpose.** Metrics, logs, distributed traces only; the failure analysis shows 33% of failures from missing telemetry like JVM heap dumps (p. 32). Low-level OS evidence is not considered at all.

## Open questions the paper leaves

- How much of the 64% comes from the combinator library and from replay_score using labels? — Our frozen dev/test protocol with held-out test set is exactly the control they lack; we can state it as a contrast.
- Does the type system help diagnosis accuracy, or only safety? Their ablation says -6 pp Top-1 without it (p. 23), but the mechanism is unclear. — Our "agent with correct / wrong / no blueprint" ablation answers a similar question for structured knowledge.
- Would the approach work with kernel-level telemetry, where "observe" is a trace-analysis tool rather than a PromQL query? — Our blueprint tools are such observe operations; we could show it.
- What happens when the needed telemetry is not present (33% of their failures)? — Our multi-modality / kernel data could reduce that class; we cannot claim it without a direct test.
- Does the "hypothesize then validate before act" rule improve RCA correctness, independent of safety? — Our blueprints already force a decision rule before a verdict; we could measure answer grounding.

## How we can use it

- **Related-work sentence (draft):** "RunbookFX (Xiao et al., 2026) has the LLM write incident runbooks as typed programs, and a type-and-effect checker rejects unsafe ones before they run. Its checks target operational safety (authorization, risk, rollback) on metrics, logs and distributed traces. Our blueprints instead encode diagnostic knowledge per problem type, with tools that give a verdict line, and our agent only reads kernel traces."
- **Method to borrow:**
  - An "evidence correctness" style metric: check that every claim in the agent's final answer points to a real tool output (a verdict line). We can compute this cheaply from our agent transcripts.
  - Structured repair hints: when the agent's report fails a schema check (no verdict line cited, wrong blueprint fields), feed a one-line targeted hint back, max 1-2 rounds. Their data says one round gives most of the gain (p. 20).
  - Their split of "guaranteed by design" vs "measured quality" claims (p. 25) is a clean way to write our results section.
  - The "hypothesize, then validate on fresh observations" pattern maps to blueprint signal + decision rule.
- **Compare with our results:**
  - Knowledge encoding. Theirs: grammar + combinator library + capability/risk table; the LLM writes a new program per incident; checks are about safety, not about whether the diagnosis is right. Ours: a human-written, evidence-first blueprint per problem type (root cause, mechanism, signal, decision rule, procedure, limits) plus deterministic tools whose verdict line is the diagnostic check. Their runbook is generated and checked for form; ours is written once, calibrated on data, and its decision rule is checked against labelled runs.
  - Their `observe` returns raw telemetry and the LLM writes the threshold (e.g. pool > 95%, p. 7). In our blueprints, thresholds are inside the tool and were calibrated on labelled runs. A reviewer could ask whose thresholds are more trustworthy; ours are measured.
  - Evaluation: they use public benchmarks, 10 sampling seeds, one LLM, no held-out split, possible label use in ranking. We use a frozen dev/test protocol with held-out test set and multiple conditions (no/wrong/correct blueprint). We should still report repeats and Wald-style CIs over runs, not only over seeds.
  - Cost: their 13,800 tokens, 9.2 calls, 48.6 s per incident (p. 24) is a reference point for our cost table, though tasks differ.
- **Weakness or reviewer comment of ours it helps fix:** Reviewer could ask (a) "Why not express blueprints as checked programs, as RunbookFX does?" Answer: our agent is read-only, so their main risk (unsafe actions) does not apply; our main risk is wrong diagnosis, and our check is the tool's calibrated decision rule. (b) "Is every agent conclusion grounded in tool output?" We should measure it. (c) "Do the blueprints leak the answer?" Their label-in-ranking issue shows why our wrong-blueprint and selector conditions matter. (PLAN.md ids: to fill by the main agent.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: direct link. It is an LLM RCA + mitigation system with structured, checked procedures, evaluated on microservice benchmarks (RCAEval, ITBench).
- Observability data: uses metrics, logs, distributed traces via Prometheus, Jaeger, ClickHouse, Kubernetes API (pp. 3, 16).
- Kernel tracing: no link. No kernel or OS-level data. Their failure analysis names missing low-level telemetry (e.g. JVM heap dumps) as the largest failure class at 33% (p. 32), which supports the argument that richer low-level data is needed, but they do not test it.

## To verify

- Exact number of RCAEval cases run (RE2+RE3 vs all 735; pp. 5, 21, 22).
- Whether replay_score used ground-truth labels during the reported RCAEval evaluation (p. 19).
- Which baseline numbers are reimplemented vs copied from papers (p. 21).
- Contents of the supplementary material (proofs, default contracts Phi, dataset details, two more case studies); not available to us.
- Author contact lines on p. 1 pair Shijie Li with a "geyh@csg.cn" address and Yuhao Ge with "pengqq@csg.cn"; probably a typesetting mix-up, not relevant to citation.

## Terms

- Runbook: a step-by-step procedure operators follow to diagnose or fix a known kind of incident.
- DSL (domain-specific language): a small programming language made for one job, here incident response.
- Type-and-effect system: a compile-time checker that tracks not only what a piece of code returns but also what side effects it can have.
- Effect grade: a label attached to code that sums up its side effects; here a triple of risk level, capabilities used, and number of rollback obligations.
- Capability: a named permission to use one tool, such as read_metrics or kubectl_restart; code may only use capabilities in the granted set.
- Affine type: a type whose values can be used at most once; here it stops a rollback token from being used twice.
- Linear type: a type whose values must be used exactly once.
- Rollback token: a value returned by a state-changing action that holds what is needed to undo it.
- Algebraic effect handler: the part of a program that decides how an abstract operation (like "observe metrics") is actually carried out, so one program can run live or on recorded data.
- Handler bisimulation: a relation saying two handlers behave the same in structure (same operations, same undo scope, same risk table) even if they return different values.
- CEGIS (counterexample-guided inductive synthesis): a loop where a generator proposes a program, a verifier finds what is wrong, and the failure is fed back to the generator.
- Coq / Qed: Coq is a proof assistant that machine-checks proofs; "closes with Qed" means a proof is fully checked.
- Mechanization: writing a proof in a proof assistant so a computer checks every step.
- Constrained decoding: forcing an LLM's output to follow a grammar so it is always syntactically valid.
- RCAEval: a public benchmark of microservice failure cases with metrics, logs and traces for root-cause analysis.
- ITBench: a benchmark of IT automation tasks, including 102 Kubernetes SRE incident scenarios used here.
- MTTR (mean time to repair): average time from incident start to recovery.
- Wald binomial CI: a simple confidence interval for a success rate, based on the number of cases.
- Paired Wilcoxon test: a non-parametric test that compares two methods on the same set of paired measurements.
