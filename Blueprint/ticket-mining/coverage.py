#!/usr/bin/env python3
"""Coverage table for plan task T0.0: which problem families do the partner's ticket records fall into?

Input: out_v2/label/labels_all.tsv (git-ignored): one row per record with id, family, kernel, quality, note.
The labels were made on 11-12-2026 by eight reader agents, each reading about 78 records in full against one
brief (out_v2/label/BRIEF.md), then merged. ONE reading, no second rater. This script only counts; it prints markdown.

Usage: python coverage.py [--exclude FILE_WITH_IDS] [labels_all.tsv]
  --exclude: leave out the record ids listed in the file (the records set aside for possibly identifying items)
"""
import collections
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
EXCLUDE = set()
if "--exclude" in args:
    i = args.index("--exclude")
    EXCLUDE = set(open(args[i + 1], encoding="utf-8").read().split())
    del args[i:i + 2]
PATH = args[0] if args else os.path.join(HERE, "out_v2", "label", "labels_all.tsv")

# The 33 records labelled `new_other`, grouped by hand from the readers' notes (record id -> group).
OTHER = {
    "stuck_call": ["R-00031", "R-01976", "R-01103", "R-01166", "R-01999"],              # pipe or terminal input
    "network_fs_other": ["R-01195", "R-01165", "R-01896"],                              # consistency over NFS
    "kernel_limit_other": ["R-00088", "R-02100", "R-00651"],                            # ENOMEM, E2BIG, entropy
    "hypervisor": ["R-00739", "R-00996", "R-01226", "R-01255", "R-01324", "R-02084", "R-01045", "R-01041",
                   "R-01358", "R-01509", "R-01515"],
    "signal_kill": ["R-01274"],                                                         # signal to a process group
    "existing:code_spin_loop": ["R-01642"],                                             # CPU hog trips a watchdog
    "boot_or_hardware": ["R-01514", "R-01502", "R-00525", "R-02026", "R-02047", "R-02064"],
    "app_race_or_crash": ["R-00244", "R-01919", "R-01926"],
}
OTHER_OF = {rid: g for g, ids in OTHER.items() for rid in ids}

# Reader labels that rule 1 ("one family, one mechanism") places in an EXISTING family. The readers had these
# families on their list and chose the new label; the fold-in is our decision, so coverage is printed both ways.
FOLD = {"new_silent_peer_hang": "dependency_outage",   # a thread waiting on a network peer that stopped answering
        "new_oom_kill": "svc_mem_cap"}                 # the kernel's OOM killer ends a process
NEW_LABEL = {"new_wait_on_child": "stuck_call", "new_crash_signal": "crash_signal",
             "new_timeout_too_short": "short_timeout", "new_slow_network_fs": "slow_network_fs",
             "new_stale_file_handle": "network_fs_other", "new_cpu_steal": "hypervisor",
             "new_unknown_signal_kill": "signal_kill", "new_stale_lock_file": "stale_lock",
             "new_ipc_object_leak": "sem_leak", "new_orphan_processes": "orphan_procs",
             "new_syscall_overhead": "audit_overhead", "new_synchronized_retries": "synchronized_retries",
             "new_runaway_writer": "runaway_writer"}
NAME = collections.OrderedDict([
    ("crash_signal", "Process crashes on a fault signal (SIGSEGV, SIGBUS, SIGABRT)"),
    ("short_timeout", "A configured timeout shorter than the operation normally needs"),
    ("stuck_call", "Stuck for ever in one system call on a pipe, a terminal or a child"),
    ("signal_kill", "Killed by a signal from another process"),
    ("slow_network_fs", "Network file system: many small operations, each waiting a round trip"),
    ("stale_lock", "A leftover lock file or lock blocks later work"),
    ("orphan_procs", "Children outlive their killed parent and keep using resources"),
    ("audit_overhead", "An audit service or interception library slows every file call"),
    ("sem_leak", "Leaked System V semaphores use up a kernel limit"),
    ("hypervisor", "The virtual machine's host: CPU steal, emulated devices, resets, migration"),
    ("boot_or_hardware", "Reboot, boot-time or hardware fault"),
    ("network_fs_other", "Network file system: stale handle, late visibility, truncated file"),
    ("kernel_limit_other", "Another kernel limit: no memory to start a process, argument list too long, entropy"),
    ("app_race_or_crash", "Application-level race or worker crash"),
    ("synchronized_retries", "Many clients retry at the same moment"),
    ("runaway_writer", "A loop writes without end and fills a disk"),
])
PICKS = ["stuck_call", "slow_network_fs", "signal_kill", "short_timeout", "crash_signal", "stale_lock",
         "orphan_procs", "sem_leak", "audit_overhead"]      # registered for collection (v4 batch 5); oom_kill is a
                                                            # new setting of the existing svc_mem_cap family
