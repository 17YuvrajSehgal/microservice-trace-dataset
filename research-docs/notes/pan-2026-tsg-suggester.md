# TSG Suggester: tree + knowledge-graph retrieval of troubleshooting guides (Microsoft)

## Citation

- **APA:** Pan, S., Ravva, P., Williams, W., Barberan, C., Sahoo, N., Min, Z., Gross, D., & Shaffer, I. (2026). TSG Suggester: Tree-structured knowledge-graph retrieval for troubleshooting guide recommendation in cloud incident management. *arXiv preprint* arXiv:2609.35780.
- **In-text:** (Pan et al., 2026)
- **PDF:** `research-docs/papers/round1/Pan_2026_TSGSuggester.pdf`
- **Version:** Preprint (arXiv v1, cs.IR, stamped "4 Aug 2026", p. 1). No venue is printed. Page numbers may differ in any published version. The second author's name is printed as "PavanUttej Ravva" (p. 1); the split of given name is unclear.
- **Cite key:** pan2026tsgsuggester

```bibtex
@misc{pan2026tsgsuggester,
  author  = {Pan, Shawn and Ravva, PavanUttej and Williams, Walt and Barberan, CJ and Sahoo, Nutan and Min, Ziran and Gross, David and Shaffer, Irene},
  title   = {{TSG Suggester}: Tree-Structured Knowledge-Graph Retrieval for Troubleshooting Guide Recommendation in Cloud Incident Management},
  year    = {2026},
  eprint  = {2609.35780},
  archivePrefix = {arXiv},
  primaryClass  = {cs.IR}
}
```

## Why it matters for our paper (2–4 lines)

This is the closest prior work to our **selector**: given an incident, pick the right expert guide out of a library (112 guides here, 74 blueprints for us). It is pure retrieval over text (incident text vs guide text). Our selector picks a blueprint from trace evidence, not from a written incident. Use it in related work (guide recommendation) and in the selector evaluation section: they report Top-1/3/5 accuracy, which is the metric a reviewer will expect from us too.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + empirical comparison (industry, Microsoft) |
| Data source | Production incident-management system: incident title, severity, auto-generated summary, discussion log; Markdown/HTML troubleshooting guides (TSGs) (p. 4) |
| Scope (country, system, domain) | Microsoft cloud services, 18 service teams (p. 4) |
| Period | Not reported |
| Sample size (N, unit) | 314 incidents, 112 unique guides, mean 2.8 incidents per guide; drawn from >30,000 incidents (Table I, p. 4) |
| Main method | Parse each guide into its native section tree; LLM writes a "problem abstraction" for each internal node; LLM extracts a per-guide entity knowledge graph; score = alpha * max node cosine + (1-alpha) * entity overlap (p. 5) |
| Evaluation (metric, baseline) | Top-1/3/5 accuracy vs the guide the engineer recorded. Baselines: text-only RAG, image-augmented RAG, RAPTOR, tree without KG (p. 4, 6). No train/test split; no training. |
| Main finding (one line, with number) | Tree + KG: 54.78% Top-1, 77.07% Top-3, 82.48% Top-5; +8.58 Top-1 points over text-only RAG; image captions cost -22.64 Top-5 points (p. 6-7) |

## Section-by-section notes

### Abstract
- Problem: on-call engineers (OCEs) find the right TSG by manual keyword search, and prior work says this search takes "a substantial fraction" of mitigation time (p. 1).
- Five retrieval strategies compared on 314 real incidents, 112 TSGs, 18 teams (p. 1).
- Tree + KG: 54.78% Top-1, 82.48% Top-5; +8.58 Top-1 over text-only RAG (p. 1).
- Two side findings: (1) keeping document structure beats flat chunking; (2) adding image captions hurts, -22.64 Top-5 points (p. 1).
- All names are generalised; no verbatim guide or incident text appears (p. 1 footnote).

