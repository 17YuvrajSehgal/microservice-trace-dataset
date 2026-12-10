# Understanding Real-World Timeout Problems in Cloud Server Systems (Dai et al., 2018)

## Citation

- **APA:** Dai, T., He, J., Gu, X., & Lu, S. (2018). Understanding real-world timeout problems in cloud server systems. *{venue not printed in the PDF, to verify}*.
- **In-text:** (Dai et al., 2018)
- **PDF:** `research-docs/papers/blueprint-references/3 connection-pool-exhaustion (conn_pool_exhaustion)/Understanding Real-World Timeout Problems in Cloud Server Systems.pdf`
- **Version:** Author copy, 11 pages, two-column IEEE style. The PDF has no venue, no page range and no DOI. The year 2018 comes from the PDF creation date (12 April 2018) and the newest references, not from a printed line. I believe it is the IEEE IC2E 2018 conference paper, but that is not printed, so it must be checked. Page numbers here are the PDF's own page numbers (1 to 11); the published proceedings pages will differ.
- **Relation to P-026:** This is the short conference-style version (11 pages, 156 bugs, no detection tool). The 28-page paper with a similar title (P-026) is read separately and is most likely the longer journal extension. I could not confirm this from this PDF alone, since this PDF does not mention any extended version.
- **Cite key:** dai2018timeout

```bibtex
@inproceedings{dai2018timeout,
  author    = {Ting Dai and Jingzhu He and Xiaohui Gu and Shan Lu},
  title     = {Understanding Real-World Timeout Problems in Cloud Server Systems},
  booktitle = {},
  year      = {2018},
  pages     = {},
  doi       = {}
}
```
To verify: booktitle (likely IEEE IC2E 2018), pages, DOI, and year as published.

## Why it matters for our paper (2-4 lines)

It is the main empirical source for "timeout bugs are common, serious and hard to see in logs". 60% of the bugs print no error message and 12% print a misleading one (p. 9-10). This motivates diagnosing from kernel traces instead of logs. It also gives the mechanism background for our connection-pool-exhaustion blueprint: missing or too-long timeouts on connections make callers block forever, and retries pile up threads and connections. Use in intro (motivation), related work, and the blueprint's "mechanism" and "limits" text.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical bug study (characteristic study) |
| Data source | Apache JIRA bug reports and their patches (p. 2) |
| Scope (country, system, domain) | 11 open-source cloud server systems: Cassandra, Flume, Hadoop Common, MapReduce, Yarn, HDFS, HBase, Phoenix, Qpid, Spark, Zookeeper (p. 2, Table I) |
| Period | Not stated (no date range for the bugs) |
| Sample size (N, unit) | 156 timeout bugs (p. 2). But the pie charts use smaller bases (137, 141, 139), see weaknesses |
| Main method | Keyword search "timeout" + manual reading and classification of each bug and patch (p. 2) |
| Evaluation (metric, baseline) | None. Percentages per category; no tool, no baseline |
| Main finding (one line, with number) | 47% misused timeout value + 31% missing timeout = about 78-81% of root causes; 60% of bugs print no error message (p. 3, p. 9, p. 10) |

## Section-by-section notes

### Abstract
- Study of timeout problems in 11 cloud server systems (p. 1).
- Three questions: root causes, impact, how they are diagnosed or misdiagnosed (p. 1).
- Root causes: misused timeout, missing timeout, improper handling, unnecessary timeout, clock drifting (p. 1).
- 60% of bugs give no error message, 12% give misleading messages (p. 1).

### I. Introduction
- A timeout lets component C1 stop waiting for C2 if C2 fails or a message is lost, then retry or skip (p. 1).
- Motivation example from industry: the 2015 Amazon DynamoDB outage, five hours long. The metadata server was overloaded, requests timed out, storage servers kept retrying, which made a cascading failure (p. 1). This is a retry-storm story; it is close to how a connection pool gets drained.
- **Motivating example HDFS-6166** (p. 1-2, Fig. 1-2): the Balancer's socket read timeout to DataNode 1 was 1 minute (`READ_TIMEOUT = 60*1000`). Moving a block can take longer than 1 minute. So the Balancer times out and re-sends the same request again and again. DataNode 1 starts more and more moving threads and finally reports "thread quota exceeded" (Fig. 1, p. 1). The error message points at threads, not at the timeout (p. 2). Patch: a separate timeout of 20 minutes (p. 1-2).
  - Meaning for us: a too-short timeout plus retry creates **resource exhaustion on the callee side** (threads here, could be connections). The visible symptom (quota exceeded) is far from the root cause (timeout value). This is exactly the pattern a connection-pool blueprint must explain.
  - The authors themselves say 20 minutes "may not be ideal for other network conditions" (p. 2). Fixed timeouts are fragile.