NOT_OS = {"x_build_logic": "Wrong script or tool logic", "x_config": "Wrong setting, permission, credential",
          "x_app_inefficiency": "Slow algorithm or unneeded work", "x_external_outage": "Another service down or slow",
          "x_unknown": "No cause given", "x_capacity_planning": "Too few machines for the work"}


def wilson(k, n, z=1.96):
    p = k / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / (1 + z * z / n), (c + h) / (1 + z * z / n)


def main():
    rows = [r for r in csv.DictReader(open(PATH, encoding="utf-8"), delimiter="\t") if r["id"] not in EXCLUDE]
    fam, strict_existing = collections.defaultdict(list), 0
    for r in rows:
        f = r["family"]
        if not f.startswith(("new_", "x_")):
            strict_existing += 1
        if f == "new_other":
            g = OTHER_OF[r["id"]]
            f = g.split(":", 1)[1] if g.startswith("existing:") else "NEW:" + g
        elif f in FOLD:
            f = FOLD[f]
        elif f in NEW_LABEL:
            f = "NEW:" + NEW_LABEL[f]
        fam[f].append(r)
    k = lambda rs, v: sum(1 for r in rs if r["kernel"] == v)
    line = lambda name, rs: "| %s | %d | %d | %d | %d |" % (name, len(rs), k(rs, "yes"), k(rs, "partly"), k(rs, "no"))
    head = ("| Family | Records | Reader judged a kernel trace would show the cause: yes | partly | no |\n"
            "|---|---|---|---|---|")
    existing = {f: rs for f, rs in fam.items() if not f.startswith(("NEW:", "x_"))}
    new = {f[4:]: rs for f, rs in fam.items() if f.startswith("NEW:")}
    notos = {f: rs for f, rs in fam.items() if f.startswith("x_")}
    tot = lambda d: sum(len(v) for v in d.values())
    n, e, w, x = len(rows), tot(existing), tot(new), tot(notos)
    osl = e + w
    folded = {t: sum(1 for r in rows if r["family"] == s) for s, t in FOLD.items()}
    picked = sum(len(new.get(p, [])) for p in PICKS)
    print("Population: %d records%s.\n" % (n, " (%d set aside)" % len(EXCLUDE) if EXCLUDE else ""))
    print("- Operating-system-level cause: %d (%.0f%%). Not operating-system-level: %d (%.0f%%)." % (osl, 100.0 * osl / n, x, 100.0 * x / n))
    print("- In an existing family: **%d** = %.0f%% of the operating-system-level records, %.0f%% of all records."
          % (e, 100.0 * e / osl, 100.0 * e / n))
    print("  - by the readers' labels alone: %d (%.0f%% of operating-system-level)" % (strict_existing + 1, 100.0 * (strict_existing + 1) / osl))
    for t, c in folded.items():
        print("  - plus %d records folded into `%s` by rule 1" % (c, t))
    print("- In the nine new families registered for collection: %d. With them: %d of %d operating-system-level records "
          "(%.0f%%), %.0f%% of all records.\n" % (picked, e + picked, osl, 100.0 * (e + picked) / osl, 100.0 * (e + picked) / n))
    print("### Existing families (%d families, %d records)\n\n%s" % (len(existing), e, head))
    for f, rs in sorted(existing.items(), key=lambda v: -len(v[1])):
        print(line("`%s`" % f, rs))
    print("\n### New groups (%d records); the first nine are registered for collection\n\n%s" % (w, head))
    for g in NAME:
        if g in new:
            print(line(("**%s** (`%s`)" % (NAME[g], g)) if g in PICKS else NAME[g], new[g]))
    print("\n### Not operating-system-level (%d records)\n\n%s" % (x, head))
    for f, rs in sorted(notos.items(), key=lambda v: -len(v[1])):
        print(line(NOT_OS[f], rs))
    # keyword-filter recall, from the random sample of dropped tickets (record ids above the kept range)
    samp = [r for r in rows if int(r["id"][2:]) > 2105]
    if not EXCLUDE and samp:
        so = sum(1 for r in samp if not r["family"].startswith("x_"))
        for label, kk in (("problems of any kind", len(samp)), ("operating-system-level problems", so)):
            lo, hi = wilson(kk, 300)
            print("\nKeyword filter, %s in 300 random dropped tickets: %d (%.1f%%; 95%% interval %.1f%% to %.1f%%), "
                  "so %d to %d in the 12,019 dropped tickets." % (label, kk, 100.0 * kk / 300, 100 * lo, 100 * hi,
                                                                 round(lo * 12019), round(hi * 12019)))


if __name__ == "__main__":
    main()
