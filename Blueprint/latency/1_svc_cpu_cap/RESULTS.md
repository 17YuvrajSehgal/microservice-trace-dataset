# Blueprint 1 results

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



### Sources of the numbers quoted in blueprint.yaml (added 01-12-2026)
- Agentic runs, from `EVALUATION-on-agentic-runs.md` (same folder): the run `t3_implement_cap25_r1` had a cap of 0.25
  core; the agent was idle about 84% of the run (blocked on the model), so the whole-run average of `run` was 0.09;
  `python3` showed 126 waits of 50 ms or more, the longest 89 ms; `cpu.stat` gave `nr_throttled = 208` and
  `throttled_usec = 20.1 s`.
- Agent run on a labelled run, 20-11-2026 (`progress-notes/20-11-2026/decisions.md`): CONFIRMED, java pid 52884 in a
  container, cap inferred about 0.285 cores against 0.2 set.




### 1.1 What the fault is

A container gets a CPU limit that is too small for its work.

Linux enforces the limit with a **quota** and a **period**. In cgroup v2 these are two numbers in the file `cpu.max`. For example:

```
cpu.max = 20000 100000
```

This means: in every 100,000 microsecond (100 ms) period, all threads of the container together may use 20,000 microseconds (20 ms) of CPU. That equals **0.2 cores**.

What happens:

1. The container's threads run and use up the quota.
2. The kernel stops them. This is called **throttling**.
3. They stay stopped until the next period starts and the quota is refilled.

A throttled thread is not sleeping. It is ready to run, but it is not allowed to. In a kernel trace it counts as **waiting for the CPU**.

If requests arrive faster than the capped service can handle them, a queue builds up. Every service that calls it also waits. So one small limit can make a whole application slow.

The kernel trace does not record the quota itself. You find it from its effects.

## Part 5. Limits of this blueprint

- It confirms or rejects one cause: a CPU cap on one service. If a step points to another cause, it stops and tells you so. It does not diagnose that other cause.
- It cannot read the quota or the period settings. It infers them from their effects.
- It cannot give the service name. That needs a list from the platform that ran the system.
- It needs scheduling events. A trace without `sched_switch` cannot be used.
- It needs a normal stretch to compare with: in the same trace, or a healthy trace of the same system.
- It samples 10-second slices, so a fault shorter than a few seconds can be missed.
- If tracing was limited to some processes, you cannot rule out a busy machine.
- The rhythm rules of thumb (quiet buckets above 50%, repeat score above 0.5) come from one solved case and are weak for bursty victims that idle between spells of work - that is why Step 6b exists. The ceiling check was validated on runs with known limits and read each one correctly.
- A cgroup cap covers a process tree, so several suffering processes in one container are one victim group (Step 4), not host overload.

---
