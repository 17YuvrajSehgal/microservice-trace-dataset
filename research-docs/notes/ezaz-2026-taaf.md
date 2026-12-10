# TAAF: kernel trace -> State System -> query-specific knowledge graph -> LLM answer

## Citation

- **APA:** Ezaz, A., Khodabandeh, G., Babaei, M., & Ezzati-Jivan, N. (2026). TAAF: A trace abstraction and analysis framework synergizing knowledge graphs and LLMs. arXiv:2601.02632v1 [cs.SE]. (Accepted for publication at ICSE 2026.) https://doi.org/10.1145/3744916.3787832
- **In-text:** (Ezaz et al., 2026)
- **PDF:** `research-docs/papers/round1/Ezaz_2026_TAAF.pdf`
- **Version:** arXiv preprint arXiv:2601.02632v1, 6 Jan 2026 (p. 1). The paper says "Accepted for publication at ICSE 2026. DOI: 10.1145/3744916.3787832" (p. 1). 12 PDF pages, no appendix. Page numbers here are PDF pages 1-12. The ICSE proceedings page range is not printed, so it may differ.
- **Cite key:** ezaz2026taaf

```bibtex
@inproceedings{ezaz2026taaf,
  author    = {Ezaz, Alireza and Khodabandeh, Ghazal and Babaei, Majid and Ezzati-Jivan, Naser},
  title     = {TAAF: A Trace Abstraction and Analysis Framework Synergizing Knowledge Graphs and LLMs},
  booktitle = {Proceedings of the IEEE/ACM International Conference on Software Engineering (ICSE 2026)},
  year      = {2026},
  pages     = {},
  doi       = {10.1145/3744916.3787832},
  note      = {arXiv:2601.02632}
}
```

## Why it matters for our paper (2-4 lines)

Same lab as ours (Ezzati-Jivan, Brock), same data type (LTTng kernel traces), same idea of "do the heavy work with deterministic code, give the LLM a small structured summary". It is the closest prior work for the claim "an LLM can reason over kernel traces if the trace is abstracted first". But it answers descriptive questions (which thread ran most on CPU 1), not root causes, and it encodes no diagnosis procedure. Use in intro (motivation), related work (LLM + kernel traces), method (why tools compute and the LLM reads), and discussion (blueprints vs. data-only grounding). Its own future work is "embedding TAAF into autonomous agent workflows" (p. 11), which is where our paper sits.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + benchmark (TraceQA-100) |
| Data source | Public LTTng kernel traces of the SciMark 2.0 Java benchmark (Zenodo), about 34 M kernel events (p. 5) |
| Scope (country, system, domain) | One Java CPU benchmark on Linux; scheduling only (thread-CPU questions) (p. 2, p. 5) |
| Period | Not stated |
| Sample size (N, unit) | 100 questions; 3 repeats; Phase 1 = 5,400 scored answers; plus 2,100 in Phase 2 = 7,500 (p. 6). Conclusion says 7,800 (p. 11), inconsistent |
| Main method | Trace Compass State System (interval index) -> per-question knowledge graph in JSON + schema prompt -> LLM (p. 3-5) |
| Evaluation (metric, baseline) | Weighted accuracy on a 0 / 0.5 / 1 rubric, scored by the authors; entropy "consistency". Only baseline: raw State System numeric output to the same LLM (p. 6, p. 11) |
| Main finding (one line, with number) | The KG adds +8.67 to +31.17 percentage points over raw State System output, mean +21.5 pp; best o4-mini 95.5% on 1 s windows (p. 9, Fig. 5; p. 8, Fig. 4) |

## Section-by-section notes

### Abstract
- Problem: kernel traces are huge; tools give fixed analyses; custom questions need hand-written scripts (p. 1).
- TAAF builds a time-indexed KG of threads, CPUs, resources; an LLM answers natural-language questions over a query-specific subgraph (p. 1).
- New benchmark TraceQA-100: 100 questions on real kernel traces (p. 1).
- Claim: "improves answer accuracy by up to 31.2%, particularly in multi-hop and causal reasoning tasks" (p. 1). The 31.2 is in percentage points (31.17 pp, Fig. 5, p. 9). No causal questions are in the benchmark (see weaknesses).

