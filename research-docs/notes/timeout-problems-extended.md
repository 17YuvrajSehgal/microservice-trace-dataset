# Understanding Real-World Timeout Problems in Cloud Server Systems (talk slides, P-026)

**Read this first.** This PDF is **not** an extended paper. It is a 28-page **slide deck** (the conference talk) for the study whose full paper is P-018. P-018 is the 11-page paper; this file is shorter in content, not longer. Every number here also comes from the same 156-bug study. Cite P-018, not these slides. Use the slides only to check what the authors chose to stress.

## Citation

- **APA:** Dai, T., He, J., Gu, X., & Lu, S. (n.d.). *Understanding real-world timeout problems in cloud server systems* [Presentation slides]. NC State University; University of Chicago. (Venue and year are not printed on the slides. To verify.)
- **In-text:** (Dai et al., n.d.) — better: cite the full paper P-018 instead.
- **PDF:** `research-docs/papers/blueprint-references/5 dependency-outage-retry-storm (dependency_outage)/Understanding Real-World Timeout.pdf`
- **Version:** talk slides, not a paper. No venue, year, DOI or page range printed. The PDF metadata title is "ic2e18_slides_tingdai_v3", which hints at IC2E 2018, but that is not printed on any slide. Slide numbers are used as page numbers below (slide N = PDF page N).
- **Cite key:** dai2018timeoutslides

```bibtex
@misc{dai2018timeoutslides,
  author       = {Ting Dai and Jingzhu He and Xiaohui (Helen) Gu and Shan Lu},
  title        = {Understanding Real-World Timeout Problems in Cloud Server Systems},
  howpublished = {Presentation slides},
  year         = {},
  note         = {Venue and year not printed on the slides; metadata suggests IC2E 2018. To verify. Full paper is P-018.}
}
```

## Why it matters for our paper (2–4 lines)

It is a mechanism reference for blueprint 15 `dependency_outage` (and the retry-storm idea). It says, from 156 real bugs, that timeouts are often missing or wrong, that bad retries turn one slow or dead node into an outage, and that 71% of timeout bugs give no or wrong error messages (p. 24, p. 28). That last point supports our choice to diagnose from kernel traces instead of logs. Use it in the intro or related work, through the full paper P-018.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical bug study (talk slides) |
| Data source | Apache JIRA bug reports (p. 7) |
| Scope (country, system, domain) | 11 open-source cloud server systems: Cassandra, Flume, Hadoop Common, Hadoop MapReduce, Hadoop Yarn, HDFS, HBase, Phoenix, Qpid, Spark, ZooKeeper (p. 7) |
| Period | Not stated on the slides |
| Sample size (N, unit) | 156 timeout bugs (p. 7) |
| Main method | Manual classification by root cause, impact, diagnosability (p. 8) |
| Evaluation (metric, baseline) | None; descriptive percentages only |
| Main finding (one line, with number) | Misused timeout value (47%) and missing timeout checking (31%) dominate; 71% of bugs give no or misleading error messages (p. 9, p. 28) |

## Section-by-section notes

### Title slide (p. 1)
Authors Ting Dai, Jingzhu He, Xiaohui (Helen) Gu (NC State University) and Shan Lu (University of Chicago). No venue or date.

### Real-world timeout problems (p. 2)
Motivating incident: Amazon DynamoDB "was down for 5 hours" (p. 2). The figure: storage servers time out, send request 1, 2, 3 to a metadata server; a "Bug" label and "No proper limit of retry"; the metadata server is "Overloaded". This is exactly a retry storm: timeouts cause retries, retries overload the server, which causes more timeouts. Only a link to the AWS post is given; no detail.

### A motivating example, HDFS-6166 (p. 3–4)
The HDFS Balancer sends job requests to DataNode 1, which moves data blocks to DataNode 2. The Balancer timeout is 1 min. Moving the block takes longer, so the Balancer times out and re-sends. DataNode 1 then hits a "Thread quota exceeded error" (p. 3). Label: "Misconfigured timeout value". The patch raised the timeout from 1 min to 20 min (p. 4). Meaning: a too-short timeout plus resend fills the callee's worker threads. Same shape as a retry storm, but the trigger is a slow callee, not a dead one.

