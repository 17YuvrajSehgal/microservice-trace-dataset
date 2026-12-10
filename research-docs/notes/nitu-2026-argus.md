# Argus: an LLM agent that writes its own eBPF probes to find OS bottlenecks

## Citation

- **APA:** Nitu, V.-P., Songara, H., Sgouras, K., Galanopoulos, S., Kanellopoulos, K., & Mutlu, O. (2026). Argus: Agentic, reference-calibrated, tree-guided, system-software-level bottleneck localization. *arXiv preprint* arXiv:2609.35508v1 [cs.OS].
- **In-text:** (Nitu et al., 2026)
- **PDF:** `research-docs/papers/round1/Nitu_2026_Argus.pdf`
- **Version:** preprint (arXiv v1, dated 28 Sep 2026, p. 1 margin). Short paper, 5 pages including references. It reads like a workshop paper, but no venue is printed. Page numbers may differ in any published version.
- **Cite key:** nitu2026argus

```bibtex
@misc{nitu2026argus,
  author  = {Nitu, Vlad-Petru and Songara, Harsh and Sgouras, Konstantinos and Galanopoulos, Spiros and Kanellopoulos, Konstantinos and Mutlu, Onur},
  title   = {Argus: Agentic, Reference-Calibrated, Tree-Guided, System-Software-Level Bottleneck Localization},
  year    = {2026},
  eprint  = {2609.35508},
  archivePrefix = {arXiv},
  primaryClass  = {cs.OS},
  note    = {arXiv:2609.35508v1}
}
```

## Why it matters for our paper (2–4 lines)

It is the closest "LLM agent + kernel instrumentation + bottleneck localization" work we have seen. It encodes expert knowledge not as a written procedure but as (a) a static tree of kernel code paths and (b) a numeric rule against an idle reference run. Its ablation shows that letting the LLM judge without a reference and a fixed rule gives many wrong deep diagnoses. That supports our choice of fixed tools with decision rules. Use it in related work, in the method motivation (why fixed decision rules), and in discussion (active probing vs our passive post-hoc traces).

## At a glance

| Item | Detail |
| --- | --- |
| Type | method (short paper, tool + small evaluation) |
| Data source | Their own runs: eBPF kprobe/kretprobe counts and latencies plus `perf` counters, on an idle system and a perturbed system (p. 2-3) |
| Scope (country, system, domain) | Linux kernel, mostly memory management (paging); one scheduler path (p. 2-4) |
| Period | Not stated |
| Sample size (N, unit) | 5 victim workloads x 4 perturbers = 20 cells, 3 reps each = 60 runs per method (p. 3); case study 1: 6 victims x 3 reps (p. 4); case study 2: 5 page-fault workloads (p. 5) |
| Main method | LLM agent descends a 3-level kernel code-path tree. At each level it writes one multiplexed eBPF program, runs the workload on the perturbed system, and compares each path's value with an idle reference. Flag if delta > tau = 3 (p. 2-3) |
| Evaluation (metric, baseline) | "Hallucinations" = wrong diagnoses at a deep path (wrong attribution or fabricated function name); 3 ablated LLM baselines; median time-to-diagnosis; probe overhead per call (p. 3-4) |
| Main finding (one line, with number) | Argus makes 1 wrong deep-path diagnosis in 60 runs (1.7%) vs 19/60 (31.7%) for the best baseline without reference calibration, at 30.9 s vs 28.7 s median time-to-diagnosis (p. 3-4) |

## Section-by-section notes

### Abstract
- Claim: OS code takes a large share of CPU time, more so as CPUs orchestrate accelerators and as serverless work calls OS services often (p. 1).
- Existing profilers either need human interpretation (perf, VTune) or perturb short operations when heavily instrumented (ftrace) (p. 1).
- Argus = agentic LLM profiler that writes instrumentation code and reasons over OS bottlenecks "without human intervention" (p. 1).
- Two mechanisms: idle-system reference calibration and a tree of OS execution paths (p. 1).
- Goal: name a specific kernel code path, not just a subsystem (p. 1).
- Headline: 19x fewer incorrect deep-path diagnoses than the strongest LLM baseline, time-to-diagnosis about 31 s (p. 1).

