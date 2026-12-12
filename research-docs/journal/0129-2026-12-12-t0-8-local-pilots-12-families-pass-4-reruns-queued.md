# 0129 · experiment · T0.8 local pilots: 12 families pass, 4 reruns queued, checks moved to mechanism measures

- **type:** experiment
- **date:** 2026-12-12T08:59-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.8
- **engine:** 0.7.0

Built recipes and program code for 19 T0.8 families (J1-J9, A5, A6, B1, B7, C6, C8, E4, E9, H1, E14) and piloted them on the local VM, 1 fault + 1 healthy per language. Local pass: J2, J3, J5, J6, J7, J8, J9, E9, A6, E4, C6, C8 (C8 at full strength; rerun at the designed half). Reruns queued: J1 (churn 1 MB fully touched; at 64 KB the service barely slowed), J4 (4 MB per request, p90; stalls only in bursts), B7 (memory.high 32 MB above use, p90; events too slow at 200 MB), C8 (extent split at the half). Not yet run: H1, A5, E14, B1. Blocked: A7 (no cpufreq on the VM), H5 (registered), D7 (host-wide conntrack limit, 25-11). Deferred: B6. Checks changed after pilots, each logged with the old score kept: J8, J3, J1, C6 to mechanism or effect measures; J5 got an optional floor in verify_v4.py (default none). Tooling: new sampler columns (cg_high_per_s, minflt_per_s, flock_waiters, udp_rcvbuf_errs_per_s, allocstall_per_s, softirq_cores); local fetch updates re-scored files and moves an older same-name copy aside; VM copies deleted only when byte-identical to the kept copy in ~/v4local/runs (the qcow2 had grown to 69 GB).

**Why:** Owner, 12-12-2026: develop and pilot everything locally, keep every local run, monitor disk above 30 GB, then move final runs to GCP. Lesson: the program's own latency differs by language and stops when a program freezes, so checks measure the mechanism from outside where possible.

**Evidence:** research-docs/RUNLOG.md (12-12 rows); research-docs/docs/t0_8-status.md; ~/v4local/runs (local runs, all kept)
