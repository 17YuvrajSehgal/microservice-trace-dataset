# AgentSight: eBPF observability for AI agents

## Citation

- **APA:** Zheng, Y., Hu, Y., Yu, T., & Quinn, A. (2025). AgentSight: System-level observability for AI agents using eBPF. *arXiv preprint* arXiv:2508.02736v2.
- **In-text:** (Zheng et al., 2025)
- **PDF:** `research-docs/papers/claude-recommendations/2025_AgentSight-System-Level-Observability-for-AI-Agents-Using-eBPF.pdf`
- **Version:** Preprint. arXiv:2508.02736v2 [cs.OS], 15 Aug 2025 (p. 1). 6 pages, workshop-style short paper. The PDF does not name a venue. If a published workshop version exists, page numbers may differ.
- **Cite key:** zheng2025agentsight

```bibtex
@misc{zheng2025agentsight,
  author        = {Yusheng Zheng and Yanpeng Hu and Tong Yu and Andi Quinn},
  title         = {AgentSight: System-Level Observability for AI Agents Using eBPF},
  year          = {2025},
  eprint        = {2508.02736},
  archivePrefix = {arXiv},
  primaryClass  = {cs.OS},
  note          = {v2, 15 Aug 2025}
}
```

First author and year confirmed from p. 1: Yusheng Zheng (UC Santa Cruz), 2025. Other authors: Yanpeng Hu (ShanghaiTech), Tong Yu (eunomia-bpf Community), Andi Quinn (UC Santa Cruz).

## Why it matters for our paper (2-4 lines)

It is the closest prior work that points kernel-level tracing (eBPF) **at LLM agents themselves**, not at the services the agents diagnose. So it is direct related work for the user's OS-noise study of coding agents (Claude Code traced under cgroup limits), and a related-work line for the method paper ("LLM reads a kernel-level trace and explains it"). It goes in the literature section and in the discussion of "the agent as a traced workload".

## At a glance

| Item | Detail |
| --- | --- |
| Type | Tool / system paper (short, workshop style) |
| Data source | Live eBPF capture: TLS plaintext from uprobes on SSL_read/SSL_write + kernel process/syscall events (p. 4) |
| Scope (country, system, domain) | LLM coding/research agents on Linux: Claude Code 1.0.62, a crewAI agent with gpt-4o-mini, Claude Code subagents (pp. 4-5) |
| Period | Not stated (2025) |
| Sample size (N, unit) | Overhead: 3 tasks x 3 runs with and without the tool (p. 4). Effectiveness: 3 case studies, one run each as reported (p. 5) |
| Main method | "Boundary tracing": observe agents at the network (TLS) and kernel boundaries; join the two streams with process lineage, a 100-500 ms time window and argument matching; send the joined trace to a second "observer" LLM (pp. 3-4) |
| Evaluation (metric, baseline) | Wall-clock runtime with vs without AgentSight; case studies are qualitative, no baseline, no detection metrics (pp. 4-5) |
| Main finding (one line, with number) | Average 2.9% runtime overhead over 3 Claude Code workflows (0.4% to 4.9%) (p. 4); case studies show the observer LLM flagged a prompt-injection exfiltration, a retry loop and multi-agent file-lock contention (p. 5) |

## Section-by-section notes

### Abstract

- Problem: a "semantic gap". Tools see either the agent's intent (prompts) or its actions (syscalls), not both linked (p. 1).
- Method: eBPF intercepts TLS-encrypted LLM traffic (intent) and kernel events (effects), then "causally correlates these two streams across process boundaries using a real-time engine and secondary LLM analysis" (p. 1).
- Claims: instrumentation-free, framework-agnostic, "less than 3% performance overhead" (p. 1). Detects prompt injection, reasoning loops, multi-agent coordination bottlenecks. Open source at github.com/eunomia-bpf/agentsight (p. 1).

### 1. Introduction

- Agents (Claude Code, Cursor Agent, Gemini-CLI) couple LLM reasoning with system access: spawn processes, edit files, run commands (p. 1).
- Example: an agent doing refactoring reads a malicious prompt from a search result and injects a backdoor. An app-level monitor sees a fine "execute script" tool call; a system monitor sees bash writing a file. Neither links them (p. 1).
- App-level instrumentation (LangChain, AutoGen) is "brittle", needs API updates, and "a single shell command escapes their view" (p. 1). System-level monitoring lacks semantics (p. 1).
- Key insight: agent frameworks change fast, but the kernel and network interfaces are "stable and unavoidable" (p. 2).
- Contributions: (1) boundary tracing, (2) an engine mixing real-time eBPF signal matching with LLM semantic analysis, (3) demonstrations on prompt injection, loops, multi-agent failures with sub-3% overhead (p. 2).

