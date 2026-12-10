# A Self-Defining Operator for Distributed Applications (SDO)

## Citation

- **APA:** Li, S., Anderson, T., Mahajan, R., Peter, S., & Zettlemoyer, L. (2026). A self-defining operator for distributed applications. *arXiv preprint* arXiv:2610.14547v2 [cs.DC].
- **In-text:** (Li et al., 2026)
- **PDF:** `research-docs/papers/round1/Li_2026_SelfDefiningOperator.pdf`
- **Version:** preprint (arXiv v2, dated 14 Oct 2026, p. 1). No venue is printed. Page numbers may differ in a published version.
- **Cite key:** li2026selfdefining

```bibtex
@misc{li2026selfdefining,
  author        = {Shihang Li and Thomas Anderson and Ratul Mahajan and Simon Peter and Luke Zettlemoyer},
  title         = {A Self-Defining Operator for Distributed Applications},
  year          = {2026},
  eprint        = {2610.14547},
  archivePrefix = {arXiv},
  primaryClass  = {cs.DC},
  note          = {v2, 14 Oct 2026}
}
```

Affiliation: University of Washington (p. 1). Code: https://github.com/self-defining-systems/sdo (p. 1).

## Why it matters for our paper (2–4 lines)

This is the closest published shape to our selector + blueprints. SDO has **detectors** (deterministic code that fires and names a playbook) and **playbooks** (parameterized diagnosis + repair guides with scripts, each with a "decide step"). The big difference: SDO's agent writes its own playbooks and detectors from solved incidents; our blueprints are written and checked by us on labelled data. SDO works on Kubernetes control-plane state (config faults), not on performance problems or kernel traces. Use it in related work, in the selector discussion, and expect reviewers to ask "why not let the agent author blueprints itself?"

## At a glance

| Item | Detail |
| --- | --- |
| Type | method + system (with evaluation) |
| Data source | SREGym fault-injection benchmark (90 faults), extended with fault templates and a composed incident stream (p. 7) |
| Scope (country, system, domain) | Kubernetes microservice applications; SRE incident diagnosis + mitigation + deployment from source |
| Period | Not stated |
| Sample size (N, unit) | 200-incident stream over 4 apps (§5.1); 50 train + 30 overlap + 30 no-overlap incidents (§5.3); 11 apps for deployment (§5.2) (p. 7, 10) |
| Main method | LLM agent (Claude Code + Sonnet 4.6) that distills each solved incident into a playbook + Go detector; detectors run without LLM and dispatch the agent |
| Evaluation (metric, baseline) | Time to resolution (TTR), tokens, diagnosis / mitigation / end-to-end solve rate; retrieval precision, recall, false-positive rate. Baselines: Memoryless, History-Embed, History-LLM, Playbook-Embed, Playbook-LLM |
| Main finding (one line, with number) | On recurring faults, median TTR 282 s vs 584 s for Memoryless (2.1x faster, 52% less) and 2.2M vs 5.4M tokens, with no gain in solve rate (p. 10, 11) |

## Section-by-section notes

### Abstract

- LLM SRE agents do not improve with experience; each incident starts from scratch (p. 1).
- SDO distills a solved incident into **playbooks** ("reusable diagnostic instructions") and **detectors** ("scripts that take application telemetry as input and output relevant playbook(s)") (p. 1).
- LLM is called only when a detector fires, so token cost scales with incident count, not with uptime (p. 1).
- Headline: 11 open-source microservice apps, 52% lower resolution time on recurring faults (p. 1). The 52% comes from the medians 282 s vs 584 s in §5.3 (p. 10). It is a median over 30 test incidents, not a mean over all incidents.

### 1. Introduction

