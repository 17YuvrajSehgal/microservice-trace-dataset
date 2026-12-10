# Understanding the Issues, Their Causes and Solutions in Microservices Systems: An Empirical Study

## Citation

- **APA:** Waseem, M., Liang, P., Ahmad, A., Khan, A. A., Shahin, M., Nasab, A. R., Mikkonen, T., & Abrahamsson, P. (2023). Understanding the issues, their causes and solutions in microservices systems: An empirical study. *arXiv preprint* arXiv:2302.01894 (v5, 19 Feb 2026). Submitted to the *Journal of Systems and Software*.
- **In-text:** (Waseem et al., 2023)
- **PDF:** `research-docs/papers/blueprint-references/misc/Understanding the Issues, Their Causes and Solutions in Microservices Systems.pdf`
- **Version:** Preprint. arXiv:2302.01894v5, dated 19 Feb 2026 (p. 1). The footer says "Preprint submitted to Elsevier" and the title note says "Submitted to the Journal of Systems and Software (JSS)" (p. 1). It is not the published version. If a JSS version comes out, page numbers, counts and tables may change. This v5 already differs from earlier versions (Table 9 calls it "This study, 2025", p. 40).
- **Cite key:** waseem2023issues

First author and year confirmed: Muhammad Waseem is first author (p. 1). The year 2023 comes from the arXiv id 2302 (first posted Feb 2023). The PDF itself is v5 from 2026. Keep the file name.

```bibtex
@misc{waseem2023issues,
  author        = {Muhammad Waseem and Peng Liang and Aakash Ahmad and Arif Ali Khan and Mojtaba Shahin and Ali Rezaei Nasab and Tommi Mikkonen and Pekka Abrahamsson},
  title         = {Understanding the Issues, Their Causes and Solutions in Microservices Systems: An Empirical Study},
  year          = {2023},
  eprint        = {2302.01894},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  note          = {v5, 19 Feb 2026. Submitted to Journal of Systems and Software},
  doi           = {}
}
```

Author order is as printed on p. 1. Note the dataset reference [19] lists the authors in a different order (p. 41). Use the p. 1 order.

## Why it matters for our paper (2–4 lines)

It is the largest catalogue of what goes wrong in open-source microservices (2,641 GitHub issues, 15 systems). We can use it in the intro or threats section to show which real issue types our 79 problems cover and which they do not. The honest answer: we cover the runtime slice (performance, storage/memory, networking, service communication, database), which is at most about 16% of its issues, and almost none of its dev-time issues (technical debt, CI/CD, build, compilation, docs, GUI). One of its 15 systems is very likely Sock Shop ("Microservices-demo", with a "Catalogue-DB cannot be Accessed" issue type), which is our own test app. It gives a reviewer an easy attack ("performance is only 1.67% of real issues") that we must answer.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical, mixed methods (repository mining + interviews + survey) |
| Data source | Closed GitHub issues of 15 open-source microservices projects; 15 interviews; online survey (p. 1-2, Table 1 p. 5) |
| Scope (country, system, domain) | OSS microservices projects and tools (Spinnaker, Cortex, Jaeger, eShopOnContainers, Goa, Light-4j, Moleculer, Microservices-demo, and 7 smaller ones) (Table 1, p. 5). Interviewees from 10 countries; survey from 42 countries (p. 7, p. 9) |
| Period | Not stated. Issues were taken from the GHTorrent dump (p. 5); no date range given |
| Sample size (N, unit) | 10,222 issues extracted, 5,115 after round-1 screening, 2,641 used (p. 5). 15 interviews (p. 6). 150 valid survey answers out of 156 (p. 9) |
| Main method | Thematic analysis of issue text into a 3-level taxonomy (category, subcategory, type) for issues, causes and solutions; interviews to extend; Likert survey to "validate" (p. 6-9) |
| Evaluation (metric, baseline) | No ground truth or inter-rater agreement. Survey Likert means and a Mann-Whitney U test between two experience groups (p. 9, p. 25, Table 6 p. 27) |
| Main finding (one line, with number) | Issues: Technical Debt 25.46%, CI/CD 11.60%, Exception Handling 8.45%; Performance only 1.67% (p. 15). Causes: General Programming Error 37.93% (p. 17). Solutions: Fix Artifacts 54.54% (p. 21) |

## Section-by-section notes

### Abstract

- Mixed methods: 2,641 issues from 15 OSS microservices systems, 15 interviews, 150 survey answers from 42 countries on 6 continents (p. 1).
- Top issues: Technical Debt, CI/CD, Exception Handling, Service Execution and Communication, Security (p. 1).
- Top causes: General Programming Errors, Missing Features and Artifacts, Invalid Configuration and Communication (p. 1).
- 177 types of solutions (p. 1). They also propose a future research framework (p. 1).

### 1. Introduction

- Microservices bring their own issues, different from monoliths and SOA (p. 1).
- "Issue" is defined broadly: "errors, faults, failures, and bugs that occur in a microservices system and consequently impact its quality and functionality" (p. 1). So it mixes development problems (build, docs) and runtime failures in one bucket.
- Motivating example (Figure 1, p. 3): a Spinnaker issue "pipeline save with Admin account fails with permission denied"; cause "user does not have access to the service account"; solution "allow admin users to save service accounts" (p. 2). Only closed issues are used, so a solution should exist (p. 2).
- Headline numbers (p. 2): issue taxonomy 19 categories, 54 subcategories, 402 types; cause taxonomy 8 categories, 26 subcategories, 228 types; solution taxonomy 8 categories, 32 subcategories, 177 types.
- Extends their EASE 2021 paper [18] (5 systems) with 10 more systems, RQ3 and RQ4, interviews and survey (p. 2, ref p. 41).
- Contributions: the three taxonomies, an issue-cause-solution mapping, a research agenda (Table 8), and a dataset on Zenodo (doi 10.5281/zenodo.16922422) (p. 2-3, ref [19] p. 41).

