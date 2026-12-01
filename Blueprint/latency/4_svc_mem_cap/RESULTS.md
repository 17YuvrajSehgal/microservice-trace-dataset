# Blueprint 4: the large-request verdict of `mem_pressure.py` on all v2 runs (tool only, 17-11-2026)

Every v2 run of both applications (304): one 30 s slice (`sched_switch|syscall_entry_mmap`)
that starts 2 s before the injection (normal runs: 98 s after the trace start). SLURM job
2879026 on Trillium (one node, 16 min). Outputs: `work/dx_check/sweep_am/*.mem.out`.

| runs | verdict | the request |
|---|---|---|
| `anomaly_mem` Sock Shop, 8 | ONE LARGE MEMORY REQUEST | `stress-ng-vm`, 34.5 GB (aggressive) or 28.2 GB (subtle), then 13.3-26.5 s of CPU |
| `anomaly_mem` Train Ticket, 8 | ONE LARGE MEMORY REQUEST | `stress-ng-vm`, 22.0 GB, then 17.8-27.6 s of CPU; 2 to 4 processes made the request (restarted) |
| all other runs, 288 | NO LARGE MEMORY REQUEST | no request of 256 MB or more |

16 of 16, 0 false alarms in 288. The bar is 4 GB.

Not shown by this check: that the host was short of memory. On Sock Shop the reclaim events
show it (README Step 3). The Train Ticket traces have no reclaim events.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



### 1.2 What it looks like in a kernel trace

The key event is named `mm_vmscan_memcg_reclaim_begin/end`. **"memcg" means the reclaim happens because of a CGROUP limit** — the container's own wall. When the whole MACHINE is short of memory the kernel uses different events (`mm_vmscan_direct_reclaim_*`, and the `kswapd` kernel thread runs). The event name alone separates "this container's limit" from "the host is full".

For the squeezed container (the **victim**):

- **Reclaim, thousands of times.** Measured on one squeezed run: 9,224 memcg reclaims by one process in 32 seconds. The fault-free baseline had exactly zero.
- **The same data read from disk again and again.** The victim re-read 5.4 GB for a 1 GB working set — more than five times over. The baseline read 1.07 GB: once, plus read-ahead.
- **The work takes several times longer.** The same job: 8.5 s free, 32.4 s squeezed (and across five repeats the slowdown was about 4.7x).
- **Deaths, under the hard limit only.** The killed process exits INSIDE its own final reclaim — measured gap 0.02–0.37 ms on three kills. A process that merely finishes under pressure exits 8–48 ms after its last reclaim (five runs). The gap tells kill from finish.

One warning, measured: **the victim looks like a slow-disk victim.** Its threads sit in disk-type sleep (`D`) in both cases — 0.87 squeezed against 0.66 on a cold-cache baseline — because refaulting IS disk reading. `D` alone cannot tell a memory limit from plain disk work. The reclaim events and the re-read ratio can.

**Two traps that make readers miss a real cap — read these, they cause most misses:**

- **A heap-heavy workload reclaims but barely re-reads.** The "reads the same data many times over" signature is the **file-cache face only**. A service whose memory is mostly **anonymous** — a JVM or any managed runtime holds its heap as anonymous pages, not file cache — has almost nothing to refault from disk, so under a cap it **reclaims hard while disk reads stay LOW**. Low (or near-zero) reads *with* memcg reclaim is the **anonymous / hard face**, NOT evidence against a cap. The decisive signal is the reclaim itself, above baseline, in one container — never withhold the verdict because the re-read storm is missing.
- **The cap's cascade looks like a "scenario change".** When a cap bites hard the squeezed service stalls, or its process is killed, so it stops serving and its callers fall idle — producing a **broad drop in scheduling / network activity across the whole trace**. That collapse is the *consequence* of the cap, not a separate "workload teardown", "process-population change", or "scenario transition". Do not stop at "activity collapsed" and blame whichever cohort went quiet; find the container doing **memcg reclaim** and attribute the collapse to it. A container whose processes churn threads and **exit during, or within ~1 ms of, their own memcg reclaim** is the hard cap killing them — read that as the kill, not as the service shutting itself down.

### Step 3. Look for reclaim

