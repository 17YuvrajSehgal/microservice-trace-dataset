# A Deep Dive into DNS Query Failures (Yang, Li and Tyson, USENIX ATC 2020)

## Citation

- **APA:** Yang, D., Li, Z., & Tyson, G. (2020). A Deep Dive into DNS Query Failures. In *Proceedings of the 2020 USENIX Annual Technical Conference* (pp. 507-514). USENIX Association. https://www.usenix.org/conference/atc20/presentation/yang
- **In-text:** (Yang et al., 2020)
- **PDF:** `research-docs/papers/blueprint-references/11 dns-delay/A Deep Dive into DNS Query Failures.pdf`
- **Version:** Published (USENIX open-access proceedings PDF, with a cover page). The PDF has 9 pages: PDF page 1 is the USENIX cover, PDF pages 2-9 are proceedings pages 507-514. **All page numbers below are the printed proceedings page numbers** (PDF page = printed page minus 505).
- **Cite key:** yang2020dnsfailures

```bibtex
@inproceedings{yang2020dnsfailures,
  author    = {Donghui Yang and Zhenyu Li and Gareth Tyson},
  title     = {A Deep Dive into DNS Query Failures},
  booktitle = {2020 USENIX Annual Technical Conference},
  year      = {2020},
  pages     = {507--514},
  publisher = {USENIX Association},
  isbn      = {978-1-939133-14-4},
  url       = {https://www.usenix.org/conference/atc20/presentation/yang},
  doi       = {}
}
```

First author and year confirmed from the paper: Donghui Yang, 2020 (p. 507 and cover page).

## Why it matters for our paper (2-4 lines)

A background and mechanism reference for blueprint 21 `dns_delay` (and 52 `dns_delay_jvm`, 72 `wrong_dns`). It shows that DNS failures are common in real traffic (13.5% of queries, p. 507) and that they depend on the resolver, the record type (A vs AAAA) and the domain. It is a network-side, passive-log study. It does not look at timeouts, delays or the host, and it explicitly cannot see queries that got no answer (p. 508), which is exactly our fault. So it motivates "DNS is a real failure source" in the intro or the blueprint background. It does not give us a diagnosis method.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Empirical measurement study (short paper, 6 pages of text) |
| Data source | Passive DNS logs from Deep Packet Inspection (DPI) boxes in 3 Chinese ISPs; one log per resolver-to-user DNS response (p. 508) |
| Scope (country, system, domain) | China, ISP access networks, Internet DNS (recursive resolvers to end users) |
| Period | February 2018: 14 samples, every other day, each 10 minutes long (p. 508) |
| Sample size (N, unit) | 3,085,998,589 response logs; 2,811,010,890 after removing likely NXDOMAINs, from 37,070,965 user IPs to 246,991 resolvers (p. 508) |
| Main method | Mark a response "failed" if it has no valid record of the asked type; break failure rates down by record type, domain, resolver, TLD, hosting subnet (pp. 508-512) |
| Evaluation (metric, baseline) | Descriptive only: success rate = 1 minus failed/all (p. 509). No baseline, no model, no statistical tests |
| Main finding (one line, with number) | 13.5% of queries fail; A fails 6.9%, AAAA fails 64.2% (pp. 507-508, 512) |

## Section-by-section notes

### Abstract (p. 507)

- Claims the "largest ever study into DNS activity", 3B queries (p. 507).
- 13.5% of DNS queries fail (p. 507).
- Big IPv4 vs IPv6 difference. A few domains with high failure rates get many queries, so they dominate failures. Malicious domains are a big part of this. Resolver success rates differ, because they serve different domains and because their infrastructure differs (p. 507).

### 1. Introduction (pp. 507-508)

- DNS is a critical dependency. Example: the 2016 Dyn DDoS made Netflix and Visa unreachable even though those services were up (p. 507). This is a good "a dependency fails, the service looks broken" example.
- Past work studied root servers and NXDOMAIN (non-existent domain) answers. This paper focuses on failures **not** caused by NXDOMAIN, i.e. failures from DNS infrastructure (p. 507).
- Key findings listed (pp. 507-508):
  - 86.2% of queries are A (IPv4), 10.4% AAAA (IPv6), close to 2012 numbers (pp. 507-508).
  - A failure rate 6.9%. AAAA failure rate 64.2%, "almost 3 times of that in 2012" (p. 508). About 60% of domains do not support AAAA (p. 508).
  - Heavy-tailed failures: a handful of domains cause most failures. 20% of local resolvers never resolved an AAAA query (p. 508).
  - New gTLD domains and IDNs have success rates about 10% lower than established domains, mainly due to malicious domains; malicious new gTLD domains make 73.7% of all new gTLD queries; none of them resolve today (p. 508).
