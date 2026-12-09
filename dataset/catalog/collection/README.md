# Collection run lists

Copies of the run lists written while each batch was collected, kept in git so the history is local as
well as on Trillium. They are records of how the runs were collected; `../runs.csv` is the catalog to use.

| file | what | Trillium source |
|---|---|---|
| `INVENTORY-v2-20260921.csv` | v2 release inventory (Sock Shop + Train Ticket, 304 runs) | `dataset/archives/` |
| `v4_manifest_batch1.csv` | v4 batch 1, 114 runs (verdict per run) | `dataset/provenance/v4-batch1/v4_manifest.csv` |
| `v4_manifest_batch2.csv` | v4 batch 2, 308 runs | `dataset/provenance/v4-batch2/` |
| `v4_manifest_batch3.csv` | v4 batch 3, 84 runs (after the page_cache_stolen/java redo) | `dataset/provenance/v4-batch3/` |
| `v4_manifest_batch4.csv` | v4 batch 4, 100 runs (after the inode_full/node r3 redo) | `dataset/provenance/v4-batch4/` |

Copied 10-12-2026, md5-checked against Trillium. When a batch is added, copy its manifest here too.
