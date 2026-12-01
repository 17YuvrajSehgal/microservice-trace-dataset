# Blueprint 8 results

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



### 1.1 What the fault is

Linux shares a CPU between ready threads with the **CFS** scheduler (the normal, time-sharing class). Each thread has a **nice** value from −20 to 19, and each nice value maps to a **weight**. The CPU is split between the ready threads **in proportion to their weights**. Some weights:

| nice | weight | kernel prio | what LTTng prints |
|---|---|---|---|
| −20 | 88761 | 100 | `prio = 0` |
| −10 | 9548 | 110 | `prio = 10` |
| 0 | 1024 | 120 | `prio = 20` |
| 19 | 15 | 139 | `prio = 39` |

Each nice step is about 1.25×. So a thread at nice −10 gets about **9× the CPU share** of a thread at nice 0 on the same core. Real-time threads (`SCHED_FIFO` / `SCHED_RR`) sit above all of CFS: they run whenever they are ready, for as long as they want.

**How to read a priority in the trace.** LTTng prints `prio` as the kernel priority minus 100. So `20` means kernel 120 = nice 0, `10` means nice −10, and a **negative** number is a real-time thread (`-64` = real-time priority 63). The tools print this for you as `120 (nice 0)`, `110 (nice -10)`, `RT 63`.

The fault: a thread that must answer quickly (send a packet, serve a timer, poll a device) sits at nice 0 on a core where **many other threads also sit at nice 0**. Every time it wakes up it joins a queue of equals. CFS gives each of them a fair slice, so the thread waits — a few ms each time, tens of ms at the worst — before it runs. Meanwhile other cores can be mostly idle: the thread is pinned, or the scheduler keeps placing it on that core. Nothing is "saturated" in a host-level view. The box looks healthy. Only the one thread is late.

What the engineers change to fix it: raise the thread's priority (nice −10, or a real-time class), or move the crowd to other cores. The trace does not record the nice value directly as a setting; you read it from the `prio` fields on every `sched_switch`.

### Step 1. Check the trace

**Goal:** know when the trace starts and ends, whether it is healthy, and which events it holds.

```bash
python3 $TOOLS/idx_summary.py $TRACE > $WORK/summary.txt
cat $WORK/summary.txt

DAY=$(awk '/^date \(UTC\)/ {print $4}' $WORK/summary.txt)
TRACE_START=$(awk '/^trace start/ {print substr($4,1,8)}' $WORK/summary.txt)
SECS=$(awk '/^duration/ {print int($3)+2}' $WORK/summary.txt)
echo "DAY=$DAY TRACE_START=$TRACE_START SECS=$SECS"

grep -a -o '"type":"event-record-class"[^{]*"name":"[^"]*"' $TRACE/metadata \
  | sed 's/.*"name":"//; s/"$//' | sort -u > $WORK/event_names.txt
grep -x -E 'sched_(switch|waking|wakeup)|sched_process_fork|lttng_statedump_process_state' $WORK/event_names.txt
```

Read it:

- **Health.** `lost events` and `time gaps` tell you where data is missing. Do not panic over them: the tools below detect holes on their own and leave those stretches out. But write them down for the report.
- **Snapshot captures.** Line cards often record in snapshot mode: the trace spans 60–180 s but holds events for only the last 6–30 s. The tools print `note: events cover only X s of the Y s slice (snapshot-style trace); shares below use X s` and divide by the real span. Read the shares, not the slice length.
- If `sched_switch` is missing, or both `sched_waking` and `sched_wakeup` are missing, **stop**. Report that the trace has no scheduling events.
- If the metadata grep above lists CTF 1.8 text instead of JSON (older LTTng), run `grep -a -o 'name = "[^"]*"' $TRACE/metadata | sort -u` instead.

**Next:** Step 2.

### Step 2. Cut one slice over the whole trace, and map the threads

**Goal:** one decoded slice that holds every scheduling event, and a thread → process map.

Do **not** hunt for a window first. Starvation by a crowd is **steady**: it is there as long as the load is. A line-card trace is 30–180 s long, so one slice over the whole span is cheap and sees everything.

```bash
bash $TOOLS/extract_slice.sh $TRACE $DAY $TRACE_START $SECS $WORK/all.txt "$SCHEDEV"
python3 $TOOLS/pidmap.py $TRACE --out $WORK/pidmap.tsv
```

- `extract_slice.sh` prints the slice bounds and the line count. A few hundred thousand to a few million lines is normal.
- `pidmap.py` prints how many threads and processes it mapped. If it maps none (no state dump in the trace), the tools still work: one row = one thread.

```bash
PM="--pidmap $WORK/pidmap.tsv"    # leave empty if pidmap.py mapped nothing
```

**Next:** Step 3.

