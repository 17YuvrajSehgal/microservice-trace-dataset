# IOAgent: LLM diagnosis of HPC I/O problems from Darshan traces (with TraceBench)

## Citation

- **APA:** Egersdoerfer, C., Sareen, A., Bez, J. L., Byna, S., Xu, D. (DK), & Dai, D. (2025). IOAgent: Democratizing trustworthy HPC I/O performance diagnosis capability via LLMs. In *Proceedings of the 2025 IEEE International Parallel and Distributed Processing Symposium (IPDPS 2025)*. Pages and DOI: to verify.
- **In-text:** (Egersdoerfer et al., 2025)
- **PDF:** `research-docs/papers/round1/Egersdoerfer_2025_IOAgent.pdf`
- **Version:** arXiv preprint arXiv:2602.22017v2 [cs.DC], 27 Feb 2026 (p. 1 margin). The first page says "Published in the Proceedings of the 2025 IEEE International Parallel and Distributed Processing Symposium (IPDPS 2025)" (p. 1). Page numbers below are the arXiv PDF pages (1 to 13). They will differ from the IPDPS proceedings pages.
- **Cite key:** egersdoerfer2025ioagent

```bibtex
@inproceedings{egersdoerfer2025ioagent,
  author    = {Egersdoerfer, Chris and Sareen, Arnav and Bez, Jean Luca and Byna, Suren and Xu, Dongkuan and Dai, Dong},
  title     = {{IOAgent}: Democratizing Trustworthy {HPC} {I/O} Performance Diagnosis Capability via {LLMs}},
  booktitle = {Proceedings of the 2025 IEEE International Parallel and Distributed Processing Symposium (IPDPS 2025)},
  year      = {2025},
  pages     = {},
  doi       = {},
  note      = {arXiv:2602.22017v2. Pages and DOI to verify}
}
```

## Why it matters for our paper (2–4 lines)

It is the closest "LLM diagnoses performance from a low-level trace" paper outside microservices. It uses HPC I/O traces (Darshan), not kernel traces, and encodes expert knowledge as a RAG index over 66 research papers, not as written diagnosis procedures. It also ships a labelled benchmark (TraceBench, 40 traces). Use it in related work (LLM + trace diagnosis, knowledge injection), in method (why we pre-compute signals with tools instead of feeding raw traces), and in evaluation design (their LLM-judge ranking is a clear example of what we should not do).

## At a glance

| Item | Detail |
| --- | --- |
| Type | method + small benchmark |
| Data source | Darshan I/O counter logs (not DXT per-operation traces) (p. 3) |
| Scope (country, system, domain) | HPC storage I/O: POSIX, MPI-IO, STDIO, Lustre; NERSC and other production HPC systems (pp. 3, 7-8) |
| Period | Not stated. AMReX example trace dated Sep 15 2023 (Fig. 1, p. 4) |
| Sample size (N, unit) | 40 traces: 10 Simple-Bench, 21 IO500, 9 real apps; 182 labelled issues over 16 labels (pp. 7-8, Table III) |
| Main method | Module-wise pre-processing into summary fragments, LLM rewrites them in prose, RAG over 66 papers with LLM source filtering, per-fragment diagnosis, pairwise tree merge (pp. 5-7) |
| Evaluation (metric, baseline) | GPT-4o judge ranks 4 tools (Drishti, ION, IOAgent-gpt-4o, IOAgent-llama-3.1-70B) 1 to 4 on accuracy, utility, interpretability; rank turned into a 0-1 score (pp. 8-9) |
| Main finding (one line, with number) | IOAgent-gpt-4o overall accuracy score 0.641 vs Drishti 0.459 and ION 0.380 (Table IV, p. 9). These are relative rank scores where 0.5 is the middle, not the share of issues found |

## Section-by-section notes

### Abstract

- Problem: scientists depend on few I/O experts to read their I/O traces (p. 1).
- LLM challenges named: long context, missing domain knowledge, hallucination (p. 1).
- IOAgent = module-based pre-processor + RAG domain knowledge integrator + tree-based merger, input is one Darshan trace (p. 1).
- Gives justifications, references, and a chat interface for follow-up questions (p. 1).
- Releases "the first open diagnosis test suite, TraceBench" (p. 1).
- Claims IOAgent "matches or outperforms" state-of-the-art tools and works with both proprietary and open-source LLMs (p. 1).