- They mention Happy Eyeballs as a reason AAAA failure may be "understandable" (p. 507). Happy Eyeballs means clients ask A and AAAA together and use whichever works.

### 2. Dataset (p. 508)

- Each log: anonymized user IP, BGP prefix, ASN, resolver IP, query type, all resource records, timestamp **in seconds**, and a flag if the resolver and user share a /24 (p. 508). CNAME chains are followed to the final record.
- No IPv6 addresses for users or resolvers were seen; only in AAAA answers (p. 508).
- Failure definition: for A, AAAA, PTR, MX (99.5% of queries), a response fails if it does not contain at least one record of the asked type for the asked name (p. 508).
- **No response code in the data.** They cannot tell NOERROR from NXDOMAIN or SERVFAIL. Heuristic: drop every domain that never succeeded once in the whole dataset, as "likely NXDOMAIN" (p. 508).
- Caveats they admit (p. 508):
  - The heuristic keeps domains that worked once and later became NXDOMAIN.
  - "our dataset does not allow us to inspect failed queries that did not trigger a response (e.g. due to packet loss)" (p. 508). This is the key gap for us.
  - A valid answer does not mean the IP is correct (manipulation, interception). Censored domains still return valid addresses in their tests, so censorship does not show up as failures (p. 508).
  - Data is China-only; they argue DNS infrastructure is global so findings transfer (p. 508).
- Ethics: ISP-collected, anonymized with Crypto-PAn, processed in a secure silo by the first author (p. 508).

### 3. Exploring DNS Query Failures (pp. 508-511)

**3.1 A Primer on DNS Failures (pp. 508-509).** Table 1: query mix and success rate per type. A is 86.2% of queries with 93.1% success; AAAA 10.4% with 35.8%; PTR 2.8% with 40.4%; MX 0.1% with 82.9% (p. 509).

**3.2 Failures Across Domains (p. 509).**
- A: 93.7% of domains have success above 95%. Bottom 0.1% of domains are below 5%. Keeping only domains with at least 100 requests: 84.9% above 95%, but 7% below 50% (p. 509).
- AAAA: only 34.3% of domains above 95%; with at least 100 requests only 7.8% above 95%, and about 60% never resolved (p. 509).
- Figure 2: failures are concentrated on few domains (log-log rank plot). Figure 3: top 50K domains by failure rate, classified with the Webroot Brightcloud API. Proxy (99.0% failure), Edu (88.4%), P2P (87.9%) on top. Edu is high because of one domain, clock.cuhk.edu.hk, the third most failed domain (p. 509). For 8 of 11 categories, over 80% of failures come from the top 3 second-level domains (p. 509).

**3.3 Failures Across Resolvers (pp. 509-510).**
- Figure 4 (resolvers with at least 100 queries): about half of resolvers have almost no A failures; 60% of resolvers resolve only 20% of AAAA queries; about 20% never resolve AAAA (p. 510).
- Public resolvers (Table 2): GoogleDNS handles the most public-resolver traffic (333.4M A queries, 90.7% success). DNSPOD has 99.6% A success; OpenDNS only 86.3%. AAAA success is low everywhere, from 14.5% (114DNS) to 61.8% (360DNS) (p. 510).
- Cause 1, different query mixes: cosine similarity of per-resolver domain volume vectors is low (Figure 5); 114DNS serves many Akamai domains, AliDNS many Alibaba domains (p. 510).
- Cause 2, infrastructure: for domains shared by two resolvers, compare success rates (Figure 6). 114DNS and ISP resolvers are more likely to fail on the same domain; DNSPOD and 360DNS succeed more (p. 510). They say this "partially explains" Table 2.

