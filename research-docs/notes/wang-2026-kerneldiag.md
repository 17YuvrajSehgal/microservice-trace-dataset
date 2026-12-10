# KernelDiag: Agent-Based Root Cause Diagnosis for Kernel Crashes

## Citation

- **APA:** Wang, W., Wang, Z., Wang, D., Wang, H., & Chen, J. (2026). KernelDiag: Agent-based root cause diagnosis for kernel crashes. *arXiv preprint* arXiv:2607.17722v1 [cs.SE].
- **In-text:** (Wang et al., 2026)
- **PDF:** `research-docs/papers/round1/Wang_2026_KernelDiag.pdf`
- **Version:** Preprint (arXiv:2607.17722v1, dated 20 Jul 2026, p. 1). The PDF uses an IEEE journal layout but names no venue. Page numbers may differ in any published version.
- **Cite key:** wang2026kerneldiag

```bibtex
@misc{wang2026kerneldiag,
  author  = {Wang, Weijing and Wang, Zan and Wang, Dong and Wang, Haichi and Chen, Junjie},
  title   = {KernelDiag: Agent-Based Root Cause Diagnosis for Kernel Crashes},
  year    = {2026},
  eprint  = {2607.17722},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {Preprint, v1}
}
```

## Why it matters for our paper (2–4 lines)

It is the closest "LLM agent + Linux kernel + RCA" paper we have seen. But it diagnoses kernel **crashes** (bugs in kernel code, found by the Syzbot fuzzer), not **performance** problems of applications seen through kernel traces. Use it in related work to separate the two: they localize a faulty kernel method from crash reports, syscalls and console logs; we explain a performance problem of user programs from LTTng kernel event traces. Their per-artifact ablation and their leakage check (post-release set) are useful models for our evaluation section.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (LLM multi-agent framework) + empirical evaluation |
| Data source | KGYM benchmark (Syzbot kernel crashes) + 50 extra crashes fixed after March 2025 (p. 7, p. 12) |
| Scope (country, system, domain) | Linux kernel 4.x to 6.x, 72 subsystems; crash bugs (BUG, KASAN, etc.) (p. 7) |
| Period | KGYM bugs fixed by 2023; post-release set after March 2025 (p. 12) |
| Sample size (N, unit) | 279 crashes (KGYM) + 50 crashes (post-release) (p. 7, p. 12) |
| Main method | Log-to-code mapping by static analysis, then three artifact agents (syscall, log, crash report) on SWE-agent that explore kernel source with custom tools and write "Evidence Graphs", then file-level and method-level localization agents and an explanation agent (p. 3-7) |
| Evaluation (metric, baseline) | Top@1/3/5/10, MRR, MFR for localization; 5-point Likert (Consistency, Usefulness, Clarification) by GPT-5.2 judge and 3 humans; baselines LinuxFL+ and Agentless (p. 7-8) |
| Main finding (one line, with number) | Top@1 file 65.95% vs 51.61% (LinuxFL+), method 33.33% vs 27.96% (Agentless); on NoHint cases method Top@1 is only 5.22% (6 of 115) (p. 8-9) |

## Section-by-section notes

### Abstract
- Problem: fuzzing finds thousands of kernel crashes; finding the root cause is manual and slow (p. 1).
- Claim: LLM RCA methods for distributed systems do not transfer to the kernel. Reasons given: sparse low-level artifacts, mixed evidence types (syscalls, logs, crash reports), and non-linear fault propagation that needs method-level reasoning (p. 1).
- Claims "up to 4x and 2x gains" in settings without hints. These are Top@10 numbers on the small NoHint subsets (see Tables II, III) (p. 1, p. 8-9).

