# DrP: Meta's Efficient Investigations Platform at Scale

## Citation

- **APA:** Somani, S., Talwar, V., Parikh, M., Hernandez, E., Wang, J., Shah, S., Gandhi, C., Sundarajan, S., Sharma, N., Kamath, S., Gupta, N., Renard, B., Yahalom, O., & Davis, C. (2025). DrP: Meta's efficient investigations platform at scale. *arXiv preprint* arXiv:2512.04250v1 [cs.SE].
- **In-text:** (Somani et al., 2025)
- **PDF:** `research-docs/papers/round1/Somani_2025_DrP.pdf`
- **Version:** Preprint (arXiv v1, 3 Dec 2025, p. 1). No venue is printed on the PDF. The acknowledgments thank "anonymous reviewers" (p. 19), so a published version may exist; page numbers may then differ. To verify.
- **Cite key:** somani2025drp

```bibtex
@misc{somani2025drp,
  author  = {Somani, Shubham and Talwar, Vanish and Parikh, Madhura and Hernandez, Eduardo and Wang, Jimmy and Shah, Shreya and Gandhi, Chinmay and Sundarajan, Sanjay and Sharma, Neeru and Kamath, Srikanth and Gupta, Nitin and Renard, Benjamin and Yahalom, Ohad and Davis, Chris},
  title   = {DrP: Meta's Efficient Investigations Platform at Scale},
  year    = {2025},
  eprint  = {2512.04250},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {arXiv preprint v1; published venue to verify}
}
```

## Why it matters for our paper (2–4 lines)

This is the strongest industry evidence that per-problem, coded investigation procedures work at scale: Meta runs 2000+ "analyzers" (coded playbooks) for 300+ teams, 50K runs a day, for 5 years (p. 1, p. 11). It supports the core idea of our blueprints (expert knowledge written as a procedure with code tools) in the intro and related work. It also shows the gap we fill: DrP analyzers are pure code with no LLM, the choice of analyzer is fixed by the alert config (no selector), and there is no accuracy evaluation against ground truth. We can use it in intro, related work and discussion.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Industry system / experience paper (tool) |
| Data source | Meta production: analyzer run logs, post-mortem incident records, developer and on-call surveys |
| Scope (country, system, domain) | Meta internal; services, core infra, AI/ML, hardware, mobile, data (p. 1, p. 13) |
| Period | 5 years in production (p. 1); MTTR study "over a year" (p. 13) |
| Sample size (N, unit) | 2000+ analyzers, 300+ teams, 1.5M runs per 30 days, 250K alerts per 30 days (p. 12, Table 1); "thousands of incidents" (p. 13, no exact count); 8 teams in Table 3 (p. 14) |
| Main method | SDK (Python, PHP) to write investigation playbooks as code, run by a queue-based backend, triggered from alerts, with backtesting and canary testing |
| Evaluation (metric, baseline) | MTTR of incidents with DrP vs without DrP (quasi-experiment, no randomisation); before/after per team; step counts in a "simulated" experiment; surveys; backend availability and overhead |
| Main finding (one line, with number) | Average MTTR 20% lower with DrP, 50-80% for teams with 10+ analyzers (p. 13); backend 99.98% available (p. 12) |

## Section-by-section notes

### Abstract

- Problem: on-call investigations are manual or use ad-hoc scripts. This makes MTTR long and causes "on-call toil" (p. 1).
- DrP has four parts: an SDK to write playbooks as code ("analyzers"), a backend to run them, plug-ins into alert and incident tools, and a post-processing system that can take actions such as mitigation (p. 1).
- Scale: 300+ teams, 2000+ analyzers, 5 years in production, 50K automated analyses per day (p. 1).
- Claim: average MTTR down 20%, over 80% for some teams (p. 1).

### 1. Introduction