**3.4 Failures Across TLDs (pp. 510-511).**
- 611,769 new gTLD domains and 79,705 IDNs (p. 510). Table 3: new gTLD 79.3% success, IDN 66.6%; for AAAA both about 26% (p. 511).
- .lol 20.3% success vs .com 83.0% (p. 511).
- Hosting: 113,539 IPs for new gTLDs on 29,047 /24 segments; 11,729 IPs for IDNs on 5,635 /24s (p. 511). Figure 7 shows a few /24s host very many domains.
- Table 4 (top 5 subnets, new gTLD): e.g. Enzu subnet 23.245.136.0/24 got 201.9K queries for 195.9K FQDNs, 0 resolvable in Sept 2019; 80% of its SLDs are blacklisted (VirusTotal or Qihoo 360) (pp. 511-512). Queries close to FQDN count means short-lived names. 73.7% of these queries go to malicious domains (p. 511).
- Figure 8: most malicious SLDs are asked from only 1-2 BGP prefixes, except subnet 3 (dozens). Figure 9: subnets map to different TLDs (p. 511).

### 4. Implications on Systems Design (pp. 511-512)

- Active measurement system: probe resolvers for AAAA support, probe domains for AAAA support, measure per-resolver success to pick a better resolver (p. 511).
- Localization (Table 5): share of queries sent to a server in the user's own AS, when that was possible. 360DNS 98.0%, AlibabaDNS 95.9%, 114DNS 91.2%, but GoogleDNS 64.6% and OpenDNS 43.8% (p. 512). So foreign public resolvers often send Chinese users to far-away servers.
- Malicious new gTLD detection: 93.0% of malicious SLDs have length 4 (Table 6, p. 512), so name-length features used for old TLDs will not work; suggest query frequency, FQDNs per SLD, resolved IPs and ASes as features (p. 512). Not built, only proposed.

### 5. Conclusion (p. 512)

- Repeats 6.9% A and 64.2% AAAA failure; over half of domains and 20% of local resolvers do not support AAAA; public resolvers affect failures and mapping accuracy; malicious volatile domains raise failure rates (p. 512).
- No future-work section beyond the two proposed systems. No limitations section beyond the caveats in Section 2.

### Acknowledgement and References (pp. 512-514)

- Funding from Chinese national programs; corresponding author Zhenyu Li (p. 512). 26 references (pp. 513-514).

## Tables and figures explained

- **Table 1 (p. 509).** Success rate per query type. A at 93.1% means roughly 1 in 15 IPv4 lookups returns no usable address even after removing likely typos. AAAA at 35.8% means most IPv6 lookups come back empty. Most of these are probably "the name exists but has no IPv6 address", not a broken server, because the data has no response codes to tell these apart. Note the tension: the intro says A failure is 6.9% (= 93.1% success, consistent), and AAAA failure 64.2% (= 35.8%, consistent).
- **Figure 1 (p. 509, seen as image).** CDF of per-domain success rate. Red A lines stay near 0 until success rate 0.9-1.0, so almost all domains are reliable for A. Blue AAAA lines jump to about 0.6 at success rate 0, meaning about 60% of domains never get an AAAA answer.
- **Figure 2 (p. 509, seen).** Log-log rank plot. The top-ranked domain holds roughly 10^-1 (10%+) of all A failures; the curve falls steeply. Meaning: a few domains carry most failures, so an aggregate failure rate says more about popular broken domains than about the system.
- **Figure 3 (p. 509, seen).** Stacked bars of how much of each category's failures come from its top 3 SLDs. Proxy, Edu, Hunting are nearly all one domain. So "category" here mostly means "one domain".
- **Figure 4 (p. 510, seen).** Per-resolver success CDF. A curve hugs the right edge (most resolvers near 100%). AAAA curve rises fast: about 0.2 of resolvers at 0 success.
- **Figure 5 (p. 510, seen).** Heatmap; most off-diagonal cells are pale (low similarity), only ISP and Others are similar to each other. Different resolvers see different domains, so their raw success rates are not comparable.
- **Figure 6 (p. 510, seen).** CDF of success-rate difference on shared domains. Most mass is at 0 (same domain, same result). 114DNS has the longest left tail (worse), DNSPOD and 360DNS sit slightly right. The effect is small for most domains; it is a tail effect.
- **Table 2 (p. 510).** Queries and success per public resolver. "Others" (2.1B A queries) is most of the data, so the named public resolvers are a small slice. OpenDNS A success 86.3% vs DNSPOD 99.6% is a 13-point gap, but partly from different domain mixes (Fig. 5).
- **Table 3 (p. 511).** New gTLD 79.3% and IDN 66.6% total success, vs 86.5% overall (100 minus 13.5). AAAA is about 26% for both, similar to overall AAAA.
- **Figure 7, Table 4, Figure 8, Figure 9 (pp. 511-512, seen).** Hosting concentration and malicious subnets. Not related to our work.
- **Table 5 (p. 512).** Localization share per resolver; GoogleDNS 64.6% and OpenDNS 43.8% vs Chinese resolvers 91-98%. This is about wrong (far) answers, a latency cause, not a failure.
- **Table 6 (p. 512).** 93.0% of malicious SLDs are 4 characters long.

