# CPI2: CPU performance isolation for shared compute clusters (Google, EuroSys 2013)

Paper id: P-031. Blueprint reference for `noisy_neighbor` (CPU co-tenant contention), Blueprint/latency/2_noisy_neighbor.

Page numbers below are the printed proceedings page numbers (379 to 391). PDF page = printed page minus 378 (p. 379 = PDF page 1).

## Citation

- **APA:** Zhang, X., Tune, E., Hagmann, R., Jnagal, R., Gokhale, V., & Wilkes, J. (2013). CPI2: CPU performance isolation for shared compute clusters. In *EuroSys'13* (pp. 379–391). ACM. {DOI not printed in the PDF; to verify}
- **In-text:** (Zhang et al., 2013)
- **PDF:** `research-docs/papers/blueprint-references/7 cpu-contention-co-tenant (noisy_neighbor)/CPI2- CPU performance isolation for shared compute clusters.pdf`
- **Version:** Published (ACM camera-ready, footer "Eurosys'13 April 15-17, 2013, Prague, Czech Republic", ISBN 978-1-4503-1994-2/13/04, p. 379). Not a preprint. Title is printed as "CPI²" (superscript 2).
- **Cite key:** zhang2013cpi2

```bibtex
@inproceedings{zhang2013cpi2,
  author    = {Zhang, Xiao and Tune, Eric and Hagmann, Robert and Jnagal, Rohit and Gokhale, Vrigo and Wilkes, John},
  title     = {{CPI}$^2$: {CPU} performance isolation for shared compute clusters},
  booktitle = {EuroSys'13},
  year      = {2013},
  pages     = {379--391},
  publisher = {ACM},
  address   = {Prague, Czech Republic},
  isbn      = {978-1-4503-1994-2},
  doi       = {}
}
```

First author and year confirmed from p. 379: Xiao Zhang, 2013.

## Why it matters for our paper (2–4 lines)

This is the classic production paper on noisy neighbors. It gives the vocabulary (victim, antagonist), a simple time-correlation rule to pick the culprit among co-tenants, and a validation idea (throttle the suspect, see if the victim recovers). It uses hardware counters (CPI), not kernel traces, and it targets cache and memory-bus interference, not run-queue waiting. Use it in related work, in the `noisy_neighbor` blueprint's Background and Limits, and in the discussion of what a kernel trace can and cannot see.

## At a glance

| Item | Detail |
| --- | --- |
| Type | System design + production empirical study |
| Data source | Hardware performance counters (cycles and retired instructions), per cgroup, via `perf_event` counting mode; task CPU usage (p. 382) |
| Scope (country, system, domain) | Google's shared compute clusters; latency-sensitive services co-located with batch jobs (p. 379-380) |
| Period | Case studies May to Sep 2011 (p. 385-386); CPI trend from 2011-11-01 (Fig. 5, p. 382); evaluation period not stated |
| Sample size (N, unit) | About 400 manual throttling trials (p. 387); 450k CPI samples in one distribution (Fig. 7, p. 383); 6 case studies (p. 385-387) |
| Main method | Per-job, per-CPU-type CPI "spec" (mean, stddev); outlier if CPI > mean + 2σ, 3 times in 5 min; rank co-tenants by a weighted correlation of their CPU usage with the victim's high CPI; hard-cap the top batch suspect (p. 382-384) |
| Evaluation (metric, baseline) | True/false positive rate where "true" = victim CPI drops by more than one stddev when the suspect is capped; relative CPI after capping. No competing method as baseline (p. 387-388) |
| Main finding (one line, with number) | For production jobs, ~70% of capped top suspects were the real antagonist (p. 388); capping them cut victim CPI to 0.52x in true positives and 0.63x at the median over all trials (p. 388) |

## Section-by-section notes

### Abstract (p. 379)

- Linux has few defenses against interference in shared caches and memory buses. So a task's speed can depend on its neighbours (p. 379).
- CPI2 uses cycles per instruction (CPI) from hardware counters to find problems, pick the likely perpetrators, and optionally throttle them (p. 379).
- It learns normal behaviour by pooling data from many tasks of the same job (p. 379).
- Rolled out to all of Google's shared compute clusters (p. 379).

### 1. Introduction (p. 379-380)

