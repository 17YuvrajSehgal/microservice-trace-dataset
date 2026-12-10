# TraceAssist: code measures, the LLM explains (kernel trace questions)

## Citation

- **APA:** Patel, S., Sehgal, Y., Panahandeh, M., Tetreault, F., & Ezzati-Jivan, N. (2026). Let Code Measure, Let the LLM Explain: Answering Kernel Trace Questions with TraceAssist. *arXiv preprint* arXiv:2612.12143v1 [cs.SE].
- **In-text:** (Patel et al., 2026)
- **PDF:** `research-docs/papers/round1/Patel_2026_TraceAssist.pdf`
- **Version:** Preprint (arXiv v1, 7 Dec 2026, p. 1). Marked "Industrial Paper" (p. 1). The code repo name says "icpe2027" (p. 10), so the target is probably ICPE 2027 industry track. Not confirmed in the paper. Page numbers may differ in a published version.
- **Cite key:** patel2026traceassist

```bibtex
@misc{patel2026traceassist,
  author  = {Patel, Sneh and Sehgal, Yuvraj and Panahandeh, Mahsa and Tetreault, Francois and Ezzati-Jivan, Naser},
  title   = {Let Code Measure, Let the {LLM} Explain: Answering Kernel Trace Questions with {TraceAssist}},
  year    = {2026},
  eprint  = {2612.12143},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {Industrial paper, preprint v1}
}
```

## Why it matters for our paper (2-4 lines)

This is the closest paper to ours. It is from our own lab, the user is the second author, and it uses the same kind of data (LTTng kernel traces), the same core idea (code computes evidence, the LLM only explains), and the same industry partner as our anonymised case. A reviewer who reads both will compare them directly. We must cite it in related work and say exactly how we differ: TraceAssist answers a yes/no question about a *named* symptom with a fixed pipeline of generic analyzers; we diagnose an *unknown* problem with per-problem blueprints, a selector and an agent, under a held-out protocol.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool + benchmark (industrial paper) |
| Data source | LTTng kernel traces of 9 small C programs with a `--fault` switch, recorded on one desktop (pp. 5-6) |
| Scope (country, system, domain) | Linux kernel trace analysis inside Trace Compass; requirements from an industry partner (named in the paper) |
| Period | 30 s per trace (p. 6) |
| Sample size (N, unit) | 56 traces (1.4-25.3 M events each, 159 M total, 5 GB); 56 questions; 258 question-trace pairs; 516 answers per system (pp. 6-7) |
| Main method | 3 layers: LLM "AI skills" pick the target threads; deterministic Java analyzers compute "sized findings" from the whole trace; one LLM call writes the answer from findings only (pp. 3-5) |
| Evaluation (metric, baseline) | Balanced accuracy of the verdict line (yes / no / cannot tell); 4 baselines with the same model: LLM only, RAG, LLM + TMLL, Codex coding agent; content audit of 60 answers by two LLM graders (pp. 7-8) |
| Main finding (one line, with number) | Balanced accuracy 0.93 vs 0.58-0.79 for baselines; Codex has similar recall (0.91 vs 0.93) but 113 false alarms vs 24, and 13x the time (p. 1, p. 8) |

## Section-by-section notes

### Abstract

- Problem: kernel traces are too large and too interleaved for an LLM. A model that sees part of a trace "declines to answer or reports a problem that is not there" (p. 1).
- TraceAssist lives inside Trace Compass. Analyzers measure the whole trace. The LLM makes "only small decisions that code checks" and writes the answer from the findings (p. 1).
- New benchmark TraceSymptoms: 9 fault-switch programs, 56 traces, answer keys written by the programs. Questions are asked of traces with and without each symptom, so false alarms can be measured (p. 1).
- Headline: balanced accuracy 0.93, stable over three runs; text and TMLL baselines 0.58-0.69. Codex: recall 0.91 vs 0.93, but nearly 5x the false alarms and 13x the time per answer (p. 1).

### 1. Introduction

- Three reasons traces are hard: expertise is needed; size (30 s of a small program on a desktop = 1.4-25 million events); and traces are not linear, events of many threads must be joined into per-thread timelines (p. 1).
- As text, a trace costs about 66 tokens per event (p. 1). So 1.4 M events is roughly 92 M tokens, far past any context window.
- RAG can explain what a futex wait is, "but not how long a thread waited or which thread woke it" (p. 1).
- Gaps in prior work: TAAF only asks about trace slices and every question has a "yes" answer, so it cannot measure false alarms; TMLL works on system-wide series, not threads; a coding agent computes evidence but "must also decide by itself what that evidence means" (p. 1).
- Fig. 1 (p. 2, viewed as image): a deadlock question. The LLM on a 200k-token sample says "cannot tell". Codex runs 19 commands for almost four minutes, names the two threads as "the strongest candidates", and still says "cannot tell". TraceAssist says "yes" in 11 s, names both threads, notes waits still open 18.2 s later, and says lock ownership is not visible in a kernel trace.
- Three partner requirements: answers from the whole trace with checkable values; no invented problems; every answer leads back to evidence in Trace Compass (p. 2).
- Five RQs with short answers (p. 2). RQ1 also gives the content audit: 23 of 60 fully correct vs 12 for Codex.
- Four contributions: architecture, TraceSymptoms benchmark, evaluation against four baselines, lessons (p. 2).

