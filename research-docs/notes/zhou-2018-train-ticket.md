# Train Ticket: fault analysis and debugging of microservice systems (industrial survey, benchmark, empirical study)

## Citation

- **APA:** Zhou, X., Peng, X., Xie, T., Sun, J., Ji, C., Li, W., & Ding, D. (2021). Fault analysis and debugging of microservice systems: Industrial survey, benchmark system, and empirical study. *IEEE Transactions on Software Engineering*, 47(2), 243-260. https://doi.org/10.1109/TSE.2018.2887384
- **In-text:** (Zhou et al., 2021). Many papers cite it as (Zhou et al., 2018) because it was published online first (see Version).
- **PDF:** `research-docs/papers/claude-recommendations/Fault_Analysis_and_Debugging_of_Microservice_Systems_Industrial_Survey_Benchmark_System_and_Empirical_Study.pdf`
- **Version:** Published journal version (IEEE Xplore copy). Year question: "Date of publication 18 Dec. 2018; date of current version 11 Feb. 2021" and the page header says "VOL. 47, NO. 2, FEBRUARY 2021" (p. 1). So it was early access in 2018 and appeared in an issue in 2021. The file name `zhou-2018-...` matches the early-access year. For the bibliography, use year 2021 with the volume/issue, or 2018 if we cite early access. Pick one and keep it the same everywhere.
- **Cite key:** zhou2018trainticket

```bibtex
@article{zhou2018trainticket,
  author  = {Zhou, Xiang and Peng, Xin and Xie, Tao and Sun, Jun and Ji, Chao and Li, Wenhai and Ding, Dan},
  title   = {Fault Analysis and Debugging of Microservice Systems: Industrial Survey, Benchmark System, and Empirical Study},
  journal = {IEEE Transactions on Software Engineering},
  year    = {2021},
  volume  = {47},
  number  = {2},
  pages   = {243--260},
  doi     = {10.1109/TSE.2018.2887384}
}
```

## Why it matters for our paper (2-4 lines)

This is the source paper for Train Ticket, one of our two applications. Cite it in the method/setup section when we introduce Train Ticket, and in the intro/related work as evidence that real engineers spend days on microservice faults. It also gives a direct motivation for kernel traces: the two non-functional environment faults (F3 JVM vs Docker memory, F4 SSL slowdown) could not be located by any log or trace practice, even with the authors' improved tool (pp. 9, 15).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study + benchmark system (tool/dataset) + industrial interview survey |
| Data source | Face-to-face interviews with 16 engineers; debugging sessions by 6 graduate students on Train Ticket (pp. 3, 9) |
| Scope (country, system, domain) | 12 companies (most likely in China; the paper does not say the country, only "local technical community", p. 3), 13 industrial systems of 50 to 1000+ microservices; benchmark is a train-ticket booking system |
| Period | Not stated. Manuscript received Aug 2018 (p. 1) |
| Sample size (N, unit) | 16 participants, 13 systems, 22 fault cases; 6 student developers; 22 faults x 3 practices + 12 faults with the improved tool |
| Main method | Interviews -> fault taxonomy (Table 3) -> replicate 22 faults in Train Ticket -> timed debugging with basic logs / ELK / ELK+Zipkin -> extended ShiViz trace comparison |
| Evaluation (metric, baseline) | Hours per debugging step and overall; success/fail (2-hour cap per step); baseline is the three industrial maturity levels |
| Main finding (one line, with number) | On 9 interaction faults, the ShiViz trace-comparison method cut average debugging time from 3.23 h (Zipkin+ELK) to 2.14 h; environment faults F3 and F4 failed with every method (pp. 11, 15) |

## Section-by-section notes

### Abstract

Three parts: an industrial survey on microservice faults and debugging, a "medium-size" benchmark system (Train Ticket) with 22 replicated industrial faults, and an empirical study on tracing and visualization for debugging (p. 1). The conclusion is that tracing and visualization help, and that "more intelligent trace analysis" is needed, such as combining visualization with fault localization and "data-driven and learning-based recommendation" (p. 1).

### 1. Introduction