- MTTR is the key metric: time from incident start until users have access again (p. 1).
- SREs get faster because they keep knowledge in runbooks, SOPs, postmortems and on-call experience (p. 1). Many root causes recur (p. 1).
- Current agents: cannot tell good state from bad, so humans must trigger them; they re-derive causes each time (p. 1).
- Key challenge: what to remember, in what form, and when it applies. The link between incidents is not visible at the symptom level: same cause can look different, and look-alike incidents can have different causes (p. 1).
- Artifacts: playbook (natural language + scripts, parameterized over roles like "affected service"), architecture summary (compact component/dependency map that rebinds roles to the real app), detector (non-LLM code that encodes "a condition under which one or more playbooks may apply" and suggests parameter values) (p. 1-2).
- SDO first writes generic health detectors (error rates on user-facing functions) at deploy time. These dispatch open-ended investigation before any fault-specific memory exists (p. 2).
- Detectors are written against a fixed API the agent cannot change; playbooks and summary are version-controlled files in the app repo (p. 2).
- Contributions: design, Kubernetes controller implementation, evaluation on SREGym extended with deploy-from-source and new incident variants (p. 2).

### 2. Requirements for Autonomous Operators

- Standard incident loop: detect, localize, root-cause, mitigate, verify (p. 2).
- Three requirements: (1) own detection, (2) accumulate knowledge across incidents, (3) make memory cheap to retrieve, because running an LLM continuously is "prohibitively expensive given how rarely faults occur" (p. 2).
- Incidents are "diverse but patterned". About 60% of high-severity incidents in one study were non-code causes (dependencies, infra, deploy, config) (p. 2, citing [22]).
- Failures are often not fail-stop and propagate across services, so the place where the symptom shows is often not the fault (p. 2).
- Google reports a good playbook lowers mean time to repair by about 3x (p. 3, citing [7]). This is a secondary claim from the SRE book, not measured here.
- Current agents are "a freshly hired on-call engineer for a single incident" (p. 3).

### 3. SDO Design

- Principle: "SDO prescribes the interface for learning, while subagents do the learning" (p. 3). SDO fixes the memory format, the interfaces, and validity checks before commit.
- Five memory artifacts: playbooks, detectors, outcome log, architecture summary, health objective (p. 4). Outcome log marks each response as success, false positive (FP) or false negative (FN) (p. 4).

**3.1 Application Deployment** (p. 4)
- Human gives a natural-language health objective. Two subagents: a deployer (writes manifests + architecture summary) and a health judge (writes programmatic health checks). They iterate until healthy.
- Each handoff starts with fresh context; continuity lives only in the summary and objectives.
- The judge's health checks are SDO's first detectors. Because a separate role writes them, "the responder cannot redefine [them] to declare premature victory" (p. 4).

**3.2 Response to New Incidents** (p. 4-5)
- Responder first scans a tiered playbook index (one line per playbook), opens guidance only if relevant, scripts only if guidance fits (p. 4).
- If no playbook fits: hypothesis loop. Form a cause from symptoms + architecture summary, predict an observable consequence, check it, confirm or eliminate (p. 4). Can spawn subagents for competing hypotheses (p. 5).
- Writes parameterized scripts during the investigation and keeps the useful ones (p. 5).
- Post-fix reflection: same responder (decisions still in context) writes a playbook and a detector, commits them. Commit gate: detector must compile against the API and each named playbook must exist (p. 5).
- Note: the gate checks only form, not whether the detector is correct.

**3.3 Fast Response to Known Incidents** (p. 5-6)
- A detector declares what cluster state it reads and which playbooks it may surface. It is a pure function over cluster state (services, pods, deployments, ConfigMaps, endpoints, events) (p. 5). Listing 1: missing-ConfigMap detector (p. 5).
- For signals not in cluster state (e.g. latency metric) a reflecting responder "may author a telemetry" feed (p. 5). This path is not evaluated anywhere in the paper.
- Detector must fire persistently across evaluations; a one-off is "a fluke" (p. 5).
- Playbook = two natural-language parts (how to decide the cause is present; how to repair) + shell scripts; uses placeholder names (p. 5).
- Before acting, the responder re-checks the playbook's assumed condition; if it does not hold, falls back to open investigation (p. 5-6). Multiple firing detectors are batched in one session (p. 6).