### I. Introduction
- A TSG encodes, for a known failure class: symptoms, diagnostic queries, mitigation steps, escalation path (p. 1). This is very close to our blueprint fields (signal, decision rule, procedure).
- Three reasons retrieval is hard (p. 1-2):
  - **Vocabulary gap.** Guides are written in solution language ("run this query"), incidents in symptom language ("P95 latency elevated"). They share few words.
  - **Embedding dilution.** A long guide with many sub-problems gives one averaged vector that is "close to everything and decisive about nothing" (p. 2).
  - **Near-duplicate guides** written by different teams.
- Design commitment: "document structure is signal", and the right structure is the one the author wrote, not one built by clustering (p. 2).
- RQ1: native hierarchy vs flat chunks vs RAPTOR's built hierarchy. RQ2: does per-guide entity KG matching help, and where in the ranking. RQ3: do images help via VLM captions (p. 2).
- Contributions: the comparison, Tree + KG, a negative result on images, deployment advice (return 5, build KG offline, find near-duplicates) (p. 2).

### II. Background and Problem Setting
- A TSG is semi-structured Markdown/HTML: problem statement, symptom list, diagnostic steps (telemetry queries with expected outputs), mitigation, escalation. Headings are "the closest thing the corpus has to a schema" (p. 2).
- At incident time the OCE has title, severity, an auto summary, and a growing discussion log (p. 2).
- They argue Top-1 to Top-5 are the only metrics that matter because the engineer scans a few candidates. A wrong but plausible guide costs minutes, so a small honest list is better than one confident answer (p. 2).

### III. Related Work
- AIOps and LLM RCA (Ahmed et al. ICSE 2023, RCACopilot EuroSys 2024, Zhang et al. FSE 2024, Jin et al. 2023). They say these answer "what went wrong"; TSG Suggester answers the prior question "which existing procedure applies" (p. 2-3).
- Closest prior work: Jiang et al. ESEC/FSE 2020 (deep-learning TSG recommender) and Nissist (An et al. 2024, multi-agent copilot that executes TSG steps) (p. 3). Both are worth reading for our selector related work.
- Dense retrieval (DPR, Contriever, E5, BGE, ColBERT, BM25). They hold Sentence-BERT fixed across all methods to isolate representation from encoder (p. 3).
- Structure-aware retrieval: RAPTOR, late chunking, BookRAG. BookRAG reached the same "tree + per-document entity graph" recipe independently; they take that as support (p. 3).
- KG retrieval: GraphRAG, LightRAG, HippoRAG, G-Retriever, Think-on-Graph. These build one graph over the corpus. TSG Suggester builds one small graph per guide and never merges, because the guide is the retrieval unit and cross-guide edges would blur boundaries (p. 3).
- Multimodal: ColPali, M3DocRAG. Their image baseline is the simpler caption-and-inject pattern (p. 4).
- Evaluation: they use Top-k vs labels, and say judge-based evaluation is the better direction because the label is the guide used, not the best guide (p. 4).

### IV. Problem Formulation
- Input incident I = title, severity, auto summary, discussion log. Corpus T of n guides. Output: ranked list of k guides (p. 4).
- Acc@k = fraction of incidents whose ground-truth guide is in the top k, k in {1, 3, 5} (p. 4).
- Ground truth = guide recorded against the incident by the resolving engineer (p. 4).

### V. Methodology
- **Dataset (V-A, p. 4).** Telemetry query pulled >30,000 incidents. Filtered to incidents with a linked guide. Final: 112 guides, 314 "sampled" incidents, 18 teams, 2.8 incidents per guide on average (Table I). How the 314 were sampled from the filtered set is not said.
- **Baselines (V-B, p. 4).**
  - Text-only RAG: fixed-size chunks, Sentence-BERT, guide score = max chunk cosine. Chunk size not reported.
  - Image-augmented RAG: VLM captions injected into guide sections, then same pipeline. A controlled test of adding image text.
  - RAPTOR: recursive clustering + LLM summaries, retrieve across all levels.
