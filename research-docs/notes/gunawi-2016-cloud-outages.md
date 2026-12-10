# Why Does the Cloud Stop Computing? Lessons from Hundreds of Service Outages (Cloud Outage Study, COS)

## Citation

- **APA:** Gunawi, H. S., Hao, M., Suminto, R. O., Laksono, A., Satria, A. D., Adityatama, J., & Eliazar, K. J. (2016). Why does the cloud stop computing? Lessons from hundreds of service outages. In *SoCC '16* (Santa Clara, CA, USA, October 05-07, 2016). ACM. https://doi.org/10.1145/2987550.2987583
- **In-text:** (Gunawi et al., 2016)
- **PDF:** `research-docs/papers/blueprint-references/2 network-path-degradation (anomaly_net, svc_net)/Why Does the Cloud Stop Computing.pdf`
- **Version:** Published conference paper (ACM SoCC '16, copyright block on p. 1). The PDF is the ACM version with an ISBN and DOI, so page numbers 1-16 are the PDF's own numbering. The proceedings page range is not printed in the PDF.
- **Cite key:** gunawi2016cloudoutages

First author and year confirmed from p. 1: Haryadi S. Gunawi, SoCC '16, 2016.

```bibtex
@inproceedings{gunawi2016cloudoutages,
  author    = {Haryadi S. Gunawi and Mingzhe Hao and Riza O. Suminto and Agung Laksono and Anang D. Satria and Jeffry Adityatama and Kurnia J. Eliazar},
  title     = {Why Does the Cloud Stop Computing? Lessons from Hundreds of Service Outages},
  booktitle = {SoCC '16},
  year      = {2016},
  pages     = {},
  doi       = {10.1145/2987550.2987583},
  isbn      = {978-1-4503-4525-5}
}
```

## Why it matters for our paper (2-4 lines)

It is the standard empirical reference that NETWORK is one of the top three outage root causes (15% of outages with a known cause, p. 6-7). That backs up the claim that our network family (D_network) and our dependency, load, retry and config families stand for real failures, not made-up ones. Use it in the intro or motivation ("which problem families matter") and in the blueprint "mechanism" sections as an outside source for mechanisms like grey partial failures, retry storms and cascading timeouts. It has no tracing, no diagnosis method and no evaluation. It is a taxonomy and motivation paper only.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical study (outage characterisation from public reports) |
| Data source | 1247 public headline news articles and provider post-mortem reports, found with Google/Bing queries (p. 1-2) |
| Scope (country, system, domain) | 32 popular Internet and cloud services in 9 categories: chat, e-commerce, email, game, PaaS/IaaS, SaaS, social, storage, video (Table 1, p. 2) |
| Period | January 2009 to December 2015 (7 years) (p. 2) |
| Sample size (N, unit) | 597 unplanned outages; 3249 metadata tags; 242 outages with a known root cause (597 minus 355 UNKNOWN) (p. 2-3, Table 3 p. 6) |
| Main method | Manual tagging of each outage with root cause (13 classes plus UNKNOWN), impact (6), fix procedure (8 plus UNKNOWN), downtime; each outage reviewed by at least four authors (p. 2-3) |
| Evaluation (metric, baseline) | None in the ML sense. Descriptive counts, CDFs, box plots. Compared qualitatively to prior failure studies (Table 5, p. 12) |
| Main finding (one line, with number) | Among known causes, UPGRADE (16%), NETWORK (15%) and BUGS (15%) lead; outages persist because the recovery chain (detect, fail over, working backup) is imperfect, not because redundancy is missing (p. 2, p. 5-6) |

## Section-by-section notes

### Abstract

Cloud outage study (COS) of 32 services. 1247 news and post-mortem reports describe 597 unplanned outages from 2009-2015. They analyse duration, root causes, impacts and fixes, and ask why outages still happen with pervasive redundancy (p. 1).

### 1. Introduction

- Outages cost money, reputation and users. Services built on other services (SaaS on IaaS) spread one outage to many (p. 1).
- Prior studies are either focused on one component (servers, VMs, network, storage, bugs, jobs) or on a few systems. None paints the wide picture across tens of services (p. 1).
- Questions: how often and how long do outages happen, how many services miss 99% or 99.9% uptime, do mature services fail less, what are the common root causes (p. 1).
- Key enabler: providers are now public and must publish post-mortems, often hundreds to thousands of words long (p. 2).
- Definition (p. 2): a "service outage" is unavailability of full or partial features that hits all or many users and is reported publicly. So the sample is defined by what gets reported.
- 13 root causes, 6 impacts, 8 fix procedures (Table 2). 69% of outages have downtime info. Data released as COSDB (p. 2).
- Main thesis (p. 2): no single point of failure (No-SPOF) needs more than redundancy. It needs a perfect recovery chain: complete failure detection, flawless failover code, and working backups. Many outages come from a flaw in one of these steps.

### 1.1 Cloud Outage Study (COS)

Restates the dataset (p. 2). Covered above.

### 2. Methodology

- Query "serviceName outage month year" for every month 2009-2015, first 30 hits read; 1247 unique links, 597 outages (p. 2).
- For each outage, 1 to 12 sources read (2 on average) because facts are scattered across articles (p. 2).
- Tagging is manual. Each outage reviewed several times by at least four authors (p. 3). No inter-rater agreement number is given.
- Conservative tagging rule: "due to a configuration problem" gets only CONFIG, not BUGS or HUMAN. They "do not speculate" (p. 3). This makes counts lower bounds per class.
- Impacts: FULLOUTAGE, OPFAIL (essential operations like login, payment, search fail), PERFORMANCE (late deliveries leading to loss of productivity), LOSS, STALE, SECURITY. Non-essential feature failures are excluded (p. 3).
- Uptime is computed from total reported downtime per year and "could be different from other standards" (p. 3).
- Services are anonymised (CH2 etc.) for numbers. Disclaimers: popular services get more headlines and are more transparent, so do not compare services (p. 3).
- The paper's style is qualitative summary rather than statistics (p. 3).

### 3. Availability

All values are "minimum" values because not all outages are public (p. 3).

**3.1 Annual outage count.** Almost 50% of services had at least 3 outages per year on average. In their worst year almost half had at least 4, and 25% had at least 8 (p. 4). SC4 has 23 outages per year, mostly from its own press releases (Figure 1 caption, p. 4). This shows directly that transparency, not reliability, drives the counts.

**3.2 Annual downtime/uptime.** 99% uptime means at most 88 hours down a year; 99.9% means 8.8 hours. On average, 2 services (6%) miss 99% and 25 services (78%) miss 99.9%. In their worst year, 10 services (31%) miss 99% and 27 (84%) miss 99.9% (p. 4). Five nines (about 5 minutes a year) is "still far to reach" (p. 4). Note: the text says "on average across the six years" (p. 4) while the study covers seven years; small inconsistency.

**3.3 Outage and service maturity.** Figure 3 buckets outage counts and downtime by service age and year. Outages happen at any age. Young services have few reported outages, which the authors themselves explain by less public attention (p. 4). Example cells: 24 outages from 9-year-old services in 2014; 267 hours of downtime from 17-year-old services in 2014 (p. 4).

### 4. Where is the SPOF?

The central qualitative result. The hidden single point of failure is the recovery chain (p. 5).

**4.1 Incomplete failure/anomaly detection.** Failover code sits idle if the failure is not detected. Examples: memory leaks that crashed the whole system, load spikes of authentication requests that were not monitored (read/write was monitored), expiring certificates, "grey partial" hardware failures, corrupt configurations (p. 5). Software is also a SPOF: upgrades tested offline cause new anomalies in the full ecosystem that go undetected (p. 5).

**4.2 Failover that fails.** Failover fails to mitigate config errors, start backup generators, switch to a backup network switch or backup system, or migrate data (p. 5). Recovery code can work "as it should" but create a positive feedback loop of traffic, a "recovery storm" (p. 5). "Failover cold cache": a datacenter failover sent a load spike to the backend database because caches at the new site were cold (p. 5).

**4.3 Backups that also fail.** Simultaneous failures of primary and backup (power, network, storage, server). Multiple diverse failures can coincide, for example an external network failure plus an intermittent server, or a fibre cut plus a storage failure (p. 5). They call this MPOF (multiple points of failure). Cascading bugs: the same software logic runs on all redundant nodes, so one trigger crashes all of them. Examples: same memory leak on many data servers that all talk to a dead server; same timeout bug "that cannot address slow responses" crashing many supernodes (p. 6).

**4.4 Prolonged downtime.** After recovery, a stampede of reconnecting clients can cause another outage (p. 6).

### 5. Root Causes (overview, Table 3)

- 355 of 597 outages have UNKNOWN root cause (p. 6). So only about 40% have a known cause (also stated on p. 11).
- Among known causes: UPGRADE 54 (16%), NETWORK 52 (15%), BUGS 51 (15%), CONFIG 34 (10%), LOAD 31 (9%), CROSS 28 (8%), POWER 21 (6%), SECURITY 17 (5%), HUMAN 14 (4%), STORAGE 13 (4%), SERVER 11 (3%), NATDIS 9 (3%), HARDWARE 5 (1%) (Table 3, p. 6).
- The percentages are over tags, not outages. The counts add up to 340 tags over about 242 outages, because one outage can have several causes. So "NETWORK is 15%" means 15% of root-cause tags; NETWORK appears in roughly 52/242 = about 21% of outages with a known cause. The paper does not say this clearly (my own arithmetic from Table 3).
- By service: NETWORK hits 21 of 32 services, the widest spread of any class (Table 3, p. 6).
- By year: every cause appears almost every year (p. 6).
- By duration (Figure 4, p. 6-7): medians range from 1.5 to 24 hours; minimums 5 minutes to 1 hour; almost every cause has a max over 50 hours. NATDIS and POWER have the longest downtimes; HUMAN and BUGS can be long via cascading failures (p. 6).
- Cross-relation: outages often have multiple causes. Azure 2014: UPGRADE + CONFIG + HUMAN + BUGS. Amazon 2011 EBS: CONFIG + LOAD from a re-mirroring storm (p. 6-7). Top pairs in Table 4 (p. 7).

### 5.1 Upgrade

UPGRADE = hardware upgrades or software updates during maintenance; 16% (p. 7). Upgrades of power substations, authentication, DNS, URL shortener, firmware, SDN control cluster, database capacity (p. 7). UPGRADE & BUGS: new code behaves differently "in widespread use than it had during testing" (p. 7). Bugs in upgrade scripts (re-installed live machines). Automation moves human errors into the automation (p. 7). UPGRADE & NETWORK (13 cases): DNS and SDN controller updates (p. 7). The authors say the large ecosystem is hard to reproduce in research (p. 7).

### 5.2 Networking Failure (most relevant to our D_network family)

- NETWORK = 15% of outages (with known cause) (p. 7).
- Sources: broken hardware (dead core switches); a "grey partial failure" of a network device that needed forensic investigation (p. 7).
- Redundancy fails: core and secondary switches died together; redundant paths failed at once (p. 8).
- Access misconfiguration, failed upgrades (edge network, SDN control cluster, other equipment), software bugs: DNS issues, traffic control bugs, routing loops, corrupt port data from Open vSwitch, memory allocation bugs in device firmware (p. 8).
- External networks outside the service's control (p. 8).
- What is missing: no per-mechanism breakdown (latency vs loss vs partition vs DNS), no counts per sub-type, no symptoms or signals. The section is under one page.

### 5.3 Bugs

- Tagged only when the report says "bug" or "software error"; 15%, likely an underestimate (p. 8).
- Data races, buggy config scripts, leap-day bug, database bugs causing staleness, OS bug deleting files, login and SSL bugs (p. 8).
- Memory leaks still occur: one exposed only under heavy load, a memory overflow from backlogged threads, an allocation error (p. 8).
- Buggy recovery code: recovery that cannot handle slow replies and crashes (p. 8).
- BUGS & LOAD: network control bug caused wrong traffic shift; geo-replication bug overloaded a datacenter (p. 8).
- Bugs in monitoring itself: a monitoring bug missed a memory leak case; a DNS parser did not check malformed input (p. 8).

### 5.4 Misconfiguration

- CONFIG = 10% (p. 8). Config can be corrupted by bugs or failed upgrades, not only by humans (p. 8).
- "Ecosystem-dependent configuration": a change in one subsystem needs matching changes elsewhere. A valid server config was seen as invalid by all clients, which caused a re-query stampede. Capacity was increased but a network "safety-valve" threshold was not (p. 8).

### 5.5 Traffic Load

LOAD = 9%, from four sources (p. 8):
1. User request spikes on special days (Christmas, New Year, inauguration, World Cup, a celebrity post). Unmonitored request types are dangerous, for example index file accesses and authentication spikes with heavy crypto cost (p. 8).
2. Code upgrades: credential retry storms after an account migration; a request-router upgrade that told the system "stop sending us traffic" (p. 8-9).
3. Misconfiguration: client re-queries overwhelming databases, wrong traffic redirection, auth requests routed to a small server set, disabling CRON causing a spike (p. 9).
4. Flawed recovery ("the cure [can be] worse than the disease"): positive feedback loops. Automated recovery made clients flood the DB, which made them keep retrying; mass VM reboots overloading image storage with timeouts; DoS protection sending traffic to CAPTCHA, which caused more client retries (p. 9). Re-routing from dead servers overloads healthy ones (p. 9).

This section is the closest match to our retry_storm, error_storm and crash_loop families.

### 5.6 Cross-Service Dependencies

CROSS = 8% (p. 9). ISP issues (fibre cut, DNS), lower-layer outages (PaaS takes down SaaS), third-party failures (p. 9). AWS outages rippled to many named services; Azure to Xbox Live and 52 other services (p. 9). Internal: EBS problem brought down EC2 (p. 9). Collocation: one power failure at a Google datacenter dropped Internet traffic by 40% for 5 minutes (p. 9); a failed DNS patch took down Office 365, Messenger, Outlook, Xbox (p. 9).

### 5.7 Power Outages

POWER = 6% (p. 9). Natural disasters, vehicle crashes, failed power maintenance. Second failures in failing over to generators (PLC failed to sync phase) (p. 9).

### 5.8 Security Attacks

SECURITY = 5% (p. 9). DDoS (300 Gbps on Rackspace, 1.2 Tbps on Xbox Live and PSN), worms, botnets (p. 9-10). Pattern-matching defences can shut down good apps too (p. 10).

### 5.9 Human Errors

HUMAN = 4%, lower than rates reported 15 years earlier (p. 10). More than half link to upgrade and config. A single-word error: a config switch enabled for "blob" front-ends while tests were done for "table" front-ends (p. 10). Post-failure manual steps also fail (nodes put back without protection got reformatted) (p. 10).

### 5.10 Storage Failures

STORAGE = 4%, tagged only when the report says "storage" (p. 10). 75% error rates after a failed upgrade, corrupt DB index, 1-hour data loss (p. 10). Two of three replicas lost to two independent failures, so quorum writes failed (p. 10).

### 5.11 Miscellaneous Server and Hardware Failures

SERVER 3% when a report only says "node/server"; HARDWARE 1% when no hardware type is named. Providers usually give no detail (p. 10). (Table 3 lists HARDWARE also under "5.11"; the section numbers in the table have a small typo, p. 6.)

### 5.12 External and Natural Disasters

NATDIS = 3%: lightning, vehicle crash, construction cutting optical cables, undersea fibre cut (p. 10).

### 6. Impacts and Fix Procedures

- Impacts: full outage 59%, essential operation failures 22%, performance glitches 14%, data loss 2%, staleness 1%, security 1% (p. 10).
- Only 24% of outages reveal fix procedures (p. 10). Fixes: add resources 10%, fix hardware 22%, fix software 22%, fix config 7%, restart 4%, restore data 14%, rollback 8%, "nothing" (cross-dependency) 12% (p. 10).
- The authors say they have no space for qualitative discussion of impacts and fixes (p. 10). So Figure 5 is presented without analysis.

### 7. Pros and Cons of COS Methods

- Pros: headline news is "arguably" free of false positives; 69% have downtime; reports are detailed and multi-layer (p. 10-11).
- Cons: incomplete (small, short outages unreported); skewed toward popular, transparent services; only 40% reveal root causes and 24% reveal fixes (p. 11).
- Status dashboards and third-party monitors (downdetector) were tried and rejected: hard to search archives, little root-cause detail, no duration (p. 11).
- Private tickets not used on purpose; they cover only one or few services (p. 11).

### 8. Related Work

Table 5 compares 21 studies (p. 12). COS claims: first to use headline news; largest number of services (32) in multi-layer analysis (Banerjee et al. second with 11); one of few with service downtime (only Zhou et al. otherwise, one service) (p. 11-12). COS is "top-down"; their earlier CBS bug study (3000+ bugs, 6 systems) is "bottom-up" (p. 12). New contributions claimed: availability landscape, hidden SPOF (MPOF, cascading bugs), upgrade ecosystem problems, recovery storms, cross-service dependencies (p. 12).

### 9. Conclusion

Outages continue (first 2016 outage in the first week of January). "Features and failures are racing with each other"; ecosystem complexity has outpaced testing, debugging and verification tools (p. 12).

### 10. Acknowledgments and References (p. 12-16)

NSF grants plus donations from Google, NetApp, Huawei, EMC (p. 12). References 1-120 are news links; 121-161 are papers. Read fully; nothing else of content.

## Tables and figures explained

All figures and tables were viewed as page images (pp. 4, 5, 7, 11) plus text for Tables 1, 2, 3, 5.

- **Table 1 (p. 2):** The 32 services by category. Mix of consumer apps and infrastructure (EC2, EBS, RDS, Azure, App Engine, Rackspace).
- **Table 2 (p. 3):** The tag scheme. Root causes, impacts, fixes, downtime, planned/unplanned, scope. Note the 13 root causes are coarse. NETWORK is one bucket for everything from a dead switch to DNS bugs.
- **Figure 1 (p. 4):** Per-service average annual outage count (a) and downtime (b). Counts mostly 1-7 per year; SC4 off the chart (23). Downtime mostly under 48 h/yr, with a few services near 90 h. Meaning: a typical big service is down several times a year, for tens of hours in total.
- **Figure 2 (p. 4):** CDFs of the Figure 1 values, average vs worst year. The worst-year curve sits well to the right. Meaning: averages hide bad years; 84% of services miss three nines in their worst year (p. 4).
- **Figure 3 (p. 5):** Grid of outage count and downtime by service age and year. Large cells such as 60 outages (8-year-old services, 2009) or 270 h (3-year-old services, 2013) are driven by one or two services. The grid cannot separate maturity from popularity; the authors admit this (p. 4).
- **Table 3 (p. 6):** Root-cause counts, number of services, % among known causes, per-year counts. UPGRADE/NETWORK/BUGS are close (54/52/51), so their order is not meaningful. Percentages are of tags (340 total), not outages.
- **Figure 4 (p. 7):** Box plot of downtime per root cause. Read from the image: NATDIS median about 24 h, POWER about 13 h, BUGS about 5 h; most others (including NETWORK) have medians of a few hours with long whiskers; NETWORK, NATDIS and BUGS have maxima of 264, 264 and 240 h (labels on the plot). Meaning: network outages are usually short but the tail is as bad as any class. Sample sizes per box are not shown, and HARDWARE has only 5 outages.
- **Table 4 (p. 7):** Top root-cause pairs with count 5 or more. BUGS+CONFIG 13, UPGRADE+NETWORK 13, LOAD+CONFIG 12, BUGS+LOAD 11, HUMAN+CONFIG 9, BUGS+HUMAN 8, NETWORK+CONFIG 7, NATDIS+POWER 7, UPGRADE+CONFIG 7, UPGRADE+BUGS 7, UPGRADE+HUMAN 5, UPGRADE+LOAD 5, BUGS+NETWORK 5. Meaning: about one in four NETWORK tags co-occurs with an UPGRADE. Real incidents are often compound. These are raw co-occurrence counts, not a correlation measure, despite the caption "highly-correlated".
- **Figure 5a (p. 11):** Root cause vs impact heat map. NETWORK row: 43 full outage, 7 op-fail, 10 performance, 2 loss. LOAD row: 22 full, 4 op-fail, 15 performance, 1 loss, so LOAD has the highest share of pure performance impact among known causes. BUGS: 19 performance. UNKNOWN: 206/114/48/5/5. Meaning: NETWORK causes mostly hard outages in public reports; performance-type impact (our focus) is most common for LOAD and BUGS. Row sums exceed Table 3 counts (an outage can have several impacts), and the UNKNOWN row sums to 378, not 355; not explained.
- **Figure 5b (p. 11):** Root cause vs fix. NETWORK: 28 unknown fix, 11 fix hardware, 7 fix software, 4 add resources, 3 nothing, 1 fix config, 1 rollback. CROSS: 20 "nothing" (you wait for the other provider). STORAGE: 18 restore data. UPGRADE: 10 rollback. LOAD: 11 add resources. Meaning: fixes follow the cause in expected ways; but most network fixes are unknown.
- **Table 5 (p. 12):** COS vs 20 related studies by number of services, nodes, dataset size and type, years, analysis type. COS is the only "N" (news) dataset and has the most services in the multi-layer group.

## Key findings to cite (with page numbers)

- 597 unplanned outages, 32 services, 1247 reports, 2009-2015 (p. 1-2).
- Root cause known for only about 40% of outages; 355 of 597 are UNKNOWN (p. 6, p. 11).
- Among known causes: UPGRADE 16%, NETWORK 15%, BUGS 15%, CONFIG 10%, LOAD 9%, CROSS 8% (Table 3, p. 6).
- NETWORK root causes affected 21 of the 32 services (Table 3, p. 6).
- Network outages include "grey partial failure" of a device that needed forensic investigation (p. 7) and simultaneous failure of redundant paths (p. 8).
- Median downtime per root cause ranges 1.5 to 24 hours; nearly all causes have maxima over 50 hours (p. 6).
- Impacts: 59% full outages, 22% essential-operation failures, 14% performance glitches (p. 10).
- 78% of services miss 99.9% uptime on average; 84% miss it in their worst year (p. 4).
- Recovery storms / positive feedback loops of retries are a distinct load source (p. 9).
- Only 24% of reports reveal the fix procedure (p. 10).

## Quotable sentences

> "We find that the No-SPOF principle is not merely about redundancies, but also about the perfection of failure recovery chain: complete failure detection, flawless failover code, and working backup components." (p. 2)

> "In one intriguing case, a networking device exhibited an unforeseen 'grey partial failure'; the operators had to perform a forensic investigation to understand how it failed." (p. 7)

> "the same timeout bug that cannot address slow responses caused a large number supernodes crashing" (p. 6)

> "As bugs are hard to eliminate, monitoring and error-checking code must be flawless in detecting anomalies and errors. In reality, bugs also appear in monitoring systems and error-checking code." (p. 8)

> "the complexity of cloud hardware and software ecosystem has outpaced existing testing, debugging, and verification tools." (p. 12)

## Methodology weaknesses and things glossed over

- **60% UNKNOWN.** All root-cause shares rest on 242 of 597 outages. Providers choose what to disclose. Network causes may be over-reported (easy to blame, external) or under-reported. Shares can be biased in unknown ways.
- **Percent of tags, not outages.** Table 3 percentages add to about 100% over 340 tags. This is not stated. Readers (and we) can easily misquote "15% of outages".
- **Selection by publicity.** Outages enter only if reported in news. SC4 alone contributes 23 outages per year because of its press releases (p. 4). Short and partial outages, which match our performance-degradation problems, are the ones most likely missing.
- **No inter-rater agreement.** "Reviewed multiple times by at least four authors" (p. 3) but no kappa or disagreement rate.
- **Search method bias.** First 30 hits per query, from two search engines in 2015-2016. Not reproducible today. Link rot is likely.
- **Coarse classes.** NETWORK covers hardware, config, DNS, SDN, routing loops, external ISP. No sub-classes, no mechanism counts. Performance-level network problems (latency, loss, bandwidth) are not separated at all.
- **Small cells.** HARDWARE has 5 outages, NATDIS 9; box plots and per-year strings are noisy. No confidence intervals anywhere.
- **Downtime from reports.** Uptime is computed from reported durations only (69% of outages) and by their own definition (p. 3). These are lower bounds.
- **Small inconsistencies:** "six years" vs a 7-year span (p. 4); Figure 5 UNKNOWN row sums (378 and 352) do not match 355 in Table 3; section number typo in Table 3 (p. 6). Impacts and fixes get no qualitative analysis (p. 10).
- **Old data.** 2009-2015, before Kubernetes and service meshes were common. The mix of causes in modern microservice stacks may differ.

## Open questions the paper leaves

- What are the fine-grained network mechanisms (latency, loss, partition, DNS, MTU, bandwidth) and how often does each happen? Our D_network family splits these. We cannot give frequencies, but we can show which kernel signals separate them.
- How are "grey partial" failures detected, if forensics was needed? Our network-path-degradation blueprint is a direct attempt to detect partial degradation from kernel traces (retransmits, socket waits). This is a real hook.
- Why was the cause UNKNOWN in 60% of cases: not disclosed, or not diagnosed? Not answerable from public data. Our work speaks only to the "not diagnosed" side.
- How long did diagnosis take, as opposed to total downtime? The paper has no time-to-diagnose data. Our cost and time measurements are per run, not comparable.
- Can recovery-chain flaws (missed detection, failover failure) be found before an outage? Not our scope.

## How we can use it

- **Related-work sentence (draft):** "Public outage reports show that network failures are among the three most common root causes of cloud service outages (15% of known causes, across 21 of 32 services), together with upgrades and software bugs (Gunawi et al., 2016). They also report partial, 'grey' network failures that needed forensic investigation to explain, which is the class of problem our network blueprints target with kernel-level evidence."
- **Second sentence (motivation for retry/dependency families):** "Gunawi et al. (2016) describe recovery storms, where retries and failover traffic create a positive feedback loop, and cross-service dependencies, where one provider's outage spreads to many dependents."
- **Method to borrow:** Their conservative tagging rule ("only add tags based on concrete information", p. 3) is a good model for how our blueprints should state a verdict: only claim the cause the evidence supports. Their multi-tag scheme (Table 4) supports keeping our "compound" problem and allowing more than one cause in scoring.
- **Mapping of their root-cause classes to our problem families** (from `dataset/catalog/problems.csv`):

  | COS class (share among known) | Our families that match | Match quality |
  | --- | --- | --- |
  | NETWORK (15%) | D_network: anomaly_net, svc_net, net_latency, net_reorder, net_bandwidth, mtu_blackhole, dns_delay, dns_delay_jvm, wrong_dns, port_exhaustion | Good on mechanism class. COS DNS bugs, routing loops and partial device failure map to dns_delay / wrong_dns / net_latency / net_reorder. COS gives no sub-type counts. |
  | LOAD (9%), incl. recovery storms | retry_storm, error_storm, crash_loop, queue_backlog, listen_overflow, syn_flood (DDoS side), conn_pool_exhaustion | Good. Retry feedback loops (p. 9) match retry_storm directly. |
  | CROSS (8%) | E_dependency: dependency_outage, slow_db, slow_client, bad_port | Partial. COS is about whole external providers; ours are in-app service dependencies. |
  | BUGS (15%) | F_code: deadlock, lock_contention, code_* families; memory leaks match code_unbounded_cache, anomaly_mem, code_thread_leak, code_fd_leak | Partial. Their bug examples are mostly functional, not performance. Leak under heavy load (p. 8) is a good match. |
  | CONFIG (10%) | svc_cpu_cap, svc_mem_cap, mem_cap, io_cap, pid_limit (wrong limits); bad_port, wrong_dns | Partial. The "capacity raised but safety-valve not adjusted" case (p. 8) is similar to a wrong cgroup limit. |
  | STORAGE (4%) | C_disk_fs: anomaly_disk, disk_full, io_stall, slow_device, fsync_storm | Weak. Their storage failures are data loss and error rates, not slow I/O. |
  | SECURITY (5%) | G_security: syn_flood, login_bruteforce, port_scan, resource_abuse | Partial (DDoS matches syn_flood). |
  | SERVER/HARDWARE (4%) | H_kernel_host, noisy_neighbor, cpu_starvation (loosely) | Weak; providers gave no detail. |
  | UPGRADE (16%), HUMAN (4%), POWER (6%), NATDIS (3%) | None | No match. We do not inject upgrades, operator mistakes or power loss. A reviewer may note the top cause (UPGRADE) is not covered. |

- **Compare with our results:** No numbers to compare; there is no diagnosis evaluation. Only use for motivation and mechanism references.
- **Weakness or reviewer comment of ours it helps fix:** Helps answer "are your injected faults realistic / representative?" for network, load/retry and dependency families. It also exposes a threat: our catalogue has no UPGRADE-type problem, and upgrades are the single largest known cause in this study. We should say so in threats to validity (our faults model the resulting mechanism, for example a latency or retry storm, not the trigger). Also, 14% of COS impacts are performance glitches (p. 10); most public outages are full outages, while our problems are performance degradations, so we should not claim this paper measures the frequency of our exact problems. No PLAN.md ids checked; to map later.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Indirect only. The paper uses no traces, metrics or logs. It uses post-mortem text.
- Real links: (1) "grey partial failure" of a network device needing forensics (p. 7) is the kind of partial degradation that kernel-level network signals (TCP retransmits, socket wait time) can expose; this supports the network-path-degradation blueprint's motivation. (2) "Incomplete failure/anomaly detection" (p. 5) and bugs in monitoring code (p. 8) motivate looking below application monitoring, at the kernel. (3) The post-mortem reports themselves are expert-written diagnoses; they are a possible source for writing blueprint mechanism text, but the paper does not structure them into procedures.
- It does not encode expert knowledge as SOPs or runbooks. Its fix-procedure labels (Figure 5b) are the nearest thing.

## To verify

- Proceedings page range and full booktitle ("Proceedings of the Seventh ACM Symposium on Cloud Computing") are not printed in the PDF. Check ACM DL for DOI 10.1145/2987550.2987583.
- Whether COSDB at http://ucare.cs.uchicago.edu/projects/cbs/ (ref [1], p. 13) is still available.
- Box plot medians in Figure 4 were read by eye from the image (NATDIS about 24 h, POWER about 13 h, BUGS about 5 h); exact values are not given in the text except the 1.5 to 24 h range (p. 6).
- The "percent of tags" reading of Table 3 is my own arithmetic (340 tags); the paper does not state the denominator explicitly beyond "among known root causes".

## Terms

- SPOF (single point of failure): one part whose failure brings down the whole service.
- MPOF (multiple points of failure): two or more failures, same or different kinds, happening at the same time so that backups also fail.
- Recovery chain: the three steps that redundancy depends on: detect the failure, fail over, and have a working backup.
- Failover: switching work from a failed component to a backup component.
- Recovery storm: extra traffic created by recovery actions (retries, re-mirroring, reboots) that overloads the system further, a positive feedback loop.
- Grey partial failure: a component that is neither fully up nor fully down, so it slips past simple health checks.
- Cascading bug: the same bug triggered on all redundant nodes at once because they run the same code.
- Post-mortem report: a document a provider writes after an outage that explains what happened and how it was fixed.
- Uptime "nines": availability as a percentage; 99.9% (three nines) allows about 8.8 hours of downtime per year.
- Failover cold cache: after switching to a new datacenter, empty caches send a sudden load spike to the backend database.
- COSDB: the authors' public database of 597 outages, 1247 links and 3249 tags.
