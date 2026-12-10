# Glossary

Each technical term used in this project, explained in plain words. Keep entries to one or two sentences. Sorted A to Z.

| Term | Plain meaning |
|---|---|
| AC@k (accuracy at k) | The share of cases where the true root cause is among the top k answers a method ranks. AC@1 means the first answer is right. |
| Avg@5 | The mean of AC@1 to AC@5; one number that rewards getting the cause near the top. |
| BARO | A non-LLM RCA method that finds when each metric changed (Bayesian change points) and ranks services by how much they changed. A strong baseline on Sock Shop and Train Ticket. |
| Blueprint | Our written diagnosis procedure for one problem type: root cause, mechanism, signal, decision rule (a tool with a verdict line), procedure, evidence and limits, plus its own trace tools. |
| Decide step | In a playbook or blueprint, the one check that separates this cause from look-alike causes. |
| Evidence completeness | Whether the agent actually collected the evidence that proves its answer, scored separately from whether the answer is right. |
| Free-agent arm | An evaluation condition where the agent gets the raw trace (or the trace as tables) and no blueprint or tools, to test whether blueprints help at all. |
| Literature matrix | `literature/lit-matrix.csv`: one row per read paper with its theme, data, method, evaluation and whether it uses kernel data, written procedures, held-out data and procedure selection. |
| Novelty risk | How likely a reviewer is to say the work is already done; rated low, medium or high against the closest papers. |
| Optional-blueprint arm | The free agent may read the blueprint library but is not forced to follow one; the next step proposed by "Free to Look". |
| Tools-only arm | The agent gets the blueprint tools but not the blueprint text; separates the value of the tools from the value of the written procedure. |
| Free harness | An agent setup that forces no fixed steps or calls; the model decides what to look at. "Free to Look" argues it beats procedure-based agents. |
| Paired run | Running the same task twice with only one thing changed (e.g. with and without a blueprint), so the difference can be blamed on that one thing. |
| Playbook | A stored, step-by-step investigation for one kind of incident; DrP and the Self-Defining Operator use them. |
| Retrieval vs reranking error | Splitting a wrong RCA answer into "the cause was never on the shortlist" and "it was on the shortlist but ranked wrong"; for us, selector error vs agent error. |
| Blind spot | A part of the system that the usual telemetry does not see, so a fault there has no direct signal. |
| Critical path (wait analysis) | The chain of "who was this thread waiting for" built by following wake-up events in a kernel trace, back to the work that really caused the delay. |
| Held-out test set | Runs that played no part in building or tuning a method, used once to measure how well it works on new data. |
| Incident handler | In RCACopilot, an expert-written decision tree for one alert type that collects diagnostic data; it does not name the root cause. |
| In-sample (development) result | A number measured on the same data the method was built or tuned on; it shows the method can work, not how well it generalises. |
| Leakage | When the answer reaches the method by accident (e.g. a file name or label), making a score look better than it is. |
| LTTng | A low-overhead Linux tracer that records kernel and user-space events with one clock. Our kernel traces come from it. |
| Off-CPU analysis | Studying the time a thread spends not running (waiting for a lock, disk, network or CPU) instead of the time it runs. |
| Pooled score | One number averaged over many systems or environments; it can hide that the best method differs per system. |
| ReAct | An agent pattern where the LLM alternates between reasoning text and tool calls, reading each tool's output before the next step. |
| Selector | Our component that picks which blueprint to apply when the problem type is unknown. |
| SOP (standard operating procedure) | A written list of steps for handling one kind of incident. Flow-of-Action gives SOPs to an LLM agent. |
| TSG (troubleshooting guide) | Microsoft's name for a written guide engineers follow to diagnose an incident; Nissist, StepFly and AutoTSG automate them. |
| Verdict line | The fixed output line of a blueprint tool that says whether its decision rule fired, so a run can be scored without an LLM. |
| Wait-for graph | A graph whose edges say which thread or resource made another thread wait; wPerf and DepGraph build one from kernel events. |
| Authoring agent | Our planned agent that drafts a new blueprint (text and decision tool) by following `METHOD.md` on fault and healthy runs, so an engineer only reviews and edits. |
| Leave-one-out (authoring) | Hide the hand-written blueprint of one problem, let the authoring agent rebuild it, and compare the two. |
| Non-inferiority test | A test that a new version is "not worse than" the old one by more than a margin fixed in advance (here 5 points), rather than a test that it is better. |
| Non-regression gate | A check that a blueprint change is kept only if every run that passed before still passes and no new false alarm appears. |
| Self-evolving blueprint | A blueprint that gets a new "lesson" after a failed diagnosis, kept only if it passes the non-regression gate. |
| Handoff | A link in a blueprint step that says "this is not my fault, it is blueprint N's" when a tool's verdict points to another cause. |
| Knowledge graph (blueprints) | A machine-readable map that links each blueprint to its category, look-alikes, handoffs, tools, trace events and evidence runs; planned in T0.2. |
| Look-alike | Another fault that leaves a similar trace; each blueprint names its look-alikes and the check that tells them apart. |
| Shared tool library | One copy of each measurement tool used by all blueprints, instead of a copy per blueprint folder (today 585 files, 92 unique tools). |
| Wrong-blueprint test | Our check that the agent says "not this" when given the blueprint for a different problem; without it, an agent that always confirms would look perfect. |
