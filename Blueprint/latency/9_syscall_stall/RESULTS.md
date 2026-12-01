# Blueprint 9 results

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



### Step 1. Check the trace

**Goal:** know when the trace starts and ends, whether it is healthy, and whether it holds system calls.

```bash
python3 $TOOLS/idx_summary.py $TRACE > $WORK/summary.txt
cat $WORK/summary.txt

DAY=$(awk '/^date \(UTC\)/ {print $4}' $WORK/summary.txt)
TRACE_START=$(awk '/^trace start/ {print substr($4,1,8)}' $WORK/summary.txt)
SECS=$(awk '/^duration/ {print int($3)+2}' $WORK/summary.txt)
echo "DAY=$DAY TRACE_START=$TRACE_START SECS=$SECS"

grep -a -o '"type":"event-record-class"[^{]*"name":"[^"]*"' $TRACE/metadata \
  | sed 's/.*"name":"//; s/"$//' | sort -u > $WORK/event_names.txt
grep -c -E '^(compat_)?syscall_entry_' $WORK/event_names.txt
grep -x -E '(compat_)?syscall_(entry|exit)_clone|sched_(switch|waking|wakeup)|sched_process_fork|lttng_statedump_process_state' $WORK/event_names.txt
```

Read it:

- **Health.** `lost events` and `time gaps` tell you where data is missing. The tools detect holes on their own and leave those stretches out, but write them down for the report.
- **Snapshot captures.** Line cards often record in snapshot mode: the trace spans 30–180 s but holds events for only the last 6–30 s. The tools print `note: events cover only X s of the Y s slice (snapshot-style trace)` and use the real span. Read the numbers against that span.
- The first `grep -c` must print a number well above 0: the count of system-call event types. If it prints `0`, **stop**: the trace has no system-call events and this blueprint cannot be applied. Say so; `8_cpu_starvation` and `10_irq_imbalance` still can.
- If `sched_switch` is missing, **stop** as well.
- If the metadata grep lists nothing (CTF 1.8 text metadata, older LTTng), run `grep -a -o 'name = "[^"]*"' $TRACE/metadata | sort -u` instead.

**Next:** Step 2.

### Step 3. Find the stall (the decisive step)

**Goal:** find the thread stuck inside one call, measure the call, and see who paid for it.

```bash
python3 $TOOLS/syscall_stall.py $WORK/all.txt --min-ms 10 --top 20 $PM
```

It prints, in order:

1. **A per-syscall table**: `syscall  class  count  p50_ms  p99_ms  max_ms  sleep%  unmatched`. `class` is WAIT or WORK. `sleep%` (WORK rows only) is the share of the call's time spent in S-state sleep; a WORK row with `sleep%` near 100 is a driver waiting, not a stall.
2. **Two lines of things left out**: `WORK-class calls >= 10 ms that were sleeping (>= 90% S-state, left out as waits): ioctl x300 (max 7296.8 ms, <thread>)` and `tracer's own activity (left out): sync_file_range2 x1 (max 199 ms wall, 175 ms D) by lttng-consumerd`.
3. **The stall table**, headed `stalls >= 10 ms (on-CPU + D inside one WORK-class call, or a D-state thread frozen by it): top N of M`, with columns `start  wall  on-CPU  D  sleep%  froze_ms  thread | syscall | args`. It is ranked by `froze_ms` (the longest D-state block of a thread the call froze) first, then by `on-CPU + D`. For `clone` the args column decodes the flags: `0x100011 = fork of the whole address space (no CLONE_VM) - slow for a big multithreaded process, and it holds the memory lock the siblings need`, `0x4111 = vfork-style (CLONE_VM|CLONE_VFORK): no address-space copy, fast`, `0x3d0f00 = new thread (CLONE_THREAD|CLONE_VM)`.
4. **`repeat:`** how often the top staller's call recurs.
5. **The impact of each top stall**: `sibling <name> tid N: X ms on-CPU during the stall vs Y ms expected  <- STARVED` for the threads of the same process (STARVED = under 25% of expected, when expected is ≥ 1 ms), then `frozen in D and released by the caller: <name> tid N blocked X ms`, then `also woken by the caller (S-state: their own timers / condvars, not freezes): ...`.
6. **The verdict** in CAPS, plus a line about the long WAIT-class calls.

