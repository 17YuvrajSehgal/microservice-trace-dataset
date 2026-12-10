# Connection pool anomaly detection mechanism (US Patent 11,750,692 B2)

Paper id: P-019. This is a US patent, not a research paper. The template is used anyway.
Use: mechanism reference for blueprint "connection-pool-exhaustion" (conn_pool_exhaustion).

Page numbers: "p. N" = page N of the 21-page PDF. Patent text also has its own column and line
numbers, given as "col. C, l. L". PDF pages 12-20 hold columns 1-18 (two columns per page).

## Citation

- **APA:** Obembe, O., Zhao, D., Fernandez Valbuena, F. M., Hsieh, P.-H., Wang, X., Devadhar, V., Woods, J., Bijwe, A., Cai, Y., Jatkowski, P. E., Wong, K. L., Conjeevaram, S., Zheng, Z., & Park, J. Y. (2023). *Connection pool anomaly detection mechanism* (U.S. Patent No. 11,750,692 B2). U.S. Patent and Trademark Office. Assignee: Salesforce, Inc.
- **In-text:** (Obembe et al., 2023)
- **PDF:** `research-docs/papers/blueprint-references/3 connection-pool-exhaustion (conn_pool_exhaustion)/US Patent 11,750,692 Connection pool anomaly detection mechanism (Salesforce).pdf`
- **Version:** Granted patent (B2), date of patent Sep. 5, 2023 (p. 1). Appl. No. 17/475,825, filed Sep. 15, 2021 (p. 1). Prior publication US 2022/0006858 A1, Jan. 6, 2022 (p. 1). Continuation of Appl. No. 16/660,904 (filed Oct. 23, 2019), now Pat. No. 11,165,857 (p. 1). Subject to a terminal disclaimer (p. 1). A Certificate of Correction (signed Jul. 30, 2024) deletes words in claims 1 and 7 (p. 21). 16 claims, 7 drawing sheets (p. 2).
- **Cite key:** obembe2023connpool

```bibtex
@misc{obembe2023connpool,
  author       = {Obembe, Olumayokun and Zhao, Da and Fernandez Valbuena, Fabio Meireles and Hsieh, Ping-Hsiu and Wang, Xiaodan and Devadhar, Vijayanth and Woods, Jason and Bijwe, Ashwini and Cai, Yichuan and Jatkowski, Paul E. and Wong, Kin Lun and Conjeevaram, Sidarth and Zheng, Zeyu and Park, Jae Young},
  title        = {Connection Pool Anomaly Detection Mechanism},
  howpublished = {U.S. Patent 11,750,692 B2},
  note         = {Assignee: Salesforce, Inc. Appl. No. 17/475,825, filed Sep. 15, 2021},
  year         = {2023},
  month        = sep
}
```

## Why it matters for our paper (2-4 lines)

It is an industry source that says pool exhaustion is a real, frequent incident class in a large
multi-tenant SaaS system and that, at filing time, there was "no automatic process" to find which
clients cause it (p. 14, col. 5, l. 22-30). It gives the textbook detection rule (pool utilization
high AND clients waiting for a connection) plus a sustained vs intermittent split. We use it in the
blueprint "Mechanism" and "Signal" sections and in related work, as the app-level metric view that
our kernel-trace blueprint replaces.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Patent (method + system + medium claims). No experiments. |
| Data source | Connection pool "source data" from application servers: current and historical pool conditions, plus per-client access data (org, URI, timestamp, app server) (p. 14, col. 5, l. 45-58; col. 6, l. 26-33) |
| Scope (country, system, domain) | Multi-tenant CRM database system; says it also applies to client-server, web services, PCs, mobile (p. 12, col. 1, l. 61 to col. 2, l. 5) |
| Period | Not given |
| Sample size (N, unit) | None. No data reported. |
| Main method | Threshold rules over intervals: pool "in trouble" if utilization > X and waiters > Y; sustained/intermittent by count of trouble intervals; per-client offender detection; rate-limit throttling of offenders with expiry (p. 14, col. 5, l. 59 to col. 6, l. 67) |
| Evaluation (metric, baseline) | None. No metric, no baseline, no case study. |
| Main finding (one line, with number) | No measured finding. The patent only claims the mechanism; no numbers or threshold values are given anywhere (p. 1-21). |

