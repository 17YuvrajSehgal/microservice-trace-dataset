# Performance Problem Diagnostics (PPD): systematic search for performance antipatterns (Wert, Happe & Happe, 2013)

## Citation

- **APA:** Wert, A., Happe, J., & Happe, L. (2013). Supporting swift reaction: Automatically uncovering performance problems by systematic experiments. In *Proceedings of the 35th International Conference on Software Engineering (ICSE 2013)* (pp. 552-561). San Francisco, CA, USA: IEEE.
- **In-text:** (Wert et al., 2013)
- **PDF:** `research-docs/papers/blueprint-references/prof-recommendation/5PPD_paper.md.pdf`
- **Version:** Published version (IEEE Xplore download, 10 pages). The footer prints "ICSE 2013, San Francisco, CA, USA", the ISBN line "978-1-4673-3076-3/13/$31.00 (c)2013 IEEE" and page numbers 552 to 561 (p. 552). Page numbers in these notes are the printed proceedings pages. PDF page 1 = p. 552, PDF page 10 = p. 561.
- **First author / year confirmed:** Alexander Wert (Karlsruhe Institute of Technology), 2013 (p. 552). Co-authors: Jens Happe (SAP Research) and Lucia Happe (KIT; her e-mail is lucia.kapova@kit.edu) (p. 552).
- **Cite key:** wert2013ppd

```bibtex
@inproceedings{wert2013ppd,
  author    = {Alexander Wert and Jens Happe and Lucia Happe},
  title     = {Supporting Swift Reaction: Automatically Uncovering Performance Problems by Systematic Experiments},
  booktitle = {Proceedings of the International Conference on Software Engineering (ICSE 2013)},
  address   = {San Francisco, CA, USA},
  publisher = {IEEE},
  year      = {2013},
  pages     = {552--561},
  doi       = {}
}
```

To verify: the DOI (not printed in the PDF); the exact booktitle string IEEE uses ("35th International Conference on Software Engineering" is not printed in the PDF, only "ICSE 2013").

## Why it matters for our paper (2-4 lines)

This is the closest classic ancestor of our blueprints + selector. PPD writes expert knowledge as a **hierarchy of performance antipatterns** (symptom, then problem, then root cause) and attaches to each node a **detection strategy** (workload change + what to measure + a decision rule). It walks the tree top-down and prunes branches. Our selector is the top of such a tree and each blueprint is a node's detection strategy, written for an LLM agent and run on a passively recorded kernel trace instead of new active experiments. Use in related work (expert-knowledge encodings, antipattern-based diagnosis), in the method section (why a hierarchy / why a decision rule per problem), and in threats (heuristic tuning on the same scenarios used to judge it).

## At a glance

| Item | Detail |
| --- | --- |
| Type | Method + tool, with a case study |
| Data source | Response times and resource utilization measured during load experiments that PPD itself runs; method-level response times from dynamic Java bytecode instrumentation (Javassist) (p. 554, p. 558, p. 559) |
| Scope (country, system, domain) | Java three-tier enterprise applications (p. 553); test app = a simple Online Banking system (p. 555); real app = TPC-W Java servlet bookstore on Tomcat 6 + MySQL 5.0 (p. 558) |
| Period | Not stated |
| Sample size (N, unit) | 12 detection strategies (p. 553); 10 reference scenarios with injected problems (p. 553, p. 555); 1 real system (TPC-W) in 2 deployment setups (p. 558) |
| Main method | Systematic top-down search over a Performance Problem Hierarchy (a decision tree); at each node a goal-driven experiment (vary load, instrument, t-tests + thresholds) (p. 554-557) |
| Evaluation (metric, baseline) | Q1: false-negative rate r_fn and false-positive rate r_fp per strategy over 10 scenarios; strategies compared only with each other (p. 555-557). Q2: case study on TPC-W; outcome = problems found and throughput after manual fixes. No external baseline tool (p. 558-559) |
| Main finding (one line, with number) | PPD found 4 problems in TPC-W and its setup; fixing them raised max throughput from 1800 req/s to more than 3500 req/s (p. 552, p. 558, p. 559) |

## Section-by-section notes

### Abstract

- Performance problems cause lost customers, cost, and reputation damage. Finding them early with little effort is "still an open challenge" (p. 552).
- PPD "systematically searches for well-known performance problems (also called performance antipatterns)" and "automatically isolates the problem's root cause" (p. 552).
- Applied to TPC-W in two deployment scenarios. Found 4 problems. Fixing them raised max throughput from 1800 to more than 3500 requests per second (p. 552).

### I. Introduction