**3.4 Refining Memory Over Time** (p. 6)
- Too broad = fires but no playbook applied. Too narrow = playbook used but reached only by open investigation. Both are logged in an append-only outcome log; reflection tightens, splits, widens, or merges detectors (p. 6).
- Architecture summary is tagged with a git commit; diffs trigger regeneration; artifacts referring to removed/renamed entities are marked for review (p. 6).
- No pruning by disuse: rare playbooks are exactly the valuable ones (p. 6).

### 4. Implementation (p. 6)

- Agent runtime ~6,000 lines Python; monitor/detector runtime ~3,000 lines Go Kubernetes controller.
- Backends: own Pydantic AI harness, and adapter for Claude Code, Codex, OpenCode. No state carried between sessions.
- MCP servers record structured outcomes (e.g. "reached a diagnosis"). CLI checks (compile, playbook exists); commit path rejects failing changes.
- Memory is a plain file tree in git, not an embedding store, justified by agent skills [1] (p. 6).

### 5. Evaluation (p. 6-11)

Four questions: learning over time (5.1), deploy from source (5.2), memory transfer to unseen recurrences and novel faults (5.3), retrieval accuracy and cost (5.4) (p. 6-7).

- Benchmark: SREGym, 90 fault-injection problems (misconfiguration, resource constraint, dependency failure) (p. 7). Extended with fault templates (vary app, service, fault parameters like ports, env var names) and an incident stream generator that composes one or more faults, deterministic given a seed (p. 7).
- Incident experiments use 4 apps: hotelReservation, socialNetwork, fleetcast, train-ticket (Table 1, p. 7). Note: Sock Shop is only in the deployment experiment, not incident resolution.
- All agents: Claude Code + Claude Sonnet 4.6. Baselines differ only in memory and retrieval (p. 7).

**5.1 Incident Resolution Effectiveness** (p. 7-9)
- 200-incident deterministic stream replayed for each configuration (p. 7).
- TTR = from fault injection until the agent calls the benchmark's "resolved" tool (p. 7). So TTR ends on the agent's claim, not on an independent health check.
- Diagnosis success, mitigation success, end-to-end (both) (p. 7).
- Baselines: Memoryless (best SREGym baseline); History-Embed (bge-base-en-v1.5 + Qdrant, top-5 by summary similarity); History-LLM (agent reads summaries and picks; skills-style). Both can grep trajectories (p. 7).
- Results: SDO rolling TTR falls from about the baseline level to about 300 s and stays there; Memoryless and History-Embed stay flat around 600-700 s; History-LLM rises to about 1,100-1,200 s (Fig. 2, p. 8, read from the image).
- Mechanism claim: detectors reduce search, playbooks reduce resolution work (p. 8).
- Memory growth: by about incident 100 there are about 27-28 playbooks and about 20 detectors, then flat (Fig. 2 right, p. 8, read from image). "Detectors stay fewer than playbooks because they key on symptoms while playbooks key on root causes" (p. 8).
- Git history shows agents refactoring command sequences into playbook scripts, then into CLI tools with subcommands (p. 8).
- History-Embed: symptom-similar incidents outrank same-cause incidents; lower solve rate (p. 8-9).
- History-LLM: search space grows linearly; more nested agents; "anchoring effect" on an early retrieved history (p. 9).

**5.2 Deployment from Source** (p. 9)
- Remove existing Dockerfiles and k8s configs; agent must containerize, build and connect all services. Success = external app-specific load generator passes (p. 9).
- Both with and without memory deploy all 11 apps within 100 iterations. Memory cuts deployment time and tokens by 47.5% and iterations by 2.5x (p. 9).
- Biggest gains on train-ticket and socialNetwork (static languages, many services) (p. 9). Without the summary, sessions can exhaust the 200k context and compact (p. 9).
- Health-judge ablation (Table 3): single agent 4/11 pass external check (every run declared success); with judge 11/11 but 107 vs 46 min and 21.9M vs 6.2M tokens (p. 9).