### 1. Introduction
- Motivation numbers are from others: kernel code is "nearly one fifth of CPU cycles" in warehouse-scale workloads, scheduling over 5% (Kanev et al., cited on p. 1).
- Six profiler classes and what each misses (p. 1): time samplers (where, not why); PMU samplers (cannot measure waiting on OS services); static tracepoints (overhead grows with event rate and per-event work; they cite LTTng [15] here); continuous profilers (CPU samples, no blocking time); accelerator profilers; dynamic instrumentation (DTrace, SystemTap, kprobes) which needs kernel expertise.
- eBPF: verifier checks safety; maps aggregate in kernel so less data goes to user space (p. 1).
- Two gaps (p. 1): the **authoring gap** (writing eBPF needs kernel knowledge) and the **interpretation gap** (the human still reads results and picks the next probe). Localization is iterative: coarse subsystem first, then narrower paths (p. 1-2).
- Prior non-LLM work (BIS, GAPP, Haecki et al.) does not use a code-path hierarchy plus an idle reference to choose the next probe (p. 2).
- Three problems with a naive agent (p. 2): it needs a reference value; reference values are noisy and hardware-dependent; without a structured view of code paths it invents function names or guesses a wrong fine-grained cause.
- Contributions (p. 2): the Argus profiler; comparison with three ablated baselines (19-31x higher wrong-diagnosis rates); two memory-management case studies.

### 2. Argus: Key Idea, Overview, and Mechanism
- Six steps (Fig. 1, p. 2): (1) user picks workload M; (2) profile M on an idle system with perf + eBPF -> reference measurement vector (RMV); (3) agent writes one multiplexed eBPF probe covering every branch at the current tree level L; (4) run M on the perturbed system -> perturbed measurement vector (PMV); (5) compute delta_i = PMV_i - RMV_i per path; stop or descend; (6) report the flagged path or "no bottleneck found" (abstain).
- Tree (Fig. 2, p. 2-3): Level 1 = subsystem (e.g. kernel paging); Level 2 = file_fault, anon_fault, TLB shootdown; Level 3 = CoW, minor, THP under anon_fault. Max 3 levels, one probe per level. The tree is "static" and "built offline" (p. 2). How it was built, and how many nodes it has, is not said. Baseline (ii) describes it as "a subset of the Linux source code" (p. 3).
- Closed loop (p. 3): Generate eBPF source -> submit to verifier -> if rejected, the agent re-prompts itself with the verifier message (ReAct loop) until accepted -> run M and collect counters.
- Decision rule (p. 3): flag dimension i if delta_i > tau, with tau = 3 "set empirically". Flag at a leaf -> report path. Flag at non-leaf -> descend into the flagged child. Nothing flagged -> no bottleneck.
- Note: the rule is printed as a raw difference, but Fig. 7's colour bar says the values are "z_log (sigmas in log2-T_x space)" (p. 5). So tau = 3 is probably "3 standard deviations of log2 latency". The paper does not say this in the method text. Also the rule is one-sided (only increases are flagged).
- Important point for us: the decision to stop or descend is made by the numeric rule, not by the LLM. The LLM's job is mainly to write the probe code. So "agentic" here mostly means agentic code generation.

