# Notes index

One row per paper. Read this first, then open only the notes you need. Round 1 (10-12-2026): 24 papers, 3 numbers spot-checked against the PDF in each.

## Expert procedures given to an LLM (closest to blueprints)

| Notes | Cite | Why it matters |
|---|---|---|
| [flow-of-action-2025](flow-of-action-2025.md) | (Pei et al., 2025) | Closest prior work: SOPs retrieved by name, turned into code by the LLM; big drop without SOPs. No wrong-SOP test, no kernel data. |
| [nissist-2024](nissist-2024.md) | (An et al., 2024) | TSGs turned into JSON step nodes linked by text; 20 engineers, 5 incidents, no baseline beyond manual work. |
| [stepfly-2026](stepfly-2026.md) | (Mao et al., 2026) | TSGs as a DAG that a scheduler enforces; assumes the right TSG is known (no selector, no wrong-TSG test). |
| [autotsg-2022](autotsg-2022.md) | (Shetty et al., 2022) | Evidence that human-written TSGs help in production; mining and recommending TSGs. |
| [rcacopilot-2024](rcacopilot-2024.md) | (Chen et al., 2024) | Expert "incident handlers" per alert type collect data; the LLM only classifies. Handlers never name the root cause. |
| [roy-2024-llm-agents-rca](roy-2024-llm-agents-rca.md) | (Roy et al., 2024) | ReAct agent works only with team runbooks (KBAs); effect of runbooks never measured. |
| [self-evolving-rca-harness](self-evolving-rca-harness.md) | (Huang et al., 2026) | Expert knowledge mined automatically from past cases; same two apps as ours, no kernel data, single runs. |
| [x-lifecycle-2024](x-lifecycle-2024.md) | (Goel et al., 2024) | Extra context (dependencies, past incidents) for an LLM; small gains, ticket text only. |
| [tn-autorca-2025](tn-autorca-2025.md) | (Wu et al., 2025) | Agent writes and repairs a diagnosis program; scored on the same cases it was repaired on (no held-out set). |

## LLM RCA agents and how they fail

| Notes | Cite | Why it matters |
|---|---|---|
| [rcagent-2024](rcagent-2024.md) | (Wang et al., 2024) | Tool-using agent on production Flink jobs; local model for privacy; possible label leak. |
| [mabc-2024](mabc-2024.md) | (Zhang et al., 2024) | Multi-agent RCA on Train Ticket (one of our apps); fixed roles, not per-problem procedures. |
| [openrca-2025](openrca-2025.md) | (Xu et al., 2025) | Main public LLM-RCA benchmark; best 11.34% fully correct; its RCA-agent is our natural "no blueprint" counterpart. |
| [stalled-biased-confused-2026](stalled-biased-confused-2026.md) | (Riddell et al., 2026) | 16-code taxonomy of RCA reasoning failures; no code for our "found the signature, answered normal" failure. |

## Benchmarks and evaluation practice

| Notes | Cite | Why it matters |
|---|---|---|
| [aiopslab-2025](aiopslab-2025.md) | (Chen et al., 2025) | Best-known agent benchmark on live microservices; no kernel data, no expert procedures, single runs. |
| [itbench-2025](itbench-2025.md) | (Jha et al., 2025) | Best agent names the root-cause component in 13.81% of runs; no expert procedures, no kernel data. |
| [rcaeval-2025](rcaeval-2025.md) | (Pham et al., 2025) | Standard non-LLM baselines (BARO, CIRCA, RCD, TraceRCA) and AC@k metrics on Sock Shop and Train Ticket. |
| [torai-2026](torai-2026.md) | (Pham et al., 2026) | "Blind spots" = services without traces; simple z-score gets about 0.9 Avg@5. Threat: metric baselines are strong on our apps. |
| [pooled-leaderboards-2026](pooled-leaderboards-2026.md) | (Hu et al., 2026) | Pooled scores hide per-system winners; a per-environment reporting protocol we can adopt. |

## Kernel-trace analysis (our data type)