**5.3 Memory Transfer** (p. 9-11)
- 50 training incidents build memory, then memory is frozen. Overlap test set (30): same templates, different parameters. No-overlap test set (30): no shared templates (p. 10).
- Overlap: median TTR 282 s vs 584 s, tokens 2.2M vs 5.4M (2.1x faster, 2.5x fewer tokens) (p. 10). 4 of 30 fall back to open diagnosis (the tail) (p. 10).
- Solve rates do not improve: overlap end-to-end 60% SDO vs 63.3% Memoryless (Table 4, p. 11).
- No-overlap: detectors surfaced playbooks in 9 of 30 novel incidents, all false positives; the agent discarded them "without being misled" (p. 10). Median tokens +17.7%, TTR similar (p. 10).
- SDO agent writes analysis scripts in 83% of incidents vs 53% for Memoryless (p. 10). Partly because the memory instructions tell it to.

**5.4 Retrieval Accuracy and Cost** (p. 11)
- Same frozen playbook corpus; compare Playbook-Embed, Playbook-LLM, SDO Detectors. Authors label which playbooks are relevant for each incident as ground truth (p. 11). Pooled precision and recall over all decisions; on no-overlap, FP = fraction of incidents where any playbook is surfaced (p. 11).
- Only the first retrieval at incident onset is scored. Later retrievals in a live run use an LLM slow path like Playbook-LLM (p. 11).
- Detectors run twice to exclude transients: 10 s delay (p. 11).

### 6. Related Work (p. 11-12)

- LLM ops agents: Stratus, RCACopilot, FLASH (follows human-written troubleshooting guides), AIOpsLab, ITBench. Evolutionary: AlphaEvolve, ADRS, Glia (p. 11).
- Self-improving agents: Voyager (executable skill library), Reflexion, ExpeL, Agent Workflow Memory; STOP, Gödel Agent, Darwin Gödel Machine. SDO is "deliberately bounded": fixed model and detector API, only operational memory changes (p. 12).
- Memory/RAG: SDO entries are "parameterized causal chains with executable scripts", not text facts (p. 12).
- Runbooks: prior systems recommend existing human guides [34, 64]; SDO writes them and "can import human runbooks as seed material" (p. 12). That import is not tested.

### 7. Conclusion (p. 12)

- Claims highest end-to-end solve rate, up to 47.5% less deployment time/tokens, recurring faults up to 2.1x faster with 2.5x fewer tokens (p. 12).
- "the right memory for SRE agents is not raw incident history, but operating procedure" (p. 12).
- No limitations or future work section.

### Appendix A. Responder Prompt (p. 15-20)

- Full responder prompt. Two phases: Resolve, then Reflect after `submit_done` (p. 15-17).
- Preflight Findings: detector id, finding, evidence, recommended playbooks; "Treat these findings as leads to verify against the live cluster, not as final conclusions" (p. 15).
- Submission: `submit_diagnosis` (many times, neutral ack, no feedback on correctness), `submit_mitigation` (once), `submit_done` (p. 16).
- Playbook writing rules (p. 17): generalize to fault class with role placeholders (`<DOWNSTREAM_DEPENDENCY>` etc.); "Stay grounded" (every step must trace to something actually observed); "Write the causal chain" from cause to symptom plus repair; include a **decide step** "the discriminating check that confirms this cause ... and distinguishes it from other causes that share the symptom"; "Localize before you verify".
- Playbook README content: root cause class and signals, disambiguation (decide step), triage, localization, verification and required evidence, mitigation (p. 17). This is almost the same list of fields as our blueprint.
- Detector calibration rules: reconcile fired detectors with confirmed causes; tighten mis-firing ones; add detectors for coverage gaps; use the outcome log for structural edits (p. 17).
- Detector style: prefer "a desired-state invariant ... over a broad runtime symptom"; never hard-code resource names; fire only on persistent conditions (p. 17).
- Prompt contains benchmark-specific hints, e.g. name Service-endpoint detectors `service-endpoints` and include selector-mismatch checks (p. 17). This is a hint tuned to SREGym faults.
- Example Go detector `service-endpoints` with `Finding{RuleID, Summary, Evidence, PrimaryResource, Playbooks, Metadata}` (p. 18-19). Recommended `.sdo/` layout: `diagnostics/detectors/<issue_class>/detector.go`, `playbooks/<issue-class>/README.md` + `scripts/diagnose.sh|mitigate.sh|verify.sh` (p. 20).