- Operations has three steps: alerting, investigation (triage and mitigation), and deep root cause analysis. The authors say the middle step "has largely been ignored" (p. 1-2).
- Current practice relies on "outdated playbooks in wiki pages" (p. 2). Steps are repeated across incidents and error prone.
- Figure 1 (p. 2): a heatmap of "manual steps" as queries (1-20) times data sources (1-5). It is an illustration, not measured data.
- Two target measures: MTTR (time to triage and mitigate) and on-call toil (hours on-calls spend) (p. 2).
- Approach: "codify the manual playbooks and tribal knowledge" (p. 2). The SDK gives helper libraries for data access and isolation analysis (time-series correlation, event correlation, dimension analysis).
- When an alert fires, "the appropriate analyzer is automatically executed" (p. 2). So the mapping alert to analyzer is configured ahead of time, not inferred.
- Three challenges named: (1) dependencies between services, solved by analyzer chaining; (2) analyzers change all the time, so the runtime loads new ones without restart, plus a custom CI/CD; (3) testing is hard because "there is usually no good way to record past incidents" and unit tests cannot cover all paths. Their answer is backtesting on inputs from past analyzer runs, plus canary deploys (p. 2-3).
- Contributions: the framework, the integrations, and 5 years of production experience (p. 3).

### 2. Motivation & Use cases

- 2.1 Examples (p. 3-4): services debugging (error rate alert; check region, cluster, endpoint, dependency, network, hardware, client), ML debugging (model, data/feature, or platform issue; Figure 2 tree), mobile app debugging (update, backend change, OS, device, third-party library).
- Figure 2 (p. 4): a decision tree for ML prediction anomalies with three branches (Model, Data, Platform) and an "Unknown unknowns" box. This is the kind of tree an analyzer encodes.
- 2.2 Challenges (p. 4): time-consuming manual steps; outdated or incomplete wiki playbooks; too few experts (SMEs) as bottlenecks; on-call burnout; scripts and notebooks that fail for multi-domain systems and have no upkeep process.

### 3. DrP Overview

- Four open questions: easy authoring and testing; high-quality analysis that builds trust; generalising across use cases; scaling execution (p. 5).
- How an analyzer is written (p. 5): teams "first enumerate their investigation steps", generate a template analyzer from a bootstrap tool, then "iteratively code in their investigation decision tree". They go through many "code, build, and render" cycles. A VS Code extension shows results live (WYSIWYG).
- Analysis can be rule based, statistical, or ML; teams can plug in their own libraries (p. 5).
- Testing: unit tests, backtesting against past incidents, canary testing (p. 5).
- After code review, analyzers are packaged into binaries and used from dashboards, CLIs, alerts, incident tools; they can auto-trigger on alerts (p. 5).
- Backend: queue plus worker pool, async results, timeouts. A "DrP Insights" system periodically ranks top alert causes across outputs (p. 5).
- Figure 3 (p. 6): authoring flow: onboarding, bootstrap, update/build/test loop, code review, per-group CI/CD build, backend picks up latest binary, use in production.

### 4. DrP SDK

- 4.1 Authoring APIs (p. 6-7):
  - `Context` class: key-value store of investigation inputs (alert ID, service name, threshold violations, where metrics/logs/traces live). Inputs are type-checked. Analyzers can add inferred values during the run.
  - Declarative, typed query APIs for time-series DBs, analytical DBs, warehouses, log DBs. Benefit: no hard-coded SQL, and queries can be reused (Figure 4, p. 7 shows a short typed call vs a raw SQL string).
  - `Findings` class: structured output, plain text or machine-readable (Thrift), with evidence and UI metadata (p. 6). This is the analyzer's "verdict" format.
  - Post-processor APIs: create tasks, annotate alerts, open PRs; can drive auto-triage or auto-mitigation (p. 6-7).