- Google runs batch jobs in the spare capacity of machines provisioned for latency-sensitive services. So most machines run many tasks (Fig. 1, p. 379).
- Interference happens in any shared processor resource, like caches and memory paths (p. 379).
- Real complaints from an internal survey: "latency for one task skyrocketed for the period during which a batch job was running on the machine" and 1/66 of a service's traffic at more than 200 ms instead of 40 ms for over an hour (p. 379). Engineers get paged for this.
- Options without CPI2 are bad: tolerate it, give the victim more resources (wasteful, and may not help since Linux does not manage caches), or give dedicated machines (more wasteful) (p. 379).
- Key idea: jobs have hundreds to thousands of similar tasks, so you can find statistical outliers (victims) and then look for the task causing it (antagonists, "even though the interference may be accidental") (p. 379-380).
- Four things automated: learn normal vs outlier; detect interference within a few minutes; find the antagonist with an online cross-correlation; optionally throttle or migrate it (p. 380).
- Contributions: CPI is a valid metric here; the system design; production evidence (p. 380).

### 2. Background (p. 380)

- Each task runs in its own cgroup with CPU and memory limits (p. 380). This is the same unit our Sock Shop containers use.
- 96% of tasks belong to jobs with at least 10 tasks; 87% to jobs with 100 or more (p. 380). This many-replica structure is what makes their statistics work. Sock Shop has one replica per service, so we cannot copy this.
- Scheduler does not oversubscribe latency-sensitive jobs but over-commits batch ones (p. 380).
- In one typical cluster, 7% of jobs are production priority and use about 30% of CPUs; non-production jobs use about another 10% (p. 380).
- Scope limits stated clearly: they do not try to find which processor resource is contended ("requires low-level hardware event profiling as well as human analysis"), and they do not handle network or disk interference (p. 380).

### 3. CPI as a metric (p. 381-382)

- Why CPI: cheap, on existing hardware, no app changes (p. 381).
- Four concerns and their answers (p. 381):
  - Does CPI track app behaviour? They show it does.
  - Instruction count per unit of work can change (JIT, synchronization). "In practice, we have not found this to be an issue." No data shown for this claim.
  - CPI is a symptom, not a root cause. Their answer: "it doesn't really matter: treating the symptom can restore good performance."
  - CPI misses network and disk interference. They agree.
- Fig. 2: a 2600-task batch job. Transactions per second and instructions per second correlate at 0.97 (p. 381).
- Fig. 3: web-search leaf node. CPI and request latency correlate at 0.97 over 24 hours (p. 381).
- Fig. 4: per-task correlation across two hardware platforms. Compute-heavy jobs 0.68 to 0.75. A root node correlates poorly because its latency depends on other nodes, not on its own CPU (p. 381-382).
- Fig. 5: mean CPI has a daily cycle, about 4% coefficient of variation over 5 days (p. 382).

#### 3.1 Collecting CPI data (p. 382-383)

- CPI = `CPU_CLK_UNHALTED.REF` / `INSTRUCTIONS_RETIRED`, counted together, per cgroup (p. 382).
- Why per cgroup: per-CPU counting mixes unrelated tasks that share a CPU; per-thread needs too much memory with thousands of threads (p. 382).
- Collected by a daemon with `perf_event` in counting mode (not sampling). 10 seconds of counting once a minute. Counters are saved and restored on a context switch between cgroups, costing "a couple of microseconds". Total CPU overhead under 0.1% (p. 382).
- Per-task record: job name, platform, timestamp, CPU usage, CPI (p. 382).
- Aggregation per job and per CPU type, because CPI differs by platform (p. 382-383).
- Table 1: example jobs have CPI 0.88 ± 0.09 (312 tasks), 1.36 ± 0.26 (1040 tasks), 2.03 ± 0.20 (1250 tasks) (p. 383).
- The "CPI spec" (mean, stddev) is recomputed every 24 hours (goal: hourly). Yesterday's data is weighted by about 0.9 (p. 383).
- No CPI management for jobs with fewer than 5 tasks or fewer than 100 samples per task (p. 383).

### 4. Identifying antagonists (p. 383-384)

- Pipeline: compare each task's CPI once a minute to the job's prediction; flag; if flagged often, correlate with suspects; then act (p. 383).

#### 4.1 Detecting performance anomalies (p. 383)

- Analysis runs locally on each machine to avoid a central bottleneck (p. 383).
- Fig. 7: CPI distribution of a web-search job, 450k samples, mean 1.8, stddev 0.16. Right-skewed. Generalized extreme value (GEV) fits best among normal, log-normal, Gamma, GEV (p. 383).
- Outlier: CPI above the 2σ point, "about 5% of the measurements" (p. 383).
- Ignore tasks using less than 0.25 CPU-sec/sec, because CPI can rise a lot when CPU use is near zero (p. 383).
- Anomaly only if flagged at least 3 times in a 5-minute window (p. 383).

#### 4.2 Identifying antagonists (p. 383-384)

