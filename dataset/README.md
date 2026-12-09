# StrataTrace dataset

1079 runs of 79 performance and reliability problems, each traced in up to five modalities
(kernel trace, user-space trace, spans, logs, metrics). Organised by **problem**, not by when
it was collected.

## Layout

```
dataset/
  catalog/problems.csv      one row per problem (79)
  catalog/runs.csv          one row per run (1079): where it is, how it was collected, its verdict
  runs/<category>/<problem>/<environment>/<run_id>/     1059 fault and healthy runs
  reference/<environment>/<run_id>/                     20 fault-free runs (v2 "normal")
  provenance/<campaign>/    batch manifests, collection logs, Prometheus TSDBs
  archives/                 the v2 release as .tar.gz (September 2026) and its old README
  index*/                   per-run kernel event-count tables used by the blueprint agent
```

On Trillium the root is `/scratch/yuvraj17/stratatrace/dataset`. The catalog in git
(`dataset/catalog/`) is the authoritative copy.

**Environments:** `sockshop` and `trainticket` (microservice apps, Docker) and `controlled`
(small programs in C, Go, Java, Python and Node on the host; the language is in the run id).

**Categories:** `A_cpu_sched`, `B_memory`, `C_disk_fs`, `D_network`, `E_dependency`, `F_code`,
`G_security`, `H_kernel_host`.

## Kernel trace form

v2 and v4 runs hold their kernel traces **unpacked** (babeltrace reads them directly; v4 unpacked
30-11-2026, 548 GB). v3 runs are still **gzipped** (`channel*.gz`, about 0.8 TB; about 5 TB
unpacked): copy a run's `kernel/` to a work folder and `gzip -d` it before slicing. The
`.tar.gz` archives keep the gzipped form for all three.

## Names

- A problem keeps the name of the recipe that first collected it (`anomaly_cpu`,
  `code_fd_leak`, `svc_cpu_cap`). `problems.csv/old_names` lists every recipe behind it.
- A run id is `<recipe>__<environment>__<setting>__<mode>__r<n>`. `<recipe>` is the script
  that collected this run, so `fd_leak__controlled-go__default__fault__r1` (v4 program) and
  `code_fd_leak__sockshop__aggressive-steady__fault__r1` (v3 recipe) sit under one problem and
  stay told apart.
- `setting`: `aggressive|subtle` + `steady|burst` load for the apps, `default` for controlled,
  `proof` for one v2 recipe re-check run. `mode`: `fault`, `healthy` (controlled twin with
  nothing switched on), `normal` (v2 fault-free reference).

## What is in a run

| file | sockshop / trainticket | controlled |
|---|---|---|
| `kernel/` | LTTng kernel trace (CTF) | same profile |
| `ust/` | LTTng user-space trace (span relay) | - |
| `otlp/` | spans | - |
| `logs/` | container logs | the program's per-second stats lines |
| `metrics/` or `metrics.csv` | Prometheus export | `/proc` sampler, one row per second |
| `load/` | load generator CSV and log | - |
| `ground_truth.json` | fault, target, injection window | same, plus language and pid |
| `verification.json` | did the fault move its pre-registered metric | same, on the program's KPI |

## Finding runs in code

```
python3 dataset/runs.py dirs svc_cpu_cap --env sockshop          # folders of a problem
python3 dataset/runs.py path anomaly_cpu_aggressive_steady_r1    # old run names still resolve
```

`runs.csv/old_path` keeps each run's folder before 30-11-2026, so earlier results that name a
run the old way can be traced to it. The move plan and log are in
`/scratch/yuvraj17/stratatrace/work/catalog/` (`plan.tsv`, `moved.tsv`; read backwards to undo).

## Rebuilding the catalog

`build_catalog.py` reads the runs and writes `runs.csv` (read-only). It was written for the
old folder layout and kept as the record of how the catalog was made.
