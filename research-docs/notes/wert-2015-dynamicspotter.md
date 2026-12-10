# DynamicSpotter: automatic, experiment-based diagnostics of performance problems (2-page tool demo)

## Citation

- **APA:** Wert, A. (2015). DynamicSpotter: Automatic, experiment-based diagnostics of performance problems. In *ICPE'15*, Jan. 31–Feb. 4, 2015, Austin, Texas, USA (pp. 105–106). ACM. https://doi.org/10.1145/2668930.2693844
- **In-text:** (Wert, 2015)
- **PDF:** `research-docs/papers/blueprint-references/prof-recommendation/4dynamicspotter-paper.pdf`
- **Version:** Published version (ACM, printed page numbers 105–106; PDF pages 1–2 = printed pages 105–106). It is an **invited demonstration paper**, 2 pages, not a full research paper (title line, p. 105). The full method and its evaluation are in two earlier papers it cites: Wert, Happe & Happe, ICSE'13 [8], and Wert, Oehler, Heger & Farahbod, QoSA'14 [9] (p. 106).
- **Cite key:** wert2015dynamicspotter

```bibtex
@inproceedings{wert2015dynamicspotter,
  author    = {Alexander Wert},
  title     = {DynamicSpotter: Automatic, Experiment-based Diagnostics of Performance Problems},
  booktitle = {ICPE'15},
  year      = {2015},
  pages     = {105--106},
  publisher = {ACM},
  doi       = {10.1145/2668930.2693844}
}
```

First author and year confirmed from the PDF: single author Alexander Wert (Karlsruhe Institute of Technology), ICPE'15, 2015 (p. 105). The file name is correct.

## Why it matters for our paper (2–4 lines)

This is the closest older idea to our blueprint library. DynamicSpotter (DS) stores expert knowledge as a **taxonomy of performance problems used as a decision tree**, with one **detection heuristic per node** (experiments to run, data to gather, analysis rules) (p. 105). Our blueprints are the same shape (one problem type, a signal, a decision rule with a verdict) and our selector plus blueprint 0 play the role of the tree. Use it in related work and in the method section to say clearly what is new in ours: kernel traces, passive analysis of a recorded run, an LLM agent reading the procedure, and a measured evaluation.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Tool (invited demonstration paper, 2 pages) |
| Data source | Measurements from application instrumentation tools (AIM, Kieker, DiSL) and load generators (JMeter, Faban), plugged in by adapters (p. 106) |
| Scope (country, system, domain) | Enterprise software systems, in the testing phase of development (p. 105) |
| Period | Not given |
| Sample size (N, unit) | None. No experiment in this paper |
| Main method | Walk a taxonomy of performance anti-patterns top-down (symptom to root cause); at each node run that node's detection heuristic (experiments + data + rules) on the system under test (p. 105) |
| Evaluation (metric, baseline) | None in this paper. Points to case studies [8, 9] with "promising results" (p. 106) |
| Main finding (one line, with number) | No numbers. Claims fully automatic detection of known problem types and their root-cause locations; heuristics exist only for software bottlenecks and communication anti-patterns (p. 106) |

## Section-by-section notes

### Abstract (p. 105)

- Problem: performance problems hurt customers; they should be found, with root causes, in the testing phase, before operation.
- DS is a framework for **experiment-based** diagnosis that detects problems and root causes "fully automatically".
- Two extension ideas: adapters for external measurement tools, and an "extensible knowledge base" so new problem types can be added.

### 1. Introduction (p. 105)

- Claim: in practice, diagnosis is "a highly manual task" that needs performance-engineering expertise, so frequent, deep analysis is impractical. This is the same motivation we use for blueprints.
- DS automates three things: running series of performance tests, collecting measurements, and analysing them, to "scan" a system under test (SUT) for **known** types of problems and their root causes.
- It reuses existing tools for instrumentation, measurement and load generation.
- Target use: regular diagnostic runs, for example inside continuous integration.
- Open source on GitHub [2]. Accepted in 2014 into the SPEC Research Group's repository of recommended performance tools. This is a peer-review signal for the tool, not for its accuracy.

