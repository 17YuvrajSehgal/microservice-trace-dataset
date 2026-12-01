# Blueprint 19 results (tool only, 17-11-2026)

`egress.py` on every v2 run of both applications: one 10 s `net_dev_queue` slice, 30 s after
the injection (normal runs: 100 s after the trace start). SLURM job 2877421 on Trillium, one
node, 4.5 minutes. Outputs: `work/dx_check/sweep/*.egress.out`.

| runs | verdict |
|---|---|
| `data_exfiltration`, Sock Shop, 5 | 5/5 BULK ONE-WAY TRANSFER: `python3`, 41.9-42.0 MB/s to port 18097, 0.0% back, 87% of all TCP payload |
| `data_exfiltration`, Train Ticket, 5 | 5/5 BULK ONE-WAY TRANSFER: `python3`, 41.9-42.0 MB/s to port 18097, 0.0% back, 100% of all TCP payload |
| all other families + normal, 293 runs | 293/293 NO BULK ONE-WAY TRANSFER |
| 1 run | no result: the slice cut failed (`anomaly_mem_subtle_steady_r3`) |

Largest steady one-way streams outside the labelled runs:

| process | what it is | MB/s | back |
|---|---|---|---|
| `toxiproxy` (Train Ticket, normal runs) | database results relayed to a client | 2.0-2.96 | 0.0-0.1% |
| `node`, `java` (Sock Shop) | telemetry export to the collector, port 4317 | 0.9-1.35 | 0.1% |

The bar is 5 MB/s. The first-guess bars held, so none was changed after the sweep.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



## Part 1. Background

Every other network blueprint looks for damage (drops, retransmits, delay). Here there is
none. What a bulk transfer has is three things together:

| | bulk transfer | service traffic | telemetry export |
|---|---|---|---|
| volume of one stream | **42 MB/s** | under 0.3 MB/s | 1-3 MB/s |
| payload coming back | **0.0%** | 250-400% (replies are bigger than requests) | 0.1% |
| flows in every second | **yes** | yes | yes |

So direction alone is not enough: telemetry export and a database result stream are one-way
and steady too (largest measured outside the fault: 2.96 MB/s). Volume alone is not enough
either on a busier system. The verdict needs all three.

A stream is counted per process and destination, not per host. The host total does not
transfer between applications (measured earlier: the same transfer is 6x the baseline on one
application and 25x on the other).

---

### Step 5. When did it start

Cut the same slice 60 s and 120 s earlier and run Step 3 again. The first slice with the
verdict is the start of the incident window.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file. 10 of 10 labelled runs, 0 false alarms in 293
  other runs. Smallest labelled stream 41.9 MB/s; largest steady one-way stream elsewhere
  2.96 MB/s (a proxy relaying database results on Train Ticket).
- **The 5 MB/s bar is not safe for a slow transfer.** The recipe has a 5 MB/s setting that
  was never collected. It would sit on the bar, less than 2x above normal telemetry. A slow
  leak needs a baseline (the same stream an hour earlier), which this tool does not do.
- **The trace cannot say the transfer is unauthorised.** A backup or a log shipper has the
  same shape. The verdict names the shape; a person decides.
- Only TCP over IPv4 is counted. A transfer over UDP or IPv6 is not seen.
- In the labelled runs the destination is a container on the same host. A real destination
  off the host shows the same events on the outgoing interface, but that path was not measured.