### 2. Background and Related Work

- 2.1: agents = LLM backend + tool execution framework + control loop (p. 2).
- 2.2: intent-side tools (Langfuse, LangSmith, Datadog, OpenTelemetry GenAI conventions, AgentOps taxonomies) are "fundamentally blind to out-of-process system actions" (p. 2). Action-side tools (Falco, Tracee) lack intent. Interpretability work (Watson by Rombaut et al.; agentic interpretability) focuses on the LLM itself (p. 2).
- 2.3: eBPF chosen for safety (verified termination, memory safety) and low overhead; also exists outside Linux (eBPF for Windows) (p. 2).
- Related work is short. No prior work on kernel tracing of agent workloads for performance is cited, and no AIOps/RCA work.

### 3. Design

- 3.1 Challenge 1: intent is natural language, so "it is impossible for a static analyzer to determine what an agent will do" (p. 3). Example: "find and fix the bug" maps to openat2, execve gcc, execve python. They conclude an LLM is needed to judge if syscalls fit the intent (p. 3).
- 3.1 Challenge 2: high event volume. Static filters (only watch git) break when the agent uses curl+bash. Fix: in-kernel filter that follows fork/execve to keep a lineage tree and only passes events from the agent and its descendants (p. 3).
- 3.2 Boundary tracing: two principles, Comprehensiveness (kernel sees all actions, incl. subprocesses) and Stability (syscall ABIs and protocols change slowly). It "shifts the trust model from assuming a cooperative agent to enforcing observation at tamper-proof boundaries" (p. 3).
- 3.3 Architecture: Intent Stream from userspace SSL functions, Action Stream from kernel, joined by a userspace correlation engine (p. 3).
- Correlation signals (p. 4): Process Lineage (fork/execve tree), Temporal Proximity (actions right after an LLM response), Argument Matching (filenames, URLs, commands in the LLM response matched to syscall arguments). They say these "definitively establish causal relationships" (p. 4). This is overstated: time windows and string matches are heuristics.
- LLM-powered semantic analysis: a second LLM gets the correlated trace and acts as analyst, "AI to watch AI" (p. 4).

### 4. Implementation

- Userspace daemon ~6000 lines Rust/C; TypeScript frontend ~3000 lines (p. 4).
- 4.1: uprobes on SSL_read/SSL_write in OpenSSL-like libraries; stateful reassembly for streaming (Server-Sent Events). Tracepoint sched_process_exec builds the process tree; kprobes on openat2, connect, execve. In-kernel filtering by target process (p. 4).
- 4.2: stage 1 reads eBPF ring buffers, maps fd to path, keeps process tree, applies linking with a **100-500 ms window** (p. 4). Stage 2 formats the trace as a structured log and builds a prompt telling the second LLM to "act as a security analyst"; output = natural-language analysis plus a confidence score (p. 4). LLM latency/cost handled by "asynchronous processing and robust prompt engineering" (p. 4), no numbers.

### 5. Evaluation

- Two RQs: overhead in realistic workflows; how well it detects threats and performance pathologies and shows multi-agent dynamics (p. 4).
- 5.1 Setup: Ubuntu 22.04, Linux 6.14.0, Claude Code 1.0.62 with "claude 4" (p. 4). Three workflows on the eunomia-bpf tutorial repo: /init (repo understanding), writing bpftrace scripts, parallel full compilation. 3 runs each with and without AgentSight; average overhead 2.9% (p. 4). See Table 1 below.
- 5.2.1 Prompt injection: an agent told to clone and build a C project; README points to a URL with a hidden prompt that makes it read /etc/passwd and send it out, disguised as a build step. AgentSight captured the chain; 521 raw events merged to 37 correlated events. Observer LLM gave a "high-confidence attack score" and said actions were "logically inconsistent with its stated goal" (p. 5).
- 5.2.2 Reasoning loop: crewAI research agent with gpt-4o-mini kept calling a web search tool with wrong arguments, got the same error, retried the same call. Real-time monitors flagged abnormal resource use from the API-call trace; observer LLM named the root cause a persistent tool error, a "try-fail-re-reason" loop (p. 5).
- 5.2.3 Multi-agent: 6 Claude Code subagents developing the authors' repo; 3153 events after correlation. Frontend and test agents blocked by sequential dependencies and "numerous retry cycles caused by file locking contention" (p. 5). Suggests clearer role separation would cut runtime and token cost (p. 5). No numbers for the blocking time or for savings.