| Notes | Cite | Why it matters |
|---|---|---|
| [giraldeau-2016](giraldeau-2016.md) | (Giraldeau & Dagenais, 2016) | Critical-path wait analysis from LTTng wake-ups; base of several blueprint tools. |
| [depgraph-2020](depgraph-2020.md) | (Ezzati-Jivan et al., 2020) | Wait-dependency graphs from kernel events; output is a graph an expert reads, no accuracy numbers. |
| [wperf-2018](wperf-2018.md) | (Zhou et al., 2018) | Classic off-CPU wait-for-graph root cause (OSDI); the algorithmic baseline a reviewer will name. |
| [gelle-2021](gelle-2021.md) | (Gelle et al., 2021) | Joins app spans and kernel events in one LTTng clock; more precise than our docker-log relay. |
| [kohyarnejadfard-2022](kohyarnejadfard-2022.md) | (Kohyarnejadfard et al., 2022) | LSTM anomaly detection on LTTng spans of an industrial system; detects, does not diagnose. |
| [shahedi-2026](shahedi-2026.md) | (Shahedi et al., 2026) | Performance archetypes found by clustering LTTng/uftrace paths; never checked against labels. |
| [ezaz-2026-taaf](ezaz-2026-taaf.md) | (Ezaz et al., 2026) | Same lab. Kernel trace + knowledge graph + LLM answers descriptive questions; not RCA, not an agent. |
| [patel-2026-traceassist](patel-2026-traceassist.md) | (Patel et al., 2026) | Same lab, user co-author. Analyzers measure, LLM answers yes/no on 9 small programs; not held out. Names the partner (see Q-009). |
| [nitu-2026-argus](nitu-2026-argus.md) | (Nitu et al., 2026) | Agent writes eBPF probes; a fixed threshold rule decides, cutting wrong diagnoses 19/60 to 1/60. Supports verdict tools. |
| [egersdoerfer-2025-ioagent](egersdoerfer-2025-ioagent.md) | (Egersdoerfer et al., 2025) | LLM I/O-trace diagnosis with RAG over 66 papers; raises "why not RAG instead of blueprints?". |
| [ekhlasi-2025-hybridrca](ekhlasi-2025-hybridrca.md) | (Ekhlasi et al., 2025) | Same tracing community: spans trigger targeted LTTng kernel tracing; RCA ranks spans; the kernel-to-cause step is left to a human; kernel part never scored for accuracy. |
| [wang-2026-kerneldiag](wang-2026-kerneldiag.md) | (Wang et al., 2026) | Kernel crash localisation, not performance and no tracing; baselines got less data. Background. |

## Round 1 search: procedure-guided agents and selection (added 10-12-2026)

| Notes | Cite | Why it matters |
|---|---|---|
| [bi-2026-free-to-look](bi-2026-free-to-look.md) | (Bi et al., 2026) | Biggest threat: free harnesses (65-77% top-1) beat SOP and fixed-stage agents (16-53%). No kernel data, location only, published agents run once; the authors propose optional procedures as next step. Defines the baselines we need. |
| [li-2026-self-defining-operator](li-2026-self-defining-operator.md) | (Li et al., 2026) | Detectors trigger playbooks with a "decide step"; same shape as selector + blueprint. Zero-token detectors route as well as an LLM. Kubernetes state only. |
| [sinha-2026-e4](sinha-2026-e4.md) | (Sinha et al., 2026) | Agent limited to a small operator language, 5x cheaper; LLM never sees data. Its "tools without procedure" ablation is one we should copy. |
| [somani-2025-drp](somani-2025-drp.md) | (Somani et al., 2025) | Meta's coded playbooks; hand-linked to alerts, no accuracy numbers. Industry evidence for coded procedures. |
| [pan-2026-tsg-suggester](pan-2026-tsg-suggester.md) | (Pan et al., 2026) | Guide recommendation = our selector problem: Top-1 54.78% on 112 guides; no held-out split. |
| [yang-2026-tsguard](yang-2026-tsguard.md) | (Yang et al., 2026) | On-call knowledge mined into verification scripts; chronological split; beats RCACopilot. |
| [zhang-2026-agentic-memory-rca](zhang-2026-agentic-memory-rca.md) | (Zhang et al., 2026) | Memory of past cases guides RCA on Train Ticket; speedups stated as ratio minus 1; single runs. |
| [luo-2025-opsagent](luo-2025-opsagent.md) | (Luo et al., 2025) | Self-evolving multi-agent RCA; "+46.63%" is relative (about +5 points). |
| [dong-2026-skills-harmful](dong-2026-skills-harmful.md) | (Dong et al., 2026) | Paired runs show loaded skills cause failures; method for our wrong-blueprint test, which they did not force. |
| [li-2026-sopbench](li-2026-sopbench.md) | (Li et al., 2026) | Agents given every verdict still fail 12-38%; a checklist raised unsafe actions 21 to 74. Matches our pilot. |