- At most one identification attempt per second, so the analysis does not disturb the machine (p. 383).
- They reject an "active" scheme (throttle suspects one by one) because it hurts innocent tasks: "We'd rather the antagonist-detection system were not the worst antagonist in the system!" (p. 384).
- Passive method instead. Over a window (typically 10 min), take victim CPI samples c_i, its threshold c_threshold, and the suspect's CPU usage u_i normalized to sum to 1. For each time-aligned pair: if c_i > threshold add u_i·(1 − threshold/c_i); if below, add u_i·(c_i/threshold − 1). Result is in [-1, 1] (p. 384).
- Plain meaning: a suspect scores high if it was busy exactly when the victim was slow, and low if it was busy when the victim was fine.
- One analysis takes about 100 µs. A threshold of 0.35 "works well" (p. 384).
- Known weakness, stated by the authors: a group of antagonists that together hurt the victim but each have little effect (e.g., taking turns filling the cache) would be missed (p. 384).

### 5. Dealing with antagonists (p. 384)

- The antagonist may also suffer from the victim. Policy: prefer latency-sensitive jobs over batch (p. 384).
- Action: CPU hard-capping via CFS bandwidth control, e.g. 25 ms per 250 ms = 0.1 CPU-sec/sec. Applied for 5 minutes. 0.01 CPU-sec/sec for best-effort batch, 0.1 for others (p. 384).
- Automatic only if confident and the victim is eligible. If victim CPI stays high, analyse again; the capped suspect's correlation drops, so it will not be picked again (p. 384).
- Operators can cap suspects or kill and restart them elsewhere (manual "migration"). Not automatic because restarting costs recomputation and tens of seconds to load a binary (p. 384).
- All CPI and suspect data is logged and queryable with Dremel for "performance forensics" (p. 384).
- Table 2 parameters: some are design convenience or deliberately conservative; the 0.35 threshold comes from section 7 (p. 384-385).

### 6. Case studies (p. 385-387)

At this time most throttling was manual, by operators acting on CPI2's output (p. 385).

#### 6.1 Effectiveness of antagonist identification (p. 385-386)

- **Case 1 (16 May 2011):** victim CPI rose from 2 am to 5.0 at 2:30 am (threshold 2.0); 57 tenants on the machine. Top 5 suspects (Fig. 8a) have correlations 0.46, 0.44, 0.43, 0.39, 0.39. Video processing picked: highest score and the only batch job. An admin killed it; the victim recovered (p. 385).
- **Case 2 (26 Sep 2011):** 1 of 354 tasks above threshold 1.7; 42 other tenants; top-5 correlations 0.31 to 0.34 (below the later 0.35 threshold). Capped a best-effort batch job for about 15 min (15:35 to 15:49); victim CPI went from about 2.0 to about 1.0, and rose again after the cap ended (Fig. 9, p. 385).
- **Case 3 (26 May 2011):** CPI of a front-end swung between about 3 and about 10; 28 tenants; best correlation only 0.07, so no action. Cause: the "victim" itself had bimodal CPU use; high CPI matched low CPU use (Fig. 10). This false alarm is why the 0.25 CPU-sec/sec floor exists (p. 385-386).
- **Case 4 (4 Aug 2011):** threshold 1.05; 9 suspects (Fig. 11a), 8 latency-sensitive with correlations 0.66 down to 0.37, and the only batch job last at 0.36. First cap barely helped; second cut victim CPI from 1.6 to 1.3. Authors say the right action was to move the victim (p. 386).
- Authors' summary: correlation is "a good way to quantify the likelihood", and hard-capping is effective (p. 386).

#### 6.2 Antagonists' tolerance to hard-capping (p. 386-387)

- **Case 5:** a replayer batch job. Normally about 8 threads; under the cap the thread count jumps to about 80; after the cap it drops to 2 ("lame-duck mode") for tens of minutes, then back to 8 (Fig. 12). Victim CPI stays low during the cap and for a while after (p. 386).
- **Case 6:** a MapReduce worker survived the first cap but quit or was killed during the second (Fig. 13, p. 386-387).
- They capped to 0.01 CPU-sec/sec in these experiments; may be too harsh; feedback-driven capping is future work (p. 387).

### 7. Large-scale evaluation (p. 387-388)

- Measurement part is on all Google production machines. It finds antagonists at 0.37 per machine-day, "a few thousand times per day" in one cluster (p. 387).
- Enforcement is not widely deployed. So they evaluated by manually capping recently reported antagonists for 5 minutes and watching victim CPI. About 400 trials (p. 387).

#### 7.1 Is antagonism correlated with machine load? (p. 387)

- No. Antagonists appear at all machine utilization levels, and the damage size is not tied to utilization (Fig. 14a-c, p. 387).
- Fig. 14d: CPI (relative to job mean) is clearly higher when an antagonist was reported than when none was, with a long tail (p. 387).