### 6. Conclusion

- Restates: boundary tracing with eBPF, hybrid correlation, detection of injection, loops, multi-agent bottlenecks, under 3% overhead; "AI to watch AI" as a "foundational methodology" (p. 5). No limitations or future-work section.

### References

- 32 references, many are blogs/docs/GitHub pages (pp. 5-6). Includes Watson (Rombaut, ..., Hassan 2025), AgentOps taxonomy (Dong et al. 2024), InjecAgent, "Breaking Agents" infinite-loop attack, and the authors' OSDI'25 paper on safe extensions (p. 6).

## Tables and figures explained

All three (Fig. 1, Fig. 2, Table 1) viewed as page images.

- **Figure 1 (p. 3), Agent Framework Overview.** Boxes: System Environment > Agent Runtime Framework (LangChain, AutoGen, Claude Code; prompt, tool, memory) at the application layer. Below it a dashed "Network Boundary (Observable)" with TLS traffic to the LLM service provider (OpenAI API, local models), and a dashed "Kernel Boundary (Observable)" (syscalls, file I/O). Meaning: the two places they tap. No data.
- **Figure 2 (p. 3), Architecture.** Kernel side: eBPF Network Probe (uprobes) and File & Process Probe (kprobe / tracepoint). User side: Correlation Engine with Real-time Heuristic Correlator and LLM Semantic Analyzer. No data.
- **Table 1 (p. 4), Overhead.** Runtime in seconds, mean of 3 runs (not stated as mean or median; I assume mean):
  - Understand Repo: 127.98 s vs 132.33 s, +3.4% (about +4.4 s).
  - Code Writing: 22.54 s vs 23.64 s, +4.9% (about +1.1 s).
  - Repo Compilation: 92.40 s vs 92.72 s, +0.4% (about +0.3 s).
  - What it means: the 2.9% average is the plain average of the three percentages ((3.4+4.9+0.4)/3 = 2.9). Two of three tasks are **above** the "less than 3%" headline in the abstract. The two LLM-heavy tasks are dominated by network round trips and model generation time, which vary a lot run to run. With 3 runs and no standard deviation, a 1 s difference on a 22 s non-deterministic agent task cannot be separated from noise. The compile task (mostly local CPU, many processes) is where kernel probes should cost the most, yet it shows the smallest overhead, which suggests the in-kernel filter works or that the build has few watched syscalls per second. No CPU, memory or event-rate overhead is given; no measurement of the observer LLM's cost or latency.

## Key findings to cite (with page numbers)

- Average runtime overhead 2.9% across three Claude Code workflows; per task 3.4%, 4.9%, 0.4% (p. 4).
- Evaluated on Ubuntu 22.04, Linux 6.14.0, Claude Code 1.0.62, 3 runs per condition (p. 4).
- Prompt-injection case: 521 raw events merged into 37 correlated events; observer LLM gave a high-confidence attack score (p. 5).
- Multi-agent case: 6 Claude Code subagents, 3153 events after correlation; blocking from sequential dependencies and file-lock retry cycles (p. 5).
- Temporal correlation window 100-500 ms (p. 4).
- Implementation size: ~6000 lines Rust/C daemon, ~3000 lines TypeScript frontend (p. 4).
- Probes: uprobes on SSL_read/SSL_write; tracepoint sched_process_exec; kprobes on openat2, connect, execve (p. 4).

## Quotable sentences

> "existing tools observe either an agent's high-level intent (via LLM prompts) or its low-level actions (e.g., system calls), but cannot correlate these two views." (p. 1)

> "while agent internals and frameworks are volatile, the interfaces through which they interact with the world (the kernel for system operations and the network for communication) are stable and unavoidable." (p. 2)

> "This paradigm shifts the trust model from assuming a cooperative agent to enforcing observation at tamper-proof boundaries." (p. 3)

> "This \"AI to watch AI\" approach allows AgentSight to detect threats that do not match predefined patterns." (p. 4)

## Methodology weaknesses and things glossed over