### I. Introduction

- Darshan and Recorder record I/O traces; PyDarshan, DXT-Explorer interpret them (p. 1).
- Interviews with NERSC I/O experts report a backlog of applications waiting for I/O analysis (p. 1). No numbers given for this backlog.
- Three challenges (p. 2):
  1. Parsed Darshan traces "often surpass millions of lines" and exceed context. Lost-in-the-middle and long-range dependencies hurt. Some issues need correlating parts, e.g. MPI-IO vs POSIX volume.
  2. Domain knowledge is missing or "diluted" in general training data.
  3. Hallucinations. Bigger models help but cost more; the tool should not need expensive models.
- TraceBench: "over 40 Darshan traces", each issue "confirmed by at least two experts" (p. 2).
- Claims to beat Drishti and ION in accuracy, clarity and coverage (p. 3).

### II. Background and related work

- A. Darshan records per-file counters: data volume, op counts, aggregate time, rank info, variability, plus Lustre stripe settings and OST IDs (p. 3). DXT gives per-operation records but has higher overhead and is off by default, so they use only plain Darshan and leave DXT as future work (p. 3).
- B. Drishti: 30 heuristic triggers, 9 issue types (p. 3). Limits: hard-coded thresholds (e.g. writes under 1 MB are "small", flag if over 10% of requests are small), canned messages, no interactivity (p. 3). ION (their own earlier workshop paper) queries an LLM directly with engineered prompts (pp. 3-4).
- C. LLMs, in-context learning, RAG (p. 4).

Note: their critique of Drishti (fixed thresholds) is the same critique a reviewer could raise against our blueprint decision rules with thresholds. Their answer is "let the LLM judge per application". Ours is calibrated thresholds plus evidence lines.

### III. Preliminary study: plain LLM diagnosis

- One trace: AMReX at NERSC, about 722 s, 8 processes, 11 files on Lustre (p. 4). Converted with darshan-parser and given to GPT-4 and GPT-4o with the Fig. 1 prompt (p. 4).
- GPT-4 only produces a generic plan ("graphically plot the time series data...") (p. 4).
- GPT-4o is more concrete but wrong in places (p. 5):
  - Misses the main issue: POSIX used instead of MPI-IO, "likely because the information about the MPI-IO model appears in the latter half of the Darshan trace" (p. 5). This cause is a guess; they do not test it.
  - Repeats a common belief: 1 MB stripe size "is optimal", while stripe count 1 limits parallelism (p. 5).
  - Contradicts itself on write sizes (p. 5).
- o1-preview could not take the full trace (context too small); on smaller traces similar to 4o but too costly (p. 5).
- Llama outputs were omitted because "significantly lower" quality (p. 4).

This is a single-trace anecdote, not a measured study.

### IV. IOAgent design and implementation

- A. Module-based pre-processor (pp. 5-6):
  - Splits the Darshan log into one CSV per module (POSIX, MPI-IO, STDIO, LUSTRE).
  - Hand-written summary extraction functions per module and category produce JSON fragments (Table I, p. 6). Categories: I/O size, request count, file, metadata, rank, alignment, order (POSIX), mount, stripe setting, server usage (Lustre).
  - This is deterministic code doing the counting. The LLM never sees raw counters in bulk.
- B. Domain Knowledge Integrator (RAG) (pp. 6-7):
  - Query construction: an LLM rewrites each JSON fragment into prose, given the code that produced it, the JSON values, and app context (runtime, processes, I/O size share) (p. 6, Fig. 3). Reason: prose matches paper text better in embedding space.
  - Corpus: last five years, ACM DL and IEEE Xplore, queries "HPC I/O Performance" and "I/O Performance issue", top 50 each, manually filtered to 66 works (p. 6).
  - LlamaIndex defaults: chunk 512, overlap 20, cosine similarity, OpenAI text-embedding-3-large (p. 6). They say results were "consistent with reasonable variations" but show no data (p. 6).
  - Search: top 15 chunks per fragment; a cheaper model (e.g. gpt-4o-mini) filters irrelevant ones in parallel, removing "nearly half" (p. 7). Then a first diagnosis per fragment.
