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

## Agent pilot: 4 runs, gpt-6-luna on the OpenAI API, Trillium login node (correct blueprint given)
- Setup: Blueprint/eval/run_cell_openai.sh (November settings: 20 worker steps, 150k tokens/thread, reasoning none;
  key from ~/.rca_openai.env; only catalog runs can reach the API). Results bp_eval/openai/montreal-v1/pilot/.
- v4 GC pause: detected, right process, window IoU 0.98 (74 s, 0.59 M tokens in). Its healthy twin: "normal",
  correct (48 s, 0.41 M).
- Sock Shop CPU cap: answered "normal" with the RIGHT window (IoU 0.98) and the victim java's CPU waits in its own
  text; "the required CPU-cap signature was not verified". It never ran cap_check.py / cpu_ceiling.py /
  cpu_hogs.py (cap_check confirms this run in the no-model smoke test). 222 s, 1.08 M.
- Train Ticket slow DB: answered "normal" while describing the slow-DB signature (mysqld's answer gap up, answers
  still flowing). Never ran dep_lag.py (which confirms this run). 945 s, 1.55 M. Also used a wrong date once.
- So both misses are "found it, then abstained to normal", and both skipped the blueprint's decisive tool.
- Leak audit: what the model SAW had no path or run id (Guard.hide works). Remaining hard hits: (a) blueprint text
  itself names services (mysql, front-end, toxiproxy) - static, given by design in test 2, but blueprint 3 naming
  mysql is an in-sample hint; (b) tool tracebacks printed the blueprint tools folder -> now hidden as $TOOLS.
  The audit also reads result.json as a transcript (soft "mask_names absent" warnings): harmless, to tidy.
- Scorer note: TT slow_db target "mysql" vs an answer "mysqld ..." scores where=wrong; decide whether a process
  name that starts with the service name counts.

## Agent prompt: judgement instead of the "blueprint's fault or normal" rule
- Cause of both pilot misses: agent_v2 told a blueprint-given agent "Your fault_type is either the family this
  blueprint confirms or 'normal': when its decisive check fails, answer 'normal'". It did not separate "check
  failed" from "check not run", so agents that SAW the fault but had not run cap_check / dep_lag answered normal.
- Replaced by _JUDGEMENT (in every worker and synthesiser prompt, both modes): weigh 2-3 explanations including
  "nothing is wrong"; "not verified" is not "absent" - run the decisive check (a VERDICT script) before deciding,
  or decide from the rest with lower confidence; "normal" only when the evidence shows a healthy system; report
  the fault you actually see (also one other than the blueprint's) and say why; a calibrated confidence scale;
  a tool's VERDICT is strong evidence, not an order. The reviewer asks for another round when a signature was
  seen but its decisive check was not run. The selector keeps its own commit rule.
- This changes the agent: pilot results before and after are not comparable; re-run the 4 pilot runs on it.
