# Toolformer: Language Models Can Teach Themselves to Use Tools

## Citation

- **APA:** Schick, T., Dwivedi-Yu, J., Dessì, R., Raileanu, R., Lomeli, M., Zettlemoyer, L., Cancedda, N., & Scialom, T. (2023). Toolformer: Language models can teach themselves to use tools. *arXiv preprint* arXiv:2302.04761v1.
- **In-text:** (Schick et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_Toolformer-Language-Models-Can-Teach-Themselves-to-Use-Tools.pdf`
- **Version:** Preprint, arXiv:2302.04761v1, dated 9 Feb 2023 (printed on p. 1). The PDF does not name a venue. A later published version exists elsewhere (see To verify). Page numbers and numbers may differ from that version.
- **Cite key:** schick2023toolformer

```bibtex
@article{schick2023toolformer,
  author  = {Schick, Timo and Dwivedi-Yu, Jane and Dess{\`i}, Roberto and Raileanu, Roberta and Lomeli, Maria and Zettlemoyer, Luke and Cancedda, Nicola and Scialom, Thomas},
  title   = {Toolformer: Language Models Can Teach Themselves to Use Tools},
  journal = {arXiv preprint arXiv:2302.04761},
  year    = {2023},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

Toolformer is the standard citation for "an LLM can learn when to call a tool and what to pass it". It is background for our related-work section on agent tool use. Its key idea (a tool call is kept only if its result helps the model) is close to our rule that a blueprint tool must print a verdict line that actually moves the diagnosis. But Toolformer has no expert procedure, one call per question, and no chaining, while our agent follows a written blueprint and calls many trace tools in sequence. So it is a contrast point, not a method we reuse.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (self-supervised fine-tuning for tool use) |
| Data source | Subset of CCNet web text for training; public NLP benchmarks for testing (LAMA, ASDiv, SVAMP, MAWPS, WebQS, NQ, TriviaQA, MLQA, TempLAMA, DateSet) (p. 4-8) |
| Scope (country, system, domain) | General natural-language tasks. No systems, ops or software data |
| Period | Not stated. Calendar data uses dates from URLs (p. 15) |
| Sample size (N, unit) | Augmented training examples per tool at τf=1.0: 994 (calculator) to 60,974 (Wikipedia search) (Table 2, p. 5); up to 25k examples per API used for training (p. 17) |
| Main method | The LM writes candidate API calls into text, runs them, keeps only calls whose result lowers the loss on the next tokens, then is fine-tuned on that text (p. 2-4) |
| Evaluation (metric, baseline) | Zero-shot accuracy with lenient matching (answer in first 5, 10 or 20 words, or first number); perplexity. Baselines: GPT-J, GPT-J+CC, Toolformer with tools disabled, OPT 66B, GPT-3 175B (p. 5-8) |
| Main finding (one line, with number) | 6.7B GPT-J with tools beats GPT-3 175B on LAMA (T-REx 53.5 vs 39.8, Table 3, p. 6) and math (ASDiv 40.4 vs 14.0, Table 4, p. 6), but not on open QA (WebQS 26.3 vs 29.0, Table 5, p. 7) |

## Section-by-section notes

### Abstract

- Problem: LMs are good at new tasks from few examples but bad at simple things like arithmetic and fact lookup, where small tools are better (p. 1).
- Claim: the LM teaches itself which API to call, when, with what arguments, and how to use the result. It needs only "a handful of demonstrations for each API" (p. 1).
- Tools: calculator, QA system, search engine, translation, calendar (p. 1).

### 1. Introduction

- LLM limits listed: no recent information, hallucination, weak in low-resource languages, bad at exact math, no sense of time (p. 1).
- Prior tool-use work either needs lots of human annotation or is tied to one task (p. 1).
- Two goals: (1) learn tool use self-supervised, because human labels cost money and "what humans find useful may be different from what a model finds useful" (p. 2); (2) keep the model general, so it decides for itself when to use a tool (p. 2).
- Idea in short: a few human examples per API, let the LM annotate a big text dataset with possible calls, keep the calls that help predict later text, fine-tune on them (p. 2).
- Because the method can run on the same pretraining data, the model should not lose general language ability (p. 2).
- Figure 1 (p. 1) shows four examples of calls inside text (QA, Calculator, MT, WikiSearch).

### 2. Approach

- Each tool must take text in and give text out. A call is written as `<API> name(input) → result </API>`. In practice they use the plain tokens "[", "]" and "->" so the vocabulary does not change (p. 2).
- Three steps (Figure 2, p. 2):
  1. **Sample calls.** A prompt with a few examples per tool (Figure 3, p. 3). For each position, compute the chance the model starts a call there. Keep positions above threshold τs, top k. At each, sample up to m calls (p. 3).
  2. **Execute calls.** Whatever the tool is (another network, a Python script, retrieval). Result must be one text string (p. 3).
  3. **Filter calls.** Compare a weighted loss over the next tokens in three cases: call plus result given; no call; call without result. Keep the call only if (best of no-call / call-without-result) minus (call-with-result) is at least τf (p. 3). Plain meaning: keep the call only if the *answer* of the tool makes the following text easier to predict, not just the act of asking.
- The call plus result is given as a prefix, not in the middle, during filtering, because the base model has never seen calls mid-text (footnote 3, p. 3).
- **Fine-tuning:** insert kept calls into the original text and train with the normal LM loss. The text content is exactly the same as the original data, only calls are added (p. 4).
- **Inference:** decode until the model writes "→", stop, call the tool, insert the result and `</API>`, continue (p. 4).

### 3. Tools

- QA: Atlas, a retrieval-augmented LM fine-tuned on Natural Questions (p. 4).
- Calculator: four basic operations, rounded to two decimals (p. 4).
- Wikipedia search: BM25 over the KILT Wikipedia dump. Gives snippets the model must read itself (p. 4).
- Machine translation: NLLB 600M, 200 languages, source language detected by fastText, target always English (p. 4).
- Calendar: returns today's date, no input (p. 4).
- Table 1 (p. 5) gives one input/output per tool.

### 4. Experiments

#### 4.1 Experimental setup
- Data: a CCNet subset; model: GPT-J 6.7B (p. 4).
- Heuristics pick texts where a tool is more likely to help, to save compute (e.g. calculator only for texts with at least three numbers) (p. 4-5).
- Loss weights fall off linearly over 5 tokens (w̃t = max(0, 1 − 0.2t)), so a call only counts if it helps the tokens right after it (p. 5).
- Examples where all calls were filtered out are removed. Authors admit this changes the data distribution but assume it is fine (footnote 4, p. 5).
- Table 2 (p. 5): number of examples kept per tool at τf = 0.5 / 1.0 / 2.0.
- Fine-tuning: batch 128, learning rate 1e-5, 10% warmup (p. 5).
- Baselines: GPT-J; GPT-J + CC (fine-tuned on the same text without calls); Toolformer; Toolformer (disabled), where the `<API>` token probability is set to 0; plus OPT 66B and GPT-3 175B (davinci, not instruction-tuned) (p. 5).

#### 4.2 Downstream tasks
- All zero-shot: instructions only, no task examples. Prior tool work gave task-specific examples (p. 5).
- Decoding change: start a call if `<API>` is in the top k = 10 tokens, not only top 1. At most one API call per input to avoid loops (p. 5-6).
- **4.2.1 LAMA** (fact completion). Wikipedia search is turned off because LAMA comes from Wikipedia. Correct if the answer is in the first five words (p. 6). Gains over best same-size baseline: +11.7, +5.2, +18.6 points. QA tool used in 98.1% of cases (p. 6).
- **4.2.2 Math** (ASDiv, SVAMP, MAWPS). Correct if the first number is right (p. 6). Tools "more than double" performance; calculator used for 97.9% of examples (p. 6). Toolformer (disabled) is also better than GPT-J; authors guess training on calculator outputs taught some math (p. 6).
- **4.2.3 QA** (WebQS, NQ, TriviaQA). QA tool disabled because Atlas was trained on NQ. Correct if answer in first 20 words (p. 6-7). Wikipedia search used 99.3% (p. 7). Still behind GPT-3. Authors blame a weak search engine and no way to rephrase a query or look at more results (p. 7).
- **4.2.4 Multilingual QA** (MLQA). Correct if answer in first 10 words (p. 7). MT tool used 63.8% to 94.9% of the time, Hindi only 7.3% (p. 7). Toolformer does not consistently beat plain GPT-J, because CCNet fine-tuning hurt some languages (p. 7). OPT and GPT-3 mostly fail to answer in English (p. 7).
- **4.2.5 Temporal** (TempLAMA, DateSet). On TempLAMA the calendar is used only 0.2%; the small gain comes from search and QA tools (p. 8). The best plan (calendar then QA) is blocked by the one-call limit and by independent sampling of calls in training (p. 8). On DateSet, the calendar is used 54.8% and explains the gain (p. 8).

#### 4.3 Language modeling
- Perplexity on WikiText and 10,000 held-out CCNet documents (p. 8). Toolformer (disabled) equals GPT-J + CC, so adding calls costs nothing in perplexity (Table 8, p. 8).
- They do not measure perplexity with tools on; it would need summing over all possible calls (footnote 8, p. 8).

#### 4.4 Scaling laws
- Same method on GPT-2 sizes 124M, 355M, 775M, 1.6B, with only QA, calculator, search (p. 8).
- Tool use "only emerges at around 775M parameters" (p. 8). Search helps even small models, maybe because it is easy to use (p. 8).

### 5. Analysis

- **Decoding strategy** (Table 9, p. 9): higher k means more calls. With k = 1, the model calls tools on 40.3% of T-REx and 8.5% of WebQS; with k = 10, 98.1% and 100% (p. 9). At k = 1 the model is "calibrated to some extent": it calls tools on the hard cases. This is lost at higher k (p. 9).
- **Data quality** (Table 10, p. 10): high filter scores usually mean useful calls. Exception: a useless WikiSearch("Fast train success") still lowered perplexity (score 0.92) (p. 9-10). Authors argue some noise is good because it teaches the model not to blindly trust tools (p. 9).

### 6. Related work

- Pretraining with extra text (metadata, HTML, retrieval) always adds the information. Toolformer asks only when needed (p. 9-10).
- Tool-use work splits into heavy human supervision (LaMDA, WebGPT, BlenderBot-style) or few-shot prompting for a known task (PAL, ReAct, Lazaridou et al.) (p. 10). Closest is TALM, which uses a similar self-supervised idea but only for task-specific fine-tuning (p. 10).
- Bootstrapping / self-training history (Yarowsky, STaR, etc.) (p. 10-11).

### 7. Limitations (authors' own)

- No chaining: cannot use one tool's output as another's input, because calls are sampled independently (p. 11).
- No interactive use (no browsing, no query refinement) (p. 11).
- Sensitive to exact input wording when deciding to call (p. 11).
- Sample-inefficient: over a million documents give only a few thousand useful calculator calls (p. 11).
- Ignores the cost of a call when deciding (p. 11).

### 8. Conclusion

- Restates: fine-tuning on calls filtered by perplexity gain lets 6.7B GPT-J beat GPT-3 on several tasks (p. 11).

### Appendix A. API details

- Defaults τs = 0.05, τf = 1.0, top k = 5 positions, m = 5 calls per position. For calculator and MT: τs = 0.0, k = 20, m = 10, τf = 0.5, because the heuristic subsets are small (p. 15).
- QA: Atlas-large for making the data, Atlas-xxl at test time (p. 15). So the tool at test time is stronger than the one used in training.
- Calculator filter rules (three-number windows, "equals", "total of"...) (p. 15).
- Calendar: the "current date" is taken from the document URL; only about 18% of documents kept (p. 15).
- MT: keep paragraphs with a foreign chunk between English text; remove calls where the foreign input appears only after the call, since the model cannot see the future at inference (p. 15).
- A.2: full prompts for all five tools (p. 15-17). Each is 2-5 hand-written examples.

### Appendix B. Training
- Up to 25k examples per API, sequence length 1,024, batch 128, DeepSpeed ZeRO-3, 8 A100 40GB GPUs, BF16, up to 2k steps, checkpoint chosen by CCNet dev perplexity every 500 steps (p. 17).

### Appendix C. Zero-shot prompts
- One plain instruction per task family (p. 17).

### Appendix D. DateSet
- 500 random "current dates", templates in Table 11, 9,400 questions total (p. 17).

## Tables and figures explained

- **Figure 2 (p. 2):** the pipeline on one example. The question "What other name is Pittsburgh known by?" returns "Steel City" and lowers the loss, so it is kept. "Which country is Pittsburgh in?" returns "United States" and does not help, so it is dropped. This is the whole filter idea in one picture.
- **Table 2 (p. 5):** how many training examples survive each threshold. Calculator keeps only 994 at τf = 1.0 versus 60,974 for search. Means the training mix is very unbalanced across tools, and math tool use is learned from few examples.
- **Table 3 (p. 6), LAMA:** Toolformer 33.8 / 11.5 / 53.5 versus GPT-3 26.8 / 7.0 / 39.8. On T-REx that is +13.7 points over a 25x bigger model. Note the QA tool (Atlas) is itself a strong retrieval model, so much of the gain is "a better model answered". The test is lenient (answer anywhere in first 5 words).
- **Table 4 (p. 6), math:** Toolformer 40.4 / 29.4 / 44.0 versus disabled 14.8 / 6.3 / 15.0. Roughly 2.7x to 4.7x. GPT-3 is 14.0 / 10.0 / 19.8. These benchmarks are mostly simple arithmetic word problems; a calculator plus correct expression nearly solves them.
- **Table 5 (p. 7), QA:** Toolformer 26.3 / 17.7 / 48.8 versus GPT-3 29.0 / 22.6 / 65.9. Gains over same-size models are 2 to 8 points. The tool does not close the gap to a big model when the tool is weak (BM25) and single-shot.
- **Table 6 (p. 7), MLQA:** small, mixed gains. Toolformer beats Toolformer (disabled) in every language but loses to raw GPT-J in De, Zh, Ar (e.g. Zh 16.8 vs 18.2). Shows that fine-tuning data shift can cancel out tool benefit.
- **Table 7 (p. 8), temporal:** DateSet 27.3 versus at most 5.9 for others, a real tool effect. TempLAMA 16.3 versus 15.5 for GPT-3 is small and not from the calendar.
- **Table 8 (p. 8), perplexity:** 10.3 / 10.5 for both GPT-J + CC and Toolformer (disabled). No cost to normal language modeling. Measured only with tools off.
- **Figure 4 (p. 9), scaling (looked at as image):** three panels (LAMA, math, QA) by model size. Read from the plot (approximate): at 6.7B, LAMA ~29 with tools vs ~18.5 without, GPT-3 line ~24.5; math ~26.5 vs ~11, GPT-3 ~14.5; QA ~31 vs ~27.5, GPT-3 ~39. For the two smallest models, the with- and without-tool curves almost touch on LAMA and math. Meaning: a weak model cannot use tools well; the gap grows with size.
- **Table 9 (p. 9), decoding k:** T-REx 34.9 (no calls) → 47.8 (k=1, 40.3% calls) → 53.5 (k=10, 98.1% calls). WebQS 18.9 → 19.3 (k=1, 8.5% calls) → 26.3 (k=3 and 10). At k=1, the examples without a call score 44.3 on T-REx, higher than the 34.9 average with no calls, so the model chose to call on the hard ones. At k=10 the few no-call cases score only 22.5. Meaning: forcing more calls raises accuracy but the model's own judgment of "when" is lost. Most of the headline gain comes from a decoding trick that pushes calls, not from the model's learned decision.
- **Table 10 (p. 10):** 10 examples sorted by filter score, with a human "useful" tick. Scores ≥ 1.59 all useful; negative scores all useless; one useless call scored 0.92. Only 10 hand-picked examples; no systematic precision number for the filter.
- **Table 11 (p. 17):** DateSet templates and counts (9,400 total).

## Key findings to cite (with page numbers)

- Toolformer (6.7B) beats GPT-3 (175B) on LAMA, e.g. T-REx 53.5 vs 39.8 (Table 3, p. 6).
- Calculator access raises ASDiv from 14.8 to 40.4 for the same model (Table 4, p. 6); calculator used on 97.9% of math examples (p. 6).
- On open QA it still trails GPT-3 (WebQS 26.3 vs 29.0) because the search tool is weak and single-shot (Table 5, p. 7).
- Tool use emerges only around 775M parameters (p. 8).
- Adding calls to training does not raise perplexity: 10.3 / 10.5 for both with and without calls in training (Table 8, p. 8).
- With normal greedy decoding (k=1) the model calls tools selectively and is "calibrated to some extent"; this calibration disappears at k=10 (p. 9).
- Cannot chain tools or use them interactively (p. 11).
- Ignores the computational cost of a call (p. 11).

## Quotable sentences

> "what humans find useful may be different from what a model finds useful." (p. 2)

> "an API call is helpful to M if providing it with both the input and the output of this call makes it easier for the model to predict future tokens" (p. 3)

> "the ability to leverage the provided tools only emerges at around 775M parameters" (p. 8)

> "One such limitation is the inability of Toolformer to use tools in a chain (i.e., using the output of one tool as an input for another tool)." (p. 11)

> "Toolformer currently does not take into account the tool-dependent, computational cost incurred from making an API call." (p. 11)

## Methodology weaknesses and things glossed over

- **Lenient scoring.** Answers count if they appear in the first 5, 10 or 20 words, or as the first number (p. 6-7). This can inflate all scores, and favors models that print the tool result verbatim. The effect on the comparison to GPT-3 is not measured.
- **Decoding trick drives the gain.** k = 10 forces near 100% tool calls (Table 9, p. 9). So the main tables show "always call the tool", not a learned decision of when to call. The paper's own claim "decide for itself when" is weakest exactly where results are best.
- **One call per input.** This hides whether the model could handle multi-step tool use, and it is the reason TempLAMA fails (p. 8).
- **Tool strength is a confound.** The QA tool is Atlas, a strong retrieval model fine-tuned on NQ, and a bigger Atlas-xxl is used at test time than at data creation (p. 15). Much of the LAMA gain is the tool's own skill.
- **Tools picked per benchmark.** Search is disabled for LAMA, QA tool disabled for QA tasks (p. 6-7). Reasonable for fairness, but it means the setting is not fully "the model picks any tool".
- **No variance.** Single runs, no seeds, no confidence intervals, no significance tests anywhere. Small differences (MLQA, TempLAMA) may be noise.
- **Filter quality only shown by 10 examples** (Table 10, p. 10). No precision/recall of the filter against human judgment.
- **Baselines are not instruction-tuned and not given tools.** GPT-3 davinci without tools is a weak comparison for "tool use" itself. No comparison with few-shot prompted tool use (e.g. ReAct-style) on the same tasks.
- **No cost or latency numbers** for the tool calls at inference.
- **Contamination not discussed.** CCNet is web text; overlap with LAMA/Wikipedia facts is not checked.
- **Calendar labels are guessed** from URL dates (p. 15). Noisy ground truth for "today".

## Open questions the paper leaves

- Can a model learn when and in what order to chain tools? Our agent chains many trace tools under a blueprint; we can show what chaining needs (a written procedure) but we do not train a model, so we answer it only for prompted agents.
- Does the "is this call useful" signal transfer to tools whose output is long, structured data (not short text)? Our trace tools return tables and verdict lines; we could measure which tool calls change the final verdict.
- How should a model weigh tool cost? We measure agent cost per run; we could report calls and tokens per diagnosis.
- Does calibration (calling only when needed) survive in larger instruction-tuned models? Our no-blueprint and wrong-blueprint conditions partly test whether the agent calls the right tools on its own.

## How we can use it

- **Related-work sentence (draft):** "Early work taught language models to call external tools through self-supervised fine-tuning, keeping only calls whose results help prediction (Schick et al., 2023). Such models make one call per input and cannot chain tools; our agent instead follows an expert-written blueprint that fixes which trace tools to call and in what order."
- **Method to borrow:** the "useful call" test. A tool call is useful only if its result changes what comes next. We can apply this as an analysis: for each blueprint tool call in agent transcripts, does its verdict line change the final root cause? This gives a per-tool usefulness rate. Also borrow their "tools disabled" ablation idea, which matches our tools-only and no-blueprint conditions.
- **Compare with our results:** Toolformer shows a small model with good tools can beat a large model without them (Table 3-4, p. 6). We can make the parallel point: a mid-size model with blueprint tools versus a frontier model with raw trace access. Their Table 9 also suggests reporting how often the agent calls each tool, and accuracy on runs with and without a given call.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why hand-write procedures when models can learn tool use themselves?" Toolformer's own limits (no chaining, no interaction, wording sensitive, sample-inefficient: p. 11) are the answer: RCA on kernel traces needs multi-step, ordered tool use, which self-taught tool use does not deliver. Also a threat they flag that applies to us: sensitivity to prompt wording (p. 11). We should test blueprint wording changes. (PLAN.md ids not checked; to map.)

**What it means for LLM agents calling our trace tools (simple background):**
- Tools must have a clear, text-in / text-out interface. Toolformer requires this (p. 4). Our tools already print short verdict lines; keep outputs short and text-like, because the model reads them as text.
- Models call tools more when pushed (Table 9). Our agent prompt and blueprint act as this push. But pushing removes judgment, so the blueprint should say when *not* to call a tool.
- Weak or noisy tool outputs limit the whole system (QA results, p. 7). A trace tool with poor signal will cap agent accuracy no matter how good the LLM is. This supports our tools-only sweep as a separate stage.
- Single-shot use fails on tasks needing two steps (TempLAMA, p. 8). Kernel-trace RCA is many steps, so the agent loop and the ordered procedure are needed.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

No direct link to kernel tracing or RCA. The paper uses only general text tools and NLP benchmarks. The link is indirect: it is a founding paper for "LLMs that call tools", which is the base of any agent that calls trace-analysis tools. Its limits (no chaining, no interaction, no cost awareness) are exactly what an RCA agent over LTTng traces must handle, and our blueprints are one answer to them.

## To verify

- Published venue. The PDF is arXiv v1 and prints no venue. It is commonly cited as NeurIPS 2023; check the proceedings entry, pages and any DOI before using a published-version citation.
- Whether numbers changed between arXiv v1 and the published version.
- Figure 4 values above are read by eye from the plot (p. 9); exact numbers are not printed.

## Terms

- API call: a request from the model to an outside program (like a calculator) with an input, which returns a result.
- Self-supervised learning: training where the labels come from the data itself, not from human annotators.
- In-context learning: a model learns a task from a few examples placed in its prompt, without changing its weights.
- Fine-tuning: further training of an already trained model on new data.
- Perplexity: a measure of how surprised a language model is by text; lower means better prediction.
- Cross-entropy loss: the training error of a language model; lower when it gives high probability to the right next token.
- Zero-shot: the model gets only an instruction, with no worked examples of the task.
- Greedy decoding: at each step the model outputs its single most likely next token.
- Top-k decoding trick (here): a tool call is started if the call token is among the k most likely next tokens.
- GPT-J: a 6.7-billion-parameter open language model used as Toolformer's base.
- CCNet: a large cleaned collection of web text used as training data.
- BM25: a classic keyword-based search ranking method.
- Retrieval-augmented model: a language model that searches a document collection and uses what it finds to answer.
- Tool chaining: using the output of one tool as the input of the next tool.
- Calibration (here): the model calls a tool mostly on the cases it would get wrong without it.
- Bootstrapping / self-training: a model labels its own data and is then trained on the best of those labels.