| [zhao-2026-oscope](zhao-2026-oscope.md) | (Zhao et al., 2026) | Closest competitor (ICSE-SEIP): SOP text matched by title embedding for Linux OS failures at Alibaba. Reads metrics, logs and sampled stacks, no kernel event traces; no selector accuracy, no wrong/missing SOP test, no held-out split. |
| [gao-2026-rcaflow](gao-2026-rcaflow.md) | (Gao et al., 2026) | TSGs/SOPs turned into behavior-tree workflows picked by embedding; no-knowledge ablation 40.44 to 12.50; no wrong-workflow test, tuned on test data. |
| [lyu-2026-hero](lyu-2026-hero.md) | (Lyu et al., 2026) | Counter-position: SOP coverage is low (9%, undefined); keeps 3 hypotheses and asks the separating question. Suggests our selector return top 3 and decide by verdict tools. |
| [xiao-2026-runbookfx](xiao-2026-runbookfx.md) | (Xiao et al., 2026) | LLM writes typed, safety-checked runbooks per incident; checks safety, not diagnosis; 33% of failures from missing low-level telemetry. |
| [xiao-2026-tsgen](xiao-2026-tsgen.md) | (Xiao et al., 2026) | LLM generates TSGs from incident text; never executes a guide to check its diagnosis. Relevant to "why hand-write blueprints?". |
| [lascasas-2024-llexus](lascasas-2024-llexus.md) | (Las-Casas et al., 2024) | Early agent that executes TSGs at Microsoft; 3 case studies and a cost model, no accuracy evaluation. |
| [zhang-2026-aiops2](zhang-2026-aiops2.md) | (Zhang et al., 2026) | Position paper: operational knowledge as versioned artifacts; open problems (checking procedures, wrong knowledge, drift) that our work answers or must list as threats. |

## Round 1 search: evaluation and failure analysis (added 10-12-2026)

| Notes | Cite | Why it matters |
|---|---|---|
| [wang-2026-cloud-opsbench](wang-2026-cloud-opsbench.md) | (Wang et al., 2026) | Frozen tool answers for reproducibility; evidence-completeness metrics we can borrow; SOP runbooks help little or hurt. |
| [muhammad-2026-where-rca-fails](muhammad-2026-where-rca-fails.md) | (Muhammad et al., 2026) | Splits error into retrieval vs reranking; maps to selector vs agent error, plus a recovery term for wrong blueprints. |
| [kim-2026-why-agents-fail](kim-2026-why-agents-fail.md) | (Kim et al., 2026) | 12 agent pitfalls on OpenRCA; no code for a false "normal"; claims prompts alone do not fix misreading. |
| [clark-2026-sregym](clark-2026-sregym.md) | (Clark et al., 2026) | Live benchmark; agents fail on OS/hardware and silent CPU/memory-cap problems (our area); no kernel data; no held-out split. |

## Classic (non-LLM) RCA methods: related work and baseline candidates (added 10-12-2026)

All need metrics, traces or labels; none reads kernel data or names the mechanism; none runs on the v4 programs or the industry case.

