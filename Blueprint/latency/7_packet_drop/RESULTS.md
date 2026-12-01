# Blueprint 7 results

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



## Part 5. Limits of this blueprint

- It confirms or rejects one thing: the host is dropping packets. It hands off to `svc_net` (per-flow TCP loss), the CPU-cap / noisy-neighbor blueprints (drops caused by CPU starvation), or the memory blueprint when the evidence points elsewhere.
- It needs `skb_kfree`. Without it, drops are not observable in the trace.
- **Drop reasons need a recent kernel** (~5.17+). On older kernels `skb_kfree` carries no reason; the tool falls back to rate + clustering + the receive dip, which is weaker — it can miss a low, steady drop rate that a reason would have named.
- **`skb_kfree` is not only true drops.** Some frees on normal-but-unusual paths also use it. That is why the reason and the baseline comparison matter — a rise with a real reason, not the raw count, is the fault.
- **No calibration numbers yet.** Thresholds here are qualitative (shape, not size) until a labeled packet-drop run is available to read. Always compare against a baseline slice.
- It says *that* the host drops packets and *where* (reason, process, path), not always *why* upstream (which rule, which link, which peer).

---