- Contributions: 156 bugs, 11 systems, three aspects (p. 2).
- Headline numbers: misused 47%, missing 31% (p. 2); impact 40% unavailability, 33% job failure, 26% performance degradation, 2% data loss (p. 2); 60% no error message, 12% misleading (p. 2).

### II. Methodology
- **A. Target systems** (p. 2): key-value stores, streaming, big data, resource manager, file system, DB engine, messaging, coordination. Written in Java, C/C++, Python, Scala (p. 2). In practice almost all examples are Java.
- **B. Bug collection** (p. 2): Apache JIRA; issue type Bug / Improvement / New Feature; status RESOLVED / CLOSED / PATCH AVAILABLE; keyword "timeout". They manually removed about 5000 "will not fix", "duplicated", "not a problem" cases (p. 2). Table I: per-system counts from 4 (Yarn, Spark) to 28 (HBase); total 156 (p. 2).
- **C. Categories** (p. 3):
  - Root causes: (1) misused timeout value, with six subtypes: misconfigured, ignored, incorrectly reused, inconsistent, stale, improper scope; (2) missing timeout, for network or for synchronization; (3) unnecessary timeout; (4) improper handling: insufficient retries, excessive retries, incorrect retry, incomplete abort, incorrect abort; (5) clock drifting.
  - Impact: unavailability, job failure, performance degradation, data loss.
  - Diagnosability is judged only by log messages: correct, none, wrong (p. 3). The reason given: "developers still heavily rely on log messages to debug" (p. 3).

### III. Root Cause Analysis
- Overall (Fig. 3, p. 3): misused 47%, missing 31%, improper handling 12%, unnecessary 5%, clock drift 5%.
- **A. Misused timeout value, 65 bugs** (p. 3-5).
  - Misconfigured, 38 bugs (p. 3). HBase-13647: client operation timeout defaulted to `Integer.MAX_VALUE`; when the server fails the client hangs for about 24 days; patched to 20 minutes because HDFS needs about 10 minutes to recover (p. 4, Fig. 4). HBase-3273: Zookeeper session timeout 1 minute, but a long GC pause over 1 minute expires all sessions; raised to 3 minutes (p. 4).
  - Ignored, 10 bugs (p. 4). HDFS-4646: the configured RPC timeout is not passed in; a hard-coded 0 is passed, so the timeout does not work (p. 4, Fig. 5). In Java sockets 0 means "wait forever".
  - Incorrectly reused, 8 bugs (p. 4). HBase-16556: one `rpcTimeout` used for get, delete and existsAll; too long for get, too short for delete (p. 4, Fig. 6).
  - Inconsistent, 4 bugs (p. 5). Hadoop-11488: `fs.s3a.connection.timeout` is 5000 in the XML and 50000 in the Constants class (p. 5).
  - Stale, 3 bugs (p. 5). Zookeeper-593: client keeps an old session timeout after the server changes it (p. 5).
  - Improper scope, 2 bugs (p. 5). HDFS-10223: timeout set after `peerSend` already used the system-wide TCP timeout, which is "usually several hours long" (p. 5, Fig. 7).
  - Sum 38+10+8+4+3+2 = 65, consistent.
  - Observation: lack of testing of timeout configs, poor understanding; too small fails, too large degrades performance (p. 5).
- **B. Missing timeout, 42 bugs** (p. 5-6).
  - Network, 26 bugs: socket connect/read/write, RPC, HTTP (p. 5). Zookeeper-2224: `new Socket(host, port)` connects with no timeout; under congestion the connect packets are dropped and the app hangs forever (p. 5-6, Fig. 8).
  - Synchronization, 16 bugs: file system and thread sync (p. 6). HBase-13971: `CountDownLatch.await()` with no timeout blocks the RegionServer forever; the patch adds `await(maxWaitForSeqId, ms)` and throws an IOException (p. 6, Fig. 9).
  - Observation: these cause hang or crash and usually give no timeout-related error message (p. 5-6).
