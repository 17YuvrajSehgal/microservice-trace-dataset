# Recommending Root-Cause and Mitigation Steps for Cloud Incidents using LLMs (Ahmed et al., 2023)

## Citation

- **APA:** Ahmed, T., Ghosh, S., Bansal, C., Zimmermann, T., Zhang, X., & Rajmohan, S. (2023). Recommending root-cause and mitigation steps for cloud incidents using large language models. *arXiv preprint arXiv:2301.03797v2*.
- **In-text:** (Ahmed et al., 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_Recommending-Root-Cause-and-Mitigation-Steps-for-Cloud-Incidents-using.pdf`
- **Version:** Preprint. The PDF is arXiv:2301.03797v2 [cs.SE], 9 Feb 2023 (p. 1 footer). No venue is printed on the PDF. Page numbers may differ from any published version.
- **Cite key:** ahmed2023recommending

```bibtex
@misc{ahmed2023recommending,
  author  = {Ahmed, Toufique and Ghosh, Supriyo and Bansal, Chetan and Zimmermann, Thomas and Zhang, Xuchao and Rajmohan, Saravan},
  title   = {Recommending Root-Cause and Mitigation Steps for Cloud Incidents using Large Language Models},
  year    = {2023},
  eprint  = {2301.03797},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {arXiv preprint, v2}
}
```

## Why it matters for our paper (2–4 lines)

This is the most cited early "LLM for RCA" paper from Microsoft. It is the clear contrast case for our intro and related work: it fine-tunes GPT-3.x on the **text of incident tickets** (title + summary) and generates a root-cause sentence. It uses no telemetry at all: no metrics, no logs, no traces, no kernel data. There are no SOPs or runbooks either. Expert knowledge only comes in as past ticket text learned by fine-tuning. Our blueprints are the opposite design: explicit, written expert procedures plus trace tools, checked against labelled ground truth.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study / method (fine-tuning LLMs), plus a small human study |
| Data source | Microsoft internal incident database (tickets): title + summary at creation time as input; root cause and mitigation text as target (p. 3-4) |
| Scope (country, system, domain) | Microsoft cloud services, 1,759 services (p. 1) |
| Period | Incidents created Jan 1, 2018 to Jul 15, 2022 (p. 4) |
| Sample size (N, unit) | "44,340 incidents" (p. 1). After cleaning: root cause 35,820 train / 3,000 test / 2,000 val; mitigation 5,455 / 2,000 / 500. Test sets hand-filtered to 2,621 root causes and 1,780 mitigations (p. 4). Human study: 50 incidents, 25 owners responded (p. 8-9) |
| Main method | LoRA fine-tuning of GPT-3 (Curie 6.7B, Codex-cushman 12B, Davinci 175B) and GPT-3.5 (Code-davinci-002 175B); baselines RoBERTa and CodeBERT (125M) as encoder-decoders (p. 4-6) |
| Evaluation (metric, baseline) | BLEU-4, ROUGE-L, METEOR (lexical); BERTScore, BLEURT, NUBIA (semantic); Top-1 and Top-5 (best of 5 samples); human 1-5 correctness and readability scores (p. 6, 9) |
| Main finding (one line, with number) | Fine-tuned Code-davinci-002 best on most automatic metrics (root cause BLEU-4 Top-1 4.24, p. 7), but absolute scores are low; incident owners gave mean correctness 2.56-2.88 (root cause) and 3.04-3.16 (mitigation) to the 175B models out of 5 (p. 10) |

## Section-by-section notes

### Abstract
- Claims the "first large-scale study" of LLMs to help engineers root cause and mitigate production incidents (p. 1).
- More than 40,000 incidents at Microsoft. Compares zero-shot, fine-tuned and multi-task settings with semantic and lexical metrics. Adds a human study with incident owners (p. 1).

### I. Introduction
- Motivation: downtime is costly; "one hour of downtime is estimated to cost Amazon US$100 million on major shopping days" (p. 1, citing a news article).
- Two tasks: suggest root cause (RQ1) and mitigation steps (RQ2). Further RQs: is fine-tuning needed (RQ3), single vs multi-task (RQ4), does a given root cause help mitigation (RQ5), machine- vs human-detected incidents (RQ6) (p. 1).
- 44,340 incidents from 1,759 services (p. 1). Contributions also say "over 40,000 incidents from 1000+ cloud services" (p. 1).
- They admit that BLEU-4 style metrics only give relative ranking, and that "manual inspection and validation with experts is needed to assess the actual performance" (p. 1-2).

### II. Overview
- **A. Incident management.** Four stages: detection, triaging, diagnosis, mitigation (p. 2). AIOps uses logs, metrics and service traces for parts of this (p. 2), but this paper does not use any of those.
- **B. LLMs.** Background on GPT-3 (175B parameters) (p. 2).
- **C. Root-causing and mitigating.** Causes include code bugs, dependency failures, infrastructure, config bugs; mitigations include rollback, hotfix, config update (p. 2). Fig. 1 is a real ticket (a VM attach timeout; root cause "not supported to attach a private vm to a public workspace") (p. 2). Input is only the title and summary written at incident creation, "to ensure that we only use the information which was available to the OCE when they started investigating" (p. 2-3).
- **D. Research questions.** RQ1-RQ6 detail (p. 3). Few-shot is skipped because inputs are long and get truncated (p. 3).
- **E. Human validation.** Root causes are open-ended, so one reference text is a weak target. They ask the actual incident owners to judge outputs (p. 3).

### III. Methodology
- **A. Dataset.** Summaries are free text with tables, links, images. Tables and images were dropped, "there is a chance that we lost some critical information" (p. 3). Initial pull: 123,953 root causes and 23,544 mitigations, severity 0-3 (p. 4). Exact duplicates removed (one big outage can create hundreds of identical tickets) leaving 57,520 root causes and 8,300 mitigations (p. 4). Mean length 87 tokens (root cause) and 12 tokens (mitigation). Root causes capped at 100 tokens (keeps 73%); fewer than 3 tokens dropped (p. 4). Split is **chronological** (sorted by creation date, "only historical data for training") (p. 4). Test sets then hand-filtered to 2,621 / 1,780 to remove uninformative entries like "transient" (p. 4). Data cannot be shared (footnote, p. 4).
- **B. Models.** Baselines RoBERTa and CodeBERT (both 125M, chosen because identical architecture and common SE baselines) (p. 4-5). OpenAI models: Curie 6.7B, Codex-cushman 12B, Davinci 175B, Code-davinci-002 175B (GPT-3.5) (p. 5).
- **C. Configuration.** Encoder-decoder baselines limited to 512 tokens; even GPT-3 models (2,048 to 4,000 tokens) truncate some samples (p. 5). Argument: root causes are not "in" the input, so the task is like code generation where decoder-only models win (p. 5). LoRA fine-tuning, 2,000 steps (4 epochs) as OpenAI recommends; 1 V100 for Curie/Codex, 4 V100 for Davinci, 4 A100 for Code-davinci-002 (p. 5-6). Checkpoint chosen every 100 steps by "minimum training loss on the validation set" (p. 6). Temperature from a grid search: 0.7 for GPT-3, 0.5 for Code-davinci-002 (p. 6).
- **D. Metrics.** Lexical: smoothed sentence BLEU-4, ROUGE-L, METEOR. Semantic: BERTScore, BLEURT, NUBIA (p. 6). Semantic metrics took "two days on a single GPU", so only used for RQ1-RQ2 (p. 6).

### IV. Result
- **RQ1 root cause (Table I, p. 7).** 2,621 test samples. Ten samples generated per input, but only five shown. Top-5 = max over the first five candidates, then averaged (p. 6). Baselines produce only one sample. The encoder-decoder baselines score "really good" on automatic metrics because they copy generic sentences like "There is a bug in the code" (p. 6). Table III: unique outputs are 6.10% (RoBERTa) and 16.67% (CodeBERT) of total vs above 97% for OpenAI models (p. 6, 8). Authors say Code-davinci-002 "significantly outperforms all GPT-3 models as well as other baselines in terms of all the 6 automated metrics" (p. 7). Table I does not fully support this (see weaknesses).
- **RQ2 mitigation (Table II, p. 8).** BLEU-4 4.44-6.76 vs 3.38-4.24 for root cause (p. 7). Baselines output generic lines like "the issue is self-mitigated" (p. 7). Table III: baselines produce only 4 and 2 unique mitigations out of 1,780 (p. 8).
- **RQ3 zero-shot (Table IV, p. 8).** Zero-shot is much worse. Mitigation BLEU-4 Top-1 0.80-2.18 vs 6.76 fine-tuned; the "210%" gain is fine-tuned Code-davinci-002 vs the best zero-shot model, Davinci (2.18) (p. 7-8). Root cause zero-shot 1.18-2.83 (p. 7). Davinci is best in zero-shot even though it was weakest after fine-tuning (p. 7).
- **RQ4 multi-task (Table V, p. 8).** Training on both tasks together does not help. Curie/Codex drop on average 2.8% BLEU-4, 2.0% ROUGE-L, 7.2% METEOR on root cause; only Davinci gains 6.2% BLEU-4; mitigation down 4.1% on average (p. 7). Explanation: root cause and mitigation answers are too different in length and concreteness (p. 7).
- **RQ5 root cause given (Table VI, p. 8).** Training set falls from 5,455 to 2,973 and test to **166** samples (p. 7-8). Giving the root cause as input raises the mean of three metrics by 9.8% (Curie), 8.3% (Codex), 5.4% (Davinci), 26% (Code-davinci-002) (p. 8).
- **RQ6 machine vs human detected (Table VII, p. 9).** 592 machine-detected and 1,188 human-detected test incidents (p. 8). For Code-davinci-002 Top-1, machine-detected is higher by 9.5% BLEU-4, 20% ROUGE-L, 23% METEOR (p. 8). Explanation: monitor alerts follow patterns (p. 8).

### V. Looking through the incident owners' eyes
- **A. Method.** 50 recent incidents (last two months) with both root cause and mitigation. 25 owners responded; 20-30 minutes each (p. 8-9). Six pools: four OpenAI pools with 5 candidates + "none", owner picks the best one and scores it 1-5 for correctness and readability; RoBERTa and CodeBERT have one candidate each (p. 9). Correctness = "helpful and relevant suggestion compared to the actual root cause/mitigation" (p. 9). Final overall usefulness score 1-5 (p. 9).
- **B. Results (Table VIII, p. 10).** Root cause correctness means: RoBERTa 1.56, CodeBERT 1.72, Curie 2.40, Codex 2.40, Davinci 2.88, Code-davinci-002 2.56. Mitigation: 1.6, 1.52, 2.28, 2.28, 3.04, 3.16 (p. 10). Readability is higher than correctness for all models (p. 9). Taking the max across the four OpenAI pools gives correctness 3.52 (root cause) and 4.04 (mitigation) (p. 10). Table IX: more than 70% of owners gave usefulness 3 or above (p. 9-10). Owner concerns: not all data is in the ticket, some is classified; a wrong suggestion may make investigation longer (p. 9).
- **C. Examples (Table X, p. 11).** Two cases: large payload crashing a ledger; power loss causing a datacenter outage. The generated text is a reasonable paraphrase of the true root cause.

### VI. Discussion & Threats
- **A. Metrics vs humans.** Pearson correlation between the three lexical metrics and human scores ranged from -0.42 to +0.62, "preventing us from getting specific patterns" (p. 10). Owners could not always remember incidents from two months earlier (p. 10).
- **B. NL vs code models.** No winner between the two families. The two 175B models are best for humans (p. 10).
- **C. Improvements.** Owners want the engineers' discussion threads as input. Many incidents whose summaries were updated at resolution time were dropped to avoid leakage (p. 10).
- **D. Threats.** Semantic metrics use general NL models; single organisation; rare incidents are common at Microsoft and may be poorly handled; small human sample makes statistical significance hard (p. 10).

### VII. Related work
- Incident studies and ML for triage, diagnosis, mitigation (incl. troubleshooting-guide recommendation, ref [5]) (p. 10-11). Claims to be "the first work leveraging LLMs for AIOps" (p. 11). LLMs in SE: code generation, repair, test generation (p. 11).

### VIII. Conclusion / IX. Acknowledgements
- LLMs are "effective to help with incident management" (p. 11). Next steps: deploy in production, try incident summarization (p. 11). No deployment results in this paper.

## Tables and figures explained

All tables (I to X) and Fig. 1 were viewed as page images (pp. 2, 7-11); values match the text extraction.

- **Fig. 1 (p. 2).** A text box with one real ticket. Not a result. Shows the input is plain prose, no telemetry.
- **Table I (p. 7), root cause.** BLEU-4 Top-1 is 3.34 to 4.24 for all models. On a 0-100 scale this is tiny: the generated sentence shares very few 4-word sequences with the reference. Differences between models are below one point. The "%gain for Davinci-002" row compares Code-davinci-002 to the **best other GPT-3 model**, not to the baselines (e.g. ROUGE-L 26.44% = 11.43 vs Curie 9.04). RoBERTa has ROUGE-L 12.83, which is higher than Code-davinci-002's 11.43. CodeBERT NUBIA 39.05 is higher than Code-davinci-002's 32.3 (the gain row even shows -8.45 vs Davinci). BERTScore sits at 83-86 for every model, so it cannot tell models apart. Top-5 numbers favour the GPT models by design, because baselines only get one try.
- **Table II (p. 8), mitigation.** Same picture. Code-davinci-002 BLEU-4 6.76 vs CodeBERT 6.02 (single sample). CodeBERT beats it on BERTScore (86.83 vs 86.17) and NUBIA (27.89 vs 17.58). So "beats baselines on all six metrics" is not true here either.
- **Table III (p. 8), uniqueness.** This is the strongest argument in the paper. Baselines produce 160 and 437 unique root causes out of 2,621, and only 4 and 2 unique mitigations out of 1,780. They output almost the same sentence for every ticket, and still score well on metrics. The metrics reward generic text.
- **Table IV (p. 8), zero-shot.** Zero-shot BLEU-4 is 0.80-2.83. Fine-tuning gives 1.5 to 3 times higher scores. The big "% gain" (210% etc.) is relative to near-zero values, so it looks larger than it is in absolute points (+4.58 BLEU-4).
- **Table V (p. 8), multi-task.** Changes are a few tenths of a point; no repeats, so these are within noise. Note Davinci mitigation METEOR "No" is 6.18 here but 6.08 in Table II (small copy error).
- **Table VI (p. 8), root cause given.** Only 166 test samples. "No" rows differ from Table II because the set is different. Code-davinci-002 BLEU-4 goes 6.8 to 8.6. Direction is sensible but no confidence intervals on 166 items.
- **Table VII (p. 9), machine vs human detected.** Code-davinci-002 BLEU-4 7.18 vs 6.56 Top-1. Top-5 gaps shrink to 2-5%. Other models show almost no difference. Weak evidence.
- **Table VIII (p. 10), human scores.** Out of 5. Best single model mean correctness is 2.88 (root cause, Davinci) and 3.16 (mitigation, Code-davinci-002). Medians are 2-3. This means the typical chosen suggestion is "partly relevant", not "correct". The 3.52 / 4.04 "Max OpenAI" values take the best of four model pools (up to 20 candidates), so they are an oracle upper bound, not something an engineer gets without already knowing the answer. Baselines score around 1.5 (useless), but readability 3.6 (fluent but generic).
- **Table IX (p. 10), usefulness.** Counts sum to 27 (2+9+8+6+2), and percentages use 27 (2/27 = 7.41%), but the text says 25 owners responded (p. 9). "More than 70% gave 3 or above" is 19/27 = 70.4%. 8 of 27 (29.6%) gave 1 or 2.
- **Table X (p. 11), examples.** Header says "Generated by DaVinci model", text says fine-tuned Code-davinci-002 (p. 9). Cherry-picked positive examples.

## Key findings to cite (with page numbers)

- 44,340 incidents from 1,759 Microsoft services, Jan 2018 to Jul 2022 (p. 1, 4).
- Input is only ticket title + summary at creation time, to avoid leakage (p. 2-3).
- Fine-tuned Code-davinci-002: root cause BLEU-4 Top-1 4.24, Top-5 7.15 (p. 7); mitigation 6.76 / 11.66 (p. 8).
- Encoder-decoder baselines produce only 6.10% and 16.67% unique root causes, but score well on automatic metrics (p. 6, 8).
- Zero-shot GPT-3.x is much worse: mitigation BLEU-4 0.80-2.18 vs 6.76 after fine-tuning (p. 7-8).
- Multi-task training gives no gain (p. 7).
- Giving the root cause raises mitigation scores by 5.4-26% on average (p. 8).
- Human mean correctness of the best single model: 2.88/5 root cause, 3.16/5 mitigation (p. 10).
- Lexical metrics vs human score correlation from -0.42 to +0.62 (p. 10).

## Quotable sentences

> "manual inspection and validation with experts is needed to assess the actual performance." (p. 2)

> "For our evaluation, we use the title and the summary of a given incident at the time of incident creation as input and generate the root cause and mitigation steps." (p. 2-3)

> "Based on just incident data it is difficult for the model to predict root-cause and mitigation because not all data are recorded in the database and some of them are classified." (p. 9, owner quote)

> "Major concern is if the suggestion is incorrect, on-call engineers may take longer time to investigate the problem." (p. 9, owner quote)

> "these automatic metrics may not be coherent with human perception for resolving cloud incidents." (p. 10)

## Methodology weaknesses and things glossed over

- **No telemetry at all.** The model only sees ticket text. It cannot check any hypothesis against data. A correct answer may come from memorising recurring incident patterns, not from diagnosis. Owners say the same (p. 9).
- **Claim of beating all baselines on all six metrics is overstated.** RoBERTa beats Code-davinci-002 on ROUGE-L (12.83 vs 11.43) and CodeBERT beats it on NUBIA (39.05 vs 32.3) for root cause (p. 7); CodeBERT wins BERTScore and NUBIA for mitigation (p. 8). The "%gain" rows compare only to other GPT models.
- **Unfair Top-5.** GPT models get five tries with max taken; baselines get one (p. 6). Max-of-pools in the human study (3.52, 4.04) is an oracle (p. 10).
- **No repeats, no variance, no significance tests** on any automatic result. Sampling at temperature 0.5-0.7 makes Top-1 random, yet only one run is reported. Many differences are tenths of a point.
- **Weak reference metrics.** They show themselves that BLEU etc. reward generic text (p. 6), then still use only lexical metrics for RQ3-RQ6 (p. 6).
- **Human study is small and possibly biased.** 50 incidents, 25 (or 27) owners, no blinding stated, no inter-rater agreement (one rater per incident). Owners pick the best of 5 candidates, which inflates scores. Counts in Table IX (27) do not match text (25) (p. 9-10).
- **Number mismatches.** "44,340 incidents" (p. 1) does not match the split sizes on p. 4 in any obvious way; model labelled "DaVinci" in Table X vs Code-davinci-002 in text (p. 9, 11); Table V vs Table II value (6.18 vs 6.08) (p. 8).
- **Checkpoint selection unclear.** "minimum training loss on the validation set" (p. 6): it is not clear if this is validation loss. Temperature grid search: on which split is not stated (p. 6).
- **Hand-filtered test set** (3,000 to 2,621; 2,000 to 1,780) by the authors, criteria only by example (p. 4). This could remove hard cases.
- **Near-duplicate leakage** not checked. Only exact duplicates removed (p. 4). Recurring incidents with slightly different wording can sit in both train and test, even with a time split.
- **Cost not reported.** Fine-tuning 175B models on 4 A100s, inference cost, latency: none given.
- **"First" claims** ("first work leveraging LLMs for AIOps", p. 11) are strong; to verify against other 2022 work.

## Open questions the paper leaves

- Does adding real telemetry (metrics, logs, traces) to the input change correctness? Our work: yes, partly. We give the agent trace tools and measure accuracy with ground-truth labels.
- Is a "correct" suggestion real diagnosis or recall of similar past tickets? Our work can separate this: labelled faults, held-out test set, and correct/wrong/no-blueprint conditions.
- How does an explicit written procedure compare with knowledge learned implicitly by fine-tuning? Our blueprint vs no-blueprint ablation answers part of this (we do not fine-tune).
- How much does a wrong suggestion mislead engineers (owner concern, p. 9)? Our wrong-blueprint condition is a direct test of this for an agent.
- How stable are results across repeated sampling? Not answered here; our repeats can show it.

## How we can use it

- **Related-work sentence (draft):** "Ahmed et al. (2023) fine-tuned GPT-3.x models on more than 40,000 Microsoft incident tickets to generate root causes and mitigations from the ticket text alone; incident owners rated the best single model's root causes at about 2.9 out of 5 for correctness. Their model sees no telemetry and encodes expert knowledge only implicitly through past tickets. In contrast, our agent follows explicit diagnosis blueprints and checks each hypothesis against kernel traces."
- **Method to borrow:**
  - Chronological train/test split to limit leakage (p. 4). Our frozen dev/test protocol is the same idea; cite it as precedent.
  - The uniqueness check (Table III, p. 8): count how many distinct root-cause outputs the agent produces. A cheap guard against an agent that always says the same thing.
  - Owner-based human scoring with separate correctness and readability (p. 9) if we do an expert review of the industry case.
- **Compare with our results:** Their scores are text similarity to a free-text reference. Ours are exact match to a labelled root cause. Do not compare numbers directly; contrast the evaluation design. Their best mean correctness of ~2.9/5 shows how weak text-only LLM RCA was in 2023.
- **Weakness or reviewer comment of ours it helps fix:** Reviewer may ask "why not just fine-tune an LLM on past incidents?" Answer: this paper shows text-only fine-tuning gives low, hard-to-verify accuracy and needs private data; our method needs no fine-tuning and grounds every verdict in trace evidence. Reviewers may also raise from this paper: (a) single-rater/small expert study (our industry case is one partner, small N, so state it), (b) best-of-N inflation (report our Top-1 only, or be explicit), (c) no repeats (we should report repeats/variance). No PLAN.md ids checked; to map.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Agentic RCA: weak. It is not an agent. One model call per ticket, no tools, no data access.
- Observability data: none used. The paper names logs, metrics and traces as AIOps sources (p. 2) but feeds only ticket text. This is a clear gap our trace-grounded approach fills.
- Expert knowledge encoding: implicit, via fine-tuning on past tickets. No SOPs, runbooks or troubleshooting guides in the input (they cite TSG recommendation work, ref [5], p. 11, but do not use TSGs). Our blueprints are explicit written procedures with decision rules and tools.
- Kernel tracing: no direct link.

## To verify

- Published venue. The PDF only shows arXiv v2; it may have appeared at a conference later. Check before citing, and update page numbers if using the published version.
- How 44,340 incidents (p. 1) is computed from the split sizes on p. 4.
- Number of owners in the human study: 25 in text (p. 9) vs 27 in Table IX counts (p. 10).
- Whether the Table X examples come from Davinci or Code-davinci-002 (p. 9 vs p. 11).
- "First work leveraging LLMs for AIOps" claim (p. 11) against other 2022 papers.

## Terms

- Incident: an unplanned outage or slowdown in a cloud service that gets a ticket and an owner.
- OCE (on-call engineer): the engineer on duty who diagnoses and fixes incidents.
- Mitigation: the action that restores service health (rollback, restart, config change), which may come before a full fix.
- Fine-tuning: further training a pre-trained model on task-specific examples so it learns that task.
- LoRA (Low-Rank Adaptation): a cheap fine-tuning method that freezes the model and trains small extra matrices in each layer.
- Zero-shot: asking a model to do a task with no examples and no task training.
- Few-shot: giving the model a few solved examples in the prompt instead of training it.
- Multi-task learning: training one model on several tasks at once in the hope that they help each other.
- Encoder-decoder model: a model that first encodes the input, then generates the output from that encoding (e.g. RoBERTa/CodeBERT setups here).
- Decoder-only model: a model that generates text token by token from left to right (e.g. GPT-3).
- Temperature: a sampling setting; higher values give more varied, riskier outputs.
- BLEU-4: a score (0-100) of how many 1- to 4-word sequences a generated text shares with a reference text.
- ROUGE-L: a score based on the longest common word subsequence between generated and reference text.
- METEOR: a word-overlap score that also matches word stems and synonyms.
- BERTScore: a score that compares texts using similarity of BERT word embeddings rather than exact words.
- BLEURT: a learned score that rates how well a text conveys the meaning of a reference.
- NUBIA: a neural score combining semantic similarity, logical inference and fluency.
- Top-1 / Top-5: score of the first generated candidate / best score among the first five candidates.
- Pearson correlation: a number from -1 to +1 showing how strongly two measures move together in a straight line.
- Postmortem: a written review after an incident that records root cause and lessons.
