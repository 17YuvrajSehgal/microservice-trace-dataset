# LogPPT: log parsing with prompt-based few-shot learning

## Citation

- **APA:** Le, V.-H., & Zhang, H. (2023). Log parsing with prompt-based few-shot learning. *arXiv preprint* arXiv:2302.07435v1 [cs.SE]. (Published venue: to verify.)
- **In-text:** (Le & Zhang, 2023)
- **PDF:** `research-docs/papers/claude-recommendations/2023_Log-Parsing-with-Prompt-based-Few-shot-Learning-LogPPT.pdf`
- **Version:** Preprint. arXiv:2302.07435v1, dated 15 Feb 2023 (p. 1, side stamp). The PDF has no venue line. Page numbers here are the preprint's 1-12 and will differ from any published version.
- **Cite key:** le2023logppt

```bibtex
@misc{le2023logppt,
  author  = {Le, Van-Hoang and Zhang, Hongyu},
  title   = {Log Parsing with Prompt-based Few-shot Learning},
  year    = {2023},
  eprint  = {2302.07435},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note    = {Published venue, volume and pages: to verify}
}
```

First author and year confirmed from p. 1: Van-Hoang Le (University of Newcastle, Australia) and Hongyu Zhang (Chongqing University, China), 2023.

## Why it matters for our paper (2–4 lines)

Background only. It is a log-parsing paper: it turns free-text log lines into templates so later tools can use them. We work on kernel traces, which are already structured events, so we do not need a log parser. It is useful in the related-work part on "log analytics needs a preprocessing step, and learned methods need labelled data per system". It also shows a clean evaluation design (16 systems, 3 metrics, ablation, shots sweep) we can compare against.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method (new tool) plus empirical evaluation |
| Data source | LogPai / Loghub benchmark, 16 systems, the corrected version from Khan et al. [18] (p. 6) |
| Scope (country, system, domain) | Distributed systems, supercomputers, OSes, mobile, server apps, standalone software (p. 6) |
| Period | Not stated (public datasets) |
| Sample size (N, unit) | 16 datasets x 2,000 labelled log messages each (p. 6); runtime test up to 1 million lines (p. 8) |
| Main method | Tune RoBERTa so it outputs a special token "PARAM" at parameter positions and copies keyword tokens; train on K=32 labelled logs picked by Adaptive Random Sampling (pp. 4-6) |
| Evaluation (metric, baseline) | Group Accuracy, Parsing Accuracy, Edit Distance; baselines AEL, LenMa, Spell, Drain, Logram (p. 6) |
| Main finding (one line, with number) | Average PA 0.916 vs 0.498 for Drain (best baseline), average GA 0.923 vs 0.797 (p. 7, Table I p. 8) |

## Section-by-section notes

### Abstract
- Log parsing turns raw log lines into structured data. It is the first step of most log analytics (p. 1).
- Existing parsers use statistical features. They miss the meaning of words and need per-dataset settings (p. 1).
- LogPPT uses prompt tuning on a few labelled logs plus an adaptive random sampling method to pick those logs. Tested on 16 public datasets (p. 1).

### I. Introduction
- A log line has a header (time, level, component) and a body. The body has a template (fixed words) and parameters (values that change) (p. 1, Fig. 1). Example: "Putting block <*> with replication took <*>" with parameters "rdd_1_1" and "0".
- Motivation number: Drain and AEL reach only 0.34 and 0.28 average Parsing Accuracy on 16 datasets, citing [18] (p. 1). This is from a different study, not this paper's Table I (where Drain gets 0.498 PA with labelled data added).
- Two problems named: accuracy (statistics ignore meaning, so parameters get called keywords) and robustness (needs regexes and thresholds per dataset). Without pre-processing, accuracy can drop 6.1% to 73.5%, citing [21] (pp. 1-2).
- Claims: over 0.9 average GA and PA with only 32 labelled samples; beats prior parsers by 16% GA and about 84% PA (p. 2). These are relative gains, not percentage points.