- **C. Improper handling, 16 bugs** (p. 6-7).
  - Insufficient retries, 8 (p. 6): HBase-3295 (deleting a large table needs 10x retries), HDFS-4404 (no retry on file creation during failover).
  - Excessive retries, 3 (p. 6). MapReduce-5616: 45 retries x 20 s = 900 s (15 minutes) before the client learns the job failed; patched to 3 retries (p. 7).
  - Incorrect retry: Cassandra-6427, at-most-once update should not be retried (p. 7).
  - Incomplete abort: Cassandra-7392, overloaded server drops queued queries but still finishes in-process ones, lowering throughput (p. 7).
  - Incorrect abort: Spark-18529, an AssertionError kills the whole Spark system instead of a timeout exception (p. 7).
  - Counts for the last three subtypes are not given. 8 + 3 = 11, so 5 bugs are spread over them without numbers.
- **D. Unnecessary timeout, 7 bugs** (p. 7). Flume-2307: `tryLock` with timeout on a read lock makes rollback fail, transactions stay in limbo, logs fill the disk; fix uses a plain blocking `lock()` (p. 7, Fig. 11). Hadoop-491: idle streaming jobs are killed by a timer and recreated at high cost (p. 7).
- **E. Clock drifting, 7 bugs** (p. 7-8). HDFS-4307: `System.currentTimeMillis` jumps when ntpd adjusts the clock. Forward jump: all sockets expire at once. Backward jump: elapsed time is small or negative, sockets stay in the cache too long, system slows (p. 7-8). Fix direction implied: use a monotonic clock.

### IV. Timeout Bug Impact
- Fig. 12 (p. 8): 39.72% unavailability, 32.62% job failure, 25.53% performance degradation, 2.13% data loss.
- **A. Unavailability, 56 bugs** (p. 8). HDFS-4858: DataNode has no timeout on its connection to the secondary NameNode. The secondary reboots abruptly, no TCP reset is sent, so the DataNode never knows and hangs on heartbeats; the whole HDFS is unavailable. Patch: 1-minute timeout (p. 8, Fig. 13). HDFS-3180: no timeout between WebHDFS and HDFS; under congestion WebHDFS is unavailable to all remote clients (p. 8). MapReduce-3186: ApplicationMaster hangs when ResourceManager restarts (p. 8).
- **B. Application failure, 46 bugs** (p. 8). MapReduce-6263: 10-second kill wait too short for big jobs; AM killed by force (p. 8).
- **C. Performance degradation, 36 bugs** (p. 8-9). MapReduce-5616 again (15-minute wait). Yarn-3238: two levels of retry (caller retries, and `ipc.Client` retries 45 times inside) multiply the wait and delay failover (p. 9).
- **D. Data loss, 3 bugs** (p. 9). Spark-8958: idle executors removed by timeout lose their cached blocks; patch sets the timeout to infinity (p. 9).

### V. Timeout Bug Diagnosability
- Fig. 15 (p. 9): 59.71% no error message, 28.78% correct message, 11.51% wrong message.
- Only 40 of the bugs report a correct message (p. 9).
- No message, 83 bugs, often from missing timeout or clock drift (p. 9). Cassandra-2532: write timeout not caught or logged; client never knows the write failed (p. 9-10, Fig. 16). HDFS-8311: socket read with no timeout, client waits forever, no message (p. 10).
- Wrong message, 16 bugs (p. 10). Cassandra-3651: truncate timeout thrown as `UnavailableException` (p. 10, Fig. 17). MapReduce-709: health-check script timeout raised as IOException (p. 10).

### VI. Related Work
- General distributed-system bug studies: Gunawi et al. (3000 issues), Huang et al. (4000 Hadoop issues) found timeout bugs exist but did not study them in depth (p. 10).
- Specific bug-type studies: misconfiguration, data corruption, performance bugs, distributed concurrency (TaxDC) (p. 10).
- Diagnosis tools: X-ray, **Fournier and Dagenais (kernel-level events to analyze blocking)**, PerfCompass, PerfScope (p. 10). The authors claim their earlier study [22] (server hang diagnosis) shows existing tools "cannot effectively detect or diagnose performance anomalies caused by timeout bugs" (p. 10). This claim is not shown in this paper.
- Concurrency-bug tools focus on races, atomicity, order, deadlock; timeouts are an "under-studied" root cause (p. 10).

