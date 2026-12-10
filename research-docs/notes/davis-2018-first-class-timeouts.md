# First-class timeouts against Event Handler Poisoning in Node.js (Node.cure)

Paper id: P-041. Mechanism reference for blueprint 17 `event_loop_block`.

## Citation

- **APA:** Davis, J. C., Williamson, E. R., & Lee, D. (2018). A sense of time for JavaScript and Node.js: First-class timeouts as a cure for event handler poisoning. In *Proceedings of the 27th USENIX Security Symposium* (pp. 343–359). USENIX Association.
- **In-text:** (Davis et al., 2018)
- **PDF:** `research-docs/papers/blueprint-references/future-blueprints/A Sense of Time for JavaScript and Node.js - First-Class Timeouts as a Cure for Event Handler Poisoning.pdf`
- **Version:** Published (USENIX open-access proceedings PDF, with a USENIX cover page). First author and year confirmed: James C. Davis, 2018 (PDF p. 1).
- **Page convention in these notes:** "p. X" is the printed proceedings page (343 to 359). PDF page = X minus 341. PDF page 1 is the USENIX cover and has no printed number.
- **Cite key:** davis2018firstclasstimeouts

```bibtex
@inproceedings{davis2018firstclasstimeouts,
  author    = {Davis, James C. and Williamson, Eric R. and Lee, Dongyoon},
  title     = {A Sense of Time for {JavaScript} and {Node.js}: First-Class Timeouts as a Cure for Event Handler Poisoning},
  booktitle = {Proceedings of the 27th USENIX Security Symposium},
  year      = {2018},
  pages     = {343--359},
  publisher = {USENIX Association},
  address   = {Baltimore, MD, USA},
  isbn      = {978-1-939133-04-5},
  doi       = {}
}
```

## Why it matters for our paper (2–4 lines)

This is the standard reference that names and defines the problem our blueprint 17 diagnoses: one request blocks the single Node.js event loop (or the small libuv worker pool) and the whole service stops serving others. Use it in the blueprint's mechanism/background part and in related work. It also shows that the same family has a second face (worker-pool poisoning, and I/O-bound blocking) that our CPU-only blueprint does not cover yet. It is a security/defence paper: no traces, no diagnosis, no RCA.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Attack definition + defence (method/system) + small empirical study |
| Data source | Snyk.io npm vulnerability database dump (7 June 2018); npm dependency lists from skimdb.npmjs.com; own benchmarks |
| Scope (country, system, domain) | Node.js (v8.8.1 LTS) servers on Linux; event-driven web servers in general |
| Period | Snyk dump June 2018; npm dependency scan 11 May 2018 |
| Sample size (N, unit) | 1132 npm vulnerabilities; 628,863 npm modules; 92 attacks in own EHP test suite; 9 macro-benchmarks |
| Main method | Node.cure: a modified Node.js (V8 + libuv + C++ bindings) that throws/returns a `TimeoutError` when any callback or worker task runs too long |
| Evaluation (metric, baseline) | Detection of the 92 attacks; overhead ratio vs unmodified Node.js v8.8.1 (micro and macro benchmarks); throughput over time under attack (Fig. 3) |
| Main finding (one line, with number) | 35% (403/1132) of reported npm vulnerabilities can be used to block an event handler (p. 346-347); Node.cure catches all 92 test attacks with 1.00x-1.24x overhead (lazy watchdog) on real apps (p. 352-353) |

## Section-by-section notes

### Abstract (p. 343)

- Event-driven servers (Node.js) put many clients on few threads. If one thread blocks, the server stops answering. They call this Event Handler Poisoning (EHP), a Denial of Service attack (p. 343).
- Three contributions: describe EHP and show it is common in npm; design "first-class timeouts" (Node.cure prototype) with 0% to 24% overhead on real apps; get the Node.js community to adopt a guide and fix/document vulnerable APIs (p. 343).

### 1. Introduction (p. 343-344)