- 4.2 Analyzer Chaining (p. 7): analyzers call other analyzers in a sequence or DAG, e.g., the analyzer of a dependent service. Features: pass context with temporary overrides; parse the callee's `Findings`; lazy import. Works across PHP and Python. Figure 5 (p. 8): a root analyzer calls sub-analyzers 1..n and collates results.
- 4.3 Analysis libraries (p. 7-8): fast dimensional analysis [34], anomaly detection [52], event isolation [36], time-series correlation. A pre-aggregation layer "can reduce dataset size by up to 500X" (p. 8). Event isolation uses ML ranking models (text matching, time correlation with alert, on-call context) to rank thousands of code and config changes by confidence, with explanations (p. 8). No accuracy number is given for this ranker.
- 4.4 Backtesting (p. 8): unit tests with mocks missed coverage; manual CLI integration tests were "hard to enforce". Backtesting keeps inputs and outputs of past analyses and reruns the modified analyzer on them (default 30 days). It "filter[s] out non-logic errors" and blocks the PR until errors are fixed. Important: from the text, it checks that the analyzer runs without code errors on past inputs. It does not say it checks the findings are correct against a known root cause. Claim "greatly improved analyzer quality" has no number.

### 5. DrP Backend

- Async lifecycle (p. 9): request to endpoint, into a request queue, a worker dequeues it, an executor runs the analyzer as a CLI in a sandbox, user polls `peekDiagnoseStatus` for findings or error.
- 5.1 Scalable execution (p. 9-10): MySQL-backed queue (request ID, timestamp, analyzer ID, context, status). Executors on a reserved machine pool. Allow-listed analyzers run as server libraries, others as subprocesses; PHP through RPC to another tier. Timeouts and limited retries.
- Analyzer groups (p. 10): one binary per group of related analyzers, to avoid huge binaries and "noisy neighbor" failures. Groups are fetched on demand. A study found "85 percent of the backend traffic comes from 10 percent of the top used analyzers" (p. 10); those are preloaded, others lazy loaded. Results and inputs stored in MySQL; errors logged to an analytical DB, owners alerted on failures (p. 10).
- 5.2 Builds and CD (p. 10): each analyzer is assigned to a group; per-group builds; canary runs "a sample of production traffic" on a canary tier and halts on errors.
- 5.3 Post-processing tier (p. 10): separate queue. Stateful post-processors are not retried (idempotency); stateless ones can be.

### 6. Integrations & Extensions

- Alerts (p. 10-11): users specify which analyzer runs when an alert fires. Alert metadata becomes analyzer input. Alert to findings "typically takes a few minutes" (p. 10-11). This is how an analyzer is "chosen": a static, human-configured link from alert to analyzer.
- Dashboards: UI widget and standalone UI (p. 11).
- SLO tool (p. 11): on SLO violation, an analyzer runs and annotates the alert with a cause from "predefined categories, eg. NETWORK, CLIENT, SERVER". Annotations are aggregated daily to rank top causes. This is a coarse classification output.
- Parallel DAG execution through an in-house workflow system for long analyzers (p. 11).
- CLI, and DrP as a library (p. 11).

### 7. Evaluation

- 7.1 Adoption and scalability (p. 11-12): 2X growth in analyzers in the past year; 2000+ analyzers, 300+ teams; 1.5M runs per 30 days (about 50K per day); 250K alerts per 30 days; 450 unique CLI/UI users per week; 1.5K UI sessions per week. Backend availability over 99.9%, errors mostly from load shedding (Table 2). p99 overhead in Figure 12.
- 7.2 MTTR (p. 11-14):
  - 7.2.1 Design (p. 13): quasi-experiment, DrP vs non-DrP incidents. Only incidents with post-mortems are used. MTTR = resolution minus detection timestamp, reviewed by post-mortem committees. The authors call the design "methodologically sound" and claim the control group controls "for team-specific factors". This is not true: teams chose to adopt DrP, so the groups differ.
  - 7.2.2 Global study (p. 13): all Meta incidents for over a year; incomplete ones dropped; split by whether DrP was used. "Overall, the average MTTR improvement over the period of study was 20%."
  - 7.2.3 Adoption depth (p. 13): teams with at least 10 analyzers got "50% to 80%" reduction; teams with fewer than 5 analyzers got "10-15%". The text says Table 3 shows this, but Table 3 has no team with fewer than 5 analyzers.
  - 7.2.4 Team before/after (p. 13-14): onboarding midpoints found from interaction data and deployment timelines; MTTR in "equivalent periods" before and after. They claim this "strengthens our causal inference".
  - 7.2.5 Threats (p. 14): they admit no randomisation. Their defences: all post-mortem incidents included; multi-year replication; reviewed timestamps; large control population. Not discussed: self-selection of teams, regression to the mean, other tools adopted at the same time, and whether "used DrP" was recorded reliably.
