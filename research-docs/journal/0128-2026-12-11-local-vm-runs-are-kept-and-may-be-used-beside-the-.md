# 0128 · decision · Local VM runs are kept and may be used beside the GCP runs

- **type:** decision
- **date:** 2026-12-11T23:39-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.3 · side task T0.8
- **engine:** 0.7.0

Every run made on the local development VM is kept: stop copies the runs out of the VM disk to ~/v4local/runs (add-only), revert refuses until that copy is fresh, and a re-run moves the older run aside. When used, local runs are registered as their own campaign with the machine named (4 vCPU, 8 GB, Intel hybrid laptop, stock -generic kernel), never mixed in silently; a natural use is the T0.9 portability set.

**Why:** Owner, 12-12-2026: 'do not delete the runs from this pc as well -> we can use them along with the vm collected runs'.