### 1. Introduction
- Lists Zipkin, Jaeger, LTTng, Trace Compass; says interpretation needs OS expertise; users must use rigid charts or write scripts (p. 1).
- Three difficulties: volume (hundreds of millions of events, does not fit an LLM context), multi-dimensional entities, long-range correlation and raw numeric fields with no meaning attached (p. 1).
- Motivating scenario: latency spike on CPU_1; engineer asks which thread ran most in [t1, t2] and how many distinct threads ran there. "Here teams follow playbooks that first identify the top consumer on the affected CPU then measure diversity" (p. 1). Prior work "reports 15-45 minutes per investigation [23]" (p. 1). Ref [23] is the 2013 State System paper; I am not sure it contains that number (to verify).
- Note: the paper names the playbook idea but does not encode the playbook. The playbook stays with the human; TAAF answers one step at a time.
- Three research aims: how KGs can model temporal multi-dimensional traces; whether indexed outputs beat raw logs; how KG + LLM affects accuracy and explainability (p. 2).
- Contributions: framework, trace-to-graph method, TraceQA-100, up to 31% gain on GPT-4o, GPT-4.1 nano, o4-mini (p. 2). Code and data released on an anonymous link (p. 2, footnote 1).
- The name is expanded two ways: "Trace Abstraction and Analysis Framework" (title, p. 1) and "Trace Abstraction and Analysis with Foundation models" (p. 1, p. 3). Small inconsistency.

### 2. Related Work
- 2.1 Trace abstraction: phase segmentation and sampling (Pirzadeh), Sage hierarchical abstraction (Feng et al.), summarization and Utilityhood (Hamou-Lhadj), comparison of reduction techniques (Cornelissen). Trace Compass State System = time-indexed attribute-value intervals with interval trees. Gap claimed: "they lack semantic structuring" and flexible user queries (p. 2).
- 2.2 KGs: static, temporal, multimodal types (Liang et al.). Claim: few systems build KGs dynamically from execution traces (p. 2).
- 2.3 LLMs: token limits, opaque knowledge, hallucination, weak on graphs and tables (p. 2).
- 2.4 LLM-KG integration: RAG over subgraphs, entity-aware embeddings, QA-GNN, adapters/LoRA/instruction prompts (p. 2-3).
- Missing from related work: no AIOps/RCA work, no LLM agent work, no log/trace LLM RCA papers (RCACopilot, RCAgent, etc.). The paper positions itself as trace comprehension, not RCA.

### 3. Methodology
- 3.1 Three challenges: many time scales, multi-entity interactions, no semantics in raw data. Also, frankly: "We also wanted to see how far we could go in trace analysis with LLMs and knowledge graphs" (p. 3).
- 3.2 Pipeline T -> S -> G -> A: raw trace, State System, knowledge graph, answer (p. 3).
- 3.3 Layer 1: trace events (type, timestamp, components) are mapped by per-event-type deterministic rules into the State System S = (Q, H). Q = "quarks" (integer ids for attribute paths like /CPU/2/Thread/5130). H = history tree of intervals <t_start, t_end, quark, value> (p. 3-4). Point and range queries run in log time of trace size (p. 4). This is the existing Trace Compass machinery (Montplaisir et al. 2013), not new.
- 3.4 Layer 2: for a question q, TAAF picks relevant quarks and intervals and builds G_q = (nodes, labelled directed edges, edge weights, time scopes) (p. 4-5). Example labels: executes_on, reads_from, holds_lock (p. 5). Example: "How long did Thread 5130 run on CPU 2" -> two nodes, one executes_on edge weighted 5.25 s (p. 5). The paper does not say how the relevant quarks are picked from the natural-language question (by rules, by hand, or by an LLM). This is the key step and it is not described.
- Figure 2 shows the real KG shape: thread and CPU nodes, edge "used_cpu" with sum_accumulated_times_ns, edge_occurrence_count, accumulated_times, time_per_occurrence; CPU node attributes busy_time_ns, num_unique_threads, total_edge_occurrences (p. 4). So the graph already holds aggregates.
- 3.5 Layer 3: JSON {schema, graph, user query} sent to the LLM (p. 5). Schema = node and edge types and the meaning of attributes. Claimed model-agnostic; "schema-conditioned inputs significantly improve factual precision" (p. 5). Claims it supports "performance diagnosis, behavioral explanation, and root cause investigation" (p. 5), but none of these is evaluated.