| Notes | Cite | Why it matters |
|---|---|---|
| [pham-2024-baro](pham-2024-baro.md) | (Pham et al., 2024) | Main metric baseline: public code, metrics only, about 0.95 Avg@5 on Sock Shop; assumes faults move latency/errors, so it should fail on our quiet families. |
| [pham-2024-causal-rca-how-far](pham-2024-causal-rca-how-far.md) | (Pham et al., 2024) | 21 RCA methods compared: NSigma and BARO beat causal methods; random floor about 0.35 on Sock Shop; a 60 s time error breaks NSigma on Train Ticket. |
| [shan-2019-epsilon-diagnosis](shan-2019-epsilon-diagnosis.md) | (Shan et al., 2019) | Cheap two-window statistical test; runs on our metrics. |
| [ikram-2022-rcd](ikram-2022-rcd.md) | (Ikram et al., 2022) | Causal discovery on metrics; already tried on Sock Shop (top-1 about 0.36-0.41); public code. |
| [li-2022-circa](li-2022-circa.md) | (Li et al., 2022) | Causal regression; gain mostly from a heuristic; needs call graph and metric mapping. |
| [meng-2020-microcause](meng-2020-microcause.md) | (Meng et al., 2020) | Causal graph + random walk; a hand-made priority table may do most of the work. |
| [wu-2020-microrca](wu-2020-microrca.md) | (Wu et al., 2020) | Graph + PageRank on Sock Shop; needs per-call latency from a service mesh we do not run. |
| [yu-2021-microrank](yu-2021-microrank.md) | (Yu et al., 2021) | Trace-based spectrum ranking; needs full spans; tuned on its main dataset. |
| [li-2021-tracerca](li-2021-tracerca.md) | (Li et al., 2021) | Trace-based RCA; needs full spans; given the true fault window. |
| [yu-2023-nezha](yu-2023-nezha.md) | (Yu et al., 2023) | Multi-modal interpretable RCA; its dataset (used by HybridRCA) has no kernel data. |
| [zhang-2023-diagfusion](zhang-2023-diagfusion.md) | (Zhang et al., 2023) | Supervised multi-modal; needs labelled training runs we lack. |
| [lee-2023-eadro](lee-2023-eadro.md) | (Lee et al., 2023) | Supervised multi-modal; 3 fault types at light load. |
| [yao-2024-chain-of-event](yao-2024-chain-of-event.md) | (Yao et al., 2024) | Learned event chains "beat experts"; random split, gap about one incident on one dataset. |
| [ahmed-2023-llm-root-cause-mitigation](ahmed-2023-llm-root-cause-mitigation.md) | (Ahmed et al., 2023) | Early fine-tuned LLMs on incident text; text-only, overstated "beats all baselines". |
| [zheng-2024-lemma-rca](zheng-2024-lemma-rca.md) | (Zheng et al., 2024) | Multi-modal RCA dataset: metrics and logs only, about 4 scored cases per IT system. |

## Systems, apps and tracing foundations (added 10-12-2026)

| Notes | Cite | Why it matters |
|---|---|---|
| [zhou-2018-train-ticket](zhou-2018-train-ticket.md) | (Zhou et al., 2021) | Train Ticket origin (TSE); its memory-limit and SSL faults were never located with logs or app traces. |
| [gan-2019-deathstarbench](gan-2019-deathstarbench.md) | (Gan et al., 2019) | Benchmark suite without labelled faults; low CPU use can hide the blocking culprit (supports wait-based blueprints). |
| [desnoyers-2006-lttng](desnoyers-2006-lttng.md) | (Desnoyers & Dagenais, 2006) | LTTng design; "about 2%" overhead excludes a 9.5% syscall-heavy load. |
| [gebai-2018-tracer-survey](gebai-2018-tracer-survey.md) | (Gebai & Dagenais, 2018) | LTTng 92 ns/event vs ftrace 116, perf 121, eBPF 128-140; micro-benchmarks only, so we need our own overhead numbers. |
| [sigelman-2010-dapper](sigelman-2010-dapper.md) | (Sigelman et al., 2010) | App tracing shows where, not why; says kernel events would help (p. 13). |
| [mace-2015-pivot-tracing](mace-2015-pivot-tracing.md) | (Mace et al., 2015) | Targeted dynamic tracing needs to know where to look; queries can run offline on stored events. |

## Agent foundations and failure attribution (added 10-12-2026)

| Notes | Cite | Why it matters |
|---|---|---|
| [yao-2023-react](yao-2023-react.md) | (Yao et al., 2023) | Base agent loop; prompts alone move results 48 to 71 (best picked on test): wording-sensitivity threat for blueprints. |
| [deshpande-2025-trail](deshpande-2025-trail.md) | (Deshpande et al., 2025) | 20-category error taxonomy for agent runs; LLM judges score poorly, so human-check any LLM labelling of our transcripts. |
| [zhang-2025-which-agent-fails](zhang-2025-which-agent-fails.md) | (Zhang et al., 2025) | Failure attribution to agent and step; our correct/wrong/no-blueprint reruns do the fix-and-rerun test it only defines. |

## Mechanism references for blueprints, batch 1 (added 10-12-2026)

Each note lists the kernel events and signals the paper implies for its blueprint (marked as our inference where the paper does not trace).