### What are timeout bugs / why prevalent (p. 5–6)
Definition: "Timeout bugs happen when the server applications lack proper configuration and handling of the timeout events" (p. 5). Reasons: systems are complex, and timeout is a common way to handle failures in distributed systems (p. 6).

### Methodology (p. 7–8)
156 bugs from Apache JIRA in 11 systems (p. 7). Per system: Cassandra 17, Flume 13, Hadoop Common 15, Hadoop MapReduce 15, Hadoop Yarn 4, HDFS 26, HBase 28, Phoenix 6, Qpid 20, Spark 4, ZooKeeper 8; total 156 (p. 7, sums correctly). Three axes: root cause, impact, diagnosability (p. 8). The slides do not say how bugs were searched (keywords), who labelled them, or how disagreements were settled.

### Root cause (p. 9–21)
Pie chart (p. 9): misused timeout value 47%, missing timeout checking 31%, improper handling 12%, unnecessary timeout 5%, clock drifting 5%.

- **Misused timeout value, 65 bugs** (p. 10): misconfigured 38, ignored 10, incorrectly reused 8, inconsistent 4, stale 3, improper scope 2.
  - Example HBase-8581 (p. 11): for the meta table, the client uses the default `Integer.Max` ms and ignores a configured 1 ms. "The configured timeout value is ignored."
  - Observation (p. 12): these bugs happen when timeout settings are not tested and developers do not understand the system's timeout mechanism. "Setting proper timeout value is challenging."
- **Missing timeout checking, 42 bugs** (p. 13): network communication 26, synchronization 16.
  - ZooKeeper-2224 (p. 14): `new Socket(host, port)` then `connect(address)` with no timeout; the client hangs if the peer does not answer.
  - HBase-13971 (p. 15): `seqNumAssignedLatch.await()` with no timeout; if `countDown()` never comes, the RegionServer blocks forever.
  - Observation (p. 16): missing timeouts happen "when developers do not consider the system's failover mechanisms."
- **Improper timeout handling, 16 bugs** (p. 17): insufficient/missing retries 8, excessive retries 3, incorrect retry 2, incomplete abort 2, incorrect abort 1.
  - Hadoop-3831 (p. 18): DFSClient reads from DataNode 1, which times out after 8 min; the client should try other DataNodes but the job fails.
  - Observation (p. 19): developers must understand the trade-off between abort and retry, and each scheme's impact.
- **Unnecessary timeout protection, 7 bugs** (p. 20): retry-on-timeout used on operations that need continuous or at-most-once execution.
- **Clock drifting, 7 bugs** (p. 21): clocks out of sync, elapsed time miscalculated, wrong timer value.

Note: only 3 bugs are "excessive retries" (p. 17). So the retry-storm case is rare in this sample; most bugs are missing or wrong timeouts.

### Impact (p. 22–23)
Pie chart (p. 22): system unavailability 40%, job failure 33%, plus a 26% slice and a 2% slice that have **no legend label** on the slide. I looked at the rendered slide; the legend only names two categories. The other two must be read from P-018.
Example HDFS-4858 (p. 23): after a power outage the Secondary NameNode reboots; DataNodes keep sending, get TCP RST, and "DataNodes miss timeout. HDFS becomes unavailable."

### Diagnosability (p. 24–25)
Pie chart (p. 24): no error message 60%, correct error message 29%, wrong error message 12%. "Only 29% timeout bugs report the correct error messages."
Example Cassandra-3651 (p. 25): the coordinator catches `TimeoutException` from replicas and throws `UnavailableException` to the client. The client sees "unavailable", not "timeout", so the log points to the wrong cause.

### Future work (p. 26)
An "enhanced timeout detection tool" with feature extraction and a semi-supervised machine-learning scheme. No detail.

### State of the art (p. 27)
General bug studies (Gunawi et al. SoCC'14; Huang et al. SoCC'15) found timeout bugs are common. Specific studies cover misconfiguration, data corruption, performance, concurrency (Yin et al. SOSP'11; Wang et al. IC2E'15). Performance-bug diagnosis (Dean et al. SoCC'14): "Existing tools cannot detect/diagnose performance anomalies caused by timeout bugs [ICAC'15]". Concurrency bug detection/fix (Jin et al. OSDI'12, PLDI'12); they say missing, misused and unnecessary timeouts are under-studied concurrency root causes.