## Key findings to cite (with page numbers)

- 13.5% of DNS queries fail in 3B real queries (p. 507).
- A queries fail 6.9%, AAAA 64.2% (pp. 508, 512).
- About 60% of domains do not support AAAA; 20% of local resolvers never resolved AAAA (p. 508).
- Failures are heavy-tailed: a handful of domains cause most failures; in 8 of 11 categories, over 80% of failures come from the top 3 SLDs (pp. 508, 509).
- Resolver choice changes success: same domains fail more on 114DNS and ISP resolvers than on DNSPOD and 360DNS (p. 510).
- The authors could not see queries that got no response, e.g. from packet loss (p. 508).

## Quotable sentences

> "Nearly all Internet-connected applications depend on DNS. As such, it is a critical dependency, whose failure has the potential to create global Internet outages." (p. 507)

> "our dataset does not allow us to inspect failed queries that did not trigger a response (e.g. due to packet loss)." (p. 508)

> "The success rates also vary greatly across resolvers due to the differences in the domains that they serve and the infrastructure reliability." (p. 507)

## Methodology weaknesses and things glossed over

- **No response codes.** "Failure" mixes NODATA (name exists, no record of this type), SERVFAIL, REFUSED and late NXDOMAIN. The 64.2% AAAA "failure" is probably mostly NODATA, which is a normal answer, not a fault. Calling it "failure" inflates the headline 13.5%.
- **The NXDOMAIN heuristic is crude.** A domain that succeeded once is kept forever (they admit this, p. 508). The volatile malicious domains in Section 3.4 are exactly that case, so part of the "malicious domains cause failures" story may be NXDOMAINs they meant to exclude.
- **No timeouts, no lost queries, no latency.** Only answered queries are seen (p. 508). The most user-visible DNS problem, a slow or lost lookup, is out of scope. Timestamps are in seconds, so no delay analysis is possible.
- **Retries and Happy Eyeballs are not modelled.** A user's failed AAAA plus successful A is counted as one failure, although the user saw no problem. No per-user or per-lookup session view.
- **Short, sampled window.** 14 x 10 minutes in one month of 2018 (p. 508). No time-of-day or day-to-day variation is shown.
- **Descriptive only.** No confidence intervals, no tests, no causal analysis. "Resolvers have an impact" rests on Fig. 6 eyeballing.
- **Generalization from China** is argued, not shown (p. 508). Public-resolver results (e.g. GoogleDNS localization) are China-specific.
- **"Largest ever"** is stated "to the best of our knowledge" (p. 508); no comparison table.

## Open questions the paper leaves

- How many real DNS problems are timeouts or lost queries rather than empty answers? Our dns_delay runs answer this only for a lab case (60% loss), not in the wild.
- What does a DNS failure cost the application (extra latency, retries, user-visible errors)? Our kernel traces can measure the per-lookup cost on the host (timeout length, resends, blocked thread time). This is a real gap we could speak to.
- How do client resolver settings (timeout, attempts, parallel A/AAAA) shape what users see? Not addressed; our blueprint sees the client side directly.

## How we can use it

- **Related-work sentence (draft):** "DNS is a common dependency failure: in 3B queries from three ISPs, 13.5% of DNS queries did not return a usable answer (Yang et al., 2020). Such network-side studies only see answered queries; lost queries and the time an application waits for them are visible only on the host, which is what our kernel-trace blueprint measures."
- **Method to borrow:** Split by record type. A and AAAA behave very differently; a blueprint should report A and AAAA lookups separately and not treat a fast empty AAAA answer as a fault. Also: check whether failures concentrate on one name or one resolver before blaming "the resolver" (heavy tail, p. 509).
- **Compare with our results:** Their failure is "answer without the record"; ours is "no answer within the timeout". Our healthy runs show 0-1% resent lookups and the fault runs 76-88% (from our RESULTS.md, not from this paper). Do not put their 13.5% next to our numbers as if they measure the same thing.
- **Weakness or reviewer comment of ours it helps fix:** A reviewer may ask "is dns_delay a realistic fault?" This paper supports "DNS failures are common and resolver-dependent" (pp. 507, 510). It does not support "lost queries are common", because it cannot see them (p. 508). Cite it carefully. No PLAN.md id known to me; to verify.