### I. Introduction
- Kernel: over 40 million lines of code; Syzkaller/Syzbot find thousands of bugs per year (p. 1).
- They argue cloud RCA works on rich context (traces, structured logs) and often gives coarse output (failure type, faulty service). The kernel needs method-level output (p. 1).
- Prior kernel work LinuxFL+ uses mainly the crash report. It fails when the root cause is not in the report, and it gives no propagation explanation (p. 1).
- Challenge I: align heterogeneous artifacts (syscalls, logs, crash report) that differ in format and time (p. 2).
- Challenge II: non-linear propagation through macros, callbacks, interrupts, and config-dependent code (p. 2).
- Headline numbers: 65.95% / 33.33% Top@1 at file / method level; "improving over the strongest baseline by 27.78% and 25.68%" (p. 2). Note: these are relative gains, and at method level 25.68% is against LinuxFL+ (26.52%), which is not the strongest baseline at Top@1. Agentless has 27.96%; the gain over it is about 19.2% (my computation from Table III, p. 9).
- On 50 post-release crashes, Top@1 gains of up to 20.69% (file) and 60.00% (method) (p. 2). Again relative.
- Replication package is public: github.com/VikingStudyHard/KernelDiag-Artifact (p. 2, ref [26] p. 14).

### II. Motivation
- Running example: Syzbot EXT4 crash, "kernel BUG in ext4_es_cache_extent" (Fig. 1, p. 3).
- Crash report names neither the true buggy file (fs/ext4/super.c) nor method (__ext4_fill_super) (p. 3).
- The syscall (syz_mount_image$ext4) gives the intent; a console log line (checksum failure in ext4_check_descriptors) narrows the culprit to mount-time metadata checks (p. 3).
- Point: you need to combine artifacts; the crash site is far from the cause (p. 3).

### III. Approach
Three phases (Fig. 2, p. 4).

**A. Log-to-Code Mapping (p. 3-5).**
- Kernel logs often lack function names. Keyword matching ("log", "print") fails because logging hides behind macro wrappers (p. 3-4).
- Method: find "atomic logging sinks" (functions or macros that call printk directly), build a call + macro-expansion dependency graph, take the backward transitive closure. Anything that reaches a sink is a logging site (p. 4).
- Example: logfc -> __plog -> errorfc -> invalfc, so a call to invalfc maps the "Unknown subsys name" log line to its source line (Fig. 3, p. 4-5).
- Not said: how a runtime log line is matched to a format string (string templates? regex?). Accuracy of the mapping itself is never measured.

**B. Agent-Based Causal Reasoning (p. 5-6).**
- One agent per artifact, each with an "artifact-specialized prompt" (p. 5, Fig. 2):
  - Syscall Agent: test intent, functions under test, call paths. Builds a coarse execution skeleton (p. 5).
  - Log Agent: normal flow, anomalous log lines, trace back to the earliest deviation (p. 5).
  - Report Agent: violated invariant (BUG_ON etc.), trace origin of the corrupted state (p. 5).
- Tools: "Semantic Function Introspection" = a static index to fetch full function bodies, macro definitions, struct declarations; plus guided field resolution for x->y accesses (p. 5).
- "Environment-Aware Semantic Pruning" = agent may read the kernel .config to check #ifdef CONFIG_* branches and drop infeasible paths (p. 5-6). This is just giving the agent the config file plus instructions.
- Evidence Graph: agents write nodes (Active Entities, Data Carriers, Logical Constraints) and edges (data/control flow, lifecycle transitions, logical provenance) through a command-line tool with a schema check. Every node carries file, function, line range, which is the anchor to merge graphs across artifacts (p. 6, Fig. 4).

**C. Root-Cause Diagnosis (p. 6-7).**
- File-level Localization Agent: backward reasoning over the graphs, ranks Top-K files, splits them into Tier-1 (origin) and Tier-2 (propagate/expose) (p. 6).
- Method-level Localization Agent: Top-K methods; a method counts as root cause only with an evidence-grounded explanation (p. 6).
- Explanation Agent: writes the fault mechanism and the propagation path to the crash (p. 6-7).
- All prompts are only in the repo, not in the paper (p. 7).

