# 08-12-2026 decisions

## One kernel profile for every future collection, always in full (user decision)
- User: every remaining and future run records the events we did not record yet, "even if they are not
  required for it". Saved to memory (feedback_full_kernel_profile).
- `microservice-lttng-data-collection-scripts/kernel_profile.sh` (v5) is now the ONE profile: all syscalls + the
  base groups + mm_vmscan_*/mm_compaction_*/mm_migrate_*/oom_*/mark_victim, writeback_*/jbd2_*, signal_*,
  timer_*, x86_exceptions_page_fault_*, module_*/printk_*. collect_trace.sh and v4's collect_v4.sh both source
  it (they had two copies of the base list before); each run writes meta/kernel_profile.txt.
- Left out on purpose: kmem_* (firehose), ext4_* (per file op), workqueue_* (noise). H1 (kernel function
  timing) still needs kprobes - not in the profile.
- check_profile.py counts what a trace RECORDED per group (lttng list line counts are unreliable on LTTng 2.15);
  run_gate.sh runs it. Tested on a v4 trace recorded with the old profile: base groups OK, the new always-firing
  groups flagged MISSING, as expected; about 49 MB of trace per second on that run.
- Found: `softirq_*` never matched anything - LTTng records softirqs as irq_softirq_* (under irq_*). No data lost.
- Not measured yet: the extra volume of timer_* and page faults. The next VM's gate run must check size and lost
  events before a campaign.