**Goal:** find out whether a memory limit is biting at all, and whose. This is one tool call per slice, and it is the decisive measurement — run it before anything else.

Cut two or three slices inside the window and one before it, keeping the memory events:

```bash
bash $TOOLS/extract_slice.sh $TRACE $DAY <baseline_t> 10 $WORK/m_base.txt  "$MEMEV"
bash $TOOLS/extract_slice.sh $TRACE $DAY <fault_t1>   10 $WORK/m_f1.txt   "$MEMEV"
bash $TOOLS/extract_slice.sh $TRACE $DAY <fault_t2>   10 $WORK/m_f2.txt   "$MEMEV"

python3 $TOOLS/mem_pressure.py $WORK/m_base.txt 10
python3 $TOOLS/mem_pressure.py $WORK/m_f1.txt   10
python3 $TOOLS/mem_pressure.py $WORK/m_f2.txt   10
```

`mem_pressure.py` prints three sections: who reclaimed (container-limit or host), who read from disk, and which processes started or died.

Decide:

- **CONTAINER-LIMIT reclaim (memcg) on one container's processes, above the baseline:** this is the **decisive finding — a memory cap is confirmed.** You do NOT need any other signature to call it a cap; the remaining steps only tell you WHICH FACE (soft slowdown vs hard kill) and add supporting numbers. Commit to the memory-cap diagnosis now. `mem_pressure.py` prints a **`VICTIM CONTAINER = pid_ns N`** line — that pid_ns IS the capped container (memcg reclaim fires inside the cgroup that hit its own limit), so read the victim's container **straight off that line**, not from CPU-usage correlation. Write down the victim pid and its pid_ns. Go to Step 4.
- **HOST-pressure reclaim (direct reclaim, kswapd) instead:** the machine is short of memory, not one container. That is a different fault (host memory pressure). Before you report it, **name who took the memory** - one more slice:
  ```bash
  bash $TOOLS/extract_slice.sh $TRACE $DAY $WINDOW_START 30 $WORK/m_start.txt "$MEMEV"
  python3 $TOOLS/mem_pressure.py $WORK/m_start.txt 30
  ```
  Read the section `Large memory requests`. A consumer asks for its memory **once, when it starts**, so the slice must begin at the start of the window (if it shows nothing, cut the 30 s before). One process with a single request of many GB there is the consumer: report it by name, pid and `pid_ns`. Measured on 8 host-memory runs: one `stress-ng-vm` request of 28.9 or 35.3 GB in each, and no request of 256 MB or more in any slice before the fault. The table `Who was allocating when the host ran short` lists who **suffers** (every process that allocates under pressure), not who took the memory. The tool ends that section with one line: `VERDICT: ONE LARGE MEMORY REQUEST: <comm> (pid P, pid_ns N) asked for X GB in one request, then used T s of CPU in the rest of the slice` (the CPU time is the process touching its pages), or `VERDICT: NO LARGE MEMORY REQUEST`. The bar is 4 GB in one request. If the same program asks again under a new pid, the line says it was restarted. Use `fault_type` `anomaly_mem` for this verdict. Then report host memory pressure with the consumer and **stop**.
  **Host reclaim comes in bursts.** Measured on one run: reclaim at 15, 50 and 110 s into the fault, nothing at 5, 30, 70 and 90 s. One quiet slice does not clear the host - sample three or four slices across the window.
- **No reclaim in the slices you sampled:** reclaim can be **intermittent** — a subtle cap reclaims in bursts, and a hard cap may burst once and then the victim stalls or dies. Before concluding anything, use Step 2's `--rate` view to find where the `mm_vmscan` events concentrate and **sample there**; reclaim above baseline in *any* in-window slice confirms the cap. Only after you have sampled where the events actually are, if there is still **no memcg reclaim anywhere**, report "no memory-limit pressure found" and **stop**. Do not write "no fault" — this blueprint does not look for other kinds of faults. If the victim you were asked about waits for the CPU instead, hand the case to the CPU-cap blueprint.

```bash
VICTIM=<pid>             # the process doing memcg reclaim
BASE_START=<HH:MM:SS>
FAULT_START=<HH:MM:SS>
```

