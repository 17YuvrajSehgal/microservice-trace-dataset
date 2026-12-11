# 0080 · note · Ticket mining: first 745 tickets reviewed; script v2; cluster run planned

- **type:** note
- **date:** 2026-12-10T22:11-05:00
- **by:** claude
- **stage:** 3 Execute · task T0.0
- **engine:** 0.7.0

Laptop run (Gemma 4 E4B) after 745 of 2,065 kept tickets: 441 not a problem, 168 shared, 120 quarantined, 16 model errors. Shared records read (161): almost all are build / CI / release infrastructure problems; about 20 have an OS-level cause, mostly matching existing blueprints; new candidates: NFS stalls, entropy exhaustion, audit overhead on deletes, synchronized retries, short/long timeouts. Records were overviews: only 44 of 168 held a number. Quarantine analysed by counts only (text not read): 106 of 120 blocked by the name-shape check alone; about 48 were a bug (fields joined, so a field's first word counted as mid-sentence). Input: 189 kept tickets exceed 14,000 chars; only 64 contain kernel/log/tool output. v2: schema with technical_details, os_level_evidence, error_messages, environment, detail_level, frequency; prompt rule 'be specific, keep public OS names exactly'; long tickets keep start, end and evidence lines; per-field leak check with errno/signal/syscall/kallsyms allow list; --review/--recheck/--allow-file; --sample-dropped; model errors retried. run_on_nibi.sbatch: Qwen3.8-27B via the staged vLLM setup, one H100, 3 h, resumable. Not yet run on the cluster.

**Evidence:** Blueprint/ticket-mining/mine_tickets.py; Blueprint/ticket-mining/run_on_nibi.sbatch
