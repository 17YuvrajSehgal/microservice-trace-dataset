# archive/

Kept-but-inactive material, moved here in the 2026-08-08 and 2026-12-10 repo clean-ups. **Nothing here is deleted** —
it's out of the active tree but intact and reversible (git tracked the moves as renames, so history
is preserved).

| Path | What | Why archived |
|---|---|---|
| `lmat/microservice/` | LMAT preprocessing/training/eval pipeline (NpzDataset, preprocess_*, train_sockshop, run_root_cause_eval, validate_*) | The JSS-paper (LMAT SockShop) modeling code. No current agentic/dataset work imports it. |
| `lmat/models/`, `lmat/dataset/` | Vendored model + dataset packages (from adaptive_tracer @405e49e) used *only* by `lmat/microservice/` | Vendored authoritative copies (see VENDORED.md in each); kept for the JSS revision. |
| `lmat/docs/` | LMAT/JSS docs: `lmat_inference_evaluation.md`, `end_to_end_lmat_experiment_reference.md`, `reviewer_comments.txt`, `review1-answer.md` | JSS review-era documents. |
| `progress-snapshots/` | Dated standalone progress/update files (`daily-update-2026-08-03`, `progress-01-08-2026`, `update-29-07-2026`, `todolist-31-07-2026`) | Superseded by the live `progress-notes/` daily log. |

| `old-tracks/` (10-12-2026) | `agentic-rca/` (the retired v1 agent harness; its leak audit now lives in `Blueprint/eval/`), `stratatrace/` (the loader + L1/L2/L3 kernel-table package; only agentic-rca, the old `blueprints/` scripts and Aug-Sep derivation jobs used it), `agent-first-mvp/`, `DOCS/` (JSS-era docs; the reading-papers library moved to `research-docs/papers/` on 10-12-2026), `pdf_proofs_of_injection/` (v1 Grafana proofs), `release/` (v1 release notes), `paper/` (August FSE draft), `img/`, `research-papers-md-files/` | Earlier tracks. Nothing active imports or reads them; links in the active docs point here. The reading-papers PDFs stay git-ignored at the new path (public repo). |
| `old-notes/` (10-12-2026) | 14 top-level notes from July-September (`RESULTS.md`, `DATASET_GUIDE.md`, `blueprint-idea.md`, `new_design.md`, `todolist.md`, `temp.md`, ...) | Point-in-time notes; `progress-notes/` is the live log. |
| `stratatrace-v1-release/` (10-12-2026) | The v1 release's README, `manifest.csv`, `CHECKSUMS.sha256` and `provenance/` (FREEZE-v1.md, coverage matrix, manifest) | Saved from the local `stratatrace-v1/` copy (13 GB, not in git) before it was removed; the rest of its docs were already in git. |

To bring anything back, `git mv archive/<...> <dest>`.