### II. Background and motivation
- A. Log parsing. Three classic families: frequent pattern mining (SLCT, LFA, Logram), similarity clustering (LKE, LogSig, LenMa), heuristics (AEL, Spell, Drain) (p. 2).
- Key point: classic parsers call a token a keyword when it does not vary in the data, even when it is clearly a value like "rdd_0_1" (p. 2).
- Hand settings per dataset: HDFS needs regex "blk_-?\d+", BGL needs "core.\d+" (p. 3). Drain uses similarity threshold 0.2 for HealthApp and 0.6 for Proxifier (p. 3).
- B. Language models. Fine-tuning adds a classifier on top of a pre-trained model. The authors argue this mismatches the pre-training goal (masked word prediction) and needs more data (p. 3).
- Prompt tuning reuses the masked-word goal. Hard prompt = fixed words like "[X] [S] is a [MASK]". Soft prompt = learned vector tokens. Both need you to loop over every token in a line, which is slow, and are noise-sensitive (p. 3).
- They pick "template-free prompt" from NER work [39]: the model predicts a label token at parameter positions and the original word elsewhere, in one pass (pp. 3-4).

### III. Approach
- Overview in Fig. 3 (p. 4): 1) sample K logs and label them, 2) build the "PARAM" token vector, 3) tune and parse.
- A. Problem definition. Output y_i = "PARAM" if token x_i is a parameter, else x_i itself (Eq. 1, p. 4). After inference, all PARAM tokens become parameters; the rest form the template.
- B. Few-shot data sampling, Algorithm 1 (pp. 4-5). Clean logs (drop non-letter tokens, stop words, split camel case). Start with the shortest log. Each round: draw eta = 32 random candidates, compute each one's similarity to its nearest already-picked log, pick the least similar. Repeat until K logs. A human then labels the templates of those K logs ("user feedback", p. 5). The similarity function is not defined in the paper.
- C. Prompt tuning (pp. 5-6).
  - Model: RoBERTa (encoder-only). Chosen because byte-level BPE never produces "unknown" tokens, which matters for odd parameter strings (p. 5).
  - Virtual label token: for each labelled parameter position, take the model's top-k predicted words; from these, keep the ones most frequent in the unlabelled data; PARAM's vector = mean of those word vectors (Eq. 2, p. 5). In experiments they use the 8 most frequent label tokens (p. 7).
  - Training loss: average negative log-likelihood of the target sequence over K samples (Eq. 3, p. 6). The whole model is tuned.
- D. Online parsing. One forward pass per line. Consecutive parameters are merged into one (following [18]) (p. 6).

### IV. Experimental design
- RQ1 effectiveness, RQ2 efficiency, RQ3 ablation, RQ4 other tuning methods (p. 6).
- Datasets: 16 Loghub datasets, 2,000 randomly sampled, hand-labelled messages each (Zhu et al. [11]), using the corrected version by Khan et al. [18] (p. 6).
- Baselines: AEL, LenMa, Spell, Drain, Logram, from replication packages (p. 6). "For a fair comparison" the baselines also get the labelled data; message labels are turned into token labels using each method's separators (p. 6). The paper does not say how the baselines actually use these labels.
- Metrics (p. 6):
  - GA: a message counts as right if it lands in the same group as the ground truth. It does not check whether the template text is right.
  - PA: a message counts as right only if every token is correctly called keyword or parameter. Much stricter.
  - ED: median Levenshtein distance between parsed and true template. Lower is better.
- Setup (p. 7): one NVIDIA Tesla V100, CUDA 10.2, Python 3.8, PyTorch 1.7; AdamW, lr 5e-5, batch 8, 200 steps, linear decay, 10% warm-up; inference batch 32; K = 32 default, also 4 to 128. Results for different numbers of label tokens are only on the project webpage; they say at least four label tokens gives steady results (p. 7).

### V. Experimental results
- RQ1 accuracy (p. 7, Table I p. 8): see tables below. GA best on 12/16 datasets, PA best on 14/16, ED best on 15/16.
- RQ1 robustness (p. 7, Fig. 4): median GA 0.99 and median PA 0.94 across datasets, 6.9% and 98.5% higher than Drain's medians.
- RQ1 shots (p. 8, Fig. 5): accuracy drops sharply with fewer labels; steady when K >= 16. Even 4 shots beat baselines on PA and ED (p. 8).
- RQ1 unseen logs (p. 8, Table II): "unseen" = templates that appear only once in a dataset. Average 42.64 such messages per dataset. LogPPT PA 0.599; baselines 0.097 to 0.377.
- RQ2 runtime (pp. 8-9, Fig. 6): on BGL and HDFS. About 107 s per 1 million lines with GPU, vs Drain 94 s, Spell 95 s, AEL 84 s; LenMa and Logram time out at 1,000 s.
- RQ3 ablation (p. 9, Table III): removing either module hurts PA and ED most. Random sampling (no ARS) repeated 5 times and averaged.
- RQ4 tuning methods (pp. 9-10, Table IV, Fig. 7): template-free prompt is best at every shot count; plain fine-tuning comes close at 32 shots (0.91/0.91 vs 0.92/0.92). Standard prompts need one pass per token and time out on 1M lines.