- **Tree-Structured Retrieval (V-C, p. 4-5).** Guide parsed to JSON tree (sections = nodes). Images replaced with LLM text descriptions. Key step: for each internal node, an LLM reads all descendant content and writes a short problem description plus triggering conditions. This moves node embeddings into the "problem" region where incidents live. They call this "the single most important design decision" (p. 5).
- **Tree + KG (V-D, p. 5).** Four stages: (1) tree construction, (2) problem abstraction, (3) LLM extracts entities (services, error codes, tools) and typed relations (causes, mitigates, diagnosed_by), one JSON graph per guide, (4) at query time the incident is summarised by an LLM, its entities are extracted, and
  score(I,T) = alpha * max over nodes cos(e(I), e(n)) + (1 - alpha) * m(E_I, E_T), with m a normalised entity overlap (p. 5).
  - The max over nodes means a guide is judged by its best sub-problem, which fights dilution.
  - Embedding is robust to paraphrase; entity match is brittle but decisive when an exact error code appears in only one guide (p. 5).
  - **The value of alpha and how it was chosen are never reported.**
- **Visual pipeline (V-E, p. 5).** Extract images, caption with a VLM, inject. "Early experiments on synthetic data were encouraging" (p. 5).

### VI. Data Handling and Disclosure
- All processing inside the data's existing access boundary; no export (p. 6).
- LLM/VLM are frozen, inference-only, no training retention (p. 6).
- Only corpus-level aggregates are reported: no per-incident, per-team, or per-guide results (p. 6). This blocks any variance analysis.

### VII. Experimental Setup
- All five methods "evaluated on the same 314-incident dataset" (p. 6). (But see the arithmetic check in Weaknesses.)
- Sentence-BERT for all embeddings (model variant not named). One "frontier commercial LLM (GPT-4o class)" does abstraction, entity extraction, captioning, and incident summarisation (p. 6).
- They say they also analysed rank position of the correct guide, confusion between similar guides, and results by severity and guide length (p. 6). **None of these analyses is reported anywhere in the paper.**

### VIII. Results
- **VIII-A (RQ1, RQ2), p. 6-7.** Tree + KG best at all cutoffs. Top-1 +8.58 over text-only, +6.43 over tree without KG. Native structure alone: +2.15 over flat, about seven incidents, which they themselves call within sampling noise. Top-1 to Top-5 gap for Tree + KG is 27.70 points, so they recommend showing five.
- **VIII-B, p. 7.** RAPTOR (built hierarchy) is below flat RAG at every cutoff (37.66 Top-1, 72.08 Top-5). Explanation: summarisation merges siblings and throws away the exact error codes that separate similar guides. Caveat they state: Tree Structure is worse than text-only at Top-5 (75.68 vs 81.20); adding KG fixes this.
- **VIII-C (RQ3), p. 7.** Image-augmented RAG: 27.63 Top-1, 58.56 Top-5; -18.57 Top-1 and -22.64 Top-5 vs text-only. Three causes from their error analysis: generic captions ("a screenshot of a monitoring dashboard"), more dilution in already long guides, and captions that repeat the prose. They limit the claim to caption-and-inject, not native visual retrieval (p. 7).
- **VIII-D, p. 7.** The same representation can flag near-duplicate guides for consolidation. No numbers given.

### IX. Analysis
- IX-A (p. 7-8): Tree + KG fights flat RAG's dilution at three levels: structural split + max over nodes, problem abstraction (closes vocabulary gap), entity matching (discrete exact tokens cosine cannot express).
- IX-B (p. 8): "The mistake was assuming that information useful to a reader who has already found the guide is also useful for finding it." Images may still help downstream (guided execution, diagnosis).

### X. Discussion
- X-A (p. 8): return five candidates; Tree + KG as backbone because KG build is one-time offline per guide; use similarity to find near-duplicates.
- X-B Limitations (p. 8):
  - 314 incidents: 95% interval about ±5.5 points near 50% accuracy. The +2.15 structure gain is "suggestive rather than established".
  - The comparison is paired (same incidents), but they "did not retain per-incident outcomes" so they could not run a paired test.
  - Ground truth = guide used, not the best guide; a better suggestion is scored wrong.
  - Spurious LLM-extracted entities not quantified.
  - Simple entity overlap; relation types and paths unused.
  - One organisation only.
  - No per-team variance.
