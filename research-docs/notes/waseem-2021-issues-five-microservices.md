# On the Nature of Issues in Five Open Source Microservices Systems (Waseem et al., 2021)

## Citation

- **APA:** Waseem, M., Liang, P., Shahin, M., Ahmad, A., & Nasab, A. R. (2021). On the nature of issues in five open source microservices systems: An empirical study. In *Evaluation and Assessment in Software Engineering (EASE 2021)*, June 21–23, 2021, Trondheim, Norway. ACM. https://doi.org/10.1145/3463274.3463337 (page range not printed; to verify)
- **In-text:** (Waseem et al., 2021)
- **PDF:** `research-docs/papers/blueprint-references/misc/On the Nature of Issues in Five Open Source Microservices Systems- An Empirical Study.pdf`
- **Version:** arXiv preprint arXiv:2104.12192v2 (4 May 2021), stamped on p. 1, typeset in the EASE 2021 ACM format. The paper says "10 pages" (p. 1). Page numbers below are PDF pages 1-10; the ACM Digital Library version may use a different page range.
- **Cite key:** waseem2021issues

```bibtex
@inproceedings{waseem2021issues,
  author    = {Waseem, Muhammad and Liang, Peng and Shahin, Mojtaba and Ahmad, Aakash and Nasab, Ali Rezaei},
  title     = {On the Nature of Issues in Five Open Source Microservices Systems: An Empirical Study},
  booktitle = {Evaluation and Assessment in Software Engineering (EASE 2021)},
  year      = {2021},
  publisher = {ACM},
  address   = {New York, NY, USA},
  pages     = {},
  doi       = {10.1145/3463274.3463337}
}
```

## Why it matters for our paper (2–4 lines)

It is a taxonomy of 1,345 real GitHub issues from five open-source microservice systems, and one of the five is the Sock Shop repo we use (p. 3, Table 1). The main point for us: only 9 of 1,345 issues (0.65%) are performance issues (p. 6, Fig. 2). Almost all issues are build, code, security and configuration problems found at development time. Use it in the intro/related work to justify why we inject runtime performance faults instead of mining issue trackers, and in threats to validity to state clearly which issue types our 79 problems do not cover.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical (repository mining, qualitative thematic analysis) |
| Data source | Closed GitHub issues of 5 OSS microservice projects (p. 3-4) |
| Scope (country, system, domain) | goa, eShopOnContainers, light-4j, Moleculer, Microservices-demo (Sock Shop repo URL) (p. 3, Table 1) |
| Period | Project search on GHTorrent dump of 1/4/2018 (p. 3); issue collection date not given |
| Sample size (N, unit) | 2,942 closed issues retrieved, 1,345 kept after screening (p. 4) |
| Main method | Manual screening and thematic analysis (5 steps) by the first author, reviewed by all authors (p. 4-5) |
| Evaluation (metric, baseline) | None quantitative. Taxonomy reviewed by 4 domain experts (p. 10). No inter-rater agreement reported |
| Main finding (one line, with number) | 17 issue categories; Technical debt 321 (23.86%), Build 145 (10.78%), Security 137 (10.18%), Service execution and communication 119 (8.84%) lead; Performance only 9 (0.65%) (p. 1, p. 6) |

## Section-by-section notes

### Abstract
- 1,345 issue discussions from five OSS microservice systems on GitHub (p. 1).
- First "taxonomy of the types of issues" in OSS microservice systems. Top four: Technical debt (321, 23.86%), Build (145, 10.78%), Security (137, 10.18%), Service execution and communication (119, 8.84%) (p. 1).
- Main causes of these four: "General programming errors", "Poor security management", "Invalid configuration and communication", "Legacy versions, compatibility and dependency" (p. 1).

### 1. Introduction
- Motivation: microservices add design and runtime complexity; security and data consistency suffer (p. 1).
- They define "issues" as "errors, faults, failures, and bugs" that hurt quality and function, borrowing from Dragoni et al. and Ren et al. (p. 1).
- Prior work looked only at specific issues, e.g. performance (p. 2). No full study of issue types and causes existed. Lack of access to industrial systems is a reason (Jamshidi et al.) (p. 2).
- Uses: assign experienced devs to frequent issues, warn novices, guide tool building (p. 2).
- Contributions: (1) taxonomy, (2) causes mapped to issues, (3) research topics, (4) public dataset on Zenodo (p. 2).

