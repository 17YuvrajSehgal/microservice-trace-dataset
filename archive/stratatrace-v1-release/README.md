# StrataTrace

Recordings of a microservice system being deliberately broken, with the answer
included. Four kinds of observability data, all recorded at the same time on one
clock: **metrics, logs, distributed traces, and Linux kernel traces**.

Built to test whether automated tools — including AI agents — can find the root
cause of a failure, and how much data they actually need to do it.

**New here? Read `UNDERSTANDING-DATASET.md` first.** It explains every file in a
run and how it was produced.

---

## What is in the box

Two applications, broken 12 different ways, recorded 3 times each.

| | |
|---|---|
| **Sock Shop** | small online shop, 14 containers, one database per service |
| **Train Ticket** | large booking system, ~40 Java services, all sharing one database |

Every recording is 4 minutes: 1 minute healthy, 2 minutes broken, 1 minute
recovering. The healthy minute is the reference — almost nothing in this data
means anything without comparing against it.

## Pick your download

**Just exploring, or on a normal internet connection → start here.**

| | Size | What you get |
|---|---|---|
| `stratatrace-lite.tar.gz` | ~1 GB | Every run, but only the small files: the answer, the verification, metrics, load results, and all three kernel summary levels. No raw traces or logs. |

**Working with one kind of failure → download just that archive.**

| | Size | What you get |
|---|---|---|
| `sockshop/<fault>.tar.gz` | 2–21 GB | Everything for those runs, including raw traces, logs and the raw kernel recording |
| `trainticket/<fault>.tar.gz` | 10–25 GB | Same |

See `sockshop/README.md` and `trainticket/README.md` for the list of fault types.

`manifest.csv` lists every run in the dataset with its label, target, timing and
which files it has — read that first if you want to choose programmatically.

**Known gap:** `verification.png` (the impact plot) was only generated for Sock Shop
runs. Train Ticket runs still carry the full machine check in `verification.json`,
which is the thing that actually decides whether a run counts — the picture is only a
convenience, and the numbers behind it are in that run's `metrics/` folder if you want
to draw it yourself. The `has_verif_png` column in `manifest.csv` tells you which runs
have it.

## What one run folder looks like

Every run folder is **self-contained**. Nothing you need lives somewhere else.

```
anomaly_cpu_aggressive_steady_r1/
├── RUN-INFO.txt         start here - what was broken, when, and what is in the folder
├── ground_truth.json    the answer: what we broke, where, exactly when
├── verification.json    machine check that the fault really fired
├── verification.png     the same check as a picture (Sock Shop runs only)
├── metrics/             Prometheus metrics
├── load.csv             per-request results from the load generator
├── logs/                application logs, one file per container
├── otlp/                distributed traces (spans)
├── kernel/              RAW kernel recording  (L0, binary, needs babeltrace2)
├── ust/                 spans copied into the kernel recording (clock bridge)
├── kernel_l1.parquet    L1 - kernel numbers, per service per second
├── kernel_l2.jsonl      L2 - what each service was WAITING for
├── kernel_l3.jsonl      L3 - plain-English summaries
└── meta/                clock anchors + container-to-process map
```

## Using the answers fairly

`ground_truth.json` and `verification.*` contain the answer. If you are testing a
method, keep them away from it and use them only for scoring.

Be careful with names too. Some containers are called things like
`anomaly-cpu-stress` — that name alone gives the fault away. Rename or mask such
identifiers before showing telemetry to a model, or your scores will be
flattering and wrong. We learned this the hard way.

## Rebuilding the kernel summaries yourself

L1, L2 and L3 are all derived from the raw recording in `kernel/` by fixed
scripts — no AI, no manual steps, so you get the same output every time.

```bash
python3 tools/stratatrace/derive_kernel_l1.py <run_dir>   # raw -> numbers
python3 tools/stratatrace/derive_kernel_l2.py <run_dir>   # raw -> waiting time
python3 tools/stratatrace/derive_kernel_l3.py <run_dir>   # numbers -> sentences
```

L1 and L2 read the raw recording and need **babeltrace2 2.1 or newer**. L3 only
reads L1, so it runs anywhere.

## Checking your download

```bash
sha256sum -c sockshop/anomaly_cpu.tar.gz.sha256
```

## Layout

```
.
├── README.md                     this file
├── UNDERSTANDING-DATASET.md      what every file means, and how it was made
├── DATASET_GUIDE.md              the long technical guide (how it was collected, why)
├── manifest.csv                  every run, one row
├── fault_catalog.md              what we predicted before running anything
├── provenance/                   coverage matrix, freeze record, original manifest
├── stratatrace-lite.tar.gz       small-files-only bundle of the whole dataset
├── tools/stratatrace/            the derivation scripts and the loader
├── sockshop/     README.md + one .tar.gz per fault type (+ .sha256)
└── trainticket/  README.md + one .tar.gz per fault type (+ .sha256)
```