## Tables and figures explained

- **Figure 1 (p. 3, seen as image):** architecture. Agent-authored memory (arch.md, goal.md, detector sources like crashloop.go and oom_kill.go, playbooks like missing_configmap/ and low_mem_limit/, outcome log) feeds the Monitor; Monitor dispatches LLM subagents (Respond, Deploy, Reflect); subagents commit to the app repo which deploys to the cluster.
- **Table 1 (p. 7, from text):** 11 apps, 2 to 41 services. Train-ticket has 41 services. Only 4 apps are used for incidents.
- **Figure 2 (p. 8, seen):** rolling mean (window 30) of TTR and tokens over 200 incidents. SDO drops from about 900 s to about 300 s within the first ~50 incidents; Memoryless and History-Embed stay around 600-700 s; History-LLM climbs to about 1,200 s. Tokens: SDO goes to about 1M, Memoryless and Embed about 3M, History-LLM about 6-7M. Meaning: memory as raw history does not help and can hurt; memory as procedure plus detectors roughly halves time. Right panel: playbooks ~28, detectors ~20 by incident ~100, then flat. So most of the learning happens early; the later 100 incidents are mostly recurrences. One run per configuration, no error bands.
- **Figure 3 (p. 8, seen):** CDFs over the 200 incidents. SDO curve is left of all others for both time and tokens; History-LLM is far right. Long tails reach about 3,000 s and 20M tokens for all.
- **Table 2 (p. 8):** end-to-end solve rate SDO 65.4%, Memoryless 62.7%, History-Embed 59.4%, History-LLM 31.8%. SDO vs Memoryless is +2.7 points end-to-end, about 5 incidents out of 200. No test or repeat, so this is likely within noise. The real effect is speed and cost, not accuracy. History-LLM at 31.8% is a big drop that the authors explain by anchoring (p. 9).
- **Table 3 (p. 9):** health-judge ablation. 4/11 vs 11/11 externally valid deployments. The cost of correctness is large: 2.3x time and 3.5x tokens. Shows self-reported success is unreliable; an independent checker matters.
- **Figure 4 (p. 10, seen):** per-app deployment time (bar labels = iteration count) and tokens, without vs with memory. Train-ticket: about 245 min / 48 iterations / 56.7M tokens vs about 90 min / 19 iterations / 20.4M tokens. socialNetwork 36 vs 14 iterations, 30.8M vs 11.7M tokens. Smallest gains on fleetcast (9 vs 8 iterations). Note "without memory" here means without the architecture summary; both use the judge.
- **Figure 5 (p. 10, seen):** CDFs on the frozen-memory test sets. (a) overlap: SDO clearly left of Memoryless in both time and tokens until about 90%; then tails meet. (b) no-overlap: curves nearly on top of each other; SDO tokens slightly right in the middle (the +17.7% median).
- **Table 4 (p. 11):** overlap: Memoryless 70 / 73.3 / 63.3%, SDO 66.7 / 73.3 / 60% (diagnosis / mitigation / end-to-end). No-overlap: Memoryless 63.3 / 76.7 / 56.7%, SDO 60 / 73.3 / 56.7%. With 30 incidents, one incident = 3.3 points. So SDO is equal or one incident worse everywhere. Memory makes the agent faster, not more correct. In the overlap case, where a correct playbook exists, diagnosis does not go up. This is a striking result the authors explain only by multi-fault incidents (p. 10).
- **Table 5 (p. 11):** retrieval at incident onset. Playbook-Embed P 0.08 / R 0.40 / FP 1.00, 64.4 s, 62k tokens. Playbook-LLM P 0.53 / R 0.77 / FP 0.17, 483.4 s, 148k tokens. Detectors P 0.48 / R 0.73 / FP 0.30, 10.8 s, 0 tokens. Meaning: detectors are almost as good as an LLM router at about 1/45 of the time and zero tokens. But absolute precision is low: about half of surfaced playbooks are wrong, and about a quarter of relevant playbooks are missed. On novel faults, 30% of incidents get at least one wrong playbook. Embedding retrieval is close to useless because generic playbook text does not match concrete symptoms.

