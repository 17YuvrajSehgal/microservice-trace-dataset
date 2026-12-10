# 10-12-2026 decisions

## v4 batches 3 and 4 complete and on Trillium
- Batch 3: 84/84 runs (63 confirmed, 21 quiet). Batch 4: 100/100 (75 confirmed, 25 quiet). Every run passed the
  per-run gate (verdict, check_profile OK with no loss, injection.txt 3 snapshots, verification.png, kernel trace).
- inode_full/node fault r3 failed: the one-pass filler stopped at 511/512 (the program's temp file held the last
  inode at that instant) and the program kept reusing the one free inode. Filler now stays on during the fault
  (commit 0d90771); the other 14 fault runs were checked at 512/512 in their 30 s snapshot, so they stand. r3
  re-collected with the fix: confirmed 0 -> 40/s. Rejected runs kept in each batch's provenance (rejected_runs/).
- Moved VM -> Trillium directly (Trillium pulls with its restricted key ss_vm; forced command
  transfer/export_recipe.sh; /mnt/archive/runs symlinked to ~/archive/runs on the VMs). 12 archives, 41 GB, in
  /scratch/yuvraj17/stratatrace/v4/controlled/: run counts 84 and 100, every archive passes gzip -t.
- Both VMs stopped; their disks still hold the runs until the extract into dataset/runs + checksums is verified.

## Batches 3-4 added to dataset/runs (1079 runs, 79 problems)
- dataset/add_v4_batch.sh: stage, checksum, catalog rows (build_catalog), un-gzip kernel channels, move. 184 runs,
  0 checksum failures, 0 gz left; runs.py finds all 184. Provenance in dataset/provenance/v4-batch3|4.
- 10 new problems in problems.csv; none merged into an existing one. compound sits in H_kernel_host by its id.
- Gap found: the VM's SHA256SUMS lists do NOT cover kernel/ (16 lines, all small files). The kernel channels were
  still verified by gzip's CRC on unpacking and by gzip -t on the archives. Worth adding kernel/ to the runner's list.

## v3 kernel traces unpacked in dataset/runs (user request)
- 137 v3 runs were still gzipped (32 already unpacked for the agent tests): 435 GB -> ~3 TB, x6.8, 16 min on the
  login node (pilot 7 s per run; a SLURM job would bill a whole 192-core node for ~20 min of I/O). 0 failures.
- Every run in dataset/runs is now unpacked; the .tar.gz archives keep the packed form. Scratch 22/25 TiB.

## Blueprints 65-74 started (10 new problems)
- Numbers: 65 slow_device, 66 io_cap, 67 page_cache_stolen, 68 swap_thrash, 69 compound, 70 file_scan, 71 bad_port,
  72 wrong_dns, 73 inode_full, 74 writeback_throttle.
- First look (one C fault run each, 20 s before vs during) gave each fault's signal; bars set from the mechanism
  before testing. All 184 new runs cut once (bp65_74_cut.sbatch, 1 node, 1 min 15 s; 71 GB of slices).
- Data caveat: the injection snapshot (sudo, df, dmsetup, swapon, ip, tr) runs at injection+30 s = the start of the
  standard suspect slice, and in healthy runs too. Tools only consider processes alive in the baseline.
- Tool results on the 184 new runs (own fault runs found; healthy, reversed and other new runs that fired):
  | 74 dirty_throttle | 15/15 | 0 | 68 swap_rate | 3/3 (Go only) | 0 | 73 create_fail | 15/15 | 0 |
  | 71 conn_fail (wrong port) | 15/15 | 0 | 72 conn_fail (wrong address) | 15/15 | 0 |
- conn_fail changed twice after testing (in its header): IPv6-mapped addresses (Java) were read wrongly; non-blocking
  connects hide refusals (-115), so WRONG PORT uses the try rate - which then fired on compound (12), fixed by
  requiring that the host accepted under 10% of the tries for a local destination. A remote destination needs -111.
