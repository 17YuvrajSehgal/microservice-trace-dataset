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
| Wrong-blueprint test | Our check that the agent says "not this" when given the blueprint for a different problem; without it, an agent that always confirms would look perfect. |