#### 7.2 Accuracy of antagonist identification (p. 387-388)

- Ground truth definition: compare victim CPI when first reported vs during throttling. Drop larger than one CPI stddev = true positive; rise larger than one stddev = false positive; anything else = "noise" (p. 387).
- Production jobs score much better than non-production; non-production behaviour is less uniform (p. 387).
- Threshold 0.35 chosen from these results. In true positives, capping the top suspect cuts victim CPI to 0.82x (non-production) and 0.52x (production) (p. 388).
- Among memory metrics, L3 misses per instruction tracks the CPI improvement best, linear correlation 0.87 (Fig. 15c, p. 388). This hints that most of their interference is last-level cache / memory contention.
- Production true positive rate about 70%, flat above 0.35 (Fig. 16a, p. 388).
- Fig. 16b: do not declare an anomaly until victim CPI is at least 3 stddevs above the mean (p. 388). Note: Table 2 still uses 2σ.

#### 7.3 Benefits to victim jobs (p. 388)

- Relative CPI (during cap / before) is clearly below 1 over a wide range of degradation levels (Fig. 16c, p. 388).
- Median production victim CPI falls to 0.63x when the top suspect is capped, counting both true and false positives (Fig. 16d, p. 388).

### 8. Related Work (p. 388-389)

- Complements hardware cache monitoring and partitioning work; advantage is that it runs on today's commodity hardware (p. 388).
- Q-Clouds profiles apps standalone for a baseline (p. 388).
- Alameldeen and Wood argue IPC is a bad metric; the authors say this did not hold for their jobs (p. 388).
- App-level metrics (Mantri, PRESS, CloudScale) are more precise but need app changes (p. 388-389).
- Google-Wide Profiling samples on a tiny fraction of machines due to overhead; CPI2 uses counting mode and so runs everywhere (p. 389).
- Mars et al. detect when cache contention happens; CPI2 also says who causes it (p. 389).
- Kambadur et al. collect per-CPU ms-level samples and analyse offline; CPI2 is online (p. 389).
- Hard-capping chosen over Intel duty-cycle modulation, which is Intel-only and per core (p. 389).
- They deliberately do not probe the root cause (memory bandwidth, cache occupancy, etc.) and leave diagnosis to other tools (p. 389).
- Barker and Shenoy: disk and network interference on EC2 can degrade latency-sensitive apps by up to 75% (p. 389).
- TRACON predicts interference with ML trained on a workload generator; CPI2 trains on production data (p. 389).

### 9. Future Work (p. 389)

- Apply correlation-based antagonist identification to disk and network I/O.
- Feed antagonist pairs to the scheduler automatically (users rarely list them by hand).
- Feedback-driven capping that keeps victim degradation just under a limit; also page coloring, hardware cache partitioning, affinity placement.

### 10. Conclusion (p. 389)

- Restates: CPI is a reasonable indicator; pipeline plus local analysis; automatic capping; deployed fleet-wide. Claims operators have "a greatly reduced load tracking down transient performance problems" (p. 389), with no number given.

### Acknowledgements and References (p. 390-391)

- Thanks Stephane Eranian for per-cgroup perf counters in Linux and Paul Turner for CPU bandwidth control (p. 390). Shows that the mechanism depends on kernel features (per-cgroup perf events, CFS bandwidth control) that Docker also uses.
- 43 references. Useful follow-ups for us: [37] Turner et al., CPU bandwidth control for CFS; [23] Mars et al., contention-aware execution; [21] Kambadur et al., interference between live datacenter apps; [11] Dean and Barroso, The tail at scale.

## Tables and figures explained

All figures and both tables were viewed as page images.