| Notes | Cite | Blueprint | Why it matters |
|---|---|---|---|
| [lozi-2016-wasted-cores](lozi-2016-wasted-cores.md) | (Lozi et al., 2016) | anomaly_cpu | Idle CPUs while threads wait = placement/balancing bug, not saturation. |
| [ugedal-2022-cfs-throttling](ugedal-2022-cfs-throttling.md) | (Ugedal & Kumar, 2022) | svc_cpu_cap | CFS can throttle below quota; healthy runs show some throttling (6.8% of periods), so use a tolerance. |
| [weiner-2022-tmo](weiner-2022-tmo.md) | (Weiner et al., 2022) | svc_mem_cap | Memory cap can appear as file refault IO stalls in Java; start-up faults are not a cap. |
| [zhang-2013-cpi2](zhang-2013-cpi2.md) | (Zhang et al., 2013) | noisy_neighbor | Interference mostly via cache (CPI); our traces see only the run-queue form; suspect-scoring formula usable as a tool. |
| [lo-2016-heracles](lo-2016-heracles.md) | (Lo et al., 2016) | noisy_neighbor | Interference channels; LLC and DRAM bandwidth are blind spots for LTTng. |
| [arzani-2016-netpoirot](arzani-2016-netpoirot.md) | (Arzani et al., 2016) | svc_net / anomaly_net | Each network fault bends TCP differently at the client (RTT, bytes, dup ACKs, zero window). |
| [gunawi-2016-cloud-outages](gunawi-2016-cloud-outages.md) | (Gunawi et al., 2016) | several | Outage causes; we cover network and load storms, not upgrades (16%). |
| [yang-2020-dns-failures](yang-2020-dns-failures.md) | (Yang et al., 2020) | dns_delay | Weak background (answers without records); lost queries are outside its view. |
| [franke-2002-futexes](franke-2002-futexes.md) | (Franke et al., 2002) | deadlock, lock_contention | Kernel sees futexes only when contended and cannot name the holder. |
| [lu-2008-concurrency-bugs](lu-2008-concurrency-bugs.md) | (Lu et al., 2008) | deadlock | 30 of 31 deadlocks need at most 2 threads/2 locks; self-deadlock and spin hangs escape our rule. |
| [tu-2019-go-concurrency](tu-2019-go-concurrency.md) | (Tu et al., 2019) | deadlock | Most Go blocking bugs are channel-based; goroutines are invisible to kernel traces. |
| [rezazadeh-2020-lock-contention](rezazadeh-2020-lock-contention.md) | (Rezazadeh et al., 2020) | lock_contention | Futex + scheduler events for lock analysis; reports 25% overhead with all kernel events. |
| [bronson-2021-metastable](bronson-2021-metastable.md) | (Bronson et al., 2021) | dependency_outage, retry_storm | Metastable = stays bad after trigger removal; our blueprints do not test persistence. |
| [dai-2018-timeout-problems](dai-2018-timeout-problems.md) | (Dai et al., 2018) | conn_pool, dependency_outage | 156 timeout bugs; fixed-length waits and retries as signals. |
| [timeout-problems-extended](timeout-problems-extended.md) | (Dai et al., 2018) | dependency_outage | Slide deck of the same study; cite the paper instead. |
| [ghanavati-2020-resource-leaks](ghanavati-2020-resource-leaks.md) | (Ghanavati et al., 2019) | fd_exhaustion, conn_pool | Leak causes in Java; fd and socket-state signals. |
| [patent-11750692-conn-pool](patent-11750692-conn-pool.md) | (US 11,750,692 B2, 2023) | conn_pool | Detection rules without numbers or evaluation. |
| [gassais-2020-host-ids](gassais-2020-host-ids.md) | (Gassais et al., 2020) | data_exfiltration | Read-then-send check idea; scores inflated by circular labels. |
| [replicawatcher-2024](replicawatcher-2024.md) | (El Khairi et al., 2024) | data_exfiltration | Replica comparison of "new names"; complements our volume rule. |

## Remaining papers, batch 2 (added 10-12-2026)