- Two server designs: One Thread Per Client Architecture (OTPCA, e.g. Apache) and Event-Driven Architecture (EDA, e.g. Node.js) (p. 343).
- The EDA is cheap per client because many clients share a few "Event Handlers" (threads). The same sharing is the weakness: one request that holds an Event Handler too long starves everyone (p. 343).
- Their analogy: just as an out-of-bounds error lets a program react to buffer overflow, a `TimeoutError` should let an EDA program react to EHP (p. 343).
- Contribution list repeated with section pointers (p. 344).

### 2. Background (p. 344-345)

- **2.1 EDA.** All mainstream server EDA frameworks use the AMPED design: one single-threaded Event Loop runs callbacks one after another from an event queue; a small Worker Pool runs expensive tasks (file I/O etc.) and posts "task done" events back (p. 344, Fig. 1). The Event Loop and the Workers together are "Event Handlers".
- Each callback/task runs to completion (atomic). There is no preemption, so blocked time is wasted. Developers must do cooperative multitasking by splitting work into stages, usually at I/O boundaries. The chain of stages for one request is a "lifeline", a DAG (p. 344).
- **2.2 Node.js.** Node.js = V8 (JavaScript engine) + libuv (event loop and worker pool) + core libraries with C++ bindings for system calls (p. 344). npm had over 625,000 modules (p. 344).
- **2.3 Algorithmic complexity (AC) attacks.** Crafted input pushes an algorithm from average to worst case (hash tables, ReDoS) (p. 345). EHP is not just AC applied to EDA: EHP is about time spent in one handler; any slow operation, CPU or I/O, can be the vector. Not every AC attack is an EHP attack (p. 345).

### 3. Event Handler Poisoning Attacks (p. 345-347)

- **3.1 Threat model.** The attacker knows the server feeds user input to a vulnerable API and knows an "evil input" that makes it block (p. 345). Out of scope: crashes, memory exhaustion, and DDoS (many light clients with normal input) (p. 345). For us this matters: EHP is one heavy request, not high load.
- **3.2 Definition.** "Total complexity" of a lifeline = sum over all its steps. "Synchronous complexity" = the largest single step. A lifeline is vulnerable when its average and worst-case synchronous cost differ (p. 345). The point: a request can do a lot of total work and still be safe if each step is short. What hurts is one long step.
- An EHP attack can hit the Event Loop (server halts) or Workers (throughput drops for each poisoned worker) (p. 345). The Node.js Worker Pool can have at most 128 Workers (p. 346); the evaluation uses the default of 4 (p. 352).
- **3.3 Examples.** A toy file server (Fig. 2, p. 346) with two bugs: a regex `/(\/.+)+$/` that takes exponential time on a string of `/` then a newline (ReDoS, CPU-bound, poisons the Event Loop), and a directory traversal that lets a client read a slow file such as `/dev/random` ("ReadDoS", I/O-bound, poisons a Worker) (p. 346).
- Fig. 3 (p. 346): on baseline Node.js both attacks drop throughput to zero. The only fix without Node.cure is restart, which drops all clients, and the attacker can just send the request again (p. 346).
- **3.4 npm study.** 1132 Snyk.io npm vulnerabilities, classified into 17 categories with regexes (93% automatic, 7% "Other") (p. 347). 403 (35%) usable for EHP: 266 directory traversal (ReadDoS), 121 Denial of Service (115 ReDoS and "the remaining 11" infinite loops/bad algorithms), 11 arbitrary file write (p. 347). Footnote: ReDoS count may be inflated by recent ReDoS studies (p. 347).

### 4. Defending Against EHP Attacks (p. 347-348)