- **Fig. 1 (p. 379):** CDFs of tasks and threads per machine. Reading the curve, roughly half the machines run more than about 8 tasks, and almost all run under 50; thread counts reach several thousand. Meaning: co-location is the norm, so interference is a common risk, not an edge case.
- **Fig. 2 (p. 381):** batch job, TPS vs IPS over 2 hours, normalized to the minimum. Both move together, including a drop at about 70 min; r = 0.97. Meaning: for this job, instructions per second is a good proxy for useful work. One job only.
- **Fig. 3 (p. 381):** web-search leaf, CPI and latency over 24 h; r = 0.97. Latency swings up to about 2x while CPI swings up to about 1.4x. So a small CPI rise maps to a bigger latency rise. Meaning: CPI is a sensitive early sign for CPU-bound services.
- **Fig. 4 (p. 382):** per-task scatter, two hardware platforms in two colours. Leaf and intermediate nodes show clear trends (r 0.68 to 0.75); the platforms sit on separate lines, which is why CPI is modelled per CPU type. Root node is a cloud: its latency is not its own CPU's doing.
- **Fig. 5 (p. 382):** 5 days of mean CPI, daily cycle between about 1.6 and 1.9; 4% coefficient of variation. Meaning: a fixed threshold over a day is acceptable but not perfect; they recompute the spec daily.
- **Fig. 6 (p. 382):** pipeline diagram. Agents on machines send samples to an aggregator; specs go back through the cluster scheduler; detection is local.
- **Table 1 (p. 383):** three jobs with CPI stddev of 10% to 19% of the mean. Meaning: replicas of one job really are similar, so a 2σ band is narrow enough to catch interference.
- **Fig. 7 (p. 383):** 450k samples, mean 1.8, σ 0.16, right tail. The µ+2σ line is at about 2.12. GEV fits best. Meaning: bad performance is more common than unusually good performance, so the upper tail is where interference shows.
- **Table 2 (p. 385):** all defaults: 10 s sample per minute; per job × CPU type; spec every 24 h; ≥0.25 CPU-sec/sec; 2σ; 3 hits in 5 min; correlation 0.35; cap 0.1 CPU-sec/sec for 5 min.
- **Fig. 8 (p. 385):** Case 1. Suspect scores are tightly packed (0.39 to 0.46). The victim CPI and the batch job's CPU usage rise together from 2:05 to 2:10. Meaning: the ranking margin is small; the decision really came from the "only batch job" policy, not from a clear statistical winner.
- **Fig. 9 (p. 385):** Case 2. During the grey cap window the antagonist's CPU drops from about 4.5 to near 0 and the victim's CPI falls to about 1.0, then both climb back. This on/off test is the strongest kind of evidence in the paper: an intervention, not just a correlation.
- **Fig. 10 (p. 386):** Case 3. CPI jumps to about 12 exactly when the task's own CPU use falls to near 0. Meaning: CPI is not meaningful for an idle task; a self-inflicted pattern can look like interference.
- **Fig. 11 (p. 386):** Case 4. The batch suspect ranked last of 9. Two caps; the first changes little, the second a bit. Meaning: when the main suspects are protected jobs, capping the only eligible job does not fix the victim.
- **Fig. 12 (p. 386):** Case 5. Antagonist thread count spikes to about 70 to 80 during each cap, then falls to about 2 for a long time. Victim CPI drops from about 2.4 to about 1.4 and stays low after the first cap. Meaning: capping changes the antagonist's behaviour after the cap too, so "before vs after" comparisons are not clean.
- **Fig. 13 (p. 387):** Case 6. The MapReduce worker's CPU goes to 0 in the second cap and does not return. Victim CPI stays near 1.2 to 1.5.
- **Fig. 14 (p. 387):** (a) correlation scores spread between about 0.2 and 0.7 at all machine utilizations; (b) utilization when an antagonist was found ranges widely, median roughly 55-60% by eye; (c) victim normalized CPI mostly 1x to 3x with outliers up to about 10x, at any utilization; (d) the "with antagonist" CDF sits clearly right of the "without" CDF. Meaning: interference is not a "busy machine" problem. A machine at 30% utilization can still have a noisy neighbor. This matters for us: machine-level CPU% is not enough to rule it out.
- **Fig. 15 (p. 388):** (a) production true-positive rate rises from about 60% at threshold 0.2 to about 79% at 0.45-0.5; production false positives about 5%. Non-production true positives stay under 10%, false positives about 1-2%. Since true + false is far below 100%, most non-production trials (about 90%) fall in the "noise" bucket. The paper does not discuss this. (b) relative CPI in true positives: about 0.8 (non-production) and about 0.52 to 0.6 (production). (c) relative L3 misses per instruction vs relative CPI, r = 0.87. Meaning: the identifier is useful mainly for uniform production jobs, and the fix works through the last-level cache.
- **Fig. 16 (p. 388):** production only. (a) true positives about 72% to 80% from threshold 0.35 to 0.5, false about 5%; the text says "~70%". (b) at only 2σ of victim CPI increase, true positives are about 25%; they reach about 70% at 6σ and above. So small CPI deviations are mostly not caused by the identified suspect. (c) relative CPI mostly below 1 at all degradation levels, some points above 1. (d) median relative CPI 0.63; a visible tail above 1 (the victim got worse while the suspect was capped).

## Key findings to cite (with page numbers)