The verdict strings are fixed. Quote the one you get:

| Line | Meaning |
|---|---|
| `STALL: <thread> tid N spent X ms in <syscall> (A ms on-CPU + B ms D; <flags decode>) - n times, every ~Z s; it froze K threads in D for up to X ms (names); siblings starved: names; released at exit: name (X ms blocked)` | **This fault.** The top row of the stall table, with its period (`n times, every ~Z s`, `2 times, Z s apart`, or `once`), the threads it held in D, the siblings that got no CPU, and who it released |
| `STALL: ... (A ms on-CPU + B ms D, P% sleeping; ...) - ...; it froze K threads in D ...` | The staller itself mostly slept inside the call, but a thread sat in D during it and was woken by it: the memory-lock signature still holds. Report both facts |
| `STALL: ... - once; during it: no sibling or freeze effect measured` | A real long call, but nobody else paid. Report it as a finding on that thread only |
| `NO WORK-CLASS SYSCALL >= 10 ms (longest on-CPU+D inside one call: <syscall> X ms of a Y ms call by <thread>)` | No stall. **Stop**: this is not the fault. The longest call is named so you can say what you checked |
| `long waits are in WAIT-class calls (poll/futex/...) = normal sleeping, not a stall (longest: <call> X ms by <thread>, 100% asleep)` | Always printed. Says that the long calls are waits |
| `long waits are in sleeping inside WORK-class calls (ioctl) = normal sleeping, not a stall (longest: ...)` | The long WORK-class calls were drivers sleeping. Not a stall |
| `trace holes: ...` | Intervals over lost data were left out. Say so in the report |

**The rule, and where it comes from.** A call is a **stall** when its **on-CPU + D time inside the call is ≥ 10 ms** (`--min-ms`), or when the call is ≥ 10 ms long and **held a dependant in D-state for ≥ 10 ms** that it then woke. Time asleep in S inside the call never counts. `lttng*` threads never count. Calibration (partner case 2, anonymised):

- A 4-core line card, a 33 s capture holding about 10 s of events. A status-polling thread ran `system("ping ...")` — a `clone` with flags `0x100011` — twice in that span, 2.3 s apart: **56.6 ms** and **69.6 ms** wall, **47 ms on-CPU** each (the page-table copy), 0 ms D, 0% sleep. Each call **froze 3 threads in D for up to 49.4 ms**: the comms Tx thread (46.8 and 48.5 ms in D), a timer thread and a monitor thread; 3–5 siblings were marked STARVED (0–0.3 ms on-CPU against 2–7 ms expected). Verdict STALL on that `clone`. The engineers had measured the same call at 53.6 ms, every 7–8 s under load, and fixed it with `posix_spawn` (1.9 ms); the drops went to zero.
- Four other cards of the same family: the only long WORK-class calls were `ioctl` sleeps of 1–30 s (100% S-state; drivers waiting) and the tracer's own flushes. The tool listed them under "sleeping inside" and "tracer's own activity" and gave no STALL — or named a small, real, unrelated one (see below).

Read it:

- **A STALL in `clone` with `0x100011`, from a thread of a big process, with `it froze K threads in D` and `siblings starved`:** this fault. The fix is in Step 7. Write down the staller, the call, the length, the period, the frozen threads.
- **A STALL in `ioctl` / `write` / `mmap` with D-state time:** also a real stall, on that call. Report it. Read the `froze` clause to see who paid: it names who sat in D because of it. Measured on a second card: `STALL: a base thread spent 364.2 ms in write (0.1 ms on-CPU + 364.1 ms D; fd=36, count=4) - 6 times, every ~4.3 s; it froze 1 thread in D for up to 249.1 ms (systemd-journal)` — a 4-byte write to a device file blocking in D. That is a genuine finding to report, but a D-state stall whose frozen dependant is **not a latency-critical thread** does not by itself explain a comms-path symptom. Say what it froze, and keep looking for the symptom's cause if the frozen thread is not on that path.
- **A STALL with `no sibling or freeze effect measured`:** a slow call that hurt only its own thread. Report it as a minor finding unless that thread is the one the operator complained about. Measured: run stand-alone on a card whose only long call was a 24 ms D-state `write` with nobody frozen, the agent still answered `fault_type: syscall_stall` at confidence 0.55 - wrong. The rule for the verdict fields: no frozen dependant AND under 50 ms → `fault_type: normal`, the call described in `what_is_wrong` as a finding, `culprit_thread`/`victim_thread` empty.
- **`NO WORK-CLASS SYSCALL >= 10 ms`:** not this fault. **Stop** and report what the longest call was. Say so plainly; do not write "no fault" — this blueprint looks for one cause only.
- The `sleeping inside` line can be long (hundreds of `ioctl` sleeps). That is the box's normal life. Do not report those as stalls.

Write down:

```bash
STALLER=<thread name or tid>      # the thread in the top row
CALL=<syscall>  FLAGS=<decode>    # e.g. clone, 0x100011 = full fork
STALL_MS=<wall> ONCPU_MS=<on-CPU> D_MS=<D>  REPEAT="<n times, every ~Z s>"
FROZEN="<name tid ms> ; <name tid ms>"      # from the froze clause
STARVED="<name> ; <name>"                   # siblings marked STARVED
VICTIM=<the frozen thread the operator cares about, tid or name>
```

**Next:** Step 4.

### Step 4. Confirm it from the victim's side

**Goal:** show that the victim's long blocks end exactly when the staller comes out of that call.

```bash
python3 $TOOLS/wait_chain.py $WORK/all.txt $VICTIM --top 12 $PM
```

It prints the victim's blocked time (total, share, count, p50, max) and the calls it was blocked in; the blocked time **by waker**, over all blocks and over the long blocks (≥ 10 ms) — routine packet and timer waits dominate the total and would hide the stall; the longest blocks one by one (`start  ms  state  woken by | waker was inside`, e.g. `48.5  D  <staller> tid N prio 120 (nice 0) | clone for 49.2 ms (49.2 ms on-CPU+D)`); and verdict lines.

| Line | Meaning |
|---|---|
| `BLOCKED MOSTLY ON <waker> (P% of long-block time; Q% of all blocked time)` | The thread that released the victim from its long blocks. `Q%` is usually small: the victim's *total* sleep is packets and timers; its *long* blocks are the stall |
| `THE WAKER WAS STUCK IN <syscall> FOR MOST OF THE LONGEST BLOCKS (<waker>; P% of the top-5 block time overlaps that call)` | **The confirmation.** The victim's longest blocks sit inside the waker's call, and that call was on-CPU or in D (a sleeping call never earns this line) |
| `BLOCKED ON INTERRUPTS/SOFTIRQ (network or timer driven): P% of N wakeups come from interrupt context` | The victim's *ordinary* wakeups are packets and timers. On its own, this means a normal packet path — not a fault |
| `NO LONG BLOCKS (max X ms; the victim is not being held off the CPU by anyone)` | The victim is never blocked for long. **Not this fault.** If it is late, it is waiting for a CPU (`8_cpu_starvation`) or simply busy |

Decide:

- **`BLOCKED MOSTLY ON <staller>` + `THE WAKER WAS STUCK IN <call>`**, with the longest blocks in **D** and the same length as `STALL_MS`: confirmed. Go to Step 5.
- **`NO LONG BLOCKS`** on every candidate victim, while Step 3 did print a STALL: the stall is real but it did not block that thread. Report the stall with the threads it *did* freeze (Step 3's list), and say the operator's thread was not among them.
- **`BLOCKED MOSTLY ON <other thread>` in a WAIT-class call** (`futex`, `poll`): the victim waits for a message or a lock from that thread, not for a stuck call. Hand to `11_priority_inversion` if the waker was runnable-but-not-running, otherwise run `wait_chain.py` on the waker.

```bash
BLOCK_MAX=<ms>  BLOCK_STATE=<S or D>  WAKER="<name tid prio>"  WAKER_CALL="<call> for <ms>"
```

**Next:** Step 5.

## Part 5. Limits of this blueprint

- It confirms or rejects one cause: one thread stuck inside one WORK-class system call, and the threads that froze because of it. If a step points elsewhere, it stops and tells you so. It does not diagnose that other cause.
- It needs the system-call events. A trace recorded without `--syscall` cannot be judged.
- It sees the call's boundaries and the scheduler's view inside it (on-CPU, D, S). It does not see *which* kernel lock was held or *which* function was slow; "the memory lock" is inferred from `clone` flags plus siblings in D. A kernel function profile (ftrace `function_graph`, kprobes) is the next instrument if that matters.
- The `sleep% ≥ 90%` rule that sets driver waits aside is a first-pass number from five traces of one box family. A driver that spins briefly between sleeps could slip under it; check the `sleep%` column yourself when a call looks suspicious.
- The impact block needs a pid map or pid context to say "siblings"; without one it still says who was frozen and released.
- Trace holes (snapshot buffers, discarded events) are left out of every number, and the tools say so. A trace that is mostly holes gives weak numbers; say so.
- It does not see the application symptom. A line card counts its drops in its own software; the kernel trace holds the cause (the blocks), not the drop.

---

## Appendix B. One solved case

This is how one investigation went (partner case 2, in rough, anonymised terms). Read your own slices by comparison with your own box, not against this story.

- **Trace:** a 4-core telecom line card, a 33 s capture in snapshot mode holding about 10 s of events, no lost events. No pid context on the events; `pidmap.py` mapped about 570 threads into 200 processes. The userspace is 32-bit, so every call is a `compat_syscall_*` event.
- **The complaint:** the card dropped a small share of packets under load. Raising the comms Tx thread's priority had already been tried (it sat at nice −20) and had not helped — blueprint 8 on this trace correctly says NOT STARVED.
- **Step 3:** `syscall_stall.py` set 300 `ioctl` calls aside as "sleeping inside" (the longest 7.3 s, 100% S — drivers waiting), and the tracer's own `sync_file_range2` flushes (175 ms of D) on their own line. The stall table's top rows were two `clone` calls by a status-polling thread, `0x100011` (a full fork): 56.6 ms and 69.6 ms wall, about 47 ms on-CPU each, 2.3 s apart. Each had frozen three threads in D for up to 49 ms — the comms Tx thread (46.8 and 48.5 ms in D), a timer thread and a monitor thread — and three to five siblings of the same process got almost no CPU meanwhile. Verdict **STALL** on that `clone`.
- **Step 4:** `wait_chain.py` on the comms thread: 100% of its long-block time was released by the status thread, and the longest blocks (48.5 ms and 46.8 ms, both in D) sat inside that thread's `clone` call of 49–53 ms, 94% overlap. The rest of its sleep — thousands of short blocks — came from `softirq NET_RX`: a packet path, as expected.
- **Step 5:** the comms thread was not starved (`runq_wait.py`: longest runnable wait 5.6 ms). The frozen threads showed D-state time, not runnable waits. The `clone`'s on-CPU share ruled out a sleeping driver; the staller was not the tracer.
- **Step 6:** the pid map put the status thread and the comms thread in the same process (about 190 threads). The child the fork produced ran `sh` and then `ping`: the status thread was calling `system("ping ...")` to test reachability.
- **Check afterwards:** the engineers had measured the same `clone` at 53.6 ms with a trace viewer, every 7–8 s under load, and found the `system()` call in the status code. Their fix was `posix_spawn` (`clone_flags` `0x4111`, 1.9 ms), and the packet loss went to zero. Raising the comms thread's priority could never have helped: it was not waiting for a CPU, it was held by a kernel lock.
- **The negatives:** on four other cards of the same family the tool found no stall of this kind — only `ioctl` sleeps (1–30 s, 100% S) and the tracer's flushes, both set aside. On one of them it found a genuine but unrelated stall: a 4-byte `write` to a device file blocking 364 ms in D, six times, every 4.3 s, freezing the system journal thread for up to 249 ms. Real, reported, and not on the comms path.