### 2. Background and Related Work

- 2.1 (p. 2): LTTng records syscalls, sched switch/wakeup, timers, IRQs, block, net, signal events. Trace Compass builds a *state system* (thread state over time), an *execution graph* (who woke whom) and the *critical path* (following waits backwards to the work that delayed a thread). Critical paths are used for latency profiling, anomaly detection, regression finding.
- 2.2 (p. 3): TAAF (same lab, ICSE 2026) builds a knowledge graph per question; on TraceQA-100 (100 questions on slices of one trace) it gains up to 31.2% over raw state-system output. TraceAssist borrows TAAF's single-hub / multi-hub labels. Differences claimed: analyzers compute the measurements, whole traces not slices, negative controls.
- 2.3 (p. 3): TMLL (with Ericsson) applies anomaly detection, change points, correlation, capacity planning to Trace Server series. Lesson from TMLL: practitioners adopt explainable results with expert knowledge built in, not technical quality alone. TMLL now has an MCP server. TraceAssist uses TMLL as supporting evidence and adds thread-level modules.
- 2.4 (p. 3): Systems that also split "computed evidence + LLM explanation": RCACopilot (cloud incidents, handlers collect data, LLM explains), Opal (hardware counters for GPU kernels), root-cause recommendation for cloud incidents, kernel-level slow-request explanation. Codex is used as a baseline to show "what an engineer gets today without a trace-specific assistant".

### 3. TraceAssist