### VI. Discussion
- A. Why it works: uses word meaning plus token position. Example: Proxifier line "open through proxy proxy.cse.cuhk.edu.hk:5070" has two "proxy" tokens with different roles; standard prompts give both the same label, LogPPT gets 100% PA on that dataset (p. 10).
- B. Threats (p. 10): data quality (ground-truth errors, reduced by using corrected datasets); tool comparison (they used baseline settings tuned by [11]); labelling effort (K from 4 to 128 labels per dataset from "user feedback").

### VII. Related work
- LM-based log analysis: SwissLog, NeuralLog (BERT for anomaly detection), Ott et al., GPT-2 for honeypot log parsing (p. 10).
- Learned parsers: LogStamp uses pseudo-labels from a classic parser (noisy); UniParser needs many labels across sources plus hand-made token split rules (p. 11).

### VIII. Conclusion
- Future work: deploy in production to test scale and effectiveness (p. 11). Code and data at github.com/LogIntelligence/LogPPT (p. 11).

## Tables and figures explained

- **Fig. 1 (p. 1):** Spark logging statements and resulting lines, split into header, template and parameters. Teaching example.
- **Fig. 2 (p. 3):** fine-tuning (classifier gives 1/0 per token) vs standard prompt tuning ("[Input] Mount is a [MASK]" then a verbalizer maps words to classes).
- **Fig. 3 (p. 4, viewed as image):** three-stage pipeline. Shows the label-token step as a frequency histogram of candidate words (e.g. "node", "128", "proxy", "000", "com"), averaged into the PARAM vector.
- **Table I (p. 8, viewed as image):** 16 datasets x 6 parsers x 3 metrics at 32 shots.
  - Averages: LogPPT GA 0.923, PA 0.916, ED 1.130. Drain GA 0.797, PA 0.498, ED 8.211. AEL 0.567/0.435/8.289; LenMa 0.631/0.284/10.043; Spell 0.693/0.237/8.541; Logram 0.354/0.297/14.454.
  - What it means: on PA, about 92 of 100 log lines are fully correct with LogPPT vs about 50 with Drain. The "84%" headline is relative (0.916/0.498 = 1.84). In points it is +42 PA points, +13 GA points.
  - ED 1.13 vs 8.21: LogPPT templates are on average about one character edit from the truth, Drain about eight. "7 times better" (p. 7) is this ratio.
  - Where LogPPT is weak: Thunderbird GA 0.679 (Drain 0.960), OpenSSH GA 0.628 (Drain 0.996), Mac PA 0.673 and ED 8.856, Android PA 0.767, HealthApp PA 0.789. So grouping is not always better; it wins mainly on getting template text right.
  - Drain still wins HDFS PA (0.959 vs 0.902) and ties Apache.
- **Fig. 4 (p. 7, viewed):** box plots across the 16 datasets. LogPPT boxes are tight near 1.0 for GA and PA and near 0 for ED, with a few outliers (the datasets listed above). Baselines have wide boxes. This is the "robustness" claim: less spread across systems, not a statistical test.
- **Fig. 5 (p. 8, viewed):** shots sweep 4 to 128. GA/PA about 0.76/0.73 at 4 shots, about 0.88/0.83 at 8, near 0.92 at 32 and flat after. ED falls from about 5.7 to under 0.5. Meaning: most gain comes from the first 16 labels; extra labels after 32 add little.
- **Table II (p. 8, viewed):** PA on log lines whose template appears once. LogPPT 0.599, LenMa 0.377, Drain 0.372, AEL 0.335, Spell 0.230, Logram 0.097. Even the best parser gets 4 of 10 rare templates wrong. The base is small: about 43 lines per dataset.
- **Fig. 6 (p. 9, viewed):** runtime vs log volume (5k to 1000k). LogPPT, AEL, Spell, Drain all end near 100 s at 1M lines; LenMa and Logram hit the 1,000 s timeout around 500k. Caveats: the y-axis has uneven ticks (10, 100, 500, 1000), it does not say whether this is BGL or HDFS, and LogPPT uses a V100 GPU while baselines are CPU programs. Training time and labelling time are not included.
- **Table III (p. 9, viewed):** ablation. Without label-token generation: GA 0.879, PA 0.835, ED 3.130. Without adaptive sampling (random, 5 repeats): GA 0.890, PA 0.704, ED 3.602. Sample choice matters more than the PARAM vector, mostly for PA (-21 points). The "↓177%" and "↓219%" for ED mean ED got bigger (worse) by that much.
- **Table IV (p. 9, viewed):** five tuning variants at 4/8/16/32 shots. LogPPT best everywhere; FT close behind (32 shots: FT 0.91/0.91/1.23 vs LogPPT 0.92/0.92/1.13). Hard and soft prompts stay at 0.58 to 0.68 even at 32 shots. There is a typo: SoftPT_S 8-shot GA is printed "42" (probably 0.42).
- **Fig. 7 (p. 10, viewed):** LogPPT and FT parse 1M lines in about 100 s; hard prompts reach about 1,000 s; soft prompts time out.