### Step 4. Prove or reject the starvation (the decisive step)

**Goal:** measure the victim's runnable waits, see who held its core during them, and read the verdict.

```bash
python3 $TOOLS/runq_wait.py $WORK/all.txt $VICTIM --top 12 $PM
```

It prints, in order:

1. **Identity**: name, tid(s), prio, `pinned or always placed on cpu X` (or `ran on cpus a-b`), `run R%, wait W% of the X s that hold events`.
2. **Wait distribution**: for woken waits, preempted waits and all: `count  p50  p90  p99  max  total  share`.
3. **Longest waits**: `start  ms  kind  cpu  idle-other  occupants of that cpu` — for each long wait, the threads that held the core meanwhile (name, tid, prio, ms) and how idle the other cores were during it.
4. **Competitors**: every thread that held the victim's core while it waited, ranked by ms, with its priority class relative to the victim (`same` / `better` / `worse`), then `by class: same .. ms, worse .. ms, better .. ms` and `N distinct same-priority competitors`.
5. An optional **NOTE** line, then the **VERDICT** line, a **second line** about the other CPUs, and a **FIX HINT**.

The verdict strings are fixed. Quote the one you get:

| Line | Meaning |
|---|---|
| `VERDICT: STARVED BY CROWD: same-or-worse-priority threads held cpu X for M ms (P% of its waiting); N distinct threads at prio <label>` | **This fault.** The victim's waits are long and frequent, and ≥ 60% of its waiting time was under threads of its own class or worse. `N` is the crowd that actually held the core |
| `VERDICT: STARVED BY HIGHER PRIORITY: <name> tid T prio <label> held cpu X for M ms (P%)` | Starved, but by a real-time or better-priority thread. Different fix (Step 5) |
| `VERDICT: MIXED - same-or-worse P1%, higher-priority P2%, cpu idle/other P3% of its waiting (...)` | Starved, but no single class dominates. Report all three shares |
| `VERDICT: STARVATION PRESENT BUT MILD - waits are P% of its time, p99 X ms, longest M ms, N waits >= 10 ms; the crowd on cpu X is K distinct same-prio threads. Report it; call it the fault only if the operator named this thread or its deadline is under M ms` | Real waits, under the bar for an unprompted fault call. Write the numbers down; it is the verdict only when the operator named this thread |
| `D-state: P% of its time, longest block M ms - its biggest delays are D-state blocks, not runnable waits - run wait_chain.py (9_syscall_stall) before blaming the crowd` (after the identity line) | The thread is mostly **blocked**, not waiting for a CPU. Go to Step 5 (a) now |
| `VERDICT: NOT STARVED - waits are P% of the slice, p99 X ms, longest M ms, N waits >= 10 ms` | Below the thresholds. **Stop** on this candidate |
| `VERDICT: VICTIM NOT SEEN - '<x>' never appears in this slice` | Wrong name or tid. Check `thread_top.py` |
| `NOTE: the victim already outranks the threads it waited behind (prio A vs B): raising its priority will not help; the remaining waits are CFS slice granularity (max X ms)` | Printed before the verdict when the threads it waited behind are **worse** than it. Then CROWD is never given |
| `OTHER CPUS WERE IDLE K% OF THE TIME IT WAITED (placement/affinity, not a full host)` | Second line. The box had room; the victim was placed badly |
| `HOST SATURATED: all CPUs busy >= 90%` | Second line. Not this fault; hand to `2_noisy_neighbor` |
| `other CPUs idle K% while it waited; busy over the slice: cpu0 ..%, ...` | Second line when neither of the above holds |
| `trace holes: ...` | Waits over lost data were left out. Say so in the report |

**The thresholds, and where they come from.** A thread is **starved** (the fault, unprompted) when its longest runnable wait is **≥ 25 ms** AND its runnable waits are **≥ 6%** of the time that holds events. It is **present but mild** when the longest wait is ≥ 10 ms or it had ≥ 3 waits of 10 ms or more without reaching that bar. The class split needs ≥ 60% of the waiting time under one class. Why the bar is this high: starvation is relative to a deadline the trace does not know; on the healthy control card the app thread waits 20 ms, 23 times, ~5% of its time - nobody calls that a fault - while the two real cases sit at 30-33 ms and 9-10%. Calibration (partner case 1, anonymised):

- Two line-card traces, 4 cores each, the comms Tx thread at nice 0 on core 2: longest waits **30–33 ms**, **9–10%** of its time waiting, 7 and 26 waits ≥ 10 ms, **92–93%** of the waiting under same-priority threads, **66–84** distinct same-priority competitors, the other cores idle **45–63%** of that time. Verdict STARVED BY CROWD. The engineers' fix was nice −10 on that thread.
- A third card where the same thread had already been raised to nice −20: longest wait **5.6 ms**, 0 waits ≥ 10 ms, 4.6% waiting, and every thread it waited behind was worse than it. Verdict NOT STARVED with the NOTE. The engineers had also found that raising it did not help there; the real cause was a sibling's long system call (blueprint 9).