- X-C Future work (p. 8-9): merge per-guide graphs; graph-path similarity; judge-based evaluation; ColPali-style native visual retrieval; integrate with guide-execution agents such as Nissist. (Text says "Four directions" but lists five.)

### XI. Conclusion
- "Structural alignment beats semantic enrichment" (p. 9). Restates the numbers. Convergence with BookRAG is taken as evidence the recipe is general "and not an artifact of our corpus" (p. 9). That is a strong claim from one corpus.

## Tables and figures explained

- **Table I (p. 4).** >30,000 incidents pulled, 314 evaluated, 112 guides, 18 teams, 2.8 incidents per guide. Meaning: the evaluation is small and thin per guide. Many guides likely have only 1-2 incidents, so per-guide accuracy is not measurable (and is not reported).
- **Table II and Fig. 3 (p. 6), viewed as images.** Top-1 / Top-3 / Top-5 (%):
  - Tree + KG 54.78 / 77.07 / 82.48
  - Tree Structure 48.35 / 70.57 / 75.68
  - Text-Only RAG 46.20 / 70.40 / 81.20
  - RAPTOR 37.66 / 61.69 / 72.08
  - Image-Augmented RAG 27.63 / 50.45 / 58.56
  - What it means: with 112 guides, random Top-1 would be under 1%, so all methods are far above chance. Top-1 of 54.78% means the system is right first time on about 172 of 314 incidents. At Top-5 the best method (82.48) and plain text RAG (81.20) differ by 1.28 points, about 4 incidents. That is well inside their own ±5.5 band, so "leads at every cutoff" is not shown at Top-5. The clear wins are Top-1 and Top-3 (+6.67 over text-only at Top-3) and the large drop for image captions.
- **Fig. 4 (p. 7), viewed.** Top-1 delta vs text-only: Tree + KG +6.43 (on top of tree), Tree +2.15, RAPTOR -8.54, Image -18.57. The figure stacks the bars as increments, so the Tree + KG bar shows +6.43, not its total +8.58. Easy to misread.
- **Fig. 1 and Fig. 2 (p. 5), viewed.** Architecture. Offline: parser, native tree, LLM abstraction, Sentence-BERT node embeddings, LLM entity/relation extraction, per-guide KGs; VLM captioning drawn in amber with a dashed arrow into problem abstraction. Online: incident summary + entity extraction, embedding similarity, KG matching, score fusion, Top-k. Fig. 1 caption says captioning is not part of the final Tree + KG, but Stage 1 text and Fig. 2 ("images → text") say images are replaced by VLM descriptions. These conflict.
- **Fig. 5 (p. 8), viewed.** Conceptual only: flat chunks to averaged embedding to diluted signal, vs native nodes to abstractions to KG matching. No data.

## Key findings to cite (with page numbers)

- Tree + KG reaches 54.78% Top-1, 77.07% Top-3, 82.48% Top-5 on 314 incidents and 112 guides (p. 6, Table II).
- +8.58 Top-1 points over text-only RAG; +6.43 from the KG on top of the tree (p. 6).
- Native structure alone gives +2.15 Top-1, which the authors say is within sampling variation (p. 6, 8).
- RAPTOR's built hierarchy is below flat RAG at every cutoff: 37.66% Top-1 (p. 7).
- Image caption injection costs 22.64 Top-5 points and 18.57 Top-1 points vs text-only (p. 7).
- Top-1 to Top-5 gap is 27.70 points, so they recommend showing five candidates (p. 6, 8).
- 95% interval about ±5.5 points at this sample size (p. 8).

## Quotable sentences

> "document structure is signal, and that the right structure is the one the author already wrote rather than one imposed post hoc by clustering." (p. 2)

