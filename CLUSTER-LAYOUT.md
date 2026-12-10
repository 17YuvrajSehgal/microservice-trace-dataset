# Where things live on Trillium

Everything for this project sits under **`/scratch/yuvraj17/stratatrace/`**.
Before 2026-09-03 it was spread across the scratch root, mixed with four other projects.

```
/scratch/yuvraj17/stratatrace/
├── dataset/       **THE DATASET (v2 + v3 + v4), organised by problem since 30-11-2026.**
│   ├── README.md      layout, names, what one run holds (copy of dataset/README.md in git)
│   ├── catalog/       problems.csv (69) and runs.csv (895): one row per run, with its path
│   ├── runs/<category>/<problem>/<environment>/<run_id>/     875 runs, 9.4 TB
│   │                  each run holds its own load/ and metrics/ (no more siblings)
│   ├── reference/<environment>/<run_id>/   20 fault-free v2 "normal" runs
│   ├── provenance/    v4-batch1, v4-batch2, v2 Prometheus TSDB extracts
│   ├── archives/      the v2 runs as .tar.gz (844 GB) + the September README/INVENTORY
│   └── index/, index-v2/, index-staging/   per-run kernel event counts; files named by the
│                      NEW run ids (renamed 30-11-2026)
├── attic/         kept, not deleted, not part of the dataset
│   ├── superseded-20260917/     retired runs                        1.3 TB
│   ├── superseded-20261029-no-memcg/  16 retired Sock Shop memory runs (405 GB)
│   ├── superseded-20260915-issue17/  empty
│   └── v1-and-earlier/          l0, stratatrace-v1, agentic-runs    2.8 TB
├── repo/          the git clone
├── v4/controlled/ v4 (the controlled tier) archives, one .tar.gz per family, plus
│                 v4_provenance_batch<n> (each batch's logs and run list). Added 28-11-2026.
├── agentic-traces/ the agentic OS-noise runs from the laptop, kept apart from the dataset:
│   ├── agentic-runs/          1_svc_cpu_cap ... 4_io_cap, provenance (6.1 GB). NOT the same
│   │                          data as attic/v1-and-earlier/agentic-runs (v1 sockshop/trainticket)
│   └── agentic-runs-phase2/   runs, runs-rev, runs-oh, oh-smoke, osn-export(-rev) (271 GB)
├── data/          symlinks (ctf-index, l0, stratatrace-v1, agentic-runs), packs/, ctfcache/.
│                 data/stratatrace-v2, -v3, -v4 are GONE: their runs are in dataset/runs/
├── results/       one dir per experiment. The agent matrices are exactly two:
│                 q2-ss (Sock Shop) and q2-tt (Train Ticket), 360 scored cells each,
│                 with charts-ss/ charts-tt/ and the two RESULTS-*.md beside them.
│                 Superseded runs live in results/attic/ - read its README before
│                 using one. Everything else here (withwithout, blockio, flows, ...)
│                 is evidence for a blueprint, not an agent matrix.
├── tools/         bt21.sh, local-bt21/ (babeltrace 2.1.2), src/
├── scripts/       loose helper scripts from past sessions
├── slurm-logs/    job .out / .err / .log files
├── misc/, work/   leftovers
```

**Re-organised again 30-11-2026: by problem, not by version.** Find runs with
`python3 dataset/runs.py dirs <problem> [--env sockshop]` or `runs.py path <run id or old run
name>`; never build a path by hand. The move plan and log (`plan.tsv`, `moved.tsv`) are in
`work/catalog/`. Old run names are kept in `runs.csv/old_path`. The kernel traces are still
gzipped: copy a run's `kernel/` to a work dir and `gzip -d` it before slicing (as v3bp did).

The September history below is kept for the record.

Reorganised 21 Sept 2026 by `transfer/organize_dataset.sh`. Before that the dataset was in
three unrelated-looking places - `data/stratatrace-v2`, `v2/` (four subdirectories) and
`data/ctf-index` - with the retired runs and 2.8 TB of v1 material beside them and nothing
saying which was current.

Nothing was deleted. Every move was a rename inside /scratch, and the old paths
(`data/stratatrace-v2`, `data/ctf-index`, `data/l0`, `data/stratatrace-v1`,
`data/agentic-runs`) are symlinks, so anything still pointing at them works.

Run `transfer/make_inventory.py` after adding or retiring runs. It rewrites README.md and
INVENTORY.csv from the runs on disk, so the counts cannot drift.

v2 and v1 must never share a root: v2 reuses every v1 recipe name, so one release's archives
would overwrite the other's with no way to tell them apart. That is why v1 sits in `attic/`
rather than beside the v2 runs.

## Retention

`/scratch` is safe for this data for **at least a year** (confirmed 2026-09-06). No need to chase
`/project` quota for the v2 release - which is just as well, since `/project` has ~705 GB free
against a 1024 GB quota and could not hold v2's 779 GB alongside what is already there.

Space as of the v2 push: **4.8 TB of 25 TB**, and **~1.0M files of 10M**. The per-recipe tarball
design is why the file count barely moved - v2 is 831,416 source files stored as **51 archives**.

## Not ours — do not move or delete

Other projects share this scratch space:

`logs`, `final_logs`, `window_shards`, `improved_window_shards`, `enriched_parquet`,
`local`, `JiraAndLogs_scratch`, `RL-StockPrediction-PPO`, `SyntheticLogGeneration`,
`SyntheticLogGeneration_runs`, `stock_trading_logs`, `bakkuScratch`, `neo4j-v3`,
`apptainer`, `ondemand`, `hf_cache`

Two more stay at the root on purpose:

| Path | Why it did not move |
|---|---|
| `adaptive_tracing_scratch/` | older project, and a benchmark still reads traces from it |
| `release/` | June 2026 dataset release, older work |
| `.venv-rca/` | a Python venv bakes in absolute paths and breaks if moved |

## Two traps worth remembering

**1. `allpacks` is 86 symlinks**, not files. They point into `specificity/packs/` and
`evidence_packs*/`. Move those targets and every link dangles. The reorg script relinked
them; any future move must too.

**2. `tools/bt21.sh` lives only on the cluster, not in git.** So when paths changed, its
contents did not follow, and it silently fell back to the system **babeltrace 2.0.4** —
which cannot read our CTF 2 traces at all. The copy in git is
`Blueprint/eval/cluster-bt21.sh`; copy it over the live one after any move, then check:

```bash
/scratch/yuvraj17/stratatrace/tools/bt21.sh --version   # must say 2.1.2 "Brossard"
```

## Reading a trace

`kernel/kernel/` in each L0 run holds **gzipped** streams that babeltrace cannot read.
Use `ctf/`, the expanded copy (~14 GB per run, not the 2.2 GB the compressed dir reports).

```bash
TZ=UTC tools/bt21.sh data/l0/sockshop/<run>/ctf --begin HH:MM:SS --end HH:MM:SS
```

`TZ=UTC` is required. babeltrace prints *and reads* `--begin/--end` in the local zone, and
these traces were written in UTC. Without it the window silently matches nothing.