- Motivation: microservice systems are large (Netflix 500+ services, WeChat 3,000+ services on 20,000+ machines) and dynamic (instances created and destroyed at runtime) (p. 1).
- Claim: little SE research on microservice fault analysis, and existing research uses small systems ("5 microservices or fewer") (p. 2).
- Contributions: (1) the survey, (2) Train Ticket plus 22 replicated faults, released as open source, (3) evaluation of tracing/visualization and visualization strategies (p. 2).
- This journal paper extends their ICSE 2018 companion poster [26]: Train Ticket grows "from 24 to 41" microservices and adds more languages and interaction modes (p. 2).
- Repos: system at github.com/FudanSELab/train-ticket [25]; faults at github.com/FudanSELab/train-ticket-fault-replicate [27]; replication package at fudanselab.github.io/research/MSFaultEmpiricalStudy/ [28] (p. 17).

### 2. Background

- Explains synchronous vs asynchronous invocations (async REST or message queues), Spring Boot / Dubbo, Docker, and orchestrators (Kubernetes, Docker Swarm, Mesos, Spring Cloud) (pp. 2-3).
- Argues classic debugging (breakpoints, profiling) and fault localization (program slicing, spectrum-based) do not transfer well, because of concurrency and changing container instances (p. 3). No evidence is given for this; it is an argument.

### 3. Industrial Survey

**3.1 Participants and process (p. 3-4).** Snowball sampling from the local tech community. 46 engineers invited; 16 accepted (35% response). Criteria: more than 6 years of industry experience and more than 3 years of microservice experience (p. 3). 12 companies, 13 systems, sizes 50 to 1000+ services, most 100-200 (p. 3, Table 1). Interviews were face to face, with follow-up by email or phone (p. 4). Questions covered why microservices, design, tech stack, challenges, then per fault: symptom, reproduction, root cause, number of services, debugging process, time, and techniques (p. 4).

**3.2 General practice (p. 4).** 6 of 13 systems were migrated from monoliths, 7 were new. 10 of 13 use more than one language; A6 uses more than 5. 9 participants said runtime verification and debugging are the main challenges. Developers "often spend days or even weeks" on one fault (p. 4).

**3.3 Fault cases (p. 4-5).** 22 faults in Table 2, each with symptom, root cause, and days to locate it (0.5 to 10 days). Two-axis taxonomy (Table 3):
- Influence: functional (wrong result, error, no response) vs non-functional (performance, reliability).
- Root cause: internal (inside one service), interaction (between services), environment (configuration of the runtime infrastructure).
- 18 of 22 are functional; only 4 are non-functional (F3, F5 reliability; F4, F17 long response time) (p. 4).
- Interaction faults and cluster-level environment faults were judged "particular to microservice systems"; internal faults and service-level config faults also happen in monoliths (p. 4). This judgement came from discussion with each participant, not from a measured rule.

**3.4 Debugging practice (pp. 5-8).**
- All participants depend on log analysis (p. 5).
- 7-step process: Initial Understanding (IU), Environment Setup (ES), Failure Reproduction (FR), Failure Identification (FI), Fault Scoping (FS), Fault Localization (FL), Fault Fixing (FF) (pp. 5-6). Steps can repeat or be skipped.
- 3 maturity levels (Table 4, p. 6): basic log analysis (3 systems, 23%), visual log analysis with ELK (6 systems, 46%), visual trace analysis with Zipkin/Dynatrace or in-house tools (4 systems, 31%). "Most companies choose to implement their own tracing and visualization tools" (p. 6).
- Effectiveness (Table 5, p. 7): times are self-reported in hours, checked "with their colleagues" and against issue trackers (p. 7). Average fault involves 3.7 services and 28.5 hours overall. Time grows with the number of services: 9.5 h (1 service), 20 h (2), 40 h (3), 48 h (more than 3) (p. 7). For interaction faults: 20 h with visual trace, 35 h with visual log, 45 h with basic log (p. 7). Initial understanding: 3, 7, 21 h for the three levels (p. 7).
- Teams sometimes use a lower level than they have (e.g., F5 used basic logs though visual trace was available) (p. 7).
- 11 of 13 participants with visual analysis experience found it "very useful" (p. 8).

### 4. Benchmark System and Fault-Case Replication (pp. 8-9)