### VII. Conclusion
- 81% caused by misused or missing timeout (p. 10). Note: 47% + 31% = 78% in the text; the pie gives 47.45 + 30.66 = 78.1%. The 81% does not match their own figure.
- 71% produce no or misleading messages (p. 10). 60 + 12 = 72 in the text, 59.71 + 11.51 = 71.2 in the pie. Close enough.
- Future work: build timeout bug detection and diagnosis tools (p. 10). (These became later tools by the same group, e.g. the longer P-026 version; not stated in this PDF.)

### VIII. Acknowledgements and References
- NSF grants CNS1513942 and CNS1149445 (p. 10). 35 references (p. 10-11). Reference [26] PerfCompass has no venue printed.

## Tables and figures explained

- **Table I (p. 2), bugs per system.** HBase 28, HDFS 26, Qpid 20, Cassandra 17, Hadoop Common 15, MapReduce 15, Flume 13, Zookeeper 8, Phoenix 6, Yarn 4, Spark 4. Sum = 156. Meaning: the sample is dominated by the Hadoop/HBase family (Common + MR + Yarn + HDFS + HBase + Phoenix = 94 of 156, about 60%). Results describe Java big-data stacks more than cloud services in general.
- **Fig. 1-2 (p. 1), HDFS-6166.** Sequence diagram: request 1, timeout, request 2, then "thread quota exceeded" at DataNode 1. Meaning: a retry after a client-side timeout does not cancel the server-side work. Work doubles up until a resource limit is hit.
- **Fig. 3 (p. 3), root causes pie.** 47.45% misused, 30.66% missing, 11.68% improper handling, 5.11% unnecessary, 5.11% clock drift. These exact percentages equal 65/137, 42/137, 16/137, 7/137, 7/137. So the pie is computed over **137** bugs, not 156. 19 bugs are not in any root-cause category and the paper does not say why.
- **Fig. 12 (p. 8), impact pie.** 39.72 / 32.62 / 25.53 / 2.13%. These equal 56/141, 46/141, 36/141, 3/141. Base is **141**, not 156. Meaning: about 40% of classified timeout bugs make (part of) a system unavailable. Performance degradation (the type our blueprints mostly target) is about one in four.
- **Fig. 15 (p. 9), diagnosability pie.** 59.71 / 28.78 / 11.51%. These equal 83/139, 40/139, 16/139. Base is **139**. Meaning: for 7 in 10 bugs, the logs do not lead you to the cause. This is the strongest number for "logs are not enough".
- **Code figures (Fig. 2, 4-11, 13, 14, 16, 17).** Patches. They show that the fixes are tiny (one constant, one extra argument), while finding them is hard. Fig. 8 (missing socket connect timeout) and Fig. 9 (missing `await` timeout) are the two textbook "blocks forever" shapes.

## Key findings to cite (with page numbers)

- 156 timeout bugs from 11 cloud server systems, from Apache JIRA (p. 2).
- Misused timeout value is the top root cause, 47%; missing timeout is 31% (p. 2, p. 3).
- 38 bugs are misconfigured timeout values, the largest subcategory (p. 3).
- 26 bugs miss a timeout on network communication (socket, RPC, HTTP); 16 miss one on synchronization (p. 5-6).
- 40% cause system unavailability, 33% job failure, 26% performance degradation, 2% data loss (p. 2, p. 8).
- 60% produce no error message, 12% a misleading one; only 40 bugs give a correct message (p. 2, p. 9).
- A client timeout of `Integer.MAX_VALUE` let an HBase client hang about 24 days (p. 4).
- 45 retries x 20 s made a client wait 15 minutes before seeing a failure (p. 7, p. 9).
- The default system-wide TCP timeout is "usually several hours long" (p. 5).

## Quotable sentences

> "60% of the bugs do not produce any error messages and 12% bugs produce misleading error messages, which makes it difficult to diagnose those timeout bugs." (p. 1)

> "Too small timeout values can cause system or application to fail while too large timeout values can cause performance degradation." (p. 5)

> "Missing timeout checking can cause system hang or crash, which often does not produce any timeout related error messages." (p. 5)

> "Because developers still heavily rely on log messages to debug, diagnosability of timeout bugs depends on whether correct and relevant log messages are produced" (p. 3)

> "existing solutions cannot effectively detect or diagnose performance anomalies caused by timeout bugs." (p. 10)

## Methodology weaknesses and things glossed over