| Notes | Cite | Topic | Why it matters |
|---|---|---|---|
| [wert-2013-ppd](wert-2013-ppd.md) | (Wert et al., 2013) | prior art (supervisor pick) | Problem hierarchy + detection strategies = selector + blueprints, via live load experiments (about 3 h); its TPC-W problems map to our blueprints 6, 30, 32; no held-out set. Key related work. |
| [wert-2015-dynamicspotter](wert-2015-dynamicspotter.md) | (Wert, 2015) | prior art (supervisor pick) | 2-page tool demo of the PPD tree; reviewer threat "DynamicSpotter + LLM". |
| [fu-2025-msofsanomaly](fu-2025-msofsanomaly.md) | (Fu et al., 2025) | modality (supervisor pick) | Metrics alone 65-76% false alarms; traces carry the signal; post-fault "pseudo-normal" windows. |
| [song-2024-asfc](song-2024-asfc.md) | (Song et al., 2024) | modality (supervisor pick) | Same apps; weak memory leaks look normal in metrics; 6-7 cases per fault. |
| [beyond-fault-localization-2026](beyond-fault-localization-2026.md) | (2026, preprint) | LLM RCA agents | Agents 4.1% on node and 2.1% on disk faults (below service tier); 79-90% on Train Ticket without procedures. |
| [siriushelper](siriushelper.md) | (2026, preprint) | SOP agents | SOPs read by text similarity; removing them 73% to 63%; 100 cases, possible leak. |
| [fixitflow](fixitflow.md) | (2026, preprint) | generated guides | Factual accuracy 2.92/5; no engineer would adopt; supports tested blueprints. |
| [mining-root-cause-knowledge-2022](mining-root-cause-knowledge-2022.md) | (ICSE-SEIP 2022) | mined knowledge | 6-word root-cause labels; helps only repeats (4-6%). |
| [sha-1990-priority-inheritance](sha-1990-priority-inheritance.md) | (Sha et al., 1990) | priority_inversion | Classic definitions; our "chained inversion" is their "transitive blocking". |
| [mogul-2001-nagle](mogul-2001-nagle.md) | (Mogul & Minshall, 2001) | nagle_delayed_ack | 200 ms BSD timer; our 40 ms Linux value needs a kernel source. |
| [davis-2018-first-class-timeouts](davis-2018-first-class-timeouts.md) | (Davis et al., 2018) | event_loop_block | Blocking also via sync file calls and worker-pool exhaustion (blueprint 17 misses both). |
| [drasync-2022](drasync-2022.md) | (Turcotte et al., 2022) | event_loop_block | Await-in-loop leaves the loop idle; shows code_serial_awaits is mislabelled (Q-010). |
| [jin-2012-performance-bugs](jin-2012-performance-bugs.md) | (Jin et al., 2012) | code_* | Real perf bugs need special inputs; injected ones may be easier (threat). |
| [chen-2014-orm-antipatterns](chen-2014-orm-antipatterns.md) | (Chen et al., 2014) | code_n_plus_one | One-by-one processing = N+1; many short DB waits vs one long wait (slow_query). |
| [yang-2018-db-perf-bugs](yang-2018-db-perf-bugs.md) | (Yang et al., 2018) | slow_db, code_* | DB-backed web app perf bugs; kernel signatures per class. |
| [db-access-bugs-java-2024](db-access-bugs-java-2024.md) | (2024, preprint) | slow_db | Mostly functional bugs; no lock or slow-query class. |
| [suneja-2020-cryptomining-containers](suneja-2020-cryptomining-containers.md) | (Karn et al., 2021) | resource_abuse | Syscall-based mining detection; random split inflates 97%. |
| [waseem-2021-issues-five-microservices](waseem-2021-issues-five-microservices.md) | (Waseem et al., 2021) | coverage | 0.65% of issues are performance; possible Sock Shop mislabel. |
| [waseem-2023-issues-causes-solutions](waseem-2023-issues-causes-solutions.md) | (Waseem et al., 2023) | coverage | About 16% runtime issues, 1.67% performance; survey: 63% face perf issues often. |

## Remaining papers, batch 3 (added 10-12-2026)

