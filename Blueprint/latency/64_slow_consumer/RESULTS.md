# Blueprint 64 results (tool only, 01-12-2026)

Tested on Trillium on its own v4 runs (the controlled tier: small programs in C, Go, Java, Python and Node; 3 fault runs and 1 healthy twin per language), and in the sweep of all 895 runs (v2, v3 and v4). Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). Tool only, no agent yet.

**Own fault runs found: 9 of 15** (c 3/3, go 0/3, java 3/3, node 0/3, python 3/3). **Healthy twins quiet: 5 of 5.** Reversed (the fault slice as the baseline): quiet on every own run.

| run | `hand_off.py` |
|---|---|
| c fault__r1 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 984617, sc_producer (tid 984620) woke sc_consumer (tid 984621) 500 times per second before and 1.2 now, while both still run (65% and 100% of their baseline switches): the consumer |
| c fault__r2 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 996829, sc_producer (tid 996832) woke sc_consumer (tid 996833) 500 times per second before and 1.5 now, while both still run (65% and 100% of their baseline switches): the consumer |
| c fault__r3 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 1008910, sc_producer (tid 1008913) woke sc_consumer (tid 1008914) 500 times per second before and 1.6 now, while both still run (65% and 100% of their baseline switches): the consu |
| c healthy__r1 | NO STALLED HAND-OFF (largest: sc_producer -> sc_consumer 500/s -> 500/s, woken 100%, waker 100%; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% a |
| go fault__r1 | NO STALLED HAND-OFF (no hand-off of 300+ per second in the baseline; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the waker 50% of their ba |
| go fault__r2 | NO STALLED HAND-OFF (no hand-off of 300+ per second in the baseline; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the waker 50% of their ba |
| go fault__r3 | NO STALLED HAND-OFF (no hand-off of 300+ per second in the baseline; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the waker 50% of their ba |
| go healthy__r1 | NO STALLED HAND-OFF (no hand-off of 300+ per second in the baseline; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the waker 50% of their ba |
| java fault__r1 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 1081854, sc_producer (tid 1081877) woke sc_consumer (tid 1081878) 500 times per second before and 0.0 now, while both still run (65% and 100% of their baseline switches): the consu |
| java fault__r2 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 1094015, sc_producer (tid 1094038) woke sc_consumer (tid 1094039) 500 times per second before and 0.0 now, while both still run (65% and 100% of their baseline switches): the consu |
| java fault__r3 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 1106119, sc_producer (tid 1106142) woke sc_consumer (tid 1106143) 500 times per second before and 0.0 now, while both still run (65% and 100% of their baseline switches): the consu |
| java healthy__r1 | NO STALLED HAND-OFF (largest: sc_producer -> sc_consumer 500/s -> 500/s, woken 100%, waker 100%; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% a |
| node fault__r1 | NO STALLED HAND-OFF (no hand-off of 300+ per second in the baseline; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the waker 50% of their ba |
| node fault__r2 | NO STALLED HAND-OFF (no hand-off of 300+ per second in the baseline; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the waker 50% of their ba |
| node fault__r3 | NO STALLED HAND-OFF (no hand-off of 300+ per second in the baseline; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the waker 50% of their ba |
| node healthy__r1 | NO STALLED HAND-OFF (no hand-off of 300+ per second in the baseline; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the waker 50% of their ba |
| python fault__r1 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 1130439, python3 (tid 1130442) woke python3 (tid 1130443) 500 times per second before and 3.1 now, while both still run (65% and 100% of their baseline switches): the consumer neve |
| python fault__r2 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 1142582, python3 (tid 1142585) woke python3 (tid 1142586) 500 times per second before and 2.4 now, while both still run (65% and 100% of their baseline switches): the consumer neve |
| python fault__r3 | A CONSUMER HAS FALLEN BEHIND ITS PRODUCER: in pid 1154647, python3 (tid 1154650) woke python3 (tid 1154651) 500 times per second before and 2.2 now, while both still run (65% and 100% of their baseline switches): the consumer neve |
| python healthy__r1 | NO STALLED HAND-OFF (largest: python3 -> python3 500/s -> 500/s, woken 100%, waker 100%; the bars are a hand-off of 300+ wake-ups per second in the baseline falling to 10% or less, with the woken thread still running 30% and the w |

## On all 895 runs

0 false alarms on the other runs (after the fix in its tool header); healthy twins quiet. Go and Node runs are not found (a known limit).

## Lookalikes

- A consumer that stopped (queue_backlog): the wake-ups stop, but the consumer does not run either.
- Less load: the producer slows down too.
- Go and Node are not covered: no thread-to-thread hand-off to see.

The bars, and every change made to them after a test, are in the header of the tool (`tools/hand_off.py`); the reasons for each change are in `Blueprint/latency/sweeps/results/FIXES.md`.