### 3. Evaluation
- Baselines (p. 3): (i) B-LLM-Prior: no reference, descends from LLM prior knowledge only; (ii) B-LLM-Prior-Tree: plus the static tree; (iii) B-LLM-Prior-Tree-Probes: plus agent-written eBPF probes at each level, but no reference calibration.
- Matrix (p. 3): victims gups, stream, pf_anon_write, llama_cpp, fork_storm; perturbers p1 THP off, p2 drop_caches, p3 THP aggressor, p4 LLC pollute (names from Fig. 3, p. 4). 3 reps per cell.
- "Hallucination" definition (p. 3): a diagnosis at a deep code path that does not match the cell's true bottleneck. Two kinds: wrong attribution (real kernel function the workload does not use) and fabrication (name not in the kernel, e.g. `alloc_cold`).
- Four observations (p. 3): B-LLM-Prior decides from the perturber's name, not the victim's access pattern; it fabricates names (`alloc_cold`, `page_alloc`); with no reference it cannot recognise null cells; adding the tree removes fabrications but B-LLM-Prior-Tree descends deep without evidence and sometimes errs more than B-LLM-Prior.
- Aggregate (p. 3): Argus 1/60 (1.7%); B-LLM-Prior 27/60 (45%); B-LLM-Prior-Tree 31/60 (51.7%); B-LLM-Prior-Tree-Probes 19/60 (31.7%).
- Overhead (p. 3-4, Fig. 5): on pf_anon_write x p1 (2.6 M `do_anonymous_page` calls in 3 s): ftrace func_graph +11.9 us per call; count-only eBPF kprobe +49 ns (243x less); kprobe+kretprobe with per-call latency T_x +201 ns (4x the count-only probe, 60x less than ftrace). Argus uses kprobe+kretprobe.
- Time-to-diagnosis (p. 4): medians Argus 30.9 s; B-LLM-Prior 33.4 s; B-LLM-Prior-Tree 26.3 s; B-LLM-Prior-Tree-Probes 28.7 s. B-LLM-Prior is 17% slower than the mean of the others because it "oscillates between subsystem hypotheses".

### 4. Case Studies
- Case 1, THP aggressor (p. 4, Fig. 6): six victims co-run with `p10_thp_aggressor`, which fragments memory and forces compaction.
  - gups, stream: 3/3 abstain; they pre-allocate in user space, so the aggressor does not hit their hot path.
  - pf_anon_write: "3/3 correct"; commits to kernel_paging at L1 in 2/3 reps (Fig. 6 shows the third rep as abstain).
  - llama_cpp: 3/3 commit at kernel_paging L2. The memory-mapped model file causes file_fault under page-cache pressure; KV-cache growth drives anon_fault.
  - fork_storm: commits to `kernel_scheduler.load_balance` at leaf in 2/3 (Fig. 6: third rep non-leaf L1).
  - pf_cow: 3/3 abstain. The authors say this is a tree limitation: the THP cost spreads over mmap_lock, slab and RCU paths that are not in the tree. Expanding or auto-generating the tree is future work.
- Case 2, page-fault disambiguation (p. 5, Fig. 7): five page-fault workloads, three paths (anon_fault, file_fault, tlb_flush). Claimed clusters: anon-only (pf_anon_write, pf_zero_page), anon+TLB (pf_cow), file-backed-light (pf_page_cache), file-backed-with-IO (pf_major; ~5x higher T_x than pf_page_cache). Claim: Argus "recovers the kernel's page-fault taxonomy without prior knowledge about the perturber" (p. 5).

### Discussion / threats / limitations
- There is no separate discussion, threats or limitations section. The only stated limitation is the incomplete tree (p. 4). No conclusion section. No appendix.

## Tables and figures explained

All figures were viewed as rendered page images (pages 2-5).

