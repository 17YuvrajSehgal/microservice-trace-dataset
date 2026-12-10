# How a blueprint is organized

For review before the blueprint format is locked. Example to read alongside:
blueprint 8 ([readable view](../../Blueprint/latency/8_cpu_starvation/BLUEPRINT.md), [source file](../../Blueprint/latency/8_cpu_starvation/blueprint.yaml)).

## 1. What it is

A blueprint is a tested method for checking **one root cause** in a kernel trace: a checklist
plus small tools that measure the trace and print a yes/no **verdict line**
(e.g. `VERDICT: STARVED BY CROWD`). An AI agent follows the checklist, runs the tools and writes
the report. We have 75 blueprints, one per problem.

Why: expert knowledge of where to look in a trace stays in engineers' heads, and a general AI
agent does badly on kernel-level faults without it.

## 2. How we build one

1. **Mechanism:** what the fault does in the kernel, and which events show it.
2. **Contrast:** measure that signal in one run, inside and before the fault.
3. **Tool:** write a tool that prints one verdict line.
4. **Own runs:** run it on every run of this problem.
5. **False alarms:** run it on all other runs, including healthy ones.
6. **Text:** write the blueprint in the fixed structure below.
7. **Agent check:** the agent runs it; errors are fixed in the text, never in the tool.

Every number in a blueprint comes from these measurements.

## 3. Structure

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