- Train Ticket: ticket enquiry, reservation, payment, change, user notification (p. 8).
- Interaction modes: synchronous calls, asynchronous calls, message queues (p. 8).
- 41 business-logic microservices, "without counting all database and infrastructure microservices" (p. 8). Languages: Java, Python, Node.js, Go (p. 8).
- **How faults were derived.** All 22 survey faults were replicated "by transferring the fault mechanisms from the original systems to the benchmark system" (p. 8). So the fault is not the original code; it is the same mechanism placed into a Train Ticket business process. Only some replications are described in the paper (F1, F3, F4, F5, F8, F10, F11, F12); the rest are in the replication package (p. 8). Each fault is a separate development branch in the fault repository so faults can be "mixed and matched" (p. 9).
- Replications described (pp. 8-9):
  - F1: order cancellation sends two async tasks with no ordering; if the first is late, the order ends in an abnormal state.
  - F3: in ticket search, some services are made "more resource consuming" and deployed where the JVM max memory conflicts with the Docker memory limit, so "Docker sometimes kills the JVM process".
  - F4: a faulty SSL configuration applied to every service, so responses are slow.
  - F5: one thread pool in the ticket reservation service serves both search and booking; high search load exhausts the pool and booking times out.
  - F8: in VIP order cancellation, the login token in Redis is not passed to some services, giving a lower refund rate.
  - F10: a special-station ordering API sometimes returns an output that is not handled, so booking fails.
  - F11: payment and cancel services set the same DB value asynchronously in the wrong order; a "strict order" mode fixes it later.
  - F12: the ticket reservation instance has an admin-examining-station state; a request that hits stateful and stateless instances is denied.

### 5. Empirical Study (pp. 9-16)

**Setup (p. 9).** 6 graduate students "familiar with TrainTicket" act as developers. For each fault and each practice, one developer is randomly chosen, and the same developer does not debug the same fault twice. They get a failure report and follow the 7 steps. A step that takes more than two hours can be abandoned, and then the whole process fails (p. 9).

**5.1 Industrial practices (pp. 9-11).** Tools: command-line tools (basic log), ELK (visual log), ELK + Zipkin (visual trace) (p. 9).
- Qualitative (F8, Fig. 1): basic logs show a food refund rate of 68%; ELK histograms point to VM3 with 65%; Zipkin shows the cancel flow also calls config and route services, and config-service logs show a general refund rate as low as 36%, which is the real fault location (p. 9). Only the trace view gives the call-chain context.
- Quantitative (Table 6): F3 and F4 failed at all three levels (p. 9). F9, F19, F21, F22 (internal) were solved with basic logs so higher levels were not run (p. 9). For the rest, time generally drops from basic log to visual log to visual trace, and interaction faults gain the most (p. 9).

**5.2 Improved trace visualization (pp. 10-15).**
- Tool: ShiViz, a time-space diagram tool for distributed systems that highlights differences between two traces (p. 10).
- Problem: containers come and go, so instances cannot be nodes. Two strategies: service-level (all instances of a service = one node) and state-level (instances of a service in the same state, given by a developer-chosen state variable or expression, = one node) (p. 12).
- Their own Java tracer injects request ID, invocation ID, service name, instance ID, IP, port, class and method into HTTP headers via servlet filter/interceptor, and uses a message channel interceptor for queues (p. 12).
- Method (Fig. 3, pp. 12-13): take one success trace and two failure traces from the same scenario with different parameters. Compare success vs failure 1 per user request to get diff ranges. Keep only the diff ranges that are shared by failure 1 and failure 2; those are "fault-revealing ranges". Assumption: fault-revealing parts differ from success and are shared across failures (p. 12).
- 12 faults selected: interaction or environment faults whose visual-trace time was more than 1 hour (F1, F2, F3, F4, F5, F7, F8, F10, F11, F12, F13, F16) (p. 13). Internal faults were excluded because they "can not benefit from trace analysis" (p. 13).
- Qualitative (pp. 13-14): F10 shows different API calls in the same service (Fig. 4). F1 shows two ranges in a different order (Fig. 5). F12 shows no difference at service level; the developer adds two state variables (admin examining station, mapped to a region with GetRegion, and thread pool state 0/1/2), and then the difference appears (Fig. 6).
- Four tactics found in successful analyses (p. 14): T1 single-event difference, T2 single-range difference, T3 multiple-range order difference, T4 multiple-request order difference. Difficulty rises from T1 to T4. F2 needs T4 and was hard because events of many requests interleave (p. 14).
- Quantitative (Table 7, p. 15): F3 and F4 failed again. F16 succeeded but was slower than plain visual trace analysis. On the 9 interaction faults, average time fell from 3.23 h to 2.14 h. Fault localization, initial understanding, and failure reproduction fell by 49%, 28%, and 24% (p. 15). Each comparison had 7-22 nodes, hundreds to thousands of events, 2-7 user requests (p. 15).