| Notes | Cite | Topic | Why it matters |
|---|---|---|---|
| [wu-2021-ts-benchmarks-flawed](wu-2021-ts-benchmarks-flawed.md) | (Wu & Keogh, 2021) | evaluation | Triviality, mislabels, run-to-failure bias: report a fixed-threshold baseline per problem. |
| [le-2022-log-ad-how-far](le-2022-log-ad-how-far.md) | (Le & Zhang, 2022) | evaluation | Random split F1 0.927 vs time split 0.426; 1% label noise -37%: supports our run-level frozen split. |
| [schmidl-2022-timeeval](schmidl-2022-timeeval.md) | (Schmidl et al., 2022) | evaluation | 158 detectors: simple methods match deep ones; tuning data inside the test set. |
| [ml-log-ad-study-2025](ml-log-ad-study-2025.md) | (2025, preprint) | evaluation | Random Forest matches deep log models; random splits with duplicates leak. |
| [adams-2007-bocpd](adams-2007-bocpd.md) | (Adams & MacKay, 2007) | baseline basis | Change-point method under BARO; assumes abrupt changes. |
| [xu-2018-donut](xu-2018-donut.md) | (Xu et al., 2018) | metrics AD | VAE anomaly detection on seasonal KPIs; background. |
| [lin-2024-neural-granger-rca](lin-2024-neural-granger-rca.md) | (Lin et al., 2024) | baseline option | Metrics-only RCA with public code; 5 cases per cell, table errors. |
| [sambasivan-2014-tracing-design](sambasivan-2014-tracing-design.md) | (Sambasivan et al., 2014) | tracing | Request tracing misses contention and uninstrumented code; 16% unsampled overhead. |
| [zhang-2023-hindsight-tracing](zhang-2023-hindsight-tracing.md) | (Zhang et al., 2023) | tracing | Retroactive sampling; full on-disk tracing is costly; LTTng snapshot mode is our deployment answer. |
| [huang-2024-mint](huang-2024-mint.md) | (Huang et al., 2025) | tracing | Cheap all-request tracing; baselines set up in Mint's favour. |
| [zheng-2025-agentsight](zheng-2025-agentsight.md) | (Zheng et al., 2025) | tracing agents | eBPF observability for AI agents; overhead claim only on average. |
| [he-2018-drain-dag](he-2018-drain-dag.md) | (He et al., 2018) | logs | Drain parser; our logtool only masks variables and its template accuracy is unmeasured. |
| [zhu-2019-log-parsing-benchmark](zhu-2019-log-parsing-benchmark.md) | (Zhu et al., 2019) | logs | 13 parsers on 16 datasets; tuned on the scoring set. |
| [le-2023-logppt](le-2023-logppt.md) | (Le & Zhang, 2023) | logs | Few-shot LLM log parsing; rare templates 0.599. |
| [zhu-2023-loghub](zhu-2023-loghub.md) | (Zhu et al., 2023) | datasets | Log dataset collection; model for a dataset release. |
| [bakhtin-2025-lo2](bakhtin-2025-lo2.md) | (Bakhtin et al., 2025) | datasets | Logs + metrics, no injected faults; fault and normal runs differ in length (check ours). |
| [chen-2023-empowering-practical-rca](chen-2023-empowering-practical-rca.md) | (Chen et al., 2023) | LLM RCA | Earlier draft of RCACopilot; cite the EuroSys 2024 version. |
| [schick-2023-toolformer](schick-2023-toolformer.md) | (Schick et al., 2023) | agents | LLMs learning to call tools; background. |
| [wang-2023-voyager](wang-2023-voyager.md) | (Wang et al., 2023) | agents | Skill library = analogue of our blueprint library; critic unmeasured, library never re-checked. |

## Remaining papers, batch 4 (added 10-12-2026)