- CPI tracks application throughput and latency with r = 0.97 for a batch job and a web-search leaf (p. 381).
- CPI per task: per-cgroup counting of `CPU_CLK_UNHALTED.REF` / `INSTRUCTIONS_RETIRED`, 10 s every minute, under 0.1% CPU overhead (p. 382).
- Outlier rule: above mean + 2σ, at least 3 times in 5 minutes, only if the task uses ≥ 0.25 CPU-sec/sec (p. 383).
- Antagonist rule: weighted time correlation of suspect CPU usage with victim CPI excess over a 10-minute window; threshold 0.35; about 100 µs per analysis (p. 384).
- Antagonists found at 0.37 per machine-day across Google's production fleet (p. 387).
- Interference is not correlated with machine CPU utilization (p. 387).
- About 70% true-positive rate for production jobs at threshold 0.35 (p. 388).
- Capping the top suspect: victim CPI to 0.52x (production) and 0.82x (non-production) in true positives (p. 388); median 0.63x over all production trials (p. 388).
- L3 misses per instruction is the memory metric most correlated with the CPI improvement, r = 0.87 (p. 388).
- An anomaly should be declared only at ≥ 3σ CPI increase (p. 388).

## Quotable sentences

> "Linux has few defenses against performance interference in shared resources such as processor caches and memory buses" (p. 379)

> "latency for one task skyrocketed for the period during which a batch job was running on the machine" (p. 379, quoting an internal survey)

> "CPI only shows a symptom, not the root cause. Yes, but it doesn't really matter: treating the symptom can restore good performance." (p. 381)

> "We'd rather the antagonist-detection system were not the worst antagonist in the system!" (p. 384)

> "a good correlation means the suspect is highly likely to be a real antagonist rather than an innocent bystander." (p. 384)

> "Antagonism is not correlated with machine load: it happens fairly uniformly at all utilization levels" (p. 387)

> "CPI2 focuses on managing the effects of interference and leaves detailed diagnostics to other tools." (p. 389)

## Methodology weaknesses and things glossed over

- **Ground truth comes from the intervention, not from an independent label.** A "true positive" just means the victim's CPI fell by more than one stddev during the 5-minute cap (p. 387). Normal CPI drift (Fig. 5 shows a daily cycle) or the antagonist's own phase change could cause that. There is no control trial (cap a random co-tenant, or cap nobody) to show the base rate of "improvement by chance".
- **The "noise" bucket is never sized.** For non-production jobs, true positives are under 10% and false positives about 2% (Fig. 15a, p. 388), so roughly 90% of trials are inconclusive. For production, about 20-25% are noise. The text reports only "~70%" and the improvement numbers.
- **No false-negative rate.** They never check victims where no antagonist was found, or antagonists that were missed.
- **Threshold tuned and reported on the same data.** The 0.35 threshold and the 3σ advice come from the same ~400 trials used to report accuracy (p. 384, 388). No held-out set. This is exactly the leakage our frozen dev/test protocol avoids.
- **Split of the ~400 trials not given** (how many production vs non-production, how many above 0.35). Fig. 15 notes they "did not collect antagonist correlation values larger than 0.4 for non-production jobs" (p. 388).
- **No baseline method.** It is not compared to simple rules like "cap the top CPU user" or "cap the newest task". So we do not know how much the correlation formula adds over raw CPU share.
- **Case studies are hand-picked** ("four representative case studies", p. 385). Case 2's top score (0.34) is below the final 0.35 threshold, and Case 1's choice was decided by the batch-only policy with a 0.02 margin over the next suspect.
- **Inconsistent outlier threshold.** Table 2 uses 2σ (p. 385); section 7.2 says to wait for at least 3σ (p. 388). They do not say whether the deployed system changed.
- **"2σ ≈ 5%" assumes a normal shape,** but they themselves show the distribution is skewed (GEV, Fig. 7, p. 383). The true tail fraction is not checked.
- **Correlation is confounded by shared load.** Co-tenants driven by the same daily traffic will all correlate with victim CPI. Case 4 shows 8 latency-sensitive suspects all at 0.37 to 0.66 (p. 386). The method cannot tell co-movement from causation, which is why the cap test is needed.
- **Only CPU and only cache/memory-level interference.** CPI by design cannot see time spent waiting in the run queue (a waiting task retires no instructions and spends no cycles). Their "CPU interference" is a slower CPU while running, not less CPU time. This is a different mechanism from scheduler contention.
- **Relies on many identical replicas** (≥5 tasks, ≥100 samples, p. 383). Does not apply to small deployments with one replica per service.
- **Proprietary data, no artifact.** Nothing can be reproduced. Operator workload reduction (p. 389) is claimed with no number.
- **CPI validity claim on JIT and synchronization** ("we have not found this to be an issue", p. 381) has no data behind it. Spin locks or JVM warm-up change instruction mix and would move CPI without interference.

## Open questions the paper leaves

