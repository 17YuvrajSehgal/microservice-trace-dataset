# CLAUDE.md

## What this repo is

**StrataTrace**: a four-modality observability dataset (metrics, logs,
distributed traces, **kernel traces**) collected from Sock Shop under
labeled fault injections, plus a per-task modality-ablation study (RCA,
anomaly detection, incident explanation, repair). Target: **MSR 2027** —
Data & Tool Showcase (abstract **Nov 5, 2026**, paper Nov 10) + a study
paper. The full research plan is `DOCS/msr-research.md`; the pre-registered
fault→modality predictions are `dataset/preparation/fault_catalog.md`.

## How to write (required)

**Use simple, plain English. Keep it short.** No complicated words, no long
walls of text. Short sentences, one idea each. Answer first, then a few
supporting points. Prefer bullets and small tables over paragraphs. This
applies to chat replies AND to any document/report written for the user.

## Session habits (required, every session)

1. **Log research/method decisions** (with the *why*, selectively — not an
   activity log) in `progress-notes/DD-MM-YYYY/decisions.md` (day-first
   date; create the folder per day). Update `next-steps.md` at session end.
2. **Read the latest `progress-notes/` day first** to pick up state; this
   file only summarizes.
3. Commit and push at natural milestones (user expects work on GitHub).
4. `dataset/preparation/fault_catalog.md` predictions are pre-registered: after the Phase-2
   campaign starts they may only change via its §7 Amendment log — never
   edit the predictions in place.

## Current state (as of 2026-07-28)

- **PHASE 0 GATE PASSED** on the GCP VM `stratatrace-collector` (us-east1-b):
  all six modalities time-aligned on a real run (trace/logs/load/metrics/
  kernel 2.3M events/clocks 0.001 ms drift). Evidence + full debug log in
  `progress-notes/28-07-2026/`. Phase-2 collection is unblocked.