- C. Tree-based merge (p. 7):
  - Claim: merging more than two diagnoses at once is "beyond the capabilities of existing LLMs, even proprietary ones" (p. 7). Pairwise merge, each tree level in parallel, keeps references.

### V. Benchmark suite: TraceBench

- Label set of 16 issue types (Table II, p. 7), e.g. high metadata load, misaligned read/write, random access, shared file access, small read/write, server load imbalance, rank load imbalance, multi-process without MPI, no collective I/O, low-level library.
- Simple-Bench (SB): 10 traces from small C programs that inject at least one issue (p. 7). Small, uniform, "should be the easiest" (p. 8).
- IO500: 21 traces from 21 configurations tuned to cause issues, many overlapping (p. 8).
- Real Applications (RA): 9 traces from production systems; two of them are re-collected E2E and OpenPMD runs where the main issue was fixed (p. 8).
- 182 labelled issues in "40+" traces (p. 8). The three subsets add to exactly 40. Table III totals also add up to 182 (I checked).
- Who the experts are, how labels were assigned, and agreement between labelers are not reported.
- No download link for TraceBench appears in this PDF (to verify).

### VI. Evaluation

- Baselines: Drishti (heuristic) and ION (plain GPT-4o prompt) (p. 8).
- A. Metrics (p. 8): accuracy (match to ground truth labels), utility (usefulness "regardless of the factuality of such statements"), interpretability (readability).
- B. LLM-based rating (pp. 8-9): GPT-4o ranks the four tools' outputs from 1 (best) to 4 (worst). Text says accuracy is "relatively easy as we can easily count the number of matched and mismatched issues" (p. 8), but the scoring that follows ranks accuracy too. So the reported accuracy is a judge's relative rank, not a count.
- Bias controls (Fig. 4, p. 9): anonymised tool names (A), rotated rank-slot order (B), rotated content order (C). Each sample ranked four times (p. 9).
- C. Score (p. 9): S = 4 - Rank, so 3 for best, 0 for worst. Summed over traces and divided by 3·|D|. Average across metrics and sources also reported. Judge must explain its ranking.
- D. Ranking results (Table IV, p. 9; text p. 10): both IOAgent variants beat Drishti and ION on average; Llama variant best on Simple-Bench (authors guess GPT-4o gives too much detail there) (p. 10).
- E. Continued user interaction (p. 10, Fig. 5): one IO500 trace with 4 MB I/O and default stripe count 1 / stripe size 1 MB. Asked "How should I adjust the stripe settings?", IOAgent suggests `lfs setstripe -c 4` and `lfs setstripe -S 4M`. One example; called "accurate" with no check.
- F. Why tree-based merge (p. 10, Fig. 6): one example with Llama-3-70B and four summaries (Size, Request Count, Metadata, Request Order). 1-step merge drops non-sequential patterns, stride sizes and the MPI-IO advice; tree merge keeps them. They say IOAgent normally merges 13 summaries (p. 10).

### VII. Conclusion and future work

- Claims a "model-agnostic" framework with results "on-par with or superior to existing, expert-level tools" (p. 10).
- Future work: deeper user interaction, use newer reasoning LLMs, "continual analysis improvements through interaction" (p. 10). DXT traces were named as future work earlier (p. 3).

### References (pp. 11-13)

Read through. Relevant: Drishti [3], ION [9], their LLM log anomaly work [10, 11], Ragas [12], IO500 [21], LlamaIndex [25], lost-in-the-middle [26].

## Tables and figures explained