### 2. Methodology

**Overview (p. 3, Figure 2 p. 4).** Phase 1 mining gave 386 issue types, 217 cause types, 177 solution types. Phase 2 interviews added 14 issue types, 20 cause types, 22 solution types. Phase 3 survey "validated" (p. 3). Note: 177 + 22 does not equal 177, so the solution counts already do not add up here.

**2.1 RQs (p. 3-4).** RQ1 issue types; RQ2 causes; RQ3 solutions; RQ4 practitioner views on the taxonomies.

**2.2 Phase 1, mining (p. 4-6).**
- Step A: search the GHTorrent dump on Google Cloud for "microservice" synonyms in title and description. 2,690 projects. Filter: more than 10 stars and forks, English description, 3 or more contributors, giving 167 (p. 5). They emailed the top 3 contributors of each (426 people); 39 answered; 15 projects were picked (p. 5). The 15 "represent the highest number of issues" (p. 5).
- Table 1 (p. 5): Spinnaker 4,595 issues, Cortex 1,120, Jaeger 995, eShopOnContainers 986, Goa 930, Light-4j 584, Moleculer 473, Microservices-demo 287, and seven projects with 39 to 207 issues each. "#Issues" here seems to mean closed issues in the repo, not issues in the sample.
- Step B (p. 5): 10,222 issue titles extracted by script. First author removed open issues, issues without detail, questions, feature requests, announcements, duplicates, issues with one participant, stale issues: 5,115 left. Second round kept 2,641 "related to our RQs" (p. 5). The second-round rule is not explained.
- Pilot: two authors on 150 issues (5.67%), checked by two others (p. 5-6).
- Thematic analysis in five steps (p. 6). The first author did familiarisation and initial codes; first and second authors grouped types; all authors reviewed (p. 6). No inter-rater agreement (no Cohen's kappa) is reported.

**2.3 Phase 2, interviews (p. 6-7).**
- 15 interviews of 35-45 minutes, plus 2 pilots (p. 6). Figure 2 says 3 pilot interviews (p. 4). Small mismatch.
- Three parts: 6 demographic questions, 3 open questions, then showing the taxonomies and asking what is missing (p. 6).
- Recruited from personal contacts and snowball; 10 countries (p. 7). Mean IT experience 10.33 years, mean microservices experience 5.33 years (p. 7). Table 2 (p. 8) lists P1-P15: mostly architects and developers.
- Coding with MAXQDA by the first author, checked by the second (p. 7). Result: 48 issue instances, 31 cause instances, 36 solution instances; 14 new issue types, 21 new cause types, 23 new solution types (p. 7). (p. 3 said 20 and 22.)
- Interview issue mentions: CI/CD 9, Security 6, Service Execution and Communication 5, Database 5, Organizational 5, Testing 5, Monitoring 4, Performance 4 (p. 7). Cause mentions: Service Design and Implementation Anomalies 20 of 31 (p. 7). So practitioners talk about design causes far more than the GitHub data does (GitHub: 7.67%, p. 19).

**2.4 Phase 3, survey (p. 7-9).**
- Kitchenham and Pfleeger guidelines; anonymous; pilot with 30 invited, 10 answered (33.33%) (p. 7).
- 12 questions in 4 sections (p. 8). 156 answers, 6 dropped (random or academic), 150 valid (p. 9).
- Demographics (Figure 3, p. 8-9): China 16, Pakistan 13, India 9 (p. 9). 57 have more than 10 years IT experience; 44 have 1-3 years microservices experience; 20 have more than 10 years microservices experience (p. 9). Roles: application developer 62, architect 40, DevOps 29 (p. 9). Domains: financial 57, e-commerce 29 (p. 9). Languages: Java 70, Python 67, Go 39 (p. 9).
- Likert questions are at category level only: 19 issue categories (how often), 8 cause and 8 solution categories (agree or not) (p. 9).
- Test: Wilcoxon rank-sum between ≤6 years (49 answers) and ≥6 years (101 answers) of microservices experience (p. 9). See weaknesses: these group sizes do not match Figure 3(b).

### 3. Results

**3.1 Issues, RQ1 (p. 10-15, Figure 4 p. 16).** 2,641 mined + 48 interview + 9 survey = 2,698 issue instances (p. 10). Each issue gets one main topic (p. 10).

| # | Category | Count (share) | Subcategories and main types |
|---|---|---|---|
| 1 | Technical Debt | 687 (25.46%) (p. 10) | Code Debt 658 (code refactoring 416, code smell 175 in Fig. 4); Service Design Debt 29 (p. 10, p. 16). Fig. 4 also has "Data Race" 1 under Code Debt |
| 2 | CI/CD | 313 (11.60%) (p. 10) | Deployment and Delivery 105, Kubernetes 74, Docker 50, AWS 17, Version Control 16, Google Cloud 8, Others 38 (p. 10-11). Kubernetes POD Failure 4 in Fig. 4 |
| 3 | Exception Handling | 228 (8.45%) (p. 11) | Unchecked 81 (null pointer etc.), Checked 77, Resource not Found 37, Communication Exception 28 (HTTP request, timeout), Others 5 (p. 11) |
| 4 | Service Execution and Communication | 219 (8.11%) (p. 11) | Service Communication 166 (service discovery failure 38, HTTP connection error 29, gRPC 21, connection refused 11 in Fig. 4); Service Execution 27; Service Management 17 (Kafka, EKS) (p. 11) |
| 5 | Security | 213 (7.89%) (p. 12) | Authentication and Authorization 123, Access Control 64, Secure Certificate and Connection 43, Encryption 13 (p. 12) |
| 6 | Build | 210 (7.78%) (p. 12) | Build Error 141, Broken and Missing Artifacts 59, Others 10 |
| 7 | Configuration | 121 (4.48%) (p. 12) | Setting Error 61, File Error 60 (p. 13) |
| 8 | Monitoring | 89 (3.29%) (p. 13) | Tracing and Logging Management 60 (distributed tracing error 43 in Fig. 4), Health Check 17, Monitoring Tool 12 (p. 13) |
| 9 | Compilation | 79 (2.92%) (p. 13) | Illogical Symbols 60, Wrong Method Call 19 |
| 10 | Testing | 77 (2.85%) (p. 13) | Test Case 45, Code and Component Test 21, Application Test 11 (load test case is here) |
| 11 | Documentation | 75 (2.77%) (p. 13-14) | Insufficient Document 49, Readability 26 |
| 12 | GUI | 70 (2.59%) (p. 14) | Broken UI 38, Missing Info and Legacy UI 32 |
| 13 | Update and Installation | 68 (2.52%) (p. 14) | Update 45, Installation 23 |
| 14 | Database | 65 (2.40%) (p. 14) | Connectivity 26, Query 31, Others 8. Fig. 4 shows 65 (2.19%) and swaps the 24/31 counts. Fig. 4 lists "Catalogue-DB cannot be Accessed" 1 and "SQL Transient Connection Failure" 6 (p. 16) |
| 15 | Storage | 54 (2.00%) (p. 14) | Storage Size Constraints 48: lack of main memory 22, cache 6, storage backend failure 5, buffer size 5, memory leak 3, disk space 1, heap out of memory 1 (Fig. 4, p. 16); Large Data Size 6 |
| 16 | Performance | 45 (1.67%) in text (p. 15); 48 (1.67%) in Figs. 4 and 5 | Service Response Delay 28 (text) or 30 (Fig. 4): long wait 10, inconsistent payloads 5, slow query 4, front end service hangs 3. Resource Utilisation 13: text says load balancer, high CPU, rate limiting; Fig. 4 shows scale-to-cluster 9, high CPU usage 3, circuit breaker 1. Lack of Scalability 4 (text) or 6 (Fig. 4) (p. 15-16) |
| 17 | Networking | 41 (1.51%) (p. 15) | Hosting and Protocols 22 (localhost 8, IP address 6, port mapping 2, wrong port 1); Service Accessibility 19 (webhook 4, DNS and URL 2, firewall and proxy 2, network timeout 1) (p. 15-16) |
| 18 | Typecasting | 35 (1.29%) (p. 15) | Type Conversion 20, Narrow/Wide Conversion 15 |
| 19 | Organizational | 7 (0.25%) (p. 15) | Only from interviews: team management, tooling overhead, service size |

What this means: about two thirds of issues are dev-time problems (debt, CI/CD, build, compile, docs, GUI, typecasting, tests, update). Runtime performance problems of the kind we study are a very small slice of GitHub issue traffic. This says as much about where people file issues as about what goes wrong. The authors admit that frequency "captures what is most visible and repeatedly discussed in OSS issue trackers" (p. 28).

**3.2 Causes, RQ2 (p. 17-20, Table 3 p. 20).** Only 2,225 issues had a cause in the text. Plus 31 interview and 11 survey instances: 2,267 total (p. 17). 228 types (p. 17).
- General Programming Error 860 (37.93%): compile time error 377 (semantic error 205, syntax error 112), erroneous method definition 262 (lack of cohesion, long message chain), naming and data type 157 (p. 17, Table 3).
- Missing Features and Artifacts 386 (17.02%): missing features 186, missing docs and tool support 104 (missing readme 88), missing packages 68, missing variables 28 (p. 17-18).
- Invalid Configuration and Communication 382 (16.85%): incorrect configuration 290 in text, 285 in Table 3 (incorrect configuration setting 227, wrong connection closure 24); server and access problem 92 (transient failure 21, service registry error 24) (p. 18, p. 20).
- Legacy Versions, Compatibility and Dependency 222 (9.79%) (p. 18).
- Service Design and Implementation Anomalies 174 (7.67%): code design 130 (text) or 125 (table); system design 44 (wrong dependencies chain 16) (p. 19-20).
- Poor Security Management 126 (5.55%) (p. 19).
- Insufficient Resources 93 (4.10%): memory issue 68 (limited memory for process execution 66); lack of human resources, tools and platforms 25 (p. 19-20).
- Fragile Code 24 (1.05%) (p. 19-20).

What this means for us: the "cause" in this paper is the developer-level mistake (wrong config value, syntax error, missing feature). It is not the runtime mechanism (CPU throttling, lock wait, retransmit). Only "Insufficient Resources" (4.10%) and "Server and Access Problem" (4.05%) are close to the root causes our blueprints name. CPU, disk, lock, scheduler and kernel causes do not appear as cause types at all in Table 3.

**3.3 Solutions, RQ3 (p. 20-24, Table 4 p. 24).** 1,899 issues had a solution; plus 36 interview and 1 survey: 1,936 (p. 21). The text says 196 types in 35 subcategories (p. 21); the key findings box says 177 types in 32 subcategories (p. 24).
- Fix Artifacts 1,056 (54.54%), of which "Fix Source Code of Issues" 791 (Table 4). The authors say this category exists because developers usually did not say what they changed; they just sent a pull request (p. 21). So more than half the "solutions" carry no real fix information.
- Add Artifacts 360 (18.59%) (p. 21). Includes "Add Monitoring Metrics" 3, "Add Trace ID" 1 (Table 4, p. 24).
- Modify Artifacts 212 (text says 210 out of 1936 on p. 21, 212 on p. 22) (10.95%).
- Manage Infrastructure 160 (8.26%): Manage Storage 136 in text, 82 in Table 4 (Allocate Storage 77, Clean Cache 5); Manage Networking 24 (p. 23-24).
- Remove Artifacts 39 (2.01%), Manage Configuration and Execution 50 (2.58%), Upgrade Tools and Platforms 47 (2.42%), Import/Export 12 (0.61%) (p. 22-23).

What this means: the "solutions" are code-change categories, not diagnosis steps. There is no "how to find the cause" knowledge here. That is the gap our blueprints fill.

**3.4 Practitioners' perspective, RQ4 (p. 24-26, Tables 5 and 6).**
- Most frequent issues by survey: Technical Debt (46.67% very often, 24.00% often, mean 3.93), CI/CD (26.67% + 42.67%, mean 3.73), Security (18.67% + 64.00%, mean 3.90) (p. 25, Table 5 p. 26).
- Performance: 17.33% very often, 46.00% often, mean 3.51 (Table 5, p. 26). So 63% of practitioners say they face performance issues often or very often, while performance is only 1.67% of GitHub issues. That is a big gap between the two data sources. The paper does not discuss it.
- Networking: 12.00% + 34.67%, mean 3.15. Storage: 12.00% + 38.67%, mean 3.25. Monitoring: 12.00% + 40.67%, mean 3.31 (Table 5).
- Causes: General Programming Error mean 4.11 (41.33% strongly agree); Fragile Code 3.71; Missing Features 3.70. Insufficient Resources 3.57 (Table 5). Fragile Code is the least frequent cause in GitHub (1.05%) but the second most agreed in the survey. Again the sources disagree, and this is not discussed.
- Solutions: Add Artifacts mean 4.11, Remove Artifacts 3.83, Modify 3.80 (Table 5).
- Practitioners added 6 issue types (9 instances), 5 cause types (11 instances), 1 solution type (p. 25).
- Mann-Whitney U, ≤6 vs >6 years: four issue categories have p < 0.05 (Exception Handling 0.02, Compilation 0.03, Update and Installation 0.04, Networking 0.04) (Table 6, p. 27). Documentation also has p = 0.02 but is not marked. "Effect size" is the plain difference of means (p. 25).
- Their conclusion "no major statistically significant differences" (p. 25-26). The next bullet says the "observed statistically significant differences ... indicate that the experience ... does not affect the survey responses" (p. 26), which is self-contradictory wording.

### 4. Discussion and Needs for Future Research

**4.1 Relationship between issues, causes, solutions (p. 27-29, Figure 5 p. 30).**
- Figure 5 is a grid: 19 issue categories (rows) by 8 cause categories (columns); in each cell, solution symbols with counts (p. 27).
- Example: Technical Debt x General Programming Error is the biggest cell: Fix 288, Remove 44, Add 42, Modify 39 (Fig. 5, p. 30).
- Storage x Insufficient Resources: Manage Infrastructure 51, Add 1 (Fig. 5). So storage/memory issues are mostly "fixed" by giving more memory or storage. The paper says the same in words (p. 32): "addressed by upgrading the memory size".
- Performance row (Fig. 5): small counts. GPE: Fix 7, Modify 1. MFA: Add 4, Manage Infrastructure 2, Fix 8. Fragile Code: Manage Infrastructure 4. SD&IA: Remove 1, Fix 2. Insufficient Resources: Manage Infrastructure 2, Modify 1.
- Reading guide (p. 28): top 3 issue categories total 764 issues (this does not match 687 + 313 + 228 = 1,228; I cannot explain the 764). Low-frequency categories "should not be interpreted as negligible" (p. 28).
- Solutions are "predominantly reactive and artifact-centric" (p. 28). System-level fixes (upgrades, config management) are rarer because they need coordination (p. 28).
- Prioritisation recipe: high-frequency issue categories first, then dominant causes, then most recurring solutions (p. 28-29). This is frequency-driven, not impact-driven.

**4.2 Implications (p. 29-32, Table 7 p. 33).** One paragraph per category. Relevant ones:
- Service Execution and Communication: future work should "propose solutions to trace and isolate service communication issues to increase fault tolerance" (p. 31).
- Configuration: "identifying critical paths for improving performance and removing performance bottlenecks due to configuration issues" (p. 31).
- Monitoring: future work on intelligent systems for "monitoring hosts, processes, network, and real-time performance" and "identifying the root causes of container issues" (p. 31).
- Storage: memory scale-up has energy, cost and performance costs (p. 32).
- Performance: 1.65% here (p. 32), again a different number. Causes mostly MFA (missing resource) and SD&IA (wrong dependencies chain) (p. 32). Calls for work on response delay when services share resources, and on CPU and GPU utilisation (p. 32). They cite MicroRCA as the one RCA paper (p. 32).
- Typecasting paragraph says "1.31% issues related to networking" (p. 32). Copy error.
- Table 7 (p. 33) is a list of generic practitioner takeaways. For performance: "consider strategies and techniques to optimize resource utilization" (p. 33). No concrete content.

**4.3 Evidence-driven research agenda (p. 32-35, Table 8 p. 34).** Four themes:
- Predictive governance and evolution (TD, CI/CD, upgrades, missing artifacts) (p. 32-33).
- Runtime behaviour: failures cross service boundaries; "Local debugging is therefore insufficient because it rarely captures end-to-end execution context" (p. 33). Table 8 rows: exception propagation (asks for "validated fault-containment playbooks", p. 34), contract stability, networking forensics ("diagnostic practices lack repeatable models to distinguish network causes from service-level causes", p. 34), polyglot typecasting.
- Co-evolution and non-functional correctness: configuration drift, data migration, and "Performance regression localization": "attribution remains local and incomplete" (p. 34).
- Observability, validation, socio-technical: "Observability is often reduced to data collection, while objective measures of observability quality and reliable diagnosis pipelines are missing" (p. 34). Asks for "explainable root-cause localization; controlled fault scenarios" and "standardized evaluation protocols and improved MTTR" (p. 34).
- Method directions (p. 35): longitudinal mining; cross-artifact and cross-layer designs that combine logs, traces, CI records, configs; and "controlled experimentation in realistic settings ... fault injection experiments ... workload-controlled performance analysis" (p. 35).
- Outcome classes (p. 35): indicators and metrics; predictive and decision-support tools evaluated with "recurrence, rollback rate, and mean time to recovery"; reusable datasets with "controlled scenarios for evaluating failures and fixes".

None of these agenda items are tested in the paper. They are suggestions.

### 5. Threats to Validity (p. 35-37)

- Internal: project selection (multi-step filter), instrument understandability (pilots; some interviews in native language and translated), participant expertise, coding bias (regular meetings, consensus) (p. 36).
- Construct: they showed Figure 4, Table 3 and Table 4 to interviewees and survey takers (p. 36). This helps understanding but also leads the answers (anchoring).
- They say the 2,641 issues "were confirmed by the developers" (p. 36). But only 39 of 426 contacted developers replied, and they confirmed the projects, not the issues (p. 5).
- External: 15 projects; qualitative data risks "subjectivity bias, low reproducibility" (p. 37). Saturation claimed after 15 interviews (p. 37).
- Conclusion validity: "the first author extracted and analyzed study data" and others reviewed (p. 37). So one person did all the primary coding.

### 6. Related Work (p. 37-40)

- Mining patterns, anti-patterns and tactics (p. 37-38): Daniel et al., Soldani et al. (TOSCA), Fritzsch et al., Amoroso d'Aragona (378 projects dataset), Lubas (553 apps), Cerny tertiary study on anti-patterns, Tighilt detection rules, Beahan vulnerabilities.
- Migration and evolution studies (p. 38).
- Smells and performance (p. 39): TraceContrast (Zhang et al., ICSE 2024) for trace-based root cause localisation of performance issues on a benchmark; GNN anti-pattern detection.
- Taxonomies of faults elsewhere: deep learning faults (Humbatova et al.), build issues (Lou et al.) (p. 39).
- Table 9 (p. 40) compares 13 studies. Closest: Wu et al. 2022 (Stack Overflow, 17,522 posts, 14 problems, 47 solutions), Zhong et al. 2022 (architectural smells), and their own EASE study (138 issue types, 109 cause types).
- They do not cite Zhou et al. (TSE 2021, fault analysis and debugging of microservices, which also built Train Ticket) in Related Work, though it is ref [15] in the intro (p. 2, p. 41). Zhou et al. is the closest runtime-fault study and is not compared in Table 9.

### 7. Conclusions (p. 39-40)

Restates the taxonomies and top categories. Fixing, adding and modifying artifacts dominate (p. 39). Data on Zenodo; consent-based, no identifiers (p. 40). They used ChatGPT for grammar (p. 40).

### References (p. 41-43)

Read. Refs [48] and [49] are the same paper listed twice (p. 42). Refs [76] and [93] are the same paper (p. 42-43).

## Tables and figures explained

- **Figure 1 (p. 3), seen as image.** One Spinnaker issue walked through: code, issue, cause, solution, test. It shows the unit of analysis is a GitHub issue thread.
- **Figure 2 (p. 4), seen as image.** Pipeline: 2,690 projects, 167 shortlisted, 426 contributors contacted, 15 selected; interviews (9 questions, 3 pilots, 15 interviews); survey (12 questions, 10 pilot, 150 responses).
- **Table 1 (p. 5).** The 15 projects. Many are platforms or frameworks for building microservices (Spinnaker is a CD platform, Jaeger a tracer, Cortex a metrics store, Goa and Moleculer frameworks), not microservice applications. So "issues in microservices systems" is partly "issues in tools used around microservices". That explains why CI/CD and build issues are so high.
- **Table 2 (p. 8) and Figure 3 (p. 8), seen as image.** Interviewee list and survey demographics. Figure 3(b) bars for microservices experience read 11 (<1 yr), 44 (1-3), 28 (4-6), 23 (7-10), 20 (>10). These sum to 126, not 150. With these bars, ≤6 years is 83 people, not 49 as the text says (p. 9).
- **Figure 4 (p. 16), seen as image and zoomed.** The full issue taxonomy with counts per type. This is where the fine-grained types live. Several counts differ from the text (Performance 48 vs 45, Database 2.19% vs 2.40%, Performance subcategory types placed differently). Some small labels are hard to read even zoomed. "GC Error 1" sits under Google Cloud, so I think it means Google Cloud, not garbage collection. I am not sure.
- **Table 3 (p. 20).** Cause taxonomy, top 2 types per subcategory. Counts differ slightly from the text in several rows (285 vs 290, 125 vs 130, 13 vs 11, 42 vs 40).
- **Table 4 (p. 24).** Solution taxonomy, top 2 types per subcategory. "Fix Source Code of Issues" 791 of 1,936 tells us the biggest "solution" is "they fixed the code" with no detail.
- **Table 5 (p. 26).** Survey percentages per category on 5-point scales; mean on 1-5. The Organizational Issue row (18.67, 64.00, 8.67, 6.00, 2.67, mean 3.90) is exactly the same as the Security row. Table 6 gives Organizational a mean of 3.52 (p. 27). So the Table 5 row is very likely a copy error.
- **Table 6 (p. 27), seen as image.** Likert sparklines, mean, p-value and "effect size" (mean difference) for ≤6 vs >6 years. 35 tests with no multiple-testing correction. At alpha 0.05 you expect about 1.75 false positives by chance (35 x 0.05). They got 4 (or 5 with Documentation). So the "significant" differences are close to noise level. Means differ a little from Table 5 (Technical Debt 3.89 vs 3.93).
- **Figure 5 (p. 30), seen as image.** Issue x cause grid with solution symbols and counts. It is the paper's main link between issue, cause and fix. It is descriptive counts only; no test that the links are stronger than chance. Small counts in most cells (1-10), so per-cell patterns are fragile.
- **Table 7 (p. 33).** Generic advice per category.
- **Table 8 (p. 34).** Research agenda: problem, how to study it, what to produce. Not evaluated.
- **Table 9 (p. 40).** Comparison with 13 related studies.

## Key findings to cite (with page numbers)

- 2,641 issues from 15 OSS microservices systems, 15 interviews, 150 survey answers from 42 countries (p. 1).
- Issue taxonomy: 19 categories, 54 subcategories, 402 types (p. 2, p. 15).
- Technical Debt 25.46%, CI/CD 11.60%, Exception Handling 8.45% of 2,698 issues (p. 15).
- Performance issues: 45 of 2,698 (1.67%) in text (p. 15), 48 in Figures 4 and 5 (p. 16, p. 30).
- Storage 2.00%, Networking 1.51%, Database 2.40%, Service Execution and Communication 8.11% (p. 11-15).
- Causes: General Programming Error 37.93%, Missing Features and Artifacts 17.02%, Invalid Configuration and Communication 16.85%, Insufficient Resources 4.10% (p. 17-20).
- Solutions: Fix Artifacts 54.54% (p. 21); most developers "did not explicitly mention any solution" (p. 21).
- 63.33% of survey respondents face performance issues often or very often (17.33% + 46.00%, Table 5, p. 26).
- "Observability is often reduced to data collection, while objective measures of observability quality and reliable diagnosis pipelines are missing" (Table 8, p. 34).

## Quotable sentences

> "we define issues in this study as errors, faults, failures, and bugs that occur in a microservices system and consequently impact its quality and functionality" (p. 1)

> "frequency in our dataset captures what is most visible and repeatedly discussed in OSS issue trackers, while some low-frequency issue categories may still have high impact when they occur" (p. 28)

> "Local debugging is therefore insufficient because it rarely captures end-to-end execution context across microservices and heterogeneous runtime environments." (p. 33)

> "Network-induced faults manifest as application errors, while diagnostic practices lack repeatable models to distinguish network causes from service-level causes." (Table 8, p. 34)

> "Performance regressions arise from cross-service interactions and runtime effects, yet attribution remains local and incomplete, delaying remediation." (Table 8, p. 34)

> "Observability is often reduced to data collection, while objective measures of observability quality and reliable diagnosis pipelines are missing." (Table 8, p. 34)

> "Monitoring highly distributed systems like microservices systems through traditional monitoring tools is a challenging experience because these tools only focus on a specific component or the overall operational health of the system" (P14, p. 13)

## Methodology weaknesses and things glossed over

- **Selection bias toward dev-time issues.** GitHub issue trackers of frameworks and tools collect build, CI and code problems. Production runtime incidents (slowdowns, saturation) rarely become closed GitHub issues with a clear cause. So the low performance share (1.67%) reflects the data source more than reality. The survey (63% face performance issues often) contradicts it, and the paper does not discuss this gap.
- **Sample is mostly tools, not apps.** Spinnaker (4,595 issues), Cortex, Jaeger, Goa, Moleculer are platforms or frameworks (Table 1, p. 5). The share of issues per project in the 2,641 sample is not given, so one project (likely Spinnaker) may dominate.
- **One coder.** The first author did screening, initial coding, interview coding and extraction (p. 5-7, p. 37). No inter-rater agreement is reported. The round-2 filter from 5,115 to 2,641 has no stated rule (p. 5).
- **Survey checks categories only and is leading.** Likert questions cover 19 + 8 + 8 categories, not the 402 types (p. 9). Respondents were shown the taxonomy before answering (p. 36). "Validation" here means "people did not disagree".
- **Inconsistent numbers across the paper.** Solution types: 171 (p. 6), 177 (p. 1, p. 3, p. 24), 196 (p. 21). New interview cause types: 20 (p. 3) vs 21 (p. 7). Performance 45 vs 48. Manage Storage 136 vs 82. Percentages change between Section 3 and Section 4 (TD 25.46% vs 25.59%, Security 7.89% vs 7.99%, Build 7.78% vs 7.87%). Top-3 total "764" is wrong (p. 28). Typecasting paragraph says "networking" (p. 32). Table 5 Organizational row duplicates Security. Experience groups (49/101) do not match Figure 3(b). Documentation p = 0.02 not flagged. Ref duplicates. These do not change the big picture, but they lower trust in fine-grained counts.
- **Statistics are weak.** No multiple-testing correction for 35 tests. "Effect size" is a raw mean difference on an ordinal scale. The ≤6 vs ≥6 split overlaps at 6 (p. 9).
- **"Cause" is shallow.** Causes are developer mistakes as written in the thread. There is no runtime evidence (no logs, traces, metrics) behind any cause label. "Fix Source Code of Issues" (791) means the cause and fix are unknown in practice.
- **Mapping (Figure 5) is descriptive.** No test of association; most cells have small counts.
- **No time range, no severity or impact.** Frequency is the only measure of importance. A rare outage and a typo count the same.
- **Self-claimed novelty.** They say no prior study did issues, causes and solutions (p. 37), but do not compare with Zhou et al. TSE 2021 fault study (cited as [15] only in the intro).

## Open questions the paper leaves

- How often do runtime performance problems actually occur in production microservices, versus how often they get filed on GitHub? Our work cannot measure frequency; it uses injected faults. Not answerable by us.
- For the issue types that are runtime (connection refused, service discovery failure, lack of main memory, slow query, long wait, high CPU), what is the root mechanism under the developer-level cause? Partly yes: our blueprints give mechanism, signal and decision rule from kernel traces for many of these (memory pressure, slow DB, connection churn, DNS delay, CPU caps).
- Can "network causes" be separated from "service-level causes" with a repeatable model (their Table 8 row, p. 34)? Yes, directly: our D_network vs E_dependency vs F_code blueprints and the wrong-blueprint experiment test exactly this separation.
- Can diagnosis pipelines be evaluated with standard protocols and controlled fault scenarios (p. 34-35)? Yes: our frozen dev/test protocol, held-out test set and 1079 labelled runs are such a protocol.
- What is the inter-rater reliability of their taxonomy? Not answerable by us.

## How we can use it

- **Related-work sentence (draft):** "Empirical studies of microservice issues mine issue trackers and classify issues, causes and fixes (Waseem et al., 2023). In their 2,641 GitHub issues, runtime performance problems are only 1.67% and causes are recorded as developer mistakes such as wrong configuration values. Such taxonomies say what goes wrong but not how to diagnose it. Our blueprints instead encode the diagnosis procedure, from kernel-trace signals to a root-cause verdict."
- **Second draft sentence (threats or motivation):** "Issue-tracker studies under-count runtime problems: in Waseem et al. (2023), performance is 1.67% of mined issues, yet 63% of the 150 surveyed practitioners report facing performance issues often or very often."
- **Method to borrow:** The three-level taxonomy layout (category, subcategory, type, with counts) is a clean way to present our 79 problems in 8 families. Their issue x cause x solution grid (Figure 5) is a possible layout for a "problem family x signal x blueprint" table. Do not borrow their statistics.
- **Compare with our results (coverage map).** Which of their issue and cause types match our problem families:

| Our family | Matching types in Waseem et al. (Fig. 4, Table 3) | Coverage |
|---|---|---|
| A_cpu_sched (cpu caps, cpuset, noisy neighbor, spin loop, rt_hog, priority inversion) | High CPU Usage 3 (Performance > Resource Utilisation, p. 16) | Barely present. No scheduling, quota or contention types |
| B_memory (mem caps, anomaly_mem, gc_pause, swap_thrash, page cache) | Lack of Main Memory 22, Memory Leak 3, Heap out of Memory 1, Buffer Size 5, Cache Issue 6 (Storage, p. 16); cause Limited Memory for Process Execution 66 (p. 20); fix Allocate Storage 77 (p. 24) | Present, the best-matched family. No GC pause, swap or page-cache types |
| C_disk_fs (disk_full, fsync_storm, io_stall, inode_full, slow_device) | Disk Space Issue 1, Storage Backend Failure 5, Backup Storage 3 (p. 16) | Barely present. No I/O latency types |
| D_network (latency, loss, bandwidth, MTU, nagle, DNS, port exhaustion, listen overflow) | Networking 41: LocalHost 8, IP Address 6, Port Mapping 2, Wrong Port 1, DNS and URL Error 2, Network Timeout 1, Firewall and Proxy 2; Connection Refused 11, HTTP/gRPC Connection Error 29/21 (p. 16) | Partly. Matches our wrong_dns, bad_port, dns_delay at the symptom level. Network degradation (latency, reorder, bandwidth, MTU, nagle) and kernel socket limits do not appear |
| E_dependency (slow_db, slow_query, conn pool, retry_storm, queue_backlog, crash_loop, rate_limit, db locks) | Slow Query 4, Long Wait 10, Front End Service Hangs 3 (Performance); SQL Transient Connection Failure 6, Catalogue-DB cannot be Accessed 1 (Database); Timeout Exception 7; Rate Limiting Error 1; Circuit Breaker 1; Kafka/RabbitMQ issues; causes Transient Failure 21, Service Registry Error 24 (p. 16, p. 20) | Partly, at symptom level. No retry storm, pool exhaustion, queue backlog or DB lock types |
| F_code (locks, deadlock, event loop block, N+1, chatty calls, regex, large payload, leaks) | Data Race 1 (Code Debt); Continuous Call 1; Large Message Size 1-2, Large File 1; Inconsistent Payloads 5 (p. 16); cause Long Message Chain 36 is a code smell, not a runtime chain (p. 20) | Very thin. No lock contention, deadlock, thread or fd leak types |
| G_security (port scan, brute force, syn flood, exfiltration, unexpected exec) | Security 213 is about auth headers, credentials, certificates (p. 12). Large Attack Surface 4, Data Exposed 1 (p. 16) | Name overlap only. Their security issues are functional config bugs, not attacks |
| H_kernel_host (fd/pid limits, fork storm, zombies, compound) | Kubernetes POD Failure 4, Immediate Crash 1, Service Crash (p. 16) | Barely present |

- **What they have that we do not cover:** Technical Debt, CI/CD, Build, Compilation, Typecasting, Documentation, GUI, Update and Installation, Testing, most Configuration-file errors, Authentication/Authorization, Organizational. Together these are roughly 80% of their issues. Our scope is runtime performance and resource RCA, so this is by design; we should say so plainly.
- **Rough size of the overlap:** the categories that hold runtime problems (Performance 48, Storage 54, Networking 41, Service Execution and Communication 219, Database 65) sum to 427 of 2,698, about 15.8%, and even inside these many types are config or functional bugs. The strict performance slice is 1.67%.
- **Weakness or reviewer comment of ours it helps fix:** PLAN.md has no reviewer ids yet (draft). Likely use: answer a "are your 79 problems representative of real microservice issues?" comment. Pair it with Gunawi et al. (2016) and Zhou et al. (TSE 2021), which come from incidents and industry, not GitHub threads.
- **Threat a reviewer could raise against us from this paper:** "Real microservice issues are dominated by code, config and CI/CD bugs; your kernel-trace blueprints address a 2% slice." Answer: (1) issue trackers under-sample runtime incidents, as the paper itself admits (p. 28) and its own survey shows (63% face performance issues often); (2) Invalid Configuration (16.85% of causes) often shows up at runtime as our symptoms (wrong DNS, wrong port, resource caps), and we have blueprints for those; (3) our scope claim is runtime performance RCA, not all issues.
- **Expert knowledge encoding:** this paper does not encode diagnosis knowledge. Its "solutions" are change categories (fix, add, modify), and 54.54% are "fix artifacts" with no detail. No SOPs, runbooks or skills. Its agenda asks for "validated fault-containment playbooks" (p. 34) and "explainable root-cause localization" (p. 34), which is what blueprints are.
- **Data and evaluation:** text of GitHub issues only. No metrics, logs, app traces or kernel traces. No baselines, no held-out data, no repeats. Not comparable to our evaluation.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Sock Shop link: "Microservices-demo" (287 issues, Table 1, p. 5) is very likely Sock Shop, because Figure 4 lists "Catalogue-DB cannot be Accessed" (p. 16) and catalogue-db is a Sock Shop service. If true, we can say our test app's own issue history was part of this study. The paper gives no URL, so this needs checking.
- Their research agenda asks for cross-layer evidence (logs, traces, configs) (p. 35), controlled fault injection and workload-controlled performance analysis (p. 35), "explainable root-cause localization", "controlled fault scenarios" and "standardized evaluation protocols" (p. 34), and models that tell network causes from service-level causes (p. 34). Our dataset (labelled fault runs with kernel traces) and our frozen evaluation protocol are a direct response to these items.
- The Monitoring category (89 issues, 3.29%) has "Distributed Tracing Error" 43 and "Observability Issue" (p. 16), and an interviewee says traditional tools see only one component (p. 13). This supports the motivation that app-level tracing alone is fragile and partial. It does not mention kernel tracing at all.
- No kernel tracing, no LLM, no agent in this paper.

## To verify

- Year and venue: is there a published JSS version? If so, update the citation, the counts and the page numbers. This note is based on arXiv v5 (19 Feb 2026).
- Whether "Microservices-demo" in Table 1 is Sock Shop (microservices-demo/microservices-demo) or Google's Online Boutique (GoogleCloudPlatform/microservices-demo). Check the Zenodo dataset (doi 10.5281/zenodo.16922422). The catalogue-db type points to Sock Shop.
- Per-project share of the 2,641 sampled issues (in the Zenodo "Selected Issues (Round 2)" sheet, p. 5).
- The fine-grained Performance subcategory counts: text (p. 15) and Figure 4 (p. 16) disagree; use Figure 4 only after checking the dataset.
- "GC Error 1" in Figure 4: Google Cloud or garbage collection? It sits in the Google Cloud box, so most likely Google Cloud.
- The DOI field is empty on purpose; arXiv DOI not printed in the PDF.

## Terms

- Mixed-methods study: a study that combines more than one kind of data, here mined issues, interviews and a survey.
- Thematic analysis: a manual method where researchers read text, tag pieces with codes, and group codes into themes or categories.
- Taxonomy (category, subcategory, type): a tree that sorts items into groups; here three levels from broad to specific.
- GHTorrent: a public dump of GitHub metadata that researchers query to find projects.
- Technical debt: shortcuts in code or design that help now but make later changes harder.
- CI/CD: continuous integration and delivery; the automated pipeline that builds, tests and deploys code.
- Likert scale: a survey answer scale with ordered choices, such as "never" to "very often".
- Mann-Whitney U test (Wilcoxon rank-sum test): a test that checks if two groups give different ranked answers, without assuming a normal distribution.
- Multiple-testing correction: an adjustment that stops many separate tests from producing "significant" results by chance.
- Inter-rater agreement: a number (such as Cohen's kappa) that shows how often two people label the same item the same way.
- Data saturation: the point in interviews where new interviews stop adding new ideas.
- Service discovery: the mechanism that lets one service find the network address of another.
- Circuit breaker: a pattern that stops calls to a failing service for a while to avoid cascading failures.
- MTTR (mean time to recovery): the average time to restore service after a failure.
