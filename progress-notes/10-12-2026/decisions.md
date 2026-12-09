# 10-12-2026 decisions

## v4 batches 3 and 4 complete and on Trillium
- Batch 3: 84/84 runs (63 confirmed, 21 quiet). Batch 4: 100/100 (75 confirmed, 25 quiet). Every run passed the
  per-run gate (verdict, check_profile OK with no loss, injection.txt 3 snapshots, verification.png, kernel trace).
- inode_full/node fault r3 failed: the one-pass filler stopped at 511/512 (the program's temp file held the last
  inode at that instant) and the program kept reusing the one free inode. Filler now stays on during the fault
  (commit 0d90771); the other 14 fault runs were checked at 512/512 in their 30 s snapshot, so they stand. r3
  re-collected with the fix: confirmed 0 -> 40/s. Rejected runs kept in each batch's provenance (rejected_runs/).
- Moved VM -> Trillium directly (Trillium pulls with its restricted key ss_vm; forced command
  transfer/export_recipe.sh; /mnt/archive/runs symlinked to ~/archive/runs on the VMs). 12 archives, 41 GB, in
  /scratch/yuvraj17/stratatrace/v4/controlled/: run counts 84 and 100, every archive passes gzip -t.
- Both VMs stopped; their disks still hold the runs until the extract into dataset/runs + checksums is verified.
