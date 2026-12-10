# Metastable Failures in Distributed Systems

## Citation

- **APA:** Bronson, N., Aghayev, A., Charapko, A., & Zhu, T. (2021). Metastable failures in distributed systems. In *Workshop on Hot Topics in Operating Systems (HotOS '21)* (pp. 221–227). ACM. https://doi.org/10.1145/3458336.3465286
- **In-text:** (Bronson et al., 2021)
- **PDF:** `research-docs/papers/blueprint-references/5 dependency-outage-retry-storm (dependency_outage)/Metastable Failures in Distributed Systems.pdf`
- **Version:** Published ACM version (HotOS '21, May 31-June 2, 2021, Ann Arbor, MI, USA). Short vision paper, 7 pages. Page numbers below are PDF pages 1-7; the printed proceedings pages are 221-227 (PDF page X = printed page 220+X).
- **Cite key:** bronson2021metastable

```bibtex
@inproceedings{bronson2021metastable,
  author    = {Bronson, Nathan and Aghayev, Abutalib and Charapko, Aleksey and Zhu, Timothy},
  title     = {Metastable Failures in Distributed Systems},
  booktitle = {Workshop on Hot Topics in Operating Systems (HotOS '21)},
  year      = {2021},
  pages     = {221--227},
  publisher = {ACM},
  address   = {New York, NY, USA},
  isbn      = {978-1-4503-8438-4},
  doi       = {10.1145/3458336.3465286}
}
```

## Why it matters for our paper (2–4 lines)

This is the standard reference for "retry storms" and for the idea that the trigger is not the root cause; the feedback loop that keeps the failure going is. It is the mechanism reference for our blueprints 15 (`dependency_outage`) and 61 (`retry_storm`). It gives us the vocabulary (trigger, sustaining effect, work amplification, characteristic metric) and a list of signals a blueprint can check. It is also a source of a reviewer question: is our injected fault really a retry storm, or only an outage that ends when the trigger ends? Used in: background/mechanism of the two blueprints, related work on failure classes, discussion/threats.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Vision / position paper with experience-based case studies (no experiments) |
| Data source | Authors' experience operating hyperscale systems (mainly Facebook; first author formerly at Facebook, p. 1) |
| Scope (country, system, domain) | Large distributed web systems: web app + database, caches, network links |
| Period | "a decade of operating hyperscale distributed systems" (p. 1); no dates per incident |
| Sample size (N, unit) | 4 simplified case studies (§2.1-2.4) plus one extra anecdote (geo-distributed system with >100x amplification, p. 4). No incident counts. |
| Main method | Conceptual framework: three states (stable, vulnerable, metastable) and transitions (Fig. 1); worked numeric examples |
| Evaluation (metric, baseline) | None. Fig. 2 is an idealized model, not a measurement. |
| Main finding (one line, with number) | A trigger can push a system running in the "vulnerable" range into a state where goodput stays near zero after the trigger is gone; in the retry example a 10 s network outage at 280 QPS keeps the DB at 560 QPS (2x amplification) with zero goodput until load drops below 150 QPS (p. 2-3). |

## Section-by-section notes

### Abstract
- Defines metastable failures as a failure pattern that today shows up as "black swan events": rare, severe, easy to explain after the fact, hard to predict (p. 1).
- Contribution: a framework, case studies from years of operation, a survey of ad-hoc fixes for *known* metastable failures. A systematic method against *unknown* ones "remains an open problem" (p. 1).

### 1. Introduction
- These failures happen "even when there are no hardware failures, configuration errors, or software bugs" (p. 1). Outages last "from minutes to hours" (p. 1).
- Paradox: the root cause is often a feature that improves efficiency or reliability (retries, caches) (p. 1).
- Definition: open system with uncontrolled load; a trigger moves the system into a bad state that "persists even when the trigger is removed"; goodput (useful throughput) is "unusably low"; a sustaining effect (often work amplification or lower efficiency) keeps it there (p. 1).
- Explicit exclusion: failures that end when the trigger ends (DoS attack, limplock, livelock) are **not** metastable (p. 1). This matters for us (see weaknesses and connection).
- Exit needs "a strong corrective push", e.g. reboot or big load reduction (p. 1).
- Fig. 1 lifecycle: Stable -> (load rises past an invisible threshold) -> Vulnerable -> (trigger) -> Metastable, with a self-loop "Sustaining Effect"; a thick "Recovery" arrow back to Stable (p. 1).
- The vulnerable state is not overload. A system can sit there for months or years. Many production systems "choose to run in the vulnerable state all the time" because it is more efficient (p. 2).
- The loop can be "contagious": parts not exposed to the trigger also fail (p. 2).
- Key claim for RCA: outages are "initially blamed on the trigger, but the true root cause is the sustaining effect" (p. 2).
- Feedback-loop strength grows with scale, so testing misses them (p. 2).
- Not limited to distributed systems: the lock convoy is an early single-machine example (p. 2).
- Claim of novelty: no prior work names the pattern; SRE folklore [Google SRE book, Maurer "Fail at Scale"] gives failure-specific fixes only (p. 2).

### 2. Metastable Failure Case Studies
- Sustaining effect "is almost always associated with exhaustion of some resource" (p. 2).
- Cases are simplified; none were found ahead of time; some recurred "over months to years" (p. 2).

#### 2.1 Request Retries
- Setup: stateless web app, one DB. DB answers in <100 ms below 300 QPS; above that latency is "an order of magnitude worse". Each user request = one query + one retry if no answer within 1 s (p. 2).
- Story: app at 280 QPS; a 10 s network switch outage; on recovery, lost packets (requests and retries) are retransmitted; the surge overloads the DB; with high latency, clients send 560 QPS (280 x 2 for retries); every query times out, goodput is zero; stays so until load drops or retry policy changes (p. 2).
- Fig. 2: stable below 150 QPS (= DB max 300 / 2, because retries double the work); vulnerable 150-300; trigger at about 280 QPS falls to near-zero goodput (p. 2-3).
- Recovery needs load under 150 QPS "or limiting retries to less than 20 QPS" (p. 3). Meaning: 280 user QPS + 20 retry QPS = 300, exactly DB capacity.
- Failover (routing to healthy replicas) does not amplify by itself but can cascade; with differently sharded replicas a point failure can grow into a total outage (p. 3).

#### 2.2 Look-aside Cache
- Same DB plus memcached-style look-aside cache, 90% hit rate, no retries. Capacity 3,000 QPS, but above 300 QPS the system is vulnerable (p. 3).
- If the cache is lost, DB overloads; the app fills the cache, but its timeouts mean no fills happen; the cache stays empty. Losing a 90% hit-rate cache = "10x query amplification" (p. 3).

#### 2.3 Slow Error Handling
- Here the sustaining effect is lower efficiency per request, not more requests (p. 3).
- Error paths do expensive things: capture stack traces (CPU), DNS lookup of the client name (blocks a thread), write detailed logs to local disk (can block even with buffered I/O), send to central logging (network) (p. 3).
- If the trigger exhausts a resource the error path uses, the error path makes it worse; authors have seen this be self-sustaining. Only immediate fix is reducing load (p. 3).

#### 2.4 Link Imbalance
- Real case [Bronson 2014 Facebook blog]: cache servers to DB servers over aggregated links; each TCP connection hashed to one cable by 4-tuple (p. 3).
- Failure: all traffic moves to a single congested link, massive packet loss (p. 3).
- Mechanism: bursts of cache misses go in parallel over many pooled connections; the ones on the congested link finish last; the pool uses MRU (most recently used first), so the slowest connections end up on top of the stack; in steady state fewer concurrent queries, so most traffic uses the congested link (p. 3-4).
- Defied explanation for "more than two years", was "prematurely declared fixed several times"; teams tried other switch vendors and a firmware hash change; needed engineers from several layers; "the fix was a single line" changing the pool policy (p. 4).
- Lesson they draw: application view with a simple network model, or network view with a simple app model, could not explain it alone (p. 4).

### 3. Approaches to Handling Metastability
- **Trigger vs root cause:** root cause = sustaining loop, since many triggers lead to the same state (p. 4).
- **Change of policy during overload:** disable failover/retries, retry budgets, LIFO scheduling, smaller queues, priorities, load shedding, circuit breaker (p. 4). Hard part: retry decisions are per client; global info helps but its distribution can itself become a sustaining effect (p. 4).
- **Telling persistent overload from a spike:** measure the *minimum* queueing latency over a sliding window, as in CoDel. Small minimum = the queue drained at some point = a manageable spike. Large minimum over the whole window = persistent overload; switch to a goodput-maximizing policy and tag responses (p. 4).
- **Prioritization:** lower priority for retries breaks the retry loop (p. 4). But priority systems cover only some resources and can encourage amplification. Anecdote: a geo-distributed system with extra retries/failover reached "worst-case work amplification of over 100x" and still failed via a backend used by "only a few percent of requests", despite an end-to-end priority system over memory, CPU, threads, network (p. 4).
- Read-through cache fixes §2.2: cache keeps filling with a permissive DB timeout even if the client gave up (p. 4).
- Software structure encodes implicit priorities (e.g., staged architecture deserializes everything before processing) (p. 4).
- **Stress tests:** small replicas do not show the loop strength at full scale; production traffic shifting (Kraken) works but needs much tooling (p. 4).
- **Organizational incentives:** common-case optimizations push systems to operate at a larger multiple of the stable/vulnerable boundary; e.g., better eviction leads to reclaiming DB capacity, a "false economy" (p. 5).
- **Fast error paths:** send errors to a dedicated logging thread via a bounded lock-free queue; on overflow only a counter; sample stack traces (p. 5).
- **Outlier hygiene:** the same root cause often shows up earlier as latency outliers or a cluster of errors (p. 5).
- **Autoscaling:** not immune, but a capacity buffer reduces vulnerability (p. 5).

### 4. Discussion and Research Directions
- Two goals: design to avoid them while staying efficient; recover fast when not avoided (p. 5). Recovery idea: detect it as metastable and shed load; reproduce post-mortem in a controlled environment to gather more data and validate fixes (p. 5).
- **Work amplification:** the unifying theme; systems should upper-bound it (p. 5).
- **Feedback loops:** many exist, few matter; weaken the strongest ones (p. 5).
- **Characteristic metric:** a metric the trigger moves and that only returns to normal after the failure resolves. For §2.1 and §2.2: DB latency or fraction of timed-out requests (p. 5). Observed in production: "queueing delay, request latency, load level, working set size, cache hit rate, page faults, swapping, timeout rates, thread counts, lock contention, connection counts, and operation mix" (p. 5). Queueing delay is more robust to workload change than QPS (p. 6).
- **Warning signs:** safe range on a characteristic metric; alert or auto-intervene on exit (p. 6).
- **Hidden capacity:** the load limit where the system self-heals (stable/vulnerable boundary), versus advertised capacity. In §2.2: advertised 3,000 QPS, hidden 300 QPS (p. 6). Measured by stress test + trigger + watching whether the characteristic metric recovers on its own; or estimated from work amplification in the failed state (p. 6).
- **Trigger intensity:** at 151 QPS the system survives a much bigger trigger than at 299 QPS (p. 6).
- **Reconfiguration cost:** adding servers costs capacity short term (state transfer), so elasticity may be too slow to break the loop (p. 6).
- **Reproduction:** abstraction and aggregate statistics can hide the cause (§2.4), so simple models are not enough; match characteristic metrics in a test environment rather than full fidelity; load generator must avoid coordinated omission (p. 6).
- Open question: how config/implementation changes affect loop strength (p. 6).

### 5. Conclusion
- Emergent behavior, "not a logic bug"; "one cannot write a unit or integration test to trigger them" (p. 6). Goal: start a community discussion (p. 6).

### References
- 19 references, many non-academic (SRE book, blog posts, talks, Wikipedia) (p. 7).

## Tables and figures explained

- **Fig. 1 (p. 1), viewed as image.** State diagram. Stable -> Vulnerable by "Increasing Load"; Vulnerable -> Metastable by "Trigger"; Metastable has a self-loop "Sustaining Effect"; a thick arrow "Recovery" goes from Metastable straight back to Stable. Meaning: recovery is not just removing the trigger; it needs a push big enough to get below the stable boundary. There is no arrow from Metastable back to Vulnerable.
- **Fig. 2 (p. 2), viewed as image.** Goodput (QPS, y) vs load (QPS, x) for the §2.1 retry example. Dotted line = DB max 300 QPS; dashed line = DB max/2 = 150 QPS. Green line (stable) goes from 0 to 150; blue (vulnerable) from 150 to ~280 on the diagonal (goodput = load). A grey dashed transition drops from ~280 to near 0; red (metastable) curve lies near zero from ~150 to ~300; another grey transition rises back at 150. So it is a hysteresis loop: at the same load (say 200 QPS) the system can have goodput 200 or about 0, depending on history. The numbers are illustrative, not measured.
- No tables in the paper.

## Key findings to cite (with page numbers)

- Metastable = bad state that "persists even when the trigger is removed"; failures that resolve when the trigger is removed are not metastable (p. 1).
- Outages are often blamed on the trigger, but the root cause is the sustaining effect (p. 2, p. 4).
- Sustaining effect is "almost always associated with exhaustion of some resource" (p. 2).
- Retry example: 280 QPS, 10 s outage, then 560 QPS to a DB that handles 300, zero goodput; recover by load < 150 QPS or retries < 20 QPS (p. 2-3).
- Losing a 90% hit-rate look-aside cache = 10x query amplification; advertised capacity 3,000 QPS vs hidden capacity 300 QPS (p. 3, p. 6).
- A geo-distributed system reached worst-case work amplification of over 100x (p. 4).
- Link imbalance took more than two years to diagnose; fix was one line in a connection-pool policy (p. 4).
- Minimum queueing latency over a sliding window (CoDel-style) separates persistent overload from spikes (p. 4).
- List of characteristic metrics seen in production, including page faults, swapping, thread counts, lock contention, connection counts (p. 5).

## Quotable sentences

> "It is common for an outage that involves a metastable failure to be initially blamed on the trigger, but the true root cause is the sustaining effect." (p. 2)

> "Failures that resolve when the trigger is removed, such as a denial-of-service attack [8], limplock [9], or livelock [2], are not metastable." (p. 1)

> "In fact, many production systems choose to run in the vulnerable state all the time because it has much higher efficiency than the stable state." (p. 2)

> "the problem could not be understood by the application layer using a simplified model of the network, and it could not be solved by the network layer using a simplified model of the application." (p. 4)

> "As illustrated by the example in § 2.4, the cause of metastability can easily be obscured by abstraction or by aggregate statistics, so simplified models are likely to be insufficient." (p. 6)

> "They are an emergent behavior rather than a logic bug—one cannot write a unit or integration test to trigger them." (p. 6)

## Methodology weaknesses and things glossed over

- No data. No count of incidents, no frequency, no durations per case, no measured graphs. Everything is anecdote from one company's experience. We cannot cite it for "how common" retry storms are.
- Fig. 2 is idealized. The sharp drop to zero goodput assumes every query times out; real systems would show partial goodput. The authors never show a measured hysteresis curve.
- The §2.1 trigger story says "all the packets lost during the outage are retransmitted" (p. 2). That is a simplification: TCP retransmits only unacknowledged segments of live connections, and client timeouts would cancel many requests. The paper does not discuss this.
- The definition is informal. "Strong corrective push" and "unusably low" goodput have no thresholds. Two readers could disagree on whether a given incident is metastable.
- The characteristic metric is defined after the fact (it "only returns to normal after the metastable failure resolves", p. 5). How to find it before an outage is left open.
- "Root cause = sustaining loop" is a choice of definition. For RCA ground truth this is a real issue: a labelled dataset that names the trigger (e.g., "payment paused") would be "wrong" under this view.
- Claim that no prior work names the pattern (p. 2) is not supported by a related-work section; congestion collapse and similar hysteresis ideas in networking are not discussed.
- Only diagnosis by humans is discussed; no tooling, no automatic detection, no tracing.

## Open questions the paper leaves

- How to find characteristic metrics and hidden capacity before an outage (p. 5-6). Our work could give a small answer: kernel-level signals (run-queue delay, futex waits, connection counts) measured before and after a trigger in controlled runs.
- How to reproduce at small scale (p. 6). Our controlled tier (v4) and Sock Shop injections are small-scale reproductions; we could test whether any of our faults show persistence after the trigger ends. We do not do this today.
- How to tell a metastable state from a trigger-only failure automatically. A blueprint with a "does it persist after the trigger stops" step would be one concrete answer.
- How config changes (retry count, timeout) change loop strength (p. 6). Our retry_storm runs vary a client timeout; a sweep over timeout/retry values could measure this, but we have not run one.

## How we can use it

- **Related-work sentence (draft):** "Bronson et al. (2021) describe metastable failures, where a trigger such as a short outage pushes a system into a state that persists after the trigger ends, because a feedback loop such as retries amplifies the work. They argue the root cause is the loop, not the trigger. Our dependency-outage and retry-storm blueprints encode the two halves of this pattern as checks on a kernel trace."
- **Method to borrow:**
  - Report trigger and sustaining effect as two separate findings in the verdict.
  - Add a persistence check: compare a window *after* the trigger is removed (e.g., after `docker unpause`) with the baseline. If callers stay degraded, it is a metastable/retry storm; if they recover, it is a plain outage.
  - Use minimum (not mean) queueing delay over a window to separate a spike from sustained overload (p. 4).
- **Signals a dependency-outage / retry-storm blueprint should check (from the mechanism):**
  1. *Work amplification:* calls (connects or request packets) sent to the dependency per incoming request at the caller, fault window vs baseline. Retry storm = ratio clearly above 1 (2x in §2.1).
  2. *Goodput vs offered load:* answered calls per second vs calls sent per second. Metastable = send rate stays high or grows while answered rate falls toward 0.
  3. *Timeouts at a fixed delay:* client closes or resends at one constant delay after the request (the retry timer; our `gave_up.py` already does this).
  4. *Persistence after the trigger:* the characteristic metric (latency, timeout rate, run-queue delay at the callee) does not return to baseline after the trigger ends. This is the defining test (p. 1).
  5. *Sustained queueing:* minimum queueing delay over a sliding window stays high (p. 4). In a kernel trace: run-queue latency (`sched_wakeup` to `sched_switch`) or socket accept backlog at the dependency.
  6. *Resource exhaustion at the dependency:* CPU saturation, thread count growth (`sched_process_fork`/clone), connection count growth (`inet_sock_set_state`, `connect`/`accept`), lock contention (futex waits), page faults/swapping (p. 5 list).
  7. *Slow error path:* during errors, more CPU per request, `write` syscalls to log files, DNS traffic (UDP port 53), sends to a logging service (p. 3).
  8. *Contagion:* services not hit by the trigger also degrade (p. 2). Our blueprint 15 already lists "affected" namespaces whose rate fell by half.
  9. *Per-connection skew:* traffic concentrating on a few connections (link imbalance, p. 3-4). Aggregates hide this; a per-socket view in the kernel trace can show it.
- **Compare with our results:** Blueprint 15 currently finds the *trigger* (a frozen container, 15/15 found, 0 false alarms per `Blueprint/latency/15_dependency_outage/BLUEPRINT.md`). Under this paper's definition that is the trigger, not a metastable root cause. Blueprint 61 finds fixed-delay client give-ups (the retry mechanism). Neither tests persistence after the trigger ends.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given to me. Likely reviewer comment: "your 'dependency outage / retry storm' fault ends when you unpause; per Bronson et al. that is not a metastable failure, so the label 'retry storm' may overclaim." Fix: either show persistence in the post-trigger window, or call the fault an outage with retry amplification and cite this paper for the distinction. A second likely comment: ground truth names the trigger, while this paper says the root cause is the loop; state which one our labels use.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to RCA ground truth: the paper argues that the visible trigger is often wrongly named as root cause. An agentic RCA system must separate trigger from sustaining mechanism. Our blueprints' "root cause / mechanism / signal" structure maps onto this (trigger = event, mechanism = loop).
- Kernel tracing link: half the characteristic metrics in the p. 5 list are kernel-visible (page faults, swapping, thread counts, lock contention, connection counts, queueing delay). The paper gives no tooling; kernel traces can measure these per container.
- The link imbalance case (p. 3-4) is an argument for cross-layer data: the cause was invisible to the application layer alone and to the network layer alone. A kernel trace sees both socket use per connection and scheduling, which supports our modality choice.
- The paper names expert knowledge only as SRE folklore and ad-hoc post-incident fixes (p. 2, p. 4). No SOPs or runbooks are encoded. Our blueprints are one way to write such knowledge down and test it.

## To verify

- Exact venue name format for the bib entry: the PDF prints "Workshop on Hot Topics in Operating Systems (HotOS '21)" (p. 1). The proceedings title on the ACM DL may be "Proceedings of the Workshop on Hot Topics in Operating Systems"; check before final citation.
- Whether our dependency_outage runs show caller degradation after the 120 s pause ends (not checked here; would decide if the "retry storm" label is fair).

## Terms

- Metastable failure: a failure where a short trigger puts a system into a bad state that stays bad after the trigger is gone, because a feedback loop keeps it there.
- Trigger: the event (outage, cache loss, load spike) that starts the failure but is not what keeps it going.
- Sustaining effect: the feedback loop (for example retries) that keeps the system in the bad state.
- Vulnerable state: a healthy-looking state with enough load that a trigger can cause a metastable failure.
- Goodput: the rate of useful, completed work, as opposed to all work attempted.
- Work amplification: extra, often wasted, work done when something goes wrong, such as each request being sent twice because of retries.
- Retry storm: a flood of repeated requests from clients that time out and retry, which overloads the server further.
- Look-aside cache: a cache that the application checks and fills itself; if the app gives up, the cache is never filled.
- Read-through cache: a cache that fetches from the database on a miss by itself, so it can keep filling even if the client gave up.
- Characteristic metric: a metric that moves when the trigger hits and only returns to normal once the metastable failure is over.
- Hidden capacity: the highest load at which the system still heals itself after a trigger; usually far below advertised capacity.
- Advertised capacity: the highest load the system handles in normal conditions.
- Circuit breaker: a client-side switch that stops sending requests to a failing dependency for a while.
- Retry budget: a cap on how many retries clients may send, for example as a share of normal requests.
- CoDel: a queue-management method that watches the minimum queueing delay over a time window to detect lasting overload.
- Link aggregation: several physical cables between two switches used as one link, with each connection hashed to one cable.
- MRU connection pool: a pool that reuses the most recently used connection first.
- Coordinated omission: a load-testing error where the load generator slows down when the system slows, so it hides the real latency.
- Lock convoy: a single-machine case where threads queue behind a lock and stay queued even after the cause is gone.