### IV. Study Design
- RQ1 localization; RQ2.1 explanation quality; RQ2.2 link between localization and explanation; RQ3 ablation (p. 7).
- Dataset: KGYM, 279 crashes, kernel 4.x-6.x, 72 subsystems; each has crash report, reproducer, execution traces, golden patch (p. 7). "Execution traces" here are not used as a separate modality anywhere in the method.
- Hint / NoHint split: a case is "Hint" if the faulty file/method name appears in the artifacts (regex on normalized names, then manual check) (p. 7). Table I: file level 244 Hint / 35 NoHint; method level 164 Hint / 115 NoHint (p. 7). So file-level NoHint is only 35 cases.
- Baselines: LinuxFL+ (SWE-agent with kernel heuristics) and Agentless (p. 7). SBFL, MBFL, IRFL and LocAgent rejected with reasons (p. 7).
- For explanation, they build LinuxFL+-Diag and Agentless-Diag: same LLM, prompt and decoding, but the input is the raw crash report plus the baseline's localization rationale (p. 7-8).
- Metrics: Top@k (k = 1, 3, 5, 10), MRR, MFR (rank 11 if not in Top-10) (p. 8). Explanations scored 1-5 on Consistency, Usefulness, Clarification against the official patch comment (p. 8).
- Implementation: Python, SWE-agent backbone; DeepSeek-V3 at temperature 0; K = 10; servers 64 cores, 504 GB (p. 8).
- Baselines run "under their original input assumptions": they do **not** get syscalls or logs (p. 8). This is a key confound (see weaknesses).

### V. Results

**A. RQ1 Localization (p. 8-9).**
- File level, all 279: KernelDiag Top@1 65.95% vs LinuxFL+ 51.61% and Agentless 50.18%; MRR 0.78 vs 0.66; MFR 1.93 vs 2.92 (Table II, p. 8). So about 40 more crashes get the right file first.
- F-NoHint (35 cases): baselines 0% Top@1; KernelDiag 31.43% (= 11 crashes) (p. 8). Top@10 82.86% vs 20.00%, which is the "4x" claim (p. 8).
- F-Hint (244): 70.90% vs 59.02% Top@1; Top@10 99.18%, near ceiling (p. 8-9).
- Friedman chi2 = 82.819, p < 0.001; Wilcoxon p < 0.001 (p. 9). Not stated which per-case value is tested (rank? hit/miss?).
- Method level, all 279: Top@1 33.33% vs 26.52% (LinuxFL+) and 27.96% (Agentless); Top@10 70.25% vs 54.84% / 57.71%; MRR 0.45 vs 0.36 (Table III, p. 9). In plain terms: the right method is first in one crash out of three; it is missing from the Top-10 in about 30% of crashes.
- M-NoHint (115): Top@1 5.22% (6 crashes) vs 0%; Top@10 34.78% vs 12.17% / 17.39% (p. 9). The "2x" claim is this Top@10 number.
- M-Hint (164): 53.05% Top@1, 95.12% Top@10 (p. 9).
- Friedman chi2 = 39.795, p < 0.001 (p. 9).

**B. RQ2.1 Explanation quality (p. 9-10).**
- LLM judge: GPT-5.2, temperature 0. Judge sees patch comment, generated explanation, ground-truth method, patch diff, rubric (p. 9).
- Human: three non-author raters with 3+ years in kernel testing. 60 cases (about 20%) rated by all three; Krippendorff's alpha 0.7506 (Consistency), 0.8350 (Usefulness), 0.7602 (Clarification). Remaining 219 split among the three (p. 9).
- Table IV (GPT-5.2): KernelDiag 2.97 / 2.94 / 4.22 vs LinuxFL+-Diag 2.66 / 2.29 / 3.99 vs Agentless-Diag 2.42 / 2.43 / 3.68 (p. 10). Consistency under 3 out of 5 means on average the explanation only partly matches the real fix, for all methods.
- Table V: humans rate **only KernelDiag**, split by Hit@k. Hit@1 Consistency 4.81 and Usefulness 4.97 (human) vs 3.73 and 3.73 (GPT-5.2); scores fall as k rises (p. 10). So the human study does not compare against baselines, even though the text says it "corroborate[s] the comparative results" (p. 9).
- Fig. 5 example: KernelDiag blames __ext4_fill_super for weak metadata validation. The real patch talks about EXT4_FC_REPLAY being set by a corrupted superblock and skipping sanity checks (p. 10). The method is right but the mechanism in the explanation (checksum failure, no journal recovery) is not the patch's mechanism. Authors present it as a success.