- **Denominators do not match N = 156.** Text says "65 out of 156", "56 out of 156", "83 out of 156", but the pie percentages are over 137, 141 and 139 bugs. Percentages in the text are rounded from these smaller bases. So "47% of 156" is really 65/137. If you divide by 156 instead, misused is 41.7%, no-message is 53.2%. The paper never explains the missing bugs. When we cite numbers, cite them as "of classified bugs".
- **"81%" in the conclusion** does not match 47% + 31% = 78% (p. 10 vs p. 3).
- **Improper handling counts incomplete.** 16 bugs, but only 8 + 3 are given; the other three subtypes have no counts (p. 6-7).
- **Keyword sampling bias.** Only bugs that contain the word "timeout" are included (p. 2). Bugs with no error message and no timeout wording (the hardest kind) are likely missed. This also biases the diagnosability result in an unknown direction.
- **Single coder, no agreement measure.** No statement of how many people classified bugs, and no inter-rater agreement.
- **Diagnosability judged only by log messages.** They do not test whether metrics, traces or kernel events would reveal the cause. "Hard to diagnose" really means "hard from logs".
- **Root cause and impact are single labels.** A bug can hang and then fail a job; the paper puts each bug in one impact bucket without saying how ties were broken.
- **No reproduction.** Nothing is run. No traces, no timing data; all mechanisms come from JIRA text and patches.
- **Sample skew.** Mostly Java, mostly Hadoop/HBase; no microservices, no HTTP service meshes, no connection pools named explicitly.
- **No time range** for the bugs, so we cannot tell if old bugs dominate.
- **Claim about existing tools** (p. 10) rests on their own earlier paper [22] and is not shown here.

## Open questions the paper leaves

- Can timeout bugs be detected from runtime behaviour instead of logs? Our work can partly answer this: kernel traces show blocked syscalls, retry periods and thread/connection growth even when logs are silent.
- How often does a timeout bug show up as resource exhaustion (threads, connections, sockets) rather than a hang? Not counted. Our connection-pool runs could give a concrete case.
- What is a "right" timeout value for a given workload? The paper says it is hard and leaves it open (p. 2, p. 5).
- How do multi-level retries (Yarn-3238) interact with pools in microservices (client library retries + service mesh retries)? Not studied.
- Are the categories the same in microservice systems (Sock Shop, Train Ticket) as in Hadoop-family systems? Our dataset could check a few of them.

## How we can use it

- **Related-work sentence (draft):** "Timeout misuse is a frequent cause of failures in cloud systems; in a study of 156 timeout bugs from 11 open-source systems, most root causes were misused or missing timeouts, and about 70% of the bugs produced no error message or a misleading one (Dai et al., 2018). This makes log-based diagnosis weak for this class and motivates looking at what the kernel sees: threads blocked in network waits and repeated retries."
- **Method to borrow:** Their root-cause taxonomy (misused value / missing / improper handling / unnecessary / clock drift) as the "possible root causes" list in the connection-pool-exhaustion blueprint, and as a checklist for the blueprint's "limits" (which variants the tool cannot tell apart).
- **Compare with our results:** They show logs fail in about 70% of cases. We can report, for our conn_pool_exhaustion runs, whether app logs say anything, and whether the kernel-trace tool still gives the right verdict. That is a direct contrast.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "why not just read the logs?". This paper is a citable answer. A reviewer may also ask whether our injected faults are realistic: this paper shows "too long / missing timeout + retries exhaust a resource" (HDFS-6166, DynamoDB) is a real-world pattern. PLAN.md ids: to fill by main agent.
- **Threat a reviewer could raise from it:** Real timeout bugs come from code and config (wrong constant, missing argument). Kernel traces can show the symptom (blocking, retries) but cannot point to the exact line or config key. Our blueprint's root cause should be phrased at the level the kernel can support ("callers block waiting for a free connection; the pool is saturated"), not "timeout X is misconfigured", unless config is also read.

### Mechanism reference for blueprint "connection-pool-exhaustion"

The paper never says "connection pool". It gives the mechanisms that lead there:
1. **Missing or huge timeout on a connection** (Zookeeper-2224, HDFS-8311, HBase-13647 with `MAX_VALUE`, HDFS-4646 with 0). A borrowed connection, or the thread holding it, waits forever when the peer is slow or gone. It is never returned, so the pool drains.
2. **Too-short timeout + retry** (HDFS-6166, DynamoDB). The caller gives up and retries, but the old work is still running. Work and resource use multiply until a limit (threads, connections) is hit. The error then names the limit, not the timeout.
3. **Excessive or nested retries** (MapReduce-5616, Yarn-3238). Each caller holds its slot for retries x timeout (15 minutes in the example), so queued callers wait.
4. **Half-dead peer without TCP reset** (HDFS-4858). The socket looks open, so the connection is never freed.
5. **Clock jump** (HDFS-4307). Cached sockets expire all at once (forward) or stay too long (backward).

