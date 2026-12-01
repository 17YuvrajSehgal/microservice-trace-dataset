# 30-11-2026 decisions

## v4 batch 2 collected and on Trillium

- 308 runs, 17 families, 02:57 UTC. Every fault run confirmed (231), every healthy twin quiet
  (77). No pair skipped; batch 1's weak pair (Go cpu_starvation) has no counterpart here.
- On Trillium beside batch 1: archives in `v4/controlled/`, runs in
  `data/stratatrace-v4/controlled/` (422 runs in all), provenance in `v4_provenance_batch2`.
  Deleted on the VM (44 GB); the VM is stopped.
- Checksum lists: batch 2's lists named `SHA256SUMS.tmp` (the runner's temp file sat in the run
  folder while `find` ran), and re-extracting batch 1 brought back its self-listing lists. Fixed
  on Trillium by deleting that one line in all 422 lists; every other file then checked OK. The
  archives still carry the bad line, so **a fresh extract needs the same `sed`**. Runner fixed
  (temp file outside the folder), commit cc4bd91.

## Dataset re-organisation: by problem, not by version (steps 1-2)

- Layout `dataset/runs/<category>/<problem>/<environment>/<run_id>/`, plus `reference/` (v2
  normal runs) and `provenance/`. The version (v2/v3/v4 batch) becomes the `campaign` column of
  `dataset/catalog/runs.csv`. Why: readers ask "all deadlock runs", and problem-first puts each
  problem's Sock Shop, Train Ticket and controlled runs side by side (the robustness story).
- **User: keep the recipe names** (no renames like anomaly_cpu -> host_cpu_saturation), so the
  name says which script collected a run. A problem collected by several scripts takes the oldest
  name (v4 fd_leak sits under `code_fd_leak`); every run id starts with its own recipe name.
- Splits: v2 `svc_mem_cap` (kill-and-restart loop) and v4 `mem_cap` (page-cache reclaim) are two
  problems. `code_lock_contended` stays apart from `code_lock_across_io`: not load-only, the v3
  runs also had a 5 ms catalogue-db delay for the whole run (meta/load_setup.txt). `dns_delay`
  and `dns_delay_jvm` stay apart (different resolvers). Result: 69 problems, 895 runs, 9.45 TB.
- v2 is **304** runs (open question closed): the 170th Sock Shop run is `proof_n_plus_one_r1`.
- Dry run on Trillium: 2,227 moves (895 runs, their load/metrics siblings moved inside each run,
  4 provenance dirs), same filesystem, 0 problems, 0 entries left behind. Only
  `_superseded_no_memcg_20261029` (retired) stays out. Nothing moved yet.

## Dataset re-organisation done (steps 3-4)

- Moved on Trillium: 2,227 of 2,227 moves, 0 failed. `dataset/runs/` 875 runs +
  `reference/` 20 = 895; every catalog path exists. Undo = `work/catalog/moved.tsv` backwards.
- Found during the move: `data/stratatrace-v2` was a symlink into the September `dataset/runs/`,
  so `dataset/` already held the v2 archives, the CTF indexes and an old README. Kept: archives
  and indexes in place, old README/INVENTORY into `archives/`, the 16 retired no-memcg runs
  (405 GB) to `attic/superseded-20261029-no-memcg/`, the stale symlink removed.
- Index files renamed to the new run ids (538, none unknown), so tools that key the index by a
  run folder's name still match.
- Tools find runs through `dataset/runs.py` (catalog), not folder layouts: selectors, eval,
  index manifest, gather, q2_rescore_where, v2_tasks, verification. Old run names still
  resolve (results from before today name runs the old way).
- Proof it works: blueprint 47's `fd_growth.py`, unchanged, on the new paths: Sock Shop
  code_fd_leak r1 leak (3.6/s), controlled Go fd_leak r1 leak (40/s, the designed rate),
  the Go healthy twin no alarm. First sign a v3 blueprint carries to v4 unchanged.
- Not ported (one-off work scripts in `work/*/` on Trillium, e.g. anom_check, pi_check): they
  name the old paths and will fail if re-run; port when needed.

## v4 traces unpacked in place; v3 left gzipped

- All 422 v4 runs' kernel traces unpacked in the working copy (548 GB; 0 .gz left), so tools read
  them directly. The archives keep the gzipped form.
- v3 NOT unpacked: about 5 TB would leave under 1 TB free on scratch (19/25 TiB used). The sweep
  job unpacks each v3 run to a temporary copy instead. Unpack v3 only after freeing space
  (attic/ holds 4.1 TB of retired material; deleting it is the user's call).

## v4-only blueprints 57-64: tools and own-family test

- Tools: sync_rate (57), io_freeze (58), accept_backlog (59), crash_restarts (60), gave_up (61),
  gc_work (62), db_waits (63), hand_off (64). Own runs: 107 of 117 fault runs found, 0 healthy
  twins and 0 reversed runs fired. Limits: Node for 59 (its accept loop never meets an empty
  queue, before or after), Go and Node for 64 (no thread-to-thread hand-off to see).
- accept_backlog changed once after the test (baseline bar 0.3 -> 0.1 + a rate guard): the
  baseline queue was empty in only 20-22% of calls; 0/15 -> 12/15.
- mem_cap (v4) needs no new blueprint: blueprint 4's mem_pressure.py finds it unchanged.
- Prediction findings for the fault_catalog amendment log: listen_overflow never overflowed (no
  SYN resent; 4 clients never fill a backlog of 8) - connections wait in the accept queue instead.
- Slicer bug fixed in all 62 copies of extract_slice.sh: a slice after midnight was moved to the
  trace's start date and came back empty. rca-studio's vendored copies need its sync script.
- Sweep job `Blueprint/latency/sweeps/tools33_64_sweep.sbatch` (31 tools, 895 runs) piloted and
  passed `--test-only`; NOT submitted yet (waiting for the user). The pilot already shows one
  false alarm: hand_off (64) fires on fsync_storm Go (the writer stuck in fdatasync stops waking a
  helper thread).