**RQ2.2 Localization vs explanation (p. 10-11).**
- Table VI: KernelDiag correct Top-1 in 93 cases, wrong in 186. Consistency 3.65 vs 2.48; Usefulness 3.73 vs 2.54; Clarification 4.28 vs 4.18 (p. 11).
- Mann-Whitney U with Holm correction: Consistency and Usefulness differences significant (p < 0.001), Cliff's delta 0.33-0.52 (p. 10-11). Clarification not significant (adjusted p 0.409-0.595, delta near 0) (p. 11).
- Meaning: the LLM writes an equally clear story whether or not it found the right method. Fluency does not tell you correctness (p. 11). This is a useful warning for any LLM-judged explanation metric.

**C. RQ3 Ablation (p. 11-12).**
- Variants: drop each artifact; DirectQuery (one LLM call, no exploration); SingleAgent (vanilla SWE-agent with all inputs); drop log-to-code mapping, function introspection, .config, or evidence graph (p. 11).
- Table VII (Top@1 file / method): full 65.95 / 33.33; w/o Report 24.37 / 7.17; w/o Syscall 59.86 / 30.11; w/o Log 60.57 / 29.03; DirectQuery 47.31 / 23.66; SingleAgent 56.99 / 31.90; w/o Log-to-Code 59.50 / 29.03; w/o Introspection 56.99 / 30.47; w/o EnvPruning 58.78 / 29.39; w/o EvidenceGraph 53.41 / 29.75 (p. 11).
- Table VIII (GPT-5.2 judge): w/o Report Consistency drops to 1.14 from 2.97 (p. 11).
- Authors' summary: crash report is the main anchor (method Top@1 -78.49% without it); logs matter on M-NoHint (Top@1 -50.00%) (p. 12).
- My reading: at method level most component drops are 1 to 4 percentage points, that is 3 to 12 crashes out of 279, from a single run each. The -50% on M-NoHint is 5.22% to about 2.6%, i.e. about 3 crashes. M-NoHint ablation numbers are not shown in any table.
- SingleAgent (vanilla SWE-agent with all three artifacts) gets 31.90% method Top@1, only 1.43 points below the full system, and already above both baselines (p. 11). This suggests a large part of the gain over baselines comes from giving the agent more artifacts, not from the special design.