## Section-by-section notes

### Front page and abstract (p. 1-2)
- Title, inventors, assignee, dates as in the Citation section (p. 1).
- Abstract: prevent exhaustion of a database connection pool by (1) retrieving data from the pool, (2) monitoring it to decide if the pool is "at risk of an exhaustion condition", (3) analyzing it to find "offender" clients, (4) throttling those clients (p. 1-2).
- Classification includes H04L 67/101 (server selection for load balancing) and G06F 11/3006 (monitoring of computing systems) (p. 1).

### References cited (p. 1-4)
- Long list of older US patents and applications, many from the same assignee, plus office actions for related applications 16/570,729, 16/593,142, 16/660,904 and 17/475,758 (p. 3-4). No academic papers. Nothing here is useful for our related work.

### Drawings (p. 5-11)
- Seven sheets. Fig. 1-2 and Fig. 3-4 are the useful ones; Fig. 5-7 are generic computer and multi-tenant boilerplate. See "Tables and figures explained".

### Cross-reference, technical field, background (p. 12, col. 1)
- Continuation of 16/660,904 (p. 12, col. 1, l. 1-5).
- Field: "monitoring customer relationship management (CRM) systems" (p. 12, col. 1).
- Background: high request volume means CRM systems must be monitored "to modify and balance database connections" (p. 12, col. 1). Very thin.

### Detailed description: system context (p. 12-13, col. 1-4)
- Generic multi-tenant setup: host organization, tenants, client devices, database system, web server request interface (p. 12-13). Boilerplate with no detection content.
- Says embodiments also work on other databases, e.g. ORACLE, DB2 (p. 12, col. 2, l. 20-25).

### Database system and connection pool (Fig. 2) (p. 13, col. 4, l. 45 to p. 14, col. 5, l. 30)
- Pool 210 "provides a cache of database connections that are maintained to be reused" (p. 13, col. 4, l. 50-53). A new connection may be added "if all current connections are being used" (p. 13, col. 4, l. 56-58).
- The pool contains application servers 212, each managing connections 214; "connections operate as traffic lanes" to the database (p. 13, col. 4, l. 59-64). Servers can form a cluster (a "POD") that pools connections together (p. 13-14, col. 4, l. 65 to col. 5, l. 6).
- Key point: client traffic is dynamic but database resources are "relatively static", so the maximum number of connections is fixed and limits traffic (p. 14, col. 5, l. 7-12). The pool manager 250 auto-adjusts connections to match traffic (p. 14, col. 5, l. 12-18).
- Problem statement: exhaustion "may occur when there are no available connections in pool"; incidents "may occur frequently"; there are "currently no mechanisms to prevent such incidents"; and no automatic way to know which clients use the pool or how much (p. 14, col. 5, l. 19-30).

### Anomaly detection mechanism (Fig. 3) (p. 14, col. 5, l. 31 to col. 6, l. 67)
Four parts: data acquisition 310, monitor 320, analysis engine 330, throttle engine 340 (p. 14, col. 5, l. 42-45).