### 2. The diagnostics approach (p. 105)

This is the section that matters most for us.

- DS combines **software performance anti-patterns** (Smith & Williams [6]) with **systematic experimentation**.
- Anti-patterns share characteristics, so they can be arranged as a hierarchy: a **taxonomy** that goes from high-level symptoms down to specific root causes [8, 9].
- DS uses this taxonomy **as a decision tree** to search for problems.
- Each node has a **detection heuristic** that decides whether that problem exists in the SUT. A heuristic defines (a) the experiments to run, (b) the data to collect, (c) the analysis rules to apply.
- While walking the tree, DS writes a **report**: for each node, whether the problem exists, and where its root cause is located in the SUT.
- The tree itself is **not shown** in this paper. The node names, the edges and the actual rules are only in [8] and [9].

### 3. Architecture (pp. 105–106, Figure 1)

- Inputs: the taxonomy and the detection heuristics. They are "generic artifacts usually provided by performance experts" and meant to be reused across applications (p. 105). So the expert writes the knowledge once; the tool applies it.
- **DS Core:** coordinates instrumentation, measurement, data gathering and pre-processing, and analysis. It also runs the high-level loop over the taxonomy (pp. 105–106).
- **Experiment Execution:** automates the experiments. **Data Analysis:** applies each problem's detection rules (p. 106).
- Three **extension points** (adapters) (p. 106):
  - Load generator adapter (JMeter, Faban).
  - Instrumentation adapter (DiSL, Kieker, their own AIM). A generic **instrumentation description model (IDM)** separates "what to instrument" from the tool that does it.
  - Measurement adapter: controls collection and converts data into one common format.
- The chosen adapters define the **Measurement Environment**. The user describes it in a configuration and runs DS headless (DS Runner) or through an Eclipse plug-in (p. 106).
- Note the word "instrumentation" here means Java bytecode / application instrumentation (DiSL, Kieker, AIM). There is no OS or kernel data source.

### 4. Conclusion and future work (p. 106)

- DS "has been applied in multiple case studies [8, 9] showing promising results". No numbers given.
- The authors say themselves: because DS is a framework, its diagnostic power "highly depend[s]" on the available heuristics.
- Heuristics existing at the time: **software bottlenecks** and **communication performance anti-patterns** only.
- Future work: more heuristics, and more adapters (for example Kieker).

### 5. References (p. 106)

Nine references. The two to follow up for the actual tree and evaluation: [8] Wert, Happe, Happe, "Supporting swift reaction: automatically uncovering performance problems by systematic experiments", ICSE'13; [9] Wert, Oehler, Heger, Farahbod, "Automatic detection of performance anti-patterns in inter-component communications", QoSA'14. Also [6] Smith & Williams, anti-patterns, CMG 2002.

## Tables and figures explained

- **Figure 1, Architecture of DynamicSpotter (p. 106).** Viewed as an image. It is a component diagram, not a result. Left: the DS User gives a configuration to the Runner or Eclipse plug-in. Middle: DS Core with Process Controller, Data Analysis and Experiment Execution. Right: the Performance Expert "provides" the Taxonomy on Performance Problems (drawn as a tree) and the Detection Heuristics (drawn as documents attached to the tree). Bottom: three extension points (load driver, measurement, instrumentation adapters) connect to load generators, measurement tools and instrumentation tools around the System Under Test. What it means for us: the picture shows the same split we have. An expert authors problem knowledge (tree + heuristics; for us blueprints + tools), and a generic engine applies it. In DS the engine is a fixed tree walker; in ours it is an LLM agent plus a selector.
- There are no tables and no result figures. The paper reports no numbers.

## Key findings to cite (with page numbers)