> "These systems answer what went wrong. TSG Suggester answers the complementary and logically prior question of which existing procedure applies" (p. 3)

> "The mistake was assuming that information useful to a reader who has already found the guide is also useful for finding it." (p. 8)

> "a system that recommends a better guide than the one used is scored as wrong." (p. 8)

> "we did not retain per-incident outcomes needed for a paired analysis." (p. 8)

## Methodology weaknesses and things glossed over

- **Baseline percentages do not fit 314 incidents.** I checked which denominators can produce each row's three printed percentages (to two decimals). Tree + KG fits 314 exactly (172, 242, 259 hits). The other rows do not: e.g. 46.20% of 314 is 145.07, and 145/314 = 46.18. Text-only fits N = 500, Tree Structure and Image-Augmented fit N = 333, RAPTOR fits N = 308 or 154. This suggests the baselines were run on different incident sets or sizes, which contradicts "the same 314-incident dataset" (p. 6) and "the identical incident set" (p. 8). My own arithmetic, not stated in the paper; worth a careful mention only.
- **No held-out split and an untuned-or-unreported alpha.** No training, but alpha (fusion weight), chunk size, and prompts are free choices. Nothing says how alpha was picked. If it was tuned on the same 314 incidents, the Tree + KG number is optimistic. Our frozen dev/test protocol is stronger on this point.
- **No repeats.** LLM abstraction, entity extraction, and incident summarisation are stochastic. One run only; no variance across runs.
- **No paired test.** They admit per-incident outcomes were not kept (p. 8). So the only significance argument is a rough binomial interval.
- **Top-5 claim is not supported.** 82.48 vs 81.20 is within noise.
- **Captions inconsistency.** The final method also turns images into VLM text in Stage 1 (p. 5), while the paper says captioning hurts and is not in the final method (Fig. 1 caption). It is unclear what Tree + KG actually used.
- **Promised analyses missing.** Rank position, confusion between similar guides, results by severity and guide length (p. 6) are announced but never shown.
- **Ground-truth quality.** The label is the guide an engineer linked. Incidents with no linked guide were dropped, so the test set is biased toward incidents that already have a findable guide. The "none of the guides applies" case is never tested.
- **Possible leakage via the discussion log.** The query includes the incident discussion log (p. 4). If engineers pasted guide names, links, or error codes from the guide into the log, entity matching gets an easy hit. Not discussed.
- **Sampling of 314 from >30,000 not described.** Nor the time period, nor whether incidents of one guide are near-copies of each other.
- **Cost and latency not measured.** "One-time offline cost" is argued, not measured. Online path still calls an LLM for summary and entity extraction per incident; latency is not reported.
- **Generality claim from one corpus** (p. 9), based on agreement with BookRAG.
- **Small text slip:** "Four directions follow" then five are listed (p. 8-9).
- **arXiv ID vs date:** ID 2609.x implies September 2026, but the stamp says 4 Aug 2026 (p. 1). To verify.

## Open questions the paper leaves

- How was alpha chosen, and how sensitive is accuracy to it? Our selector has its own free parameters; we can show a sensitivity check and freeze them on dev only.
- What happens when no guide applies (out-of-library incident)? Our wrong-blueprint and no-blueprint conditions answer a version of this for the downstream agent; the selector should also be tested with an abstain option.
- Does a correct guide actually lead to correct diagnosis or faster mitigation? They stop at retrieval. Our end-to-end evaluation (selector then agent) answers this for our setting.
- Run-to-run variance from LLM steps. We can report repeats.
- Would retrieval work from raw telemetry instead of human-written incident text? That is exactly our setting: the selector sees trace evidence, not a written symptom.

## How we can use it

