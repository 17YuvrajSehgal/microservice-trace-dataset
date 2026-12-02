# Next steps (02-12-2026)
1. Unpack the 32 sampled v3 runs (Blueprint/eval/test_lists/montreal-v1/unpack_v3.txt, ~1 TB) - CPU job.
2. The user decides the LLM (hosted on a Trillium/Nibi GPU or API calls) and says when ready.
3. Agent pilot: the 4 pilot runs, test 2 mode (agent_v2 + the correct BLUEPRINT.md); score with eval/score.py;
   audit transcripts with agentic-rca/audit_leakage.py.
4. Then test 2 (177), test 3 (65), controls (27); test 6 (184) if time allows. Selector tests after the talk.
5. Open: blueprint 11 on v4 (11/24); the 23 / 2 / 14-v4 limits; audit earlier blueprint-mode transcripts for the
   path leak.