- EHP has two faces: the mechanism (a vulnerable API) and the effect (a poisoned Event Handler) (p. 347). So two defences: fix the API, or detect the poisoned handler.
- **4.1 Partitioning.** Split every API into constant worst-case-time stages (p. 347).
- **4.2 Timeouts.** Let the runtime bound the time of each callback and task and abort with `TimeoutError` (p. 347). They argue this is new: existing timeouts are per-API (e.g. .NET regex timeout) or per-process heartbeats; a per-process restart breaks all clients in the EDA (p. 348).
- **4.3 Analysis.** Partitioning is hard to make complete, and does not work for I/O: "an I/O may be just as slow for 1 byte as for 1 MB" (p. 348). Linux async I/O is incomplete for file I/O and DNS (p. 348). Timeouts need a threshold; if it cannot be tight, add a blacklist of clients (p. 348). Refactoring cost: partitioning is very high; timeouts need only try/catch (p. 348). Footnote 5: `while(1){}` shows that composing safe steps can still be unsafe (p. 348).

### 5. Node.cure: First-Class Timeouts for Node.js (p. 348-352)

- Goal: bound the time of every callback (Event Loop) and every task (Worker), across language, framework and application (p. 348).
- **5.1 Taxonomy (Table 1, p. 349).** Two axes: Event Loop vs Worker Pool, CPU-bound vs I/O-bound; third axis language / framework / application.
  - Event Loop, CPU: Regexp, JSON (language); crypto, zlib sync (framework); `while(1)` (application).
  - Event Loop, I/O: synchronous FS (framework); DB query (application).
  - Worker Pool, CPU: crypto, zlib (framework); regexp in a native add-on (application).
  - Worker Pool, I/O: FS, DNS (framework); DB query (application).
- **5.2 Timeout-aware tasks (p. 349-350).** libuv Workers become "Executors": a permanent Manager plus a disposable Worker. If a task runs too long, the Manager hands the Worker to a "Hangman" thread that kills it (pthread cancel), and starts a new Worker (p. 349, Fig. 5). New callbacks `timed_out` and `killed` (Table 2, p. 349). "Dangling worker" problem: the killed worker could still touch shared state after the loop has the error; fixed with waiting for `killed`, message passing (private buffers, copy in/out for read/write), and blacklisting (p. 349-350). Workers are protected from being killed inside non-cancelable libc calls with `pthread_setcancelstate` (p. 350). Affected APIs: crypto, zlib, DNS, file system (p. 349).
- **5.3 Timeouts for callbacks (p. 350-351).** A TimeoutWatchdog uses `async_hooks` to start a timer before each callback and clear it after (p. 350). On expiry it asks V8 to throw `TimeoutError` via a new high-priority interrupt, so it can stop even one long instruction like `str.match(regexp)` (p. 350). Only regex matching and JSON parsing are instrumented as interruptible inside V8; other instructions are "effectively constant-time" (footnote 7: string operations finish in milliseconds even on hundreds of MB) (p. 350).
- Synchronous C++ bindings (sync FS, crypto, zlib) run the whole job on the Event Loop and cannot be interrupted from JavaScript (p. 350-351). They cannot kill the Event Loop thread (that is the DoS). Solution: send these sync calls to a dedicated "Priority Executor" thread that can be killed, and wait for it (p. 351).
- **5.4 Application-level APIs.** Apps with their own C++ bindings escape the timeouts unless refactored (p. 351).
- **5.5 Optimisations.** Lazy watchdog: the loop only bumps a shared counter; the watchdog wakes at intervals and checks; cheaper but less precise (p. 351). Slow-resource policy: after a file op times out, the file descriptor and inode are blacklisted permanently; no DNS policy because DNS slowness may be a transient network issue (p. 351).
- **5.6 Implementation (p. 352).** Built on Node.js v8.8.1; 4,000 lines of C, C++ and JavaScript across 50 files. Passes the core test suite except some experimental/deprecated features and rarely used FS APIs. Timeouts set by environment variables (p. 352).

### 6. Evaluating Node.cure (p. 352-353)