| Notes | Cite | Topic | Why it matters |
|---|---|---|---|
| [desnoyers-2012-lockless-buffering](desnoyers-2012-lockless-buffering.md) | (Desnoyers & Dagenais, 2012) | LTTng | Lockless buffers; discard mode counts lost events; 35% overhead and 21.8M lost events when tracing to the same disk as an I/O-heavy load (threat for our disk families). |
| [os-noise-linux-kernel](os-noise-linux-kernel.md) | (de Oliveira et al., 2023) | OS noise | osnoise definition (µs, task ready to run); its IRQ-affinity case matches blueprint 10; caution on the term "OS noise" for second-scale cgroup limits. |
| [resource-lifecycle-noise-detection](resource-lifecycle-noise-detection.md) | (Noferesti et al., 2024) | kernel events | Same lab; same kernel events as our disk/CPU-wait/IRQ blueprints; no decision rule or accuracy. |
| [os-noise-browser-benchmarking](os-noise-browser-benchmarking.md) | (Toufie et al., 2024) | OS noise | Eight mitigations together; no browser tested; no direct noise measurement. |
| [kaldor-2017-canopy](kaldor-2017-canopy.md) | (Kaldor et al., 2017) | tracing | Cannot see lock/scheduler blocking; diagnosis by intuition; no accuracy. |
| [li-2022-enjoy-observability](li-2022-enjoy-observability.md) | (Li et al., 2022) | tracing practice | Industrial RCA = visualization + expertise; data fusion hardest; no kernel tracing. |
| [lascasas-2019-sifter](lascasas-2019-sifter.md) | (Las-Casas et al., 2019) | sampling | Keeps unusual paths, drops slow normal-path traces (our cap/neighbour/IO faults). |
| [he-2023-steam](he-2023-steam.md) | (He et al., 2023) | sampling | Biased sampling changes distributions: ratio/rate rules break on sampled data. |
| [zhu-2025-unisage](zhu-2025-unisage.md) | (Zhu et al., 2025) | sampling | Analyse first, keep what diagnosis needs; blueprints could choose what to keep. |
| [yang-2026-gleaner](yang-2026-gleaner.md) | (Yang et al., 2026) | sampling | Online sampler; headline numbers inconsistent; possible label leak. |
| [chen-2025-tracezip](chen-2025-tracezip.md) | (Chen et al., 2025) | storage | Span compression; CTF already stores field layout once. |
| [du-2017-deeplog](du-2017-deeplog.md) | (Du et al., 2017) | log AD | 1-gram baseline within 2 points; baselines tuned on test. |
| [su-2019-omnianomaly](su-2019-omnianomaly.md) | (Su et al., 2019) | metric AD | Point-adjust and best-F1 threshold inflate scores: avoid in our scorer. |
| [zhang-2022-deeptralog](zhang-2022-deeptralog.md) | (Zhang et al., 2022) | trace+log AD | Train Ticket; test set 42% anomalous inflates precision. |
| [yu-2023-dl-vs-classical-log-ad](yu-2023-dl-vs-classical-log-ad.md) | (Yu et al., 2024) | log AD | Classical ML competitive with deep learning. |
| [he-2017-drain](he-2017-drain.md) | (He et al., 2017) | logs | Original Drain; hand-tuned per dataset. |
| [xpert-2023](xpert-2023.md) | (2023, preprint) | LLM ops | Learns KQL queries from past incidents; under 5% templates shared across services (app-specificity threat). |
| [deissenboeck-2011-quamoco](deissenboeck-2011-quamoco.md) | (Deissenboeck et al., 2011) | quality models | No direct link. |

## Last search candidates (added 10-12-2026)

| Notes | Cite | Topic | Why it matters |
|---|---|---|---|
| [jiang-2026-distdebug-bench](jiang-2026-distdebug-bench.md) | (Jiang et al., 2026) | evaluation | 3 attempts per bug; 12-30% flaky; statistics to copy (per-case mean, paired bootstrap, best-of-3 minus mean-of-3); label leak via paths; proposes verification tools, which blueprints are. |
| [jiang-2026-sok-agentic-skills](jiang-2026-sok-agentic-skills.md) | (Jiang et al., 2026) | skills | Taxonomy: blueprints = hybrid skill (procedure + code), selector = LLM routing, verdict = termination; diagnosis is a gap in their map; long skills can hurt (-2.9). |
| [tamo-2025](tamo-2025.md) | (Zhang et al., 2025) | LLM RCA | Trained models do the RCA (70-88% top-1); LLM only writes the report; threat "why LLM + blueprints": consider a classifier baseline. |
| [llmrca-2026](llmrca-2026.md) | (2026, TOSEM) | RCA | Host-level faults weakest (HR@1 51.52%); host = psutil every 10 s, no kernel tracing. |
| [tian-2026-gala](tian-2026-gala.md) | (Tian et al., 2026) | LLM RCA | Graph-augmented agents (GALA+); case counts inconsistent. |
| [krca-2026](krca-2026.md) | (2026, ASE) | LLM RCA | Agentic RCA at scale; tuned on test cases; cost only in seconds. |
| [coca-2025](coca-2025.md) | (Li et al., 2025) | LLM RCA | Code knowledge for RCA; needs error logs, Java only. |
| [tran-2026-cloudir-bench](tran-2026-cloudir-bench.md) | (Tran et al., 2026) | evaluation | Similarity scores about 80 but humans find 26% correct; public incidents risk contamination. |
| [zhao-2026-diagdbench](zhao-2026-diagdbench.md) | (Zhao et al., 2026) | evaluation | Hardest-case test set; unreadable injection scripts as leakage control; lock contention case close to db_table_lock. |
| [lin-2026-funpilot](lin-2026-funpilot.md) | (Lin et al., 2026) | LLM perf | Metrics only; \$0.008 per diagnosis; no RCA accuracy. |