### VI. Discussion
- **I. Data leakage (p. 12).** DeepSeek-V3 released Dec 2024; KGYM bugs fixed by 2023. They add 50 crashes fixed after March 2025. NoHint share: 8% file (4 cases), 24% method (12 cases) (p. 12). Table IX: file Top@1 70% vs 58% / 62%; method Top@1 48% vs 30% / 38%; file Top@10 100% (p. 12). Table X explanation: 3.02 / 3.20 / 4.08 vs lower baselines (p. 12). Note: the post-release set is mostly Hint cases, so it is easier than KGYM; that is why scores go up, not down.
- **II. Other LLM (p. 12-13).** Qwen3-Max: file Top@1 63.44%, method 36.56% (Table XI, p. 13). Qwen3-Max was released Sept 2025 (ref [63], p. 15), so it is also after KGYM: leakage is not tested by this. Overlap: file 146 shared correct, 38 only DeepSeek, 31 only Qwen; method 59 shared, 34 and 43 unique (p. 12). So the two backends disagree on many cases. Run-to-run variance is likely large too, but never measured.
- **III. Cost (p. 12-13).** They admit higher time and token cost but give **no numbers** (p. 12). Argue cost is small next to engineer time (p. 13).
- **IV. Failure analysis (p. 13).** A frame-buffer integer-underflow bug: the artifacts lack the middle steps, so the agent finds the frame-buffer area but not the cause. Proposed future work: lightweight dynamic analysis (breakpoints, targeted logging) (p. 13). Odd detail: the crash report in Fig. 6 is a KASAN in pebs_update_adaptive_cfg (arch/x86/events/intel/ds.c), while the patch comment talks about bit_clear_margins in the frame-buffer console (Fig. 6, p. 13). The report and the patch do not seem to describe the same crash. Either the figure mixes cases or the benchmark label is noisy. Authors do not comment.

### VII. Threats to Validity
- Internal: leakage cannot be fully ruled out (p. 13).
- External: only KGYM and Linux; may not cover production hardware, versions, subsystems (p. 13).
- Construct: subjectivity of human ratings; mitigated with independent raters and alpha (p. 13).
- Not listed: input asymmetry vs baselines, single runs, LLM-judge bias, no cost numbers.

### VIII. Related Work
- Short. Classic RCA on metrics/logs/traces in microservices (Nezha, Eadro, MULAN etc.), then LLM RCA (RCACopilot-style, ReAct, RCAgent, OpenRCA) (p. 13-14). They say these target AIOps with rich context and coarse output (service, category) (p. 14).
- No mention of kernel tracing tools (LTTng, ftrace, eBPF) or performance diagnosis at all.

### IX. Conclusion
- Restates the method and claims (p. 14). No new content, no explicit future work beyond the dynamic-analysis idea in VI-IV.

## Tables and figures explained

- **Fig. 1 (p. 3):** EXT4 crash artifacts. Shows crash report, syscalls, and 4 log lines. Point: log line 651 holds the clue, the crash report does not.
- **Fig. 2 (p. 4):** Architecture. Three lanes (syscalls, logs, report), each with its own prompt bullets, each making its own evidence graph, then localization and explanation agents. Below: per-agent loop of "kernel exploration -> artifact reasoning -> graph update".
- **Fig. 3 (p. 4):** Macro chain invalfc -> errorfc -> __plog -> logfc -> printk. Motivates reachability-based log mapping.
- **Fig. 4 (p. 6):** Three evidence graphs for the EXT4 case on an Entrance-Runtime-Crash Site axis. Graphs are joined by "Same Loc" edges (same source location). Illustration only; no statistics on graph size.
- **Table I (p. 7):** Hint/NoHint counts. Important for reading all later percentages: F-NoHint n=35, M-NoHint n=115.
- **Table II (p. 8):** File-level. Big gap comes from F-NoHint (baselines get 0-2 of 35 at Top@3). On F-Hint all methods are high (Top@10 90-99%). Relative-gain percentages in the text (e.g. 1,150%) come from tiny baseline counts (5.71% = 2 crashes).
- **Table III (p. 9):** Method-level. KernelDiag leads but absolute numbers are modest: 33% Top@1, 70% Top@10. On NoHint, 5% Top@1.
- **Table IV (p. 10):** GPT-5.2 Likert scores, all methods. Differences of 0.3-0.6 points on a 5-point scale. Clarification is high for everyone (3.7-4.2), so it does not separate methods much.
- **Table V (p. 10):** KernelDiag only, by Hit@k subset. Humans more generous than GPT-5.2 on Consistency and Usefulness (4.8-5.0 vs 3.7 at Hit@1). Hit@k subsets are nested (Hit@10 includes Hit@1), and the explanation is always from the Top-1 method, so Hit@3 etc. mix correct and wrong Top-1 cases. Cases with no hit in Top-10 (about 30%) are not reported here.
- **Table VI (p. 11):** Correct vs wrong Top-1. Correctness moves Consistency by about 1.2 points and Usefulness by about 1.2; Clarification by about 0.1.
- **Table VII / VIII (p. 11):** Ablations. Removing the crash report is the only huge drop. Other components: a few points each.
- **Table IX / X (p. 12):** Post-release 50 crashes. KernelDiag still best. With n = 50, one crash = 2 percentage points, so small gaps are a few crashes.
- **Table XI / XII (p. 13):** Qwen3-Max backend. Same ranking; Clarification of KernelDiag 4.71.
- **Fig. 5 (p. 10):** Example explanation vs patch comment (see note above: mechanism differs).
- **Fig. 6 (p. 13):** Failure case (see note above: report and patch appear mismatched).