- **Fig. 1 (p. 2):** the six-step loop. Stop condition printed as "If delta_i <= eps or last tree level". Note the figure says epsilon, the text says tau = 3.
- **Fig. 2 (p. 3):** the paging branch of the tree, 3 levels. The "..." marks show other subsystems exist but are not drawn.
- **Fig. 3 (p. 4):** heatmaps, count of wrong deep diagnoses (0-3 reps) per (victim, perturber) cell. I checked the sums from the cell values: 27, 31, 19 and 1, which match the text. B-LLM-Prior has 5 fabricated diagnoses (stream x p2: 1; llama_cpp x p2: 2; fork_storm x p1: 1; fork_storm x p2: 1). The tree baselines have no fabrications. Argus's only error is llama_cpp x p4 (LLC pollute). Meaning: the errors of the baselines spread over most cells, so it is not one bad workload. p3 (THP aggressor) is the hardest column for the probe baseline (12 of its 19 errors).
- **Fig. 4 (p. 4):** the same totals as bars: 45%, 52%, 32%, 2%. The "19-31x" claims are ratios against a single Argus error. With one error out of 60, the ratio is very unstable: if Argus had made 2 errors the "19x" would become about 9.5x. The honest reading is "about 32% vs about 2% wrong deep diagnoses, on 60 runs".
- **Fig. 5 (p. 4):** per-call overhead, log scale: 11963 ns, 49 ns, 201 ns. One microbenchmark only. It does not include the cost of the user-space reader, the agent, or running the workload twice.
- **Fig. 6 (p. 4):** six bars, y-axis "Correct reps (%)", all at 100%. Abstain and shallow (non-leaf) results are all counted as correct. pf_cow is shown 100% correct even though the text says the THP tax there is real and the tree misses it. So "correct" here means "not a wrong deep diagnosis", not "found the cause".
- **Fig. 7 (p. 5):** three 5x5 heatmaps (rows = workload, columns = reference workload), values are z-scores in log2 latency space (colour bar label). The diagonal is near zero (each workload vs its own reference: e.g. +2.3, +1.1, +0.5, -1.2 in the anon_fault and file_fault panels), which is a useful sanity check on noise. Large values (hundreds of sigmas) separate anonymous from file-backed workloads. The tlb_flush panel is weak: all values are within about +/-8, and rows that should have no TLB signal also reach -5.2 (pf_anon_write vs pf_major) and -6.0 (pf_zero_page vs pf_major). So the "anon+TLB" class for pf_cow rests on differences of a few sigmas, close to the noise seen in other rows. Also, Fig. 7 compares workloads against each other's references, which is not the same idle-vs-perturbed setup as the main method; the paper does not explain this.

## Key findings to cite (with page numbers)

- Argus: 1 of 60 runs with a wrong deep-path diagnosis (1.7%); best baseline without reference calibration: 19 of 60 (31.7%) (p. 3).
- Without the tree, the LLM fabricates kernel function names (e.g. `alloc_cold`, `page_alloc`); the tree removes fabrications entirely (p. 3).
- Adding a tree alone made things slightly worse: 31/60 vs 27/60 wrong, because the agent "descends the tree without sufficient evidence" (p. 3).
- Median time-to-diagnosis 30.9 s for Argus vs 26.3-33.4 s for baselines (p. 4).
- Per-call overhead on a fault-heavy microbenchmark: ftrace func_graph 11.9 us; eBPF count-only kprobe 49 ns; eBPF kprobe+kretprobe 201 ns (p. 3-4).
- The static tree limits coverage: pf_cow's THP cost sits in mmap_lock, slab and RCU paths missing from the tree (p. 4).

## Quotable sentences

> "an agent needs a reference value: only a significant deviation of the observed measurement from this reference indicates a bottleneck." (p. 2)

> "without a structured view of the kernel's code paths, the agent invents function names or guesses an incorrect fine-grained diagnosis." (p. 2)

> "without a reference measurement, its probes cannot establish whether a measured value deviates from normal operation." (p. 3)

> "adding a tree and probes without reference calibration does not prevent incorrect deep-path diagnoses." (p. 3)

> "The missing paths in the current tree limit the diagnosis for pf_cow." (p. 4)

## Methodology weaknesses and things glossed over

