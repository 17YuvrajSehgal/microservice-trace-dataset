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

## v4 batch 2 (17 families, 77 pairs): built, smoke-tested three times, collection started 07:23 UTC

- **Design:** 13 families share one service program per language (`v4/programs/svc`): a TCP server and its own client, about 400 requests/s; the fault is a word in the flag file or comes from outside. Four have their own programs: fsync_storm, crash_loop, gc_pause (Java, Go, Node), db_deadlock (PostgreSQL; C and Python clients). Predictions registered before the first collection run.
- **Language gaps, by design:** no zombies in Java and Node (their runtimes reap children); no thread leak in Node (worker threads are whole engines).
- **Final smoke: all 77 pairs confirmed** (third round for rt_hog, mem_cap, gc_pause).
- **Bugs of mine the smoke tests caught:**
  - the fd leak opened `/etc/hostname`, which this VM does not have (and Node crashed on it);
  - a backspace character had replaced `\b` in the check's pattern, so every program-stats check read "no data";
  - `calls_per_req` divided by successes, so the retry storm read 0;
  - the crash-loop worker read its configuration only at start;
  - Java's GC live set did not fit its heap twice (1 MB arrays are "humongous" in G1);
  - the default 1,024-file limit turned the fd leak into exhaustion after about 25 s; raised to 65,536.
- **Real findings (for the paper):**
  1. **The kernel's fair server** (Linux 7.0): normal tasks get 50 ms per second even beside a real-time task that never sleeps. A light program does not notice the hog. In the final smoke every language's CPU was exactly 0.05 cores under the hog. This also explains v3's `rt_hog` (no service moved).
  2. **Page cache stays charged to the cgroup that first read it,** so a memory limit on a later reader reclaims nothing. The run drops the cache first (host-wide, before tracing).
  3. **A large live set that does not change costs a GC nothing;** only a churning one causes pauses (Java 0.14 -> 7.6 ms, Node 0.6 -> 5.3 ms). Go's collector runs beside the program, so Go shows CPU (0.07 -> 0.18 cores), not pauses.
  4. **Retry amplification is exactly the retry count** when every attempt times out (calls per request 1.0 -> 4.0 in all languages).
- **Checks changed after the smoke tests** (written in each problem.sh): rt_hog (sampler CPU), mem_cap (limit = own memory + 32 MB; disk reads), gc_pause (Go on CPU), fd_leak (file limit).
- Batch 1 deleted from the VM (verified on Trillium). The batch-2 run list is `~/v4_manifest_batch2.csv`.