- 7.3 Authoring experience (p. 14-15): simple to medium analyzers "within a day", complex ones "few days"; "a few months" to cover all of a team's workflows. Chaining cuts LOC about 3 times for 2 service debugging analyzers (Figure 9; the figure actually shows a larger cut, see below). Power users report "5-10x faster developer experience". "More than 21 percent of analyzers" use chaining. p99 deployment time 12 hours (Figure 11). p99 execution overhead about 20 s (Figure 12). Developer satisfaction "greater than 4.0/5.0"; "roughly 80 percent users satisfied" (Figure 10).
- 7.4 On-call experience (p. 15-17): a "simulated experiment" with three scenarios: simple (service errors in a window), medium (container failures in shared pools), complex (feature issues for ML models). Measure: number of steps, manual (using the recommended playbook) vs DrP. With DrP the on-call does "one step - consume the automated results from the alert page". Gain grows "from 4X to 20X" with complexity (p. 16). Surveys above 4.0/5; "more than 80 percent developers report reduction in MTTR" (Figure 14, p. 17).

### 8. User Studies

Four short case studies, no method details (p. 17):
- Platform A (campaign management): time to root cause from "hours to minutes for 92 percent" of service events.
- Service B: automated outage investigation and recommended traffic reroute "in under a minute"; prevents "25,000 failed requests monthly".
- Platform C (ML robustness): P50 time to isolate a bad prediction model from 3 hours to 30 minutes.
- Tool D (ML workflow tool): about 2,000 automated analyses a day.

### 9. Lessons Learned

- Community-based: the DrP team first built analyzers for common cases (services infra, hardware), then let teams write their own (p. 17).
- Meet users where they are: analyzer writing is not most engineers' main job, so it must be fast and simple; multi-language SDK (p. 17).
- Integrate into alerting early (p. 17).
- Assist vs full automation (p. 17-18): they started aiming for full automation and pivoted to "an assistive approach". Reasons: analyzers are hard to keep up to date as systems change; statistical/ML analysis gives false positives and negatives; engineers do not always trust full automation.
- Data is everything: poor data quality and missing structured metadata (service dependencies, data lineage) block correlation (p. 18).
- Analyzer quality and maintenance need "continuous investment"; for simple repetitive cases a dashboard may be better (p. 18).
- "Do not over-index on AI based systems for diagnosis": rule-based analyzers built from community expertise, "augmented with AI", work better than pure ML (p. 18).

### 10. Related Work

- Industry tools (PagerDuty, Splunk, New Relic, Datadog Watchdog, Honeycomb, Shoreline, Dynatrace) focus on workflow automation or dashboards, not investigations (p. 18). Chat copilots fetch data but "fall short of complex data analysis" (p. 18).
- Cloud monitoring (CloudWatch, Azure, GCP) and Netflix Winston/Bolt lack a structured SDK (p. 18).
- Academic anomaly detection, event-time-series correlation, config change analysis can be plugged in as libraries (p. 18).
- LLMs: RCACopilot [17] matches incidents to "predefined incident handlers based on the alert type" and uses an LLM to predict a root-cause category. "DrP's analyzers are similar to incident handlers" but more general (p. 19). LLM libraries are "ongoing work" (p. 19).
- Domain-specific diagnosis: Fay (kernel-to-cluster tracing [22]), ExChain, SnailTrail, Griffon, PerfDebug. DrP is "complementary" and could host them as libraries (p. 19).

### 11. Conclusion & Future Work

