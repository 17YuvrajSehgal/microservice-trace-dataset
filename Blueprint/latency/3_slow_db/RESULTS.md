# Blueprint 3 results (tool only, 23-11-2026)

Not a sweep on all runs. One question only: what do the victim's connections and its
sleep look like before and during the fault, on our labelled `slow_db` runs (Sock Shop,
delay added at the proxy in front of the catalogue database; the victim `app` is a Go
service). Asked because the first agent run ended inconclusive on two reading rules.

`sock_lag.py`, `sleep_where.py`, `sched_budget.py` on a 10 s slice 40 s before the
injection and a 10 s slice 50 s after it (`dep_slice.sh`). Trillium login node, one run at a
time. Outputs: `work/dx_check/sdb/*.v2`.

| | 5 aggressive runs (500 ms, jitter 100) | subtle r1 (60 ms, jitter 20) |
|---|---|---|
| victim, baseline: p50 of its 10 busiest connections | 0.5-15.3 ms | 0.8-18.5 ms |
| victim, baseline: p50 of all connections together | 1.0-1.1 ms | 1.3 ms |
| victim, fault: p50 of its 10 busiest connections | 467-553 ms, all 10 in that band | 59.6-65.5 ms, all 10 |
| victim, fault: p50 of all connections together | 413-421 ms | 50.6 ms |
| connection numbers (fd) seen in both slices | 0 or 1 of 10 | 3 of 10 |
| the database's own p50 in the fault slice | 494-505 ms | 61.2 ms |
| victim threads asleep in `locks`, baseline -> fault | 9.2-10.2 -> 8.6-10.5 | 10.21 -> 8.98 |
| victim threads asleep in `sock_read`, both slices | 0.00 | 0.00 |
| victim `wait` for the CPU, baseline -> fault | 0.17-0.20 -> 0.04 | 0.36 -> 0.32 |
| victim `D`, both slices | 0.00 | 0.00 |

What this means for the reading rules:

- **The connection numbers change.** The service opens new database connections while its
  old ones wait. "The same fd against its own baseline" cannot be checked. What holds: at
  baseline every busy connection is fast; in the fault a group of connections sits in one
  narrow band, and the band is the added delay.
- **A Go victim sleeps in `locks` all the time**, about 10 threads, and not in `sock_read`.
  The number does not rise in the fault. Sleep in `locks` is a sign against this fault only
  if it rises against the victim's own baseline.
- `sock_lag.py` lists the 10 connections with the most waiting time, and with `all` the 10
  processes with the highest p50. A victim that is fast at baseline is not in the baseline
  `all` table.

Not usable: subtle r2 and r3. The script picked the victim as the `app` process with the
most answers in the fault table, and at 60 ms the real victim was not in that table, so
another service was measured.

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



### Step 3. Find the victim with the gap census

**Goal:** find who is waiting for answers. The CPU tools cannot see this victim; the census can.

Cut one baseline slice and one or two slices inside the window — **with `dep_slice.sh`**, not `extract_slice.sh` (the gap needs the syscalls):

```bash
bash $TOOLS/dep_slice.sh $TRACE $DAY $BASE_START  10 $WORK/base.txt
bash $TOOLS/dep_slice.sh $TRACE $DAY $FAULT_START 10 $WORK/fault.txt

python3 $TOOLS/sock_lag.py $WORK/base.txt  10 all
python3 $TOOLS/sock_lag.py $WORK/fault.txt 10 all
```

**Verify the baseline is actually quiet BEFORE comparing.** This gap census only means something against a fault-free baseline. If your `base.txt` slice shows the *same* elevated gaps as `fault.txt` (e.g. both the database peer and the service pool already sit at hundreds of ms), your "baseline" is **inside the incident** — a classic burst-fault mistake where the recording started mid-fault or the window edges were misjudged. Do not conclude "no jump → normal" from it: re-cut the baseline from a stretch that is demonstrably quiet (gaps back near their sub-millisecond floor), trying the far ends of the recording. A real slow-DB fault compared against a true baseline shows the pool gap jump from ~1 ms to hundreds of ms; if you cannot find any quiet stretch at all, say the whole recording is affected rather than calling it normal.

**First, the CPU gate — do this before reading any gaps.** Run `sched_budget.py` on the fault slice and look at the whole table, not just your suspects:

```bash
python3 $TOOLS/sched_budget.py $WORK/fault.txt 10 | head -n 8
```

If ANY process shows long CPU waits (many at 50 ms or more) that the baseline slice does not have, the CPU is the story, not a dependency: everything that talks to a CPU-starved process gets slow answers from it, so the gap census below will light up all over and mislead you. Hand the case to the CPU-cap blueprint and **stop**.

Read the two tables **against each other**, never alone:

- The victim is a process whose gap p50 **jumps** between baseline and fault. Measured on the solved case: the service went from about 1 ms to 419 ms; the load generator from 50 to 591 ms; the gateway from 114 to 367 ms.
- Several processes jumping at once is normal — slowness spreads up the call chain. Note all of them; Step 6 finds the bottom of the chain.
- Ignore processes whose gaps are large in BOTH slices. Monitoring tools long-poll (gaps of seconds, baseline and fault alike); that is their normal shape, not suffering.
- The CPU gate above already cleared the machine of CPU starvation; if you skipped it, go back — gaps on a CPU-starved machine do not mean what this blueprint says they mean.

