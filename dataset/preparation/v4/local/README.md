# Local development VM (v4)

A local Ubuntu 24.04 VM under QEMU/KVM inside WSL, for writing, testing and piloting v4 recipes before they go to the
GCP collection VMs (owner decision Q-030, 12-12-2026). The final runs are collected on GCP.

**Every local run is kept** (owner, 12-12-2026): `stop` copies all runs out of the VM to `~/v4local/runs/` (add-only),
`revert` refuses until that copy is fresh, and a re-run moves the older run aside instead of deleting it. Local runs
can be used beside the VM runs, registered as their own campaign with this machine named (4 vCPU, 8 GB, Intel hybrid
cores, stock `-generic` kernel): for example as part of the T0.9 portability set. They are never mixed in silently.

```bash
bash local_vm.sh create      # once: cloud image, 80 GB disk on top of it, cloud-init seed (user 17yuv, your SSH key)
bash local_vm.sh start       # 4 vCPU, 8 GB; SSH on 127.0.0.1:2222
bash local_vm.sh provision   # LTTng 2.15 (PPA, dkms, depmod), toolchains, repo, setup_vm.sh, build_all.sh, one pilot run
bash local_vm.sh ssh 'cmd'   # run a command inside
bash local_vm.sh fetch       # copy every run out to ~/v4local/runs (stop does this first)
bash local_vm.sh stop
bash local_vm.sh snapshot clean   # with the VM stopped; `revert clean` undoes a broken experiment in seconds
```

Needs in WSL: `qemu-system-x86 qemu-utils cloud-image-utils genisoimage`, and the user in group `kvm`
(`/dev/kvm` exists in WSL 2 on this laptop). Settings: `V4L_DIR`, `V4L_CPUS`, `V4L_MEM`, `V4L_DISK`, `V4L_PORT`, `V4L_KEY`.

Differences from the GCP VMs that matter when a recipe moves there:
- kernel: the stock Ubuntu `-generic` kernel here, Google's `-gcp` kernel there; tracepoints can differ, so the event
  check of each family is repeated on the GCP VM before its runs;
- 4 vCPU and 8 GB here, 12 vCPU and 40 GB there: checks that depend on CPU count (e.g. host busy cores) are
  calibrated again in the GCP pilot.
