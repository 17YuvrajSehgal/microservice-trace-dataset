# 0076 · note · Ticket-mining pipeline built and tested with a local model (T0.0 preparation)

- **type:** note
- **date:** 2026-12-10T18:05-05:00
- **by:** claude
- **stage:** 2 Scope
- **engine:** 0.7.0

Blueprint/ticket-mining/mine_tickets.py: local-only (refuses non-local servers), keyword prefilter, generic record by the local model (fixed schema), leak check without a model, resumable. Tested on LM Studio with Gemma 4 E4B Q4_K_M on the laptop (RTX 5060 8 GB): loaded with lms load --gpu max -c 16384 --parallel 2, 4.9 GB VRAM, GPU 80 C under load. Measured on invented tickets only: 19 s per ticket with reasoning, 8 s without (but it drops counts and priority values), about 13 s per ticket with 2 workers. Bugs fixed: percent sign in the prompt broke formatting; keyword 'hang' matched 'change'; 7-word copy check flagged a generic phrase (now 10). Not yet run on real tickets; the 50-ticket hand-labelled pilot of T0.0 is still to do.

**Evidence:** Blueprint/ticket-mining/mine_tickets.py
