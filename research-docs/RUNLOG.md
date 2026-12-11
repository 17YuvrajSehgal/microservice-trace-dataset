# Run log

One row per cluster job or long run: what, where, why, result.

| Date | Job id | Cluster | Script | Resources | Purpose | Result |
|---|---|---|---|---|---|---|
| 10-12-2026 | 30073530 | Nibi | `Blueprint/ticket-mining/run_on_nibi.sbatch` | 1 H100, 12 cores, 120 GB, 3 h limit | T0.0: mine 2,104 kept + 300 sampled-dropped partner tickets with Qwen3.8-27B (vLLM), script v2. Data in `/scratch/yuvraj17/ticket-mining/` (mode 700) | cancelled 22:27 before it started (0 GPU-h): the queue estimate moved to the next day |
| 10-12-2026 | 1533036 | Trillium GPU | `Blueprint/ticket-mining/run_on_trillium.sbatch` | 1 H100, 24 cores, debug lane, 1 h limit | T0.0: same work as above, on Trillium (Qwen3.8-27B already staged in `/scratch/yuvraj17/models/`). 1-hour debug jobs one after another, resumable; checksum guard on the ticket file | failed after 8 s by design: it started before the ticket file was copied (guard, exit 2) |
| 10-12-2026 | 1533061 | Trillium GPU | same | 1 H100, debug, 1 h | T0.0 with thinking on, 16 at once | cancelled after 12 min on the owner's decision (Q-019). Measured: server up in 165 s; about 10 s per ticket, 650 tokens/s; 12 tickets written |
| 10-12-2026 | 1533151 | Trillium GPU | same, `WORKERS=48 MINER_ARGS=--no-reasoning`, context 131,072, max 250,000 chars | 1 H100, debug, 1 h | T0.0 with thinking off, 48 at once (Q-019 = A) | COMPLETED in 26:54 (0.45 GPU-h). 2,393 tickets at 0.6 s per ticket; server up in 150 s; about 1,000 answer tokens/s, 48 requests running. The job ended by itself with 33 min unused |
| 10-12-2026 | 1533478 | Trillium GPU | same, `-t 00:30:00`, with the repair pass | 1 H100, debug, 30 min | T0.0: retry the model errors, then repair the records the leak check blocked. Output backed up first to `out_v2_before_repair` | COMPLETED in 1:47 but the repair did not run: a broken line continuation in the job script made the miner reject its arguments. About 0.03 GPU-h. Lesson: test a job script's command lines without a GPU before submitting |
| 10-12-2026 | 1533541 | Trillium GPU | same, repair command fixed (`bash -n` checked) | 1 H100, debug, 30 min | T0.0: the repair pass over 549 blocked records | COMPLETED in 10:50 (0.18 GPU-h). 313 of 549 blocked records repaired and released; 236 stay blocked. Final: 384 shared, 236 blocked, 1,784 not a problem, 1 ticket too long for the context |