- Motivation is cost: the "fix-it-later" habit pushes performance work to the end (p. 552). They quote NASA numbers: a requirements error fixed in design costs 3 to 8 times more; in integration 21 to 78 times; in operation 29 to 1500 times (p. 552). These numbers are from another source and another context; the authors themselves say "these numbers may be different in other contexts" (p. 552).
- The core difficulty they name: engineers must know typical problems, and "for each problem, they must know where and how to measure" without distorting the measurement (p. 552). This is exactly the knowledge our blueprints write down.
- They split prior work into three groups (p. 552):
  - Architecture analysis: early, but too abstract; many causes are not visible in the architecture.
  - Load tests: see all implementation effects, but focus on one scenario (resource bottlenecks), no goal-driven search.
  - Runtime data (operations monitoring): real data, but "should only be a last resort" because problems are found "way too late" (p. 552).
- Note for us: they place runtime-data diagnosis as the weakest option. Our work is runtime-data diagnosis (kernel traces of a running system). A reviewer could raise this framing; our answer is that diagnosis of incidents in operation is a different, unavoidable task, and that our traces also come from a test rig with injected faults.
- PPD needs two inputs from engineers: a **usage profile** (a load driver) and a **test system** that resembles the real setup (p. 553).
- PPD "encapsulates knowledge about typical performance problems", so "only little performance engineering expertise is required" (p. 552-553). It combines a decision-tree search (from Paradyn, ref [12]) with systematic experiments (p. 553).
- Contributions (p. 553):
  1. The PPD approach (search + root-cause isolation) for three-tier enterprise apps.
  2. A **Performance Problem Hierarchy** built from the antipattern literature (Smith and Williams; Dugan's Sisyphus DB retrieval; J2EE antipatterns). Starts from general symptoms, refines down to root causes, lets the search exclude whole classes.
  3. Detection strategies for **12** problems, based on goal-oriented experiments; for each, several heuristics were compared and the one with fewest false positives and false negatives was kept.
  4. Two-step evaluation: 10 reference scenarios with injected problems (Q1), and TPC-W (Q2).

### II. Automatic Performance Problem Diagnostics

Two observations drive the design (p. 553): (i) problems share common symptoms; (ii) many literature antipatterns are defined by a particular set of root causes.

**II-A. Performance Problem Hierarchy (p. 553-554).**
- Levels: categories, symptoms, performance problems, root causes (p. 553).
- Category "Occurrences of High Response Times" groups four symptoms: High Overhead, Varying Response Times, Unbalanced Processing, Dispensable Computations (p. 553, Fig. 1a).
- Under Varying Response Times (Fig. 1b, p. 553):
  - **The Ramp** (response time grows during operation, e.g. 10 ms after start, over 1 s after hours, p. 553-554). Causes: Dormant References (memory grows, root cause Specific Data Structure), Sisyphus DB Retrieval, Specific Methods.
  - **Traffic Jam** (many threads wait for the same shared resource, p. 554). Split into:
    - **One Lane Bridge (OLB)**: a *passive* resource (semaphore, mutex) limits concurrency. Root causes: Synchronization Points, Database Locks, Pools (p. 554).
    - **Bottleneck Resource**: an *active* physical resource (CPU, disk) (p. 554).
- The hierarchy "is not all-encompassing" but extensible; "the definition of new and accurate heuristics is the biggest challenge" (p. 554).
- The hierarchy is used as a decision tree. Top nodes need only top-level metrics (end-to-end response time, CPU utilization). Each step down "requires a more fine-grained instrumentation" (p. 554). So the search is also an instrumentation plan: cheap, coarse data first, expensive, targeted data only where needed.
- The full hierarchy is only in Wert's master's thesis (ref [20], KIT 2012), not in this paper (p. 553). The paper shows only an excerpt.

**II-B. Detection Strategies (p. 554).**
- Each strategy targets one problem or root cause, and is defined by (i) a workload variation (e.g. number of users), (ii) a specific instrumentation, (iii) an analysis strategy that decides presence (p. 554).
- Examples: if variance of end-to-end response time grows disproportionately with users, that indicates Traffic Jam or The Ramp; if waiting time at a synchronization point grows with users, the point is a candidate root cause of an OLB (p. 554).
- Strategies are "defined once and can then be executed against various applications fully automatically", for a class of applications, with dynamic instrumentation rules (p. 554).

**II-C. Evaluation Method (p. 554).**
- Accuracy = few false positives and few false negatives "in various conditions" (p. 554).
- Q1: which detection strategies are accurate? Q2: can PPD find problems and root causes in real applications? (p. 554)
- They name interaction between multiple problems in one app as a risk for strategies (p. 554). The 10 reference scenarios include combinations to test this.

### III. Deriving Heuristics for Performance Problem Detection

- A detection strategy = workload variation + observed metrics + analysis strategy (p. 555).
- Accuracy is defined (from Swets 1988) as the tuple (1 - r_fn, 1 - r_fp) (p. 555).
- The 12 heuristics are described only in the master's thesis [20]; the paper shows three examples (p. 555).

**III-A. Evaluation Scenarios (p. 555).**
- A simple Online Banking three-tier app; problems are injected (fault injection).
- Example injections: The Ramp via SQL queries that fetch whole tables to show a fixed few rows (Sisyphus DB Retrieval), so response time grows as tables grow; OLB via synchronizing transactions so only one runs at a time (p. 555).
- Scenarios contain no, one, or a mix of problems (p. 555). The paper does not list which problem is in which of the 10 scenarios, except: The Ramp in scenarios 1, 2, 10 (p. 556), and software bottlenecks in 6 and 8 (p. 556).

**III-B. Accuracy of Detection Strategies (p. 555-556).**
- Expectation vector v_p (1 if scenario contains p), detection vector d_p,k, error vector e = d - v (-1 = false negative, +1 = false positive) (p. 555, Eq. 1-3).
- r_fn = share of scenarios with the problem that were missed; r_fp = share of scenarios without it that were flagged (p. 555, Eq. 4).
- Ordering rule (Eq. 5): a strategy is better if it has lower r_fn; only on a tie in r_fn does r_fp decide. "Neglecting a performance problem is worse than falsely identifying one" (p. 555-556). This is a lexicographic rule. A strategy with r_fn 0 and r_fp 7/7 (flag everything) would beat one with r_fn 1/3 and r_fp 0/7. The paper does not discuss this edge.

**III-C. Direct Growth (DG) for The Ramp (p. 556).**
- One run of fixed duration D at fixed load w. Split response times into first half and second half by time. One t-test; if second half is significantly larger, The Ramp is present (p. 556).
- Tested at 1, 10 and 50 concurrent users (p. 556). Results in Table I (see below). All three settings are bad: low load misses the ramp, high load confuses software bottlenecks with a ramp (p. 556).

**III-D. Time Windows (TW) for The Ramp (p. 556-557).**
- Two phases per experiment: a **stimulation phase** with high load and no measurement (to push the ramp), then an **observation phase** with one user and short think time (no concurrency, so synchronization effects are excluded) (p. 556).
- Repeat with longer and longer stimulation. Each repeat gives one "time window" of response times. Pairwise t-tests on neighbouring windows. The Ramp is present only if every neighbouring pair shows a significant increase (p. 556-557).
- Result: "both error rates are zero" on the same 10 scenarios (p. 557). So TW beats DG.
- The idea worth noting: separate the phase that *causes* the problem from the phase that *measures* it, so a second problem (contention) does not mimic the first (ramp).

**III-E. One Lane Bridge (p. 557).**
- Series of experiments with more and more users. Stop when (i) a resource is above 90% utilization, (ii) response times grew more than 10 times, or (iii) max users reached (p. 557).
- Also measure resource utilization, to tell OLB from Bottleneck Resource (p. 557).
- Decision rule: find the first experiment j after which every neighbouring t-test shows significant growth. If all resources stay below 90% from j on, it is an OLB ("the only other reasonable explanation is a software resource that limits the concurrency"). If some resource exceeds 90%, it is not OLB; that resource is named a Bottleneck Resource (p. 557).
- Evaluation: "the detection strategy can successfully identify bottleneck resources in all reference scenarios" (p. 557). No table, no error rates are given for OLB.
- The authors state: "In such a controlled setup, our approach works well" (p. 557).

### IV. Searching for Performance Problems in the TPC-W Benchmark

**IV-A. System under Test (p. 558).**
- TPC-W bookstore: 12 browse/order request types + 2 admin types (p. 558).
- Three nodes: Measurement Control Node (Windows 7, 2x3 GHz, 4 GB) running PPD + usage profile; Web/App server (SUSE, 4x2.3 GHz, 4 GB, Tomcat 6.0.35); DB server (SUSE, 16x2.13 GHz, 16 GB, MySQL 5.0) (p. 558, Fig. 4).
- Setup A: 100 Mbit/s Ethernet. Setup B: 1 Gbit/s Ethernet (p. 558).
- "Satellites" on each node instrument the app with Javassist from pattern-matching rules, e.g. "Measure the response time of all calls to JDBC" (p. 558).
- Usage profile for this case study: "a fixed sequence of TPC-W requests" (p. 558). So not a realistic mix, which the paper itself says matters (p. 560).

**IV-B. Results (p. 558-559).** Four problems, found in turn, each fixed by hand before the next run:
1. **OLB: DB connection pool too small** (Setup A, pool size 15). Max throughput ~1800 req/s. Web CPU max ~75%, network ~82% (p. 558, Table II). Fix: pool size 60.
2. **Bottleneck Resource: network bandwidth** (Setup A, pool 60). 99% network utilization. Collisions make throughput *fall* at high load; response time at 50 users 868 ms (p. 558, Fig. 5). Fix: move to Setup B (1 Gbit/s). Throughput 2200 req/s (p. 559).
3. **OLB again: the connection pool implementation** (Setup B). Bigger pool did not help. Fix: replace Tomcat's default pool with BoneCP. Throughput 2700 req/s (p. 559).
4. **OLB in the database.** Web CPU still at most ~80%; DB call response times grow "disproportionately" while no DB resource (CPU, network, disk) is saturated. PPD "identifies the database as a One Lane Bridge, but cannot further pinpoint its root cause" (p. 559). The authors then reasoned by hand: MyISAM only has table locks; they switched to InnoDB (row locks). Throughput 3500 req/s and web CPU 100% (p. 559).
- "While solving the performance problems had to be done manually, the identification and root cause diagnosis is fully automated" (p. 559). The run with the Fig. 6 hierarchy "took about three hours including the execution of experiments and analyses of data" (p. 559).

**IV-C. PPD in Action (p. 559).** Walk-through of problem 1 (Fig. 6):
- Varying Response Times: yes. The Ramp: no (so Dormant References etc. are not explored). Traffic Jam: yes. One Lane Bridge: yes; Bottleneck Resource: no; Temp. High Demand: no. Under OLB: Synchronization Points no, Database Locks no, Pools yes (p. 559).
- Root-cause step: PPD scans all classes on the class path, matches method signatures (e.g. all JDBC implementations), inserts timing code with Javassist at runtime, varies load. If JDBC call time grows disproportionately while no physical resource is saturated, DB locks are a candidate (p. 559).
- The pool is named because "the operation for retrieving database connections from the connection pool exhibits a similar increase in response times as observed for the overall response times" (p. 559). So the root-cause rule is: the sub-operation whose growth mirrors the end-to-end growth.

**IV-D. Summary (p. 559).** Pool size, pool implementation, network bandwidth and DB storage engine limited throughput to 1800 req/s; fixing them gave more than 3500 req/s. They claim this answers Q2 (p. 559).

### V. Assumptions & Limitations (p. 560)

- **Usage profiles:** PPD needs a representative one; "a badly-chosen one may hide even simple problems". They assume engineers provide it (p. 560).
- **Nature of problems:** works for problems that trace to one place in code or one resource. Problems "distributed over various places in the source code" may be detected but not isolated (p. 560).
- **Threats to validity:** strategies were built for typical three-tier enterprise apps; "the results presented here cannot be generalized without further studies" (p. 560).
- **Heuristics:** "PPD is based on heuristics using best effort." A strategy can only be falsified by a scenario where it fails, so strategies are "only the best with respect to our current knowledge". Writing new heuristics "can require a lot of manual effort and significant expertise in performance engineering"; each must be evaluated in different scenarios (p. 560).

### VI. Related Work (p. 560)

- Design phase: model-based antipattern detection (Cortellessa et al.; Trubiani and Koziolek on Palladio models; Xu's rule-based diagnosis). Too abstract; misses implementation details (p. 560).
- Implementation and test phase: load-test generation, regression detection, bottleneck detection; Grechanik et al. (ICSE 2012) find bottleneck methods but cover "one particular performance problem" (p. 560).
- Operation phase: Parsons and Murphy rebuild a runtime design model and check antipatterns; dynamic instrumentation approaches; all "come way to late" (p. 560).
- **Paradyn** (Miller et al., 1995): dynamic instrumentation + a hierarchical search model that narrows problems to place and time. PPD "take[s] up the idea of Miller et al. and extend[s] it by an advanced experimentation approach" (p. 560). So the decision-tree search idea is from Paradyn, not new here.

### VII. Conclusion (p. 561)

- Restates: hierarchy-guided search + goal-oriented experiments; 12 strategies chosen on 10 scenarios; TPC-W 1800 to more than 3500 req/s (p. 561).
- Vision: run performance validation early and regularly, e.g. in continuous integration (p. 561).
- Future work: integrate with SAP's development infrastructure; extend the range of problems (p. 561).
- Funding: DFG grant RE 1674/6-1 (p. 561).

## Tables and figures explained

All five figures and both tables were viewed as page images (PDF pages 2, 5, 6, 7, 8).

- **Fig. 1 (p. 553), hierarchy excerpt.** (a) one category with four symptoms; (b) the Varying Response Times subtree (The Ramp with 3 causes; Traffic Jam with OLB [3 root causes] and Bottleneck Resource). This is the "selector tree". Depth is 4 levels from symptom to root cause.
- **Table I (p. 556), DG strategy for The Ramp on 10 scenarios.** Truth: ramp in scenarios 1, 2, 10.
  - DG w1 (1 user): misses all three ramps. r_fn = 3/3, r_fp = 0/7. It never fires, so it is useless.
  - DG w10: finds ramps in 1 and 10, misses 2, false alarm in 4. r_fn = 1/3, r_fp = 1/7.
  - DG w50: finds all three ramps but false alarms in 4, 6 and 8. r_fn = 0/3, r_fp = 3/7.
  - Meaning: one knob (load) trades misses for false alarms; no setting gives both low. Scenarios 6 and 8 hold software bottlenecks, which under constant high load also make response time grow over time (p. 556). Scenario 4's false alarm (at w10 and w50) is not explained in the text.
  - By Eq. 5, DG w50 is the "best" DG variant (r_fn 0) even though it flags 3 of 7 clean scenarios.
- **Fig. 2 (p. 557), TW strategy.** Mean response time vs stimulation time (5 to 65 s). Scenario 1 (ramp) climbs roughly linearly from ~50 ms to ~350 ms; scenario 3 (no ramp) stays flat at ~50 ms. A 7x growth in about one minute of stimulation, so the injected ramp is strong. Only these two scenarios are plotted; for TW over all 10, only the text claim "both error rates are zero" exists (p. 557).
- **Fig. 3 (p. 557), OLB vs Bottleneck Resource vs no problem (1 to 31 users).** Left: response time. OLB rises to ~25 s at 31 users; BR rises to ~20 s; no problem stays ~2 s. Right: CPU. BR goes to ~90-95% from ~16 users; OLB stays ~10-15%; no problem ~20-25%. Meaning: response time alone cannot tell OLB from BR (both grow a lot); utilization separates them. The OLB CPU is even *lower* than the healthy case, because the lock lets little work through. This is the core "high latency + idle resources = software queue" signature.
- **Fig. 4 (p. 558), setup.** Three nodes; Setup A 100 Mbit/s, Setup B 1 Gbit/s LAN. The measurement node is Windows; the SUT nodes are SUSE Linux.
- **Table II (p. 558), web-server CPU and network utilization (%) by users, for 4 configurations** (1: A, ApacheCP, pool 15; 2: A, ApacheCP, pool 60; 3: B, ApacheCP, pool 60; 4: B, BoneCP, pool 60).
  - Config 1: CPU max 75.5% (40 users), network max 82.3% (50 users). Neither saturated, which is why PPD says OLB, not BR.
  - Config 2: network 96.5% at 30 users, 98.7% at 40, 99.4% at 50. This crosses 90%, so BR (network).
  - Config 3: network only ~36% (1 Gbit link), CPU 89.7% at 50 users. Note: 89.7% is 0.3 points under the 90% threshold that separates OLB from BR (p. 557). The OLB verdict here depends on a hard cut very close to the edge.
  - Config 4: CPU 81.45% max, network 39.5%. Still below 90%, which leads to finding 4 (DB OLB).
  - Formatting is inconsistent (config 4 has two decimals, others one), a small sign of hand-assembled tables.
- **Fig. 5a (p. 558), throughput vs users (1 to 50).** Approximate reads from the plot: config 1 peaks near 1700 req/s and then sits near 1550; config 2 peaks near 1550 at ~30 users and then drops to ~1000 at 50 (the collision effect); config 3 climbs to ~2200; config 4 to ~2700. The final 3500 req/s InnoDB configuration is **not plotted**; it is a text-only claim (p. 559). Also the text's "1800 req/s" for config 1 looks a bit higher than the plotted peak; reading off a small chart, so I am not sure.
- **Fig. 5b (p. 558), mean response time of the full usage profile at 50 users.** 378 ms (config 1), 868 ms (config 2), 267 ms (config 3), 215 ms (config 4). Meaning: the bigger pool on the slow network made latency 2.3x worse (378 to 868 ms), a real example of "fixing" one bottleneck exposing a worse one. From config 1 to config 4, latency drops by about 43% (378 to 215 ms). No InnoDB bar.
- **Fig. 6 (p. 559), search result for the initial setup.** Ticks: Varying Response Times, Traffic Jam, One Lane Bridge, Pools. Crosses: The Ramp, Synchronization Points, Database Locks, Bottleneck Resource, Temp. High Demand. It shows pruning: the whole Ramp subtree is skipped once The Ramp is rejected. Note "Temp. High Demand" appears here but not in Fig. 1, so the hierarchy used in the case study is larger than the excerpt.

## Key findings to cite (with page numbers)

- PPD found four performance problems in TPC-W and its deployment (benchmark, web server, database, infrastructure); fixes raised max throughput from 1800 to more than 3500 req/s (p. 552, p. 558, p. 559).
- 12 detection strategies, each chosen among alternatives by false-negative then false-positive rate on 10 injected reference scenarios (p. 553, p. 555-556).
- Direct Growth for The Ramp: r_fn 3/3 at 1 user, 1/3 + r_fp 1/7 at 10 users, r_fp 3/7 at 50 users; Time Windows: zero false negatives and zero false positives on the same scenarios (p. 556-557).
- OLB rule: response time grows significantly with users while all resources stay below 90% utilization; otherwise the >90% resource is a Bottleneck Resource (p. 557).
- One full diagnosis run took about three hours including experiments and analysis (p. 559).
- PPD could not pinpoint the root cause of the database OLB (MyISAM table locking); humans did that (p. 559).
- Detection strategies are heuristics; writing new ones "can require a lot of manual effort and significant expertise" (p. 560).

## Quotable sentences

> "PPD systematically searches for well-known performance problems (also called performance antipatterns) within an application." (p. 552)

> "For each problem, they must know where and how to measure in order to get the necessary data without distorting measurements." (p. 552)

> "With each step the problem becomes more specific and requires a more fine-grained instrumentation of the system under test." (p. 554)

> "As neglecting a performance problem is worse than falsely identifying one, Equation (5) implies that minimizing the rate for false negatives has a higher priority than minimizing false positives." (p. 555-556)

> "Therefore, PPD identifies the database as a One Lane Bridge, but cannot further pinpoint its root cause." (p. 559)

> "While solving the performance problems had to be done manually, the identification and root cause diagnosis is fully automated." (p. 559)

> "We acknowledge that PPD is based on heuristics using best effort." (p. 560)

> "the definition of new and accurate heuristics is the biggest challenge" (p. 554)

## Methodology weaknesses and things glossed over

- **Heuristics chosen and judged on the same 10 scenarios.** Strategies were picked because they had the lowest error on the reference scenarios (p. 557), and the reported accuracy (e.g. TW = zero errors) is on those same scenarios. There is no held-out set. So "zero errors" is a training score, not a generalization score. This is the exact threat our frozen dev/test protocol addresses.
- **Ten scenarios, one toy app.** Ten scenarios in one Online Banking app (p. 555); for The Ramp only 3 positives and 7 negatives. A single error moves r_fn by 33 points. The paper does not list the content of all scenarios.
- **Accuracy reported for only one problem.** Only The Ramp has a table. OLB gets one sentence ("successfully identify bottleneck resources in all reference scenarios", p. 557), and the other 10 strategies get nothing in this paper; they are in a master's thesis (p. 555).
- **The OLB evaluation sentence talks about "bottleneck resources", not OLBs** (p. 557). It is unclear whether OLB detection itself was scored.
- **No ground truth for TPC-W.** We do not know what PPD missed. "Four problems found" has no denominator; recall on the real system is unknown. No false positives are reported either.
- **Throughput gain measures the fixes, not the diagnosis.** 1800 to 3500 req/s includes a hardware change (100 Mbit to 1 Gbit network) and two human-chosen fixes (BoneCP, InnoDB). It shows the problems were real, not that PPD was accurate or that PPD's root cause was specific (problem 4 was not pinpointed).
- **The 3500 req/s point is not in Fig. 5.** The last and largest gain is a text-only claim (p. 559).
- **Hard 90% threshold near the edge.** Config 3 CPU is 89.7% at 50 users (Table II, p. 558), 0.3 points below the OLB/BR cut. With noise, the verdict could flip. No sensitivity analysis of the 90% or 10x thresholds.
- **No repetition, no variance.** No repeated runs, no confidence intervals, no report of t-test alpha or of multiple-testing correction for the chains of pairwise t-tests (TW needs *all* n-1 tests to reject; OLB needs all tests from j on).
- **No baseline.** Not compared with any other tool (e.g. Paradyn, a profiler, a human engineer), nor with a flat (non-hierarchical) search. So the value of the hierarchy itself is not measured.
- **Fixed request sequence as the usage profile** (p. 558), while the paper says usage-profile quality is "critical" (p. 560).
- **Active experiments are required.** PPD needs a test system it can load and re-run for about three hours (p. 559). It cannot diagnose an incident that already happened from recorded data.
- **Lexicographic accuracy rule** (Eq. 5) can prefer a strategy that flags everything; the cost of false positives (more experiments, more instrumentation, engineer time) is not counted.
- **Single tier of evidence per level.** The root-cause step for pools relies on "similar increase in response times" to the end-to-end curve (p. 559); "similar" is not defined numerically.

## Open questions the paper leaves

- How accurate are the other 10 detection strategies, and on data not used to pick them? Our frozen dev/test protocol and tools-only sweep give exactly this kind of number per blueprint.
- Does the hierarchy (pruned search) beat a flat search over all strategies, in accuracy or cost? Our selector vs "run all blueprints" vs "correct blueprint given" comparison can answer the analogue.
- Can the same symptom-to-root-cause search work from passive data alone (no new experiments)? Our work answers this for kernel traces: we cannot vary load after the fact, so we must find signatures that separate, e.g., OLB from Bottleneck Resource in one recording.
- How do detection strategies behave when several problems interact? They name it (p. 554) but do not report results per mixed scenario. Our `69_compound` blueprint and multi-fault runs (if any) speak to this.
- Can the root cause below "OLB in the database" (table locks) be found automatically? Kernel traces see futex waits and blocked threads inside mysqld; our `30_db_table_lock` blueprint targets this case.
- How sensitive are verdicts to thresholds (90% utilization, 10x response time)? We should report this for our own decision rules too.

## How we can use it

- **Related-work sentence (draft):** "Wert et al. (2013) encode performance antipatterns from the literature as a hierarchy from symptoms to root causes and attach to each node a detection strategy made of a workload variation, an instrumentation and a decision rule; their tool walks the hierarchy top-down with new load experiments on a Java test system. Our blueprints play the role of their detection strategies and our selector the role of their hierarchy, but they are written for an LLM agent, work on one passively recorded kernel trace, and are scored on a held-out test set rather than on the scenarios used to tune them."
- **Method to borrow:**
  - The **error-vector scoring** (r_fn, r_fp per strategy over a set of labelled scenarios, p. 555) is the same shape as our tools-only sweep. We can cite it as precedent for scoring each blueprint's decision rule separately from the agent.
  - The **OLB vs Bottleneck Resource rule** (latency grows while no resource is above 90%, p. 557) is a clean statement of the signal behind our concurrency blueprints (`6_conn_pool_exhaustion`, `25_code_lock_contended`, `30_db_table_lock`) vs resource blueprints (`1_svc_cpu_cap`, `32_net_bandwidth`, `66_io_cap`). In kernel-trace terms: threads blocked off-CPU (futex / socket wait) while run queues and CPUs are idle, vs threads runnable-but-waiting or throttled. Worth citing in those blueprints' "mechanism" parts.
  - The **TW idea** (separate the phase that causes a problem from the phase that measures it, to stop one problem mimicking another, p. 556) maps to our "confounder" checks: e.g. a memory leak (`24_code_unbounded_cache`, a Ramp/Dormant References case) can look like contention under load.
  - **Coarse-to-fine instrumentation** (top levels need end-to-end response time and CPU; deeper levels need method-level data, p. 554) supports our design where the selector reads cheap summaries and the blueprint runs targeted tools on slices.
- **Compare with our results:**
  - TPC-W's four problems map almost one-to-one onto our blueprints: pool too small / bad pool = `6_conn_pool_exhaustion` (and `25_code_lock_contended` for a pool held during slow work); network saturation = `32_net_bandwidth`; MyISAM table locks = `30_db_table_lock`. PPD stopped at "OLB in the database" (p. 559); if our `30_db_table_lock` names the lock holder from the kernel trace, that is one level deeper than PPD reached. Only claim this if our results show it.
  - Their 12 strategies vs our 74 blueprints and 79 problems; their 10 scenarios vs our 1079 labelled runs; their ~3 hours per diagnosis with live experiments (p. 559) vs our agent cost per trace. Make this comparison in a sentence, not a table: the systems are too different for side-by-side numbers.
- **Weakness or reviewer comment of ours it helps fix:** No PLAN.md ids given in my brief, so no ids here (to verify against PLAN.md).
  - Threat a reviewer could raise from this paper: "blueprints, like PPD heuristics, are hand-written by experts, need expertise to extend, and may be tuned to the test scenarios." PPD admits all three (p. 554, p. 560). Our answers: the frozen dev/test split with held-out runs; reporting per-blueprint false positives on normal runs and on other faults (their r_fp); and measuring how much effort a new blueprint takes.
  - Threat: "runtime-data diagnosis is a last resort" (p. 552). Our answer: operations incidents still need diagnosis; and our rig is also a pre-production test system with injected faults, so the method applies to the same stage as PPD.
  - Threat: "why a selector, why not run every blueprint?" PPD's hierarchy is an argument for pruning (fewer experiments, fewer false alarms). We should show the cost and accuracy of selector vs all-blueprints, which PPD never measured.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- **Expert knowledge encoding.** PPD's knowledge = a literature antipattern taxonomy (Smith and Williams, Dugan, J2EE antipatterns) turned into a decision tree + code-level detection strategies with fixed thresholds. Ours = written blueprints (root cause, mechanism, signal, decision rule as a tool with a verdict line, procedure, evidence, limits) read by an LLM agent, plus a written selector. Same idea (one procedure per known problem, a router on top), different reader (program vs LLM) and different data.
- **Data modality.** PPD uses application-level measurements: end-to-end response times, method-level times via Java bytecode instrumentation, and resource utilization percentages (p. 557-559). No kernel tracing, no logs, no distributed traces. Its OLB rule uses utilization as a proxy for "a software resource is the limit". Kernel traces can observe the software resource directly (futex waits, blocked threads, socket waits), which is a concrete step beyond PPD's "only other reasonable explanation" argument (p. 557).
- **Active vs passive.** PPD changes the load and re-instruments the system for each node of the tree. Our agent cannot re-run the system; it can only re-slice one recorded trace. This is the biggest design difference and should be stated in our related work.
- **Evaluation.** PPD: per-strategy FN/FP on 10 in-sample scenarios + one real case study with no ground truth. Ours: tools-only sweep, agent with correct/wrong/no blueprint, selector, end to end, cost, held-out test. PPD gives us the vocabulary (r_fn, r_fp; "a detection strategy can only be falsified by a scenario in which it does not correctly identify the problem", p. 560) and a contrast that shows why held-out evaluation matters.
- **Industry case.** PPD's TPC-W study and our anonymised line-card case play the same role (real system, found real problems). PPD's case shows the value of reporting the fix and the measured gain after the fix; for our industry case we can only report agreement with the engineers' root causes.

## To verify

- DOI of the ICSE 2013 paper (not printed in the PDF).
- Exact booktitle used by IEEE ("Proceedings of the 2013 International Conference on Software Engineering" or "35th ICSE"); only "ICSE 2013, San Francisco, CA, USA" is printed (p. 552).
- Whether the full hierarchy and the 12 strategies in Wert's KIT master's thesis (2012, ref [20]) are worth reading for more antipattern nodes to compare with our blueprint list.
- Whether a later journal or thesis version (e.g. Wert's PhD work on this line) reports held-out accuracy; not mentioned in this paper.
- Exact plotted throughput values in Fig. 5a (read by eye from a small chart).

## Terms

- Performance antipattern: a known, named bad design or coding habit that makes software slow, such as one lock that all requests must pass.
- Performance Problem Hierarchy: the paper's tree that goes from a general symptom (slow, varying response times) down to specific problems and then to root causes.
- Detection strategy: in PPD, a recipe to test for one problem: how to change the load, what to measure, and a rule that decides yes or no.
- Usage profile: a description of typical user behaviour, used by a load generator to drive the system under test.
- System Under Test (SUT): the deployed application that the experiments load and measure.
- The Ramp: an antipattern where response time keeps growing the longer the application runs, for example because data or memory keeps growing.
- Dormant References: objects that the program keeps in memory but never uses again, so memory grows over time (a memory leak in a managed language).
- Sisyphus Database Retrieval: fetching a whole table from the database each time when only a few rows are shown.
- Traffic Jam: many threads or processes waiting for the same shared resource at the same time.
- One Lane Bridge (OLB): a software resource such as a lock, a connection pool or a database lock lets only a few requests through at a time, so latency rises while hardware stays idle.
- Bottleneck Resource: a hardware resource such as CPU, disk or network that is fully used and so limits throughput.
- Passive resource: a resource that does no work itself but must be held, such as a mutex, semaphore or pool slot.
- Active resource: a resource that does the work, such as a CPU, a disk or a network link.
- False-negative rate (r_fn): the share of cases that really have the problem but the detector said "no".
- False-positive rate (r_fp): the share of cases without the problem where the detector said "yes".
- Expectation vector / detection vector: lists of 1s and 0s over all test scenarios, saying where the problem truly is and where the detector found it; their difference gives the errors.
- t-test: a statistical test that checks if two sets of measurements have different means beyond chance.
- Dynamic instrumentation: adding measurement code to a running program without recompiling it (here with Javassist for Java bytecode).
- Javassist: a Java library that edits class bytecode at load time or run time, used here to insert timers into methods.
- TPC-W: an old industry benchmark that emulates an online bookstore web application with a database.
- Connection pool: a fixed set of open database connections that requests borrow and return, so a small pool can make requests queue.
- MyISAM / InnoDB: two MySQL storage engines; MyISAM locks a whole table on writes, InnoDB locks single rows, so InnoDB allows more parallel transactions.
- Paradyn: a 1995 performance tool for parallel programs that introduced dynamic instrumentation plus a hierarchical search for where and when a problem happens.