### 4. Empirical Evaluation
- 4.1 TraceQA-100: LTTng traces of SciMark 2.0 (about 34 M kernel events). Slices of 1 s, 10 s, 100 s at start, mid, end (p. 5). Questions: two experts draft independently, peer review, third expert writes reference answers with hand-written Trace Compass scripts, disagreements adjudicated; tagged single-hop or multi-hop (p. 5). 100 questions = 40 explanatory, 30 multiple-choice, 30 true/false; 50/50 hop split; 9 slices -> 900 question-slice pairs (p. 5). Answer scripts re-run in CI (p. 6). Claimed "first public benchmark that pairs large-scale kernel traces with expert-verified QA tasks" (p. 6).
- 4.2 Setup: three representations (Table 2): events-only (raw events, over 10^7, exceeds context, "qualitative" only), Baseline (State System numeric values), TAAF (KG) (p. 6-7). Each (question, representation, model) sampled 3 times -> 300 scored responses per configuration (p. 6). "All runs execute on a single GPU node"; the 100 s trace runs end-to-end (index + KG + inference) in under 40 s (p. 6). Models are called by API, so the GPU-node remark is unclear.
- Scoring: 0, 0.5, 1. Accuracy = weighted mean x 100. Consistency = (1 - entropy of score frequencies / log2 3) x 100 (p. 6). Who scores is only said in threats: "Author-labeling" (p. 11).
- Models: GPT-4.1 nano, GPT-4o, o4-mini (reasoning=high). Same prompt and few-shot examples. Temperature 0.5 (p. 6). The few-shot examples are not shown.
- Cross-family probe: Gemini 2.5 Pro, Gemini 2.5 Flash, Claude Opus 4.1, Claude Haiku 4.5 (p. 6).
- 4.3 Seven RQs. Phase 1 (RQ1-RQ4): 3 models x 3 windows, mid-trace only, TAAF vs Baseline, 9 x 2 x 300 = 5,400 (p. 6). Phase 2 (RQ5-RQ7) fixes GPT-4o: RQ5 schema on/off on mid 1 s (300), RQ6 start vs end at 10 s (600), RQ7 four temperatures on mid 10 s (1,200). Total 7,500 (p. 6).
- Note: only the mid slices are used in Phase 1. Start/end slices are used only in RQ6 with one model. So most of the "900 pairs" are never used in the main grid.
- 4.4 RQ1 (question type, hop): KG helps in every cell. T/F multi-hop 49.51 -> 79.63 (+30.12 pp); explanatory multi-hop 37.22 -> 61.11 (+23.89 pp); best T/F single-hop 90.99 (p. 7-8, Fig. 3). Averaged over all three models.
- RQ2 (window length): accuracy falls as the window grows. TAAF: o4-mini 95.5 -> 92.0 -> 90.17; GPT-4o 79.83 -> 79.33 -> 76.83; nano 60.5 -> 50.5 -> 51.33. Baseline: o4-mini 73.83 -> 65.0 -> 59.0; GPT-4o 58.17 -> 53.5 -> 47.67; nano 49.33 -> 37.5 -> 42.67 (p. 8, Fig. 4). Authors call the nano uptick at 100 s "speculative" (p. 8).
- RQ3 (KG gain): +8.67 (nano, 100 s) to +31.17 (o4-mini, 100 s), mean 21.5 (p. 9, Fig. 5). KG mainly turns 0 and 0.5 into 1 (Fig. 6, p. 9).
- RQ4 (models): o4-mini best at every window; GPT-4o about 15 pp lower; nano 50-60% (p. 9). Cross-family at 1 s mid, TAAF only: Gemini 2.5 Pro 95.83, Gemini 2.5 Flash 89.50, Claude Opus 4.1 87.67, Claude Haiku 4.5 73.67 (p. 9).
- 4.5 RQ5 (schema): no schema 71.7%, with schema 79.8% (+8.1 pp), GPT-4o, 1 s mid (p. 10, Table 4).
- RQ6 (window position): start 77.0, mid 79.3, end 81.5 (p. 10, Fig. 8). Explained by warm-up being more transient.
- RQ7 (temperature): accuracy 82.50 (0.1), 77.67 (0.3), 79.33 (0.5), 77.17 (0.7), 78.00 (0.9) (p. 10, Fig. 9). Consistency best at 0.1, worst at 0.9 (p. 10-11).
- 4.6 Discussion: KG gives structure, short windows limit noise, schema helps cheaply. Weak spots: explanatory multi-hop and long windows (p. 11).