- Restates the four parts and 5 years of use (p. 19). Future: "Generative AI-based analysis" to make investigation more powerful and "reduce user onboarding costs" (p. 19).

### Acknowledgments and References

- References [1]-[60] (p. 19-23). Useful ones for us: [17] RCACopilot (EuroSys 2024), [43] Roy et al. LLM agents for RCA (FSE Companion 2024), [14] Ahmed et al. ICSE 2023, [22] Fay, [34] fast dimensional analysis (Meta), [36] event and time-series correlation.

## Tables and figures explained

All figures and tables were viewed as page images.

- **Figure 1 (p. 2), manual steps heatmap.** Queries (1-20) times data sources (1-5), colour = steps. It is a drawn model (steps grow with queries), not measured data.
- **Figure 2 (p. 4), ML debugging tree.** Shows the kind of decision tree an analyzer codes: anomaly splits into model, data, platform issues, each with 5-6 leaf causes, plus "unknown unknowns".
- **Figure 3 (p. 6), authoring flow.** Shows the write-test-review-build-deploy loop. Note there is no "evaluate correctness on labelled incidents" step.
- **Figure 4 (p. 7), typed query API vs raw SQL.** About the same length; the gain is type checking and reuse, not fewer lines.
- **Figures 5 and 6 (p. 8, p. 9).** Chaining (root analyzer calls sub-analyzers) and backend architecture (API tier, analysis queue, execution tier, analysis DB, post-process queue, data sources DS1..DS3).
- **Table 1 (p. 12).** Adoption counts (see At a glance). These measure use, not correctness.
- **Table 2 (p. 12), availability over 30 days.** Async: 1,464,832 success, 228 errors, 99.98%. Sync: 54,180 success, 11 errors, 99.97%. My arithmetic agrees (99.984%, 99.980%). This is backend uptime, not whether the analysis was right.
- **Figure 7 (p. 12), analyzer growth.** Python analyzers grow slowly, from about 960 to about 1,170. PHP analyzers grow fast, from about 210 to about 900. The x-axis is "Time (in months)" with no dates. The sum is about 2,070, matching "2000+". The "2X growth in the past year" fits PHP only, not the total; the time span is not shown.
- **Figure 8 (p. 12), MTTR DrP vs not.** Y-axis MTTR in hours. Non-DrP rises from about 13 h to about 15-16 h. DrP stays about 8-10 h, with dips to about 5 h at the end. The gap looks like 35-45%, larger than the stated 20% average. The x-axis has no labels and the smoothing window is not given. So I cannot tell how "20%" was computed from this plot. Also both lines are on very different scales from Table 3 (hundreds of hours), so the incident sets or MTTR definitions likely differ.
- **Table 3 (p. 14), before/after per team.** Eight teams, 12 to 136 analyzers. Before MTTR 44 h to 772 h; after 28 h to 267 h. Stated improvements 7.35% to 84.31%. My check of the arithmetic: Teams 1-6 match. **Team 7 is wrong:** (44.32 - 28.4) / 44.32 = 35.9%, not the printed 56.1%. Team 8: computed 6.7% vs printed 7.35% (small gap). Team 8 has 12 analyzers but only about 7% gain, which goes against the claim that 10+ analyzers "consistently achieved" 50-80% (p. 13). The text's "fewer than 5 analyzers, 10-15%" group is not in the table at all. Eight hand-picked teams; how they were chosen is not said. Before MTTRs of 300-770 h (2-4 weeks) mean "resolution" here is probably closing a long incident, not mitigation.
- **Figure 9 (p. 15), LOC with and without chaining.** Two analyzers. Without chaining about 4,500 and 8,100 LOC; with chaining about 400 LOC each. That is about 11x and 20x fewer lines, not the "3 times" in the text (p. 14). Either way, n = 2 and "without chaining" probably counts the reused callee code, so it measures reuse, not authoring effort.
- **Figure 10 (p. 15), authoring satisfaction.** Very satisfied 36.8%, satisfied 42.1%, neutral 5.3%, very dissatisfied 5.3%, N/A 10.5%. Satisfied total 78.9% ("roughly 80 percent"). The percentages are multiples of 5.26%, which suggests only about 19 respondents. Sample size is not given.
- **Figure 11 (p. 15), p99 deployment time.** Sawtooth line between about 10K and 50K over 1-19 October, with a flat line near 85K (probably a threshold). The y-axis unit is not labelled. If seconds, 43K s = 12 h, consistent with the caption. The sawtooth suggests a daily or periodic release train.
- **Figure 12 (p. 16), p99 execution overhead.** Mostly near 1-5 s, threshold line at 20 s ("SLO (<=20)"), a few spikes to about 25-30 s. The tooltip shows a sample value of 1.85. So typical p99 overhead is a few seconds; "about 20 seconds" is the SLO, not the typical value.
- **Figure 13 (p. 16), manual vs DrP steps.** Manual steps rise linearly from about 5 to about 81 as "Queries x Datasources" goes from 1 to 20. DrP is always 1. This is a computed model, not a measurement of the three named scenarios: the text says three scenarios but the plot has 20 x-values on a smooth line. "4X to 20X" (p. 16) is not directly readable from it (the plot goes to about 80X). Counting "1 step: read the alert page" ignores time spent checking the result.
- **Figure 14 (p. 16), how often DrP reduces MTTR (survey).** Always 5.9%, often 35.3%, sometimes 47.1%, rarely 5.9%, never 5.9%. "More than 80 percent report reduction" (p. 17) only holds if "sometimes" is counted (5.9 + 35.3 + 47.1 = 88.3%). "Often or always" is 41.2%. Percent steps of 5.88% suggest about 17 respondents.