- Setup: idle desktop, Ubuntu 16.04.1, Linux 4.8.0, 16 GB RAM, Intel i7 3.60 GHz, 4 cores / 8 threads; baseline Node.js v8.8.1; 4 Workers (p. 352).
- **6.1 Effectiveness.** Own EHP test suite covering every vulnerable API they found: 92 attacks, all detected (p. 352). Ported `node-oniguruma` (a native regex add-on) without difficulty and caught ReDoS through it (p. 352).
- **6.2 Overhead, micro (p. 352-353).** V8 interrupt check: negligible. Watchdog on an empty callback: precise 7.9x, lazy 2.4x. With 500 empty loop iterations in the callback: 2.7x and 1.3x. With 10,000: 1.15x and 1.01x (p. 352). Worker buffering: 1.3x for read/write with 64 KB buffers (p. 353).
- **6.2 Overhead, macro (Table 3, p. 353).** Seven most-starred server-side JavaScript projects from GitHub plus LokiJS and Acme-Air. Overhead "precise, lazy": servers 1.00 to 1.03; middleware up to 1.63 (precise) and 1.24 (lazy, Koa) (p. 353).
- **6.3 Security guarantees.** All language and framework APIs listed as long-running are covered. Only native add-ons are not. 4,384 of 628,863 npm modules (0.7%) depend on `nan` or `node-gyp`, so they argue native bindings are rare (p. 353).

### 7. Practitioner Community Impact (p. 353-354)

- Wrote the "Don't Block the Event Loop" guide, merged on nodejs.org (p. 353-354).
- Found that `fs.readFile`, `crypto.randomFill`, `crypto.randomBytes` each submit one unpartitioned worker task; documentation warnings merged; `fs.readFile` patched to read in 64 KB chunks, merged "after several months of discussion on the performance-security tradeoff" (p. 354).

### 8. Discussion (p. 354-355)

- **Other EHP attacks.** Many allocations could make the garbage collector block the Event Loop; no known attacks, and this would defeat first-class timeouts unless GC were partitioned (p. 354). A tarpit DNS server can poison Workers because Linux has no kernel async DNS, so DNS runs in the Worker Pool (p. 354).
- **Choosing a timeout.** "Goldilocks problem": too short gives false positives, too long wastes time (p. 354). Since a server handles hundreds or thousands of clients per second, callbacks must take milliseconds; so a timeout around 1 second should not hit normal callbacks (p. 354). Lower variance in callback time allows tighter timeouts (p. 354). If timeouts cannot be tight, use a blacklist: total wasted time = number of attacks x threshold (p. 354-355).
- **Handling errors.** Promise chains make catch-all handling easy (p. 355).
- **Detection without first-class timeouts.** A heartbeat can detect a stuck loop, but you cannot interrupt the request without hurting other clients, and it is not easy to find which client caused it (p. 355). This is exactly the diagnosis gap that a trace-based blueprint fills after the fact.
- **Other avenues.** Bigger worker pool, speculative execution, preemptible callbacks, serverless: all move back towards thread-per-client (p. 355).
- **Generalizability.** Any EDA framework, if callbacks are interruptible and tasks abortable (p. 355).

### 9. Related Work (p. 355-356)

- Earlier Node.js security work saw ReDoS on the loop but missed I/O and worker-pool poisoning (p. 355). Their own EuroSec 2017 paper proposed partitioning (p. 355).
- BreakApp-style module isolation can stop EHP only at module boundaries ("second-class timeouts") with more overhead (p. 355).
- Static analysis can flag known-slow APIs but not arbitrary computation (p. 355-356).
- DoS literature: mostly CPU exhaustion; they are not aware of prior research DoS via the file system, only a few CVEs (p. 356). Key reframe: the resource exhausted is "not the CPU but the small, fixed-size set of Event Handlers" (p. 356).
- Practitioners know "Don't block the Event Loop"; this work extends it to the Worker Pool (p. 356).
- **Future work:** automatic detection of expensive paths via complexity estimation and measurement (p. 356).

### 10. Reproducibility (p. 356)

- Code, Snyk analysis scripts, and community links at github.com/VTLeeLab/node-cure (p. 356).

### 11. Conclusion (p. 356)

- Restates: EHP exists in practice, first-class timeouts defeat all known EHP attacks with low overhead (p. 356).

### References (p. 357-359)

