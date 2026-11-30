# 30-11-2026 decisions

## v4 batch 2 collected and on Trillium

- 308 runs, 17 families, 02:57 UTC. Every fault run confirmed (231), every healthy twin quiet
  (77). No pair skipped; batch 1's weak pair (Go cpu_starvation) has no counterpart here.
- On Trillium beside batch 1: archives in `v4/controlled/`, runs in
  `data/stratatrace-v4/controlled/` (422 runs in all), provenance in `v4_provenance_batch2`.
  Deleted on the VM (44 GB); the VM is stopped.
- Checksum lists: batch 2's lists named `SHA256SUMS.tmp` (the runner's temp file sat in the run
  folder while `find` ran), and re-extracting batch 1 brought back its self-listing lists. Fixed
  on Trillium by deleting that one line in all 422 lists; every other file then checked OK. The
  archives still carry the bad line, so **a fresh extract needs the same `sed`**. Runner fixed
  (temp file outside the folder), commit cc4bd91.