- **Data acquisition 310.** Reads pool source data from the app servers: current conditions, historical conditions, and per-client access data. Client data can show "excessive use by one or more clients" (p. 14, col. 5, l. 45-58).
- **Monitor 320 (pool-level detection).** Pool is "in trouble" when "pool utilization is greater than a configured threshold utilization value (e.g., pool utilization>X) and a number of clients waiting to obtain a connection is greater than a configured threshold of clients (e.g., clients waiting>Y)" (p. 14, col. 5, l. 59-67). Both conditions together.
- **Sustained vs intermittent trouble.** Sustained: pool in trouble > A times in past M intervals. Intermittent: in trouble > B times in past N intervals, with B < A and N > M (p. 14, col. 6, l. 1-13). So intermittent = fewer hits over a longer window. Monitor can raise a GUI alert (p. 14, col. 6, l. 13-16).
- **Analysis engine 330 (client attribution).** Only runs after the pool is in trouble. It examines historical data to find clients whose usage "has led to, or may lead to" exhaustion (p. 14, col. 6, l. 17-23). It evaluates all incoming request source data; each request carries client org, URI, timestamp and the app server it hit. From these it computes "total utilization by each client" (p. 14, col. 6, l. 23-34).
- **Sustained vs intermittent offenders.** Sustained offender: "client usage>P % in the last M intervals". Intermittent offender: "client weight>Q", where weight "is based on the timestamp, utilization, and properties from the candidate" (p. 14, col. 6, l. 35-44). The weight formula is never given.
- **Thresholds.** X, Y, A, B, M, N, P, Q "are configured based on an examination of the historical data"; the engine "learns from previous exhaustion incidents and dynamically configures" the mechanism (p. 14, col. 6, l. 45-50). Offenders can move between sustained and intermittent (p. 14, col. 6, l. 50-52).
- **Throttle engine 340.** Throttle rules give a rate limit (e.g. requests per second) per offender and an expiration date; rules can expire, be extended, adjusted, or fully restored as source data updates; applied per cluster or per server; exceptions possible for some offenders (p. 14, col. 6, l. 53-67; p. 15, col. 7, l. 1-2). Earlier text also says throttling works "by withholding a portion of available connections" (p. 14, col. 5, l. 37-41).

### Method 400 (Fig. 4) (p. 15, col. 7, l. 3-40)
- 410 retrieve and store source data; 420 monitor; 430 in trouble? (no: keep monitoring); 440 determine offenders; 450 throttle offenders by sustained/intermittent class; 460 still in trouble? (yes: keep throttling, rate adjusted in real time); 470 remove throttle (p. 15, col. 7, l. 17-40).
- Claimed benefits: pool details to "track, investigate and perform diagnosis"; identifies "connection holders commonly from a uniform resource indicator (URI) associated with and endpoint (or tenant)"; auto-throttles; gives data for pool health visualization; fewer manual interventions (p. 15, col. 7, l. 41-54).

### Computer system and on-demand environment (Fig. 5-7) (p. 15, col. 7, l. 55 to p. 19, col. 16, l. 39)
- Generic hardware, network, multi-tenant storage, application server and load balancer text. Mentions a "least connections" load-balancing algorithm between users and app servers (p. 18, col. 14, l. 50-55). Nothing specific to pool exhaustion. Fig. 5 lists "emitted execution data" and "trace preferences" in memory (p. 15, col. 8, l. 30-35) but they are not used by the mechanism.

### Claims (p. 19-20, col. 16-18)
- 16 claims. Independent: claim 1 (method), claim 7 (computing device), claim 12 (computer-readable medium) (p. 19-20).
- Claim 1: retrieve pool data; pool "at risk" when utilization "has been at risk in a number of intervals"; throttle when at risk; sustained risk = at risk for more than a first threshold percentage of intervals; intermittent risk = more than a second, lower percentage; sustained offender = client utilization above a third threshold percentage of intervals (p. 19, col. 16, l. 41 to p. 20, col. 17, l. 2).
- Dependent claims: intermittent offender by client weight > threshold (claims 2, 8, 16); throttle rules with rate limit (3, 9, 13); expiry date (4); remove throttle when no longer at risk (5, 10, 14); two risk categories (6, 11, 15) (p. 20).
- Note: the "clients waiting > Y" condition from the description is NOT in the claims. The claims only use utilization over intervals.

### Certificate of correction (p. 21)
- Jul. 30, 2024: delete "in the multiple intervals" in claim 1 (col. 16, l. 49-50) and "utilization of" in claim 7 (col. 17, l. 32) (p. 21). Small wording fixes; the method does not change.

## Tables and figures explained

No tables. No result plots. All 7 figures viewed as images.

- **Fig. 1 (p. 5):** host organization with computing device, OS, multi-tenant database system, linked over a cloud network to tenant client devices. Context only.
- **Fig. 2 (p. 6; also on p. 1):** database system 150 holds database 205, connection pool 210 (app servers 212(A..N), each with connections 214), and the connection pool manager 250 with anomaly detection 255. Clients 220 talk to the pool. Meaning for us: the "pool" here is a per-app-server-cluster resource between many clients and one database. This matches our setup, where a service holds a fixed pool to its DB.
- **Fig. 3 (p. 7):** the four boxes: data acquisition, monitor, analysis, throttle. This is the whole design.
- **Fig. 4 (p. 8):** the control loop 410-470 described above. Two loops: monitor until trouble, throttle until no trouble.
- **Fig. 5-7 (p. 9-11):** generic computer, on-demand service environment, multi-tenant internals. No detection content.