### 5. Threats to Validity
- Construct: only 100 hand-made SciMark questions; misses fast context switching, nested interrupts. Coarse 3-level rubric (p. 11).
- Internal: "Author-labeling may bias scores", no inter-annotator agreement reported. Large graphs exceed context; they "truncate edge attributes as needed" (p. 11). It is not said how often truncation happened.
- External: SciMark on Linux only; API models change silently. Global unbounded queries make KGs too large. LLMs still skip steps or make arithmetic slips on multi-step aggregation even with a correct KG (p. 11).
- Conclusion: only 3 samples, no paired tests; only one baseline (raw State System), no summary or static-graph baselines (p. 11).

### 6. Conclusion and Future Work
- Restates: "Across 7,800 responses ... improved weighted accuracy by an average of 21.5%, reaching up to 95.5%" (p. 11). 7,800 conflicts with 7,500 on p. 6.
- Says temperatures 0.1-0.3 are a good trade-off (p. 11), though the main grid used 0.5.
- Future: temporal KGs, "embedding TAAF into autonomous agent workflows", production-scale systems to "surface real bugs", RAG / hierarchical prompting, latency profiling of each stage (p. 11).

### References
- 35 references (p. 12). Several lab-community works: Montplaisir et al. 2013 State System [23], Wininger et al. 2017 declarative stateful analysis [31], Kabamba et al. Node Compass [17].

## Tables and figures explained