- 3.1 Problem setting (p. 3): question q about trace T; answer starts with a verdict (yes / no / cannot tell) and explains it with measured values. Requirements R1 (whole trace), R2 (no false problems), R3 (evidence in Trace Compass).
- Table 1 (p. 3): five question kinds. Comprehension (trace/process level), Quantitative (thread/round), Dependency (across threads), Root cause (process/system), Remediation (process).
- Industrial status (p. 3): built at the university as a Trace Compass plug-in. **"TraceAssist has not yet been ported to [the partner's] environment"**; testing on partner traces is the next step. So there is no real industrial evaluation in this paper.
- 3.2 Architecture (p. 3): Layer 1 (q, inventory) -> target; Layer 2 (T, target) -> findings F, deterministic; Layer 3 (q, F, docs) -> answer A and views V. The LLM never reads trace events, only 10-30 thousand tokens of computed evidence per question.
- 3.3 Layer 1 (pp. 3-4): an *AI skill* = one narrow decision defined by an instruction file (SKILL.md) and a strict JSON schema; code checks the output. `thread_finder` returns scope, symptom and target or up to 5 suspects; every ID must exist in the trace; a rule-based planner takes over if the call fails. If the target is unclear, a *thread search* measures suspects one level deeper at a time, and `match_judge` rates each suspect; code turns ratings into a pick with a confidence label.
- 3.4 Layer 2 (pp. 4-5): five analyzers. Trace explainer (what was recorded, which process is the workload). Process explainer (running / CPU wait / blocked split; follows wake-up edges; names the bottleneck and its wait chain to the root). Thread explainer (critical path of the longest wait; they added a time window to Trace Compass's critical path, their only change to Trace Compass). Stuck-wait detection (threads still blocked at trace end; lock-style waits that start together and never end = "consistent with a deadlock"; needed because the execution graph only records a wait when the thread is woken). Activity summarizer (one pass: files, sockets, pipes per call; thread/process creation and exit; what syscalls waited on).
- Findings (pp. 4-5): JSON with a one-sentence claim whose numbers code fills, window, evidence, confidence, caveats. Unobservable inferences (lock holder) are "medium confidence". **Sizes**: bottleneck impact negligible (<5%), minor, significant (>=25%); delays counted by length; call rates low/moderate/high. Reason: "a healthy program always has a thread that finishes last and a wait that is the longest" (p. 5).
- 3.5 Layer 3 (p. 5): TMLL modules plus new thread-level ones (syscall frequency per thread, late cycles, constant slowdown vs spikes, long waits vs overlapping calls). They fixed one TMLL bug (z-score dropped values tied at the minimum). Cache keyed by trace fingerprint. If the service fails, an "unavailable" finding is recorded. Knowledge base: 37 documents, 10 of them distractors, bge-small-en-v1.5 embeddings. Documents only explain concepts.
- Answer writer (p. 5): one LLM call. Rules: every statement from a finding with its numbers; state missing evidence. "Is X happening?" decided by size against the question's threshold; idle waits not counted. The rules also state what is normal for Linux programs (typical syscall and thread-creation rates). Important: **"apart from reading the verdict line, no code checks the finished answer against the findings"** (p. 5). So grounding is enforced by prompt only.
- Models (p. 5): answer writer and two skills use gpt-6-luna; `thread_finder` uses the larger gpt-5.6-sol because the small model "chose wrong threads too often".
- 3.6 Why not an agent with tools? (p. 5): an agent with the analyses as MCP tools "gains the measurements but keeps its judgement free", and Codex's false alarms came mostly from judgement. Fixed steps are also fast and repeatable. This is an argument, not an experiment (they did not test an agent with their analyzers as tools; that is future work, p. 10).
- 3.7 Integration (p. 5): chat view in Trace Compass; answers open 1-3 views zoomed to the moment, including a windowed critical path (Fig. 4). Headless Trace Server runs the same code; on 60 test questions both chose identical targets and findings. Size: about 16,600 lines Java, 3,800 lines Python, 3 skill files, 13 view descriptions.

### 4. TraceSymptoms: A Benchmark with Negative Controls

- 4.1 (p. 5): an earlier version (non-archival CASCON talk) used one program, one lock bug, 13 questions; TraceAssist got all right vs 35% (LLM on slices) and 68% (with RAG). Three limits they now fix: all answers were "yes"; TraceAssist's questions had thread IDs the baselines' did not; the knowledge base named the cause. Design rules D1-D5: negative controls; no names reveal the fault; trace is the only evidence; programs write their own keys; two wordings per question.
- 4.2 (p. 5): 48 symptoms in 7 groups (timing 7, waiting 12, CPU 11, syscalls/I/O 7, lifecycle 4, pipelines 4, unexpected 3), each with a written "present" criterion. 9 C programs, 44 faults + 9 healthy = 53 scenarios. Faults are real behaviour (e.g. interrupt storm: small direct disk reads on the victim CPU, completion IRQs take about 22% of that CPU for 12 s). CPU work is an arithmetic loop so busy threads leave no misleading syscalls. **Threads that wake each other share a CPU**, to avoid a known cross-CPU wake-up misattribution in Trace Compass's critical path. Stuck runs are killed by a watchdog only after tracing stops.
- Table 2 (p. 6, viewed as image): batch_server (6 faults: lock holder sleeps, contention, convoy, deadlock, hang, priority inversion), ticker (6), crunch (8), filestore (6), pipeline (5), kvstore (3), cachesvc (2), jobrunner (6, incl. crash, fork storm, thread churn, never exits), reporter (2: noisy neighbour, interrupt storm). Total 44, matches the text.
- 4.3 (p. 6): 30 s, whole-machine kernel tracing. 3 scenarios re-recorded without the events the symptom needs (crash without signal events, disk wait without block events, network wait without net events); correct answer is "cannot tell". Desktop background activity is in every trace, so every question names its program. Answer key goes through a pipe the trace cannot record; side-effect symptoms marked "don't care". **Thresholds were chosen by measuring each symptom on every trace of its program, so that faults separate from healthy runs** (p. 6), e.g. "kept waiting to run for 1 ms or more at least 50 times, or 10 ms or more once".
- 4.4 (p. 6): 56 questions (one per symptom and program that can show it). Each asked of up to 5 traces: present/cannot-see traces, the healthy run, then other faults of the same program picked with a fixed seed. 258 pairs: 74 present, 178 absent, 6 cannot see; x2 wordings = 516 answers per system. Every system gets the same verdict instruction; code reads the verdict, so no judge is needed for TP/FP/TN/FN.
- 4.5 (p. 6): released tables (258 items, 48 symptoms, 53 scenarios, 56 traces, all answers). Programs and scripts regenerate the benchmark; each new recording writes a fresh key. Traces on Zenodo.
- Table 3 (p. 7): one example question per category in both wordings, e.g. root cause precise: "slow its work down by 25% or more?" vs everyday: "Is another program slowing reporter down?".
- Table 4 (p. 7): pair counts by group. Waiting has the most pairs (76), CPU 63. Present pairs per group are small: timing 7, syscalls 7, lifecycle 4, pipelines 4, unexpected 6.

### 5. Evaluation

- 5.1 Setup (p. 7): all baselines use gpt-6-luna at medium reasoning effort. Fresh call or session for each answer. Text baselines: 200,000-token sample of 20 evenly spread windows of 0.2-13 ms each, with a header saying most events are omitted. RAG: plus 6 documents retrieved with the question only. LLM + TMLL: every stock Trace Server analysis for the whole trace plus TMLL anomaly/correlation results, full detail for the named program. Codex CLI 0.167.0: shell, babeltrace2, Python, full trace read-only, 4 CPUs, 8 GB, 30 min, network to model API only (Table 5, p. 7).
- Scoring (p. 7): on absent pairs, "no" or "cannot tell" both count as true negative. Absent pairs outnumber present 2.4:1, so main metric is balanced accuracy (mean of recall and specificity). TraceAssist ran 3 times with skill cache off; baselines once; compared on run 1. TraceAssist was frozen (build + knowledge base fingerprints) before the runs.
- 5.2 RQ1 (pp. 7-8): TraceAssist 0.93; Codex 0.79; LLM + TMLL 0.69; text 0.58. Cluster bootstrap over the 56 questions (5,000 samples): 95% CI 0.90-0.96 (TraceAssist), 0.74-0.84 (Codex); paired difference 0.08-0.19, excludes zero. "These intervals are conditional on this benchmark" (p. 7).
- Content audit (pp. 7-8): 60 (pair, wording) items drawn from 148 present answers, stratified by category, half per wording, fixed seed. Same items for TraceAssist and Codex. Graders gpt-6-astra and Claude Opus 5.5, blind to system. Agreement 49/60 (kappa 0.69) for TraceAssist, 53/60 (kappa 0.81) for Codex; authors decided 18 of 120 disagreements.
- 5.3 RQ2 (p. 8): TraceAssist >= 0.86 in every group, category, hub scope and wording. Mechanisms with examples: sizes (healthy jobrunner: Codex said "yes" to high thread creation rate after seeing a burst of 5; TraceAssist reported "about 0.17 per second" and said no); absence of an event (stuck waits); whole-trace measurement (within 0.1 ms over 484 rounds); question-specific activity (LLM + TMLL 0.53 on syscalls/I/O vs TraceAssist 0.95).
- 5.4 RQ3 (p. 9): text baselines say "cannot tell" 72% / 70%; when they say "yes", half are wrong. If only "no" counts as correct on absent pairs: text 0.21-0.22, LLM + TMLL 0.44, Codex 0.75, TraceAssist 0.91. On 12 cannot-see answers TraceAssist said "cannot tell" every time; baselines 10-11 times. Codex's 113 false alarms, classified post hoc by one author: 6 wrong measurement/wrong process; 54 normal-size effect or below threshold called the problem (in 40 of 113, its own answer said the effect was small); 32 program design read as a fault; 17 a real effect matched to a neighbouring symptom; 4 everyday wording literally true. TraceAssist was right on 97 of those 113. Wording: Codex says yes on 21% of absent pairs (precise) vs 43% (everyday); 76 of 113 false alarms from everyday wording. Verdicts differ between wordings on 92-102 pairs for baselines vs 40 for TraceAssist.
- 5.5 RQ4 (p. 9): weakest group waiting (0.87), with 12 of 24 false alarms and 7 of 11 misses. Convoy, lock holder blocking, contention all look like futex waits; lock owner is not in the trace; TraceAssist confused them on batch_server. Half its false alarms are "real effect matched to a neighbouring symptom". kvstore slow backend missed in both wordings: clients woken via loopback, critical path ends at "network". Everyday wording costs 0.06 (0.96 to 0.90); 18 of 24 false alarms from it.
- 5.6 RQ5 (p. 9): 0.930 +/- 0.005 over 3 runs; 474/516 (92%) same verdict all three times; correctness unchanged on 492 (468 always right, 24 always wrong). Persistent errors: 11 on batch_server, 3 barrier-straggler false alarms on crunch, rest includes loopback blind spot. Time: median 17 s (30 s for the first question on a trace, which builds analyses). Answer call about 27,000 input tokens vs 160,000-205,000 for text/TMLL baselines (median 14 s). Codex median 219 s, 16 shell commands, 0.69 M input tokens per answer.

### 6. Discussion

- 6.1 Lessons (p. 10): size every finding; absence of an event is evidence (and a watchdog that kills a stuck run *inside* the trace wakes the threads, so the critical path blames the watchdog); put the model only where language is needed (small model suffices except thread finder); engineers should state thresholds in questions; benchmarks need negative controls and must keep documents out (prototype documents leaked the answer); optional evidence fails silently, so record "unavailable" findings, health-check services, fingerprint builds.
- 6.2 Threats (p. 10): Construct: verdict from one line; audit covers 60 of 148; LLM graders. Some everyday wordings broader than precise ones; for indirect causes (lock owner) the key still expects a committed verdict. **Internal: "We developed TraceAssist against TraceSymptoms, which is therefore not a held-out test set."** The answer writer states Linux normals and **its instructions name batch_server's threads, which no baseline was told**; without batch_server, balanced accuracy is 0.94. thread_finder uses a larger model; one author classified Codex false alarms. External: small programs, one fault each, 30 s, one machine; questions written by the authors after the partner's kinds of question; one model family. Conclusion: baselines ran once; the 504 answers are not independent.
- 6.3 Open problems (p. 10): memory pressure needs page-fault events their kernel's LTTng lacks; busy-waiting looks like computing; lock owners not recorded; loopback wake-ups end the critical path at "network"; critical path stops at preemption, so priority inversion may miss the RT thread; cross-CPU wake-ups untested; industry adds many hosts, user-space events, thousands of threads.

### 7. Conclusion and Future Work

- Claim: an LLM assistant can work with kernel traces "when expert code computes the evidence and bounds the model's judgement" (p. 10).
- Future: grade all answers' content; **give TraceAssist's findings to an agent as tools**; work on open problems; test at the partner once ported (p. 10).
- Data: GitHub code repo, GitHub benchmark repo, Zenodo DOI 10.5281/zenodo.24489091; MIT code, CC BY 4.0 data (p. 10). Generative AI helped write code and edit text (p. 10).

### References (p. 11)

25 references. Useful for us: TAAF [9], TMLL [20], RCACopilot [3], Ahmed et al. ICSE 2023 [1], Praxium [15], Giraldeau & Dagenais critical path [11], TraceLens [18], CRISP [25], performance archetypes [21].

## Tables and figures explained

- **Fig. 1 (p. 2, image):** one deadlock question. Shows the three failure styles: sampled LLM abstains, agent finds the threads but will not commit, TraceAssist commits with a caveat. It is a single hand-picked case, an illustration, not evidence.
- **Fig. 2 (p. 4, image):** pipeline Question -> AI skills (thread_finder, match_judge) -> Analyzers (5 boxes) on Trace Compass models -> Findings (+ TMLL service, + RAG) -> Answer writer -> Answer with views. The deadlock example runs underneath.
- **Fig. 3 (p. 4, image):** TMLL's architecture figure with NEW boxes. At page resolution the small labels are hard to read in the image; I used the extracted text for its contents (chat view, Query Planner, Thread Search, Time-Window Selection, State Decomposition, Explainers, added TMLL modules such as Periodic-Jitter, Late-Cycle Gap Classification, Wait-Series Anomalies, Syscall Mix & Futex Contention, Blocked-Wait/Syscall Correlation, Cross-Host Messaging, a RAG layer with ChromaDB, a SQLite trace cache). Only AI skills and the answer writer call an LLM.
- **Fig. 4 (p. 6, image):** Critical Path view for one 40.3 ms round: worker-2 waits for CPU, runs, then waits on flusher, asleep for 19.9 ms while holding the lock. Per-round values within 0.1 ms of the program's own numbers over 484 rounds. Means the measurement layer is precise on this case; it says nothing about verdict quality.
- **Table 6 (p. 8, image):** the main result. TraceAssist TP 137, FN 11, FP 24, TN 332: recall 0.93, specificity 0.93, precision 0.85. Codex TP 134, FN 14, FP 113, TN 243: recall 0.91 but precision only 0.54, i.e. almost one in two of its "yes" answers is wrong. Text baselines: recall 0.28 with 70-72% abstention; their 0.88 specificity is mostly "cannot tell". Meaning: the gap between TraceAssist and Codex is almost all on the absent side (false alarms), not on finding problems. Three-run std is tiny (0.005), but baselines have no std.
- **Table 7 (p. 8, image):** 60 present answers each. Fully correct 23 (TraceAssist) vs 12 (Codex); wrong 5 vs 15. But partly correct is the biggest bucket for both (32 and 33). So even TraceAssist's explanations are fully right only 38% of the time on present cases. Verdict accuracy (0.93) overstates how good the explanations are. Root-cause items: 7 vs 1 fully correct (n = 15, small).
- **Table 8 (p. 8, image):** balanced accuracy by slice. TraceAssist lowest on waiting (0.87) and dependency (0.86). Codex lowest on unexpected (0.58) and timing (0.75). Codex loses 0.09 going precise -> everyday (0.84 -> 0.75), TraceAssist 0.06. Several slices are small (lifecycle n = 38, pipelines n = 36 answers, with only 4 present pairs each per Table 4), so 1.00 on pipelines rests on very few positive cases.
- **Table 4 (p. 7):** composition. Important for reading Table 8: present pairs per group range from 4 to 27.
- **Fig. 5 (p. 9, image):** stacked bars of yes/no/cannot tell. Present: TraceAssist 93% yes, Codex 91% yes, TMLL 55% yes / 34% cannot tell, text 28% yes / 65-66% cannot tell. Absent: TraceAssist 90% no (small yes and cannot-tell slivers, unlabelled), Codex 32% yes / 59% no / 10% cannot tell, text 72-74% cannot tell. This shows clearly that baseline "specificity" is abstention.

## Key findings to cite (with page numbers)

- Balanced accuracy 0.93 for TraceAssist vs 0.58-0.79 for four baselines with the same answering model (p. 8, Table 6).
- Coding agent (Codex) recall 0.91 vs 0.93, but 113 vs 24 false alarms and median 219 s vs 17 s per answer (p. 8, p. 9).
- Of Codex's 113 false alarms, only 6 came from wrong measurement; 54 came from calling a normal-sized effect the problem and 32 from reading normal design as a fault (p. 9).
- Everyday wording raises false alarms: Codex says "yes" on 21% of absent pairs (precise) vs 43% (everyday) (p. 9); TraceAssist drops from 0.96 to 0.90 (p. 9).
- Text baselines given a 200k-token sample abstain on 70-72% of questions (p. 8, p. 9).
- A trace as text costs about 66 tokens per event (p. 1).
- Explanations fully correct in 23 of 60 sampled answers vs 12 for Codex (p. 8, Table 7).
- Authors state TraceSymptoms is not a held-out test set (p. 10).
- TraceAssist has not been tested on the industrial partner's traces (p. 3).

## Quotable sentences

> "code computes every measurement from the trace, and the LLM only makes small decisions that code checks and writes the answer from those facts." (p. 2, repeated p. 3)

> "Sizes matter because a healthy program always has a thread that finishes last and a wait that is the longest." (p. 5)

> "Such an agent gains the measurements but keeps its judgement free, and the false alarms of the agent we tested came mostly from judgement" (p. 5)

> "finding the evidence was not its main difficulty; judging it was." (p. 9)

> "A question set whose answers are all "yes" cannot show a tool that reports problems that are not there." (p. 10)

> "We developed TraceAssist against TraceSymptoms, which is therefore not a held-out test set." (p. 10)

## Methodology weaknesses and things glossed over

- **No held-out test set** (admitted, p. 10). The system was built against the same 56 traces it is scored on. Thresholds for "present" were also chosen by measuring every trace of each program (p. 6). Both sides of the score were tuned on the test data.
- **Prompt leak in TraceAssist's favour** (admitted, p. 10): its instructions name batch_server's threads; no baseline got that. The 0.94 without batch_server helps, but the other tuning remains.
- **Unequal knowledge between TraceAssist and Codex.** TraceAssist's answer writer gets rules on what is normal for Linux and size labels (p. 5). Codex got only the question. So "Codex's errors come from judgement" may partly mean "Codex was not told the norms". The paper does not test Codex with the same norms or with TraceAssist's analyzers as tools. The section 3.6 argument against agents is therefore not tested.
- **Different models.** thread_finder uses a larger model than any baseline (p. 5, p. 10).
- **Baselines run once**, TraceAssist three times; only TraceAssist has variance (p. 7, p. 10). The bootstrap resamples questions, not runs.
- **"Cannot tell" counts as a true negative.** This rewards abstention. The authors do report the strict version (p. 9), which is good, but headline numbers use the lenient one.
- **Grounding is prompt-only.** No code checks the answer against the findings, except the verdict line (p. 5). Hallucinated numbers in the explanation would not be caught by the main metric.
- **Content audit is small and LLM-graded**: 60 of 148 present answers, two LLM graders, authors decide 18 disagreements (p. 8). No audit of absent-pair explanations. Kappa 0.69 for TraceAssist is only moderate.
- **Codex false-alarm taxonomy by one author, post hoc** (p. 9, p. 10). No second rater.
- **Benchmark favours the tool's analyses**: threads that wake each other are pinned to one CPU to avoid a known Trace Compass critical-path error (p. 5). Real systems have cross-CPU wake-ups.
- **Toy scale**: 9 small C programs, one fault each, 30 s, one desktop (p. 10). No containers, no microservices, no multi-host. Some Table 8 cells rest on 4 present pairs.
- **Question names the program and the symptom.** The task is verification ("is X happening?"), not open diagnosis. The hardest part of real RCA, deciding which problem it is, is not tested.
- **No industrial validation** despite the "industrial paper" label (p. 3).
- **Cost** is given in tokens and seconds, not money (p. 9). Fine, but Codex's 0.69 M tokens per answer vs about 27k is the real cost story.
- Model names (gpt-6-luna, gpt-5.6-sol, gpt-6-astra) are given without version dates or API settings beyond "medium reasoning effort" (p. 7). Reproducibility depends on access to these exact models.

## Open questions the paper leaves

- Does an agent with TraceAssist's analyzers as tools keep the recall and lose the false alarms? Our blueprint agent is close to this design (agent + per-problem tools with decision rules). **We can answer it**, at least partly.
- Does the approach work when the problem is unknown, not named in the question? Our selector + end-to-end evaluation answers this.
- How does accuracy hold on a held-out set? Our frozen dev/test protocol answers this for our setting.
- Does it work on containerised microservices with many processes and cross-CPU wake-ups? Our Sock Shop / Train Ticket runs can test this.
- How well do the "sizes" (5% / 25% cut-offs) transfer to other programs? Not tested.
- Do engineers accept the explanations? Not tested; our industry case shows blueprints reproduce engineers' root causes, which is a related but different check.
- Can lock ownership or loopback wake-ups be recovered with user-space events (UST)? Open; we have UST in some runs.

## How we can use it

- **Related-work sentence (draft):** "Patel et al. (2026) answer natural-language questions about LTTng kernel traces by letting deterministic analyzers compute sized findings and confining the LLM to small checked decisions; on 56 traces of nine fault-switch programs they reach 0.93 balanced accuracy, while a coding agent has similar recall but five times the false alarms. Their questions name the program and the symptom, and the benchmark was used for development. We address the open-diagnosis case, where the problem is unknown: a selector picks a per-problem blueprint, and an agent runs its tools, evaluated on a held-out test set."
- **Method to borrow:**
  - Negative controls on every evaluation: ask each blueprint/selector about runs *without* the problem, and report specificity and false alarms, not only accuracy.
  - Balanced accuracy as the main metric when healthy runs outnumber faulty ones; report abstention rate; report the strict version where "cannot tell" is not counted correct.
  - Cluster bootstrap over problems (not runs) for confidence intervals; paired difference between systems.
  - Precise vs everyday wording ablation, if our agent receives a natural-language problem description.
  - Error taxonomy for false alarms (wrong measurement vs normal-size effect vs design read as fault vs neighbouring symptom). Use two raters, unlike them.
  - Build/knowledge fingerprints on every saved answer (we already freeze versions; make sure fingerprints are in every result row).
  - Their lesson "a watchdog that ends a stuck run inside the trace makes the critical path blame the watchdog" (p. 10): check our deadlock/hang runs for this artefact.
- **Compare with our results:** their Codex baseline is close to our "agent with no blueprint" condition. If our no-blueprint agent also shows high recall and many false alarms, that agrees with them; if our blueprint condition cuts false alarms, that is the same effect they report, now inside an agent loop. Report tokens and median time per answer so readers can compare with their 17 s / 27k tokens vs 219 s / 0.69 M tokens.
- **Weakness or reviewer comment of ours it helps fix:** to verify ids in PLAN.md. Relevant themes: (a) false alarms / healthy-run controls; (b) novelty against the "code computes, LLM explains" pattern; (c) held-out evaluation (we have it, they do not: say so).

### Exact differences from our method (for the reviewer who reads both)

| Aspect | TraceAssist | Ours |
| --- | --- | --- |
| Task | Verify a named symptom in a named program: yes / no / cannot tell + explanation (pp. 3, 6) | Root-cause analysis when the problem is unknown; selector picks the blueprint |
| How expert knowledge is encoded | 5 generic analyzers on Trace Compass models + size labels + answer-writer rules on Linux norms (pp. 4-5) | One written blueprint per problem (root cause, mechanism, signal, decision rule as a tool with a verdict line, procedure, evidence, limits) + its own tools; 74 blueprints |
| LLM role | Fixed pipeline: 2-3 narrow skills + one answer call; explicitly not an agent (p. 5) | Agent that reads the blueprint and runs its tools |
| Choosing what to analyse | thread_finder picks threads/process from the question | Selector picks the problem type (blueprint) |
| Data | 56 traces, 9 small C programs, one desktop, 30 s | 1079 labelled runs, 79 problems, Sock Shop, Train Ticket and controlled programs, kernel LTTng |
| Trace tooling | Trace Compass state system, execution graph, critical path, TMLL | Our own trace-analysis tools per blueprint (to verify wording for the paper) |
| Evaluation | Same benchmark used for development; 4 baselines; LLM-graded content audit on 60 answers | Tools-only sweep; agent with correct / wrong / no blueprint; selector; end to end; cost; frozen dev/test with held-out test |
| Industry | Not yet run on partner traces | Anonymised industry case where blueprints reproduced engineers' root causes |

### Overlaps a reviewer will see (be honest about these)

- Same lab, shared author (the user), same supervisor; both use LTTng kernel traces of Linux programs.
- Same core principle: deterministic code computes the evidence, the LLM interprets. Our blueprint tool with a verdict line is close to their "sized finding" with thresholds. We should credit them for the principle and the "size every finding" lesson, and claim the per-problem blueprint, the selector and the held-out agent evaluation as ours.
- Both use the word "skill" for an instruction file that bounds an LLM step (their SKILL.md + JSON schema, p. 4). Define our term clearly so the two do not blur.
- Fault families overlap: deadlock, lock contention, CPU hog, noisy neighbour, fork storm, interrupt storm, disk wait, thread churn, crash, priority inversion (Table 2, p. 6). If any of our controlled programs reuse or adapt TraceSymptoms programs, we must say so and cite it (to verify).
- Both compare against a coding agent; both claim domain-bound reasoning reduces false alarms. Our contribution must go beyond this: open diagnosis, selector, wrong-blueprint condition, held-out test, microservice scale.
- **Same industry partner.** This paper names the partner company openly (author affiliation and text). Our paper anonymises the industry case. A reviewer who sees both papers from the same lab may link them. Decide with the supervisor how to describe the industry case so the anonymisation is consistent with what this public preprint already says.

### Threats a reviewer could raise against us based on this paper

- "The idea that code computes and the LLM explains is already in Patel et al. 2026; what is new?" Answer: unknown-problem diagnosis, per-problem blueprints, selector, agent loop, held-out protocol, microservice scale, industry case.
- "They showed that free agents raise false alarms. Why use an agent?" Answer with our data: blueprint decision rules bind the agent's judgement; show our no-blueprint vs blueprint false-alarm numbers.
- "Do you measure false alarms on healthy runs?" We need negative controls at the same rigour.
- "Wrong-blueprint condition: does the agent follow a wrong blueprint into a false alarm?" Their neighbouring-symptom errors (p. 9) suggest this risk is real.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct and strong link. It is LLM-based diagnosis of performance problems from LTTng kernel traces, with critical-path and wait analysis, and it compares against a general coding agent. It gives us (1) the strongest prior baseline idea (a coding agent with a shell over the trace), (2) the evaluation design for false alarms (negative controls, balanced accuracy, abstention), and (3) a list of kernel-trace blind spots (lock owners, loopback wake-ups, preemption ending the critical path, busy-wait, missing page-fault events) that our blueprints' "limits" sections should also state.

## To verify

- Venue: the paper does not state a venue; "icpe2027" in the repo URL (p. 10) suggests ICPE 2027. Check before citing as anything other than arXiv.
- arXiv ID 2612.12143v1 and date 7 Dec 2026 are as printed (p. 1). Check the arXiv listing.
- Whether any of our controlled-tier programs share code or fault recipes with TraceSymptoms.
- How our paper should describe the industry partner, given this preprint names the company.
- Our trace tooling wording (babeltrace2-based tools vs Trace Compass) for the comparison table.
- PLAN.md weakness ids to link here.
- Fig. 3 small text was read from the PDF text layer, not from the image (labels too small at render resolution).

## Terms

- Balanced accuracy: the mean of recall (share of real problems found) and specificity (share of healthy cases correctly not flagged), used when one class is much bigger.
- Negative control: a test case where the problem is absent, so a system that says "yes" there is raising a false alarm.
- Specificity: the share of cases without the problem that the system correctly does not flag.
- Abstention: the system answers "cannot tell" instead of yes or no.
- Trace Compass: an open-source Eclipse tool that reads LTTng traces and builds views and analyses of threads, CPUs and waits.
- State system: Trace Compass's time-indexed store of each thread's state, current system call and each CPU's run queue.
- Execution graph: a Trace Compass model that records which thread woke which thread.
- Critical path: the chain of waits and work, followed backwards from a thread, that explains what delayed it.
- Sized finding: a computed measurement that also carries a label of how much it matters (for example negligible, minor or significant).
- AI skill (TraceAssist): one narrow LLM decision defined by an instruction file and a strict JSON schema, whose output code checks.
- Stuck-wait detection: finding threads still blocked when the trace ends, which shows hangs and deadlocks that wake-up-based models miss.
- TMLL: a machine-learning library on top of the Trace Compass Trace Server (anomaly detection, change points, correlation, capacity planning).
- Trace Server Protocol (TSP): the protocol through which a headless Trace Compass server offers its analyses to other programs.
- Single-hub / multi-hub question: a question about one thread or process vs one that needs evidence combined across several.
- Cluster bootstrap: resampling whole groups (here questions) instead of single answers to get confidence intervals when answers are not independent.
- Cohen's kappa: an agreement score between two raters that corrects for chance agreement (1 = perfect, 0 = chance).
- Fault switch: a program option that turns on one specific injected fault, or none for a healthy run.
- Loopback wake-up: a thread woken by network traffic on the same machine, which the critical path shows only as "network".