**5.3 Findings (pp. 15-16).** Trace visualization helps most faults except environment ones. Choosing state variables depends on developer experience. Scale is a problem: industrial traces have "tens of thousands to millions of events" (p. 15). Suggestions: zoom and clustering, combine with spectrum-based fault localization and delta debugging, and data-driven guidance, e.g., suggest suspicious scopes and state variables, or "recommend historical fault cases that share similar patterns of traces" (p. 16).

### 6. Threats to Validity (p. 16)

- External: few participants and faults; Train Ticket is "smaller and less complex (e.g., less heterogeneous) than most of the surveyed industrial systems" (p. 16).
- Internal (survey): times are from memory, "not completely based on precise historical records" (p. 16).
- Internal (study): replication may not keep the essential traits of each fault; load and network traffic can change behavior; developer skill differences (p. 16).

### 7. Related Work (p. 16)

Mapping studies on microservices; Aderaldo et al. found none of five open-source microservice systems mature enough as a benchmark (p. 16). Debugging of concurrent and distributed systems, including Giraldeau and Dagenais's wait analysis of distributed systems "using kernel tracing" [62] (p. 16). They claim to be "the first to focus on debugging support for microservice systems" (p. 16).

### 8. Conclusion and future work (pp. 16-17)

Restates the findings. Future work: make the benchmark closer to industry (RPC, sockets, auto-scaling, service mesh), better trace visualization, combine with fault localization, and inject tracing via service mesh (Linkerd, Istio) (p. 17).

### Acknowledgments, references, bios (pp. 17-18)

Funded by China's National Key R&D Program and US NSF (p. 17). 67 references. Nothing further of substance.

## Tables and figures explained