## Key findings to cite (with page numbers)

- Recurring faults (frozen memory, 30 incidents): median TTR 282 s vs 584 s, tokens 2.2M vs 5.4M; 2.1x faster, 2.5x fewer tokens (p. 10).
- Solve rates do not improve with memory: overlap end-to-end 60% SDO vs 63.3% Memoryless (p. 11).
- Over the 200-incident stream, end-to-end solve 65.4% SDO vs 62.7% Memoryless, 59.4% History-Embed, 31.8% History-LLM (p. 8).
- Novel faults: detectors surface a playbook in 9 of 30 incidents, all false positives, with no accuracy loss and +17.7% median tokens (p. 10).
- Detector retrieval: precision 0.48, recall 0.73, FP rate 0.30, 10.8 s, 0 tokens vs LLM retrieval 0.53 / 0.77 / 0.17, 483.4 s, 148k tokens (p. 11).
- Embedding retrieval of playbooks: precision 0.08, FP rate 1.00 (p. 11).
- Deployment memory (architecture summary) cuts deployment time and tokens 47.5% and iterations 2.5x (p. 9).
- Without an independent health judge only 4/11 deployments truly work although all declared success (p. 9).
- Memory grows to about 28 playbooks and about 20 detectors (Fig. 2, p. 8).

## Quotable sentences

> "SDO prescribes the interface for learning, while subagents do the learning." (p. 3)

> "Detectors stay fewer than playbooks because they key on symptoms while playbooks key on root causes, and distinct root causes can manifest the same symptoms." (p. 8)

> "Retrieval cannot separate these candidates on symptoms alone; discriminating among them is the diagnostic work SDO leaves to the responder" (p. 11)

> "the right memory for SRE agents is not raw incident history, but operating procedure" (p. 12)

> "Because a symptom does not determine a single cause, include a decide step: the discriminating check that confirms this cause is the one present and distinguishes it from other causes that share the symptom." (p. 17)

> "Prefer omitting a speculative item over including an ungrounded one: a shorter grounded playbook routes correctly, while a longer hallucinated one misleads future retrieval and compounds as playbooks are merged." (p. 17)

## Methodology weaknesses and things glossed over

- **One run per configuration, one model, one seed.** No repeats, no confidence intervals, no significance tests. Solve-rate gaps of 2-3 points (one incident in 30, five in 200) are presented as SDO having "the highest end-to-end incident solve rate" (p. 12). That claim is not supported.
- **Memory does not raise accuracy.** In Table 4, SDO is equal or lower than Memoryless on every rate (p. 11). The headline is speed and cost only. The abstract does not say this.
- **Recurrence is synthetic and close.** Overlap test incidents come from the same templates as training, with different parameters (p. 10). This is close to template leakage: the playbook was written for the same injected fault code. Real recurrences in production are messier. Our own reviewer risk is the same (blueprints per known problem family).
- **Fault types favour state-based detectors.** SREGym faults are mostly config, resource limit and dependency faults that leave a footprint in Kubernetes desired state (missing ConfigMap, wrong port, selector mismatch). Detectors are pure functions over k8s objects (p. 5). Performance faults that show only in timing (CPU contention, lock waits, I/O latency) are not tested. The "telemetry" extension (p. 5) is never evaluated.
- **TTR ends on the agent's own claim** (a tool call) (p. 7), while the deployment section shows that agents' self-declared success is often wrong (Table 3, p. 9).
- **Ground truth for retrieval is author-labelled** ("we label the playbooks relevant to each incident", p. 11). No second labeler or agreement.
- **Retrieval scored only at onset** (p. 11); later LLM retrievals in live runs are not scored.
- **Cost of authoring memory is not separated.** Unclear if reflection tokens are inside the per-incident token counts. No dollar costs.
- **Weak History-LLM baseline?** 31.8% end-to-end is half of Memoryless (p. 8). It may reflect a poor prompt setup rather than the idea of LLM retrieval.
- **Benchmark-specific prompt hints** (e.g. naming and selector-mismatch advice for Service endpoint incidents, p. 17) look tuned to SREGym. This can inflate results.
- **No human runbook comparison.** Claim that SDO can import human runbooks (p. 12) is not tested; no comparison of agent-written vs expert-written playbooks.
- **Correctness of learned memory is not audited.** The commit gate only checks that detectors compile and playbooks exist (p. 5). We are not told how many playbooks are wrong or how many detectors were later revised.
- **No limitations section.**