- How much of real co-tenant harm is run-queue waiting (scheduler) vs slower execution (cache/memory)? CPI2 sees only the second. Our kernel traces see the first (sched_switch waits). We could answer this for our `noisy_neighbor` runs if we also record per-thread cycles and instructions.
- Does the correlation rule beat simple baselines like "the newest high-CPU process" (our `cpu_newcomer.py`)? Yes, we could test this on our labelled runs, where the aggressor is known.
- What is the false-negative rate? Our labelled dataset can measure it directly, since we know every injected aggressor.
- Can the method name the contended resource (L3, memory bandwidth, SMT sibling)? They leave it to "other tools". A blueprint with counter contexts could try.
- Does correlation still work for groups of small antagonists (p. 384)? Our recipe uses 2 or 4 `stress-ng-cpu` processes, which is a small group; our tool groups by process name, which partly covers this.
- Does it work in a single-replica microservice app? Not tested; our Sock Shop setting is that case.

## How we can use it

- **Related-work sentence (draft):** "Zhang et al. (2013) detect CPU interference in Google's shared clusters by flagging tasks whose cycles per instruction exceed their job's normal range, and name the antagonist by correlating co-tenant CPU usage with the victim's slowdown. Their signal is a hardware counter averaged over many replicas; our blueprints work from a single kernel trace and find the aggressor from who held the CPU while the victim waited."
- **Expert knowledge encoding:** CPI2 encodes the know-how as fixed thresholds and a policy (Table 2, "prefer latency-sensitive over batch", p. 384-385), inside an automatic controller. There is no written procedure an operator or LLM reads. Our blueprint is the opposite: the procedure, the alternative causes and the limits are written for an agent, and tools give verdict lines. CPI2's Case 3 (self-inflicted CPI) and Case 4 (wrong eligible suspect) are exactly the kind of "problems that look similar" a blueprint should list.
- **Method to borrow:**
  - The suspect-scoring formula (p. 384) as a tool for the `noisy_neighbor` blueprint: per time bin, victim's CPU wait time (instead of CPI) vs each other process group's on-CPU time. It is cheap and gives a ranked list with a score in [-1, 1]. It complements our "newcomer" rule, which only checks arrival.
  - The 0.25 CPU-sec/sec floor idea: do not judge a victim's slowdown in bins where it barely runs.
  - "3 hits in 5 minutes" style persistence check before declaring a fault.
  - Validation by intervention (cap the suspect, see recovery). We cannot do this on recorded traces, but our injection on/off windows play the same role: the waits should rise when the aggressor starts and fall when it stops.