### Conclusion (p. 28)
156 bugs, 11 systems; "81% timeout bugs are caused by either misused timeout values or missing timeout checking"; serious impact; "71% bugs producing no error message or misleading error messages."

## Tables and figures explained

- **System table (p. 7).** Bug counts per system. HBase (28), HDFS (26) and Qpid (20) give 74 of 156, about 47%. So the results lean on a few Java storage and messaging systems. Spark and Yarn have only 4 each.
- **Root-cause pie (p. 9).** The percentages do **not** match 156. Counts on p. 10, 13, 17, 20, 21 are 65 + 42 + 16 + 7 + 7 = 137, not 156. 65/137 = 47%, 42/137 = 31%, 16/137 = 12%, 7/137 = 5%. So the pie uses 137 bugs as the base, and 19 bugs are not in any root-cause class on the slides. The slides do not explain this.
- **"81%" (p. 28) vs pie (p. 9).** 47% + 31% = 78%, not 81%. With base 156 it is 107/156 = 69%. Neither gives 81%. Check P-018 for the true number before citing.
- **Impact pie (p. 22).** 40% unavailability and 33% job failure. So at least 73% of these bugs hurt availability or job completion, not only speed. Two slices (26%, 2%) are unlabeled on the slide.
- **Diagnosability pie (p. 24).** 60% no message + 12% wrong message = 72% (the slide's 71% is a rounding difference). In plain terms: in about 7 of 10 timeout bugs, logs either say nothing or point the wrong way. Base N not stated (156 or 137 is unclear).
- **Example diagrams (p. 2, 3, 4, 11, 14, 15, 18, 23, 25).** All viewed as images. They show one call path each; useful as mechanism pictures, not as data.

## Key findings to cite (with page numbers)

- 156 timeout bugs from 11 cloud server systems in Apache JIRA (p. 7).
- Misused timeout value 47%, missing timeout checking 31% (p. 9).
- Missing timeout checking: 26 for network communication, 16 for synchronization (p. 13).
- Improper handling: 8 insufficient/missing retries, 3 excessive retries (p. 17).
- Impact: system unavailability 40%, job failure 33% (p. 22).
- Only 29% of timeout bugs give the correct error message; 60% give none, 12% a wrong one (p. 24).
- Prefer citing these from P-018, which has the full text.

## Quotable sentences

> "Timeout bugs happen when the server applications lack proper configuration and handling of the timeout events." (p. 5)

> "Missing timeout bugs often occur when developers do not consider the system's failover mechanisms." (p. 16)

> "Only 29 % timeout bugs report the correct error messages." (p. 24)

> "Existing tools cannot detect/diagnose performance anomalies caused by timeout bugs [ICAC'15]." (p. 27)

## Methodology weaknesses and things glossed over

- Slides, not a paper. No search query, no inclusion rules, no labelling process, no inter-rater agreement. Read P-018 for these.
- Root-cause counts add to 137, not 156 (p. 9–21). 19 bugs are missing from the breakdown with no word on why.
- "81%" in the conclusion (p. 28) does not match the pie (78%) or the counts (69% of 156). An inconsistency a reader would catch.
- Impact pie has two unlabeled slices (p. 22).
- Sample is only Java, Apache, JIRA-reported bugs. Fixed bugs with a report are over-counted; silent production timeouts are not seen. Microservices over HTTP/gRPC (our setting) are not in the sample.
- Only 3 "excessive retries" bugs (p. 17). The DynamoDB retry storm (p. 2) is a strong story but not typical of the data.
- No performance measurement at all. "Impact" is a label from the bug report, not a measured latency or throughput.

## Open questions the paper leaves

- What do timeout bugs look like at the kernel level (blocked threads, socket waits, futex waits)? — Yes, our kernel traces can show this for injected outages.
- Can timeout bugs be detected without error messages? — Yes; our blueprint 15 uses scheduling silence and caller wait time, no logs.
- How common are retry storms in microservices, compared with these big-data systems? — Partly; we inject outages but do not sample real bugs.
- The future-work tool (p. 26) is not described here. — Check later work by the same authors (to verify).

## How we can use it

- **Related-work sentence (draft):** Dai et al. studied 156 real timeout bugs in 11 cloud systems and found that most come from missing or misused timeouts, and that about 71% of them produce no or misleading error messages, so logs alone are a weak signal for these problems (Dai et al., P-018).
- **Method to borrow:** their root-cause taxonomy (misused value, missing check, improper handling, unnecessary timeout, clock drift) as the "Problems that look similar" list in blueprint 15 and the retry-storm blueprint. Their split of missing timeouts into "network" vs "synchronization" maps to two kernel signals: blocked in socket calls vs blocked in futex.
- **Signals a blueprint should check (implied by the mechanisms here):**
  - Callee silence or stall: the dependency's threads stop being scheduled (dead/paused) or stay blocked. Our `ns_silence.py` + `freeze_moment.py` cover the dead/paused case.
  - Caller wait time: callers sleep long in network syscalls (`connect`, `recvfrom`, `poll`/`epoll_wait`) or futex waits with no wakeup. Missing timeout = waits as long as the outage; misused timeout = waits end at a fixed value. Our `sched_budget.py` measures caller sleep.
  - Timeout boundary regularity: many caller waits ending at the same duration (e.g. 1 min in HDFS-6166, p. 3) point to a configured timeout. Look at syscall latency histograms for a sharp peak.
  - Retry fan-out: repeated `connect`/`sendto` to the same peer after each timeout, and a rising rate of new connections or requests from callers during the outage (p. 2, p. 17). A retry storm shows the request rate to the dependency going **up** while useful work goes down.
  - Callee overload from retries: thread count or run-queue growth at the callee, "thread quota exceeded"-type saturation (p. 3). This tells a retry storm (callee busy) from a plain outage (callee silent).
  - Connection errors: TCP RST / `ECONNREFUSED` / `ETIMEDOUT` returns after a restart (p. 23). Check syscall return values.
  - Do not trust the log message: per p. 24–25 the log may say "unavailable" when the cause is a timeout. The blueprint should not rely on the error text.
- **Compare with our results:** they measure nothing at run time. We can show the kernel signature of an outage and its timeouts, which their study (and the ICAC'15 claim on p. 27) says tools could not diagnose.
- **Weakness or reviewer comment of ours it helps fix:** supports "why kernel traces and not logs" (71% no or wrong message). No PLAN.md ids checked here (to verify which apply).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Real link, but indirect. The study works on bug reports and code, not traces. Two links matter. First, it gives a reason to look below the logs: most timeout bugs do not log the right thing (p. 24). Second, its mechanisms (blocked socket connect, latch `await` with no timeout, retry overload) each leave kernel-visible marks (long blocked syscalls, futex waits, rising connect rate). Those are what our blueprint 15 and a retry-storm blueprint should check. It encodes expert knowledge only as a taxonomy and per-class "observations", not as a procedure; our blueprints turn this kind of knowledge into a tool with a verdict.

## Is this an extended version of P-018?

No. P-018 is an 11-page full paper (LaTeX, created 2018-04-12 per PDF metadata). P-026 is the 28-slide talk deck of the same study (PowerPoint export, metadata title "ic2e18_slides_tingdai_v3"). It has fewer details, not more. It adds nothing new except the example diagrams. Cite P-018.

## To verify

- Venue and year of the talk (metadata hints IC2E 2018; not printed).
- Why root-cause counts sum to 137, not 156; check P-018.
- The true "81%" figure and its base; check P-018.
- The two unlabeled impact slices (26%, 2%); check P-018.
- Base N for the diagnosability pie.
- Which PLAN.md reviewer ids this helps with.

## Terms

- Timeout bug: a bug where a program has no timeout, a wrong timeout value, or handles a timeout badly.
- Retry storm: callers re-send requests after timeouts so fast that the extra load keeps the server overloaded.
- Misconfigured timeout value: a timeout set too short or too long for the real work time.
- Missing timeout checking: a network call or wait that can block forever because no time limit is set.
- Latch await: a thread waits until another thread signals it; with no timeout it waits forever if the signal never comes.
- At-most-once semantics: an operation that must not run twice, so retrying it after a timeout is wrong.
- Clock drift: two machines' clocks slowly disagree, so time differences computed across them are wrong.
- Apache JIRA: the public bug tracker used by Apache open-source projects.
- TCP RST: a network packet that says "this connection is reset", sent e.g. by a host that rebooted.