- Read through. Useful follow-ups for us: Staicu & Pradel 2018 (ReDoS in real web servers, [92]); Davis et al. FSE 2018 (ReDoS at ecosystem scale, [53]); Peter et al. EuroSys 2008 "30 seconds is not enough!" on timeout choice ([85]); Alimadadi et al. ICSE 2016 on async JavaScript lifelines ([42]); Pai et al. ATC 1999 Flash/AMPED ([83]).

## Tables and figures explained

- **Figure 1 (p. 344, seen as image).** AMPED diagram. Clients A and B feed an event queue; the single-threaded Event Loop runs CB_A1, CB_A2; a task goes to the Worker Pool (k threads). B's callback CB_B1 is drawn as a long black bar with a skull: it holds the loop, so nothing behind it runs. This is the picture of our blueprint's root cause.
- **Figure 2 (p. 346, seen).** Four-line toy server with ReDoS on line 2 and ReadDoS on line 3.
- **Figure 3 (p. 346, seen).** Throughput (requests/s) vs time, 80 legitimate `ab` clients from another machine. Baseline is about 1,400-2,500 req/s at the start. Baseline ReDoS: drops to 0 at about 2.8 s and stays at 0. Baseline ReadDoS: four evil reads at 1 s intervals; throughput stays around 1,400-1,500 until the 4th worker is poisoned, then drops to 0 at about 4.8 s. So the Worker Pool degrades step by step and only fully fails when all 4 workers are stuck. Node.cure: throughput dips (ReDoS dips to about 700) then jumps above normal (about 2,500-2,700 req/s) as the queued backlog drains, then settles near 1,400. Meaning: (1) an event-loop block is all-or-nothing, instant; (2) a worker-pool block is gradual and invisible until the pool is full; (3) recovery shows a burst above baseline. One run per line, no error bars. Exact timeout threshold used in this figure is not stated.
- **Figure 4 (p. 347, seen).** Horizontal bars of 1132 npm vulnerabilities. Directory Traversal (CWE 22) is the largest bar (about 290 total, mostly EHP-usable); Denial of Service (CWE 400) about 155 total, most EHP-usable; XSS, MITM, command injection, malicious package etc. are not EHP. Annotation "403/1132 (35%) are EHP". Meaning: event-handler blocking is not exotic; about one in three reported npm vulnerabilities could do it, but this counts potential, not observed incidents.
- **Table 1 (p. 349, seen).** Taxonomy of vulnerable APIs (listed in section 5.1 above). For us, it is a ready-made list of sub-types a blueprint should separate: loop vs worker, CPU vs I/O.
- **Figure 5 (p. 349, seen).** Node.cure worker pool: Executors (Manager + disposable Worker), Priority Executor for sync calls, Hangman that kills a dangling Worker.
- **Table 2 (p. 349, seen).** libuv API callbacks `work`, `timed_out` (new), `done`, `killed` (new).
- **Table 3 (p. 353, seen).** Overhead ratio vs baseline, "precise, lazy": LokiJS 1.00, 1.00; Acme-Air 1.03, 1.02; webtorrent 1.02, 1.02; ws 1.00, 1.00*; Three.js 1.09, 1.08; Express 1.24, 1.06; Sails 1.23, 1.14*; Restify 1.63, 1.14*; Koa 1.60, 1.24 (* = median of sub-benchmarks). A ratio of 1.24 means 24% slower. Real servers pay almost nothing (0-3%); thin middleware with empty callbacks pays most because the per-callback hook cost is not hidden behind real work. Std dev at most 3%, LokiJS 8% (p. 353). The "0% to 24%" headline is the lazy column only; precise reaches 63%.

## Key findings to cite (with page numbers)