Decide:

- **STARVED BY CROWD** with `OTHER CPUS WERE IDLE`: this fault. Write down the numbers and go to Step 5.
- **STARVED BY CROWD** with `HOST SATURATED`: the whole box is short of CPU. Hand to `2_noisy_neighbor` (cpu_saturation) and **stop**.
- **STARVED BY HIGHER PRIORITY**: go to Step 5; the fix is different and the report must name that thread.
- **MIXED**: go to Step 5 and report the shares; say the cause is not single.
- **NOT STARVED**: this candidate is fine. Try the next candidate from Step 3. If none is starved, report "no CPU starvation found" and **stop**. Do not write "no fault": this blueprint looks for one cause only.

```bash
WAIT_MAX=<ms>  WAIT_SHARE=<%>  WAIT_GE10=<count>
CROWD_MS=<ms>  CROWD_SHARE=<%>  CROWD_N=<distinct same-priority competitors>
IDLE_ELSEWHERE=<%>
TOP_COMPETITORS="<name tid prio> ; <name tid prio> ; <name tid prio>"
```

**Next:** Step 5.

## Part 5. Limits of this blueprint

- It confirms or rejects one cause: one thread starved of its core by same-or-higher-priority threads. If a step points elsewhere, it stops and tells you so. It does not diagnose that other cause.
- It cannot read the nice value as a setting, the thread's affinity mask, or the SMT topology. It reads priorities from `sched_switch` and placement from where the thread was seen.
- It works on one slice over the whole trace. A fault that lasts under a second inside a long, otherwise healthy trace is diluted; cut a shorter slice around the time of interest and run Steps 3–4 again.
- The thresholds (25 ms and 6% for the fault; 10 ms or 3 waits for "mild"; 60% class share; 80% outrank) come from four labelled traces of one box family: two faults, one healthy control, one card whose waits were a stall's consequence. They are first-pass. On a box with many cores or many real-time threads, compare with a healthy trace of the same box before you commit.
- It does not see the application symptom. A line card counts its drops in its own software; the kernel trace holds the cause (the waits), not the drop.
- Trace holes (snapshot buffers, discarded events) are left out of every number, and the tools say so. A trace that is mostly holes gives weak numbers; say so.
- Without a pid context, a state dump, or fork events, threads cannot be grouped into processes. The verdict still names the thread, which is what the fix needs.

---

## Appendix B. One solved case

This is how one investigation went (partner case 1, in rough, anonymised terms). Read your own slices by comparison with your own box, not against this story.

- **Trace:** a 4-core telecom line card, a 70 s capture in snapshot mode holding about 6.5 s of events, no lost events. No pid context on the events; `pidmap.py` mapped about 570 threads into 200 processes.
- **Step 3:** `thread_top.py` showed core 2 with about 80 distinct threads, about 75 of them at prio 120 (nice 0), against 20–30 per core elsewhere. Core 2 was the busiest core. The comms Tx thread sat at nice 0, on core 2 only, with a small run share and several waits above 10 ms.
- **Step 4:** `runq_wait.py` on that thread: 9% of its time waiting, longest wait 33 ms, 7 waits ≥ 10 ms. 93% of that waiting was under same-priority threads — a polling thread, a status thread, a receive thread, all at nice 0, all of the same process — 66 distinct ones. The other three cores were idle 63% of the time it waited. Verdict **STARVED BY CROWD**, second line **OTHER CPUS WERE IDLE 63%**.
- **Step 5:** `wait_chain.py`: no long blocks; 100% of its wakeups came from `softirq NET_RX` — it is a packet path, and it was waiting for the CPU, not blocked. `kthr%` on core 2 was 0. No real-time thread held the core for more than a few percent.
- **A second card** of the same family, a 27 s span of events: the same thread, 10% waiting, longest 30 ms, 26 waits ≥ 10 ms, 92% under 84 same-priority threads, core 2 at 86% busy against 31–47% on the others. Same verdict.
- **The negative control:** a third card where the thread had already been raised to nice −20. Longest wait 5.6 ms, no wait ≥ 10 ms; every thread it waited behind was at nice 0, worse than it. The tool printed the NOTE and **NOT STARVED**. That matched the engineers: raising the priority there had not helped, because the real cause was a sibling thread's 50 ms `clone` (blueprint 9).
- **Check afterwards:** the engineers' fix for the first two cards was the one the tool suggests — raise the thread to nice −10. The symptom (packets dropped by the card's own traffic shaper) was counted in application software; the kernel trace showed the cause, not the drop.
