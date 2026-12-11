# Run log

One row per cluster job or long run: what, where, why, result.

| Date | Job id | Cluster | Script | Resources | Purpose | Result |
|---|---|---|---|---|---|---|
| 10-12-2026 | 30073530 | Nibi | `Blueprint/ticket-mining/run_on_nibi.sbatch` | 1 H100, 12 cores, 120 GB, 3 h limit | T0.0: mine 2,104 kept + 300 sampled-dropped partner tickets with Qwen3.8-27B (vLLM), script v2. Data in `/scratch/yuvraj17/ticket-mining/` (mode 700) | submitted 22:20; pending |