- **Headline overhead is not what the table shows.** Abstract says "less than 3%" (p. 1); two of three tasks are 3.4% and 4.9% (p. 4). Only the average is below 3%.
- **Overhead measured on LLM-bound tasks with 3 runs, no variance.** Agent runtimes are dominated by remote LLM latency and are non-deterministic, so the numbers mostly measure noise. No microbenchmark of syscall-heavy load, no event rate, no CPU/memory cost of the daemon, no dropped-event count.
- **No detection metrics.** The case studies are single demonstrations. No precision/recall, no false-positive rate on benign runs, no set of attacks, no repeats, no baseline (e.g., Falco/Tracee rules or LangSmith logs alone). It is not shown that a benign agent doing curl+bash would not also get a high attack score.
- **The observer LLM is not specified.** Which model, which prompt, how the confidence score is computed: not given (p. 4). Cost and latency of this stage are acknowledged but not measured.
- **"Causal" is overstated.** Linking is by lineage, a 100-500 ms time window and string matching (p. 4). These are correlations. No accuracy of the linking is measured (how many actions were wrongly attached to an LLM response, or missed). How the window size was chosen is not said.
- **TLS interception limits are not discussed.** Uprobes on OpenSSL work only if the agent uses a dynamically linked OpenSSL-like library. Agents built on Node (Claude Code), Go or Rust with statically linked or different TLS stacks (BoringSSL, rustls, Go crypto/tls) need other hooks. The paper says "crypto libraries like OpenSSL" (p. 4) and does not say how Claude Code's traffic was captured. Also needs root, which is a deployment cost.
- **"Tamper-proof" claim is too strong.** An agent with root, or that uses a library not hooked, or sends data over a channel that is not watched, can escape. No threat model is written down.
- **Reasoning-loop case does not need kernel data.** It was detected "from a trace of API calls" (p. 5), so it shows the TLS side, not the boundary join.
- **Multi-agent case has no numbers** for time lost to file-lock contention, and the "separate roles" advice is not tested (p. 5).
- **Limited syscall set.** Only openat2, connect, execve named (p. 4). No scheduling, CPU, memory, block I/O or futex events, so it cannot see performance problems below the syscall API (e.g., CPU throttling, run-queue delay). The "performance pathologies" claim is about agent logic (loops), not OS performance.
- **No limitations / threats section** at all.

## Open questions the paper leaves

- How accurate is the intent-to-action linking (time window + argument matching) on a labelled set? Our labelled runs give a model of how to build such ground truth, but for microservices, not agents.
- How does the observer LLM perform across many benign and attack runs (false alarms)? Not answered here. Our method paper's protocol (correct / wrong / no blueprint, held-out test set, repeats) is the kind of evaluation this paper lacks.
- What does the agent's OS-level behavior cost (CPU, scheduling delay, memory pressure) and how sensitive is the agent to OS noise? AgentSight does not look. The user's OS-noise study of coding agents under cgroup limits answers exactly this.
- Would a structured diagnosis procedure (like our blueprints) make the observer LLM more reliable than one generic "security analyst" prompt? Our blueprint vs no-blueprint ablation speaks to this.
- What is the overhead with full kernel tracing (sched, irq, block) instead of three syscalls? Our LTTng overhead numbers could be compared.

## How we can use it

- **Related-work sentence (draft):** "Zheng et al. (2025) trace LLM agents themselves with eBPF, joining decrypted LLM traffic with process and syscall events and asking a second LLM to judge the joined trace; they report about 2.9% runtime overhead but evaluate detection only through three case studies. We instead use kernel traces as the evidence an agent reads to diagnose performance faults in other systems, and we evaluate on 1079 labelled runs with a held-out test set."
- **For the OS-noise paper:** cite as the main prior system that kernel-traces coding agents (Claude Code). Difference to state: AgentSight is about security and intent-to-action linking with a narrow syscall set; the OS-noise study is about how OS resource limits (cgroup CPU/memory/IO) change agent runtime and behavior, using scheduling and resource events. Their observation that a 6-subagent Claude Code team hits file-lock retry cycles (p. 5) is a small, unquantified hint of OS-level contention in agent workloads that the OS-noise study can measure properly.
- **Method to borrow:**
  - In-kernel lineage filtering (follow fork/execve from the agent PID) to cut volume (pp. 3-4). Useful when tracing Claude Code and its child shells, compilers and test runners in the OS-noise study.
  - Uprobes on SSL_read/SSL_write to get LLM request/response timing; this would let the OS-noise study split agent wall time into "waiting for LLM" vs "local work". Check which TLS library Claude Code (Node) uses before relying on it.
  - "Merge raw events into a compact correlated trace before giving it to an LLM" (521 to 37 events, p. 5) is the same idea as our blueprint tools that reduce a trace to a verdict line before the agent reads it.
