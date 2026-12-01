# Blueprint 12 results

## Train Ticket check (17-11-2026)

Every Train Ticket v2 run (134), SLURM job 2881327 on Trillium (one node, 53 min, shared by
blueprints 11, 12, 13, 14 and 16). The tool is unchanged from the Sock Shop check. Outputs:
`work/dx_check/sweep_tt/`.
Slices: 90 s from 10 s before the injection, and a 30 s baseline from 50 s before it.

| runs | fault slice | baseline slice |
|---|---|---|
| `tt_fd_exhaustion`, 5 | FD EXHAUSTION, 5 of 5: one JVM (pid 19966), 632-640 EMFILE on `openat` and 39-40 on `accept`/`socket` in 90 s, highest fd 1308-1528 | NO FD PRESSURE |
| all other Train Ticket runs, 129 | NO FD PRESSURE | NO FD PRESSURE |

5 of 5, 0 false alarms in 129.

Two differences from Sock Shop, both correct readings:
- The verdict prints **0 restarts**. The Train Ticket service keeps running at its limit; the
  Sock Shop front-end crash-loops. The restart count is not needed for the verdict.
- There are three verdict lines per run. They are three thread names of the same process
  (`sentinel-system`, `http-nio-18888-`, `com.alibaba.nac`), not three culprits: read the pid.

## All Sock Shop runs (17-11-2026)

Every Sock Shop v2 run (170), SLURM job 2882127 on Trillium (one node, 27 min, shared by
blueprints 12, 13 and 14). The tool is unchanged. Same slices as the Train Ticket check.
Outputs: `work/dx_check/sweep_ss/`.

| runs | fault slice | baseline slice |
|---|---|---|
| `fd_exhaustion`, 5 | FD EXHAUSTION: `node` (the front-end), 4-168 EMFILE in 90 s, highest fd 72-90, 6-8 restarts | NO FD PRESSURE |
| `anomaly_net` burst, 3 | FD EXHAUSTION: `traefik` (the edge router), 3,598-7,304 EMFILE on `accept4`/`socket`, highest fd 1023, 0 restarts | NO FD PRESSURE |
| `code_event_loop_block`, 5 | FD EXHAUSTION: `traefik`, 1,258-10,035 EMFILE, highest fd 1023, 0 restarts | NO FD PRESSURE |
| `dns_delay` r2, r4, r5 | FD EXHAUSTION: `traefik`, 9,271-43,036 EMFILE, highest fd 1023, 0 restarts | NO FD PRESSURE |
| all other runs, 152 | NO FD PRESSURE | NO FD PRESSURE |
| 2 runs | no result: the slice cut failed | |

5 of 5. In 11 runs of three other families the tool gives the same verdict for the edge router.

Those 11 verdicts are true and they are not the root cause. In each of those faults the
front-end answers slowly, so connections pile up in the edge router until it reaches its own
limit of 1,024 descriptors (highest fd 1023). It is a second-order effect of another fault.
The two cases differ in what the verdict line already prints:

| | the injected fault | the cascade |
|---|---|---|
| process | the service whose limit was lowered | the proxy in front of a slow service |
| highest fd | 72-90 (a lowered limit) | 1023 (the default limit) |
| restarts | 6-8 | 0 |
| EMFILE count | 4-168 | 1,258-43,036 |

The tool was NOT changed: a rule on these numbers would be fitted to one application. On
Train Ticket the injected fault itself has 0 restarts and a highest fd of 1308-1528, so
neither number is a general test. The README now tells the reader to ask why connections
piled up before reporting.

With Train Ticket: 10 of 10; 0 false alarms in 129 Train Ticket runs, 11 cascade verdicts in
163 Sock Shop runs.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



(top)

### Blueprint: a service that ran out of file descriptors (fd_exhaustion)

| | |
|---|---|
| Problem class | Resource limit (per-process) |
| Root cause this blueprint confirms or rejects | One service's process hit its **open-file limit** (`RLIMIT_NOFILE`). Every call that needs a new descriptor — `accept4` for an incoming connection, `socket` for an outgoing one, `openat`, `pipe2`, `epoll_create1` — fails with **EMFILE** (`ret = -24`). The service then drops or refuses requests, and a Node/Go service usually **crashes and restarts** on the first EMFILE in `accept`, so the symptom is a restart loop |
| Evidence | An LTTng kernel trace only: `metadata`, the channel files, `index/` |
| Not used | Logs ("EMFILE: too many open files"), container_file_descriptors metrics, application counters |

**When to use this.** The selector saw EMFILE/ENFILE returns, or a service restarting repeatedly, or
an operator reports "connections refused / too many open files" on one service.

> **Honest status.** Calibrated on one labelled Sock Shop v2 run (`fd_exhaustion_aggressive_steady_r1`:
> the front-end's `RLIMIT_NOFILE` lowered to just above its idle use for 120 s). Measured: **23 EMFILE
> returns by `node` on `accept4`/`socket` inside the window, 0 in the 50 s baseline; 9 execs of
> `/usr/local/bin/node` in the front-end's namespace in those 120 s, 0 in the baseline.** The other
> four repeats are not yet checked; the campaign notes say the fault "restart-loops the front-end,
> exactly 9 times per injection" (`CAMPAIGN-ISSUES.md` issue 22), which matches.

---

## Part 4. Limits

- One labelled run so far. The tool's bar (`--min-hits 3`) comes from it; a single EMFILE in a
  60 s window is reported in the table but not called a fault.
- The trace shows the EMFILE returns, not the limit value. The highest fd seen is a lower bound on
  the limit (Docker's default 1024; the measured run sat far below it).
- If the trace has no `syscall_exit_*` events the fault is invisible here; say so.

## Measured on all runs (17-11-2026): a true verdict that is not the root cause

On all 304 v2 runs the tool finds the 10 injected runs. It also gives FD EXHAUSTION for the
edge router (`traefik`) in 11 Sock Shop runs of `anomaly_net`, `code_event_loop_block` and
`dns_delay`. There the front-end is slow, connections pile up in the proxy in front of it,
and the proxy reaches its own default limit (highest fd 1023, thousands of EMFILE, 0 restarts).

**Before you report this fault, ask why the descriptors ran out.** If the process is a proxy
or gateway, its highest fd sits at a default limit (1023), and the service behind it is slow
or failing, the descriptor limit is a consequence. Report the fault of the service behind it
and name the proxy as a victim. Per-run lines: `RESULTS.md`.