- Left: 65/66 (blk_wait: device time vs held before the device), 67 (test blueprint 4's mem_pressure first),
  69 (cap_check + conn_rate together), 70 (new_paths), then the sweep of all 1079 runs, then yaml/BLUEPRINT/RESULTS
  and a protocol section 9 entry (v1.2).

## Blueprints 65-74 finished; blueprints v1.2
- 1079-run sweep twice (30 min each, 1 node). First sweep's false alarms fixed at the mechanism, in-sample, in the
  headers: blk_wait counts blocked time only (rt_hog/CPU caps), new_paths ignores pseudo-files under any mount prefix
  (cadvisor's /rootfs/proc), conn_fail takes failed/hung connects as evidence alone. No bar changed.
- Final: own 15/15 for 65, 66, 67, 70, 71, 72, 73, 74; 68 3/3 (Go); 69 9/15. Other runs firing (of 1059): 0 for
  67, 68, 69, 71, 72, 73, 74; 65: 4 (Train Ticket's cloud disk really slower), 66: 9 (5 rt_hog: CPU starvation one
  step away), 70: 43 (a container monitor's scheduled walk). Stopped tuning there: more would fit these runs.
  The 66 and 70 limits are lookalikes in the blueprint text (mechanism only, no names, no numbers).
- 69: one cause hides the other - the CPU cap slows Java/Python churn below blueprint 45's bar. Kept 45's bar.
- Leak found and closed: injector helper paths (/dev/shm/v4_*) name the fault and reach the agent via openat;
  leakguard masks them (also for batches 1-2).
- v1.2 tagged: protocol section 9 lists everything since v1.1; batch-3/4 runs are development data for 65-74 and
  NOT the held-out set for 1-64 (not registered in section 8 before collection).
- Next: rca-studio re-sync (vendored blueprints), an agent pilot on 65-74 when the user approves the API spend.

## Repo clean-up (user request; session branch "repo-separation")
- Moved with git mv (history kept): 7 unused folders -> archive/old-tracks/ (agent-first-mvp, DOCS, pdf_proofs_of_injection,
  release, paper, img, research-papers-md-files); 14 stale top-level notes -> archive/old-notes/. Nothing active imports or
  reads them; links in CLAUDE.md, README.md, READING-ORDER.md, msr-research.md updated.
- .gitignore: the reading-papers DEFAULT-DENY rules moved with the folder - after the move 198 copyrighted PDFs/full texts
  showed as untracked (public repo). Fixed before anything was staged.
- Kept in place on purpose (user): stratatrace/ + agentic-rca/ (smoke_pilot runs agentic-rca's leak audit), blueprints/
  (its build_ctf_index.py builds the trace indexes), nier-2027/ (test_paging's data). Moving them changes frozen v1.2 files.
- Deleted local, untracked data (user): data-sample (one v2 run, in the Trillium dataset), bp_work (work output),
  results-download (its write-ups are in git, blueprints/docs/). stratatrace-v1 (13 GB, partial local v1 copy) NOT yet:
  v1 is not in dataset/runs, so it waits for a look at Trillium (needs the user's Duo login). Its unique small docs
  (README, manifest, checksums, provenance) are saved in archive/stratatrace-v1-release/.
- Update: the user deleted stratatrace-v1 (local partial v1 copy), research_notes/ and reports/ themselves. The v1 release
  docs that were not in git survive in archive/stratatrace-v1-release/. Left: the untracked kernel_events.txt.
- agentic-rca/ and stratatrace/ archived too (user): nothing current imports stratatrace (only agentic-rca, the old
  blueprints/ scripts and Aug-Sep derivation jobs, whose paths now point into the archive). The one live link -
  smoke_pilot's leak audit - moved to Blueprint/eval/audit_leakage.py (same file, import path fixed); protocol
  section 9 notes it.
- dataset-preparation/ (user): microservices-demo + train-ticket (submodules; .gitmodules updated by git mv),
  microservice-lttng-data-collection-scripts, train-ticket-collection-scripts, v4, transfer, fault_catalog.md,
  CAMPAIGN-ISSUES.md. dataset/ stays at the root (the finished catalog the tools read). Paths that were relative to a
  script kept working; repo-root ones fixed: v4/collect_batch.sh (VM), the Train Ticket scripts (STRATA_REPO now always
  the repo root), the TRACE_SCRIPTS_DIR comments, runs.csv recipe_path (+ build_catalog.py). Frozen blueprint files
  were not touched. VMs and Trillium pick up the new layout on their next git pull; run commands now start with
  dataset-preparation/ (e.g. dataset-preparation/v4/collect_batch.sh, repo/dataset-preparation/transfer/...).
- nier-2027/ and agentic-runs/ moved out of this repo by the user (separate studies). agentic-runs is a copy of the
  "OS Noise for Agentic AI" runs: 4706 of 4710 files byte-identical in C:/workplace/os-noise-for-agentic-ai, none
  missing; the 4 that differ are newer there or only link wording. Blueprint/agent/test_paging.py's real-trace case
  read nier-2027/ctf-index AND the deleted local data-sample run: it already skips when either is absent - 6/6 pass,
  so no frozen file changed. Removals committed (git history keeps both).
- blueprints/ (the phase-1 blueprint track) archived to archive/old-tracks/blueprints (user). What was still used moved
  to Blueprint/ or dataset/: build_ctf_index.py was already byte-identical in Blueprint/eval (index jobs + ctf_tool text
  repointed), cluster-bt21.sh -> Blueprint/eval/, DATASET-v2-INVENTORY.md -> dataset/. The demo's Q2 panel (q2_run_one,
  q2_judge + agentic-rca) now loads them from the archive - it had broken when agentic-rca was archived earlier today.
- dataset-preparation/ merged into dataset/ as dataset/preparation/ (user: one dataset folder). catalog/ and runs.py
  stayed put, so tools and cluster jobs that use them are unaffected; scripts re-checked by resolving their computed
  paths (Train Ticket root is now ../../..). Old top-level plans (msr-research, FINAL-PLAN, future, READING-ORDER) moved
  to DOCS/ next to the user's moves of meeting-notes/ and thesis/. The user's editor had rewritten links on those moves
  into lossy relative paths (dropping file names) in 20 files; undone, saved as a patch in the session scratchpad, and
  the links rewritten with full DOCS/ paths instead. kernel_events.txt and DOCS/presentation stay (user).

## Research Engine adopted (project "rcastudio")

- Engine files are in `research-docs/`. Our `DOCS/` would be the same folder on Windows.
- `progress-notes/` stays the daily log. The engine journal is in `research-docs/journal/`. The engine makes
  its journal folder append-only, and that would block this file. 14 key past decisions were copied there,
  with their original dates.
- No code moved. The repo itself is the artifact. Each paper, and the product, gets released later from its
  own folder (`artifact pack --path`). Moving code would break `runs.csv` paths, cluster scripts and `rca-studio`.
- Papers: `archive/old-tracks/DOCS/reading-papers` (222 PDFs registered, still ignored by git). New notes go in
  `research-docs/notes`. Tracked paper: `Blueprint/research-paper`.
- Open, not blocking: the venue (journals, FSE industry track, ICSE; not MSR), and which paper comes next.
- Shell commands that name engine paths are blocked by the engine's hook (even text in a heredoc). Use the
  engine CLI, or the Edit tool for our own files.

## Literature: every unique paper now has notes (150), and what the reading found in our own work

- 150 papers read into `research-docs/notes/` (index: `notes/INDEX.md`), 3 numbers per paper checked against the PDF.
  8 papers over 100 pages skipped (user choice); 71 duplicate PDF copies merged in the engine.
- Papers moved to `research-docs/papers/`. 7 publisher PDFs were pushed by mistake and then removed from git history
  (filter-branch + force-push, user approved); `research-docs/**/*.pdf` is now ignored.
- **Dataset label issue (Q-010, open):** `code_serial_awaits` is injected as a 40 ms busy-wait
  (`inject_defects.py` 335-339), i.e. an event-loop block, not true serialized awaits. Default: describe it as a
  blocking variant in the paper.
- **Known limits for the next blueprint version (v1.2 stays frozen, nothing changed):**
  - 21 dns_delay sees only `sendto` + `poll` (sendmsg/sendmmsg resolvers missed).
  - 14 deadlock misses self-deadlock and spin hangs; goroutine deadlocks are invisible to kernel traces.
  - 15 / 61 do not test whether the system stays bad after the trigger ends (metastability).
  - 1 svc_cpu_cap needs a tolerance: healthy runs show some CFS throttling.
  - 2 noisy_neighbor cannot see cache / memory-bandwidth interference with LTTng alone.
  - 4 svc_mem_cap: a memory cap can show as file-refault IO stalls in Java.
  - 11 "chained inversion" is Sha 1990's "transitive blocking" (rename or define).
  - 17 event_loop_block misses sync-file-call blocks and libuv worker-pool exhaustion.
  - 19 data_exfiltration could add a "new names" / read-then-send branch.
  - 20 needs a Linux source for the 40 ms delayed-ACK value.
  - `logtool.py` template accuracy is never measured.
- **Evaluation design points for PLAN.md:** fixed-threshold baseline per problem (triviality); BARO + NSigma +
  random floor; free-agent and tools-only arms (Free-to-Look, E4); no point-adjust or best-F1 thresholds; equal-length
  fault and baseline windows; check LTTng lost-event counts in disk-fault runs (trace on the same disk can lose events).

## Plan stage 2: task tree (research-docs/PLAN.md section 6, 24 tasks)

- **Missing collections first (Q-013).** Collect the 10 never-collected and 5 parked candidates (T0.1). The catalog
  showed 10 candidates listed as "left" in CANDIDATE-PROBLEMS.md were already collected in v4 on 10-12.
  Why: the problem list must be final before the blueprint library is frozen.
- **One final freeze, one held-out set.** Everything that changes blueprints or the agent comes before the freeze:
  compact format (T0.2), authoring agent (T0.3), self-evolution loop (T0.4), new blueprints (T0.5). Held-out runs
  (T0.6) come only after it. Why: two freezes would mean two held-out campaigns and two versions to report.
- **Model study (T5.3).** 3-4 LLMs (1-2 open-weight, 1-2 commercial); "equally well" = within 5 points by a paired
  equivalence test, fixed before the runs. Why: a result on one model is weak; open weights make it reproducible.
- **Partner feedback goes in this paper (Q-006, Q-014).** RQ8 AI-assisted authoring (AI draft committed unchanged,
  then the expert finishes it; compare draft vs expert vs none, and effort). RQ9 self-evolving blueprints (evolve on
  the first part of the held-out runs, test on the rest; gate vs no gate). Ground truth stands in for engineer review.
- **Competitors (Q-011).** T4.2 adapts 2-4 closest published methods (e.g. TAMO-style classifier, SOP agent).
- **Ciena may be named (Q-009, Q-012).** Never card names, ticket ids, internal names or trace data in git or paper.
- **Blueprint compartments (supervisor idea, Q-015).** Today's yaml already has six fixed groups in all 75
  blueprints; missing are fixed categories, a shared tool library (585 copies of 92 tools), structured links and
  a knowledge graph. Explainer for her: research-docs/docs/blueprint-structure.md. T0.2 waits for her answer.
- **Jira ticket mining (T0.0, Q-016).** Mine the partner's tickets for problems we have no blueprint for; at most
  10 go into the collection. NDA rule: local model only (laptop, else Nibi), no cloud LLM, nothing raw in git; only
  a reviewed table of generic problems and counts leaves the machine. Why capped: each new problem still needs
  reproduction, collection and a blueprint.