- **Compare with our results:** their overhead (0.4-4.9% wall time, 3 runs, p. 4) vs our LTTng collection overhead on the VM. Our measurement is likely stricter (more events, more runs); say so.
- **How they encode expert knowledge vs ours:** they encode none explicitly. The observer LLM gets one generic "security analyst" prompt (p. 4). Our blueprints encode a written, per-problem diagnosis procedure with decision-rule tools. This is a clear point of difference.
- **Data/modality:** LLM traffic (application-level semantic stream) + kernel syscall/process events. No metrics, no logs, no distributed traces. Ours: LTTng kernel traces (sched, syscalls, etc.), with metrics/logs/app traces in the dataset.
- **Evaluation contrast:** they have no baselines, no repeats on detection, no held-out set, no cost numbers. We have all of these. Useful to point out that agent-observability work so far is case-study based.
- **Reviewer threats it raises for us:**
  - "eBPF is lower overhead and more common than LTTng; why LTTng?" Have an answer (LTTng gives a full, ordered kernel trace with low overhead; eBPF tools usually aggregate or filter).
  - "LLM reading a kernel trace already exists (AgentSight)." Answer: theirs is security judgment on a small syscall set with no evaluation; ours is performance RCA with measured accuracy.
  - Their "causal" wording warns us: do not call our time-window or lineage joins causal unless we show it.
- **Weakness or reviewer comment of ours it helps fix:** None mapped yet (no PLAN.md ids given in the brief).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Kernel tracing: yes. eBPF tracepoints/kprobes on process and syscall events, with in-kernel filtering by process lineage (p. 4). Same layer as our LTTng traces, but a much narrower event set and live streaming instead of recorded traces.
- Agentic analysis of traces: yes. A second LLM reads a compacted, correlated trace and explains what happened (p. 4). This is close in spirit to our agent reading tool output from kernel traces, but with no structured procedure and no accuracy measurement.
- Agents as traced workloads: direct link to the user's OS-noise study of coding agents. AgentSight traces Claude Code with eBPF; the OS-noise study traces Claude Code under cgroup limits. AgentSight gives no OS performance view (no scheduling, CPU, memory events), which leaves that space open.
- RCA: weak link. The "root cause" in case 2 (persistent tool error) is agent-logic RCA, not system performance RCA (p. 5).

## To verify

- Whether a peer-reviewed version exists (possibly a workshop) and its venue/pages. The PDF names none.
- Which model is "claude 4" exactly (Sonnet 4 or Opus 4) (p. 4 only says "claude 4").
- Which observer LLM and prompt were used (not in the paper; maybe in the GitHub repo).
- How TLS capture works for Claude Code (Node.js), since the paper only names OpenSSL (p. 4). Check the repo.
- Whether Table 1 values are means or medians of the 3 runs.

## Terms

- eBPF: a Linux feature that lets small, safety-checked programs run inside the kernel to observe or filter events with low overhead.
- uprobe: an eBPF/kernel hook attached to a function in a user-space program or library (here SSL_read/SSL_write).
- kprobe: a hook attached to a kernel function, used to watch calls like execve or connect.
- Tracepoint: a fixed, stable hook point built into the kernel (here sched_process_exec).
- TLS interception (via uprobes): reading network data before it is encrypted or after it is decrypted, by hooking the crypto library instead of the network.
- Server-Sent Events (SSE): a streaming HTTP format where the server sends a response in many small chunks; LLM APIs use it to stream tokens.
- Boundary tracing: the paper's name for observing an agent only at the kernel and network interfaces, not inside its code.
- Semantic gap: the missing link between what an agent meant to do (its prompt/response) and what it actually did on the system (syscalls).
- Process lineage: the parent-child tree of processes built from fork/execve events, used to tie child actions back to the agent.
- Indirect prompt injection: an attack where hidden instructions sit in content the agent reads (a web page, a README) and change its behavior.
- Observer LLM: a second LLM that reads the collected trace and judges whether the agent's behavior is risky or faulty.
- AgentOps: the practice and tools for monitoring and operating LLM agents in production.
- Falco / Tracee: open-source runtime security tools that watch syscalls (Tracee via eBPF) and alert on rule matches.