### Kernel events and signals this implies for a dns-delay blueprint

The paper itself says nothing about kernels or hosts. These are what its mechanism implies on the client host (my reasoning, not the paper's claims):

- **Lookup start and type:** `syscall_entry_socket` (UDP, `SOCK_DGRAM`), `syscall_entry_connect` or `syscall_entry_sendto` / `sendmsg` / `sendmmsg`. The paper's A vs AAAA split means two queries per lookup; glibc may send both in one `sendmmsg` call, so the tool should also count `sendmmsg`, not only `sendto`. To verify against our traces (blueprint 21 currently lists only `sendto`).
- **Answer or no answer:** `syscall_entry_poll` / `ppoll` with its timeout and `syscall_exit_poll` return value (0 = timeout = lost query, the case the paper cannot see), then `syscall_entry_recvfrom` / `recvmsg` and its returned length. A fast `recvfrom` with a short answer is the paper's kind of "failure" (empty answer); it is not our fault.
- **Resend:** a second `sendto` on the same fd and thread after a `poll` timeout. This is the direct host-side sign of a lost query.
- **Waiting cost:** `sched_switch` with the lookup thread in a sleeping state for the poll period, and the time from the first send to `close`. Long lookups at multiples of the timeout (our 2.5 s / 5.0 s) are the signature.
- **Network side (optional):** `net_dev_queue` / `net_dev_xmit` for the outgoing UDP packet and `netif_receive_skb` for a reply that never comes. Useful to show the packet left the host.
- **Confounders the paper suggests:** the failure may be one name (heavy tail) or one resolver (Fig. 6), not the whole DNS path. On the host, separate by destination resolver (if the `connect`/`sendto` address is recorded) and by process. Also separate AAAA-empty (fast) from timeout (slow).

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Weak, background only. It is a network measurement paper using passive DNS logs. No kernel tracing, no RCA, no agents, no expert knowledge encoding. The useful link: it names the blind spot of network-side DNS data (no lost queries, second-level timestamps, p. 508), which is the case host-side kernel tracing covers. It also gives a real-world rate (13.5%, p. 507) to motivate DNS as a fault class.

## To verify

- DOI: not printed in the PDF. USENIX ATC papers usually have none; check the USENIX page.
- Whether "pages 507-514" includes the reference pages in the official listing (the PDF shows 507-514).
- Whether our Sock Shop front-end (Node.js) uses `sendmmsg` for parallel A/AAAA (affects blueprint 21's event list).
- PLAN.md reviewer ids this could support.

## Terms

- DNS (Domain Name System): the service that turns a name like foo.com into an IP address.
- Recursive resolver: the DNS server a user's machine asks; it finds the answer for the user and caches it.
- A record / AAAA record: the DNS answer type that holds an IPv4 address / an IPv6 address.
- PTR record: a reverse lookup record that maps an IP address back to a name.
- MX record: the record that says which server receives mail for a domain.
- CNAME: an alias record that points one name to another name.
- NXDOMAIN: the DNS answer that says the name does not exist.
- NODATA: a DNS answer that says the name exists but has no record of the asked type (for example no IPv6 address).
- SERVFAIL: a DNS answer that says the resolver failed to get an answer.
- Happy Eyeballs: a client method that asks for IPv4 and IPv6 at the same time and uses whichever connects first.
- Deep Packet Inspection (DPI): network boxes that read packet contents, here used to log DNS answers.
- Passive DNS: DNS data recorded by watching real traffic, not by sending test queries.
- gTLD (generic Top Level Domain): the last part of a name such as .com or .lol; "new gTLDs" are the many added after 2013.
- IDN (Internationalized Domain Name): a domain name with non-ASCII characters, such as Chinese characters.
- SLD (Second-Level Domain): the part just left of the top-level domain, e.g. "example" in example.com.
- FQDN (Fully Qualified Domain Name): the full name including all parts, e.g. www.example.com.
- ASN / AS (Autonomous System Number): the ID of one network operator's block of the Internet.
- BGP prefix: a block of IP addresses announced as one route on the Internet.
- Cosine similarity: a 0-to-1 score of how similar two count vectors are in direction.
- Crypto-PAn: a method that anonymizes IP addresses while keeping shared prefixes shared.