**Kernel events and signals a blueprint should check** (my mapping, not in the paper; the paper uses no traces):
- **Long blocking waits in network syscalls**: `syscall_entry_connect`, `recvfrom`/`read`/`poll`/`epoll_wait` with no matching exit for a long time, or exit duration close to a fixed value (the timeout). A cluster of durations at one value = a timeout firing; durations that never end = missing timeout.
- **Threads waiting on the pool**: many threads in `sched_switch` with prev_state S on `futex` (`syscall_entry_futex` FUTEX_WAIT, often with a timeout argument) while few threads do socket I/O. This is the "waiting to borrow a connection" signature in Java pools (HikariCP, etc. use park/futex).
- **Retry periodicity**: repeated `connect` / `sendto` from the same thread at a fixed interval (timeout x retry); count retries per request. `hrtimer_expire_entry` / `timer_expire` bursts at the same period support this.
- **Resource growth**: rising number of open sockets (`socket`/`connect` without `close`), thread creation (`sched_process_fork`, `clone`) during the fault, as in "thread quota exceeded". Also `accept` backlog on the callee.
- **Network-level evidence**: `tcp_retransmit_skb`, `tcp_probe`, `inet_sock_set_state` (connections stuck in SYN_SENT or ESTABLISHED with no traffic; no RST/FIN for a dead peer). Not all are in every LTTng profile; check our kernel_profile.sh.
- **Low CPU with high latency**: CPU on the caller stays low while latency rises. This separates pool exhaustion (waiting) from CPU saturation.
- **Clock**: only if suspecting clock drift; LTTng's monotonic timestamps avoid this, but app-level wall-clock jumps would need `clock_settime` / `adjtimex` syscalls.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link on modality: the paper shows that logs miss about 70% of timeout bugs (p. 9-10). Kernel traces record blocking, retries and resource growth whether or not the app logs anything. This supports our choice of kernel traces as the main evidence.
- The related work cites Fournier and Dagenais (kernel-level events to analyze blocking, p. 10). That is the LTTng lineage our tools come from. The authors mention it but do not use it.
- No agent, no expert-knowledge encoding (no SOPs or runbooks). The taxonomy is the only reusable "knowledge"; we encode it as a blueprint procedure with a tool verdict, which the paper does not do.
- No evaluation of any diagnosis method, so there is nothing to compare accuracy with.

## To verify

- Venue (likely IEEE IC2E 2018), page range, DOI, publication year as printed in proceedings.
- Whether P-026 (28 pages) is the journal extension of this paper and whether its numbers (N, percentages) differ.
- Why the pies use 137 / 141 / 139 bugs instead of 156.
- Counts for incorrect retry, incomplete abort, incorrect abort (only 5 bugs total left for them).

## Terms

- Timeout: a time limit after which a waiting caller stops waiting and does something else (retry, abort, report).
- Timeout bug: a defect where a timeout is missing, has a wrong value, or is handled wrongly, causing hangs, failures or slowdowns.
- Misused timeout value: a timeout exists but has a wrong, ignored, reused, inconsistent, stale, or wrongly placed value.
- Missing timeout: code waits on a network call or lock with no time limit, so it can wait forever.
- Retry storm: many clients re-send failed requests at once, adding load to an already slow server and making it worse.
- Cascading failure: a failure in one component spreads to the ones that depend on it.
- Clock drifting: clocks on different hosts, or one clock after an adjustment, disagree, so elapsed-time math is wrong.
- Monotonic clock: a clock that only moves forward and is not changed by NTP or admins, safe for measuring timeouts.
- At-most-once semantics: an operation must not run twice, so it must not be blindly retried.
- TCP reset (RST): a packet that tells the other side a connection is closed; if it is never sent, the other side may think the connection is still alive.
- CountDownLatch.await: a Java call that blocks a thread until other threads signal it; without a timeout it can block forever.
- Connection pool: a fixed set of reusable connections; callers borrow one and must give it back, or later callers wait.
- Apache JIRA: the public bug tracker used by Apache projects.
