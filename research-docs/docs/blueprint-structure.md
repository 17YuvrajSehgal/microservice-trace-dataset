# How a blueprint is organized: an explainer for first-time readers

Written 10-12-2026 for review before the blueprint format is locked (plan task T0.2).
It explains what a blueprint is, how we build it, how its parts are organized, and how the
agent uses each part. The last section says what the structure does **not** have yet, and
asks for input.

Best read next to one real blueprint, for example blueprint 8 (the case from the Montreal slides):
- human view: [`8_cpu_starvation/BLUEPRINT.md`](../../Blueprint/latency/8_cpu_starvation/BLUEPRINT.md)
- the structured source: [`8_cpu_starvation/blueprint.yaml`](../../Blueprint/latency/8_cpu_starvation/blueprint.yaml)

## 1. What a blueprint is, in one paragraph

A blueprint is a **tested recipe for checking one root cause in a kernel trace**. Think of a
doctor's checklist for one disease, plus the lab tests that go with it. The checklist says
what to look at and in what order. The lab tests (our small Python tools) measure the trace
and print a clear answer, called the **verdict line** (for example `VERDICT: STARVED BY CROWD`).
An AI agent follows the checklist, runs the tests, and writes the report. One blueprint answers
one question only: "is it this cause, yes or no?" We have 75 blueprints (0 to 74), one per
problem, such as a CPU quota on a container, a thread starved of CPU, or a full disk.

Why we need it: a senior engineer knows where to look in a huge kernel trace, but that
knowledge stays in their head. A general AI agent without it does badly on kernel-level
faults. The blueprint writes the expert's method down in a form both a person and an agent
can follow.

## 2. How we build one (the short version of `Blueprint/latency/METHOD.md`)

Every number in a blueprint comes from a measurement on our labelled runs, never from memory.

1. **Mechanism.** Write down what the fault does inside the kernel and which trace events should show it.
2. **Contrast.** In one labelled run, measure that signal inside the fault and before it. If there is no clear difference, we stop.
3. **Decision tool.** Write a small tool that measures the signal and prints one verdict line. All thresholds are named constants.
4. **Own-family check.** Run the tool on every run of this problem. Each miss must be explained.
5. **False-alarm sweep.** Run the same tool on every other run (other problems and healthy runs). Each false alarm is either fixed (the rule was too loose) or documented as a real look-alike.
6. **Write the text** in the fixed structure below.
7. **Agent check.** The agent runs the blueprint on labelled runs. When it goes wrong, we fix the text, never the tool.

## 3. How a blueprint is organized

Each blueprint is one folder:

| File | What it is |
|---|---|
| `blueprint.yaml` | **The one source.** Every section below lives here, in a fixed structure |
| `BLUEPRINT.md` | The human-readable view, generated from the yaml (`agent/bp_render.py`). Never edited by hand |
| `tools/` | The blueprint's measurement tools |
| `RESULTS.md` | The evidence: per-run results of steps 4 and 5, and the history of every rule change |

The yaml has the same sections in all 75 blueprints. They fall into six groups:

| Group | Sections | What it holds (example from blueprint 8) | Who uses it, and why it exists |
|---|---|---|---|
| **A. Identity / definition** | `id`, `title`, `problem_class`, `confirms`, `when_to_use`, `status` | The one root cause it checks ("a thread waits for its CPU because too many equal-priority threads share its core"); when it applies ("bare-metal box, no containers"); how well tested it is | The **selector** and the person reading it: to know if this is the right blueprint. `status` keeps us honest about how much it was tested |
| **B. Background knowledge** | `background`, `lookalikes` | How the Linux scheduler shares a CPU, how to read a priority in the trace; other faults that look similar and the check that tells them apart (e.g. "whole host busy: go to blueprint 2") | The **agent**, to understand what it sees. Look-alikes exist because agents (and people) confuse similar faults most often |
| **C. Inputs / dependencies** | `evidence`, `not_used`, `tools`, `vars` | Needs a kernel trace only; does not use logs or metrics; the six tools it calls and how to call them; the event lists to cut | The **harness** (the code around the agent): what data must be present and which tools to give the agent |
| **D. Procedure** | `facts`, `start`, `steps` | A small flowchart of 3-4 steps (check the trace, find candidates, measure the waits, rule out look-alikes). Each step has a goal, suggested commands, reading guidance, a step budget, and **outcomes**: which verdict line leads to which next step, a stop, or a **handoff** to another blueprint | The **agent and harness** together, one step at a time (section 4) |
| **E. Report** | `report` | What the final answer must contain: fault type, culprit, numbers, the verdict line word for word, what was ruled out | The **agent**, so every answer can be scored the same way |
| **F. Limits** | `measured` | What it cannot see (e.g. "cannot read the nice setting, only the priority in the trace"; "thresholds come from four traces") | The **reader and the agent**, so nobody claims more than was tested |

