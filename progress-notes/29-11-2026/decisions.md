# 29-11-2026 decisions

## v4 batch 1 is on Trillium (not a pilot: real data)

- **114 runs** in `/scratch/yuvraj17/stratatrace/data/stratatrace-v4/controlled/<family>/`, archives in `/scratch/yuvraj17/stratatrace/v4/controlled/`, provenance (run list, batch log, every run's log, tool versions) in `v4_provenance_batch1/`. All archives pass gzip; all 114 runs pass their checksums. The VM shut itself down.
- **Verdicts:** every fault run confirmed and every healthy twin quiet, except CPU starvation:

| family | fault confirmed | fault unconfirmed | healthy quiet |
|---|---|---|---|
| deadlock | 15 | 0 | 5 |
| lock_contention | 15 | 0 | 5 |
| priority_inversion | 9 | 0 | 3 |
| cpu_starvation | 12 | 5 | 5 |
| slow_consumer | 15 | 0 | 5 |
| io_stall | 15 | 0 | 5 |

- **CPU starvation in Go: 4 of 4 runs had little effect** (wake-up lateness p99 1.05 ms -> 1.3-1.75 ms; C, Java and Node go from about 0.1 to 5-6 ms). Go's baseline is already about 1 ms late (its timers). Why the hogs barely delay it is NOT checked. Python had 1 of 4 runs with no effect. The recipe was not changed; the weak runs are kept with the label "unconfirmed" and are useful as faults with no visible effect.
- **Two cosmetic flaws in my v4 runner, fixed (924d6a7):** each run's SHA256SUMS listed itself (hashed while empty), and the archive check counted v4 runs as ERR (it looks for a v3 file). The self line was removed from the 114 extracted runs and all re-checked clean; the archives keep the old SHA256SUMS (one harmless extra line).
- **Agentic runs moved to Trillium** (`agentic-traces/`), the laptop copies deleted after matching file count and bytes (phase2: 617,442 files, 290,629,348,170 bytes). The laptop keeps the 4 MB of git-tracked notes in `agentic-runs/`.