- **Related-work sentence (draft):** "Guide recommendation has been studied for cloud incidents: TSG Suggester retrieves troubleshooting guides from incident text using native document structure and per-guide entity graphs, reaching 54.78% Top-1 and 82.48% Top-5 over 112 guides (Pan et al., 2026). Our selector solves the same choice problem, but from kernel-trace evidence rather than written incident descriptions, and we measure the effect of the chosen guide on the final diagnosis."
- **Method to borrow:**
  - Report Top-1/3/5 for the selector, and argue which k the agent can use (they argue k = 5 for a human; an agent could try several blueprints too).
  - "Problem abstraction": write each blueprint's entry in symptom language (what you see in the trace), not in procedure language. Our blueprint "signal" field already does this; we can state it as a design choice and maybe test selection with vs without it.
  - Per-guide entity matching = exact, discrete keys (error codes, syscall names, tracepoint names). For us: matching on specific kernel events or syscalls named in a blueprint's signal.
  - Near-duplicate detection between guides: check our 74 blueprints for pairs the selector confuses, and report a confusion matrix (they promise one but do not show it).
- **Compare with our results:** Their numbers are a rough reference point for "how hard is guide choice": about 55% Top-1 over 112 text guides. Our selector over 74 blueprints can be put next to that, with the caveat that inputs differ (incident text vs traces) and their baselines may not be on the same incident set.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not just retrieve the blueprint with RAG over the incident description?". This paper is the strongest text-retrieval baseline design to cite and possibly reimplement (text-only RAG, tree, tree + KG) over our blueprint files. A reviewer may also ask for Top-k and a paired significance test on the selector; this paper shows what happens when you do not keep per-item outcomes. PLAN.md ids: to fill by the main agent.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Real link, but only on the selector side. The paper is about choosing an expert procedure (TSG) for an incident, which is our blueprint-selection problem. It uses no metrics, logs, traces or kernel data as input; only human-written incident text (title, severity, summary, discussion). The guides themselves contain telemetry queries, but those are not executed. It does not diagnose; it only retrieves. Our work differs in three ways a reviewer should see: the selector's input is kernel-trace evidence, our "guide" (blueprint) comes with executable trace tools and a decision rule, and we evaluate the downstream diagnosis, not only whether the right guide was named.

## To verify

- arXiv ID 2609.35780 vs the "4 Aug 2026" stamp (p. 1); check the arXiv page and whether a venue version exists.
- Given/family split of "PavanUttej Ravva".
- Whether a later version fixes the baseline-denominator mismatch, reports alpha, or adds the promised confusion and stratified analyses.
- Follow-up reads: Jiang et al. ESEC/FSE 2020 (TSG recommendation) and Nissist (An et al., arXiv:2402.17531).

## Terms

- Troubleshooting guide (TSG): a team-written document that says, for one known failure type, its symptoms, how to confirm it, how to fix it, and who to escalate to.
- On-call engineer (OCE): the engineer paged to handle a live incident.
- Top-k accuracy: the share of cases where the correct answer is among the first k items the system returns.
- RAG (retrieval-augmented generation): finding relevant text chunks by similarity and giving them to a model; here only the retrieval part is used.
- Chunking: cutting a document into fixed-size pieces before embedding them.
- Embedding dilution: when a long text about many topics becomes one vector that is not close to any single topic.
- Sentence-BERT: a model that turns a sentence or paragraph into a fixed-size vector so texts can be compared by cosine similarity.
- Cosine similarity: a score of how close two vectors point in the same direction; used to compare text embeddings.
- RAPTOR: a retrieval method that builds a tree by clustering chunks and summarising each cluster with an LLM, level by level.
- Problem abstraction: an LLM-written restatement of a guide section as "what problem this solves and when it triggers", so it reads like an incident.
- Knowledge graph (KG): a set of named things (services, error codes, tools) and typed links between them (causes, mitigates).
- Entity overlap: a score of how many named things the incident and a guide share.
- Score fusion: combining two scores (here embedding and entity) with a weight alpha into one ranking score.
- VLM (vision-language model): a model that reads images and writes text about them, here used to caption screenshots.
- Caption-and-inject: turning each image into a text caption and pasting it into the document before indexing.
- ColPali: a retrieval method that embeds page images directly, without turning them into text first.
- Paired test: a significance test that compares two methods on the same items one by one, which has more power than comparing totals.