- **Table 1 (p. 3):** 16 participants, 13 systems. Positions are mostly senior engineers and architects. System sizes are rough ("50+", "1000+"), so the "50 to 1000+" range is approximate.
- **Table 2 (p. 5, viewed as image):** the 22 faults. Time to locate the root cause: 0.5 to 10 days. The longest is F3 (10 days, JVM vs Docker memory). Most faults are business-logic or UI errors (F9 CSS, F19 French price format, F21 screen reader). Only a few are performance faults.
- **Table 3 (p. 5, image):** fault grid. Interaction-functional is the largest cell (9 faults). Non-functional faults: 4 of 22. Environment faults: 5 of 22 (F3, F4, F15, F16, F20). For a performance-RCA paper, this means the Train Ticket fault set is mostly about functional logic bugs, not resource problems.
- **Table 4 (p. 6):** maturity split 23% / 46% / 31% over 13 systems. With n = 13, each system is about 8 percentage points.
- **Table 5 (p. 7, image):** self-reported industrial times. Average 28.5 hours per fault; IU 7 h is the largest single step on average, FL 6.3 h next. The 9.5 h vs 48 h trend by number of services is from about 22 points, uneven groups, and is confounded with fault type and maturity level. Read it as a tendency, not a measured effect.
- **Table 6 (pp. 11-12, page 12 viewed as image; page 11 read as text):** student debugging times, in hours. Example F12: 10 h (basic log), 6 h (visual log), 3.3 h (visual trace). That is about 3x faster with traces. For internal faults (F14, F16, F17) the three levels are about the same (around 1-2 h). Each cell is one developer, one run. The lab times (hours) are about 10x smaller than the industrial times (days), which shows the lab task is much easier than the real one (students know the system, small deployment).
- **Table 7 (p. 15, image):** improved ShiViz method. 3.23 h -> 2.14 h on 9 interaction faults is a 34% cut (my calculation from the two averages; I checked both averages against Tables 6 and 7 and they match). F3 and F4 failed again. **Inconsistency:** F5 has Hit = "N" in the table, but the text says F5 is one of the cases where state-level analysis identifies the fault-revealing ranges, and F5 is counted among the 9 successes with 2.2 h (p. 15). F16 also has Hit = "N" while the text says it succeeded. F3 shows #FR = 2 and #FE = 39 though "-" is the mark for failing to identify ranges (p. 15). The table and text do not fully agree.
- **Fig. 1 (p. 10, image):** three screenshots for F8: a terminal log line with "refund rate :0.68"; a Kibana bar chart of average refund rate per service and VM with a log list (0.68, 0.65 for ts-food-service); a Zipkin-style span tree of /cancelorder (139.566 ms, 9 services, depth 3, 12 spans). It shows how each level adds context, from one log line to the call tree.
- **Fig. 2 (p. 12, image):** ShiViz time-space diagram for two traces with services ts-cancel-service, ts-order-other-service, ts-sso-service, ts-inside-payment-service. A highlighted diamond event shows its fields (traceId, spanId, hostName, srcName, timestamp).
- **Fig. 3 (p. 13, image):** diagram of the method: TraceS vs TraceF1 per request -> diff ranges; TraceF1 vs TraceF2 -> common ranges; their overlap = fault-revealing ranges.
- **Fig. 4 (p. 13, image):** F10 success vs failure trace across about 20 services. The red box marks ts-contacts-service calling createContactsWithCheck in success vs createContactsWithoutCheck in failure. A single-event difference (T1).
- **Fig. 5 (p. 14, image):** F1. Two blocks (red and green) appear in swapped order in success vs failure traces. Order difference (T3).
- **Fig. 6 (p. 14, image):** F12. (a) service level shows no visible difference; (b) state level labels ts-order-other-service nodes with "region5/0" vs "region3/1" and highlights differing events; (c) failure vs failure with the same region3 state but different pool state shows the shared range.

## Key findings to cite (with page numbers)

- 16 engineers from 12 companies, 13 systems of 50 to 1000+ microservices (p. 3).
- 22 industrial fault cases; developers took 0.5 to 10 days to locate root causes (p. 5, Table 2).
- Only 4 of 22 faults are non-functional (F3, F4, F5, F17) (p. 4).
- Industrial average: 28.5 hours per fault, 3.7 services involved (p. 7, Table 5).
- Time grows with services involved: 9.5 h, 20 h, 40 h, 48 h for 1, 2, 3, more than 3 services (p. 7).
- Maturity: 23% basic log, 46% visual log, 31% visual trace (p. 6, Table 4).
- Train Ticket: 41 business microservices, Java/Python/Node.js/Go, sync, async, and message-queue calls (p. 8).
- Faults replicated "by transferring the fault mechanisms from the original systems to the benchmark system" (p. 8).
- F3 and F4 (environment, non-functional) failed with basic log, ELK, ELK+Zipkin, and the improved ShiViz method (pp. 9, 15).
- 9 interaction faults: 3.23 h -> 2.14 h; FL -49%, IU -28%, FR -24% (p. 15).

## Quotable sentences

> "we replicate the 22 representative fault cases collected in the industrial survey" (p. 2)

> "these fault cases are replicated by transferring the fault mechanisms from the original systems to the benchmark system" (p. 8)

> "JVM's max memory configuration conflicts with Docker cluster's memory limitation configuration. As a result, Docker sometimes kills the JVM process." (p. 8)

> "such result suggests that debugging such faults cannot benefit from trace analysis." (p. 15, about environment faults F3, F4, F16)

> "Our survey shows that most companies choose to implement their own tracing and visualization tools" (p. 6)

> "The system currently is smaller and less complex (e.g., less heterogeneous) than most of the surveyed industrial systems" (p. 16)

> "we believe that debugging of microservices needs to be supported in a data-driven way." (p. 15)

## Methodology weaknesses and things glossed over

