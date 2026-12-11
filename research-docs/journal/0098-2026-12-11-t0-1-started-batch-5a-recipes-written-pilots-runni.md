# 0098 · note · T0.1 started: batch 5a recipes written, pilots running on both VMs

- **type:** note
- **date:** 2026-12-11T13:08-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.1
- **engine:** 0.7.0

Plan version 2 approved at G2; T0.0 closed at G3; T0.1 active. The ten registered problems split in two: five need no change to the test programs because the fault comes from outside (slow_network_fs: netem delay on NFS port 2049 over loopback, mount with noac; audit_overhead: auditd with a rule on every system call of the user; signal_kill: an outside loop sends SIGKILL to the crash_loop worker each second; oom_kill: svc plus 8 stress-ng memory workers in a 1.5 GB group, 16 more with the fault, svc protected by oom_score_adj; orphan_procs: a job runner that kills only the parent of each job). Five need code in the programs (short_timeout, crash_signal, stuck_call, stale_lock, sem_leak) and come next. Sampler gained a column cg_oom_kills_per_s. Both VMs prepared (current repo, 49 programs, NFS and audit tools) and running one fault and one healthy pilot per problem in C. KPIs are first guesses to be set from the pilots.

**Evidence:** dataset/preparation/v4/problems/{slow_network_fs,audit_overhead,signal_kill,oom_kill,orphan_procs}/problem.sh