## Key findings to cite (with page numbers)

- Method-level Top@1 33.33% vs 26.52% (LinuxFL+) and 27.96% (Agentless) on 279 KGYM crashes (p. 9).
- File-level Top@1 65.95% vs 51.61% and 50.18% (p. 8).
- When the faulty method is not named in any artifact (115 crashes), KernelDiag gets it first in 5.22% of cases, baselines 0% (p. 9).
- Removing the crash report drops method Top@1 from 33.33% to 7.17% (p. 11).
- A single SWE-agent given all artifacts reaches 31.90% method Top@1 (p. 11).
- Explanation "Clarification" does not differ between correct and wrong localizations (adjusted p 0.409-0.595, delta near 0) (p. 11).
- Human raters' Krippendorff's alpha 0.75-0.84 on 60 shared cases (p. 9).
- Post-release (after March 2025) 50 crashes: method Top@1 48% vs 30% / 38% (p. 12).
- Two LLM backends agree on only 59 method-level Top@1 hits; 34 and 43 are unique to each (p. 12).

## Quotable sentences

> "the rich operational context (such as end-to-end request traces and structured logs) available in cloud environments is largely absent in kernel scenarios" (p. 1)

> "an LLM can construct a coherent fault-propagation narrative even when it is centered on an incorrect method; therefore, Clarification alone does not indicate that an explanation is grounded in the actual root cause." (p. 11)

> "KernelDiag tends to incur higher time and token costs due to role-specialized agent-based reasoning over heterogeneous artifacts" (p. 12)

> "relying only on preexisting diagnostic artifacts is insufficient for such cases. Future work could combine our approach with lightweight dynamic analysis (e.g., breakpoints or targeted logging in suspicious functions)" (p. 13)

## Methodology weaknesses and things glossed over