- **Kernel events and signals a `noisy_neighbor` blueprint should check (implied by this paper):**
  - `sched_switch` (prev_state, next_tid/comm) and `sched_wakeup`/`sched_waking`: victim run-queue wait = time from wakeup to the next switch-in. This is the scheduler side CPI2 cannot see. Also who is switched in on the victim's CPU while it waits (the aggressor).
  - `sched_stat_runtime` (if enabled) or summed on-CPU time from `sched_switch`: per process group CPU usage per time bin. This is the u_i series in CPI2's correlation (p. 384).
  - Per-bin victim on-CPU time: needed for CPI2's "≥ 0.25 CPU-sec/sec" filter (p. 383) to drop self-inflicted cases like Case 3.
  - `sched_process_fork`/`sched_process_exec`/`sched_process_exit`: when the suspect arrives and leaves; also thread-count bursts like Case 5 (p. 386).
  - `sched_migrate_task`: the victim being pushed between CPUs by the newcomer.
  - cgroup / container identity of each task (LTTng `cgroup_ns` or similar context, or the statedump): CPI2 works per cgroup (p. 382); we need the same grouping to name the aggressor container rather than a process name.
  - `power_cpu_frequency`: CPI2 notes CPI is a function of platform and clock speed (p. 381); a frequency drop can mimic a slower victim. Already in our profile (`power_*`).
  - Optional, the CPI2 signal itself: LTTng per-thread perf counter contexts, e.g. `lttng add-context -k -t perf:cpu:cycles -t perf:cpu:instructions` (and a cache-miss counter such as `perf:cpu:cache-misses`, close to the paper's L3 misses per instruction, p. 388). The delta between a thread's switch-in and switch-out gives its CPI per time slice. This would catch cache/memory-bandwidth neighbors that do not steal run-queue time. I am not sure GCP n2 VMs expose the PMU to the guest; this must be checked on a VM before adding it to `kernel_profile.sh`.
  - Note: our current profile (`kernel_profile.sh` v5.1) has `sched_*` and `power_*` but no perf counter contexts. So today our traces can only show the run-queue form of a noisy neighbor, not the cache form CPI2 targets.
- **Compare with our results:** CPI2 gets about 70% true positives for production jobs with no held-out check (p. 388). Our `cpu_newcomer.py` gets 10/10 and 0/294 false alarms for `anomaly_cpu`, but its MACHINE NOT FULL verdict fires on 16/16 `noisy_neighbor` and 66 other runs (Blueprint/latency/2_noisy_neighbor/RESULTS.md). Different settings (labelled injections vs production), so not directly comparable, but both show that naming "a busy co-tenant" is easy and proving it caused the harm is hard.
- **Threats a reviewer could raise against us, based on this paper:**
  - "Your noisy neighbor is only scheduler contention. Real co-tenant harm at Google is cache and memory interference (L3 r = 0.87, p. 388), which a kernel trace without counters cannot see." We should state this limit, or add counter contexts.
  - "Machine utilization does not predict interference (p. 387)." Our blueprint uses machine idle share in its verdict (FILLS vs NOT FULL); we must not imply low utilization rules out a neighbor.
  - "Correlation picks bystanders under shared load (Case 4)." Our newcomer rule has the same risk with 66 non-noisy runs reading MACHINE NOT FULL.
  - "Only stress-ng aggressors." CPI2's antagonists were real workloads (video processing, MapReduce, simulations) whose behaviour changes under pressure (Case 5, 6).
- **Weakness or reviewer comment of ours it helps fix:** {no PLAN.md ids given in the brief; to map later}

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

- Direct link to the `noisy_neighbor` and `anomaly_cpu` blueprints: same problem (co-tenant CPU harm), same vocabulary (victim, antagonist/aggressor), same unit (cgroup).
- Data modality differs: CPI2 uses hardware performance counters through `perf_event`, per cgroup, in counting mode (p. 382). No kernel trace, no logs, no app traces. The paper even notes that counters are saved/restored at each context switch between cgroups (p. 382), which is the same point where LTTng `sched_switch` fires; this is the natural place to join the two.
- Low-overhead always-on monitoring (under 0.1%, p. 382) vs our full LTTng trace on demand: a reviewer may ask about our tracing overhead in comparison.
- RCA style: CPI2 is a fixed statistical detector plus automatic actuator, not an agent. It explicitly leaves "detailed diagnostics to other tools" (p. 389). Our agent with blueprints is one such diagnostic tool, so this paper motivates our work: the detector tells you a victim exists; the blueprint explains why.

## To verify

- DOI (not printed in the PDF). Likely ACM DL; check before citing.
- Full proceedings title (e.g., "Proceedings of the 8th ACM European Conference on Computer Systems") is not printed; only "Eurosys'13" appears (p. 379).
- Whether GCP n2 VMs expose hardware counters (vPMU) to guests, before planning any LTTng perf-counter context.
- Figure values read by eye from plots (Fig. 1, 14b, 15a/b, 16a/b) are approximate.

## Terms

- CPI (cycles per instruction): how many CPU clock cycles a program needs on average to finish one instruction; higher means it runs slower per instruction.
- IPC (instructions per cycle): the inverse of CPI.
- Hardware performance counter: a register in the CPU that counts events such as cycles, retired instructions or cache misses.
- Counting mode vs sampling mode: counting mode just adds up events over a period (cheap); sampling mode records where the program was every N events (costlier, gives profiles).
- `perf_event`: the Linux kernel interface for reading hardware and software performance counters.
- Retired instruction: an instruction the CPU has fully completed (not cancelled by speculation).
- Victim: the task whose performance drops because of a neighbour.
- Antagonist: the co-located task causing the drop, even if not on purpose; our blueprints call it the aggressor.
- Co-tenant / co-location: different jobs or containers sharing one physical machine.
- Performance isolation: keeping one workload's speed independent of what other workloads on the machine do.
- Last-level cache (L3): the largest on-chip cache, shared by all cores; a common place for neighbours to interfere.
- CPI spec: CPI2's learned normal CPI (mean and stddev) for one job on one CPU type.
- Generalized extreme value (GEV) distribution: a skewed probability distribution with a long tail, used to model maxima; it fit CPI data best.
- Hard-capping (CPU bandwidth control): a cgroup limit that lets a task run only a set amount of CPU time per period (e.g., 25 ms per 250 ms).
- CPU-sec/sec: CPU seconds used per wall-clock second; 1.0 means one full core.
- Lame-duck mode: a state where a service stays up but stops taking new work and hands it to others.
- Straggler: a slow task that delays the end of a parallel job.
- Relative CPI: victim CPI while the suspect is capped divided by CPI before the cap; below 1 means the cap helped.
- Coefficient of variation: standard deviation divided by mean, a unit-free measure of spread.
- Duty-cycle modulation: an Intel hardware feature that throttles a core by gating its clock for short periods.