## Key findings to cite (with page numbers)

- 2000+ analyzers, 300+ teams, 5 years in production, about 50K automated analyses per day (p. 1, p. 11, Table 1 p. 12).
- 1.5M analyzer runs and 250K alerts processed per 30 days (Table 1, p. 12).
- Average MTTR improvement 20% for incidents using DrP vs not, over a year of post-mortem incidents (p. 13).
- Teams with 10+ analyzers: 50-80% MTTR reduction; fewer than 5: 10-15% (p. 13).
- Backend availability 99.98% async, 99.97% sync over 30 days (Table 2, p. 12).
- 85% of backend traffic comes from 10% of analyzers (p. 10).
- Simple to medium analyzers written within a day; full team coverage takes a few months (p. 14).
- More than 21% of analyzers use chaining (p. 14).
- p99 deployment time 12 h; p99 overhead about 20 s (p. 14-15).
- Pivot from full automation to assistive mode, due to staleness, false positives/negatives, and trust (p. 17-18).
- Rule-based analyzers from community expertise, augmented with AI, beat pure ML (p. 18).

## Quotable sentences

> "Our overall approach is to codify the manual playbooks and tribal knowledge prevalent in organizations." (p. 2)

> "Current approaches to do such investigations are largely manual and rely on outdated playbooks in wiki pages." (p. 2)

> "providing a testing framework for analyzers is extremely hard since there is usually no good way to record past incidents." (p. 3)

> "Typically, teams would first enumerate their investigation steps, then utilize the DrP SDK and bootstrap utilies to create a template analyzer, thereafter they would iteratively code in their investigation decision tree into the analyzer" (p. 5)

> "with evolving systems, it is difficult to keep analyzers up-to-date. Second, statistical and machine learning analysis have limitations and do result in false positives and negatives." (p. 17-18)

> "building analyzers with a combination of rule based suggestions based on community expertise augmented with AI is a better approach." (p. 18)

> "DrP's analyzers are similar to incident handlers, however, we provide a more generalized framework to develop such analyzers and execute at scale." (p. 19)

## Methodology weaknesses and things glossed over