- **Fresh-VM fast path** (do NOT rediscover this session's bugs): after
  `git clone --recursive`, run `dataset/preparation/microservice-lttng-data-collection-scripts/
  vm_bootstrap.sh` (installs LTTng/Docker, builds the 2 images, brings up the
  7-file stack, health-checks) then `run_gate.sh gate01` (one-command
  collect+load+metrics+audit; expect six OK). Gotchas + fixes are in
  `dataset/preparation/microservice-lttng-data-collection-scripts/TROUBLESHOOTING.md`.
- The VM is currently STOPPED (disk persists). Restart:
  `gcloud compute instances start stratatrace-collector --zone=us-east1-d`.
  (Relocated b→d on 2026-07-28 when us-east1-b ran out of n2 capacity;
  recreated from a boot-disk snapshot, same name/machine type, data intact.)
- This session drove the VM directly via `gcloud compute ssh --command`; a
  separate on-VM Claude session is optional, not required.
- Tier-1 instrumented services live on fork branches
  (`17YuvrajSehgal/front-end@otel-instrumentation`,
  `17YuvrajSehgal/catalogue@otel-instrumentation`); built locally, verified
  emitting OTLP server spans. Build commands are in the overlay headers.
- 7 fault recipes in `dataset/preparation/microservice-lttng-data-collection-scripts/faults/`,
  mechanically verified; VM still owes intensity calibration
  (especially noisy_neighbor's "KPIs barely move" property), the F12
  per-container netem recipe, and `verify_injection.py` automation.
- The LMAT/JSS modeling stack (`microservice/` + vendored `models/`, `dataset/`) was
  **archived to `archive/lmat/` on 2026-08-08** (repo reorg) — no current agentic/dataset
  code imports it; kept intact + reversible for the JSS revision. The vendored copies
  (from adaptive_tracer @405e49e) remain the authoritative ones (VENDORED.md in each).

## Key technical facts (hard-won; do not rediscover)

- `dataset/preparation/microservices-demo/` is a **git submodule** of the pinned fork (upstream
  is frozen/deprecated). Clone with `--recursive`. Never edit it in place;
  service changes go via fork branches + the compose overlays.
- **Deployment = 7 compose `-f` files, order matters.** The full command
  with correct ordering is in the header of
  `dataset/preparation/microservice-lttng-data-collection-scripts/docker-compose.toxiproxy.yml`.
  `TRACE_SCRIPTS_DIR` (abs path to `dataset/preparation/microservice-lttng-data-collection-scripts`)
  MUST be exported — compose resolves relative bind mounts against the
  project dir, not the override file's dir.
- Java agents dual-export spans: `otlp` → collector → `otlp-out/spans.jsonl`
  (the dataset's trace modality) AND `logging` → docker logs → the
  otel-to-lttng.py UST relay (cross-layer clock bridge). Both must stay.
- **Toxiproxy sits permanently in the catalogue→catalogue-db path** (fault
  toggling must be restart-free); normal runs include it too. See the
  methodological note in docker-compose.toxiproxy.yml.
- `collect_trace.sh` needs sudo for the kernel LTTng session; it also
  captures per-run logs, slices the OTLP file by byte offset, and records
  (realtime, monotonic, boottime) clock anchors in every meta snapshot.
- Fault recipes write ground truth to `$FAULT_STATE_DIR`
  (default `~/fault-state`). Their docker-update restore paths work around
  real API traps (`--cpus=0` and `-m 0` are silent no-ops; memory limits
  cannot be cleared — details `faults/README.md` and progress-notes
  27-07-2026 §10). Verify restores against `/sys/fs/cgroup/*`, not
  `docker inspect`.
- Instrumented catalogue must run with `command: /app -port=80` (stock
  port); the fork Dockerfile's default is 8080 — overlays pin this.
- Node front-end: instrumentation activates via `NODE_OPTIONS`;
  `OTEL_NODE_RESOURCE_DETECTORS` is pinned (cloud detectors probe metadata
  endpoints and pollute traces off-cloud; keep the same list on GCP for
  span-stream consistency).

## Map

| Path | What |
|---|---|
| `DOCS/READING-ORDER.md` | **Which docs to read and in what order** — ~120 markdown files exist and not all are current. Names the duplicates, the superseded ones, and what to skip |
| `dataset/DATASET-v2-INVENTORY.md` | **What v2 actually contains** — 303 runs, sizes, per-family counts, where it lives on Trillium, and the caveats that affect analysis. Start here |
| `dataset/preparation/CAMPAIGN-ISSUES.md` | **v2 campaign problems, live** — what needs re-collecting vs re-scoring. Read before trusting any run |
| `DOCS/msr-research.md` | The research plan (phases in §10) |
| `dataset/preparation/fault_catalog.md` | Pre-registered predictions, scoring rules, H1–H4 |
| `progress-notes/` | Daily decision log — **read latest day first** |
| `dataset/preparation/microservice-lttng-data-collection-scripts/` | All collection tooling: collect_trace.sh, overlays, faults/, audit_alignment.py, download_metrics*.sh, load_generator.py |
| `Blueprint/` | **The primary track**: the blueprint RCA agent (`agent/`), blueprints and their tools (`latency/<N>_<name>/`), evaluation (`eval/`), the frozen-version protocol (`EVALUATION-PROTOCOL.md`) |
| `dataset/` | Dataset catalog (`catalog/runs.csv`, `problems.csv`, `collection/` run lists) + `runs.py` (find runs, never by hand) |
| `DOCS/` | Documents: `meeting-notes/`, `thesis/`, `presentation/`, and the older plans (`msr-research.md`, `FINAL-PLAN.md`, `future.md`, `READING-ORDER.md`) |
| `dataset/preparation/` | **Everything that collects and prepares the data** (merged into `dataset/` 10-12-2026): the app submodules `microservices-demo/` and `train-ticket/`, `microservice-lttng-data-collection-scripts/`, `train-ticket-collection-scripts/`, `v4/` (controlled tier), `transfer/` (staging, derivation, VM-to-Trillium), `fault_catalog.md`, `CAMPAIGN-ISSUES.md` |
| `archive/old-tracks/` | Retired tracks (10-12-2026): the v1 agent harness `agentic-rca/` + the `stratatrace` loader package it imported, `DOCS/`, `paper/`, `release/`, `agent-first-mvp/` and more; `archive/old-notes/` = stale top-level notes |
| `dataset/preparation/transfer/` | Dataset staging/derivation/transfer scripts: extract_working_set, derive_l2_*, env.sh (cluster env), push/extract/fetch |
| `archive/lmat/` | Archived LMAT/JSS modeling stack (microservice/, vendored models/, dataset/, JSS review docs) — not used by current work |
| `archive/progress-snapshots/` | Superseded dated progress/update files (progress-notes/ is the live log) |
| `dataset/preparation/microservices-demo/`, `dataset/preparation/train-ticket/` | Submodules: pinned Sock Shop + Train Ticket app forks |
| `archive/old-tracks/DOCS/` | JSS-era docs; some paths reference the old adaptive_tracer workspace (known drift) |
| `CLUSTER-LAYOUT.md` | **Where everything lives on Trillium** — read before running cluster jobs |
| `DOCS/future.md` | Parked work: deferred fault families, and why each waits |
| `archive/old-tracks/pdf_proofs_of_injection/` | Grafana evidence for the prior 148 GB release |

## Cluster paths (as of 2026-09-03)

**Since 30-11-2026 all runs (v2, v3, v4: 1079 runs, 79 problems since 10-12) are in
`/scratch/yuvraj17/stratatrace/dataset/runs/<category>/<problem>/<environment>/<run_id>/`,
described by `dataset/catalog/runs.csv`. Find runs with `dataset/runs.py`, never by hand.
`data/stratatrace-v2/-v3/-v4` no longer exist.**

All of this project's files on Trillium are under **`/scratch/yuvraj17/stratatrace/`**
(`repo/`, `data/`, `results/`, `tools/`, `scripts/`, `slurm-logs/`). They used to sit loose
in the scratch root. Full map, plus which sibling dirs belong to other projects, is in
`CLUSTER-LAYOUT.md`.

Two things that bite: `data/packs/allpacks` is 86 **symlinks** into the other pack dirs, and
`tools/bt21.sh` exists only on the cluster (git copy: `Blueprint/eval/cluster-bt21.sh`) — if
its paths go stale it silently falls back to babeltrace 2.0.4, which cannot read our traces.
Check `tools/bt21.sh --version` says 2.1.2.

## v2 collection VMs (as of 2026-09-06)

Project **`teleeporter`**, zone **us-east1-d**, billing account 017712-7348A8-7FAB01.

**THE REPLACEMENT SOCK SHOP VM WAS DELETED 2026-09-16, after its work was finished and
verified.** `stratatrace-ss` (n2-custom-12-40960), its 200 GB boot disk and its 1 TB archive disk
are all gone. **Nothing of this project remains in `teleeporter`; GCP cost is zero again.** No
snapshots or images were kept.

It existed from 14 to 16 Sept and re-collected 54 Sock Shop runs. Everything it produced, plus
everything that existed only on the machine, is on Trillium in
`v2/sockshop-recollected-20260915/` - 12 archives, 156.4 GB, every one verified by decompressing
it and counting the runs inside:

| archive | what |
|---|---|
| the 5 `code_*` families | 26 runs, contaminated baselines replaced |
| `anomaly_net`, `dns_delay` | 13 runs |
| `fd_exhaustion`, `lock_contention`, `deadlock` | 15 runs |
| `provenance_20260916.tar.gz` | the Prometheus TSDB + campaign manifest + all collection logs |
| `provenance_vm_20260917.tar.gz` | the gate01 validation run, `fault-state/`, and `docker save` of the 5 images built on the VM |

The two provenance archives are the lesson from v1: the run bundles were never the only thing
that mattered. The TSDB is the continuous record that per-run metric exports cannot
reconstruct, and it is what a corrected verification target gets re-scored against.

**Re-collecting anything now needs a fresh VM** - `git clone --recursive`, then
`vm_bootstrap.sh`, then `run_gate.sh gate01`. Two things measured on this VM that the old notes
below get wrong: the kernel is **7.0.0-1011-gcp**, and `lttng list --kernel` output formatting
changed so counting its lines reports 0 and looks broken - record a trace and read it back
instead. SSH from Windows does not work (plink eats stdin); use WSL.

**Transfers now need `dataset/preparation/transfer/pull_from_vm.sh`, not `push_to_trillium.sh`.** Alliance requires
MFA as a second factor even when a CCDB-registered key passes as the first, so a batch-mode push
from the VM cannot authenticate. Trillium can dial out to a GCP VM, so the direction is
inverted. Details and the restricted-key design are in `dataset/preparation/transfer/README.md`.

The original pair:

**BOTH VMs AND ALL FOUR DISKS WERE DELETED 2026-09-07.** `stratatrace-ss`
(n2-custom-12-40960) and `stratatrace-tt` (n2-standard-16), each with a 200 GB pd-balanced boot
disk and a 1 TB pd-standard archive disk, are gone. Nothing of this project remains in
`teleeporter`; GCP cost is zero. No snapshots or images were kept.

**So Trillium is the only copy of v2.** Before deleting, everything unique was swept off - see
`dataset/DATASET-v2-INVENTORY.md` under "Campaign logs". Everything else already existed
on Trillium (the 303 verified bundles), in git (all scripts), or locally (the Prometheus TSDBs).

Re-collecting needs a fresh VM: `git clone --recursive`, then
`dataset/preparation/microservice-lttng-data-collection-scripts/vm_bootstrap.sh`, then `run_gate.sh gate01`.
Gotchas are in that directory's TROUBLESHOOTING.md.

Both match v1's machine shapes. **Both are in the same zone**, which v1 was not (Sock Shop
us-east1, Train Ticket us-east4) - that removes a confound, since v1 could not tell an
application difference from a machine/region difference.

Why `teleeporter` and not a fresh project: quota. A new project starts at 12 CPUs all-regions
and 250 GB SSD; `teleeporter` already has 32 CPUs, 500 GB SSD, 4096 GB disk, so both VMs fit
with no quota request. The v1 project `yuvraj-msc` is unrecoverable - its owner account
`yuvraj.sehgal.gcp@gmail.com` has been deleted.

Disk split is deliberate: LTTng writes to the fast pd-balanced boot disk, gzipped runs are
moved to the pd-standard archive between runs. pd-standard counts against DISKS_TOTAL_GB
rather than the much smaller SSD quota.

Two things measured on the VM that change the plan:
- **no `lock_*` tracepoints** (stock Ubuntu kernels lack the lock debugging). Kernel lock
  contention is not collectable; the lock blueprint is about user-level `futex` locks.
- **`power_cpu_frequency` / `power_cpu_idle` ARE available** and are now in the profile.
- LTTng 2.15 builds on kernel 6.17, but needs `depmod -a` after the dkms install or
  `lttng list --kernel` fails - vm_bootstrap.sh now does this and verifies it.

## Environment note

The dataset collection VM is a GCP Ubuntu 24.04 box with LTTng 2.15,
Babeltrace2, Docker 27+, and (historically) the Sock Shop deployment under
`~/microservices-demo`. All performance/overhead numbers for the paper come
from the VM only — never from laptops/WSL.