- **The metric rewards abstaining.** Only wrong deep diagnoses count as errors. Abstentions and shallow answers are never penalised, and there is no recall or "found the true cause" rate. Argus could score near 0 errors by abstaining often. Fig. 6 confirms this: misses (pf_cow) and shallow answers are drawn as 100% correct (p. 4).
- **Ground truth is not defined.** "The cell's true bottleneck" (p. 3) is never listed per cell, nor is how it was established. Some cells are "null cells" (p. 3) but which ones is not said.
- **Ratios on one error.** "19x" and "27x/31x" come from 1/60 vs 19, 27, 31/60 (p. 3). No confidence intervals. Three reps per cell.
- **The LLM is not named.** No model, prompt, temperature, token cost, or agent framework (OpenCode and AlphaEvolve are cited as examples only, p. 2). Not reproducible from the paper.
- **The baselines are not fair to the LLM in one way.** Argus's stop/descend choice is a numeric rule; the baselines let the LLM decide. So the comparison is partly "fixed rule vs LLM judgement", which is a different claim from "reference calibration helps".
- **tau = 3 "set empirically"** (p. 3) on what data? If tuned on the same matrix, it is tuned on the test set. Units of delta are only implied by Fig. 7. Fig. 1 says epsilon, text says tau.
- **The tree is hand-built and small.** Size, source and how it is kept in sync with kernel versions are not given. The authoring gap is partly moved to whoever writes the tree.
- **Reference needs an idle re-run of the same workload.** That is easy for microbenchmarks; hard in production or for one-off incidents. Noise of the reference (how many idle runs) is not stated, though the intro says references are noisy and hardware-dependent (p. 2).
- **Time-to-diagnosis** does not say whether the idle reference profiling time and eBPF verifier retries are included (p. 4).
- **No hardware, kernel version, or workload sizes** are given.
- **Narrow domain.** Almost all paths are in paging; one scheduler leaf. Microservices are named as motivation (p. 1) but none are tested.
- **Fig. 7 setup differs** from the main method (cross-workload references) and is not explained; the TLB class is within noise (see above).
- **Overhead comparison omits LTTng**, even though LTTng is cited as a static-tracepoint tool (p. 1). Only ftrace func_graph (a heavy mode) is compared.

## Open questions the paper leaves

- What is Argus's recall (share of cells where the true path is reported)? Our evaluation reports correct verdicts, not only wrong ones, so we can answer the matching question for our setup.
- Does the idle-reference idea work when no clean idle run exists (live microservice incidents)? Our dataset has baseline runs per environment; we could test "decide against the baseline run" vs our fixed thresholds.
- How sensitive is the result to tau and to the number of reference runs? Not answered.
- Can the tree be generated automatically (their future work, p. 4)? Our blueprints face the same coverage question: problems outside the 74 blueprints.
- Does agent-written probing beat fixed tools on the same faults? Nobody has compared active probing with passive post-hoc kernel traces on one labelled dataset. Our 1079 labelled runs could host the passive side; the active side needs live reruns.
- Which LLM, and how much does the model matter? Not answered.

## How we can use it

- **Related-work sentence (draft):** "Nitu et al. (2026) let an LLM agent write eBPF probes that descend a hand-built tree of kernel code paths, and decide each step by comparing latencies with an idle reference run; they report that without this reference the agent makes wrong deep diagnoses in about a third of runs. Our blueprints share the idea of a fixed decision rule, but encode a full diagnosis procedure per problem type and work post hoc on recorded LTTng kernel traces of microservices."
- **Method to borrow:**
  - Their baseline ladder (prior only -> + structure -> + measurements -> + reference) is a clean ablation design. Our "agent with no / wrong / correct blueprint" is similar; we could add "tools without decision rules" as a rung to isolate the rule, which is exactly what their B-LLM-Prior-Tree-Probes vs Argus contrast isolates.
  - Split errors into "wrong attribution" and "fabrication" (p. 3). We can count fabricated tool names, process names, or kernel functions in our agent answers.
  - Report abstentions as a separate outcome, but also penalise misses (do better than they do).