- **Fig. 1 (p. 4), seen as image.** Prompt + parsed Darshan header, GPT-4 vs GPT-4o outputs. Red text marks the problem parts: GPT-4 ends with generic "plot the time series" advice; GPT-4o states 49152 writes in the 100K-1M range are "efficient" and later flags "small write sizes". Shows self-contradiction, not a rate.
- **Fig. 2 (p. 5), seen.** Pipeline: binary Darshan → parser → module CSVs → summary functions → per-fragment queries → embedding index → source filtering → per-fragment LLM diagnosis → two levels of pairwise merge (fragment level, then module level: POSIX, MPI-IO, STDIO, LUSTRE diagnoses) → final diagnosis.
- **Table I (p. 6), seen.** Which summary categories exist per module. POSIX 7, MPI-IO 5, STDIO 3, LUSTRE 3 = 18 cells. The text says they "typically" merge 13 summaries (p. 10). The gap is not explained (maybe not all modules are present in a trace).
- **Fig. 3 (p. 6), seen.** JSON to prose example. The LLM writes "total of 18.8032 GB of data was written using POSIX" and the diagnosis cites a paper saying STDIO is slower. Small mismatch: the text example uses a "0-100" bin (p. 6) while the figure shows a "10k-100k" bin with "10-100 KB range".
- **Table II (p. 7), seen.** 16 issue labels with one-line definitions. All are configuration / access-pattern issues inside one job. None are about interference from other jobs or the OS.
- **Table III (p. 8), seen.** Label counts per subset. Very uneven: server load imbalance 24, shared file 19, but repetitive access 1, low-level library read 1 and write 1, rank imbalance 2. Several labels exist only in Simple-Bench. So per-label performance cannot be judged, and the authors do not report it.
- **Table IV (p. 9), seen.** Normalised rank scores. How to read them: 4 tools ranked per trace, scores 0 to 3, divided by 3. If there are no ties, the four tools' scores in one cell add to 2.0, so the average is 0.5. Check: overall accuracy 0.459 + 0.380 + 0.641 + 0.513 = 1.993. So a score of 0.5 means "middle of these four", and every number depends on which other tools are in the pool.
  - Overall accuracy: IOAgent-gpt-4o 0.641, IOAgent-llama 0.513, Drishti 0.459, ION 0.380. In rank terms 0.641 ≈ average rank about 2.1 of 4; Drishti 0.459 ≈ average rank about 2.6. The gap is about half a rank place.
  - Real Applications accuracy: Drishti 0.472 vs IOAgent-llama 0.463. Llama does not beat Drishti here, against the text's claim that its results "surpass" Drishti (p. 10). IO500 accuracy: Llama 0.488 vs Drishti 0.480, a tie in practice.
  - Utility overall: gpt-4o 0.609, llama 0.607, Drishti 0.436, ION 0.385. The LLM tools win most on utility and interpretability, which a GPT-4o judge may favour by style.
  - Average overall: gpt-4o 0.632, llama 0.550, Drishti 0.447, ION 0.383.
  - With 9 to 21 traces per column and no spread or test, differences of 0.01 to 0.05 mean nothing.
- **Fig. 4 (p. 9), seen.** Judge prompt. The prompt text says "rank the three diagnoses from best to worst (1-3)" while four tools are listed. Prompt/text mismatch, maybe an old figure.
- **Fig. 5 (p. 10), seen.** Chat follow-up: "only utilizes one OST", recommends 4-8 OSTs for 4 processes and `lfs setstripe -c 4`; stripe size 1 MiB "used in 99.948% of your execution", recommends 4 MB. Qualitative only.
- **Fig. 6 (p. 11), seen.** Tree merge output lists 5 issues (high seeks 48424, non-sequential patterns, small stride sizes, collective I/O advice, metadata contention 48445) with references; the 1-step merge lists 3 vaguer POSIX-related issues and loses the green items. One example, one model.

## Key findings to cite (with page numbers)

- Plain GPT-4o missed the main AMReX issue (POSIX instead of MPI-IO) and repeated a common Lustre misconception (p. 5).
- IOAgent-gpt-4o overall average rank score 0.632 vs Drishti 0.447 and ION 0.383 (Table IV, p. 9).
- IOAgent-llama-3.1-70B overall average 0.550, still above Drishti 0.447 (Table IV, p. 9).
- TraceBench: 40 traces (10 SB, 21 IO500, 9 RA), 182 labelled issues, 16 labels (pp. 7-8).
- RAG corpus: 66 papers; top-15 retrieval; cheaper-model filter removes "nearly half" (pp. 6-7).
- One-step merge of 4 summaries with Llama-3-70B lost key issues; tree merge kept them (p. 10, Fig. 6).

## Quotable sentences

> "diagnosing I/O issues from application traces often requires the involvement of human I/O experts, who possess the specialized knowledge needed to interpret trace data" (p. 1)