### 2. Related work
- 2.1 Mining OSS microservices: pattern and tactic mining from repos (Márquez and Astudillo), migration patterns, Stack Overflow topics (Bandeira et al.), interviews on evolvability (Bogner et al., 17 interviews, 14 practitioners, 10 projects) (p. 2).
- 2.2 Smells and performance: Taibi and Lenarduzzi's 11 microservice smells from 72 developers; Pigazzini et al. semi-automatic smell detection (p. 2). Zhou et al. industrial fault study (TSE 2018); MicroRCA (Wu et al.) for performance RCA from resource use and throughput (p. 3).
- 2.3 Summary: their study differs because it mines the real issue discussions, not surveys or code (p. 3).
- Note: the related work is short on runtime fault studies. It cites MicroRCA and Zhou et al. but does not compare its taxonomy with Zhou et al.'s fault types.

### 3. Research method
- 3.1 Two RQs: RQ1 types of issues; RQ2 causes, mapped to issues (p. 3).
- 3.2 Project selection (p. 3):
  - Keyword search ("microservice" variants) on project title/description in GHTorrent (Google Cloud, version 1/4/2018): 2,690 repos.
  - Filter: stars > 10, forks > 10, contributors > 3, English: 167 projects.
  - Emailed top 3 contributors of each project (426 people) asking if the project follows MSA. Only 39 replied (9%) (p. 3). From these replies, 5 projects were selected.
  - Table 1 (p. 3): goa 799 closed issues; eShopOnContainers 904; light-4j 523; Moleculer 436; Microservices-demo 280 (URL github.com/microservices-demo/microservices-demo, which is the Sock Shop umbrella repo).
- 3.3 Extraction and synthesis (p. 4-5):
  - Only closed issues. 2,942 retrieved. First author excluded questions, feature requests, announcements, duplicates, issues without detail. Unclear cases discussed with authors 2 and 3. Result: 1,345.
  - Note: 799+904+523+436+280 = 2,942, so the 2,942 equals the Table 1 sum.
  - Table 2: 10 data items D1-D10 (ID, title, link, participants, issue key points, subcategory, category, cause key points, cause subcategory, cause category) (p. 4).
  - Pilot extraction on 200 issues, checked by other authors (p. 4).
  - Thematic analysis (Cruzes and Dybå), 5 steps. Coding done by the first author; all authors reviewed (p. 4-5).
  - Two levels: categories and subcategories, plus "types" below them (p. 5).

### 4. Results
- 4.1 Types of issues (RQ1) (p. 5):
  - Finding 1: 17 categories, 46 subcategories, 138 types (p. 5). The conclusion says 137 types (p. 10).
  - Only the top four are described in text; the rest are only in Fig. 2 and the dataset (p. 5).
  - 4.1.1 Technical debt 321 (23.86%): code debt (270) and service design debt (51) (p. 5-6). Types: code smell, refactoring, formatting, derived class error, cyclomatic complexity, wrong header; service dependencies, missing functionality, orphan response.
  - 4.1.2 Build 145: build errors (85), broken or missing artifacts (51), others (9) (p. 5-6). Text says "10.75%" here but 10.78% elsewhere (p. 5). Examples: build script, Docker build failure, module resolution, plugin compatibility ("NU1202 Package Newtonsoft.Json 11.0.2 is not compatible with netcoreapp 2.0", attributed to Microservices-demo, p. 5).
  - 4.1.3 Security: text says "Based on 132 Security issues" (p. 7), Fig. 2 says 137, Finding 4 says "135 of 1345" (p. 7). Subcategories: authentication and authorization (41), access control (46), encryption and decryption (6), secure certificate and connection (27), others (17) (p. 6). Examples: OAuth, TLS vs OAuth2 cert conflicts, JWT failures, SSL with Docker WSL2 (p. 7).
  - 4.1.4 Service execution and communication 119 (8.84%): service communication (102) and service execution (17) (p. 6-7). Types: RPC/gRPC/HTTP connection, centralized transporter error (NATS, Kafka, MQTT), service discovery failure, broken URLs, server connection error; asynchronous communication, dynamic port binding, RabbitMQ message, service broker (p. 7).