- **Compare with our results:**
  - Expert knowledge: Argus encodes knowledge as a code-path tree plus one generic numeric rule. Ours: one written blueprint per problem with mechanism, signal, decision rule, procedure and limits, plus a selector. Theirs is generic but shallow (only "which path got slower"); ours carries the causal story (why it got slower), at the cost of writing 74 blueprints.
  - Data: Argus collects targeted eBPF kprobe latencies live, on demand. We use full LTTng kernel traces recorded once, plus other modalities. They need the system to rerun the workload; we do not.
  - Evaluation: they have 60 runs per method, 3 reps, no held-out split, no cost, no named model. We have a frozen dev/test protocol, a held-out test set, 1079 runs, and cost. Our evaluation is much stronger; say so carefully.
  - Their main result (LLM judgement without a reference makes wrong deep calls; a fixed rule fixes it) agrees with our design of fixed tools with verdict lines.
- **Weakness or reviewer comment of ours it helps fix:**
  - Reviewer: "Why not let the agent write its own probes instead of fixed tools?" Answer with their numbers: free agent probing without a calibrated rule gave 31.7% wrong deep diagnoses (p. 3), and agents fabricate kernel names without structure (p. 3).
  - Reviewer threat against us: "Fixed blueprints cannot cover new problems." Their tree has the same limit (pf_cow, p. 4); we should report our coverage limit and what the selector does on an unknown problem.
  - Reviewer threat against us: "Full LTTng kernel tracing is heavy; targeted eBPF costs ~201 ns per call." We need our own measured overhead numbers from the VM, and a note that LTTng can also do targeted kprobe/kretprobe events (to verify for our LTTng 2.15 setup).
  - (No PLAN.md ids checked; leave mapping to the main agent.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link. It is an LLM agent that localizes performance bottlenecks with kernel instrumentation (eBPF kprobes/kretprobes, perf). Same goal as ours at the kernel level, different style: active, iterative, generic tree search on one host vs our passive, per-problem blueprints on recorded LTTng traces of microservices. Its overhead numbers (ftrace vs eBPF per call) are relevant when we justify our tracing cost.

## To verify

- Venue: none printed; check if it was accepted at a workshop.
- Whether arXiv ID 2609.35508 resolves and matches this PDF (v1, 28 Sep 2026, p. 1).
- Whether LTTng 2.15 kprobe/kretprobe (`--probe`, `--function`) events would give the same per-call latency signal on our VM, before we claim it in a reply to reviewers.

## Terms

- eBPF: a way to run small, safety-checked programs inside the Linux kernel, for example to count or time kernel function calls.
- eBPF verifier: the kernel check that refuses an eBPF program unless it is safe (bounded loops, valid memory access).
- eBPF map: a key-value store in the kernel that eBPF programs use to keep counters, read later from user space.
- kprobe / kretprobe: hooks placed on entry to / return from almost any kernel function; together they time each call.
- multiplexed probe: one eBPF program that hooks many kernel functions at once and shares one map.
- reference calibration: comparing a measurement with the same workload's measurement on an idle system, to tell normal from abnormal.
- RMV / PMV: reference and perturbed measurement vectors; per-path counts and latencies from the idle run and from the run under the problem.
- authoring gap: writing kernel probes needs kernel expertise most developers lack.
- interpretation gap: tools give numbers but leave reading them and choosing the next probe to the human.
- abstain: the tool reports "no bottleneck found" instead of a cause.
- fabrication (hallucination type): the agent names a kernel function that does not exist.
- wrong attribution: the agent names a real kernel function that the workload does not actually stress.
- THP (transparent huge pages): the kernel backs memory with 2 MB pages automatically; making them can force costly memory compaction.
- memory compaction: the kernel moves pages around to create large free blocks for huge pages.
- anonymous page fault: a fault on memory not backed by a file (heap, stack); minor if no disk read is needed.
- file-backed / major page fault: a fault on memory mapped from a file; major if the data must be read from disk.
- copy-on-write (CoW): after fork, pages are shared until one side writes, then the kernel copies the page.
- TLB shootdown: telling other CPUs to drop stale address translations after a mapping changes; costs interrupts.
- ftrace func_graph: the Linux function-graph tracer, records entry and exit of every traced kernel function; heavy.
- time-to-diagnosis (TtD): wall time from start until the agent gives its answer.
