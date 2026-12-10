# Cloud Intelligence/AIOps 2.0: Knowledge-Anchored Agentic AIOps

## Citation

- **APA:** Zhang, D., Lin, Q., Qin, S., Li, L., Chi, L., Song, D., Cheng, B., Zhang, C., Dang, Y., Khalid, S., Rajmohan, S., & Lanka, S. (2026). Cloud Intelligence/AIOps 2.0: Knowledge-Anchored Agentic AIOps. In *34th ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (FSE Companion '26)*, July 5-9, 2026, Montreal, QC, Canada (pp. 1728-1732). ACM. https://doi.org/10.1145/3803437.3806091
- **In-text:** (Zhang et al., 2026)
- **PDF:** `research-docs/papers/round1/Zhang_2026_AIOps2.pdf`
- **Version:** Published version (ACM, FSE Companion '26, CC BY 4.0). Printed page numbers 1728-1732. In these notes "p. 1" to "p. 5" mean PDF pages 1 to 5 (= printed 1728 to 1732).
- **Cite key:** zhang2026aiops2

```bibtex
@inproceedings{zhang2026aiops2,
  author    = {Dongmei Zhang and Qingwei Lin and Si Qin and Liqun Li and Lianbin Chi and Dawei Song and Biao Cheng and Chaoyun Zhang and Yingnong Dang and Samia Khalid and Saravan Rajmohan and Sitaram Lanka},
  title     = {Cloud Intelligence/AIOps 2.0: Knowledge-Anchored Agentic AIOps},
  booktitle = {34th ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering (FSE Companion '26)},
  year      = {2026},
  pages     = {1728--1732},
  publisher = {ACM},
  address   = {Montreal, QC, Canada},
  doi       = {10.1145/3803437.3806091}
}
```

## Why it matters for our paper (2–4 lines)

A Microsoft Research position paper that argues the next step for AIOps is LLM agents driven by structured, owned, versioned "operational knowledge artifacts" (OKAs), not agents over raw telemetry or private prompts. Our blueprints are a concrete OKA. We can use it in the intro (motivation: knowledge, not data, is the bottleneck) and in related work / discussion (our work answers several open problems it lists, especially "validating decision procedures against traces" and evaluation protocols beyond model metrics). It has no experiments of its own; its only number comes from StepFly.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Position / vision paper (5 pages, no new experiment) |
| Data source | None new. Reports one number from StepFly (Mao et al., 2025, arXiv:2510.10074) and a 92-TSG study from that work |
| Scope (country, system, domain) | Large cloud services (Microsoft); incident, change/release and capacity management; SE lifecycle |
| Period | Not stated |
| Sample size (N, unit) | None for this paper. StepFly deployment: >170 monitors, >70 teams, "hundreds of times weekly" (p. 3) |
| Main method | Conceptual framework: OKA + anchoring + contract; three loops (curation, grounded execution, evolution) |
| Evaluation (metric, baseline) | None. Cites StepFly: median incident mitigation time, no baseline described here |
| Main finding (one line, with number) | Claim: knowledge, not data, is the limiting factor; StepFly cut median mitigation time by about 34% in deployment (p. 3) |

## Section-by-section notes

### Abstract
- Problem: the knowledge needed to know "what is happening, why, and what to do next" is spread over teams, tools, dashboards, documents and people (p. 1).
- Claim: LLMs give a "step-function change" only if knowledge is treated as a first-class operational asset (p. 1).
- Proposal: "Knowledge-Anchored Agentic AIOps": LLM agents grounded in standardized, governed knowledge anchors attached to operational signals across the service hierarchy, forming a "cross-service knowledge fabric" (p. 1).
- StepFly (agentic TSG automation) is the worked example (p. 1).

### 1. Introduction
- AIOps has three pillars: AI for Systems, AI for Customers, AI for DevOps (p. 1).
- Main claim: "the limiting factor is increasingly knowledge rather than data" (p. 1). Even with logs, traces, metrics and tickets, engineers pay most cost in "context-building": finding artifacts, reading signals, mapping symptoms to components, choosing safe actions (p. 1-2).
- They name this the "AIOps knowledge gap": knowledge exists but is scattered, fragile, inconsistently structured, hard to reuse (p. 2).
- Three scenarios: incident management (monitors, dashboards, past incidents, dependency knowledge, runbooks/TSGs often held by individuals); capacity management (SLO tolerances, failure domains, seasonality, "gotchas"); change/release (rollback runbooks with hidden preconditions that drift) (p. 2).
- LLM agents can curate and refactor knowledge, turn natural-language guidance into tool calls, explain trade-offs (p. 2).
- Risk: if every team builds its own agent with bespoke prompts, knowledge moves into "private, opaque agent workflows", recreating fragmentation (p. 2). So they want agents grounded in "durable, standardized knowledge anchors" instead of agents over raw telemetry (p. 2).

### 2. Operational Knowledge as First-Class Artifacts
- Knowledge must be curated with structure and quality gates, attached to the system, executable by humans and agents, and evolved from outcomes (p. 2).
- **2.1 OKA.** A versioned, owned artifact capturing operational intent: diagnostic steps, decision points, safe actions, escalation guidance (p. 2). Should be small enough to own, rich enough for real decision logic. Format: "(semi-)structured natural language", readable by people and regular enough for agents. They argue against forcing knowledge into rigid code or formal specs because practitioners will not maintain them (p. 2).
- **2.2 Anchoring.** OKAs attach to touchpoints that appear during operations: monitors, alerts, pipelines, rollout stages, quality gates. Monitors are the natural surface (p. 2). Goal: each critical signal has an anchor binding its OKA with standardized IDs and context, "not ... a wiki per alert" (p. 2).
- **2.3 Contract.** Minimal OKA contract: stable identity and ownership; explicit scope and preconditions; well-defined evidence and decision points; bounded, auditable actions with safety constraints; lifecycle metadata (version, validation status, drift signals) (p. 2).

### 3. Knowledge-Anchored Agentic AIOps
- OKAs are the stable substrate; agents are the execution and learning layer (p. 2).
- Three loops (p. 2-3): (1) knowledge curation from past incidents, logs, docs and experts, refactored into LLM-friendly form; (2) knowledge-grounded execution: a signal triggers, the agent retrieves the anchored OKA and runs tool workflows (checks, evidence, mitigations, explanations with explicit uncertainty); (3) continued evolution from episode feedback (what worked, what was missing, unsafe, obsolete).
- When an OKA is incomplete, the agent "must not hallucinate confidence"; it should fall back to "bounded reasoning", surface gaps, propose next steps with risk notes, and escalate (p. 3).
- **3.1 Example: StepFly.** TSGs are the de facto OKAs for incidents but are often unstructured, uneven in quality, hard to execute (multi-tool steps, hidden data handoff, implicit control flow) (p. 3). StepFly lifecycle: Learn/curate (authoring guidelines + "TSG Mentor" tool from an empirical study of 92 real TSGs: problems in clarity, control flow, data flow, database instructions, presentation); Execute (TSG turned into an execution DAG of steps and branch conditions, run by a scheduler-executor); Validate (evaluation on historical incidents, checking that transformed guides execute reliably); Evolve and share (p. 3).
- Example TSG: large-scale availability issue in five major steps: scoping, check if known issue, inspect deployments and code changes, check if a dependent service's metrics correlate with the incident. Independent branches can run in parallel (p. 3).
- Result quoted: deployed prototype "triggered hundreds of times weekly by more than 170 monitors from over 70 teams, it reduced median incident mitigation time by about 34%" (p. 3). No baseline, period, sample size or confidence interval given here.

### 4. Discussion
- **4.1 Next steps for incident management** (p. 3):
  1. Maintenance under drift: TSG OKAs drift as dependencies change. Need monitor-OKA consistency checks, alerts when referenced dashboards/queries change, "regression tests over representative incident classes", ownership workflows.
  2. Stronger learning signals: structured feedback during execution (skipped steps, inconsistent evidence, permission failures, risky steps), not just post-mortems.
  3. Governance: executable OKAs are safety-critical. Need blast-radius policy, approval gates, auditable agent decisions, provenance (evidence used, anchor version, tool calls and permissions).
- **4.2 Other AIOps scenarios** (p. 3-4): release OKAs anchored to pipelines and rollout stages; capacity OKAs encoding safe operating envelopes. Proposed measurable question: "How much of operational decision-making is covered by validated, anchored OKAs, and how quickly OKAs evolve as systems evolve?" (p. 4).
- **4.3 Opportunities for SE** (p. 4): same fragility in design rationale, architecture decisions, test intent, "why this code exists". Four research problems: (i) lifecycle management (versioning, ownership, drift detection); (ii) attachment mechanisms binding knowledge to monitors, APIs, code, tests, deployment stages; (iii) "validation and reproducibility framework for knowledge artifacts such as validating decision procedures against traces, tests, incidents, or static properties"; (iv) norms for human-agent collaboration (when to act alone, when to reason under uncertainty, how to surface risk). Links to the ICSE 2026 FoSE survey (industry relevance, reproducibility, artifacts). Community step: lightweight schemas for semi-structured knowledge, attachment conventions, and "evaluation protocols that go beyond model-centric metrics to include maintainability under drift, auditability, and learning overtime" (p. 4).

### 5. Conclusion
- Restates: OKAs that are semi-structured, anchored, executable by humans and agents, continuously validated and evolved; StepFly as illustration; call for LLM-era norms for evaluation, reproducibility, governance (p. 4).

### Acknowledgments and references
- 17 references, mostly Microsoft incident-management work (TSG recommendation, AutoTSG, Xpert, OpenRCA, Triangle, Intelligent Triage) (p. 4-5).

## Tables and figures explained

The paper has no figures and no tables (checked: no embedded images and no figure/table captions on any of the 5 pages). The only quantitative results are in the text of p. 3:
- 92 real TSGs studied (StepFly's empirical study) (p. 3). This is the sample behind the TSG quality problems they list.
- About 34% lower median incident mitigation time, with >170 monitors, >70 teams, hundreds of triggers per week (p. 3). Meaning: a sizeable practical speed-up in a real deployment, but this paper gives no baseline (before/after? matched incidents?), no time window, and no spread, so it cannot be judged from here. Read StepFly (Mao et al., 2025) for the design.

## Key findings to cite (with page numbers)

- "the limiting factor is increasingly knowledge rather than data" (p. 1).
- OKA = versioned, owned artifact with diagnostic steps, decision points, safe actions, escalation guidance, in semi-structured natural language (p. 2).
- OKA contract: identity/ownership, scope/preconditions, evidence and decision points, bounded auditable actions, lifecycle metadata (p. 2).
- Incomplete OKA: agent must not hallucinate confidence; fall back to bounded reasoning and escalate (p. 3).
- StepFly 92-TSG study; deployed prototype: >170 monitors, >70 teams, ~34% lower median mitigation time (p. 3).
- Open problem (iii): validating decision procedures against traces, tests, incidents (p. 4).
- Call for evaluation protocols beyond model-centric metrics: drift, auditability, learning over time (p. 4).

## Quotable sentences

> "However, as systems scale, the limiting factor is increasingly knowledge rather than data." (p. 1)

> "This is the AIOps knowledge gap, i.e. knowledge exists, but it is scattered, fragile, inconsistently structured, and difficult to reuse." (p. 2)

> "If every team builds its own incident agent with bespoke prompts and conventions, then knowledge migrates into private, opaque agent workflows" (p. 2)

> "Importantly, when an OKA is incomplete, the agent must not hallucinate confidence." (p. 3)

> "validation and reproducibility framework for knowledge artifacts such as validating decision procedures against traces, tests, incidents, or static properties" (p. 4)

> "evaluation protocols that go beyond model-centric metrics to include maintainability under drift, auditability, and learning overtime" (p. 4)

## Methodology weaknesses and things glossed over

- No evaluation of the vision itself. It is a position paper; every claim is argued, not tested. The "knowledge not data" claim is not measured.
- The single number (~34%) is taken from StepFly without baseline, time window, incident mix, or spread. We cannot tell if it is a before/after comparison with confounds (p. 3).
- Self-citation heavy: almost all evidence is from the authors' own group; no independent replication.
- Does not say how OKAs are written for new or unseen incident classes; it assumes recurring incidents tied to a monitor (p. 3). Novel failures without an anchor are only covered by "bounded reasoning" and escalation, which is not defined.
- No discussion of how to pick the right OKA when the symptom is ambiguous (several monitors fire, or the root cause is in another service than the alert). Anchoring by monitor assumes the monitor identifies the class.
- Data modality is only vaguely named (logs, traces, metrics, tickets). Nothing on low-level signals such as kernel or OS traces; the example TSG uses deployments, code changes and metric correlation (p. 3).
- What happens when an OKA is wrong (not just incomplete) is not discussed. A wrong anchored procedure could mislead the agent confidently.
- No cost discussion (LLM tokens, latency) for running agents per alert.

## Open questions the paper leaves

- How to validate decision procedures against traces (problem iii, p. 4). Our work: yes. Each blueprint's decision rule is a tool with a verdict line, checked in a tools-only sweep on 1079 labelled runs, plus agent runs on a held-out test set.
- What an evaluation protocol beyond model metrics looks like (p. 4). Our work: partly. Frozen dev/test protocol, correct / wrong / no blueprint conditions, cost. We do not measure drift or long-term learning.
- What happens with a wrong or missing OKA (p. 3). Our work: yes, the wrong-blueprint and no-blueprint conditions measure exactly this.
- How to pick the OKA when anchoring is not given (implicit in p. 2-3). Our work: yes, the selector picks the blueprint when the problem is unknown, which is the case anchoring by monitor does not cover.
- "How much of operational decision-making is covered by validated, anchored OKAs?" (p. 4). Our work: partly; we can report coverage of 79 problems by 74 blueprints, in a lab setting.
- Drift detection and maintenance of OKAs over time (p. 3). Our work: no. We could mention it as future work (e.g. kernel version changes breaking tracepoint-based tools; we already saw missing lock_* tracepoints on stock kernels).
- Governance, approval gates, blast radius (p. 3). Our work: no; we diagnose, we do not act.
- Transfer across organizations (p. 4). Our work: partly, through the anonymised industry line-card case.

## How we can use it

- **Related-work sentence (draft):** Zhang et al. (2026) argue that the bottleneck for agentic AIOps is operational knowledge rather than data, and call for versioned, structured "operational knowledge artifacts" that agents execute, together with ways to validate decision procedures against traces. Our blueprints are such artifacts for kernel-level performance RCA, and we validate each blueprint's decision rule on labelled kernel traces.
- **Method to borrow:** Their OKA contract (identity/ownership, scope and preconditions, evidence and decision points, bounded actions, lifecycle metadata, p. 2) as a checklist for our blueprint schema. Our blueprint already has root cause, mechanism, signal, decision rule, procedure, evidence and limits; we could add explicit version, validation status and preconditions (e.g. required tracepoints / kernel profile). Also their "do not hallucinate confidence when the OKA is incomplete" rule matches our limits section and no-blueprint condition.
- **Compare with our results:** Not comparable numerically. They report time-to-mitigate in production (~34%, p. 3); we report diagnosis accuracy on labelled runs. We can contrast: they anchor by monitor (the alert picks the procedure), we select by evidence (a selector picks the blueprint from the trace).
- **Key difference in how knowledge is encoded:** Their OKAs/TSGs are written by SREs for recurring incidents, run over cloud tools (dashboards, queries, deployment records). Our blueprints are written and validated per problem type, each with its own kernel-trace analysis tools, and tested against ground truth. They are knowledge + executable tool, not prose only.
- **Modality:** They talk about logs, traces, metrics, tickets in general; no kernel traces. Our kernel-trace angle is a gap they do not touch.
- **Reviewer threats based on it:** (1) "Your blueprints are just TSGs/OKAs; StepFly already does executable TSGs." Answer: different signal level (kernel), validated decision rules with verdict tools, selector for unknown problems, controlled ground truth. (2) "Who maintains 74 blueprints under drift?" They name drift as the first open problem (p. 3); we should address it in threats/future work. (3) "Lab problems vs real incidents": they have production deployment; we have labelled lab runs plus one industry case.
- **Weakness or reviewer comment of ours it helps fix:** To verify against PLAN.md ids (not checked here). Supports the motivation that structured expert knowledge is what agents need, and supports our wrong/no-blueprint ablation as the answer to "what if the knowledge is wrong or missing".

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link to agentic RCA with encoded expert knowledge: our blueprints are an instance of their OKA idea, and our evaluation answers their open problem (iii), "validating decision procedures against traces" (p. 4), and their call for evaluation beyond model-centric metrics (p. 4). No link to kernel tracing: the paper never mentions kernel or OS-level traces, so our modality is a clear gap in their framing.

## To verify

- Exact StepFly result (34% median mitigation time) and its baseline/period: check Mao et al. (2025), arXiv:2510.10074.
- Whether ACM lists the page range as 1728-1732 in the official record (printed on the pages; taken from the PDF footer).
- PLAN.md reviewer-comment ids this paper helps with (not checked).

## Terms

- AIOps: using AI and machine learning to help build and run large cloud systems (monitoring, incident handling, capacity).
- Operational Knowledge Artifact (OKA): a small, owned, versioned document in semi-structured language that tells people or agents how to diagnose and act in one operational situation.
- Knowledge anchor: a standard link that binds an OKA to a system signal (such as a monitor or alert) so the right procedure is found when that signal fires.
- Troubleshooting guide (TSG): a team's written step-by-step instructions for handling a known type of incident.
- StepFly: a Microsoft framework that turns troubleshooting guides into execution graphs that an LLM agent runs.
- Execution DAG: a graph of steps with no cycles that shows which step depends on which and where the branches are.
- Monitor: an automated check on a metric or log that raises an alert when a condition is met.
- Mitigation time: the time from an incident starting (or being reported) until its impact is stopped.
- Drift: when a procedure slowly becomes wrong because the system it describes has changed.
- Blast radius: how much of the system or how many users an action can affect if it goes wrong.
- Bounded reasoning: letting the agent reason only within clear limits and escalate to a person when the written knowledge runs out.
- SRE (site reliability engineer): an engineer responsible for keeping production services running.
