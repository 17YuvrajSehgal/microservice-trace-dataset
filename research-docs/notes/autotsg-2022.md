# AutoTSG: learning and synthesis for incident troubleshooting (Microsoft, 2022)

## Citation

- **APA:** Shetty, M., Bansal, C., Upadhyayula, S. P., Radhakrishna, A., & Gupta, A. (2022). AutoTSG: Learning and Synthesis for Incident Troubleshooting. *arXiv preprint arXiv:2205.13457*.
- **In-text:** (Shetty et al., 2022)
- **PDF:** `archive/old-tracks/DOCS/reading-papers/sources/autotsg-2022/paper.pdf`
- **Version:** preprint, arXiv:2205.13457v1 [cs.SE], 26 May 2022 (p. 1, side stamp). The PDF has no venue, no DOI and no page range. If a published version exists, its page numbers may differ from the 12-page arXiv PDF used here.
- **Cite key:** shetty2022autotsg

```bibtex
@article{shetty2022autotsg,
  author  = {Shetty, Manish and Bansal, Chetan and Upadhyayula, Sai Pramod and Radhakrishna, Arjun and Gupta, Anurag},
  title   = {AutoTSG: Learning and Synthesis for Incident Troubleshooting},
  journal = {arXiv preprint arXiv:2205.13457},
  year    = {2022},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest prior work on the *form* of expert knowledge we use. Microsoft's Troubleshooting Guides (TSGs) are human-written diagnosis procedures, like our blueprints. The paper shows such guides help (lower time-to-mitigate) but are often incomplete, wrong or outdated. It then turns them into executable notebooks with ML + program synthesis. Use it in the intro (why written procedures matter, and why they rot) and in related work (TSGs are parsed into executables; ours are written to be executable and tested against labelled runs from the start).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study + tool (method) + small user study |
| Data source | Microsoft internal: incident-to-TSG click-through logs, TSG feedback items, 50 TSGs, interviews |
| Scope (country, system, domain) | Microsoft cloud services; incident management; documentation |
| Period | 4 months for usage and feedback data (p. 2, p. 3); exact dates not given |
| Sample size (N, unit) | ≈4800 TSGs linked to "1000s" of incidents (p. 2); 428 feedback items on 394 TSGs (p. 3); 1902 statements from 50 TSGs, 661 labelled for classification (p. 8); 15 TSGs for coverage (p. 9); 10 engineers interviewed (p. 10) |
| Main method | Siamese CNN (meta-learning) + prototype nearest-neighbour to classify TSG lines into 7 component types; PROSE programming-by-example to synthesize parsers for each type |
| Evaluation (metric, baseline) | 5-fold CV precision/recall/F1/accuracy vs KNN and Random Forest on BoW and Word2Vec (p. 8-9); manual check of parser precision/recall (p. 8-9); coverage of 15 TSGs (p. 9); 5-point Likert usefulness (p. 10) |
| Main finding (one line, with number) | Component identification accuracy 0.89 vs 0.78 for best baseline; parsing precision 0.94, recall 0.91; but only 21.24% of TSG lines on average become correct executable steps (p. 9) |

## Section-by-section notes

### Abstract

- Teams write TSGs so on-call engineers (OCEs) can follow known steps. TSGs are "siloed, unstructured, and often incomplete" (p. 1).
- Empirical study of 4K+ TSGs linked to 1000s of incidents; TSGs reduce mitigation effort (p. 1).
- Feedback from "400+ OCEs" gives a taxonomy of TSG quality issues (p. 1). Note: the body says 428 feedback items from "100s of developers" (p. 2-3). So "400+ OCEs" in the abstract and conclusion (p. 11) seems to count feedback items, not people.
- AutoTSG = ML + program synthesis, turns TSGs into executable workflows. On 50 TSGs: identification accuracy 0.89, parsing precision 0.94, recall 0.91 (p. 1). Survey of 10 engineers (p. 1).

### 1. Introduction

- Microsoft: 1000+ services, 200+ data centers (p. 1). More than 50,000 TSGs, used by over 60,000 engineers every month (p. 1).
- TSGs mix commands, scripts, big-data queries, natural language and screenshots (p. 1). The OCE copy-pastes and runs them by hand. This costs effort and risks human error (p. 1).
- Goal: convert TSGs into executable workflows such as Jupyter notebooks, which can then be tested and maintained like code (p. 1).
- Challenges: little labelled data, heterogeneous content. Answer: meta-learning for "components" and program synthesis for "constituents" (p. 1).
- Four contributions: usage study, feedback taxonomy, AutoTSG, evaluation on 50 TSGs + 10-person survey (p. 1).

### 2. Empirical Study

Two questions: how TSGs are used, and how engineers see their quality (p. 2).

#### 2.1 TSG Usage

- Data: incidents mapped to TSGs by real click-throughs on TSG links during on-call, over 4 months, ≈4800 TSGs (p. 2). The number of incidents is not disclosed "due to Microsoft Policy" (footnote 2, p. 2).
- They say click-through is stronger than prior work [24] (Jiang et al., TSG recommendation), which studied recommended TSGs (p. 2).
- Incidents per TSG: ≈47%, 17% and 8% of TSGs had at least 2, 5 and 10 incidents in 4 months. Six TSGs had 100+ incidents each; the max was 184 (p. 2). Meaning: a small set of guides covers repeating problems. Most guides are used rarely (Fig. 1a CDF rises to ≈0.95 well before 25 incidents).
- Severity: 30 TSGs linked to Sev 1 (outage), 1893 to Sev 2, 3048 to Sev 3, 840 to Sev 4 (Fig. 1b, p. 2). They say 85% of TSGs are linked to high or medium severity (p. 2). Note: the counts sum to 5811, more than ≈4800 TSGs, so a TSG can count in several severity bars. The percentages are therefore of these link counts, not of unique TSGs. Not explained.
- Time-to-mitigate (TTM), Sev 1 and 2 only (paging incidents, so TTM is a fair proxy for effort): mean TTM ≈19 h without a TSG vs ≈13 h with one (p. 2).
- Per severity (Fig. 1c): Sev 2 drops from ≈18 h to ≈13 h (p. 2). For Sev 1 the text says incidents "linked with TSGs (≈36 hrs) had considerably lesser TTM than those without TSGs (≈2 hrs)" (p. 2). This is self-contradictory. I looked at Fig. 1c: the "False" (no TSG) bar is ≈36 h with a very wide error bar (about 22 to 50 h); the "True" bar is ≈2 h. So the text swapped the labels. The figure supports "TSG ≈2 h, no TSG ≈36 h".
- Section 2.3 summarises the gain as "avg: 6hrs" (p. 4), which matches 19 − 13.

#### 2.2 TSG Quality

- An internal survey ranked "TSG Quality & Coverage" as the top on-call pain point out of 19 dimensions (p. 2).
- Data: 428 feedback items on 394 unique TSGs over 4 months; each item = thumbs up/down + free text (p. 3).
- Method: open coding by the first two authors. Set 1 (87 items, month 1) to build categories; set 2 (119 items, month 2) labelled independently to check no new categories; set 3 (222 items, months 3-4) for agreement. Cohen's kappa = 0.907, near-perfect (p. 3). Disagreements came from items with several categories; resolved by picking the first-mentioned and the most specific intent (p. 3).
- Taxonomy (Table 1, p. 3): Completeness 32.24%, Broken Link 13.32%, Correctness 11.21%, Readability 10.28%, User Experience 10.05%, Empty 7.24%, Up-to-dateness 6.54%, Relevance 3.97%, Other 5.14%.
- Compared with documentation taxonomies (Table 2, p. 3): keeps 4 of Aghajani et al.'s 9 categories, renames Usability to UX and Usefulness to Relevance, adds Empty and Broken Link, drops documentation process and tools (p. 3).
- Top 3 (content problems) = 56.77% (p. 3). Readability + UX ≈20% (presentation problems) (p. 3). Empty + Up-to-dateness are maintenance problems (p. 3).
- Ratings: 367 (85.7%) thumbs-down, 61 (14.3%) thumbs-up (p. 4). Negativity ratio: Empty all negative; Correctness 23:1; Broken Link 18:1; Up-to-dateness 13:1; Readability 8:1; Completeness 6:1; UX 4:1; Relevance 2:1; Other 0.38:1 (p. 4). Meaning: when a guide is wrong, broken or stale, people are almost always unhappy; missing detail is the most common complaint but slightly less angry.

#### 2.3 Implications and Recommendations

- Summary: 14% of TSGs with >5 incidents, six with 100+; >85% linked to critical incidents; average TTM saving 6 h (p. 4). (Note: 2.1 said 17% had at least 5; 2.3 says 14% with >5. Small mismatch, likely "≥5" vs ">5".)
- Recommendations from industry experience (p. 4): (1) maintenance and testing of TSGs like source code; (2) one standard format (Markdown) and one platform with search, both being enforced at Microsoft; (3) user-in-the-loop review, because authors assume clarity that users do not have.
- "How do we get there?": bring TSGs closer to source code so code review, regression testing and version control apply; TSGs of the future = semi-automated (notebooks) or fully automated workflows (p. 4-5).

### 3. AutoTSG: Towards TSG Automation

- Three observations (p. 5): TSGs contain distinct components (commands, queries, dashboard links, instructions); TSGs have decision-tree control flow (if-conditions in natural language); components contain constituents (command name, parameters) that must be parsed.
- Two phases: Component Identification, then Component Parsing (p. 5). Pipeline in Fig. 3 (p. 6): TSG -> preprocess -> SiameseNet + nearest neighbour -> PROSE parsers -> "schematized TSG" JSON (Desc/Step entries with type, command, inputs) -> Jupyter notebook, PowerAutomate or Geneva Actions workflow.
- Why not standard methods: supervised classifiers need 1000s of labels per type; hand-written parsers need much expertise; ML parsers need large data and are stochastic. They want "verifiable parsing programs from a small set of examples" (p. 5).

#### 3.1 Component Identification

- Component types (Table 3, p. 4): ADF (Azure Data Factory link), Jarvis (dashboard link), Kusto (KQL query), Powershell, Torus (secure Powershell for Azure resources), Merlin (custom Powershell for SharePoint), Natural Language.
- 3.1.1 Preprocessing (p. 5): pandoc converts Word/Markdown/OneNote to Markdown; regexes remove images and tables (OCR is future work); split into statements by newline with heuristics for multi-line Kusto (`|`) and scripts (braces); custom tokenizer for camel-case, URLs, commands.
- 3.1.2 Meta-learning (p. 5): meta-task = "Given a pair of statements, predict the probability that they belong to the same component type" (p. 5). Metric-based meta-learning, Eq. 1: label probability = similarity-weighted sum over a support set (p. 6).
- 3.1.3 Siamese network (p. 6): bag-of-words one-hot input; 100-dim embedding, 2 conv layers, 2 max-pool, 128-dim dense. Similarity p = exp(−L1 distance) (Eq. 2). Binary cross-entropy (Eq. 3).
- 3.1.4 Nearest neighbour (p. 6): one prototype per type = mean embedding of its training examples (Eq. 4, the Prototypical Networks idea of Snell et al.). Cost drops from O(#training examples × #statements) to O(#types × #statements).

#### 3.2 Component Parsing

- Uses PROSE programming-by-example (an extension of FlashFill). The user gives 1-5 input/output examples per constituent; PROSE outputs a deterministic, readable Python parser that the user can edit (p. 6-7).
- Programs are concatenations of substrings and constants, or conditionals over them, built from StartsWith, EndsWith, IndexOf, Regex.Find, etc. (p. 7).
- Example 3.1: extract the assigned variable from Powershell lines from 3 examples (p. 7). Example 3.2: Kusto table name, a 2-branch conditional program (real one has more branches) (p. 7). Small slip: the example output is written "AutoTriageIcmNew" instead of "AutoTriageIcmNer" (p. 7).
- Natural language: a constituency tagger first marks clauses (<CL1>, <CL2>), then PROSE learns anchor-based parsers for condition and action (p. 7). This avoids fragile punctuation rules.
- Repeated constituents (many parameters): learn only the first-parameter parser, extract, delete, repeat (p. 7-8).

### 4. Evaluation

#### 4.1 Component Identification Evaluation

- 1902 statements from 50 TSGs, labelled by hand with domain knowledge and command databases; 7 types chosen by frequency as reported by experts (p. 8).
- Natural Language capped at 200 random examples to limit imbalance and pair explosion. Final set: 661 labelled examples (p. 8).
- 5-fold cross-validation; per-type precision, recall, F1 and overall accuracy (p. 8).
- Baselines: KNN and Random Forest, each on bag-of-words or Word2Vec (Word2Vec fine-tuned on 3000+ TSG sentences) (p. 8).
- Baselines do well on types with clear syntax (ADF, Jarvis, Kusto: F1 0.71-0.93) and poorly on look-alike Powershell dialects (Torus, Merlin, Powershell: F1 0.40-0.63) (p. 8).
- SiameseNet: accuracy 0.89, F1 0.72-0.98 across types, strong on the Powershell dialects (p. 8). Details in Table 5 below.

#### 4.2 Component Parsing Evaluation

- Parsers synthesized from 5-10 specification examples per type; tested on the 1902-statement set with no overlap with the specification examples; precision and recall checked by hand (p. 8).
- Overall precision 0.94, recall 0.91 (p. 9). Powershell from 8 examples: precision 0.9, recall 0.8 (p. 8-9). Conditionals from 10 examples (p. 9).
- Failure examples (p. 9): flag parameters (`-Arbitrate`) not seen in specs are mis-parsed; piped Powershell (`$m | Format-List $db`) returns empty. Fix proposed: more spec examples, split on pipes.

#### 4.3 TSG Coverage Evaluation

- Top 15 most-used TSGs. Each line marked notAutomatable, or for automatable lines Valid/Invalid (correct type and parse) (p. 9).
- Most lines are notAutomatable (headers, dates, links, author names, descriptions, contacts) (p. 9).
- On average 21.24% of all lines are correctly automatable (Valid); 6 TSGs above 25%; max 41.2% (TSG #8) (p. 9).
- For 12/15 TSGs, 100% of automatable lines were correctly identified and parsed (p. 9).

#### 4.4 AutoTSG User Study

- 30 OCEs randomly sampled (incidents handled in last 6 months); 10 accepted (33%); 8 teams; average 1852 incidents handled (min 41, max 5432); ≈15-minute semi-structured interviews (p. 10).
- Q1 use frequency: 6 every other week, 3 monthly, 1 daily (p. 10). P2 uses them daily to help peers "because they are bad and confusing" (p. 10).
- Q2 challenges: all reported quality issues, mainly completeness, readability, usability (p. 10).
- Q3: all 10 said automation would help (p. 10).
- Q3.a: AutoTSG usefulness mean 4.2 / 5 (six 4s, three 5s, one 3) (p. 10). Participants saw a schematized JSON and the generated notebook, not a live tool (p. 10).

### 5. Related Work

- Incident management: triage, mitigation, diagnosis, mining knowledge from incident reports and root-cause documents (p. 10). Jiang et al. [24] studied TSG usage and built TSG recommendation; this paper adds quality and automation (p. 10).
- Software documentation: generation/summarization tools and empirical quality studies; closest is Aghajani et al. [2] (p. 10).
- Few-shot and meta-learning: Siamese networks (Koch), prototypical networks (Snell) (p. 10-11).
- Program synthesis: FlashFill and PBE in SE (patches, edit scripts, merge conflicts); claim: first PBE use on software documentation (p. 11).

### 6. Discussion and Conclusion

- Restates results (p. 11). Plans: deploy as a self-serve tool with UI and feedback loop, author edits become re-training data (p. 11). Future: infer a queue of TSGs across services for complex multi-service incidents (p. 11).
- No threats-to-validity or limitations section in the paper.

### 7. Acknowledgements and References

- Names only (p. 11). References p. 11-12; no appendix.

## Tables and figures explained

- **Fig. 1a (p. 2), CDF of incidents per TSG.** Very steep; about 95% of TSGs have under ~20 incidents in 4 months; long tail to 184. Meaning: a few guides do most of the work, which is where automation pays back.
- **Fig. 1b (p. 2), TSG links per severity.** 30 / 1893 / 3048 / 840 for Sev 1-4. Counts are link counts (sum 5811 > ≈4800 TSGs). Sev 1 is rare, so any Sev 1 claim rests on few incidents.
- **Fig. 1c (p. 2), mean TTM by severity and TSG linkage.** Sev 1: no TSG ≈36 h (wide error bar ≈22-50 h), with TSG ≈2 h. Sev 2: ≈18-19 h vs ≈13 h, narrow error bars. The Sev 2 gap (≈5 h, ~28% lower) is the trustworthy one. The Sev 1 gap is huge but based on few incidents and wide uncertainty; the text also mislabels it. This is correlation only: incidents with a TSG may simply be the known, easier, recurring ones.
- **Table 1 (p. 3), feedback taxonomy.** One-third of complaints are "something is missing". Add Broken Link, Correctness, Empty and Up-to-dateness and about 71% of feedback is about content that is missing, wrong or stale (my sum: 32.24 + 13.32 + 11.21 + 7.24 + 6.54 = 70.55%).
- **Fig. 2 (p. 4), share of thumbs up/down per category.** Every real category is mostly negative; only "Other" is mostly positive (thumbs-up ≈73% by the bar). Bias: people mostly leave feedback when unhappy (p. 4).
- **Table 3 (p. 4), component types.** Seven classes; three are look-alike Powershell dialects. This is what makes the task hard.
- **Fig. 3 (p. 6), pipeline.** Schematized TSG JSON is the intermediate form: alternating "Desc" and "Step" entries; each Step has type, command, inputs. Output is a notebook with one cell per step.
- **Table 5 (p. 9), identification, 5-fold CV.** Overall P/R/F1: KNN_BoW 0.77/0.74/0.72 (acc 0.69); RF_BoW 0.83/0.83/0.82 (acc 0.78); KNN_W2V 0.73/0.74/0.69 (acc 0.62); RF_W2V 0.71/0.65/0.65 (acc 0.65); SiameseNet 0.91/0.90/0.87 (acc 0.89). Gain over the best baseline: +11 accuracy points (0.78 to 0.89) and +0.05 F1. The gain comes from the big classes: Merlin F1 0.55 -> 0.76 (support 106), Torus 0.79 -> 0.87 (202), Powershell 0.67 -> 0.87 (104), Natural Language 0.92 -> 0.99 (200). On ADF (support 6) SiameseNet is worst (F1 0.72 vs 0.93-1.00); on Kusto RF_BoW 0.85 vs 0.91. Word2Vec features hurt both baselines. Odd detail: SiameseNet overall P 0.91 and R 0.90 but F1 0.87; this happens when F1 is averaged per fold or per class, but the averaging is not stated. Text says RF_BoW F1 is 0.81 (p. 8), table says 0.82.
- **Table 6 (p. 9), parsing.** Torus 0.93/0.81, Merlin 0.92/0.86, Powershell 0.90/0.80, Kusto 1.00/1.00 (n=29), ADF 1.00/1.00 (n=6), Conditionals 0.87/0.97 (n=127); overall 0.94/0.91. Meaning: what the parser extracts is usually right, but about 1 in 5 Powershell-family statements loses a constituent. Perfect scores are on the smallest, most regular types. "Overall" averaging is not stated (unweighted mean of the 6 precisions is 0.94, of the recalls 0.91, so it looks like a plain mean over types, not weighted by support).
- **Fig. 4 (p. 9), coverage of 15 TSGs.** Stacked bars per TSG. Valid share is roughly 10-41%; Invalid slivers appear on TSGs 2, 7 and 15 (my reading of the image), matching "12/15 fully correct". The bulk of each bar is notAutomatable. Meaning: even with perfect parsing, about 4/5 of a guide's lines stay prose for a human. The tool automates the commands, not the reasoning.

## Key findings to cite (with page numbers)

- Microsoft has more than 50,000 TSGs used by over 60,000 engineers every month (p. 1).
- ≈47%, 17% and 8% of TSGs had at least 2, 5 and 10 incidents in 4 months; six had 100+, max 184 (p. 2).
- Sev 1-2 incidents: mean TTM ≈19 h without a TSG vs ≈13 h with one (p. 2); Sev 2 ≈18 h -> ≈13 h (p. 2).
- "TSG Quality & Coverage" was the top on-call pain point out of 19 dimensions in an internal survey (p. 2).
- 428 feedback items on 394 TSGs; Completeness 32.24%, Broken Link 13.32%, Correctness 11.21% (Table 1, p. 3); kappa 0.907 (p. 3).
- 85.7% of feedback items were thumbs-down; Correctness complaints 23:1 negative (p. 4).
- Component identification: SiameseNet accuracy 0.89 vs 0.78 for Random Forest on bag-of-words (Table 5, p. 9).
- Parsers from 5-10 examples: precision 0.94, recall 0.91 (Table 6, p. 9).
- Only 21.24% of TSG lines on average are correctly automatable; max 41.2% (p. 9).
- 10 interviewed engineers rated usefulness 4.2/5 (p. 10).

## Quotable sentences

> "However, TSGs are siloed, unstructured, and often incomplete, requiring developers to manually understand and execute necessary steps." (p. 1)

> "TSGs have control flow resembling a decision tree." (p. 5)

> "Hence, software research should invest in automated tools that can help parse, review, test, and maintain software documentation, similar to source code." (p. 4)

> "My usual on-call rotation is bi-weekly. But I end up helping my peers use TSGs every day, because they are bad and confusing." (P2, p. 10)

> "I have to manually verify which steps in a TSG will work for that incident. There is no guaranteed solution." (P6, p. 10)

## Methodology weaknesses and things glossed over

- **TTM result is correlational.** Incidents with a linked TSG are likely known, recurring, easier problems. No control for incident type, service or team. The "TSGs reduce TTM by 6 h" claim (p. 4) is not causal.
- **Sev 1 numbers are swapped in the text (p. 2)** and rest on few incidents with a wide error bar (Fig. 1c). The total number of incidents is hidden (p. 2), so no one can judge sample size. No significance test despite "significantly higher" (p. 2).
- **Counting is unclear.** "400+ OCEs" (p. 1, p. 11) vs 428 feedback items from "100s of developers" (p. 2). Severity link counts sum to more than the number of TSGs (p. 2). 17% "at least 5" (p. 2) vs 14% ">5" (p. 4).
- **The "few-shot" claim is not really tested.** 5-fold CV on 661 examples trains on about 529 labelled examples. There is no learning curve with 1, 5 or 10 shots per class, and no test on a new, unseen component type, which is the stated motivation (p. 5).
- **Leakage risk in identification.** 661 statements come from 50 TSGs; folds are split by statement, not by TSG. Near-duplicate lines from the same guide can sit in train and test. Not discussed.
- **Natural Language down-sampled to 200** (p. 8). The real class mix is dominated by prose, so real-world accuracy on all 1902 statements may differ.
- **No significance tests, no variance across folds, no seeds** for Table 5. "Significantly better" (p. 8) is a plain comparison of means. On the small classes (ADF n=6, Jarvis n=14) one example changes F1 a lot.
- **Baselines are weak for 2022.** No pretrained code/text model (e.g., CodeBERT), no regex/heuristic baseline, even though link types are trivially regex-detectable.
- **Parsing is checked by hand** by the authors (p. 8); no second annotator or agreement. Averaging method of "Overall" not stated.
- **Coverage does not test execution.** "Valid" means correctly typed and parsed, not that the generated notebook runs and gives the right answer on a real incident. No end-to-end effect on TTM is measured.
- **Control flow is not really built.** The paper names decision-tree control flow as a key property (p. 5) but only parses single if/then sentences. How steps are linked into a branching workflow is not evaluated.
- **User study is small and leading.** 10 people, 15 minutes, shown a prepared demo; the question "would automating help?" invites yes. Likert 4.2 measures perceived usefulness only. Authors are from the same company as participants.
- **No threats-to-validity section**, and external validity is limited to Microsoft's component languages (Torus, Merlin, Kusto).

## Open questions the paper leaves

- Do automated TSGs actually lower TTM or errors in production? Our work does not answer this for TSGs, but our end-to-end agent evaluation measures accuracy with vs without a procedure on labelled runs, which is the controlled version of their correlational TTM study.
- How do you test that a guide is still correct when the system changes (their Correctness and Up-to-dateness complaints)? Our blueprints come with decision tools scored on labelled runs and a frozen dev/test protocol, so each blueprint has a regression test. This is a direct, partial answer.
- How to capture the diagnostic reasoning (the 80% of lines that are notAutomatable)? Our blueprints keep the reasoning as text for an LLM to read and put the checks into tools; the LLM covers the prose part that AutoTSG cannot run.
- How to choose which TSG applies to an incident (they cite Jiang et al. for recommendation)? Our selector does this for blueprints; we can report how often it picks the right one.
- What happens when a guide is wrong or does not match the incident? Their P6 quote (p. 10). Our wrong-blueprint condition measures exactly this.
- Does the approach work outside Microsoft and for low-level signals (kernel traces, perf)? Not addressed; their components are cloud queries and Powershell.

## How we can use it

- **Related-work sentence (draft):** "Troubleshooting guides (TSGs) are widely used in industry and are linked to lower time-to-mitigate, but they are often incomplete, incorrect or outdated (Shetty et al., 2022). AutoTSG converts existing TSGs into executable notebooks by classifying and parsing their commands; in contrast, our blueprints are written as executable diagnosis procedures from the start, and each decision rule is a tool validated on labelled kernel-trace runs."
- **Method to borrow:**
  - Their quality taxonomy (Completeness, Correctness, Up-to-dateness, Relevance, etc.) as a checklist for reviewing our 74 blueprints, or for classifying agent failures caused by a blueprint.
  - Their "schematized" format (Desc/Step with type, command, inputs) is close to our blueprint sections; cite it to justify a structured schema.
  - Coverage metric: share of a procedure's steps that are executable. We could report, per blueprint, how many steps are backed by a tool vs left to the LLM.
  - Open-coding protocol with kappa (p. 3) if we label agent failure reasons.
- **Compare with our results:** they automate 21.24% of guide lines (p. 9); our blueprints make the decision rule itself executable. Their identification accuracy (0.89) is about parsing documents, not diagnosis accuracy, so do not compare numbers directly. The comparable part is the claim "written procedures help": theirs is correlational TTM, ours is a controlled with/without/wrong blueprint ablation.
- **Weakness or reviewer comment of ours it helps fix:** (ids from PLAN.md to fill in; I did not open PLAN.md)
  - Reviewer: "Blueprints are hand-written; they will rot like TSGs." Answer with our tool-backed tests and frozen protocol; cite their Correctness/Up-to-dateness findings as the motivation.
  - Reviewer: "Is writing 74 blueprints realistic?" Cite 50,000+ TSGs at Microsoft (p. 1): companies already write such procedures at scale.
  - Reviewer: "Why not just extract procedures automatically from existing docs?" AutoTSG shows extraction gets commands but not reasoning (≈80% lines not automatable, p. 9).
  - Threat to us they raise: hand-crafted knowledge needs expertise and effort (p. 5). We should report the authoring cost per blueprint.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on the knowledge side: TSGs are the industry form of the expert diagnosis procedures our blueprints encode. The paper gives evidence that such procedures are used a lot and help, and that their main failures are missing, wrong and stale content.
- Data modality: their TSG steps fetch logs and telemetry (Kusto queries over logs, Jarvis dashboards) and run admin commands (p. 4). No kernel traces, no distributed traces, no perf tools. So no link on the kernel-tracing side.
- No LLM or agent: it is pre-LLM (Siamese CNN + PROSE). It does not do RCA; it only converts documents into runnable steps for a human. Our work is the step after: an agent follows the procedure and decides the root cause.

## To verify

- Whether a peer-reviewed version exists (venue, year, pages, DOI). The PDF is arXiv v1 only; do not cite a venue until checked.
- The sign of the Sev 1 TTM result: text (p. 2) and Fig. 1c disagree; I trust the figure (no TSG ≈36 h, with TSG ≈2 h).
- Whether "400+ OCEs" means people or feedback items.
- Reviewer-comment ids from PLAN.md for the "How we can use it" section.

## Terms

- Troubleshooting Guide (TSG): a team-written document of steps (commands, queries, instructions) that on-call engineers follow to handle a known kind of incident.
- On-call engineer (OCE) / DRI: the engineer on duty who must acknowledge, diagnose and fix incidents for a service.
- Time-to-mitigate (TTM): time from incident start until its impact is stopped (not necessarily fully fixed).
- Incident severity (Sev 1-4): Microsoft's urgency scale, from outage (Sev 1) to low with no SLA impact (Sev 4); Sev 1-2 page an engineer at once.
- Open coding: a qualitative method where researchers read items and invent category labels from the data, then refine them.
- Cohen's kappa: a score of how much two labellers agree beyond chance; above 0.8 is near-perfect.
- Few-shot learning: training a model to recognise a class from only a handful of labelled examples.
- Meta-learning: "learning to learn"; train on a related task (here, "are these two lines the same type?") so the main task needs little data.
- Siamese network: two copies of the same neural network with shared weights that embed two inputs so their distance shows how similar they are.
- Prototypical network / prototype: each class is represented by the average embedding of its examples, and a new item gets the class of the nearest average.
- Bag-of-words: a text representation that only counts which words appear, ignoring order.
- Word2Vec: a method that learns a numeric vector for each word from the words around it.
- Program synthesis: automatically generating a small program that meets a specification.
- Programming-by-example (PBE): program synthesis where the specification is a few input/output examples.
- PROSE: Microsoft's programming-by-example library (the FlashFill technology) that learns string-processing programs from examples.
- FlashFill: Excel feature, based on Gulwani's work, that learns string transformations from a few examples.
- Constituency tagger/parser: an NLP tool that splits a sentence into nested phrases and clauses.
- Kusto / KQL: Microsoft's query language for large log and telemetry databases.
- Component / constituent (in this paper): a component is one typed line of a TSG (a command, query, link or instruction); constituents are its parts (command name, parameters, condition, action).
- Schematized TSG: AutoTSG's JSON form of a guide, with ordered description and step entries, from which a notebook is generated.
- Likert scale: a 1-to-5 (or similar) rating scale from "strongly disagree/not useful" to "strongly agree/very useful".
