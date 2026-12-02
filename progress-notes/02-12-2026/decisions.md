# 02-12-2026 decisions

## Before the agent pilot: two leaks closed, run lists fixed, tool chain smoke-tested
- LEAK 1, v4 names: 18 batch-2 programs are named after their fault (deadlock_c, crashloop_go, gcpause_go,
  prioinv_c, ...) and some threads by role (dl_wrong_order, sc_consumer, high/low/mid1/mid2). Found by listing
  every process/thread name in the 422 v4 indexes. leakguard now gives each its own alias "program-xxxxxx"
  (it is the victim or culprit, so the agent can still point at it; unmask() restores it for scoring).
  high/low are masked only as names (event fields, name-like result fields). audit_leakage takes the list from
  leakguard. Injection tools (fsfreeze, hping3, chrt, stress-ng) stay visible: legitimate evidence.
- LEAK 2, paths: blueprint tool results echo their expanded command ("cmd"), so the run folder, trace folder and
  work folder - all naming the run id, and since the 30-11 layout the problem - reached the model in EVERY
  blueprint call. Guard.hide() now replaces them with $RUN/$TRACE/$WORK and the run id with its alias, even with
  masking off. Earlier blueprint-mode agent runs (old layout: the run id was in the path) may have had this leak:
  check their transcripts with audit_leakage before quoting them.
- Run lists (eval/make_test_lists.py, seed 20261202, committed before any agent run): pilot 4, test2 177, test3 65,
  test6 184, controls 27 = 214 distinct runs. v3 kept (32 problems exist only there): its 32 sampled runs must be
  unpacked first (unpack_v3.txt, about 1 TB).
- Smoke test (eval/smoke_pilot.py, no model, Trillium login node, agentv2venv): 20/20 calls ok, 0 leaks; the
  four pilot runs give the right tool verdicts (cap, slow dependency, busy GC, and quiet on the healthy twin).

## The 32 sampled v3 runs unpacked in place (job 2996577)
- Kernel traces of the v3 runs in Blueprint/eval/test_lists/montreal-v1/unpack_v3.txt (384 files, 96 GiB gzipped,
  about 20-30 GB each unpacked) unpacked in the working copy, like v4 on 30-11; archives keep the gzipped form.
  1 min 21 s on one node; 0 .gz left; babeltrace reads them. Scratch 19 of 25 TiB.
- Note: the per-run SHA256SUMS still list the .gz names for these runs (as for v4): verify against the archives.
- Every run in the agent test lists can now be read and sliced by the agent's tools.