- 4.2 Causes (RQ2) (p. 7-8):
  - For the top four categories: 94 cause types, 7 cause categories, 21 subcategories (p. 8). Finding 6 says 7 categories, 26 subcategories, 109 types for all issues (p. 8).
  - Cause categories: GPE (general programming error), PSM (poor security management), ICC (invalid configuration and communication), LCD (legacy version, compatibility, dependency), DLA (design level anomaly), MFA (missing features and artifacts), IR (insufficient resource) (p. 8).
  - Causes were discussed in only 1,007 of 1,345 issues; 584 of these belong to the top four categories (p. 8).
  - 4.2.1 GPE: 5 subcategories, 25 types; 158 causes behind code debt (p. 8).
  - 4.2.2 PSM: 3 subcategories, 17 types; "account for 87 issues" (Finding 8) (p. 8). Examples: unsafe code, expired token, malformed input.
  - 4.2.3 ICC: 2 subcategories, 13 types, 87 issues; incorrect configuration, service registry errors, incorrect request handling (p. 8).
  - 4.2.4 LCD: 3 subcategories, 14 types, 49 issues = 8.4% of 584 (Finding 10) (p. 8). Examples: old dev branch, old Kubernetes version.

### 5. Discussion
- TD is about a quarter of issues (written as 23.62% here, p. 9; 23.86% elsewhere). They claim TD issues "are growing at a higher rate" than others (p. 9), but they have no time-series data. This claim is not supported by any analysis shown.
- Build: suggests comparing build-fix effort in microservices vs monoliths (p. 9).
- Security: most security issues happen during communication; "much larger attack surface area" (p. 9).
- Execution and communication: 8.87% here (p. 9), mainly incorrect configuration and programming errors. They call for "effective solutions to trace and isolate communication faults" (p. 9). This is the only place the paper points toward runtime diagnosis.

