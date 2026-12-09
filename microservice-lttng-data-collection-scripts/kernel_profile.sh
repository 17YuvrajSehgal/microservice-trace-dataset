# kernel_profile.sh - THE kernel event profile for every StrataTrace collection (applications and v4).
# Sourced by collect_trace.sh and v4/lib/collect_v4.sh, so the two cannot drift apart.
#
# RULE (user decision 08-12-2026): every future run records the FULL profile below, whether or not its own
# problem needs the events. A trace collected without an event can never be re-analysed for it - that is
# why `svc_cpu_cap`'s frequency question, the v2 reclaim blind spot (vmscan_* matched nothing) and the
# "need events we do not record yet" column of CANDIDATE-PROBLEMS.md all happened. Disk is cheaper than a
# re-collection.
#
# v5 (08-12-2026) = v2/v3/v4 base groups + the groups the open candidate problems need:
#   mm_vmscan_* mm_compaction_* mm_migrate_* oom_* mark_victim   reclaim, swap, slab growth, OOM (B2, B7, caps)
#   writeback_* jbd2_*                                           writeback throttle, journal, sync (C7, C6, C3)
#   signal_*                                                     kills, crashes, OOM kills (E10, B3)
#   timer_*                                                      timer jitter (A6)
#   x86_exceptions_page_fault_*                                  cold start, swap-in (B6, B2)
#   module_* printk_*                                            module loads (security), kernel errors (C8)
# Already in the base and enough for: A5 interrupts (irq_*), A7 CPU frequency (power_*), G6 file names
# (all syscalls: openat carries the path), C5/C8 device faults (block_* completions carry the error).
# Note: `softirq_*` matches nothing - LTTng records softirqs as irq_softirq_entry/exit/raise, under irq_*
# (checked 08-12-2026 on a v4 trace). No data was ever missing; the wildcard is kept for other kernels.
# Left out on purpose: kmem_* (allocation firehose), ext4_* (one event per file op), workqueue_* (noise).
#
# NOT MEASURED YET: the volume of timer_* and the page faults on a busy run. The next VM's gate run must
# check trace size and lost events (check_profile.py) before a campaign; raise KERNEL_NUM_SUBBUF if needed.
# KERNEL_EXTRA (space-separated groups) still adds more for one run; it never removes any.

STRATA_PROFILE_VERSION="v5.1-2026-12-09"
STRATA_KERNEL_GROUPS_BASE='sched_* block_* net_* netif_* napi_* skb_* sock_* tcp_* udp_* irq_* softirq_* power_*'
STRATA_KERNEL_GROUPS_V5='mm_vmscan_* mm_compaction_* mm_migrate_* oom_* mark_victim writeback_* jbd2_* signal_* timer_* x86_exceptions_page_fault_* module_* printk_*'
STRATA_KERNEL_GROUPS="$STRATA_KERNEL_GROUPS_BASE $STRATA_KERNEL_GROUPS_V5"
# KPROBES (v5.1, 09-12-2026). The page-fault tracepoints (x86_exceptions_page_fault_*) need LTTng's
# lttng-probe-x86-exceptions module, which is NOT built for the collection VM's kernel (7.0.0-1018-gcp: modprobe
# fails; the first v5 trace had 0 page-fault events). So the swap and file-fault paths are caught by kprobes on
# kernel functions (checked present and not blacklisted on that kernel): do_swap_page (a fault that finds its page
# in swap), swap_read_folio (the read from the swap device), swap_writeout (a page written to swap), filemap_fault
# (a fault on file-backed memory: code loading, cold starts). handle_mm_fault (EVERY fault) is left out: too hot.
# Event names in the trace: kp_<function>. A missing symbol on another kernel is skipped, never fatal.
STRATA_KERNEL_KPROBES='do_swap_page swap_read_folio swap_writeout filemap_fault'

# strata_enable_kernel_profile <channel> <meta_dir>
# All syscalls + every group (best-effort: a group missing on a kernel must not stop the run), then the
# requested profile is written to <meta_dir>/kernel_profile.txt. Uses `sudo` like the callers.
strata_enable_kernel_profile() {
    local ch=$1 meta=$2 grp
    sudo lttng enable-event -k --syscall --all --channel "$ch" > /dev/null 2>&1 || true
    for grp in $STRATA_KERNEL_GROUPS ${KERNEL_EXTRA:-}; do
        sudo lttng enable-event -k "$grp" --channel "$ch" > /dev/null 2>&1 || true
    done
    for fn in $STRATA_KERNEL_KPROBES; do
        sudo lttng enable-event -k --probe="$fn" "kp_$fn" --channel "$ch" > /dev/null 2>&1 || true
    done
    if [ -n "$meta" ]; then
        mkdir -p "$meta"
        { echo "profile: $STRATA_PROFILE_VERSION"
          echo "syscalls: all"
          echo "groups: $STRATA_KERNEL_GROUPS"
          echo "kprobes: $STRATA_KERNEL_KPROBES"
          echo "extra: ${KERNEL_EXTRA:-}"; } > "$meta/kernel_profile.txt"
    fi
}
