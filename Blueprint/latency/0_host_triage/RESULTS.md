# Blueprint 0 results

## Kept from the first version of this blueprint (README_v1.md, deleted 01-12-2026)



Copied word for word from the first, hand-written version of this blueprint before it was deleted: the sections that hold the measurements `blueprint.yaml` quotes, and its measured/limits sections. The procedure itself now lives in `blueprint.yaml` (rendered as `BLUEPRINT.md`).



### Step 1. Check the trace and what it can answer

**Goal:** the trace's date, span and health, and which screens the events allow.

```bash
python3 $TOOLS/idx_summary.py $TRACE > $WORK/summary.txt
cat $WORK/summary.txt
DAY=$(awk '/^date \(UTC\)/ {print $4}' $WORK/summary.txt)
TRACE_START=$(awk '/^trace start/ {print substr($4,1,8)}' $WORK/summary.txt)
SECS=$(awk '/^duration/ {print int($3)+2}' $WORK/summary.txt)
echo "DAY=$DAY TRACE_START=$TRACE_START SECS=$SECS"

grep -a -o '"type":"event-record-class"[^{]*"name":"[^"]*"' $TRACE/metadata \
  | sed 's/.*"name":"//; s/"$//' | sort -u > $WORK/event_names.txt
grep -c -E '^sched_switch$' $WORK/event_names.txt
grep -c -E '^irq_softirq_entry$' $WORK/event_names.txt
grep -c -E 'syscall_entry_' $WORK/event_names.txt
```

Read it:

- **Health.** `lost events` and `time gaps` say where data is missing. The tools detect holes on their own and leave those stretches out; write the health lines down for the report.
- **Snapshot captures.** Line cards often record in snapshot mode: the trace spans 60–180 s but holds events for only the last 6–30 s. The tools print `note: events cover only X s of the Y s slice` and divide by the real span. Read the shares, not the slice length.
- If the metadata is older CTF 1.8 text, the `grep` prints nothing; cut the slice in Step 2 and count instead: `grep -c irq_softirq_entry $WORK/all.txt`, `grep -c syscall_entry_ $WORK/all.txt`.
- **No `sched_switch`:** stop; the trace cannot be triaged. **No `irq_softirq_entry`:** skip the interrupt screen in Step 4 and say so in the report. **No `syscall_entry_*`:** skip the stall and lock screens and say so.

**Next:** Step 2.

### Step 5. Decide

**Goal:** one fault family (or normal), with the threads named, from the verdict lines you quoted.

Walk Appendix A from the top; the first row that matches gives the lead verdict. Then apply two rules:

1. **Who is affected decides between two hits.** A `STALL:` outranks a `STARVED` verdict **only when its frozen or starved dependants include a candidate victim from Step 3 (or the operator's named thread)**. Otherwise the starvation leads and the stall is a second finding. Measured: on one card the comms thread was STARVED BY CROWD and, on the same slice, a logging thread spent 364 ms in `write` (all D state) six times and froze the journal daemon for 249 ms. The stall was real but touched nobody that mattered; the engineers' root cause was the starvation.
2. **Explain one hit by the other when they are linked.** A thread starved on the RX CPU while `RX CONCENTRATED ON CPU N` fires is a consequence of the interrupt imbalance: report `irq_imbalance`, and list the starvation as its effect. A victim `BLOCKED MOSTLY ON <thread>` that is itself the `STALL:` thread is one fault (`syscall_stall`), not two.

If no row matches, the verdict is **normal**: list every negative line you got, word for word, plus the screens you had to skip and why.

**Next:** Step 6.

## Part 5. Limits of this blueprint

- It screens the four scheduling families and nothing else. A disk fault, a memory fault or a kernel hot path inside one system call (a syscall that is 10–30 ms on-CPU every time) needs other instruments.
- A snapshot trace that holds only a few seconds of events can miss a fault that comes every 7–8 s. Say how many seconds of events the tools reported.
- The trace does not know SMT pairs. Without `--siblings` the interrupt screen names the threads on the hot CPU only; read `/sys/devices/system/cpu/cpuN/topology/thread_siblings_list` on the box.
- Thresholds come from five traces of one vendor's boxes. A very different host (many cores, real-time threads everywhere) needs a baseline capture before a `normal` verdict means much.

---