## Key findings to cite (with page numbers)

There are no measured findings. What can be cited are statements and the rule design:
- Exhaustion is defined as "no available connections" in the pool (p. 14, col. 5, l. 21-23).
- Incidents "may occur frequently" and at filing there were "currently no mechanisms to prevent such incidents" (p. 14, col. 5, l. 23-25). This is the assignee's own claim, not evidence.
- Detection signal: pool utilization > X AND clients waiting for a connection > Y (p. 14, col. 5, l. 61-67).
- Two time profiles: sustained (> A of past M intervals) vs intermittent (> B of past N, B < A, N > M) (p. 14, col. 6, l. 1-13).
- Attribution: per-client total utilization from org, URI, timestamp, app server of each request (p. 14, col. 6, l. 26-34).
- Thresholds are set from historical incidents, not fixed (p. 14, col. 6, l. 45-50).

## Quotable sentences

> "a condition referred to as connection pool exhaustion may occur when there are no available connections in pool 210." (p. 14, col. 5, l. 20-23)

> "Although connection pool exhaustion incidents may occur frequently, there are currently no mechanisms to prevent such incidents." (p. 14, col. 5, l. 23-25)

> "there is no automatic process to determine which clients are actually using the connection pool, or track how much each client is utilizing the connection pool" (p. 14, col. 5, l. 25-28)

> "monitor 320 may indicate that a connection pool 210 is in trouble upon a determination that pool utilization is greater than a configured threshold utilization value (e.g., pool utilization>X) and a number of clients waiting to obtain a connection is greater than a configured threshold of clients (e.g., clients waiting>Y)." (p. 14, col. 5, l. 61-67)

> "Thus, connections operate as traffic lanes to database 205." (p. 13, col. 4, l. 63-64)

## Methodology weaknesses and things glossed over

- **No evaluation at all.** No incidents counted, no detection rate, no false alarms, no time-to-detect, no effect of throttling. We cannot cite it for any performance number.
- **No threshold values.** X, Y, A, B, M, N, P, Q are never given, not even as examples. Interval length is not given either. "Learns from previous exhaustion incidents" (p. 14, col. 6, l. 47-48) has no algorithm.
- **"Client weight" is undefined.** Only "based on the timestamp, utilization, and properties" (p. 14, col. 6, l. 42-44). Intermittent-offender detection cannot be reproduced.
- **Where the metrics come from is not said.** It assumes the pool library exposes utilization and waiter counts. It does not say how they are sampled or how per-client "utilization" (hold time? count of checkouts?) is measured.
- **Detection is symptom-level, not cause-level.** "Offender" = heavy user. It does not separate a client that holds connections long because the DB is slow (lock waits, slow query) from a client that simply sends more requests, or from a leak (connections never returned). All three exhaust the pool but need different fixes. Throttling a victim of a slow DB is the wrong action.
- **Claims differ from description.** The "clients waiting > Y" condition is not in the claims; claims rely on utilization over intervals only. The claim text also defines "at risk" partly in terms of itself (p. 19, col. 16, l. 45-51).
- **Multi-tenant fairness framing.** The goal is protecting a shared pool from noisy tenants. It is less about diagnosing why one service's pool ran dry.
- **Boilerplate.** About half of the text (Fig. 5-7, col. 7-16) is generic and adds nothing.

## Open questions the paper leaves

- What utilization and waiter thresholds actually work, and how long must the window be? Our pool-exhaustion runs could give a measured answer for the kernel-trace view (how many blocked threads, for how long) but not for their app metrics.
- How to tell a leak, a slow DB, and a load surge apart when all show "pool full + waiters"? Our blueprint can try to answer this with kernel evidence (see Connection section).
- Does throttling offenders actually shorten incidents? Not our scope.
- How is per-client utilization measured? Not answerable from our work.