## Key findings to cite (with page numbers)

- With 32 labelled logs per dataset, LogPPT reaches average GA 0.923 and PA 0.916 over 16 Loghub datasets (p. 7, Table I p. 8).
- The best classic baseline, Drain, reaches GA 0.797 and PA 0.498 under the same setting (Table I, p. 8).
- PA on rare (seen-once) templates: 0.599 for LogPPT vs at most 0.377 for baselines (Table II, p. 8).
- Removing the diverse sampling step lowers PA from 0.916 to 0.704 (Table III, p. 9).
- Plain fine-tuning nearly matches the method at 32 shots (0.91 vs 0.92 PA) (Table IV, p. 9; text p. 10).
- About 107 s to parse 1 million lines on a V100, close to Drain's 94 s (p. 8).
- Classic parsers need per-dataset regexes and thresholds, e.g. Drain 0.2 for HealthApp vs 0.6 for Proxifier (p. 3).

## Quotable sentences

> "Among them, the first and foremost step is log parsing, which parses free-text raw log messages into a structured format" (p. 1)

> "Existing log parsers are not robust across different types of logs because they require domain-specific knowledge for different datasets" (p. 1)

> "With more labelled training data, fine-tuning can achieve quite similar results with LogPPT." (p. 10)

## Methodology weaknesses and things glossed over

- **Possible train/test overlap.** The K labelled logs are drawn from the dataset D (Alg. 1, p. 5), and the evaluation is on the same 2,000 labelled messages per dataset (p. 6). The paper does not say the K training lines (or their templates) are removed from the test. With templates that repeat many times, a learned template in training is then scored again in test. Fig. 3 draws "Training Logs" and "Online Logs" separately, but the experiment does not describe a split.
- **Single run for the main result.** Adaptive Random Sampling is random (eta = 32 random candidates per step, p. 5), but Table I shows one number per cell with no repeats, variance or seed. Only the no-ARS ablation is averaged over 5 runs (p. 9). Some of the gap could be sampling luck.
- **Baseline "fair comparison" is vague.** Baselines "include the labelled data" (p. 6), but classic parsers like Drain have no clear way to learn from labels. How this changed their scores is not shown. Baseline settings come from [11], tuned for a different (older) version of the data (p. 10).
- **Pre-processing claim is partly overstated.** They say "no pre-processing", but sampling uses cleaning (remove non-letter tokens, stop words, camel case) (p. 4). Also the human labelling of K logs per new system is domain knowledge in another form.
- **Labelling cost not measured.** "User feedback" labels K templates per dataset (p. 5); no time, error rate or annotator study.
- **Runtime is not like-for-like.** GPU (V100) for LogPPT vs CPU for baselines; training time excluded; the dataset for Fig. 6 is not named (p. 8).
- **Small benchmark samples.** 2,000 lines per system, and "unseen" PA rests on about 43 lines per dataset (p. 8). Later work (Loghub-2.0, not in this paper) shows parsers behave differently at scale. I'm not sure of exact numbers there; to verify if we cite it.
- **No significance tests.** "Robustness" is shown only as box plots and medians (Fig. 4, p. 7).
- **Unstated similarity function** in Algorithm 1 (p. 5), and the "top-k" value in label-token generation is not given (p. 5); only "8 most frequent label tokens" (p. 7).
- **Some results only on webpage** (number of label tokens, p. 7), so not checkable in the paper.
- No downstream check: they do not show better parsing leads to better anomaly detection or RCA.