## Open questions the paper leaves

- Do agent-authored playbooks match expert-written ones in quality? Could our hand-written blueprints act as an upper bound or a seed? Our work could answer this: run an SDO-style "reflect" step on our runs and compare to our blueprints.
- Do detectors work when the signal is in kernel traces or latency, not in k8s state? Our tools with verdict lines are effectively detectors over LTTng traces, so we could show this.
- Why does a correct playbook not raise diagnosis accuracy? Our correct / wrong / no blueprint conditions measure exactly this effect on accuracy.
- How does accuracy change with false-positive playbooks on harder, ambiguous faults? Their 9/30 no-overlap result says "not misled"; our wrong-blueprint condition can test this more strongly.
- How does the method scale beyond ~28 playbooks? We have 74 blueprints, which is a bigger routing problem.
- Does the approach generalize across models? Only Sonnet 4.6 tested.

## How we can use it

- **Related-work sentence (draft):** "Li et al. (2026) let an LLM operator distill each resolved Kubernetes incident into a parameterized playbook and a deterministic detector that later routes recurring incidents to it, cutting median resolution time by about half on recurring configuration faults without raising solve rates. Our blueprints share this shape, but they are written and validated on labelled kernel-trace runs and target performance problems that leave no footprint in orchestrator state."
- **Precise comparison with our selector + blueprints:**

| Aspect | SDO | Ours |
| --- | --- | --- |
| Who writes the knowledge | The agent, in a reflect step after one solved incident (p. 5, 17) | Us, evidence-first on labelled runs, then tested |
| Knowledge unit | Playbook README (cause class, signals, decide step, triage, localization, verification, mitigation) + bash scripts (p. 17) | Blueprint (root cause, mechanism, signal, decision rule as tool with verdict line, procedure, evidence, limits) + trace-analysis tools |
| Routing | Detectors: Go pure functions over k8s snapshots, run every interval with no LLM, persistent-firing gate (p. 5, 11) | Selector picks a blueprint when the problem is unknown |
| Discriminating check | "Decide step" in playbook, run by the LLM (p. 17) | Decision rule implemented as a tool with a verdict line |
| Data | Kubernetes API state, kubectl, logs, source + manifests (p. 5, 15) | LTTng kernel traces (plus app data) |
| Faults | SREGym config / resource / dependency faults, composed (p. 7) | 79 performance problems, 1079 labelled runs |
| Task | Diagnose + mitigate + deploy | Diagnose (RCA) |
| Held-out test | 50 train / 30 overlap / 30 no-overlap, memory frozen (p. 10) | Frozen dev/test protocol with held-out test set |
| Baselines | Memoryless, History-Embed/LLM, Playbook-Embed/LLM | No blueprint, wrong blueprint, correct blueprint, tools-only, selector |
| Repeats / stats | None | (ours should have repeats; make it explicit) |
| Industry case | None | Anonymised line-card traces |