## How we can use it

- **Related-work sentence (draft):** Industry systems detect connection pool exhaustion from pool-level metrics: a pool is flagged when its utilization and the number of clients waiting for a connection both pass configured thresholds, and heavy clients are then rate-limited (Obembe et al., 2023). Such rules need the pool library to export these counters and do not say why connections are held; our blueprint infers the same condition from kernel traces alone and separates it from a slow database.
- **Expert knowledge encoding vs ours:** the patent encodes expertise as a fixed threshold rule plus a control loop (detect, attribute, throttle, release). No written procedure, no evidence list, no limits. Our blueprint is a written diagnosis procedure with a tool verdict line, evidence and limits, used by an LLM agent. The patent's rule is close to our "decision rule" field, so it is a fair comparison point for that field only.
- **Data/modality:** app-level metrics (pool utilization, waiters) and request metadata (org, URI, timestamp, server). No logs, no app traces, no kernel traces.
- **Method to borrow:**
  - The two-condition signal "pool full AND waiters > Y" as the mechanism statement in the blueprint.
  - The sustained vs intermittent split (count of bad intervals in a short vs long window) as a way to describe the time shape of the problem in our verdict line.
  - Per-caller attribution: their per-client utilization maps to our per-thread or per-service time spent waiting for a connection.
- **Compare with our results:** nothing to compare numerically. We can only say our tool works without pool-library counters.
- **Threats a reviewer could raise against us based on it:**
  - "Pool metrics already detect this cheaply; why use kernel traces?" We need to show what kernel traces add: cause separation (leak vs slow DB vs surge) and no need for pool instrumentation.
  - "Industry pools are multi-tenant and noisy; your single-app injection is clean." Our Sock Shop / Train Ticket runs have one or few callers, so attribution is easy. Say this in limits.
- **Weakness or reviewer comment of ours it helps fix:** to verify against PLAN.md ids (not checked in this reading).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Real link, but only at the mechanism level. The patent uses app metrics, not kernel data.
- The patent's two signals have kernel-trace counterparts. These are our hypotheses, not claims of the patent, and must be proved on our runs (evidence-first rule):
  - "clients waiting to obtain a connection > Y": many request threads blocked (futex wait or similar sleep inside the pool library), with no network activity to the DB during that wait.
  - "pool utilization > X": the number of open DB sockets stays flat at the pool maximum (no new `connect()` to the DB port) while waits grow.
  - Leak vs slow DB: in a leak, the held connections are idle (no send/recv on those sockets); with a slow DB, they are busy waiting on DB replies (recv blocks long).
- Their "offender attribution" maps to per-thread or per-service blame in the kernel trace (which tid holds which socket fd, and for how long).
- Their control loop (detect, attribute, act, re-check) is close to an agentic RCA loop, but with no reasoning step.

## To verify

- Middle names and full name order of inventors as printed (p. 1) were copied as seen; "Fabio Meireles Fernandez Valbuena" surname split is unclear. To verify for the reference list.
- Whether the parent patent 11,165,857 has different claims (e.g. includes the waiters condition). Not read.
- Correct BibTeX entry type for patents in our style (`@misc` used here; `@patent` needs biblatex).
- PLAN.md weakness ids this note helps with: not checked.

## Terms

- Connection pool: a set of already-open database connections that an application reuses instead of opening a new one per request.
- Connection pool exhaustion: the state where every connection in the pool is in use, so new requests must wait or fail.
- Pool utilization: the share of the pool's connections that are currently checked out.
- Clients waiting (waiters): requests that are blocked because no free connection is available.
- Offender (in this patent): a client whose connection use is judged to push the pool toward exhaustion.
- Sustained vs intermittent: problem present in many of the recent intervals vs present in fewer intervals spread over a longer window.
- Throttling: limiting how many requests per second a client may send.
- Multi-tenant system: one shared software and database installation that serves many separate customer organizations.
- POD: in this patent, a cluster of servers that work together and share pooled connections.
- Continuation (patent): a new patent application that reuses the description of an earlier one with different claims.
- Certificate of correction: an official patent office fix of small errors in a granted patent.