- DS uses a taxonomy of performance anti-patterns, from high-level symptoms to root causes, as a decision tree to search for problems (p. 105).
- Each taxonomy node has a detection heuristic that specifies experiments, data to gather and analysis rules (p. 105).
- The taxonomy and heuristics are generic artifacts "usually provided by performance experts" and meant for reuse (p. 105).
- The output is a report stating, per node, whether the problem exists and where its root cause is (p. 105).
- Only heuristics for software bottlenecks and communication anti-patterns exist; diagnostic power depends on the heuristics available (p. 106).
- DS was accepted into the SPEC RG repository of recommended performance evaluation tools in 2014 (p. 105).

## Quotable sentences

> "diagnostics of performance problems is a highly manual task which requires significant expertise in performance engineering, rendering frequent, thorough analysis of performance problems impractical." (p. 105)

> "DS utilizes the taxonomy as a decision tree in order to systematically search for performance problems." (p. 105)

> "a detection heuristic specifies a set of experiments to be executed, the data to be gathered and a set of analysis rules to be applied on the data." (p. 105)

> "As DS is a framework, the diagnostics capabilities highly depend on the detection heuristics available for DS." (p. 106)

## Methodology weaknesses and things glossed over

- **No evaluation at all.** "Promising results" (p. 106) with no metric, no dataset, no baseline. Any accuracy claim must be cited from [8] or [9], not from this paper.
- **The taxonomy is not shown.** We cannot tell from this paper how deep it is, how many nodes it has, or what a heuristic's rule looks like (thresholds, statistics).
- **Tree walk assumptions not discussed.** A decision tree prunes: if a parent symptom test says "no", children are never tested. The paper does not say how DS handles a wrong "no" at a high node, or two problems at once. Our compound family (blueprint 69) is exactly this case.
- **Only known problem types.** DS scans for "known types" (p. 105). Problems outside the taxonomy are not found. Same limit as our blueprint library; the paper does not discuss it.
- **Active experiments need a test environment.** DS changes load and instrumentation on the SUT and reruns tests. That is fine in testing, but not possible on a production incident or a single recorded trace. Not discussed.
- **Cost of authoring heuristics** is not measured. Only two problem classes after years of work hints that writing heuristics is expensive.
- **Instrumentation overhead** (bytecode instrumentation during experiments) is not discussed, though it can change the timing being measured.

## Open questions the paper leaves

- How accurate is each node's heuristic, and how often does a wrong decision high in the tree hide the real cause? Our per-blueprint tools-only sweep and the wrong-blueprint agent runs measure the per-node and routing error directly. Yes, our work can answer this for our setting.
- Can the same heuristics work without active experiments, from one passive recording? Our work answers yes for kernel traces of labelled runs, within the 79 problems.
- How costly is it to add a new problem type? We could report blueprint authoring effort (time, iterations of the agent-feedback loop).
- What happens with two problems at once? Our compound runs (blueprint 69) can speak to this.
- Does it work on OS-level causes (CPU caps, scheduling, I/O, network)? DS has no OS data. Our kernel-trace blueprints cover these.

## How we can use it

- **Related-work sentence (draft):** "Encoding expert diagnosis knowledge as reusable, per-problem detection rules is not new: DynamicSpotter organises performance anti-patterns into a taxonomy that it walks as a decision tree, applying one expert-written detection heuristic per node to a system under test (Wert, 2015). Our blueprints follow the same per-problem idea, but they work passively on a single kernel trace, are read and applied by an LLM agent rather than a fixed tree walker, and are evaluated on 1079 labelled runs."
- **Method to borrow:**
  - The explicit **symptom-to-root-cause hierarchy**. We have flat blueprints plus a selector and FAMILIES.md. Drawing our 74 blueprints as a tree (symptom at top, for example "latency up" then "CPU-bound vs waiting vs network vs I/O", then specific cause) would make the selector's logic easy to explain in the paper and easy to compare with DS. Blueprint 0 (host triage) is already a small version of a DS node: one screen that routes to blueprints 8–11.
  - The **per-node report**: "for each node, present or not, and where". Our verdict lines already do this; running every blueprint's tool (tools-only sweep) is the flat version of DS's full tree walk.
  - The split "expert authors knowledge, engine applies it" (Figure 1) is a clean way to frame our architecture figure.
