# poison_message - one message always fails and is delivered again at once, for ever (E9; fault_catalog amendment
# 2026-12-12, plan task T0.8; design in research-docs/docs/t0_1-recipe-designs.md).
# Program: slow_consumer (C, Go, Python): a producer puts an 8 KB item in an in-process queue every 2 ms; the consumer
# works 1 ms on each. With the fault on (word poison) the item the consumer holds fails every time: 1 ms of work, an
# error line, and it is delivered again at once. The consumer stays busy on CPU with the same item, the same error line
# is written about 1,000 times a second, nothing else is consumed, and the queue grows.
# Not slow_consumer (there the consumer SLEEPS 3 ms per item and still makes progress): here it is busy and makes none.
CAND="E9 (poison message, v4 controlled tier)"
MECH="producer 500 items/s into an in-process queue; with the fault the consumer's item fails and is redelivered for ever (1 ms of work and an error line per attempt)"
REMEDIATION="move a message that keeps failing to a dead-letter queue after a few attempts; log it once with its id"
# Java and Node not built for this family (registered languages C, Go, Python)
LANGS="c go python"
SHORT=slowcons
PROGRAM=slow_consumer
FAULT_MODE=poison
# the mechanism: failed deliveries per second (the consumer's own count; 0 without the fault)
KPI=item_errs; KPI_DIR=up; KPI_FACTOR=10