### 6. Threats to validity
- Internal: project selection and researcher bias; mitigated with criteria, extraction forms, and all-author discussion (p. 9).
- External: only GitHub, only 5 projects; other or proprietary systems may give different taxonomies. Taxonomy refined with feedback from 4 experts (p. 9-10).
- No construct validity or reliability section. No inter-rater agreement (e.g. Cohen's kappa).

### 7. Conclusions and future work
- 17 categories, 46 subcategories, 137 types (p. 10).
- Future: validate with an industrial survey; study difficulty and priority of issues (p. 10).

## Tables and figures explained

- **Table 1 (p. 3), projects.** Closed issues per project: eShopOnContainers 904 is the biggest, Microservices-demo (Sock Shop) 280 the smallest. The paper never gives per-project counts after screening, so we cannot tell how many of the 1,345 issues come from Sock Shop.
- **Figure 1 (p. 4), method.** Viewed as image. Phase I RQs, Phase II search 167 projects, 426 contributors, 5 shortlisted; Phase III classification and cause mapping. Pure process diagram, no results.
- **Table 2 (p. 4), data items.** Viewed as image. The extraction form. Note D4 (number of participants) is collected but never reported in results.
- **Figure 2 (p. 6), the taxonomy.** Viewed as image. Counts per category (my reading of the image): Technical debt 321 (23.86%), Build 145 (10.78%), Security 137 (10.18%), Service execution and communication 119 (8.84%), Exception handling 118 (8.77%), Compilation 93 (6.91%), Documentation 61 (4.53%), Testing 57 (4.23%), Typecasting 50 (3.71%), Database 50 (3.71%), Deployment 50 (3.71%), Configuration 37 (2.75%), Updates and installation 37 (2.75%), Storage 35 (2.6%), Monitoring 19 (1.41%), Performance 9 (0.65%), Networking 9 (0.65%).
  - These sum to 1,347, not 1,345. Small, but it shows the counts were not cross-checked.
  - What it means: about three quarters of issues are development-time problems (code, build, compile, test, docs, install). Runtime problems that a trace could show (performance, storage/memory, networking, database connectivity, part of service communication, monitoring) together are roughly 9+35+9+13+102+19 ≈ 190 issues, around 14%, and even many of those are configuration mistakes, not resource or timing problems.
  - Runtime leaves of interest: Performance = front-end service hangs (1), high CPU usage (2), service delay (6). Storage = heap out of memory, lack of main memory, stack overflow, cache miss, low buffer size, large image size, package restore. Networking = DNS and URL errors, firewall and proxy settings, localhost exception, UDP discover error. Database connectivity = SQL transient connection failure, SQL container failure, database server response. Monitoring = health check API error (4), observational error (6), tracing and logging management (9).
- **Table 3 (p. 8), issue subcategory x cause category.** Viewed as image. Each cell = number of issues in that subcategory whose cause falls in that cause category.
  - Biggest cells: code debt x GPE 158; service communication x GPE 34 and x ICC 34; code debt x DLA 33; authentication x PSM 32; broken artifacts x MFA 31; build errors x LCD 27.
  - IR (insufficient resource), the only cause category close to our resource faults, has 16 build errors and 3 service communication issues, 19 in total. So resource shortage is a cause for about 3% of the 580 cells.
  - Column sums do not match the text: PSM column sums to 94 but Finding 8 says 87; ICC column sums to 80 but text says 87; LCD sums to 43 but Finding 10 says 49. All cells sum to 580, not 584 (p. 8). The "Build: Others" row is all zeros, as the text admits (p. 8).
  - Code debt row sums to 202 of 270 code debt issues, so about a quarter of code debt issues have no cause in the table.

## Key findings to cite (with page numbers)

- 1,345 issues from 5 OSS microservice systems, from 2,942 closed issues (p. 4).
- Taxonomy: 17 categories, 46 subcategories, 138 types (Finding 1, p. 5); 137 types in conclusion (p. 10).
- Top four: Technical debt 321 (23.86%), Build 145 (10.78%), Security 137 (10.18%), Service execution and communication 119 (8.84%) (p. 1).
- Performance issues: only 9 (0.65%): 1 front-end hang, 2 high CPU, 6 service delay (p. 6, Fig. 2).
- Networking 9 (0.65%), Storage 35 (2.6%), Monitoring 19 (1.41%), Database 50 (3.71%) (p. 6, Fig. 2).
- Causes discussed in 1,007 of 1,345 issues (p. 8).
- 7 cause categories; General programming errors is the main cause; 158 code debt issues from GPE (p. 8).
- 49 of 584 causes (8.4%) are legacy versions/compatibility (p. 8).
- Only 39 of 426 contacted contributors (9%) replied (p. 3).

## Quotable sentences

> "we define issues in this study as errors, faults, failures, and bugs that occur in a microservices system and consequently impact its quality and functionality." (p. 1)

> "Only closed issues potentially provide answers to questions about the types (RQ1) and causes (RQ2)." (p. 4)

> "Note that not all the causes behind the issues are discussed." (p. 8)

> "researchers and practitioners can i) propose design techniques for microservices architecture with a particular focus on highly resilient and low coupled microservices systems and ii) develop effective solutions to trace and isolate communication faults." (p. 9)

> "the constructed taxonomy of issues (RQ1) and the identified categories of causes (RQ2) are exclusive to GitHub and may not be comprehensive." (p. 10)

## Methodology weaknesses and things glossed over

- **Single coder.** The first author screened all 2,942 issues and generated all initial codes (p. 4). Others only reviewed. No inter-rater agreement is reported. Category boundaries (e.g. Compilation vs Build vs Technical debt) are therefore hard to trust.
- **Many internal number conflicts.** Security 132 / 135 / 137 (p. 6-7); Build 10.75% vs 10.78% (p. 5); TD 23.62% vs 23.86% (p. 9); types 138 vs 137 (p. 5, p. 10); cause subcategories 21 vs 26 (p. 8); Fig. 2 categories sum to 1,347; Table 3 columns do not match Findings 8-10 (p. 8). This lowers confidence in the exact percentages.
- **Project identity looks mixed up.** Table 1 links "Microservices-demo" to the Sock Shop repo (p. 3), but examples attributed to it ("Order Aggregate-Root", "Catalog.WebForms", "NU1202 ... netcoreapp 2.0", "anti-forgery token") are .NET terms that fit eShopOnContainers, not Sock Shop (Go/Java/Node) (p. 5, 7). Either the label or the examples are wrong. If we cite "Sock Shop issues" from this paper, we must check the Zenodo data first.
- **Selection bias.** 5 projects chosen from 39 replies out of 426 contributors (p. 3). Three of five (goa, light-4j, Moleculer) are frameworks/toolkits, not deployed applications, even though the contributors' question tried to exclude frameworks (p. 3). Framework issue trackers are full of code-generation and API bugs, which inflates TD, Build and Compilation.
- **Issue trackers under-report runtime problems.** Closed GitHub issues mostly capture problems that developers can reproduce and fix in code. Production performance incidents of OSS demo apps are rarely reported, since few people run them in production. So the 0.65% performance share says more about the data source than about real microservice operations. The paper does not discuss this.
- **No per-project breakdown.** We cannot see if one project dominates a category.
- **No time analysis**, yet the discussion claims TD is "growing at a higher rate" (p. 9).
- **Only top four categories get cause analysis** (p. 7-8). Performance, storage, networking, database have no published cause mapping in the paper (only in the dataset).
- **"Experts" validation** of the taxonomy (4 people) has no protocol or results (p. 10).

## Open questions the paper leaves

- What are the causes of the small runtime categories (performance, storage, networking, database)? Only in the dataset. Our work can partly answer this for performance: we have labelled mechanisms (CPU quota, memory cap, network delay) and kernel evidence for each.
- Does the issue mix differ in production systems vs OSS repos? Not from our work directly, but our industry line-card case gives one example of a production performance diagnosis.
- How hard is each issue to diagnose and fix? (their future work, p. 10). Our cost and tool-sweep results give diagnosis effort for runtime performance problems only.
- How many of the 280 Sock Shop issues are runtime problems? Could be checked from their Zenodo dataset (doi 10.5281/zenodo.4602870, p. 10) with little effort.

## How we can use it

- **Related-work sentence (draft):** "Mining studies of microservice issue trackers find that runtime performance problems are rarely reported: of 1,345 issues in five open-source microservice systems, only 9 (0.65%) were performance issues, while technical debt, build and security issues dominated (Waseem et al., 2021). Issue trackers therefore give little ground truth for performance diagnosis, which is why we inject labelled faults."
- **Method to borrow:** Their category/subcategory/type hierarchy is close to our category/problem/mechanism layout (A_cpu_sched ... H_kernel_host). We could show a small mapping table from their runtime leaves to our problems as a coverage argument. Their cause categories (GPE, ICC, IR, ...) could label our problems as "code cause" (F_code) vs "configuration cause" (svc_cpu_cap, wrong_dns, bad_port) vs "insufficient resource" (mem_cap, disk_full, pid_limit).
- **Compare with our results:** Not a results comparison; they have no runtime data. Use for scope only.
- **Weakness or reviewer comment of ours it helps fix:** (PLAN.md ids to verify) A reviewer may ask "are your 79 problems representative of real microservice issues?" This paper gives a direct answer: most real issues are development-time and are out of scope for any runtime-trace RCA. We should state our scope as runtime performance and availability, and admit we do not cover the rest.

### Coverage map: their issue types vs our problem families

Our families come from `dataset/catalog/problems.csv` (categories A_cpu_sched to H_kernel_host).

| Their issue type (Fig. 2, p. 6) | Our problems that match | Match quality |
| --- | --- | --- |
| Performance: high CPU usage (2) | anomaly_cpu, code_spin_loop, noisy_neighbor, svc_cpu_cap, cpu_starvation | Good |
| Performance: service delay (6) | net_latency, slow_db, slow_query, slow_client, gc_pause, io_stall, code_n_plus_one, code_chatty_calls | Good (symptom level) |
| Performance: front-end service hangs (1) | code_event_loop_block, deadlock, code_blocking_wait, lock_contention | Good |
| Storage: heap out of memory, lack of main memory | mem_cap, svc_mem_cap, anomaly_mem, code_unbounded_cache, swap_thrash | Good |
| Storage: storage size constraints | disk_full, inode_full | Partial |
| Storage: cache miss, low buffer size | page_cache_stolen (partial); buffer size none | Weak |
| Storage: stack overflow | none | Not covered |
| Networking: DNS and URL errors | dns_delay, dns_delay_jvm, wrong_dns | Good |
| Networking: firewall/proxy, localhost, UDP discover | bad_port (partial), mtu_blackhole (partial) | Weak |
| Service communication: server connection error, broken URLs, service discovery failure | dependency_outage, bad_port, wrong_dns, crash_loop | Partial |
| Service communication: centralized transporter, RabbitMQ message | queue_backlog, slow_consumer | Partial |
| Service execution: dynamic port binding | port_exhaustion, listen_overflow | Weak |
| Database connectivity: SQL transient connection failure, server response | conn_pool_exhaustion, slow_db, db_table_lock, db_deadlock | Partial |
| Database query: wrong query, query parameters | slow_query (only the slow case, not a wrong result) | Weak |
| Deployment: Docker/Kubernetes deployment errors | crash_loop (only the runtime symptom) | Weak |
| Exception handling: IO exception, file not found | fd_exhaustion, code_fd_leak (only if resource-caused) | Weak |
| Security: authentication, JWT, TLS, access control | login_bruteforce is an attack, not a misconfiguration | Not covered |
| Monitoring: tracing/logging management, health check | none (we use observability, we do not inject faults into it) | Not covered |

Not covered at all (development-time, mostly invisible to a kernel trace): Technical debt, Build, Compilation, Typecasting, Testing, Documentation, Updates and installation, most Configuration and Security issues. By Fig. 2 counts these are well over 900 of the 1,345 issues.

Covered by us but absent from their taxonomy: kernel and host problems (pid_limit, fork_storm, code_zombie_procs, rt_hog, priority_inversion, writeback_throttle, fsync_storm, slow_device), network transport details (net_reorder, nagle_delayed_ack, net_bandwidth), retry_storm, and attacks (port_scan, syn_flood, data_exfiltration, unexpected_exec). These do not appear in OSS issue trackers at all, which again shows that issue mining misses this layer.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Weak but useful link. The paper has no tracing, no RCA tool and no runtime data.
- It shows that GitHub issue trackers contain almost no performance issues (0.65%, p. 6). This supports building a performance fault dataset by injection, as we do, instead of by mining issues.
- It calls for "effective solutions to trace and isolate communication faults" (p. 9). Our kernel-trace blueprints for network and dependency faults (D_network, E_dependency) are one answer.
- "Tracing and logging management" (9 issues) and "observational error" (6) appear as their own issue types (Fig. 2, p. 6): observability tooling itself causes issues. Relevant to our own collection gotchas (dual span export, clock alignment), but not to our method.
- Sock Shop is one of the five systems (p. 3), which helps justify Sock Shop as a real, used benchmark with an active issue history.

## To verify

- Page range in the EASE 2021 proceedings (not printed in the arXiv PDF).
- Whether "Microservices-demo" in Table 1 is really Sock Shop or whether the examples came from another repo (check the Zenodo dataset, doi 10.5281/zenodo.4602870).
- Per-project and per-category counts in the Zenodo dataset (Fig. 2 sums to 1,347, not 1,345).
- Author name spelling "Ali Rezaei Nasab" (p. 1) vs "A. Razaei Nasab" in their own dataset reference (p. 10); use the title-page spelling.
- My category sums from Fig. 2 were read from the image; confirm if quoted.

## Terms

- Microservices architecture (MSA): building an application as many small services that run and deploy separately and talk over the network.
- Issue (GitHub): a report or discussion entry in a project's tracker, used here as a record of a bug or problem.
- Closed issue: an issue the project marked as resolved or finished.
- GHTorrent: a public mirror of GitHub metadata (projects, issues, users) used for research.
- Thematic analysis: a manual method where researchers read texts, give them short labels (codes), and group the codes into themes.
- Taxonomy: a tree of categories that sorts items into groups and subgroups.
- Technical debt: shortcuts or poor design in code that make later changes harder or more error-prone.
- Code smell: a pattern in code that hints at a deeper design problem, even if the code works.
- Inter-rater agreement: a number (e.g. Cohen's kappa) that shows how often two people coding the same data give the same label.
- Service discovery: the mechanism that lets one service find the network address of another at runtime.
- Centralized transporter: a message broker (e.g. NATS, Kafka, MQTT) that services use to send messages to each other.
- JWT (JSON Web Token): a signed token that carries a user's identity between services for authentication.
