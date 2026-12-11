# 0082 · result · Ticket mining run complete on Trillium: 620 problem records from 2,405 tickets (384 shareable)

- **type:** result
- **date:** 2026-12-10T23:33-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.0
- **engine:** 0.7.0

Qwen3.8-27B (vLLM, 1 H100, Trillium debug lane), script v2, thinking off, 48 requests at once: 2,393 tickets in 26:54 at 0.6 s per ticket (laptop Gemma: 18.6 s; Qwen with thinking on and 16 at once: about 10 s). Total GPU use tonight about 0.9 GPU-hours over 5 jobs (two failed by my mistakes: a start before the file copy, a broken line in the job script). Counts: 2,105 kept by the keyword filter + 300 random dropped tickets = 2,405 mined; 1,784 not a problem; 620 problems. Leak check blocked 549 of 620 on the first pass (function-style names, versions, paths, hashes, copied sentences); the repair step (model rewrites the flagged parts, check again) released 313; 236 stay blocked (copied text 114, name-like words 131, versions 46, paths 32). Fixed-choice fields of all 620 (counts only): environment build/CI 465, internal tools 98, product software on device 32, lab/test 25; kernel-trace-visible yes 125. Records are specific: 8.6 technical details per shared record; 268 of 384 have OS-level evidence. Prefilter recall: 15 of the 300 sampled dropped tickets were problems (5%), so about 600 more problems may sit in the 12,019 dropped tickets. One ticket is too long for the 131k context. Record text not yet read by the assistant: waiting for the owner to review the shareable file.

**Evidence:** research-docs/RUNLOG.md; /scratch/yuvraj17/ticket-mining/out_v2 on Trillium