- A blocked thread in an event-driven server "renders the server unresponsive" (p. 343).
- Node.js worker pool max 128 workers (p. 346); default used here 4 (p. 352).
- ReDoS and ReadDoS on baseline Node.js drive throughput to zero (p. 346, Fig. 3).
- 35% (403/1132) of Snyk npm vulnerabilities are EHP vectors (p. 346-347).
- Node.cure detects all 92 attacks in the authors' EHP suite (p. 352).
- Lazy watchdog overhead 1.00x-1.24x on real applications; precise up to 1.63x (p. 353).
- Watchdog per-callback cost: 7.9x (precise) and 2.4x (lazy) on an empty callback, falling to 1.15x and 1.01x at 10,000 loop iterations (p. 352).
- Only 0.7% (4,384/628,863) of npm modules have native C++ bindings (p. 353).
- A universal callback/task timeout "on the order of 1 second" is suggested (p. 354).
- Without first-class timeouts, a heartbeat can detect a stuck loop but cannot tell which client caused it (p. 355).

## Quotable sentences

> "When an EDA-based server multiplexes many clients onto few threads, a blocked thread (EHP) renders the server unresponsive." (p. 343)

> "Because of the atomicity guarantee, if an Event Handler blocks, the time it spends being blocked is wasted rather than being preempted." (p. 344)

> "A poisoned Event Loop brings the server to a halt, while the throughput of the Worker Pool will degrade for each simultaneously poisoned Worker." (p. 345)

> "Note that a lifeline with large total complexity (time) is not vulnerable so long as each vertex (callback/task) has small synchronous complexity (time)." (p. 345)

> "the underlying resource we are exhausting is not the CPU but the small, fixed-size set of Event Handlers deployed in EDA-based services." (p. 356)

> "it is not feasible to interrupt the hung request without disrupting the other clients, nor it does seem straightforward to identify which client was responsible." (p. 355)

## Methodology weaknesses and things glossed over

- **Counts do not add up in 3.4.** 121 DoS vulnerabilities are split into "115 are ReDoS, and the remaining 11" (115 + 11 = 126, not 121), and 266 + 121 + 11 = 398, not 403 (p. 347). Small, but it means the breakdown cannot be cited exactly. Use only the headline 403/1132.
- **"Could be used" is not "was used".** Directory traversal is counted as EHP-usable only if a slow file is reachable; that is assumed, not checked (p. 347). The 35% is an upper bound on potential vectors.
- **Classification by the authors' regexes**, with manual checking but no second rater and no agreement score (p. 347).
- **Fig. 3 is one run per condition**, no repeats, no error bars, no stated timeout value (p. 346).
- **Effectiveness is on the authors' own suite** of 92 attacks (p. 352). Detection is near-guaranteed by design (any long step times out). There is no test of false positives: legitimate but slow requests under real traffic were not measured.
- **The 1 s timeout argument is arithmetic, not measured** on real request-time distributions (p. 354).
- **Overhead setup is thin.** "Several steady-state runs" with no count (p. 353); idle desktop, 4 workers, old Node.js v8.8.1 (p. 352). Several "benchmarks" are test suites, not load tests (p. 353), so ratios may not reflect server throughput or tail latency.
- **Headline overhead picks the lazy column** (0-24%); precise is up to 63% (p. 353). The lazy watchdog's lower precision (how late it fires) is not quantified.
- **0.7% native-module share is by count, not by use.** Popular packages with native code may be pulled in by many apps (p. 353). The claim "not a serious limitation" is not weighted by downloads or dependents.
- **GC blocking is named as a hole and left open** (p. 354).
- **No observability angle.** The paper never shows how a poisoned loop looks from outside (OS, metrics, traces). Detection is inside the runtime only.

## Open questions the paper leaves

- How does EHP look in OS-level data, and can it be told apart from CPU saturation, CPU throttling, or a slow dependency? Yes, our blueprint 17 answers this for the CPU-bound event-loop case with kernel traces (syscall-free on-CPU runs of the same thread).
- How does worker-pool poisoning look, where the loop is idle but the 4 libuv threads are stuck? Our work could answer it if we inject a worker-pool fault (e.g. slow `fs.readFile`, long `crypto.pbkdf2`, DNS tarpit) in the Node front-end. Not in our fault set now.
- What is a good timeout/threshold from real callback-time distributions? Our traces give the distribution of syscall-free run lengths on healthy runs, which is a proxy for callback length.
- Can GC pauses cause the same symptom, and how to tell them apart? Partly answerable from kernel traces (V8 GC helper threads become active), but we have not checked.
- Which client/request caused the block? Kernel traces alone cannot name the request; app traces (OTel spans) might. Open for us too.

