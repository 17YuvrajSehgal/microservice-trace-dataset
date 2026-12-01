# Blueprint 10 results

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



### Step 3. Measure where the interrupt work lands (the decisive step)

```bash
python3 $TOOLS/irq_balance.py $WORK/irq.txt $SECS --watch <thread names you care about, comma-separated>
```

`--watch` is optional: give the names of the latency-sensitive threads (the application's main loop, the SDK threads, a poller). The tool reports where they ran.

It prints:

1. A header with the CPUs, seconds and event counts. If the events cover only part of the span (a snapshot-style trace) it says so and uses the covered seconds for every share.
2. **Per-CPU table:** `busy%` (non-idle time), `hardirq ms` and its top device, softirq ms by kind (`NET_RX`, `NET_TX`, `TIMER`, `SCHED`, `RCU`, other), `ksoftirqd ms`, and the three threads that ran most on that CPU.
3. **Concentration:** for every kind that reaches at least 1% of a CPU, the hottest CPU and its share of that kind's total, against the fair share 1/N. It is marked **CONCENTRATED** when the hottest CPU carries at least `max(50%, 2/N)`. For `NET_RX` it also prints the raise → entry latency on the hot CPU (p50 / p99 / max).
4. The SMT line (Step 5) and the watched threads.
5. The verdict.

The verdict lines, exactly as the tool prints them:

- `VERDICT: RX CONCENTRATED ON CPU N: P% of NET_RX time (expected E%), ksoftirqd/N at K% of a CPU, cpu busy B%`
  followed by `APP THREADS ON THAT CPU/ITS SIBLING: name, name, ...` and
  `FIX: spread RX with RSS/multi-queue IRQ affinity or RPS (/sys/class/net/<if>/queues/rx-*/rps_cpus), and pin latency-sensitive threads off that core and its SMT sibling`
- `VERDICT: IRQ/SOFTIRQ SPREAD EVENLY` — sometimes with `(but <kind> on cpu N is concentrated - see above)` when a kind other than `NET_RX` is piled up. **That tail is a note, not a verdict.** Measured on the healthy control card: hardirq sat 89% on cpu 2 (765 ms of 859 over 62 s, ~1% of that CPU) and the agent answered `irq_imbalance` at 0.6 - wrong. With SPREAD EVENLY the verdict is `fault_type: normal`; mention the concentrated kind in `what_is_wrong` only if it reaches tens of percent of a CPU and an app thread on that CPU shows waits (`thread_top.py --cpu N`).
- `VERDICT: NO IRQ EVENTS IN SLICE - re-cut it with the irq events regex ...` — the slice was cut without the interrupt events. Go back to Step 2.

Read it:

- **RX concentrated:** the verdict names the CPU, the share, and `ksoftirqd/N`'s share of a CPU. Write them down. Check the per-CPU row: `busy%` on that CPU well above the others, `NET_RX ms` large there and near zero elsewhere. A raise → entry p99 in the milliseconds on that CPU says the handler itself was being delayed — that CPU was saturated. Go to Step 4 if you have the pair, else Step 5.
- **Spread evenly:** every kind is near its fair share, `ksoftirqd/*` are small. **This family is rejected.** Report "interrupt work is spread; not RX concentration" and **stop** — unless the trace was recorded without the load (then it is a baseline, not a verdict; get a loaded capture).
- **Another kind is concentrated** (`hardirq`, `TIMER`, `RCU`): see the lookalikes in 1.3. Name the kind and, for hardirq, the device in the `top irq` column. That is a different fault; report it and stop.

What the labelled pair looked like (partner case 3, a 6-CPU control card, fair share 17%): with the management-interface load on, **100% of `NET_RX` time was on cpu 0**, `ksoftirqd/0` used **42% of a CPU** (the engineers measured 43.4% by hand in a trace viewer), cpu 0 was 48% busy against 18–36% elsewhere, and the raise → entry p99 on cpu 0 was 2.8 ms (max 16.6 ms). The hardware receive interrupt was also 64% on cpu 0.

Write down:

```bash
HOT_CPU=<N>            # from the verdict
RX_SHARE=<P%>          # share of NET_RX time on it
KSOFT=<K%>             # ksoftirqd/N as a share of one CPU
```

**Next:** Step 4 if you have the quiet trace, otherwise Step 5.

### Step 4. The with/without-load diff (strongest evidence)

**Goal:** show that the receive work **appeared** on that CPU with the load, and was not there before.

```bash
python3 $TOOLS/irq_balance.py $WORK/irq.txt $SECS --baseline $WORK/irq_base.txt $SECS_B --watch <names>
```

After the normal output it prints a per-CPU diff, per second of each slice:

```
cpu 0: NET_RX a -> b ms/s, hardirq a -> b ms/s, ksoftirqd a -> b ms/s, busy a% -> b%
...
on cpu N, new or >= 3x busier than baseline: ksoftirqd/N 0 -> 420 ms/s, ...
```

Read it:

- **The fault:** on the hot CPU, `NET_RX` and `ksoftirqd` go from near zero to hundreds of ms per second, and `busy` jumps; every other CPU barely moves. The "new or ≥ 3x busier" line names `ksoftirqd/N` and whatever else grew on that CPU.
- **Also run the tool on the quiet slice alone** (`irq_balance.py $WORK/irq_base.txt $SECS_B`). It must say `SPREAD EVENLY`. If the quiet trace is also concentrated, the imbalance is permanent and the load only made it visible — still this fault, but say so.

On the labelled pair: cpu 0 went `NET_RX 6 -> 486 ms/s, ksoftirqd 0 -> 420 ms/s, busy 19% -> 48%`; cpus 1–5 stayed within a few ms/s; the quiet trace alone read `SPREAD EVENLY` — a true negative.

**Next:** Step 5.

## Part 5. Limits of this blueprint

- It confirms or rejects one cause: interrupt / softirq work piled on one CPU. A hardirq storm, a timer surge or a plain CPU hog are reported as "not this" and handed on.
- It needs the softirq events. A trace recorded without `irq_softirq_*` cannot answer the question.
- **SMT pairing is not in the trace.** Without `--siblings` the tool can only judge the hot CPU itself; the sibling half of the story needs `/sys` from the box.
- It shows the mechanism, not the application symptom. A slow management reply that takes minutes is not visible in a 60 s trace; the link is inferred.
- **Calibrated on one labelled pair.** The CONCENTRATED rule (hottest CPU ≥ `max(50%, 2/N)` of a kind that reaches ≥ 1% of a CPU) read that pair correctly — 100% with the load, spread without. It has not yet seen a partial concentration (say 60% on one CPU) with ground truth; treat such cases as "likely" and lean on the pair diff.
- Snapshot-style traces hold events for only part of the span they were cut over; the tool detects that and divides by the covered seconds, and skips waits that span a hole. Read its note under the header.
- It cannot tell you which NIC queue or which `smp_affinity` setting is wrong, only which CPU ends up with the work. The device name in `top irq` is the lead.

---

## Appendix B. One solved case

This is how one investigation went (partner case 3, anonymised). Read your own numbers against your own baseline, not against this story.

- **Box:** a telecom control card, 6 CPUs, 60 s traces, no lost events. Two captures: one with the management-interface load, one without.
- **Symptom:** management requests took minutes instead of seconds while the load was on. Nothing in the scheduler showed a long wait.
- **Step 3, with the load:** `VERDICT: RX CONCENTRATED ON CPU 0: 100% of NET_RX time (expected 17%), ksoftirqd/0 at 42% of a CPU, cpu busy 48%`. The hardware receive interrupt was 64% on cpu 0 too. Raise → entry p99 on cpu 0: 2.8 ms.
- **Step 4, the pair:** `cpu 0: NET_RX 6 -> 486 ms/s, ksoftirqd 0 -> 420 ms/s, busy 19% -> 48%`; the other CPUs moved by a few ms/s. The quiet capture alone: `SPREAD EVENLY`.
- **Step 5:** the SDK threads were placed on cpus 0, 1, 4 and 5, so some sat on the RX core and, with cpus 0 and 1 one physical core, on its sibling. The tool named them under `APP THREADS ON THAT CPU/ITS SIBLING`. The main application thread was on cpu 2 and unaffected.
- **Step 6:** no single user thread dominated cpu 0; no other kind was concentrated with the load; the box as a whole was 18–36% busy elsewhere.
- **The engineers' fix:** keep the application thread on its own core and move the SDK threads to cores 4 and 5, away from the RX core and its sibling. Management replies got faster.
- **Lesson:** the quiet capture is what made it certain. One trace shows a busy cpu 0; the pair shows the receive work appearing there with the load and nowhere else.