## Open questions the paper leaves

- Does parsing accuracy at this level change the result of a downstream task like RCA? Our work could partly answer it: if our agent ever reads application logs, we could compare raw vs parsed logs. Not current scope.
- How stable is the result across random seeds of the sampler? Not answerable by us.
- How does it behave on logs that change after a software update (template drift)? Not answered here.
- Does the method still help when large chat LLMs can parse with zero labels? Later LLM-based parsers address this; not in this paper.

## How we can use it

- **Related-work sentence (draft):** "Log-based analysis usually starts by parsing free-text lines into templates; learned parsers such as LogPPT reach about 0.92 parsing accuracy on the Loghub benchmark, but still need a few hand-labelled lines per system (Le & Zhang, 2023). Kernel trace events are already structured, so our pipeline skips this step."
- **Method to borrow:**
  - Report a strict metric next to a lenient one (PA next to GA). For us: exact root-cause match next to a "right component" match.
  - Report the shots curve: how our agent's accuracy changes with how much blueprint content it gets.
  - Diverse-sample selection (adaptive random sampling) is a simple idea for picking dev runs that cover many problem types.
- **Compare with our results:** Their "expert knowledge" is a handful of labelled examples per system, learned into model weights. Ours is a written blueprint (procedure, decision rule, tools) read by an LLM at run time. Theirs needs retraining per system; ours needs a new blueprint per problem type. Both pay a human cost per new target; neither paper measures that cost well. We should measure blueprint-writing time.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not use logs?". This paper shows logs need a parsing step with its own error (PA 0.916 means about 8% of lines mis-parsed, and 40% of rare templates wrong, p. 8). Also, it warns us about train/test overlap: our dev runs used to write blueprints must be kept apart from the held-out test runs, and we should say so explicitly. Its single-run reporting is what we must avoid: we report repeats. (No PLAN.md ids known to me.)

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Weak, indirect link. The paper is on application log parsing, one modality of observability data. It lists RCA as a downstream task (pp. 1, 10) but does not do RCA.
- No kernel tracing, no agents, no LLM reasoning. RoBERTa is a small encoder model, tuned per dataset.
- Kernel trace events (LTTng) have fixed event names and typed fields, so the template/parameter problem this paper solves does not arise for our main modality. This contrast is the main use for us.

## To verify

- Published venue (likely a conference version in 2023), volume, pages and DOI: not printed in this PDF.
- Whether the K labelled lines were removed from the test set: check the GitHub code (github.com/LogIntelligence/LogPPT, p. 11).
- SoftPT_S 8-shot GA "42" in Table IV (p. 9) is likely a typo for 0.42.
- Which dataset Fig. 6 shows (BGL or HDFS) (p. 8).

## Terms

- Log parsing: turning a free-text log line into a fixed template plus a list of changing values.
- Log template: the constant text of a log line, with changing parts replaced by a placeholder like <*>.
- Parameter (log variable): a part of a log line that changes from run to run, such as an ID, a number or a host name.
- Few-shot learning: training a model with only a handful of labelled examples (here 4 to 128).
- Prompt tuning: adapting a pre-trained language model by phrasing the task like its original "fill in the masked word" game instead of adding a new classifier.
- Template-free prompt: a prompt-tuning style where the model directly outputs a special label word at the positions to tag, with no hand-written instruction sentence.
- Virtual label token: a new made-up token (here "PARAM") added to the model's vocabulary to mark parameters.
- RoBERTa: a BERT-style pre-trained text encoder that splits unknown words into byte-level pieces.
- Byte-Pair Encoding (BPE): a way to split text into subword pieces so any string can be encoded without "unknown" tokens.
- Adaptive Random Sampling: picking samples one at a time, each time choosing the random candidate most different from those already picked, to get a diverse set.
- Group Accuracy (GA): share of log lines grouped together with exactly the same lines as in the ground truth.
- Parsing Accuracy (PA): share of log lines where every token is correctly marked as template or parameter.
- Edit distance (Levenshtein): the smallest number of character insertions, deletions or swaps needed to turn one string into another.
- Loghub / LogPai benchmark: a public set of logs from 16 systems with hand-labelled templates, used to compare log parsers.
- Drain: a popular classic log parser that groups lines with a fixed-depth tree and a similarity threshold.
- Ablation study: removing one part of a method at a time to see how much each part helps.