> "the task of effectively and consistently merging more than two diagnosis summaries is beyond the capabilities of existing LLMs, even proprietary ones." (p. 7)

> "Drishti relies on hard-coded threshold values (determined via expert knowledge and observations from past experience) for its triggers, which may not be accurate for all applications." (p. 3)

> "We believe that letting capable LLM serve as the judge avoids personal bias, and more importantly, brings in the perspectives of domain users." (p. 8)

## Methodology weaknesses and things glossed over

- **Accuracy is not measured against labels as a count.** The paper says accuracy is easy to count (p. 8) but reports only a judge's relative rank (p. 9). We never learn what share of the 182 issues each tool found, or how many false issues it raised. A tool that finds nothing scores 0 only if the others found something.
- **Zero-sum relative score.** Scores sum to about 2.0 per cell, so they depend on the pool of tools. Adding a weak tool raises everyone else.
- **Judge is GPT-4o, same family as IOAgent-gpt-4o and ION's backbone** (pp. 8-9). Self-preference bias is not discussed. Anonymisation does not hide writing style; Drishti's canned output is easy to spot.
- **Utility is judged "regardless of the factuality"** (p. 8). So a confident wrong answer can score high on utility and interpretability.
- **Tiny, unbalanced benchmark.** 40 traces; several labels appear once (Table III, p. 8). No per-label results, no confidence intervals, no significance tests, no repeat runs of the agent (only the judge is repeated four times).
- **Label process not described.** "at least two experts" (p. 2), but no names, no agreement score, no guideline. Two authors (Bez, Byna) are Drishti authors; label set looks close to Drishti's trigger types. Possible bias either way, not discussed.
- **No component ablation.** No run without RAG, without the prose rewrite, without source filtering. The tree merge is backed by one example (Fig. 6) with a different model (Llama-3-70B, not 3.1).
- **Possible leakage in RAG corpus.** The 66 papers could include Drishti, ION, or IO500 descriptions that describe the same issue types. Not checked.
- **No cost or latency numbers**, although cost is a stated design driver (p. 2) and tree merge adds calls (p. 10).
- **No dev/test split.** Prompts, summary functions and label set were presumably developed while looking at the same traces. Not stated.
- **Hallucination claim not measured.** "Self-reflection" and references are said to reduce hallucination, but no hallucination rate is reported.
- **Minor inconsistencies:** judge prompt says 1-3 for four tools (Fig. 4); "evaluated three times" vs "rank four times" (p. 9); 13 vs 18 summary categories (p. 10 vs Table I); bin mismatch in Fig. 3 (p. 6); "Single-Bench" vs "Simple-Bench" (p. 8).
- **Scope:** only per-job configuration issues from aggregate counters. No timing over the run, no interference, no OS or kernel view.

## Open questions the paper leaves

- What is the true recall and false-positive rate per label? Our work can answer the equivalent for our problems: we score verdicts against ground truth directly.
- Does RAG help at all compared with a short hand-written rule sheet per issue? Our correct / wrong / no blueprint arms are exactly this kind of test for written procedures.
- How sensitive is the result to the judge model? Not testable from the paper. We avoid this by not using an LLM judge for correctness.
- Do results hold on unseen applications (held-out)? Our frozen dev/test protocol addresses this for our setting.
- Can the approach handle time-resolved traces (DXT)? Left as future work (p. 3). Our kernel traces are time-resolved event streams, so our tool layer is one answer.
- Do interactive fix suggestions actually improve performance? Only one example (Fig. 5). Their re-collected E2E/OpenPMD traces hint at before/after, but no result is shown.

## How we can use it

- **Related-work sentence (draft):** "IOAgent (Egersdoerfer et al., 2025) diagnoses HPC I/O problems from Darshan counter logs by summarising each module with fixed code, retrieving passages from 66 research papers, and merging per-fragment diagnoses pairwise; it is evaluated on 40 labelled traces with an LLM judge that ranks tools. Our work differs in data (time-resolved Linux kernel traces of microservices), in how expert knowledge is given (written per-problem blueprints with a tool that prints a verdict, not retrieved paper text), and in evaluation (direct scoring against injected ground truth on a held-out test set)."
- **Method to borrow:**
  - Their pre-processing idea matches ours: deterministic code reduces the trace, the LLM reasons on summaries. Cite it as independent support for "tools first, LLM second".
  - Rewriting numbers into prose before retrieval (p. 6) could help our selector if it ever retrieves blueprints by embedding.
  - Pairwise merge is a possible design if our agent ever has to combine many blueprint verdicts.
  - Their positional-bias controls (A, B, C in Fig. 4) are a good checklist if we ever need an LLM judge for explanation quality (not correctness).