- **No accuracy measure at all.** There is no number for how often an analyzer finds the right cause, nor false positive or false negative rates, though the authors admit both happen (p. 18). Success is measured by adoption, MTTR and surveys. For a diagnosis system this is the main gap.
- **Self-selection in the MTTR comparison.** Teams chose to adopt DrP. The paper says the control group controls "for team-specific factors" (p. 13), which a non-random split cannot do. Teams with mature on-call practice may both adopt DrP and resolve faster.
- **"Used DrP" is not defined.** How was an incident tagged as using DrP (post-mortem metadata? run logs?) (p. 13). Unclear, and it could be biased toward incidents where DrP helped.
- **20% vs Figure 8.** The plot shows a larger gap (about 35-45%). The computation of "average improvement" is not given (p. 13, Figure 8 p. 12).
- **Table 3 errors and selection.** Team 7's improvement is miscomputed (35.9%, not 56.1%). Team 8 (12 analyzers, about 7%) contradicts the "10+ analyzers consistently" claim. The "<5 analyzers, 10-15%" data is not shown. How the 8 teams were picked is not said. No confidence intervals, no counts of incidents per team (p. 13-14).
- **Correlation of analyzer count and gain is not causal.** Teams with more incidents or more pain may write more analyzers and also gain more (regression to the mean after a bad period).
- **Before/after confounds.** Other tooling, org changes, or system maturity over time are not controlled (p. 13-14).
- **The "simulated experiment" (Figure 13) is a model, not a study.** It counts steps on a formula and sets DrP to 1 step. No timing, no users, no checking of DrP output (p. 15-16).
- **Text vs figure mismatches.** LOC "3 times" vs about 11-20x in Figure 9; "about 20 seconds" overhead is the SLO line, not the typical value; "more than 80%" in Figure 14 counts "sometimes".
- **Surveys are small and unreported.** Sample sizes not given; slice sizes suggest about 17-19 respondents (Figures 10, 14).
- **Backtesting checks for crashes, not correctness.** It reruns on past inputs and catches "non-logic errors"/code-change issues (p. 8). There is no labelled ground truth, so a logic change that gives a wrong cause would pass.
- **Analyzer choice is static.** The alert config names the analyzer (p. 10-11). There is no study of what happens with a wrong or missing analyzer, or for incidents with no matching alert.
- **Data modalities are vague.** Metrics, logs, traces, events, config changes are mentioned (p. 6, p. 8), but there is no breakdown of which data analyzers use, and no kernel-level data.
- **No artifact.** Closed system, no code, no data, so nothing can be reproduced.

## Open questions the paper leaves

- How accurate are analyzers (precision/recall of the root cause or category)? Our work answers this for our blueprints: we score tools and the agent against labelled ground truth.
- What happens when the wrong analyzer runs, or none exists? Our wrong-blueprint and no-blueprint conditions measure exactly this.
- Can the analyzer be chosen automatically instead of by alert config? Our selector addresses this.
- How fast do analyzers go stale, and can staleness be detected? Not directly answered by us; our frozen dev/test protocol only tests generalisation to held-out runs.
- Does adding an LLM on top of coded playbooks help (their stated future work, p. 19)? Our paper is one answer: an LLM agent guided by a written procedure plus coded tools.
- How should backtesting check correctness, not just crashes? Our tools-only sweep over 1079 labelled runs is a form of correctness backtesting.

## How we can use it

- **Related-work sentence (draft):** "In industry, Meta's DrP codifies on-call playbooks as per-problem analyzers; over five years, 2000+ analyzers serving 300+ teams were linked to a 20% lower average MTTR (Somani et al., 2025). DrP analyzers are fixed code triggered by a configured alert and are not evaluated for diagnostic accuracy; our blueprints pair a written procedure with tools, are applied by an LLM agent, are chosen by a selector, and are scored against labelled ground truth."
- **Method to borrow:**
  - Structured output like the `Findings` class (text plus machine-readable verdict and evidence) supports our verdict-line design.
  - Backtesting on stored past runs, blocking changes on failure: we can describe our tools-only sweep as a correctness-level backtest and run it as a regression gate when a blueprint changes.
  - Chaining: a blueprint calling sub-blueprints (e.g., dependency check) is a design idea for the discussion.
  - Their authoring loop ("enumerate steps, template, iterate on decision tree", p. 5) matches how we write blueprints; we can report authoring time per blueprint in the same way (they give "within a day" to "few days", p. 14).