- **Unequal inputs.** KernelDiag gets syscalls + logs + crash report + .config; baselines get only the crash report (p. 8). The SingleAgent ablation (vanilla SWE-agent with all artifacts) already beats both baselines (31.90% vs 27.96%, p. 9, p. 11). So the headline gain mixes "more data" with "better method". A fair baseline would feed the same artifacts to LinuxFL+ and Agentless.
- **Relative percentages inflate small numbers.** "1,150%" and "4x" come from baselines hitting 0-7 of 35 cases (p. 8). Absolute counts are not given.
- **"Strongest baseline" claim** at method level uses LinuxFL+ (26.52%) while Agentless (27.96%) is stronger at Top@1 (p. 2, p. 9).
- **Single run, temperature 0.** No repeats, no variance. Temperature 0 does not make API models deterministic. The backend overlap result (p. 12) hints at high variance per case. Ablation gaps of 3-12 crashes may be noise; no significance test on ablations.
- **No cost numbers.** Tokens, dollars, wall time per crash are never reported (p. 12-13).
- **LLM judge sees ground truth** (method, diff, patch comment) (p. 9). Fine for grading, but GPT-5.2 judging DeepSeek output has unknown bias; no check against human scores on the same cases across methods.
- **Human study is not comparative.** Only KernelDiag is rated by humans (Table V, p. 10), yet the text says it corroborates comparative results (p. 9). Raters likely knew they were rating the proposed system.
- **Hit@k analysis is confusing.** Subsets are nested, explanation is always from Top-1, and the 30% of crashes with no hit are left out (p. 9-10).
- **Leakage check is weak.** Post-release set has only 4 file-level and 12 method-level NoHint cases (p. 12), so it tests mostly easy cases. Qwen3-Max is also post-KGYM, so it does not address leakage. Baselines may benefit equally from leakage, so leakage does not explain the gap, but it may explain absolute levels.
- **Log-to-code mapping accuracy never measured.** No precision/recall of the mapping itself.
- **Hint/NoHint labelling** uses regex on "the diagnostic artifacts" (p. 7) without saying which artifacts. If logs count, the split differs between KernelDiag (sees logs) and baselines (do not).
- **Example figures have issues.** Fig. 5 explanation gets the method but not the patch's mechanism (p. 10). Fig. 6 crash report and patch comment seem to be about different code (p. 13).
- **Prompts only in repo** (p. 7). The "expert knowledge" of the system cannot be judged from the paper.
- **Benchmark-only, no practitioner study.** No real developer used it.

## Open questions the paper leaves

- How much of the gain is from extra artifacts vs the design? Needs baselines with equal inputs. Our work: yes, our "agent with no blueprint" and modality ablations are exactly this kind of control.
- Run-to-run variance of agent diagnosis? Our work: we can report repeats per run.
- What does a diagnosis cost (tokens, time)? Our work: we report cost.
- Would kernel **traces** (dynamic events) help where static artifacts fail (Fig. 6)? They propose breakpoints/targeted logging (p. 13). Our work: partly; LTTng kernel traces are that kind of dynamic evidence, though we target performance, not crash bugs.
- Does a fixed per-artifact procedure transfer to new bug types? Our work: our blueprint selector and wrong-blueprint condition test procedure transfer.
- Can explanation correctness be judged without the LLM rewarding fluency? Their RQ2.2 says Clarification is useless for this (p. 11). Our verdict-line + ground-truth label scoring avoids it.

## How we can use it

- **Related-work sentence (draft):** "Wang et al. (2026) use artifact-specific LLM agents over syscalls, console logs and crash reports to localize the faulty method of Linux kernel crashes. Their target is a bug in kernel code; ours is a performance problem in user programs, diagnosed from LTTng kernel event traces with per-problem blueprints."
- **Expert knowledge encoding vs ours:** They encode knowledge as one prompt per **artifact type** (e.g. "Identify violated invariant", "Trace backward to the earliest deviation", Fig. 2, p. 4) plus tools and a graph schema. It is a general procedure for all crash types. Our blueprints encode knowledge per **problem type** (root cause, mechanism, signal, decision rule with verdict line), and we test what happens when the blueprint is wrong or missing. That difference is a clear novelty point for us.
- **Data/modality:** They use static artifacts (crash dump, syscall reproducer, dmesg log, source, .config). No metrics, no app traces, no kernel event traces. Our kernel traces are a different modality.
- **Method to borrow:**
  - Per-modality ablation table (w/o each artifact), as in Table VII.
  - A "post-release" or held-out set to argue against leakage. Ours: a frozen held-out test set plus problems built by us that cannot be in pretraining data.
  - Correct vs incorrect split for explanation scores (Table VI), and their finding that clarity is not correctness.
  - Report a second LLM backend and the overlap of correct cases.