## How we can use it

- **Related-work sentence (draft):** "Davis et al. (2018) define Event Handler Poisoning: in an event-driven server such as Node.js, one request that holds the single event loop or a worker-pool thread for long makes the whole service unresponsive. They prevent it inside the runtime with first-class timeouts; we instead diagnose it after the fact from kernel traces, without modifying the runtime."
- **Method to borrow:**
  - Their Table 1 taxonomy (loop vs worker pool, CPU vs I/O) as the sub-type list for blueprint 17 and for a possible sibling blueprint on worker-pool blocking.
  - The "synchronous time of one step, not total work" idea matches our signal (one long syscall-free run, not high CPU share). Cite p. 345 as the mechanism basis.
  - Their DDoS exclusion (p. 345) gives a clean contrast: EHP = one heavy request with few events; overload = many light requests with many events. Our blueprint's "event rate falls" observation fits EHP.
- **Compare with our results:** their Fig. 3 shows throughput to zero for a loop block. Our run r1 shows the front-end main thread going from 6,755 to 243 syscalls/s with 95% of time in syscall-free runs of 20 ms or more (from our BLUEPRINT.md, not from this paper). Same mechanism, different view.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "is event_loop_block a real problem or a toy fault?" This paper (USENIX Security, Node.js docs guide, 35% of npm vulnerabilities) answers that. A reviewer may also ask "why only the CPU-bound loop case?" We should state worker-pool and I/O-bound cases as limits. No PLAN.md id checked.

### Kernel events and signals this mechanism implies a blueprint should check

The paper itself has no kernel data. These are what its mechanism predicts in an LTTng kernel trace. Items marked (ours) are already in blueprint 17; others are gaps or ideas.