- **Compare with our results:** they report no accuracy, so there is no number to compare directly. We can compare on: number of procedures (2000+ vs our 74), and the assist-vs-automate lesson (our agent output as advice for engineers, as in the industry case).
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not just write coded runbooks/scripts, why an LLM?" DrP is the evidence that coded playbooks work, and also of their limits: staleness, rigid workflows, false positives, static analyzer choice, high authoring cost ("a few months" per team, p. 14). Our contribution has to show what the LLM plus written blueprint adds over tools alone; our tools-only sweep vs agent comparison is exactly this. A reviewer could also say "DrP-style analyzers already solve this at scale"; our answer is the kernel-trace modality, the selector, and measured accuracy on labelled data. PLAN.md ids: to verify.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to per-problem coded procedures: DrP analyzers are the closest industry analog of our blueprints plus tools. Each encodes an expert decision tree in code with data-access and analysis helpers, and returns structured findings.
- Observability data: analyzers query metrics, logs, traces, events and config changes (p. 6, p. 8). No kernel tracing is mentioned. Our use of LTTng kernel traces is a modality DrP does not cover.
- Agentic RCA: DrP has no LLM agent today; it lists GenAI as future work (p. 19) and says not to "over-index on AI" (p. 18). Their recommended mix, rule-based expertise "augmented with AI", is close to our design (blueprint rules plus LLM agent).
- Selection: DrP selects analyzers by static alert-to-analyzer configuration (p. 10-11); RCACopilot does the same by alert type (p. 19). Our selector, which picks a blueprint when the problem type is unknown, goes beyond both.

## To verify

- Published venue, if any (acknowledgments mention anonymous reviewers, p. 19). Currently cite as arXiv 2512.04250v1.
- Full author list order and spelling taken from p. 1; check against the arXiv page.
- Figure 11 y-axis unit (assumed seconds).
- Exact time span of Figure 7 and Figure 8 (x-axes unlabeled).
- PLAN.md reviewer-comment ids that this paper addresses.

## Terms

- Analyzer: Meta's name for an investigation playbook written as code that runs automatically on an incident.
- Playbook / runbook: a written list of steps on-call engineers follow to investigate or fix a known kind of problem.
- On-call: an engineer on a rotation who must respond to alerts and incidents.
- On-call toil: the hours of repetitive, manual work on-call engineers spend on incidents.
- MTTR (mean time to resolution): the average time from detecting an incident to resolving it.
- SLO (service level objective): a target for a service, such as error rate or latency, whose violation raises an alert.
- Triage: the first quick investigation to find where a problem is and how bad it is.
- Analyzer chaining: one analyzer calling other analyzers (for example, of dependent services) in a sequence or a DAG.
- DAG (directed acyclic graph): a graph of steps with directions and no loops, used to order dependent tasks.
- Backtesting: rerunning a changed analyzer on inputs saved from past runs to catch errors before the change is merged.
- Canary testing: running a new version on a small sample of real traffic first, and stopping the rollout if errors appear.
- Dimensional analysis: splitting a metric by attributes (region, endpoint, host) to find which slice explains an anomaly.
- Event isolation: ranking recent code and config changes by how likely they caused an incident.
- Post-processor: code that takes an action on an analyzer's result, such as annotating an alert or opening a pull request.
- Quasi-experiment: a comparison of groups that were not randomly assigned, so other differences between groups may explain the result.
- Load shedding: dropping some requests on purpose when a service is overloaded, to protect the rest.
- p99: the value that 99% of measurements are below; it shows near-worst-case behaviour.
- Post-mortem: a written review of an incident after it is resolved, recording timeline, causes and fixes.