- **Mapping of DS's two heuristic classes to our blueprints (my mapping, not the paper's):**
  - "Software bottlenecks" (p. 106) roughly match our lock and pool blueprints: 25 code_lock_contended, 6 conn_pool_exhaustion, 30 db_table_lock, 63 db_deadlock, 14 deadlock, 49 code_blocking_wait, 11 priority_inversion.
  - "Communication performance anti-patterns" (p. 106) roughly match 50 code_chatty_calls, 23 code_n_plus_one, 37 code_large_payload, 45 code_conn_churn, 61 retry_storm.
  - Our resource-cap, scheduling, kernel I/O and network families (1–5, 8–10, 26, 33, 57–58, 65–68, 7, 40, 46, 51, ...) have no DS counterpart, because DS has no OS data.
  - The exact DS node names are in [8]/[9]; the mapping above should be rechecked against the real tree.
- **Compare with our results:** Nothing numeric to compare; this paper has no results. Compare design only.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids checked. Threats a reviewer could raise from this paper:
  - "Blueprints are DynamicSpotter's heuristics again, with an LLM added. What does the LLM give?" Answer with the agent vs tools-only comparison and the no-blueprint / wrong-blueprint runs.
  - "A decision tree is deterministic and cheap. Why pay LLM cost?" Our cost section and the selector results must show what the agent adds (handling unclear verdicts, reading evidence, writing explanations) over a fixed rule walk.
  - "Only known problem types are found." Same limit as DS; state it as a limit and show the no-blueprint condition.
  - "Expert authoring does not scale." DS stopped at two problem classes (p. 106); we have 74 blueprints. Reporting how they were authored (and with what help) answers this.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Real link, at the design level. DS is a pre-LLM, rule-based ancestor of "expert knowledge as per-problem diagnosis procedures", the core idea of our blueprints, and its taxonomy-as-decision-tree is the same job our selector and blueprint 0 do. Differences: DS uses application (Java bytecode) instrumentation and active load experiments in a test environment; we use passive LTTng kernel traces of a recorded run. DS has no kernel tracing, no LLM, and no published accuracy in this paper.

## To verify

- Full proceedings title of ICPE'15 (the PDF only prints "ICPE'15, Jan. 31–Feb. 4, 2015, Austin, Texas, USA"). Likely the 6th ACM/SPEC ICPE, not confirmed here.
- The actual taxonomy (nodes, edges, rules) and any accuracy numbers: read [8] Wert, Happe & Happe, ICSE'13, and [9] Wert et al., QoSA'14. The supervisor's "decision tree of performance problems" is described in those, not drawn in this paper.
- Whether the GitHub repository (sopeco.github.io/DynamicSpotter, p. 106) still exists and contains the taxonomy file.

## Terms

- Performance anti-pattern: a common bad design or coding habit that causes slow software, with a known fix (from Smith & Williams).
- Taxonomy: a tree that groups problem types, from broad symptoms at the top to specific causes at the leaves.
- Detection heuristic: an expert-written rule set for one problem type that says which experiments to run, what data to collect, and how to decide if the problem is present.
- Experiment-based diagnosis: finding a cause by running controlled tests on the system (for example changing the load) and comparing results, rather than only reading data already recorded.
- System under test (SUT): the application being tested and diagnosed.
- Extension point / adapter: a plug-in slot in a framework where a small piece of code connects an outside tool (a load generator or monitor).
- Instrumentation: adding probes to a program (here, to Java bytecode) so it reports timing and events.
- Load generator: a tool (such as JMeter) that sends many simulated user requests to a system.
- SPEC Research Group: a group of the Standard Performance Evaluation Corporation that reviews and lists recommended performance tools.
