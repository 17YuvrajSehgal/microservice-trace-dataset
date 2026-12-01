# Blueprint 20 results (tool only, 17-11-2026)

`ack_stall.py` on every v2 run of both applications: one 10 s `net_dev_queue` slice, 30 s
after the injection (normal runs: 100 s after the trace start). SLURM job 2877421 on Trillium,
one node, 4.5 minutes (the first pass, job 2877411, used the rule without the waiting-time
bar). Outputs: `work/dx_check/sweep/*.stall.out`, first pass in `work/dx_check/sweep_v1/`.

| runs | verdict |
|---|---|
| `nagle_delayed_ack`, Sock Shop, 5 | 5/5 NAGLE + DELAYED ACK SHAPE: `python3`, 41 ms, 1534-1587 stalls on 8 connections to port 18099, 8.1-8.2 of 10 s waiting on the worst one |
| `nagle_delayed_ack`, Train Ticket, 5 | 5/5 NAGLE + DELAYED ACK SHAPE: `python3`, 41 ms, 1024-1083 stalls on 8 connections, 5.5-5.9 of 10 s waiting |
| all other families + normal, 293 runs | 293/293 NO NAGLE + DELAYED ACK STALLS |
| 1 run | no result: the slice cut failed (`anomaly_mem_subtle_steady_r3`) |

First pass (rule: 10 stalls, 80% at one length): the same, plus 1 false alarm on
`svc_mem_cap_aggressive_steady_r3` (`node` to port 4317, 10 stalls of 40.6 ms, 0.41 s waiting).

Stalls outside the labelled runs (per run: median 5, 95th percentile 49, largest 325):

| where | worst connection | at one length | waiting |
|---|---|---|---|
| `svc_net`, `anomaly_net` (lossy or delayed path), both applications | 10-22 stalls | 0-60% | 0.8-1.4 s |
| everything else | 0-12 stalls | any | under 0.5 s |

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



## Part 1. Background

- **Nagle:** the sender holds a small write until its earlier data is ACKed.
- **Delayed ACK:** the receiver holds the ACK on a timer, hoping to send it with a reply.

A request written as header then body hits both. The header goes out. The body waits for
the ACK of the header. The receiver has no reply yet (it needs the body), so it holds the
ACK until its timer fires. Measured: **40.6-40.9 ms on both applications**, every request.

One stall looks like this on a connection, in the transmit events:

```
A -> B   data                    the first small write
... nothing for 20 ms or more
B -> A   a bare ACK, no data     the delayed-ACK timer fired
A -> B   data, right away        the write Nagle was holding
```

A slow server does not make this pattern: there the silence ends with the reply. A lossy or
delayed path makes some of these (10-22 per connection in 10 s), but their lengths are spread
out (0-60% within 10% of the median). The timer gives one length every time (100%).

| | this fault | lossy / delayed path | healthy |
|---|---|---|---|
| stalls on the worst connection, 10 s | **113-198** | 10-22 | 0-10 |
| share of them at one length | **100%** | 0-60% | any (too few) |
| time the connection spends waiting | **46-82%** | up to 14% | up to 4% |

---

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file. 10 of 10 labelled runs, 0 false alarms in 293
  other runs with the final rule.
- **One bar was added after the sweep.** The first rule (10 stalls, 80% at one length) fired
  on one healthy run: a telemetry connection of `node` to port 4317 had exactly 10 stalls of
  40.6 ms, which cost it 0.41 s of 10 s. That is the real interaction, but too small to
  matter. The rule now also needs the connection to spend 20% of the slice waiting (fault:
  46-82%; largest elsewhere 14%, and that one fails the one-length test).
- **The ground truth says 100 ms; the trace says 41 ms.** `ground_truth.json` has
  `expected_stall_ms: 100` from a smoke run. In all 10 collected runs the ACK comes after
  40.6-40.9 ms. The tool does not assume a value, it reads it.
- A sender that stalls only now and then (a few requests per second) stays under the 20% bar.
  The table still shows it.
- In the labelled runs both ends are in one container on loopback. On a path that crosses
  containers the same events appear (once per device), but that was not measured with this fault.
- Two containers that both use 127.0.0.1 with the same port pair at the same time would be
  mixed into one connection.