- **Figure 1 (p. 4, viewed as image):** architecture. Raw trace -> Trace Compass State System -> n State System queries -> retrieved timestamped data (history tree) -> Knowledge Graph Builder -> graph + graph schema -> prompt engineering + LLM -> response. One pass. No loop, no tool calls by the LLM.
- **Figure 2 (p. 4, viewed):** example KG from a 1 s window: 4 CPU nodes, 7 thread nodes, used_cpu edges. Edge holds sum_accumulated_times_ns = 15,526,381,889 and two occurrences. CPU_2 node holds busy_time_ns = 133,961,474,640 and num_unique_threads = 2. Meaning: the graph is not raw relations. It is pre-aggregated statistics. Many benchmark answers can be read directly from one attribute.
- **Table 1 (p. 7):** six sample questions, e.g. "total accumulated CPU time for thread 5130 on CPU 0" (ref 5,247,200 ns), "Which CPU served the most number of distinct threads?" (CPU_0), "CPU 2 total busy time > 1e11 ns" (False). All are scheduling aggregation lookups. None asks "why".
- **Table 2 (p. 7):** three inputs. Events-only "Exceeds context limits; produces incoherent answers. Retained only to illustrate the need for abstraction." So there is no measured raw-trace baseline.
- **Table 3 (p. 7):** per model x window x question type x hop, the % of 0 / 0.5 / 1 scores and accuracy, baseline vs TAAF. Examples: GPT-4o 1 s T/F single-hop 84.17 -> 95.67; o4-mini 10 s T/F single-hop 94.17 -> 99.17; nano 1 s explanatory multi-hop 28.33 -> 43.33. Meaning: the gain is largest where the baseline is weak (nano and multi-hop), and o4-mini is already strong on the baseline for simple questions. Some 100 s cells have percentages like 15.97 or 49.03 that do not fit a denominator of 150 per cell, so some cells seem to have a different number of scored answers (dropped or truncated answers?). Not explained.
- **Figure 3 (p. 8, viewed):** heat maps, averaged over models. No KG: explanatory 37.22 (multi) / 51.85 (single); MC 54.32 / 60.62; T/F 49.51 / 77.28. With KG: 61.11 / 75.00; 72.10 / 76.54; 79.63 / 90.99. Axes say "Multi-Hub / Single-Hub", text says hop. Caption mentions white gain text that is not visible in the image. Meaning: the KG helps multi-hop more (+23.9 to +30.1 pp) than single-hop on MC (+15.9 pp). Multi-hop answers need combining several entities, which the KG partly pre-combines.
- **Figure 4 (p. 8, viewed):** accuracy vs window, six lines. TAAF lines are flatter than baseline lines. Meaning: as input grows, the raw State System dump hurts more than the compact KG. But all lines only have 3 points and 300 answers each.
- **Figure 5 (p. 9, viewed):** KG gain per model-window: nano 11.17 / 13.00 / 8.67; GPT-4o 21.67 / 25.83 / 29.17; o4-mini 21.67 / 27.00 / 31.17 (1 s / 10 s / 100 s). These are percentage points. Meaning: stronger models get more from the KG; the weakest model gets the least, and its gain does not grow steadily with window size, contrary to the RQ3 box ("The lift grows steadily", p. 9).
- **Figure 6 (p. 9, viewed):** stacked 0/0.5/1 bars. E.g. o4-mini 1 s: score 1 goes from 66.00% to 93.67%. Meaning: KG mostly removes wrong answers, not just partial ones.
- **Figure 7 (p. 9, viewed):** radar chart, TAAF 1 s mid. Gemini 2.5 Pro 95.83, Gemini 2.5 Flash 89.50, Claude Opus 4.1 87.67, Claude Haiku 4.5 73.67, GPT o4-mini 95.50, GPT-4o 79.83, GPT-4.1 nano 67.33. The nano value 67.33 in Fig. 7 does not match the 60.50 in Fig. 4 for the same setting. Also no baseline was run for Gemini/Claude, so the probe cannot show that the gain "comes from the TAAF graph grounding rather than vendor specifics" (p. 9). It only shows other models also score well on the KG input.
- **Table 4 (p. 10, viewed):** schema. No schema: 0 = 20.0%, 0.5 = 16.7%, 1 = 63.3%, acc 71.7%. With schema: 18.7 / 3.0 / 78.3, acc 79.8%. Meaning: the schema mostly turns partial answers into full ones (0.5 share drops from 16.7 to 3.0); the wrong-answer share barely moves (20.0 to 18.7). So describing what fields mean makes answers more complete, not much more correct. One model, one slice, 300 answers.
- **Figure 8 (p. 10, viewed):** window position, GPT-4o, 10 s: 77.0 / 79.3 / 81.5. A 4.5 pp spread on 300 answers each, no confidence interval, so it may be noise.
- **Figure 9 (p. 10, viewed):** temperature. Accuracy line is not monotonic (82.5, 77.67, 79.33, 77.17, 78.0). Consistency axis runs 33-40%; values roughly 40 (0.1), 37 (0.3), 39 (0.5), 38 (0.7), 33 (0.9) read from the plot. Meaning: a 5 pp spread with a zig-zag pattern looks like sampling noise; claims about a best range are weak. Consistency of only 33-40% is low but not discussed. Text says four temperatures for RQ7 (p. 6) but plots five (p. 10).

## Key findings to cite (with page numbers)