```bash
VICTIM=<pid>             # the deepest jumped process you can see so far
```

### Step 5. Pin the slow connection

**Goal:** which of the victim's connections carries the delay.

```bash
python3 $TOOLS/sock_lag.py $WORK/fault.txt 10 $VICTIM
python3 $TOOLS/sock_lag.py $WORK/base.txt  10 $VICTIM
```

Read it:

- **One fd, or a pool of fds with the same numbers, is slow — the rest stay fast.** That pool is the connection to the slow dependency. A service keeps several connections to its database; all of them jump together. Measured: six pool fds, every one at p50 503–543 ms against a 0.9 ms baseline.
- **Every fd is slow:** the path or the host is the problem, not one dependency. Check other processes' unrelated connections (Step 3's census); if they are slow too, report host-wide network trouble and **stop**.
- Write down the added delay: fault p50 minus baseline p50 on the slow pool.

```bash
POOL_FDS=<the slow fds>
DELAY_MS=<fault p50 - baseline p50>
```

### Step 6. Find the dependency, and check WHOSE fault the delay is

**Goal:** name the process on the other end, then decide: is the dependency itself struggling, or is the path to it slow?

**6a. Who is on the other end.**

```bash
python3 $TOOLS/wake_graph.py $WORK/fault.txt $VICTIM
```

When the answer arrives, the kernel often wakes the victim while running as the sender — so the top wakers hint at the peer. On one host the peer is a process you can name (a database, a proxy); across hosts the waker is the network interrupt (pid 0) and you only get the connection, not the name. Say which you have. And use the census (Step 3) as the second witness: the other half of the victim's conversation shows the SAME jump from the other side — in the solved case the database's own gap p50 read 500 ms exactly while the victim's pool read 503–543 ms. A process whose gaps mirror the victim's like that, on a machine where the wakers also point at it, IS the peer. Name it; do not report 'cannot map the connection' when both witnesses agree.

```bash
DEP=<pid of the dependency process, if it is on this host>
```

**6b. Is the dependency itself struggling?** Run the health checks ON the dependency:

```bash
python3 $TOOLS/sched_budget.py $WORK/fault.txt 10 $DEP
python3 $TOOLS/sleep_where.py  $WORK/fault.txt 10 $DEP
```

- **The dependency is the problem** if its own row shows strain: long CPU waits (then its CPU is the cause — CPU-cap blueprint, on the dependency), or `D` climbing (its disk), or its threads piling up in `locks`.
- **The path is the problem** if the dependency looks healthy — low `run`, no waits, no `D`, threads parked in `event_loop` — while the victim still waits half a second per answer. The delay then lives between them: a proxy, the network, an induced latency. Measured on the solved case: the database sat at `run` 0.06 with zero CPU waits and zero disk sleep, 99.9 threads parked — healthy — while every answer took 500 ms. The cause was a proxy in the path.

## Part 5. Limits of this blueprint

- It confirms or rejects one cause: a slow answer from a dependency reached over connections. If a step points elsewhere (CPU, locks, disk, outage), it stops and tells you so.
- **It needs system call events.** A trace recorded without them cannot show the request-to-answer gap, and Step 1 stops.
- A gap includes any pause the requester took between writing and reading. The defences are the baseline comparison and the pool pattern; a single slow fd with few answers is weak evidence.
- It can say the dependency's process was healthy or struggling. It CANNOT see inside the path — a proxy, the network and the dependency's own dispatch all look the same from the victim's socket. "In the path" is as precise as kernel-only evidence gets.
- Across hosts, the dependency's process is not in this trace at all; then only the victim's side and the connection can be named.
- Monitoring tools long-poll and always show gaps of seconds; only a change against their own baseline means anything.
- The worked numbers (0.9 ms to 500 ms, pool of six, database at `run` 0.06) come from ONE solved case. Use them for a feel of the sizes, not as thresholds.

---

## Appendix B. One solved case

A multi-CPU host running a web application; one of its services talks to a SQL database. A delay of several hundred milliseconds (with jitter) was injected into the path between them for two minutes. Use the numbers for a feel of the sizes, not as thresholds.

- **Step 2:** the data rate fell during the fault window and recovered after.
- **Step 3 (census):** against baseline, the victim service's gap p50 went **0.9 ms → 419 ms**; the load generator **50 → 591 ms**; the gateway **114 → 367 ms**. The monitoring exporters sat at ~5 s gaps in BOTH slices — normal long-polling, ignored. `sched_budget.py` showed near-zero CPU waits for all of them.
- **Step 5:** the victim's connection pool — six fds — read p50 **503–543 ms, p90 580–620 ms** in the fault slice, against sub-millisecond baselines. Its other fds stayed fast. Added delay ≈ 500 ms.
- **The async trap, live:** every individual `read()` of the victim (a non-blocking runtime) completed in 0.0 ms in BOTH slices. Blocking-call duration showed nothing; only the request-to-answer gap carried the fault.
- **Step 6:** the database process was healthy: `run` 0.06 cores, zero long CPU waits, `D` 0.00, **99.9 threads parked in the event loop**. Healthy dependency + half-second answers = the delay lived in the path. (Ground truth: a proxy between them was injecting the latency.)
- **Step 8:** added delay ≈ 500 ms, jitter ≈ ±100 ms (p90 − p50). Both matched the injection.
