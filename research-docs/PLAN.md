# Plan: RCAStudio: Agentic Blueprints for Root Cause Analysis from observability data

Version 5 (12-12-2026, owner decision Q-029): new task T0.9 makes the tools hold on machines they were not built on (machine-aware bars read from the trace, a portability set on 2 other VM shapes, only broken bars fixed); it runs before T0.5's freeze; METHOD.md gains a rule on absolute bars; T0.6 collects on unseen machine shapes; RQ1 and T1.1 report per machine.

Version 4 (12-12-2026, owner decisions Q-027, Q-028): T0.8 un-parked and widened with 9 kernel-level problems from a web search (section J of the candidate list); target about 100 blueprints before the freeze; T0.8 runs as a side task next to T0.3 (an engine option added for this).

Version 3 (12-12-2026, owner decisions Q-018, Q-025, Q-026): T0.1 narrowed to the 10 ticket-derived problems; the 15 synthetic candidate families moved to a new parked task T0.8; T0.2 removed (the supervisors keep today's blueprint structure, Q-015); T0.3 writes today's format and comes right after T0.1; T0.4 adds the one field it needs. Other task numbers are kept so earlier notes still match.

Version 2 (11-12-2026): task T0.0 changed after its review (manual 50-ticket pilot removed, data rule written as practised, labelling by reader agents described). Version 1 was the plan approved at G2 on 10-12-2026. This file is locked after G2. To change it later, the user types `unlock plan`; the change then goes back to the supervisor.

## 1. Problem and motivation

When a service slows down, engineers must find the root cause. Today they use metrics, logs and request traces. Many performance problems leave these quiet: a CPU cap on one container, lock waits, scheduler starvation, memory reclaim, a full file-descriptor table. The cause is visible only at the operating-system level, in kernel events such as scheduler switches, futex waits and block I/O (`notes/giraldeau-2016.md`, `notes/sigelman-2010-dapper.md`). In practice, engineers read such traces by hand with visual tools and their own expertise (`notes/li-2022-enjoy-observability.md`).

LLM agents are now used for root-cause analysis, but they do worst exactly on these problems. On held-out faults below the service level they are right 2-4% of the time (`notes/beyond-fault-localization-2026.md`); they fail on OS-level and silent resource-cap problems (`notes/clark-2026-sregym.md`). A kernel trace of a few minutes holds millions of events, far more than an agent can read. Experts know which events to look at for each problem, but that knowledge is not written in a form an agent can use and test.

Written procedures help agents (`notes/flow-of-action-2025.md`, `notes/zhao-2026-oscope.md`), but it is disputed whether they beat a free agent (`notes/bi-2026-free-to-look.md`), and no work tests them on kernel data, on held-out runs, or when the procedure is wrong (section 4).

This matters now because kernel tracing is cheap enough to record (LTTng about 92 ns per event, `notes/gebai-2018-tracer-survey.md`), and industry already wants RCA tools that work on such traces: our industry partner's line-card traces are such a case.

## 2. Objective

Show that kernel-trace expertise can be written as per-problem blueprints (a procedure plus decision tools with a verdict), that an LLM agent guided by a blueprint, and by a selector that picks the blueprint, diagnoses performance problems more accurately than free agents and metric methods, and measure this honestly on held-out runs. Also show that blueprints can be kept small, drafted by an AI authoring agent that follows our method, and improved by the agent itself after a failed diagnosis without breaking what already worked.

## 3. Research questions

- **RQ1 (tools):** How well do the blueprints' decision tools find their own problem in kernel traces, and how often do they fire on other problems and healthy runs? Measured per application and language, on development runs and on a held-out test set collected after the freeze. Includes transfer: do blueprints built on one application work unchanged on other applications and languages, and on machines they were not built on (other CPU counts, disks, CPU makers, kernel versions)?
- **RQ2 (agent with blueprint):** Does giving the agent the correct blueprint improve diagnosis (problem type, culprit, time window, mechanism) compared with a free agent, a tools-only agent and an agent with blueprints as optional reading? Does the agent reject a wrong blueprint, and answer "normal" on healthy runs?
- **RQ3 (selector and end to end):** Can the selector pick the right blueprint, or "normal", when the problem is unknown? How much of the end-to-end error comes from selection versus from the agent? Does selector accuracy hold as the library grows (65 blueprints today, about 100 planned)?
- **RQ4 (where kernel traces matter):** On which problem types do kernel-trace blueprints succeed where metric baselines (BARO, NSigma, a fixed-threshold rule, a random floor) fail, and the other way round?
- **RQ5 (cost, stability and model dependence):** What does a diagnosis cost (tokens, time, tool calls), how stable are answers across repeated runs, and does the agent perform equally well across 3-4 LLMs (1-2 open-weight, 1-2 commercial)? Do blueprints narrow the gap between strong and weaker models?
- **RQ6 (other data):** Does adding logs, metrics and source code to the kernel trace improve the diagnosis, and for which problem types does it help, not matter, or mislead?
- **RQ7 (other agents):** Do the blueprints work unchanged when a different agent uses them (for example GitHub Copilot through the RCA Studio MCP server), or are they tied to our agent?
- **RQ8 (AI-assisted authoring):** Can an authoring agent that follows our blueprint method draft a blueprint for a new problem that is as good as a hand-written one (hit rate, false alarms, held-out accuracy), and how much expert effort does it save? (Partner feedback, Q-006, Q-014. The question on a smaller, modular format was removed in version 3 with T0.2.)
- **RQ9 (self-evolving blueprints):** When the agent fails on a run, can it add a verified lesson to the blueprint that helps on later runs of the same problem, without breaking runs that already worked?

Each RQ is answered on Sock Shop, Train Ticket and the controlled programs (C, Go, Java, Python, Node.js), reported per environment, with development and held-out numbers in separate columns (`Blueprint/EVALUATION-PROTOCOL.md`). The Ciena line-card traces serve as an industry case study for RQ1-RQ3 (Q-009, Q-012): the company and the problems it faced may be named; card names, ticket ids, internal names and trace data may not.

**Data validity, reported with the dataset (not an RQ):** 677 injected faults were checked to take effect in the trace, and 893 of 895 development runs have no lost kernel events (Montreal presentation, 03-12-2026, p. 9). Held-out runs get the same two checks.

## 4. Position against prior work (gap)

Full analysis: `literature/gap-analysis.md`; one row per paper in `literature/lit-matrix.csv` (160 papers).

**What exists.** Written expert procedures help LLM agents do RCA: SOPs in Flow-of-Action (`notes/flow-of-action-2025.md`), workflows in RCAFlow (`notes/gao-2026-rcaflow.md`), troubleshooting guides in Nissist and StepFly (`notes/nissist-2024.md`, `notes/stepfly-2026.md`), SOP-guided OS failure diagnosis in OScope (`notes/zhao-2026-oscope.md`). Kernel traces explain waits that app telemetry cannot (`notes/giraldeau-2016.md`, `notes/depgraph-2020.md`, `notes/wperf-2018.md`). Expert rule hierarchies for performance problems go back to PPD (`notes/wert-2013-ppd.md`).

**What is missing.**
- None of the 45 agent papers in the corpus uses kernel event traces, and no paper combines written procedures with kernel data. Yet agents fail most on exactly the faults below the service tier: 4.1% on node and 2.1% on disk faults (`notes/beyond-fault-localization-2026.md`), host faults weakest (`notes/llmrca-2026.md`), OS and silent cgroup-cap problems (`notes/clark-2026-sregym.md`).
- Procedures are text the LLM reads; none comes with a tested decision tool that returns a verdict.
- Only 4 papers measure whether the right procedure was chosen, and none forces a wrong one (`notes/pan-2026-tsg-suggester.md`, `notes/dong-2026-skills-harmful.md`).
- Only 11 of the 45 agent papers evaluate on held-out data.
- Kernel-trace analysis work stops at a human reading a view (`notes/ekhlasi-2025-hybridrca.md`, `notes/resource-lifecycle-noise-detection.md`) or answers named-symptom questions on small programs (`notes/patel-2026-traceassist.md`, `notes/ezaz-2026-taaf.md`).

**Contested, and how we answer it.** "Free to Look" finds free agents beat SOP agents (`notes/bi-2026-free-to-look.md`), and Cloud-OpsBench finds SOPs help little (`notes/wang-2026-cloud-opsbench.md`). We test this directly: free agent on the raw trace, free agent with tools only, free agent with blueprints as optional reading, and the full system with correct, wrong and no blueprint, all with the same model and budget on held-out runs. Simple metric methods are strong on resource faults in our two apps (`notes/pham-2024-baro.md`, `notes/pham-2024-causal-rca-how-far.md`), so they are baselines, and we report where they fail.

**Gap.** No published work gives an RCA agent per-problem written procedures that come with tested decision tools on OS kernel traces, and measures on held-out data both whether the right procedure is chosen and what happens when it is missing or wrong.

**Our position.** Blueprints turn kernel-trace expertise into per-problem procedures with verdict tools. A selector picks the blueprint. A frozen dev/test protocol measures tools alone, the agent with correct, wrong and no blueprint, the selector, and end-to-end diagnosis against free-agent and metric baselines.

**Novelty risk.** Medium. The combination is new; each part is not. A reviewer could point to OScope (same problem area, SOP-guided), PPD/DynamicSpotter (same hierarchy of rules) and TraceAssist (same lab, LLM on LTTng traces). The paper must cite them as the closest work and claim the combination and the evaluation, not "procedures help". Search coverage limits: Semantic Scholar and DBLP were unavailable; systems venues were checked through web search only.

## 5. If this is a revision: reviewer comments to answer

| id | reviewer comment (short) | severity | our response | task |
|---|---|---|---|---|
| R1.1 | | | | T1.1 |

## 6. Sub-objectives (tasks)

Each RQ is broken into tasks. One task = one contract. Work happens one task at a time in stage 3.

Rules for every task: blueprints, selector and agent stay frozen at their tagged version (`Blueprint/EVALUATION-PROTOCOL.md` section 7); a fix makes a new version. Development (in-sample) and held-out numbers are always reported in separate columns, per environment. Ground truth of held-out runs is sealed until outputs are committed. Repeated runs and confidence intervals follow T5.2.

**Order of work (user decisions, 10-12-2026).** The shared prerequisites are numbered in the order they run. T0.0 mines the partner's Jira tickets for real problems we have no blueprint for (Q-016). T0.1 collects the problems picked in T0.0. T0.3-T0.4 build what changes the blueprints and the agent (authoring agent, self-evolution mechanism); T0.2 (a new format) was removed in version 3. T0.8 (version 4) collects the 15 synthetic candidate families and 9 kernel-level problems from a web search; it runs as a side task next to T0.3, so the collection VMs work while the authoring agent is built. Target: about 100 blueprints before T0.5's freeze. T0.5 builds the new blueprints and freezes the whole final library once. Only then T0.6 (held-out collection for every problem in that library), T0.7 (indexes), and the evaluation tasks T1-T10. No held-out run is collected before the final freeze.

### Shared prerequisites (in the order they run)

#### T0.0: Mine the partner's Jira tickets for problems we do not cover (Q-016) [changed in version 2]

- **Goal:** Find the performance problems Ciena really faced, measure how many our library already covers, and pick at most 10 uncovered ones to add to the collection.
- **Data rule (NDA):** the raw ticket JSON never goes into git and is never sent to a cloud LLM or any outside service. It is read only by a local open-weight model on a machine the owner controls (the laptop or a DRAC cluster). That model rewrites each ticket as a generic record, and an automatic check plus a clean-up step remove names, ids, versions, paths and copied text. With the owner's permission (given on 10 and 11-12-2026) the generic records may be read by the assistant and by reader agents for labelling; the record files stay git-ignored and are not published. Records that readers report as possibly still holding an identifying item are set aside. Committed files hold only generic problem names, mechanisms and counts: no ticket ids, card names, internal names or ticket text.
- **Method:** (1) Write the pipeline against the JSON field names; the allowed list of public technical words may be extended from words seen in records, public words only. (2) Filter to performance and reliability tickets with a keyword rule; report how many remain, and estimate what the filter misses from a random sample of 300 dropped tickets. (3) The local model fills one fixed record per ticket with structured output. (4) Reader agents read every record in full and label it with one of our problems, a new group, or "not operating-system-level"; records labelled "new, other" are grouped by hand from the readers' notes; a reader label is counted under an existing family when rule 1 ("one family, one mechanism") places it there, and coverage is then reported both ways. (5) Rank uncovered groups by record count; the owner picks at most 10 that we predict can be reproduced on our testbed and seen in a kernel trace; each goes into `CANDIDATE-PROBLEMS.md` and the `fault_catalog.md` amendment log before any run.
- **Removed in version 2 (owner decision, Q-022 and Q-024):** the pilot in which the owner labels 50 tickets by hand, and its agreement table. Consequence, stated wherever the numbers are used: **the labels come from one model reading, with no human check and no second rater**; the share of tickets judged "not a problem" and the split between operating-system-level and other problems have no measured accuracy.
- **Evidence:** coverage table (records per family, covered or not, for all records and for the records left after setting aside the reported ones); the ranked list of uncovered groups with the picks and the reason for each group not picked; the filter estimate with its interval; the independent review of the task and what was done about each point.
- **Done when:** every filtered ticket has a record or is listed as unreadable, the coverage table is generated by one script, the picked problems are in the candidate list with their predictions registered, and the limits above are written in the result document.
- **Files it may change (scope):** `Blueprint/ticket-mining/*` (code only; data and outputs are git-ignored), `Blueprint/latency/CANDIDATE-PROBLEMS.md`, `dataset/preparation/fault_catalog.md`, `.gitignore`, `Blueprint/eval/t0_0/*`. Result documents are in `research-docs/docs/`.

#### T0.1: Collect the problems found in the partner's tickets (Q-016, Q-023) [changed in version 3]

- **Goal:** Data for the 10 problems picked in T0.0 (section I of `Blueprint/latency/CANDIDATE-PROBLEMS.md`): nine new families (stuck_call, slow_network_fs, signal_kill, short_timeout, crash_signal, stale_lock, orphan_procs, sem_leak, audit_overhead) and oom_kill as a setting of svc_mem_cap.
- **Method as collected (v4 controlled tier, batch 5):** (1) register each in `dataset/preparation/fault_catalog.md` section 7 before collecting (done 11-12-2026); (2) pilot one fault and one healthy run in C, fix, repeat until both pass; (3) per language the program supports (C, Go, Java, Python, Node; sem_leak C, Go, Python): 3 fault runs and 1 healthy twin, run 1 checked first and the language skipped if it is not confirmed; (4) per run: the fault took effect (`verify_v4.py`), the full kernel profile (`check_profile`), no lost events; (5) move to Trillium, count the runs inside each archive, register in `dataset/catalog/`. Any change to a check after seeing a result is written in `RUNLOG.md` with the old score kept. These runs are development data for new blueprints, never held-out data.
- **Changed in version 3:** the 15 synthetic candidate families moved to T0.8 (owner, Q-018: parked, not dropped). The app runs (5 aggressive + 3 subtle) of the version-2 method are not made for these problems; they are controlled-tier only.
- **Version-2 method, kept for T0.8:** Per family, in this order: (1) add it to `dataset/preparation/fault_catalog.md` through the section 7 amendment log with its predicted modality, before collecting; (2) fix its blocker first: A5 traffic from a second machine, A7 a VM that allows frequency changes, H1 kernel function timing added to the shared `kernel_profile.sh` (one place, never per collector), E4 a cache in the app, E14 a correctness check in the load generator, D7 and B6 a setting that does not crash-loop the front-end, B1 runs of 10+ minutes, E2 a run-time timeout change, H5 a design that cannot corrupt the run's own timestamps; (3) calibrate, then collect 5 aggressive + 3 subtle runs on the app where it fits, else in the controlled programs (all languages that support it); (4) check the fault took effect and no events were lost. These runs are development data for new blueprints, never held-out data. T0.1 runs first.
- **Evidence:** amendment-log entries; per-family calibration note; catalog rows; validity table; a per-family status (collected / still blocked, with the reason).
- **Done when:** each of the 10 problems is either collected, on Trillium and registered with passing validity checks (per language), or recorded as not collected for a language with the measured reason.
- **Files it may change (scope):** `dataset/preparation/*`, `dataset/catalog/*`, `Blueprint/latency/CANDIDATE-PROBLEMS.md`, `Blueprint/eval/t0_1/*`

#### T0.2: [removed in version 3]

The supervisors reviewed `research-docs/docs/blueprint-structure.md` and want today's structure kept (Q-015); the owner removed the task (Q-026). Consequence, stated where it matters: the partner's wish for smaller blueprints (Q-006) is not addressed by a format change, and there is no knowledge graph or shared tool library. RQ8 reports blueprint size as it is.

#### T0.3: Blueprint authoring agent

- **Goal:** An agent that drafts a new blueprint (text and decision tool) the way we make them by hand, so an engineer does not have to write everything.
- **Starts:** right after T0.1 (version 3; owner, Q-025: the agent drafts the new blueprints first), as the main task, with T0.8 running next to it as the side task (version 4, Q-028).
- **Method:** Build it on the existing agent framework, with `METHOD.md` as its procedure. Input: a short problem description, fault and healthy runs, and the tools of the existing blueprints (read-only, for reuse). Steps: find the signal on the data (evidence first); write the decision tool with a verdict line; run it on its own runs and the false-alarm sweep; write the blueprint in today's format (`blueprint.yaml`, rendered to `BLUEPRINT.md`, checked by `bp_check.py`); stop and report if a check fails. Develop it by leave-one-out on existing families: hide the blueprint of a sample of families (at least one per category), regenerate it, and compare with the hand-written one.
- **Evidence:** authoring agent code and prompt; leave-one-out table (hit rate, false alarms, agent accuracy: AI draft vs hand-written).
- **Done when:** the agent produces a complete, checked draft for every leave-one-out family, and the table is generated by one script.
- **Files it may change (scope):** `Blueprint/authoring/*`, `Blueprint/eval/t0_3/*`

#### T0.4: Self-evolution mechanism and agent update

- **Goal:** After a failed diagnosis, the agent proposes a lesson for the blueprint; the lesson is kept only if it breaks nothing.
- **Method:** Failure signal: the ground-truth label, standing in for an engineer's review. A reflection step reads the failed transcript and proposes one change to the blueprint's "lessons" part (a tool threshold change is flagged separately). With T0.2 removed (version 3), this task adds that part itself: one optional `lessons` list in `blueprint.yaml`, empty in every blueprint until a lesson is accepted, and rendered at the end of `BLUEPRINT.md`. No other section changes. A gate accepts it only if all earlier passing own-runs still pass and the false-alarm sweep gains no new alarm (dual non-regression, as in `notes/self-evolving-rca-harness.md`). Each accepted change makes a new blueprint revision with its history. The agent is updated to read the lessons part.
- **Evidence:** mechanism code; a small dry run on development runs showing accepted and rejected edits.
- **Done when:** the loop runs end to end on development runs and every accepted edit can be reproduced from its log.
- **Files it may change (scope):** `Blueprint/agent/*`, `Blueprint/evolve/*`, `Blueprint/eval/t0_4/*`, `Blueprint/latency/METHOD.md` (the `lessons` field only)

#### T0.5: Blueprints for the new families, then the final freeze

- **Goal:** One blueprint per newly collected family, built the same way as blueprints 1-74, then frozen.
- **Changed in version 5:** new tools follow the machine-aware rule of T0.9 from the start; the final freeze waits until T0.9 is done (its tool changes are part of the frozen version).
- **Method:** Follow `Blueprint/latency/METHOD.md` (six required parts; decision tool with a verdict line), evidence-first on the T0.1 runs; for each family the T0.3 authoring agent drafts first and its draft is committed unchanged (the AI arm of T8.1), then the expert writes or edits the final blueprint and logs the time spent; run the full false-alarm sweep of the new tools over all runs; then freeze the whole library (blueprints 1-74 and the new ones, selector, agent with the T0.4 mechanism, authoring agent, scorer) as the final tagged version with its manifest. Their numbers are in-sample; the held-out test for the whole final library is T0.6.
- **Evidence:** new blueprint folders with `RESULTS.md`; sweep table; new tag and manifest.
- **Done when:** every collected T0.1 family has a blueprint with its own-run hit rate and false-alarm count, and the version is tagged.
- **Files it may change (scope):** `Blueprint/latency/<new blueprint folders only>/*`, `Blueprint/latency/sweeps/*`, `Blueprint/FROZEN-*.sha256`, `Blueprint/EVALUATION-PROTOCOL.md`, `Blueprint/eval/t0_5/*`

#### T0.6: Held-out test collection

- **Goal:** Collect runs that played no part in building any blueprint, so RQ1-RQ7 have held-out numbers.
- **When:** after T0.5 has tagged the final blueprint version; the held-out set covers every problem in that final library, with enough runs per problem to split into an evolve part and a test part for T9.1.
- **Method:** Write the collection list into section 8 of `Blueprint/EVALUATION-PROTOCOL.md` and commit it before the first run: per problem and environment, 3 fault runs + 1 healthy twin (v4) or 3 fault runs + the collection's normal runs (apps); same frozen recipes and `kernel_profile.sh` v5; prefer one new setting (new load level or machine); in version 5, at least one machine shape that no development or portability run used (for example another CPU maker, CPU count or kernel version), named in the list before the first run, so RQ1 can be reported per machine. Collect on a fresh GCP VM (`vm_bootstrap.sh`, `run_gate.sh gate01`), move to Trillium, register in `dataset/catalog/runs.csv` with a `heldout` campaign tag. Check every run: fault took effect (verification file) and zero lost kernel events.
- **Evidence:** committed collection list; catalog rows; a validity table (fault confirmed, lost events) per run.
- **Done when:** every listed run is on Trillium, registered, and passes both validity checks or is listed as excluded with the reason.
- **Files it may change (scope):** `Blueprint/EVALUATION-PROTOCOL.md`, `dataset/catalog/*`, `dataset/preparation/*`, `Blueprint/eval/t0_6/*`

#### T0.7: Trace indexes for all runs the agent reads

- **Goal:** Every development and held-out run that an agent test uses has its count index.
- **Method:** Run `Blueprint/eval/build_indexes.sbatch` (babeltrace 2.1.2 via `cluster-bt21.sh`) over the v3, v4 and held-out runs listed in the test lists; record failures.
- **Evidence:** index manifest (`make_index_manifest.sh`) with one row per run.
- **Done when:** the manifest covers 100% of runs in the agent test lists, or lists each missing run with the reason.
- **Files it may change (scope):** `Blueprint/eval/t0_7/*`, `Blueprint/eval/build_indexes.sbatch`, `Blueprint/eval/make_index_manifest.sh`

#### T0.8: More problem families to reach about 100 blueprints [new in version 3; un-parked and widened in version 4]

- **Goal:** Data for the 10 candidates never collected (A5 interrupt storm, A6 timer jitter, A7 CPU frequency drop, B7 kernel slab growth, C6 blocking log writes, C8 disk read errors, E4 cache stampede, E9 poison message, E14 wrong results, H1 kernel hot path) and the 5 parked ones (D7 conntrack full, B1 slow memory leak, B6 cold start, E2 wrong timeout, H5 clock step), as listed in `Blueprint/latency/CANDIDATE-PROBLEMS.md`.
- **Added in version 4 (owner, Q-027):** nine kernel-level problems from a web search, section J of `Blueprint/latency/CANDIDATE-PROBLEMS.md`, each with public reports of real impact: J1 mmap lock contention, J2 allocator trim storm, J3 memory.high throttling, J4 direct reclaim stalls, J5 accept thundering herd, J6 inotify watch limit, J7 UDP receive buffer drops, J8 tracer attached (ptrace), J9 file lock contention.
- **Target:** about 100 blueprints before T0.5's freeze (owner): 75 today + 9 from T0.1 + those of the 24 T0.8 families that pass. Expected losses, stated before collecting: A7 and H5 likely blocked on GCP VMs; E2 is already covered by `short_timeout` (T0.1); E14 has no kernel signal by design (negative control); about 1 in 6 others may fail the evidence step. The final count is whatever passes; no family is kept to reach the number.
- **Runs:** as the side task next to T0.3 (owner, Q-028), from the moment T0.1 is closed.
- **Method:** (1) register each in `dataset/preparation/fault_catalog.md` section 7 before collecting; (2) check its kernel events exist on the VM kernel (record a short trace and read it back); missing events = recorded as blocked with the reason; any new event group goes only into the shared `kernel_profile.sh`; (3) collect as T0.1 did: v4 controlled tier, 3 fault runs and 1 healthy twin per supported language, pilot in C first, run 1 checked before the rest; where a family fits only the apps (the version-2 method kept in T0.1), 5 aggressive + 3 subtle runs there; (4) per run: fault took effect, full kernel profile, no lost events; (5) to Trillium with an archive count, then register in `dataset/catalog/`. Designs for the 15: `research-docs/docs/t0_1-recipe-designs.md` (open points: Q-017).
- **Evidence:** amendment-log entries; event check per family; per-family status (collected / blocked with the measured reason); validity table; catalog rows.
- **Done when:** each of the 24 families is either collected and registered with passing checks, or recorded as blocked with the measured reason.
- **Files it may change (scope):** `dataset/preparation/*`, `dataset/catalog/*`, `Blueprint/latency/CANDIDATE-PROBLEMS.md`, `Blueprint/eval/t0_8/*`

#### T0.9: Tools that hold on machines they were not built on [new in version 5]

- **Goal:** The decision tools give the same verdicts on machines of another size, disk, CPU maker or kernel, so the package works where it is handed over (owner, Q-029).
- **Found before the change:** of about 174 named thresholds in the 75 blueprints' tools, about 45 are relative (shares, rises over the run's own baseline) and about 129 absolute (cores, MB/s, ms waits, minimum counts); all development runs are on one VM shape (12 vCPU, 40 GB, pd-balanced, one kernel).
- **Method:** (1) Classify every threshold: relative; minimum-evidence floor; hardware-tied. (2) Tools read machine facts from the trace (CPU count from the per-CPU streams or statedump, memory size, the quiet slice's own latency and rates) and state hardware-tied bars per core or relative to that baseline. A tool whose kernel events are missing prints `VERDICT: INCONCLUSIVE: <event> missing` instead of a verdict. (3) Rule in `Blueprint/latency/METHOD.md`: an absolute bar needs a written reason. (4) Portability set, collected before any bar changes: a sample of problems (at least one per category) on 2 other VM shapes (for example 4 and 32 vCPU, a different disk type), 1 fault run + 1 healthy twin each, same recipes and profile; list it before collecting. (5) Run all tools on it; a bar changes only for a named portability run where it broke (rule-history row), and the own-family and full sweep are rerun after each change (dual non-regression). These runs are development data, never held-out.
- **Evidence:** threshold classification table; portability set list and validity table; per tool, verdicts on the 12-vCPU runs vs the other shapes before and after the change; rule-history rows.
- **Done when:** every tool has been run on the portability set, every break is fixed or listed with its reason, and the sweeps still pass.
- **Files it may change (scope):** `Blueprint/latency/*/tools/*`, `Blueprint/latency/*/RESULTS.md`, `Blueprint/latency/METHOD.md`, `Blueprint/latency/sweeps/*`, `Blueprint/eval/t0_9/*`, `dataset/preparation/*`, `dataset/catalog/*`

### RQ1 (tools and transfer)

#### T1.1: Tool hit rate and false alarms, development and held-out

- **Goal:** How often each blueprint's decision tool fires on its own problem, and on other problems and healthy runs.
- **Method:** Run the frozen tool sweep jobs (`Blueprint/latency/sweeps/*.sbatch`, unchanged) once over the held-out runs; reuse the existing development sweeps (`latency/sweeps/results/`). Score with `sweep_summary.py`. A person classifies every false alarm (real effect of another fault, or tool error) before any change.
- **Evidence:** one table per environment: hit rate and false-alarm rate per blueprint, development vs held-out columns, and (version 5) held-out split per machine shape; false-alarm classification file.
- **Done when:** the table covers all frozen blueprints with held-out data, and every held-out false alarm has a written class.
- **Files it may change (scope):** `Blueprint/eval/t1_1/*`

#### T1.2: Transfer across applications and languages

- **Goal:** Do blueprints built on one application work unchanged on others?
- **Method:** For each blueprint, record from its tool header and git history which environments its rules were built on. Report its hit rate only on environments it was not built on (Train Ticket for Sock Shop-built rules; v4 languages for blueprints frozen before v4; held-out settings).
- **Evidence:** transfer table (built on → tested on → hit rate), separating out-of-application and held-out numbers.
- **Done when:** every blueprint has a "built on" entry and at least one out-of-environment result or a stated reason why none exists.
- **Files it may change (scope):** `Blueprint/eval/t1_2/*`

### RQ2 (agent with and without a blueprint)

#### T2.1: Correct, wrong and no blueprint, plus healthy runs

- **Goal:** Does the correct blueprint improve diagnosis; does the agent reject a wrong one and answer "normal" on healthy runs?
- **Method:** `Blueprint/eval/eval_one.py` with the fixed lists `eval/test_lists/montreal-v1/` (test2 correct, test3 wrong, test6 no blueprint, controls healthy) on development runs, then the same design on held-out runs (lists written before the runs). Score with `score.py` (type, culprit, window) plus a mechanism check by `JUDGING.md`. Repeats per T5.2; models per T5.3.
- **Evidence:** per arm and environment: accuracy, correct-rejection rate, "normal" rate on healthy runs, with 95% CIs.
- **Done when:** all list cells have a scored `result.json` (or a logged failure), and the arm table is generated by one script from the result files.
- **Files it may change (scope):** `Blueprint/eval/t2_1/*`, `Blueprint/eval/test_lists/*`

#### T2.2: Free-agent, tools-only and optional-blueprint arms

- **Goal:** Answer "Free to Look": do blueprints help against a strong agent with no procedure?
- **Method:** On the T2.1 runs, same model and same token/time budget: (a) free coding agent (Claude Code or Codex) on the raw CTF trace with babeltrace2; (b) the same on the trace pre-converted to tables; (c) our agent with blueprint tools but no blueprint text; (d) free agent with the blueprint library as optional reading. Paths and run names hidden by `leakguard.py`. Score as in T2.1, location and mechanism.
- **Evidence:** arm table next to T2.1, same runs, with CIs; paired differences per run.
- **Done when:** all four arms are scored on the same run list as T2.1, and a leak audit (`audit_leakage.py`) passes on every transcript.
- **Files it may change (scope):** `Blueprint/eval/t2_2/*`

#### T2.3: How the agent fails

- **Goal:** Classify agent errors, including "found the signature, then answered normal".
- **Method:** Label failed runs with the Riddell codes (`notes/stalled-biased-confused-2026.md`) plus new codes for unwarranted abstention, verdict-line override and baseline confusion. An LLM labels all failures; a person checks a random 20% sample and we report agreement.
- **Evidence:** failure-code table per arm; agreement number.
- **Done when:** every failed run from T2.1 and T2.2 has a code, and the human-checked sample is recorded.
- **Files it may change (scope):** `Blueprint/eval/t2_3/*`

### RQ3 (selector and end to end)

#### T3.1: Selector accuracy, error split and end to end

- **Goal:** Does the selector pick the right blueprint or "normal", and where does end-to-end error come from?
- **Method:** `Blueprint/selector/run_selector.sh` on fault and healthy runs (development, then held-out); score with `select_score.py` (top-1, top-3, confusion table, "normal" rate). Baseline: pick the blueprint whose text is nearest to the run's index summary by embedding (OScope-style). End to end: selector, then its blueprint. Split error as selector miss, agent miss with right blueprint, and recovery after a wrong pick (`notes/muhammad-2026-where-rca-fails.md`).
- **Evidence:** selector table with confusion matrix; end-to-end table; error-split table.
- **Done when:** every run has a selector output and an end-to-end score, and the three error parts add up to the total error.
- **Files it may change (scope):** `Blueprint/eval/t3_1/*`

#### T3.2: Selector as the library grows

- **Goal:** Does selector accuracy hold from 65 to about 100 blueprints?
- **Method:** Run the selector with random sub-libraries (20, 40, 65 and the full current library, fixed seeds, the true blueprint always included) on the T3.1 runs; when the library reaches about 100 under a new tagged version, repeat on new held-out runs.
- **Evidence:** accuracy vs library size plot with CIs.
- **Done when:** the plot covers at least four library sizes with 3 seeds each.
- **Files it may change (scope):** `Blueprint/eval/t3_2/*`

### RQ4 (where kernel traces matter)

#### T4.1: Metric and simple baselines

- **Goal:** Find the problem types where kernel blueprints succeed and metric methods fail, and the reverse.
- **Method:** Check first that per-run metric exports have per-container CPU, memory, network and per-service latency and errors with enough pre-fault data. Run BARO and NSigma (RCAEval code), a random floor, and one fixed-threshold rule per problem on the same runs, given the same fault time as the agent. Compare per problem type with the T2.1 and T3.1 results on service location; report mechanism separately (baselines cannot name it).
- **Evidence:** per-problem-type table: baseline vs blueprint agent (location), with CIs; list of types each side wins.
- **Done when:** every problem with metric exports has baseline results, and the win/loss list is generated by one script.
- **Files it may change (scope):** `Blueprint/eval/t4_1/*`

#### T4.2: Competing methods adapted to our data (Q-011)

- **Goal:** Compare with the closest published methods, not only simple baselines.
- **Method:** Before the runs, pick 2-4 competitors from `literature/lit-matrix.csv`, with a stated reason for each. Examples: a trained classifier as in TAMO (leave-one-run-out, because the data is small), an SOP-guided agent as in Flow-of-Action or OScope, and a free ReAct harness as in "Free to Look" (if not already covered by the T2.2 free-agent arm). Adapt each to kernel-trace input with the smallest change, document every change, and run them on the same held-out runs and budget.
- **Evidence:** competitor list with reasons and adaptation notes; accuracy table vs our agent, with CIs.
- **Done when:** every chosen competitor is scored on the same runs, or recorded as dropped with the reason.
- **Files it may change (scope):** `Blueprint/eval/t4_2/*`

### RQ5 (cost and stability)

#### T5.1: Cost per diagnosis

- **Goal:** Tokens, wall time and tool calls per diagnosis, per arm.
- **Method:** Read usage from every `result.json` and transcript (`eval/usage_report.py`); add the one-time index cost per run.
- **Evidence:** cost table per arm and model; cost vs accuracy plot.
- **Done when:** every scored run in T2-T3 has a cost row.
- **Files it may change (scope):** `Blueprint/eval/t5_1/*`, `Blueprint/eval/usage_report.py`

#### T5.2: Repeats and confidence intervals

- **Goal:** How stable answers are from one run to the next.
- **Method:** Every agent arm runs 3 times per run on the primary model (the first model of T5.3). Report per-run mean then across runs; paired bootstrap 95% CIs by run ID (fixed seed); flaky share (score spread over 0.2); best-of-3 minus mean-of-3 (`notes/jiang-2026-distdebug-bench.md`).
- **Evidence:** stability table per arm; CI columns used by T1-T4.
- **Done when:** the primary model has 3 repeats on all T2.1 held-out cells, and the stats script reproduces every CI from result files.
- **Files it may change (scope):** `Blueprint/eval/t5_2/*`

#### T5.3: The same agent on 3-4 LLMs

- **Goal:** Does the agent perform equally well across models, or does the result depend on one model? Do blueprints help weaker models more?
- **Method:** Choose 3-4 models before the runs and record them with their exact version and settings: 1-2 commercial (for example an OpenAI and an Anthropic model, through their APIs) and 1-2 open-weight (for example Qwen at two sizes, served on DRAC GPUs with vLLM, sized by a pilot that fits the 65k-token context). Same frozen agent, prompts, tools, step and token budget, temperature and run lists for every model. Run the T2.1 arms (correct, wrong, no blueprint, healthy) and T3.1 end to end on the held-out runs, 3 repeats each. Compare per model: accuracy with 95% CIs, the blueprint gain (correct minus no blueprint), correct-rejection and "normal" rates, cost and time. Define "equally well" before the runs: a difference in end-to-end accuracy within 5 points, tested with a paired equivalence test on the same runs.
- **Evidence:** model comparison table and plot (accuracy and blueprint gain per model, with CIs; cost per model); the pre-registered model list and equivalence margin.
- **Done when:** every chosen model has 3 repeats on all T2.1 and T3.1 held-out cells, or a model is recorded as dropped with the reason (for example it cannot follow the tool-call format).
- **Files it may change (scope):** `Blueprint/eval/t5_3/*`

### RQ6 (other data)

#### T6.1: Kernel trace alone vs kernel trace plus logs, metrics and code

- **Goal:** When do logs, metrics and source code help, not matter, or mislead?
- **Method:** On the held-out runs that have logs and metrics (and the code_* runs for code), run the T2.1 correct-blueprint and no-blueprint arms twice: kernel only, and kernel plus the log, metric and code tools (`agent/logtool.py`, `codetool.py`). Measure `logtool.py` template accuracy on a hand-labelled sample first.
- **Evidence:** per problem type: kernel-only vs kernel-plus score, with CIs; template accuracy number.
- **Done when:** both conditions are scored on the same runs and each problem type is labelled helps / no change / hurts by a stated rule.
- **Files it may change (scope):** `Blueprint/eval/t6_1/*`

### RQ7 (other agents)

#### T7.1: Blueprints used by a different agent

- **Goal:** Are blueprints tied to our agent, or do they work in another one?
- **Method:** Give GitHub Copilot (agent mode) or Claude Code the blueprints through the RCA Studio MCP server (`rca-studio/server/rca_server/mcp_server.py`: list, read, run tool) on a fixed sample of T2.1 held-out runs; same scoring.
- **Evidence:** our agent vs the other agent on the same runs, with and without blueprints.
- **Done when:** the sample (at least 2 runs per problem category) is scored for both agents.
- **Files it may change (scope):** `Blueprint/eval/t7_1/*`

### RQ8 (AI-assisted authoring)

#### T8.1: AI-drafted vs hand-written blueprints

- **Goal:** Is an AI draft as good as an expert's blueprint, and how much effort does it save?
- **Method:** For the new families (T0.5) and the leave-one-out families (T0.3), compare three versions on the held-out runs: the AI draft as committed, the expert's final blueprint, and no blueprint. Same agent, model and scoring (T2.1 arms). Measure tool hit rate and false alarms (T1.1 method), agent accuracy, and expert effort (time logged, size of the expert's edit to the draft). Blueprint size (lines, tokens) is reported for each version; there is no format comparison (T0.2 removed in version 3).
- **Evidence:** per-family table of the three versions, with CIs; effort table; list of edit types (what the expert had to fix).
- **Done when:** every new and leave-one-out family has all three versions scored.
- **Files it may change (scope):** `Blueprint/eval/t8_1/*`