- **n = 1 per cell.** Each fault x practice is one developer, one run (p. 9). No repeats, no variance, no statistical test. A 3.23 h vs 2.14 h difference over 9 faults could be partly developer skill, which the authors admit (p. 16).
- **Developers are students who know the system** (p. 9). Not the population of the survey. The 2-hour step cap also makes the task very different from days-long real debugging.
- **Order and learning effects.** The paper randomizes which developer does which fault, but with 6 developers and 22 faults each developer sees many related faults. Knowledge of the fault set could leak between practices. Not discussed.
- **Self-reported industrial times** (p. 7, p. 16). Recall bias. The "9.5 h to 48 h" trend mixes fault type, maturity level, and service count.
- **Fault replication is a re-implementation by the authors.** "Transferring the fault mechanisms" means the authors wrote new buggy code in Train Ticket. Fidelity was not validated with the original reporters (they say the understanding "may be inaccurate", p. 16). Several faults are UI/CSS issues (F9, F21) that have little to do with microservices.
- **Selection for the ShiViz study favours the method.** Internal faults were dropped because they "can not benefit from trace analysis" (p. 13), and only faults with more than 1 hour were kept. Then the headline 34% gain is computed only on the 9 interaction faults, after removing the 3 environment faults where it did not help (p. 15).
- **Success criterion is soft.** "Hit" means at least one true fault-revealing range; how ground truth ranges were defined is not explained. Table 7 Hit values conflict with the text for F5 and F16 (p. 15).
- **Performance and resource faults are under-represented** (4 of 22 non-functional). And the ones present are exactly the ones nobody could debug. The paper does not ask what data would have solved F3/F4 (e.g., OS-level metrics, OOM events, CPU profiles). It only says they are "not sufficiently supported by our debugging methodology" (p. 15).
- **No workload or environment detail.** Load generation, number of instances, machines, and how failure traces were triggered are not given in the paper (maybe in the replication package). They admit load affects behavior (p. 16).
- **Old stack.** Spring-era Java, Zipkin, ELK, ShiViz. No OpenTelemetry; Jaeger/OTel are not discussed.

## Open questions the paper leaves

- What would have localized F3 (container OOM kill) and F4 (SSL overhead)? Our kernel traces can see OOM-kill, cgroup memory pressure, and CPU time per thread. **Yes, our work can answer this** for the resource-type faults we inject.
- Does the 34% time saving hold with more developers and repeats? Not answered by us (we do not run human studies).
- Can the "data-driven recommendation" they ask for (suggest suspicious scopes, recall similar historical fault cases) be built? Our blueprints + selector are one concrete answer: a stored procedure per problem type, picked automatically. Partly answered.
- Do replicated faults behave like the originals? Open. Our injected faults have the same problem (see threats below).
- How do the debugging tactics T1-T4 scale to millions of events? Our tools summarize kernel events per run, so we face the same scale issue at a lower layer.

## How we can use it

- **Related-work sentence (draft):** "Train Ticket was built by Zhou et al. (2021) as a benchmark of 41 business microservices, with 22 fault cases taken from interviews with 16 industrial engineers and re-implemented in the system. In their study, environment faults such as a JVM heap larger than the container memory limit could not be located with logs, Zipkin traces, or trace comparison. Our kernel-trace blueprints target this kind of resource and configuration fault."
- **Method to borrow:**
  - Their two-axis fault taxonomy (functional vs non-functional; internal / interaction / environment) to place our 79 problems. Most of ours are non-functional environment faults, which is the cell their study found hardest.
  - The 7-step debugging process (IU, ES, FR, FI, FS, FL, FF) as a frame to say which steps our agent automates (FI, FS, FL) and which it does not (ES, FR, FF).
  - The success-vs-failure-vs-failure comparison idea (keep differences shared by two failure runs) is close to our baseline-vs-fault run comparison. Worth citing if our tools compare a run against a normal run.
  - The "maturity level" framing: basic logs, visual logs, visual traces. Kernel traces could be put as a further level.