- KG grounding beats raw State System output in all nine model-window cells, +8.67 to +31.17 pp, mean +21.5 pp (p. 9).
- Best: o4-mini with KG, 95.5% (1 s) to 90.17% (100 s) (p. 8).
- Baseline accuracy falls faster with window length than TAAF, e.g. o4-mini -14.83 pp vs -5.33 pp from 1 s to 100 s (p. 8).
- Schema (meaning of node/edge fields) adds +8.1 pp for GPT-4o (71.7 -> 79.8) (p. 10).
- Raw kernel events (over 10^7) do not fit in context; events-only gives "incoherent answers" (p. 7).
- Even with a correct KG, models "may skip steps or make small arithmetic slips" on multi-step aggregation (p. 11).
- Hardest category: explanatory multi-hop, 37.22% baseline, 61.11% with KG (p. 8).
- End-to-end under 40 s for a 100 s trace slice (p. 6).

## Quotable sentences

> "Existing tools rely on predefined analyses, and custom insights often require writing domain-specific scripts, which is an error-prone and time-consuming task." (p. 1)

> "Here teams follow playbooks that first identify the top consumer on the affected CPU then measure diversity to decide whether to pursue one thread or investigate system wide pressure." (p. 1)

> "Even short runs can produce hundreds of millions of events, which cannot fit in memory or in the context window of a large language model (LLM)." (p. 1)

> "We observed even with a correct KG context, models sometimes fail on multi-step aggregation." (p. 11)

> "Looking forward, promising directions include integrating temporal knowledge graphs for continuous reasoning and embedding TAAF into autonomous agent workflows." (p. 11)

## Methodology weaknesses and things glossed over

- **The KG holds the answers.** Nodes and edges carry pre-computed sums, counts and busy times (Fig. 2, p. 4). Many questions (Table 1, p. 7) are a direct lookup of one such attribute. The baseline gets raw State System numbers and must aggregate itself. So "KG vs no KG" is partly "pre-aggregated vs not pre-aggregated", not "graph structure vs no structure". A "flat table of the same aggregates" baseline is missing; the authors admit only one baseline (p. 11).
- **How G_q is built from a question is not described.** Selecting "relevant quarks" (p. 5) needs to know which entities and window the question is about. If this is done by hand or with the answer in mind, the KG step leaks the answer's scope. Not stated.
- **Not RCA.** All questions are thread-CPU scheduling statistics on one benchmark. No fault, no root cause, no "why". The abstract claims gains "particularly in multi-hop and causal reasoning tasks" (p. 1), but no causal question type exists in the benchmark. Edge labels like reads_from and holds_lock (p. 5) are named but Fig. 2 and Table 1 only show CPU usage.
- **One trace, one workload.** SciMark 2.0 Java, a public trace from Zenodo (p. 5, ref [5]). Few CPUs (Fig. 2 shows 4). The Phase 1 grid uses only mid-trace slices.
- **Scoring by authors, no agreement measure, no blinding stated** (p. 11). The judge may know which condition produced the answer.
- **Statistics.** 3 samples per item, no confidence intervals, no tests (p. 11). RQ6 (4.5 pp) and RQ7 (5 pp zig-zag) differences are within likely noise.
- **Number inconsistencies:** 7,500 (p. 6) vs 7,800 (p. 11) total responses; four (p. 6) vs five (p. 10) temperatures; nano 1 s TAAF 60.50 (Fig. 4) vs 67.33 (Fig. 7); "spread about 4%" vs "+4.5%" (p. 10); cross-family models described as "one flagship and one reasoning-tuned model per family" (p. 9) but labelled flagship-reasoning vs fast (p. 6). The RQ2 box says "All models peak on the 1-second slice; noise accumulation outweighs extra context beyond 10s" (p. 8), but nano rises from 10 s to 100 s. The RQ3 box says the lift "grows steadily" (p. 9) but the nano lift is 11.17, 13.00, 8.67.
- **"Up to 31.2%" and "21.5%"** are percentage points, not relative gains. Readers may read them as relative.
- **Cross-family probe has no baseline arm** (p. 9), so it cannot support "the accuracy comes from the TAAF graph grounding rather than vendor specifics".
- **Consistency metric is unclear.** P_i is the "empirical frequency of score i" (p. 6), likely over all answers, not per question across repeats. Then it measures how skewed the score distribution is, not stability across repeated runs. Values of 33-40% (Fig. 9) are not interpreted.
- **No cost or token report.** No token counts for baseline vs KG prompts, no API cost. "Single GPU node" (p. 6) while models are API-hosted is unclear.
- **Truncation** of edge attributes when context overflows (p. 11) is not quantified, and it may hit the 100 s cells (which also have odd denominators in Table 3).
- **Few-shot examples** are used (p. 6) but not shown; possible overlap with test questions is not ruled out.
- **Citation for "15-45 minutes per investigation"** points to the 2013 State System paper [23] (p. 1, p. 12). I am not sure that paper reports this number.

