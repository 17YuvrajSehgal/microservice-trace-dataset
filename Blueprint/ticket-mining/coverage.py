#!/usr/bin/env python3
"""Coverage table for plan task T0.0: which problem families do the partner's ticket records fall into?

Input: out_v2/label/labels_all.tsv (git-ignored): one row per record with id, family, kernel, quality, note.
The labels were made on 11-12-2026 by eight reader agents, each reading about 78 records in full against one
brief (out_v2/label/BRIEF.md), then merged. This script only counts; it prints markdown.

Usage: python coverage.py [labels_all.tsv]
"""
import collections
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out_v2", "label", "labels_all.tsv")

# The 33 records labelled `new_other`, grouped by hand from the agents' notes (record id -> group).
OTHER = {
    "blocked_forever": ["R-00031", "R-01976", "R-01103", "R-01166", "R-01999"],          # pipe or terminal input
    "network_fs": ["R-01195", "R-01165", "R-01896"],                                      # consistency over NFS
    "error_return": ["R-00088", "R-02100", "R-00651"],                                    # ENOMEM, E2BIG, entropy
    "hypervisor": ["R-00739", "R-00996", "R-01226", "R-01255", "R-01324", "R-02084", "R-01045", "R-01041",
                   "R-01358", "R-01509", "R-01515"],
    "unknown_signal_kill": ["R-01274"],                                                   # signal to a process group
    "existing:code_spin_loop": ["R-01642"],                                               # CPU hog trips a watchdog
    "boot_or_hardware": ["R-01514", "R-01502", "R-00525", "R-02026", "R-02047", "R-02064"],
    "app_race_or_crash": ["R-00244", "R-01919", "R-01926"],
}
OTHER_OF = {rid: g for g, ids in OTHER.items() for rid in ids}

# New candidate families: merged groups -> the labels they contain
NEW = collections.OrderedDict([
    ("blocked_forever", ("Stuck for ever in one system call on a local object (pipe or terminal with no "
                         "writer, child that never exits)", ["new_wait_on_child"])),
    ("crash_signal", ("Process crashes with SIGSEGV, SIGBUS or SIGABRT", ["new_crash_signal"])),
    ("timeout_too_short", ("A configured timeout is shorter than the operation normally needs",
                           ["new_timeout_too_short"])),
    ("network_fs", ("Network file system: slow per-operation round trips, stale handles, late visibility",
                    ["new_slow_network_fs", "new_stale_file_handle"])),
    ("oom_kill", ("The kernel's OOM killer ends a process (too much in parallel, too little memory)",
                  ["new_oom_kill"])),
    ("hypervisor", ("The virtual machine's host: CPU steal, emulated devices, resets, migration",
                    ["new_cpu_steal"])),
    ("unknown_signal_kill", ("Killed by SIGTERM or SIGKILL from an unknown sender", ["new_unknown_signal_kill"])),
    ("stale_lock_file", ("A leftover lock file or lock blocks later operations", ["new_stale_lock_file"])),
    ("error_return", ("A system call fails on a kernel limit (ENOMEM on spawn, E2BIG, semaphore limit, entropy)",
                      ["new_ipc_object_leak"])),
    ("orphan_processes", ("Children outlive their parent or a job timeout and keep using resources",
                          ["new_orphan_processes"])),
    ("boot_or_hardware", ("Reboot, boot-time or hardware fault", [])),
    ("syscall_overhead", ("An audit service or interception library slows every file call",
                          ["new_syscall_overhead"])),
    ("app_race_or_crash", ("Application-level race or worker crash", [])),
    ("synchronized_retries", ("Many clients retry at the same moment", ["new_synchronized_retries"])),
    ("runaway_writer", ("A loop writes without end and fills a disk", ["new_runaway_writer"])),
])
LABEL_TO_NEW = {lab: g for g, (_, labs) in NEW.items() for lab in labs}
NOT_OS = {"x_build_logic": "Wrong script or tool logic", "x_config": "Wrong setting, permission, credential",
          "x_app_inefficiency": "Slow algorithm or unneeded work", "x_external_outage": "Another service down or slow",
          "x_unknown": "No cause given", "x_capacity_planning": "Too few machines for the work"}


def main():
    rows = list(csv.DictReader(open(PATH, encoding="utf-8"), delimiter="\t"))
    fam = collections.defaultdict(list)
    for r in rows:
        f = r["family"]
        if f == "new_other":
            g = OTHER_OF[r["id"]]
            f = g.split(":", 1)[1] if g.startswith("existing:") else "NEW:" + g
        elif f == "new_silent_peer_hang":
            f = "dependency_outage"      # rule 1: a thread waiting on a frozen network peer is this existing family
        elif f in LABEL_TO_NEW:
            f = "NEW:" + LABEL_TO_NEW[f]
        fam[f].append(r)
    k = lambda rs, v: sum(1 for r in rs if r["kernel"] == v)
    line = lambda name, rs: "| %s | %d | %d | %d | %d |" % (name, len(rs), k(rs, "yes"), k(rs, "partly"), k(rs, "no"))
    head = "| Family | Records | Kernel trace shows the cause: yes | partly | no |\n|---|---|---|---|---|"
    existing = {f: rs for f, rs in fam.items() if not f.startswith(("NEW:", "x_"))}
    new = {f[4:]: rs for f, rs in fam.items() if f.startswith("NEW:")}
    notos = {f: rs for f, rs in fam.items() if f.startswith("x_")}
    n = len(rows)
    tot = lambda d: sum(len(v) for v in d.values())
    print("Records: %d. Operating-system-level: %d (%.0f%%) = existing families %d + new candidates %d. "
          "Not operating-system-level: %d (%.0f%%).\n" % (n, tot(existing) + tot(new), 100.0 * (tot(existing) + tot(new)) / n,
                                                          tot(existing), tot(new), tot(notos), 100.0 * tot(notos) / n))
    print("### Existing families (%d families, %d records)\n\n%s" % (len(existing), tot(existing), head))
    for f, rs in sorted(existing.items(), key=lambda x: -len(x[1])):
        print(line("`%s`" % f, rs))
    print("\n### New candidate families (%d records)\n\n%s" % (tot(new), head))
    for g, rs in sorted(new.items(), key=lambda x: -len(x[1])):
        print(line(NEW[g][0], rs))
    print("\n### Not operating-system-level (%d records)\n\n%s" % (tot(notos), head))
    for f, rs in sorted(notos.items(), key=lambda x: -len(x[1])):
        print(line(NOT_OS[f], rs))


if __name__ == "__main__":
    main()