### Step 5. Measure the damage: the re-read ratio (the FILE-CACHE face only — optional)

**This step confirms the file-cache face; it is NOT required to confirm the cap.** The cap is already
confirmed by Step 3's reclaim. If the victim's memory is anonymous (a JVM / managed-runtime heap),
there is little file cache to refault, so reads stay low and this step shows little — that is the
**anonymous / hard face**, not a reason to doubt the cap. Only expect a big re-read ratio when the
squeezed memory is file cache. Never downgrade the diagnosis because this number is small.

**Goal (when it applies):** show the refault storm with a number. The squeezed container's cache keeps being evicted, so it reads the same data from disk again and again.

Read the "Disk reads" section of `mem_pressure.py` for the victim, in the fault slices and the baseline:

- **Squeezed (measured):** the victim read **5,369 MB** against a 1 GB working set — more than 5 passes — while reclaiming 9,224 times.
- **Baseline (measured):** the same job read **1,074 MB** — one pass of the 1 GB file, plus read-ahead — with zero reclaim.

The signature is reads **far past the size of the data being worked on**, together with reclaim. One pass of reads with no reclaim is just a cold cache.

If the job's data size is unknown, compare the victim's read MB per 10 s slice against the baseline slice: the squeezed case repeats, the healthy case reads once and stops.

### Step 6. Confirm what the victim's time went to

**Goal:** a second, independent view of the same story, from the scheduler.

```bash
bash $TOOLS/extract_slice.sh $TRACE $DAY $BASE_START  10 $WORK/baseline_slice.txt
bash $TOOLS/extract_slice.sh $TRACE $DAY $FAULT_START 10 $WORK/fault_slice.txt
python3 $TOOLS/sched_budget.py $WORK/baseline_slice.txt 10 $VICTIM
python3 $TOOLS/sched_budget.py $WORK/fault_slice.txt    10 $VICTIM
```

Read the victim's row:

- **`D` (disk-type sleep) is high, `wait` for the CPU is low.** The victim is sleeping on refault reads, not starved of CPU.
- **Careful — `D` is high on a cold-cache baseline too** (measured: 0.87 squeezed against 0.66 cold baseline). `D` supports the story; it does not prove it. The proof is Step 3's reclaim plus Step 5's re-read ratio.
- If instead `wait` is high and `D` is low, the victim's problem is the CPU — hand the case to the CPU-cap blueprint and **stop**.

## Part 5. Limits of this blueprint

- It confirms or rejects one cause: a cgroup memory limit on one container, in either face. It stops and says so when the evidence points at host pressure, plain disk, or the CPU.
- It needs `mm_vmscan_memcg_*` events. Without them the verdict is much weaker — only re-reading and deaths remain, and both have innocent explanations.
- On a trace with no `mm_vmscan_*` events at all (measured: every Train Ticket run), reclaim is invisible. `Large memory requests` still names a consumer (8 of 8 host-memory runs there, one request of 22.5 GB each), but nothing in the trace then shows that the host was actually short of memory. The `kswapd active` line is not proof either: it also appears on fault-free runs of that system (92-483 events per 30 s).
- **The large-request verdict, measured on all 304 v2 runs** (17-11-2026, `RESULTS.md`): 16 of 16 host-memory runs (22.0-34.5 GB in one request, 13-28 s of CPU after it in a 30 s slice), 0 of the other 288, where no request reaches 256 MB. The slice must start at the injection: a later slice has no request in it. On Train Ticket 2 to 4 `stress-ng-vm` processes make the same request within 30 s, so the consumer is restarted there; the trace does not say why.
- It cannot read the limit's value. The CPU blueprint can estimate its quota from the ceiling; there is no memory equivalent in the trace.
- Swap changes the hard-limit face: with swap, anonymous memory is reclaimable and the kill becomes a slowdown. The measured numbers here come from machines with no swap.
- The kill-gap rule (under ~1 ms = killed, 8 ms or more = finished) was measured on 8 runs of one workload on one machine. Treat the 1 ms line as a rule of thumb, not a law.
- A single death with no reclaim nearby says nothing about memory. Processes exit all the time.
- The re-read ratio needs the working-set size, or a baseline slice, to mean anything.

---