## 4. How the agent uses it

```
trace ──> selector ──> picks one blueprint (or "normal")
                          │
                          ▼
            harness walks the steps of blueprint.yaml, one at a time
              ┌──────────────────────────────────────────────┐
              │ gives the agent: this step's goal, suggested │
              │ commands, reading guidance, a short case file│
              │ agent: runs the tools, reads the output      │
              │ tool prints the VERDICT line                 │
              │ harness: matches it to an outcome ──> next   │
              │ step / stop / handoff to another blueprint   │
              └──────────────────────────────────────────────┘
                          │
                          ▼
              report (fixed fields) ──> scored against ground truth
```

Important details:
- The agent never gets the whole blueprint pasted in. It sees **one step at a time**, so its context stays small and focused.
- The decision is made by the **tool**, not guessed by the model. The model may disagree, but must give a reason, and that is logged.
- A "no" counts only for the part of the trace it was measured on. A rejection after one slice is sent back once.
- `agent/bp_check.py` checks every blueprint mechanically: steps link correctly, tools exist, every verdict line in the text is really printed by a tool, and every number in the text appears in the results.

## 5. What the structure does not have yet (where your idea fits)

| Your idea | What exists today | What is missing |
|---|---|---|
| **Definition** | Group A, in all 75 blueprints | `problem_class` is free text: 64 different values for 75 blueprints. There is no shared list of categories in the blueprint, although the dataset has 8 (CPU, memory, disk, network, dependency, code defect, security, kernel/host) |
| **Dependencies** | Group C lists each blueprint's tools and events | The tools are **copied** into every folder: 585 tool files, only 92 different tools (e.g. `extract_slice.sh` 75 times). Fixing a tool means fixing many copies. There is no explicit "needs these trace events" list that can be checked against a trace before running |
| **Knowledge graph** | Links between blueprints exist only inside text (`lookalikes`), plus formal `handoff` links in 13 blueprints | No machine-readable graph. A graph would connect: blueprint → category, blueprint → look-alike (with the check that separates them), blueprint → handoff, blueprint → tools → trace events, blueprint → evidence runs. The selector could walk it ("is it CPU? then which CPU problem?") instead of reading a hand-written list, and a new blueprint (written by people or by the planned authoring agent) would be checked for its place in the graph |

Our proposal, for discussion:
1. Keep the six groups above as the fixed compartments.
2. Add a fixed **category** (one of the 8) and sub-category to group A.
3. Move tools into **one shared tool library**; each blueprint lists the tools and the trace events it depends on, with versions.
4. Make look-alikes and handoffs **structured links**, and build the knowledge graph from all blueprints automatically, so it never goes out of date.
5. Split each blueprint into a short **core** the agent always reads (groups A, D, E) and parts read only when needed (B, F, evidence). This also keeps blueprints small and easier to maintain, which the industry partner asked for.

Questions for you:
- Are these the compartments you had in mind, or would you add or merge any?
- For the knowledge graph: should it only link blueprints (categories, look-alikes, handoffs, tools), or also hold general knowledge (kernel concepts such as "scheduler", "page cache", and which events show them)?
- Anything a first-time reader still finds unclear in a blueprint?