- **Compare with our results:** Not directly comparable (different task, metric is Top@k of a method). We can contrast their method Top@1 33% and NoHint 5% with our blueprint-guided accuracy, while stating that the tasks differ.
- **Weakness or reviewer comment of ours it helps fix:** (PLAN.md ids to verify.) Reviewers may ask: (1) "are gains from the blueprint or from tools/data?" — answer with our tools-only and no-blueprint conditions, which they lacked; (2) "leakage" — we can cite their post-release approach and note our data is new; (3) "single run" — they did one run, we should do repeats; (4) "cost" — they give none; we should give numbers. A reviewer may also say "KernelDiag already does agentic kernel RCA"; we answer that it is crash localization in kernel code, not performance RCA from traces.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA in the Linux kernel domain: yes, direct link on the agentic side.
- Kernel tracing: no. They use no tracer (no LTTng, ftrace, perf, eBPF). Their "syscalls" are the fuzzer's reproducer program, not a syscall trace. Their failure case (p. 13) says static artifacts lack runtime steps and points to dynamic analysis; that is an argument for trace-based evidence like ours.
- Performance: no. All cases are crashes (BUG, KASAN), not latency or throughput problems.
- Their claim that cloud RCA has rich context but kernel has little (p. 1) is a framing we can use: kernel event traces give rich runtime context, which makes kernel-level diagnosis of performance problems possible.

## To verify

- Venue / publication status (only arXiv ID printed; no venue named).
- Whether the replication repo contains the prompts and the post-release 50-crash list.
- Fig. 6 mismatch between crash report (pebs_update_adaptive_cfg) and patch comment (bit_clear_margins): check the Syzbot link in footnote 3 (p. 13).
- Which artifacts the Hint/NoHint regex is applied to (p. 7).
- Our PLAN.md reviewer ids for the "How we can use it" items.

## Terms

- Syzkaller / Syzbot: Google's kernel fuzzer and the service that runs it continuously and reports the crashes it finds.
- KGYM: a public benchmark of 279 real Linux kernel crashes with crash reports, reproducers and the fixing patches.
- Crash report: the kernel's printout at a crash (error type, registers, call stack).
- KASAN: a kernel tool that detects memory errors such as out-of-bounds reads and reports them as crashes.
- BUG_ON / BUG(): a kernel assertion; if the condition fails the kernel stops with a crash report.
- Log-to-code mapping: linking each runtime log line to the exact source line that printed it.
- Atomic logging sink: a function or macro that calls the base print function (printk) directly.
- Backward reachability / transitive closure: following call and macro links backwards to find everything that eventually reaches a given function.
- Evidence Graph: a structured graph the agent writes, with code entities as nodes and cause or flow links as edges.
- Kernel .config: the build settings file that says which kernel features are compiled in.
- Fault localization: ranking code locations (files, methods) by how likely they contain the bug.
- Top@k: share of cases where the true answer is among the first k ranked guesses.
- MRR (mean reciprocal rank): average of 1/rank of the first correct answer; 1.0 means always first.
- MFR (mean first rank): average rank of the first correct answer; lower is better (here 11 if not in top 10).
- Hint / NoHint: whether the true faulty file or method name appears literally in the input artifacts.
- SWE-agent: an open-source LLM agent framework that edits and searches code repositories through shell-like commands.
- Agentless: an LLM fault-localization pipeline without an agent loop (narrow, filter, re-rank).
- LinuxFL+: a SWE-agent based fault localizer adapted to the Linux kernel.
- LLM-as-a-judge: using an LLM to score outputs against a rubric instead of human raters.
- Likert scale: a 1-to-5 rating scale for opinions or quality.
- Krippendorff's alpha: a measure of how much several raters agree; above about 0.67-0.8 is usually accepted.
- Mann-Whitney U test: a test of whether one group's values tend to be larger than another's, without assuming normal data.
- Holm correction: a way to adjust p-values when running many tests at once.
- Cliff's delta: an effect size from -1 to 1 saying how often values in one group beat values in the other.
- Friedman / Wilcoxon signed-rank tests: rank-based tests to compare several or two methods on the same cases.
- Data leakage (LLM): when test cases or their answers were in the model's training data, so scores may reflect memory.
