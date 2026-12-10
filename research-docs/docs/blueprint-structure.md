# How a blueprint is organized

## How we build one

1. **Mechanism:** what the fault does in the kernel, and which events show it.
2. **Contrast:** measure that signal in one run, inside and before the fault.
3. **Tool:** write a tool that prints one verdict line.
4. **Own runs:** run it on every run of this problem.
5. **False alarms:** run it on all other runs, including healthy ones.
6. **Text:** write the blueprint in the fixed structure below.
7. **Agent check:** the agent runs it; errors are fixed in the text, never in the tool.

Every number in a blueprint comes from these measurements.

## Structure

One folder per blueprint: `blueprint.yaml` (the source), `BLUEPRINT.md` (generated from it),
`tools/`, and `RESULTS.md` (evidence per run). The yaml has six parts in every blueprint:

| Part | Holds | Used by |
|---|---|---|
| **A. Definition** | The root cause it checks, when to use it, how well tested it is | Selector, reader |
| **B. Background** | How the kernel mechanism works; look-alike faults and how to tell them apart | Agent |
| **C. Dependencies** | Data it needs, tools and how to call them, events to cut | Harness |
| **D. Procedure** | 3-4 steps; each step's verdict decides the next step, a stop, or a handoff to another blueprint | Agent + harness |
| **E. Report** | What the final answer must contain | Agent, scoring |
| **F. Limits** | What it cannot see or was not tested on | Reader, agent |

## Fields of `blueprint.yaml`

Examples are from blueprint 8 (`Blueprint/latency/8_cpu_starvation/blueprint.yaml`).

| Part | Field | Meaning |
|---|---|---|
| A | `id` | Short name, e.g. `cpu_starvation` |
| A | `fault_type` | The label the agent reports when the fault is confirmed; scoring compares it with the true label |
| A | `title` | One-line title |
| A | `problem_class` | The kind of problem, e.g. "Latency (scheduling)"; free text today |
| A | `confirms` | The one root cause this blueprint confirms or rejects |
| A | `when_to_use` | When this is the right blueprint, and which blueprints cover nearby cases |
| A | `status` | How well it was tested, and what is still a first pass |
| B | `background` | The mechanism: how the kernel works here, what the fault does, what it looks like in the trace |
| B | `lookalikes` | Faults that look similar, and the check that tells each apart |
| C | `evidence` | The data it needs, e.g. a kernel trace only |
| C | `not_used` | The data it does not use, e.g. logs and metrics |
| C | `tools` | The tools it uses: `does` (what the tool measures) and `usage` (how to call it) |
| C | `vars` | Named shortcuts for commands, e.g. the list of events to cut from the trace |
| D | `facts` | Values the agent must collect on the way (victim thread, its core, longest wait); they fill the report |
| D | `start` | Name of the first step |
| D | `steps` | The procedure as a small flowchart (next table) |
| E | `report` | What the final answer must contain |
| F | `measured` | The limits: what it cannot see, and where its thresholds come from |

Inside each step:

| Field | Meaning |
|---|---|
| `kind` | `fixed`: the harness runs the commands itself. `guided`: the agent chooses the commands |
| `goal` | What this step must find out |
| `run`, `extract` | Fixed step: the exact commands, and patterns that pull values (e.g. the trace date) from their output |
| `suggested` | Guided step: commands the agent can use |
| `read` | How to read the tool output: columns, verdicts, mistakes to avoid |
| `sets` | Which `facts` this step fills in |
| `budget` | How many turns the agent gets for this step |
| `outcomes` | The possible results of the step (next table) |

Inside each outcome:

| Field | Meaning |
|---|---|
| `when` | The condition for this outcome, in plain words |
| `line` | The exact text the tool prints for it, e.g. `VERDICT: STARVED BY CROWD`; the harness matches it |
| `verdict` | What it means for the diagnosis: `confirmed`, `unconfirmed` or `inconclusive` |
| `next` | The step to go to |
| `stop` | End here, with this message |
| `handoff` | Pass the trace to another blueprint, e.g. `9_syscall_stall` |

## 4. How the agent uses it

```
trace -> selector picks a blueprint (or "normal")
      -> harness gives the agent one step at a time
      -> agent runs the tools; the tool prints the verdict
      -> verdict decides: next step / stop / handoff
      -> report -> scored against ground truth
```

- The agent sees one step at a time, not the whole blueprint.
- The tool makes the decision; the agent may disagree only with a logged reason.
- A script checks every blueprint: steps link, tools exist, verdict lines match the tools.

## 5. What is missing

| Idea | Today | Missing |
|---|---|---|
| **Definition** | Part A in all blueprints | No fixed category: 64 different labels for 75 blueprints |
| **Dependencies** | Part C lists tools and events | Tools are copied per folder (585 files, 92 unique); events needed are not checkable before a run |
| **Knowledge graph** | Links only in text; handoffs in 13 blueprints | No graph linking blueprints to categories, look-alikes, handoffs, tools and events |

**Proposal:**
1. Keep the six parts as fixed compartments.
2. Add a fixed category (one of 8: CPU, memory, disk, network, dependency, code, security, kernel/host).
3. One shared tool library; each blueprint declares its tools and events.
4. Structured look-alike and handoff links; a knowledge graph generated from all blueprints. The selector could walk it (CPU problem? which one?).
5. A short core the agent always reads (A, D, E); B and F read only when needed.

**Questions:**
- Are these the compartments you had in mind?
- Should the graph link only blueprints, or also kernel concepts (scheduler, page cache) and the events that show them?
- Is anything unclear for a first-time reader?