- **Compare with our results:**
  - Knowledge encoding: IOAgent = RAG over 66 papers (general literature), chunked at 512 tokens, filtered by a cheap model. Ours = curated, one-procedure-per-problem blueprints with mechanism, signal, decision rule and limits. Theirs cannot be tested as "wrong knowledge"; ours can (wrong-blueprint arm).
  - Data: aggregate I/O counters for one job vs our kernel event traces over time, across many containers.
  - Evaluation: relative LLM-judge ranks on 40 traces vs our direct verdict scoring on 1079 runs, tools-only sweep, agent arms, held-out test, cost. Our design is clearly stronger on correctness evidence; say so plainly but fairly.
  - Baselines: they compare with a rule tool (Drishti) and a plain LLM (ION). We should keep the same two kinds of baseline: tools-only (our "Drishti") and agent with no blueprint (our "ION").
- **Weakness or reviewer comment of ours it helps fix:**
  - A reviewer may ask "why not RAG over papers or docs instead of hand-written blueprints?" IOAgent is the example to compare against. We should argue with data (wrong/no blueprint arms), and maybe add a RAG-style baseline if cheap.
  - A reviewer may say our decision rules are "hard-coded thresholds", the same critique IOAgent makes of Drishti (p. 3). We need our calibration evidence and the limits section of each blueprint ready.
  - A reviewer may ask for interpretability / usefulness of explanations. IOAgent shows a field norm (LLM judge); if we add it, avoid the same-family judge and score factuality separately.
  - PLAN.md ids: to verify (not given in brief).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct but partial link. It is an LLM agent that diagnoses performance problems from a trace, with expert knowledge injected and a labelled benchmark. Differences: the trace is a user-level I/O profiling log (Darshan counters), not a kernel trace; problems are single-job I/O misconfigurations, not service-level RCA; there is no tool-calling agent loop, just a fixed pipeline plus chat. Its key design choice (code summarises the trace, the LLM reasons on summaries plus knowledge) is the same as ours, which supports our approach. Its weak evaluation (LLM-judge relative ranks) is a contrast we can point to.

## To verify

- IPDPS 2025 page numbers and DOI (not printed in the arXiv PDF).
- Whether TraceBench and IOAgent code are publicly released, and where (no URL in this PDF).
- Whether the IPDPS version has the same Table IV numbers as arXiv v2.
- Author name form "Dongkuan (DK) Xu" as printed (p. 1); BibTeX uses "Xu, Dongkuan".

## Terms

- Darshan: a lightweight HPC tool that records per-file I/O counters (bytes, operation counts, times) for a job.
- DXT (Darshan eXtended Tracing): a Darshan mode that records every single I/O operation with offsets and times, at higher overhead.
- Lustre: a parallel file system used on HPC clusters that spreads files over many storage servers.
- Stripe count / stripe size: how many Lustre storage servers a file is spread over, and how large each piece is.
- OST (Object Storage Target): one Lustre storage unit that holds file stripes.
- MPI-IO: the parallel I/O part of MPI, letting many processes read or write a shared file together.
- Collective I/O: an MPI-IO mode where processes coordinate one combined I/O request instead of many small ones.
- IO500: a standard HPC storage benchmark with configurable workloads.
- Drishti: a rule-based tool that flags I/O issues in Darshan logs using fixed thresholds.
- RAG (Retrieval-Augmented Generation): giving an LLM text chunks found by similarity search in a document index.
- Tree-based (pairwise) merge: combining many partial answers two at a time, level by level, instead of all at once.
- LLM-as-a-judge: using an LLM to grade or rank other systems' outputs.
- Positional bias: an LLM judge preferring an answer because of where it appears in the prompt.