1. **Loop thread, CPU-bound (ReDoS, JSON, `while(1)`, sync crypto/zlib in JS):** the main thread (tid = pid) stays on CPU with no `syscall_entry_*` for a long time. Check: `sched_switch` gaps plus missing `syscall_entry_epoll_wait` on that tid; long syscall-free runs (ours). The threshold choice can cite the paper's argument that normal callbacks take milliseconds (p. 354).
2. **Loop thread, I/O-bound (sync `fs.*Sync` on a slow file, p. 349 Table 1):** a different signature. The main thread is OFF CPU, in a single long syscall (`syscall_entry_read`/`openat` with a late `syscall_exit_*`), and `sched_switch` shows `prev_state` = D (uninterruptible) or S. CPU share falls, unlike case 1. Blueprint 17 would miss this; it could be mistaken for dependency outage (blueprint 15). Worth a separate branch or note.
3. **Worker-pool poisoning (async `fs.readFile` on slow file, `crypto.pbkdf2`/`randomBytes` large, zlib, DNS `getaddrinfo`):** main thread looks healthy or idle (long `epoll_wait` waits), but the libuv pool threads (default 4) are all busy: either long on-CPU runs (crypto/zlib) or long blocking syscalls (`read` on slow file; `connect`/`sendto`/`recvfrom`/`poll` to port 53 for DNS). Key check: the count of pool threads busy at once reaches the pool size, and the loop stops receiving completion wake-ups (libuv posts completions to the loop via an async handle; the loop's `epoll_wait` returns fewer times). Throughput falls step by step as each worker gets stuck (Fig. 3, p. 346). Thread names for libuv workers in our front-end: to verify on a trace.
4. **Recovery burst:** after the block ends, a short burst of syscalls and network events above baseline as the backlog drains (Fig. 3, p. 346). A blueprint can use it to find the block end time.
5. **Network side:** during a loop block, inbound connections queue in the kernel but are not accepted or read: `net_if_receive_skb`/`netif_receive_skb` continue for the host while the process's `accept4`/`read`/`write` stop. Callers then time out. If the trace has these events, "packets arrive, process does not read" separates a blocked loop from a dead caller.
6. **GC confounder (p. 354):** a long on-CPU stretch could be V8 garbage collection. V8 GC helper threads in the same process becoming active at the same time, plus `mmap`/`munmap`/`brk` or page faults, would point to GC. Not tested by the paper or by us.
7. **Restart as the operator's fix (p. 346):** `sched_process_exit` then `sched_process_fork`/`exec` of the node process. Useful to tell "service restarted" from "service recovered".
8. **If a timeout-based runtime is in use (Node.cure-like):** a worker thread exits (`sched_process_exit` on a tid) and a new thread is cloned (`syscall_entry_clone`/`sched_process_fork`) right at the timeout. Not relevant for stock Node.js, only noted.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to blueprint 17 (`event_loop_block`): this paper defines the mechanism our blueprint confirms. It supports the blueprint's central claim that the problem is one long synchronous step on a shared thread, not high CPU use.
- It widens the family: worker-pool poisoning and I/O-bound blocking are the same root cause class with different kernel signatures (see list above). These are candidate future blueprints or explicit limits.
- The paper's own detection is inside the runtime (needs a modified Node.js). Our approach needs no change to the app, only a kernel trace. That is a clean contrast for the paper.
- It does not encode expert knowledge as runbooks or SOPs, and has no agent or RCA part. The closest thing to "encoded knowledge" is the nodejs.org "Don't Block the Event Loop" guide (p. 353-354), which is prevention advice, not a diagnosis procedure.

## To verify

- DOI: none printed in the PDF. USENIX papers usually have no DOI; leave empty.
- Breakdown counts in section 3.4 do not add up (121 vs 115 + 11; 403 vs 266 + 121 + 11) (p. 347). Check if a later version corrected them.
- libuv worker thread names (comm) in our Sock Shop front-end Node version, for kernel signal 3 above.
- Whether newer Node.js versions (Worker Threads, newer libuv) change the worker-pool defaults (paper: default 4, max 128; p. 346, p. 352).

## Terms

- Event-Driven Architecture (EDA): a server design where many clients share one event loop thread and a small thread pool, instead of one thread per client.
- Event Loop: the single thread in Node.js that runs request callbacks one after another.
- Worker Pool (libuv threadpool): a small set of helper threads (4 by default in Node.js) that run slow jobs like file reads, DNS lookups, crypto and compression.
- Event Handler: the paper's name for any thread that serves many clients, meaning the Event Loop or a Worker.
- Event Handler Poisoning (EHP): an attack or bug where one request keeps an Event Handler busy so long that other clients are starved.
- Callback: a small function the event loop runs when an event (for example, data arrived) happens.
- Cooperative multitasking: tasks must give up the thread by themselves; nothing forces them off.
- Lifeline: the chain of callbacks and worker tasks that together serve one request.
- Synchronous complexity (time): the cost of the single longest step in a lifeline, which is what decides blocking.
- ReDoS: Regular expression Denial of Service; an input that makes a regex take exponential time.
- ReadDoS: the paper's name for blocking a worker by making it read a very slow file (for example `/dev/random`).
- Algorithmic complexity attack: input crafted to push an algorithm into its worst-case running time.
- AMPED: Asymmetric Multi-Process Event-Driven, the event loop plus helper pool design used by Node.js and similar frameworks.
- First-class timeout: a timeout built into the runtime that aborts any callback or task running longer than a limit by raising a TimeoutError.
- TimeoutWatchdog: Node.cure's timer thread that watches each callback and interrupts it if it runs too long.
- Hangman / dangling worker: in Node.cure, the thread that kills a timed-out worker; the killed worker is "dangling" until it is fully gone.
- async_hooks: a Node.js module that lets code run hooks before and after every callback.
- V8 interrupt: a request to the JavaScript engine to stop what it is doing at the next safe point (or right away, for high priority).
- libuv: the C library that implements Node.js's event loop and worker pool.
- Native add-on (C++ binding): compiled C/C++ code that a Node.js module calls into, outside the JavaScript engine.
