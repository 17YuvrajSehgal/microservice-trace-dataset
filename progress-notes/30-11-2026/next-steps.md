# Next steps (30-11-2026)

The sweep `Blueprint/latency/sweeps/tools33_64_sweep.sbatch` (31 tools, blueprints 33-64, on all
895 runs) was submitted on Trillium with a 4 h limit. It is resumable: if it does not finish,
resubmit the same script and finished runs are skipped. Output: `work/sweep_tools33_64/out/`.

## After the sweep (tasks 2 and 3)

- [ ] **1. Read the results.** One table: per tool, fires on its own problem / on every other one.
      Check each false alarm against `CAMPAIGN-ISSUES.md` caveats and the 2 runs with lost events
      (`anomaly_mem` SS r1, `anomaly_disk` TT r4) before blaming the tool.
- [ ] **2. Fix the tools that fire wrongly.** Each change in the tool's header with its reason;
      re-test on the saved outputs, or re-run only that tool on the affected runs (login node).
      A real overlap is a result: write it as a lookalike in both blueprints.
      Known candidate from the pilot: `hand_off.py` (64) fires on fsync_storm Go.
- [ ] **3. Finish blueprints 57-64.** `blueprint.yaml`, rendered `BLUEPRINT.md`, `RESULTS.md`
      with per-run numbers, the shared helper scripts copied in; `bp_check` with 0 warnings.
      Add to the `fault_catalog.md` section 7 amendment log: listen_overflow never overflowed
      (connections wait in the accept queue instead); v4 `mem_cap` found by blueprint 4 unchanged.
- [ ] **4. Write down how the old blueprints did on v4 (task 1).** For the 14 problems v4 shares
      with v2/v3: which tools work unchanged across C, Go, Java, Python, Node, and which miss.
      Fix the misses as in step 2.
- [ ] **5. Docs and catalog.** Fill the `caveats` column of `dataset/catalog/runs.csv`; mark v4
      coverage in `Blueprint/latency/CANDIDATE-PROBLEMS.md`; progress notes; commit and push.
- [ ] Run rca-studio's sync script so its vendored `extract_slice.sh` copies get the midnight fix.
- [ ] Delete `work/sweep_pilot*` on Trillium when the sweep results are read.

## Later (user's choice)

- [ ] Run the agent on blueprints 57-64 (GPU job on Nibi: show LevelFS and ask first).
- [ ] v4 batch 3: timer jitter, swap thrash, slow device, read errors, writeback throttle, ...
- [ ] Unpack v3 traces (about 5 TB) after freeing scratch space (attic/ holds 4.1 TB).
- [ ] Open decisions: issue 28 (MongoDB growth), the two files committed by mistake,
      subtle runs for v3, Train Ticket v3.
