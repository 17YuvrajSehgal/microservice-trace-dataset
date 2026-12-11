# Run log

One row per cluster job or long run: what, where, why, result.

| Date | Job id | Cluster | Script | Resources | Purpose | Result |
|---|---|---|---|---|---|---|
| 10-12-2026 | 30073530 | Nibi | `Blueprint/ticket-mining/run_on_nibi.sbatch` | 1 H100, 12 cores, 120 GB, 3 h limit | T0.0: mine 2,104 kept + 300 sampled-dropped partner tickets with Qwen3.8-27B (vLLM), script v2. Data in `/scratch/yuvraj17/ticket-mining/` (mode 700) | cancelled 22:27 before it started (0 GPU-h): the queue estimate moved to the next day |
| 10-12-2026 | 1533036 | Trillium GPU | `Blueprint/ticket-mining/run_on_trillium.sbatch` | 1 H100, 24 cores, debug lane, 1 h limit | T0.0: same work as above, on Trillium (Qwen3.8-27B already staged in `/scratch/yuvraj17/models/`). 1-hour debug jobs one after another, resumable; checksum guard on the ticket file | submitted 22:32 |
