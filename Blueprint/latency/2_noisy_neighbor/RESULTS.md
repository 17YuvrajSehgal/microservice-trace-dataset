# Blueprint 2: `cpu_newcomer.py` on all v2 runs (tool only, 17-11-2026)

Every v2 run of both applications (304): a 10 s scheduling slice 40 s before the injection
and one 30 s after it (normal runs: 60 s and 130 s after the trace start). SLURM job 2879026
on Trillium (one node, 16 min, shared with the blueprint 4 check). Outputs:
`work/dx_check/sweep_am/*.cpu.out`.

| runs | verdict | the newcomer |
|---|---|---|
| `anomaly_cpu`, 10 (both applications) | NEW CPU USER FILLS THE MACHINE | `stress-ng-cpu`, 24 processes at 6.4-6.6 of 12 cores (Sock Shop), 32 at 9.5-9.7 of 16 (Train Ticket); 0% idle |
| `noisy_neighbor`, 16 | NEW CPU USER, MACHINE NOT FULL | `stress-ng-cpu`, 2 processes at 1.0 cores or 4 at 2.0 cores (the cap); 11-25% idle on Sock Shop, 72-81% on Train Ticket |
| `anomaly_mem`, 15 | NEW CPU USER, MACHINE NOT FULL | `stress-ng-vm`, 0.9-1.0 cores |
| `lock_contention` 10, `priority_inversion` 10, `nagle_delayed_ack` 10, `resource_abuse` 10 | NEW CPU USER, MACHINE NOT FULL | the injected `python3` workload, 0.8-1.0 cores |
| `svc_mem_cap`, 10 of 16 | NEW CPU USER, MACHINE NOT FULL | a restarted JVM, 1.0-1.9 cores |
| `tt_svc_net` r3 | NEW CPU USER, MACHINE NOT FULL | a restarted JVM, 4.7 of 16 cores, 42% idle |
| all other runs, 211 | NO NEW CPU USER | |
| 1 run | no result: the slice cut failed (`anomaly_mem_subtle_steady_r3`) | |

FILLS THE MACHINE: 10 of 10, 0 false alarms in 294. The margin: the fault runs are at 0% idle
with 54-61% of all cores; the closest other run has 29% of the cores and 42% idle, and the
fullest other machine with a newcomer is 11% idle.

MACHINE NOT FULL is not a family verdict: 16 `noisy_neighbor` runs and 66 others.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



## Part 5. Limits of this blueprint

- It confirms or rejects one cause: CPU competition from a nameable co-tenant workload. If a step points elsewhere (cap, overload, disk, locks), it stops and tells you so.
- It cannot say which workload "deserves" the CPU. The scheduler shared the machine exactly as configured; whether the aggressor is legitimate is a question for the operator, not the trace.
- It cannot give service or container names — only process names (truncated to 15 characters by the kernel) and namespace numbers.
- It needs scheduling events. A trace without `sched_switch` cannot be used.
- It needs a normal stretch to compare with, in the same trace or a healthy one of the same system.
- The shares printed by `cpu_hogs.py` depend on the slice you chose. Quote the slice with the number.
- The worked cases behind this blueprint are one machine under heavy CPU over-subscription and one larger host with a subtle co-tenant. Their exact numbers are deliberately NOT printed as thresholds: judge each slice by comparison with its own baseline, not against memorized values.
- **`cpu_newcomer.py`, measured on all 304 v2 runs of both applications** (17-11-2026, per-run
  lines in `RESULTS.md`). FILLS THE MACHINE: 10 of 10 `anomaly_cpu` runs (24 or 32 `stress-ng-cpu`
  processes, 54-61% of all cores, 0% idle) and 0 of the other 294. MACHINE NOT FULL: 16 of 16
  `noisy_neighbor` runs (2 or 4 processes at exactly 1.0 or 2.0 cores), and also 66 runs of
  other families whose injected workload uses about one core (`anomaly_mem`, `lock_contention`,
  `priority_inversion`, `nagle_delayed_ack`, `resource_abuse`, a restarted JVM in `svc_mem_cap`).
  So the second verdict names a newcomer; it does not name the family.
- **Only the aggressive setting of `anomaly_cpu` was collected.** The recipe's subtle setting
  (half the cores at 50% load) would leave idle cores and read as MACHINE NOT FULL.
- **Arrival beats share.** A subtle neighbor's share can be small. The decisive questions are: is the group NEW, did the waits rise when it arrived, and is idle NOT the biggest share. Share size alone neither confirms nor rejects.

---