## Open questions the paper leaves

- Does KG grounding help diagnose a real performance problem (root cause), not just answer counting questions? Our work answers this in a different way: we test root-cause accuracy on 79 labelled problems.
- Is the gain from graph structure or from pre-aggregation? We could test this: give our agent the same numbers as a table vs as a graph. Not planned now.
- How does the LLM know which question to ask the trace? TAAF needs a human to pose each question. Our blueprints and selector decide which checks to run. Our work answers this.
- Does it work on multi-service systems and fault traces (I/O, network, locks, memory)? Our dataset (Sock Shop, Train Ticket, controlled programs) covers this.
- Held-out evaluation and leakage: the benchmark has no dev/test split. Our frozen protocol with a held-out test set answers this for our setting.
- Cost and latency per answer for real use. Our cost evaluation covers this.
- Inter-rater reliability for LLM answer scoring. Our verdicts are scored against labels, which avoids most of this.

## How we can use it

- **Related-work sentence (draft):** "Ezaz et al. (2026) show that LLMs can answer questions about LTTng kernel traces when the trace is first indexed and turned into a small query-specific knowledge graph, raising accuracy by 21.5 percentage points on average over raw state values. Their questions are descriptive scheduling queries posed one at a time by an analyst; our blueprints instead encode the diagnosis procedure itself, so the agent decides which checks to run and reaches a root cause."
- **Method to borrow:**
  - Their schema result (+8.1 pp, p. 10) supports our choice to explain each signal and verdict line in the blueprint. Cite it when we justify the "signal" and "evidence" sections.
  - Their finding that LLMs slip on multi-step arithmetic even with correct context (p. 11) supports our design that tools compute and print a verdict line, and the LLM does not add numbers.
  - The 3-level 0 / 0.5 / 1 rubric with repeats could be used for our explanation quality scoring, but with two raters and an agreement score, which they lacked.
- **Compare with our results:**
  - Their baseline (raw State System dump) vs TAAF (KG) is close to our "tool output without blueprint" vs "with blueprint" ablation. But their variable is data format; ours is procedural knowledge. Do not claim our gain is the same kind of effect.
  - Model tiering (reasoning models best, small models weakest, p. 9) is a pattern we can check in our model sweep.
- **What differs from blueprint-guided RCA (be exact):**
  - Task: TAAF = trace question answering (one descriptive question). Ours = root-cause diagnosis of a labelled problem.
  - Knowledge: TAAF encodes knowledge of the data (entities, relations, field meanings in a schema). Ours encodes expert diagnosis knowledge (root cause, mechanism, signal, decision rule, procedure, limits). TAAF mentions playbooks (p. 1) but leaves them to the human.
  - Control: TAAF is a fixed one-shot pipeline; the LLM never calls tools or chooses the next step. Ours is an agent that runs tools, guided by a blueprint, with a selector when the problem is unknown.
  - Data: one public SciMark Java trace, scheduling events only, mid-trace slices. Ours: 1079 runs across microservices and controlled programs, many kernel event groups.
  - Tooling: Trace Compass State System (Java). Ours: Babeltrace2-based per-blueprint tools.
  - Evaluation: author-scored answer accuracy, no held-out split, no cost. Ours: labels, tools-only sweep, correct/wrong/no blueprint, selector, end to end, cost, frozen dev/test.