- **Method to borrow:**
  - Their retrieval evaluation (Table 5): pooled precision, recall, and FP rate on a no-overlap set, plus time and tokens per routing mechanism. We can report our selector the same way, including an "out-of-library problem" set where no blueprint applies.
  - Compare our selector against an embedding baseline and an LLM-reads-index baseline; their result (embedding P 0.08) predicts we will win clearly.
  - The no-overlap / frozen-memory design is a clean way to show "wrong blueprint does not mislead" or "does mislead".
  - Their playbook writing rules ("stay grounded", decide step, localize before verify) match our evidence-first rule; we can cite them as independent support.
  - Independent judge separate from the solver (Table 3) supports keeping our scorer separate from the agent.
- **Compare with our results:** They see speed gains with no accuracy gain from correct playbooks. If our correct-blueprint condition raises accuracy, that is a real difference worth stating: for performance faults in kernel traces the knowledge changes what the agent finds, not only how fast. Their wrong-playbook result (no harm in 9/30) is a direct comparison point for our wrong-blueprint condition.
- **Reviewer threats against us based on it:**
  - "Why hand-write 74 blueprints when an agent can distill them?" We need an answer: kernel-trace performance faults need validated decision rules; an agent reflecting on one incident cannot check false-alarm rates across runs. An ablation with agent-written blueprints would close this.
  - "Recurring faults from the same injection recipe are an easy test" applies to us too. Our held-out test set should vary parameters, apps, and environments, and include problems outside the blueprint library.
  - "Do you report repeats and significance?" They do not; we should, and can point to that.
  - "Routing cost": they route with 0 tokens. If our selector uses an LLM, report its tokens and time and justify it (e.g. trace signals are not simple invariants).
- **Weakness or reviewer comment of ours it helps fix:** To verify against PLAN.md ids (not checked here).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Strong link to agentic RCA and knowledge encoding (playbooks ~ blueprints, detectors ~ selector + verdict tools). Weak link to performance analysis: faults are mostly configuration and dependency faults visible in Kubernetes object state. No kernel tracing, no distributed traces, no metric-based detectors are evaluated. Our work fills the gap they leave: detectors and playbooks for performance problems where the evidence lives in kernel traces.

## To verify

- Publication venue (only arXiv v2 seen).
- Whether reflection/authoring tokens are counted inside the per-incident token totals in §5.1 and §5.3 (paper does not say).
- Fig. 2 and Fig. 4 values quoted here as "about" are read from the plots, not printed numbers (except bar labels in Fig. 4).
- PLAN.md reviewer ids that this paper addresses.

## Terms

- SRE (site reliability engineer): an engineer who keeps production services up and fixes incidents.
- MTTR / TTR (mean time to resolution / time to resolution): how long it takes from the start of an incident until service is restored.
- Playbook (runbook): a written step-by-step guide for diagnosing and fixing a known kind of problem.
- Detector (in SDO): small deterministic code that checks system state on a schedule and, when a condition holds, names the playbooks that may apply.
- Decide step: the one check in a playbook that tells this root cause apart from other causes with the same symptom.
- Architecture summary: a short description of an application's services and dependencies that lets a generic playbook be mapped onto the real system.
- Outcome log: an append-only record of which detectors fired and which playbooks helped in each incident, used to fix noisy or missing detectors.
- Kubernetes ConfigMap: a Kubernetes object that holds configuration values that pods read at start-up.
- SREGym: a benchmark of fault-injection scenarios on Kubernetes microservice apps for testing SRE agents.
- Health judge: a separate agent role that writes and runs the checks that decide whether the application is truly healthy.
- Embedding retrieval: finding documents by comparing vector representations of their text, which matches by wording, not by cause.
- CDF (cumulative distribution function) plot: a curve showing what fraction of cases finished at or below each value; a curve further left means faster or cheaper.
- Pooled precision/recall: precision and recall computed after adding up all true positives, false positives and false negatives over all incidents.
- MCP (Model Context Protocol): a standard way for an LLM agent to call external tools and servers.
