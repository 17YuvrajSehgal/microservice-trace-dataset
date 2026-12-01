# Blueprint 21 results (tool only, 17-11-2026)

`dns_retry.py` on every v2 run of both applications: one 60 s slice, 30 s after the injection
(normal runs: 100 s after the trace start). SLURM job 2877661 on Trillium (one node, 52 min,
shared with the blueprint 15 check), first rule. The final rule (with the restart verdict)
was rerun on `dns_delay`, `fd_exhaustion` and `svc_mem_cap` in job 2878136 (3 min). Outputs:
`work/dx_check/sweep_dq/*.dns.out`, `work/dx_check/sweep_dns2/`.

| runs | verdict (final rule) | lookups resent |
|---|---|---|
| `dns_delay` r2, r4, r5 | NAME LOOKUPS TIME OUT | 25 of 33, 28 of 32, 27 of 31 (76-88%), slowest 5.0 s |
| `dns_delay` r1, r3 | LOOKUPS TIME OUT IN A RESTARTING PROGRAM | 4 of 41, 6 of 57 (10-11%); `node` ran as 4 and 6 processes |
| `fd_exhaustion`, 5 | LOOKUPS TIME OUT IN A RESTARTING PROGRAM | 3-4 of 24-46 (9-13%); `node` ran as 4 processes |
| all other runs, 292 | NO LOOKUP TIMEOUTS | at most 1 of 75-146; `svc_mem_cap`: 8-10 of about 6,700 (0.15%) |
| 2 runs | no result: the slice cut failed (`anomaly_mem_subtle_steady_r3`, `svc_mem_cap_aggressive_steady_r5`) |

First rule (no restart verdict): the 5 `dns_delay` runs and the 5 `fd_exhaustion` runs all
read NAME LOOKUPS TIME OUT, so 5 false alarms.

Train Ticket: the rows there are host tools (`iptables`, `dockerd`, `sshd`: netlink and
other datagram sends, not DNS) and a few Java sends, none with a timeout. The Java services
do not resolve with `sendto` and `poll`, so the tool is untested there in the positive direction.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



(top)

### Blueprint: name lookups time out and are sent again (unreliable resolver)

| | |
|---|---|
| Problem class | Configuration / dependency (the resolver loses queries) |
| Root cause this blueprint confirms or rejects | One service's DNS queries or answers are lost; each lookup waits for a timeout and is sent again |
| Evidence | An LTTng kernel trace only, with the `sendto`, `poll` and `close` system calls |
| Not used | Logs, metrics, packet contents |

**When to use this.** A few requests take seconds while the median and the 95th percentile
look healthy; CPU, disk and network are idle; nothing reports an error.

> **Honest status.** Calibrated on the 5 labelled Sock Shop `dns_delay` runs (60% of the
> front-end's queries to the resolver dropped) and checked on the other 297 runs of both
> applications. **Only 3 of the 5 labelled runs are a clean case** (Part 4). Train Ticket has
> no runs of this fault.

---

## Part 1. Background

A lookup by the C library resolver is a short sequence of system calls in one thread:

```
socket, bind            a fresh UDP socket
sendto (with address)   the query (two of them: A and AAAA)
poll(timeout 2500 ms)   wait for the answer
close
```

A healthy lookup takes 0.1-0.4 ms. When a query is lost, `poll` returns 0 after 2.5 s and
the **same thread sends again on the same socket**. The slowest lookups take 5.0 s. The tool
counts lookups with that timeout-then-resend.

| | this fault | a program that keeps restarting | healthy |
|---|---|---|---|
| lookups that time out and are sent again | **76-88%** | 9-13% | 0-1% |
| the program's pids in 60 s | 1 | 4-6 | 1 |

A program that restarts loses lookups while it starts, with a healthy resolver (measured on
the 5 `fd_exhaustion` runs, where the front-end crash-loops). So the tool looks at restarts
before it blames the resolver.

---

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **3 of 5 labelled runs are clean** (r2, r4, r5: 76-88% of lookups resent, one pid). In r1 and
  r3 the front-end crash-loops (4 and 6 pids in 60 s) and only 10-11% of lookups time out,
  the same as in the `fd_exhaustion` runs. The tool says "restarting program" for them. Whether
  the DNS fault caused the first crash in those two runs is not shown.
- **r4 is a real injection.** The campaign notes call it failed (no metric moved). The kernel
  shows 28 of 32 lookups timing out.
- **The restart verdict was added after the sweep.** The first rule (3 resent lookups, 5% of
  the program's lookups) fired on all 5 `fd_exhaustion` runs.
- **Only resolvers that use `sendto` with an address and wait in `poll` are seen**: musl (the
  Node front-end here), and glibc when it does not connect first. Go and Java resolve
  differently and are not counted. So this was measured on one program of one application.
- The destination of a `sendto` is not in the trace, so any UDP protocol with the same
  send, poll, resend pattern would be counted as a lookup.