### RQ9 (self-evolving blueprints)

#### T9.1: Does self-evolution help on later runs?

- **Goal:** Do lessons learned from failures improve later diagnoses without breaking earlier ones?
- **Method:** Start from the final frozen version. Per problem, order the held-out runs and split them into an evolve part and a test part (split written before the runs). Run the agent on the evolve part with the T0.4 loop on; then score the frozen and the evolved blueprints on the same test runs. Ablation: the loop without the gate. Count accepted and rejected edits, regressions on earlier runs, and false alarms added.
- **Evidence:** frozen vs evolved accuracy on test runs, with CIs; with vs without the gate; edit log.
- **Done when:** every problem with a failure in its evolve part has both versions scored on its test part.
- **Files it may change (scope):** `Blueprint/eval/t9_1/*`

### Case study

#### T10.1: Ciena line-card traces

- **Goal:** Does the method reproduce the engineers' root causes on real industry traces?
- **Method:** Run the selector and agent on the five Ciena traces (on Nibi; the data is under NDA and stays off git); compare with the engineers' root cause and fix. The paper may name Ciena and the problems it faced (Q-009, Q-012), but never card names, ticket ids, internal names, trace data or other proprietary detail.
- **Evidence:** per-trace table: engineers' cause, our selector pick, our verdict, match yes/no (traces named case 1-5).  Also the T0.0 coverage number: the share of the partner's performance tickets whose problem has a blueprint.
- **Done when:** all five traces are scored and the supervisor approves the text.
- **Files it may change (scope):** `Blueprint/eval/t10_1/*`

## 7. Venue and timeline

- **Target venue(s):** (from `/venue-check`)
- **Deadline:**
- **Supervisor check-ins:**