- **Compare with our results:** Their F3 (JVM vs Docker memory kill) and F5 (thread-pool exhaustion) look like our memory-cap and thread-pool / lock problem families. If our blueprints locate memory-limit or CPU problems on Train Ticket, we can say this is the class that log/trace debugging failed on in their study (pp. 9, 15). Be careful: their failure was with students under a 2-hour cap and their tools, not proof that app traces cannot work.
- **Weakness or reviewer comment of ours it helps fix:**
  - A reviewer may ask why we use Train Ticket but not its 22 published faults. Answer: those faults are mostly functional business-logic bugs (18 of 22), which kernel traces are not suited for; our problems are performance/resource faults. We should say this clearly.
  - A reviewer may raise fault fidelity: like their faults, our faults are injected, not real incidents. Their own threats section admits this (p. 16). We can point to our anonymised industry case as the real-incident check.
  - Scale threat: they admit Train Ticket is smaller than industry systems (p. 16). The same applies to us; cite it as a known limit of this benchmark.
  - Version note: our Train Ticket fork runs 67 containers (including databases and infrastructure), while the paper counts 41 business services (p. 8). Say which count we use so numbers do not look inconsistent.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Kernel tracing:** Direct, but as a gap. The paper uses only logs and app-level request traces. The faults it cannot solve (F3 container memory kill, F4 SSL overhead) are OS/resource-level. Kernel traces (OOM-kill, cgroup memory events, scheduling, syscalls) are the missing data. They cite Giraldeau and Dagenais's kernel-tracing wait analysis [62] in related work but do not use it (p. 16). We have notes on that paper (`giraldeau-2016.md`).
- **Observability data:** It documents the industrial log -> ELK -> Zipkin progression and that companies build their own tracing tools (p. 6).
- **Agentic RCA / expert knowledge:** No LLMs or agents (2018). But the expert knowledge is encoded in two places worth comparing: (1) the 7-step human debugging process, and (2) the four comparison tactics T1-T4 plus the advice to pick state variables from static, singleton, or Redis key values (p. 14). These are informal procedures, close in spirit to a runbook. Our blueprints write such procedures down per problem type with tools and decision rules, and run them with an agent. Their call for "recommend historical fault cases that share similar patterns of traces" (p. 16) is close to our selector.

## To verify

- Year to use in the bibliography: early access 18 Dec 2018 vs issue Feb 2021 (p. 1). The project file name uses 2018. Decide one.
- Country of the 12 companies is not stated in the paper (likely China from author affiliations; do not state as fact).
- Details of the other 14 fault replications and the workload/deployment setup are only in the replication package [28]; not checked.
- Whether our Train Ticket fork (`dataset/preparation/train-ticket/`) still contains any of the 22 fault branches: not checked.
- Table 7 Hit values for F5 and F16 conflict with the text (p. 15); cannot resolve from the paper.

## Terms

- Microservice architecture: building one application as many small services that each run in their own process and talk over the network.
- Train Ticket: an open-source train-booking benchmark from Fudan University with 41 business microservices, used to study faults.
- Fault replication: re-creating a fault seen in a real system by writing the same mechanism into a different (benchmark) system.
- Functional fault: a fault that gives a wrong result, an error, or no response.
- Non-functional fault: a fault that hurts quality such as speed or reliability, without a wrong answer.
- Interaction fault: a fault whose cause is in how several services work together, such as message order.
- Environment fault: a fault caused by the runtime setup, such as Docker, JVM, or server configuration.
- ELK stack: Logstash, Elasticsearch, and Kibana, a common toolset to collect, search, and chart logs.
- Zipkin: an open-source distributed tracing tool that shows each request as a tree of timed service calls.
- ShiViz: a tool that draws distributed system runs as time-space diagrams and highlights differences between two runs.
- Time-space diagram: a picture with one vertical line per process and arrows for messages, showing event order.
- User request ID: an ID created when a request enters the system and passed to every service it calls, so logs can be joined.
- Fault-revealing range: a set of consecutive trace events that differ from a success run and are shared by failure runs.
- State-level analysis: grouping service instances by a chosen internal state value so differences linked to that state show up.
- Spectrum-based fault localization: ranking code parts by how often they run in failing versus passing tests.
- Delta debugging: an automatic method that narrows down which part of an input or change causes a failure.
- Snowball sampling: finding study participants by asking existing participants to recommend others.
- SSL offloading: moving the work of encrypting and decrypting network traffic to a separate component.
- Thread pool exhaustion: all worker threads in a pool are busy, so new requests wait or time out.