- **Honest overlaps:**
  - Same lab and same supervisor, same trace source type (LTTng kernel).
  - Same core idea: deterministic code reduces the trace before the LLM sees it; raw events do not fit in context.
  - Both give the LLM a description of what the data means (their schema; our blueprint signal/evidence parts).
  - Both test several vendors (GPT, Gemini, Claude) and report reasoning models as strongest.
  - Both repeat runs (they use 3) because of LLM randomness.
  - Their future work "embedding TAAF into autonomous agent workflows" (p. 11) overlaps directly with what we do.
- **Threats a reviewer could raise against us based on it:**
  - "Why not use a TAAF-style KG/State System as the agent's view of the trace? Is the blueprint needed, or would good data structure be enough?" Our no-blueprint condition answers part of this; consider adding a "data schema only, no procedure" arm.
  - "Your tools pre-compute the answer, so the LLM only reads a verdict" is the same criticism we raise against TAAF's KG. We must show the agent value beyond reading the verdict line (selector, wrong-blueprint condition, multi-tool cases), or state the agent's role plainly.
  - "Same lab, prior ICSE paper on LLM + kernel traces": we must state the difference clearly in related work so it is not seen as incremental.
- **Weakness or reviewer comment of ours it helps fix:** PLAN.md reviewer ids are not filled in yet (R1.1 / T1.1 are placeholders), so no id can be linked. It helps with the "novelty vs prior LLM + kernel trace work" and "is the blueprint needed" comments.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link. It is an LLM over LTTng kernel traces, using the Trace Compass State System, from the same lab. It covers the "trace abstraction for LLMs" part of the thesis. It does not cover RCA, faults, multi-service systems, or agents; it names agents only as future work (p. 11). The thread-CPU scheduling questions match the kind of checks inside our CPU and scheduling blueprints (top consumer on a CPU, distinct thread count), so its questions are like single steps of our procedures.

## To verify

- ICSE 2026 page range and final title in the proceedings (only the DOI 10.1145/3744916.3787832 is printed, p. 1).
- Whether reference [23] (Montplaisir et al. 2013) really reports "15-45 minutes per investigation" (p. 1).
- Total response count: 7,500 (p. 6) or 7,800 (p. 11).
- GPT-4.1 nano 1 s TAAF accuracy: 60.50 (Fig. 4, p. 8) or 67.33 (Fig. 7, p. 9).
- How the query-specific KG scope is selected from the question (rules, manual, or LLM). Check the released code (anonymous link, p. 2).
- Consistency values in Fig. 9 are read from the plot, not printed in text; approximate.
- Whether the SciMark trace on Zenodo (ref [5]) is the lab's own earlier trace.

## Terms

- State System: a Trace Compass database that stores, for each system attribute (like "thread X on CPU 2"), which value it had during which time interval, so you can query any time quickly.
- Quark: an integer id that the State System gives to one attribute path, such as /CPU/2/Thread/5130.
- History tree: the tree inside the State System that stores the time intervals and values, so time-range queries run in logarithmic time.
- Knowledge graph (KG): a graph of typed entities (nodes) and named relations (edges), here threads and CPUs linked by "used CPU" edges with time totals.
- Query-specific knowledge graph: a small graph built only for one question, holding only the entities and time window that question needs.
- Graph schema: a short description given to the LLM that explains the node types, edge types and what each field means.
- Single-hop / multi-hop question: a question about one central entity and its neighbours vs. one that needs combining several entities (e.g., two CPUs).
- TraceQA-100: the paper's benchmark of 100 questions with reference answers over LTTng kernel traces of SciMark 2.0.
- SciMark 2.0: a small Java benchmark of numeric kernels (FFT, matrix work, etc.), used here only as a workload to trace.
- Weighted accuracy: the average of 0 / 0.5 / 1 scores turned into a percentage, so partial answers count half.
- Entropy-based consistency: a score from 0 to 100 that is high when the answer scores are concentrated on one value and low when they are spread out.
- Sampling temperature: an LLM setting that controls randomness; low values give more repeatable answers.
- Percentage point (pp): the plain difference between two percentages (60% to 70% is +10 pp), not a relative change.
