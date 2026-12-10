# Rethinking the TCP Nagle Algorithm

## Citation

- **APA:** Mogul, J. C., & Minshall, G. (year to verify). Rethinking the TCP Nagle algorithm. *Venue to verify*.
- **In-text:** (Mogul & Minshall, year to verify)
- **PDF:** `research-docs/papers/blueprint-references/misc/Rethinking the TCP Nagle Algorithm.pdf`
- **Version:** Author-formatted copy, 15 pages, no page headers, no venue line, no year, no DOI printed. The acknowledgments thank "the anonymous reviewers for CCR" (p. 15), so it was at least submitted to ACM Computer Communication Review. Page numbers here are PDF pages 1-15 and will differ from the published version.
- **Cite key:** mogul2001nagle

```bibtex
@article{mogul2001nagle,
  author  = {Mogul, Jeffrey C. and Minshall, Greg},
  title   = {Rethinking the {TCP} {Nagle} Algorithm},
  journal = {},
  year    = {},
  volume  = {},
  number  = {},
  pages   = {},
  doi     = {}
}
```

First author confirmed from p. 1: Jeffrey C. Mogul (Compaq Western Research Lab), then Greg Minshall (Redback Networks). The year is not printed anywhere. The newest reference is from 1999 (refs [1], [5], [10], [11], [14], p. 15), so the paper is 1999 or later. The file name says 2001; this is commonly listed as ACM SIGCOMM CCR 31(1), January 2001, but that is not in the PDF. See "To verify".

## Why it matters for our paper (2–4 lines)

This is the mechanism reference for blueprint 20 (`nagle_delayed_ack`). It explains why a sender's Nagle rule and a receiver's delayed-ACK timer together make a "temporary deadlock" that adds one timer-length to a request (p. 1, p. 3). It gives the exact stall shape our tool looks for (Figure 2, p. 4), the conditions that trigger it, and the look-alikes. Use it in the method section (blueprint background and signal) and in limits (it is a BSD study; Linux timers differ). It is not an RCA or tracing paper.

## At a glance

| Item | Detail |
| --- | --- |
| Type | Systems / protocol design paper with a synthetic benchmark, plus a small trace study |
| Data source | (1) A one-day segment of DEC Web proxy HTTP traces, 1,565,207 responses (p. 5). (2) Their own benchmark `naglemark` (p. 9) |
| Scope (country, system, domain) | BSD-derived TCP stack, Compaq Tru64 UNIX V4.0F, two hosts on a LAN (10 Mbit Ethernet or 100 Mbit FDDI) (p. 9) |
| Period | Not stated. References run to 1999 (p. 15) |
| Sample size (N, unit) | Per network: 10 (variants, text) x 2 x 2 trial types x 3 app buffers x 3 socket buffers = 360 trials, each 1000 transfers, repeated N = 10 times (p. 9, p. 11) |
| Main method | Explain the Nagle / delayed-ACK interaction with timelines and BSD `tcp_output()` code; implement 5 sender-side variants plus one novel (DLDET, deadlock detection) in the kernel; score each by the fraction of transfers that take more than 3x the expected time |
| Evaluation (metric, baseline) | "Score" = % of message lengths whose elapsed time exceeds 3 x (length / link rate + 10 ms) (p. 9). Baselines: traditional Nagle (NAGLE) and Nagle disabled (OFF) |
| Main finding (one line, with number) | Traditional Nagle delays up to 32.4% (Ethernet) and 66.4% (FDDI) of transfers in the worst setting; DLDET cuts this to 1.9% and 0.0%, about the same as turning Nagle off (Tables 4 and 5, p. 11) |

## Section-by-section notes

### Abstract (p. 1)

- Nagle stops a sender from sending many small packets. It helps protect the network.
- But Nagle together with TCP's delayed-ACK policy can make a temporary "deadlock" (their quotes). This pushes many developers to turn Nagle off, even when that is not needed or wise.
- They sort applications into those that should and should not disable Nagle. They test five sender-side changes (one new) and one receiver-side change.

### 1. Introduction (pp. 1–2)

- Framing: the Internet is a "tragedy of the commons" (p. 1). Nagle is an early open-loop control against too many small packets.
- **Nagle rule (p. 1):** if the sender has only a "small" amount of data (less than one MSS), it sends it only when all earlier data has been ACKed.
- **Delayed ACK (p. 1):** the receiver holds its ACK, hoping to piggyback it on reverse data. It must ACK at least every second full-size segment (2 x MSS bytes). A timer "typically set to 200 msec (but allowed to be as high as 500 msec)" limits the wait.
- **The deadlock (p. 1):** Nagle waits for an ACK; delayed ACK waits for more data. The delayed-ACK timer breaks it. Result: "delays on the order of hundreds of msec" on operations that should be much faster. "Especially visible on LANs" (p. 1). This is the key point for us: inside a data centre, RTT is tiny, so a timer-length stall dominates.
- Goal: no application changes; one algorithm variant that removes the delay (p. 2).
- Claim: only the deadlock-detection variant fully removes the problem in their benchmark, and it does not fit every application (p. 2).
- They argue Nagle is still needed: slow shared wireless links, router cost of small packets, and protection against "sloppy applications or complex bugs" (p. 2).

### 2. Related work (pp. 2–3)

- Nagle (1984) checked his algorithm for deadlocks but missed the delayed-ACK one (p. 2).
- Early victims: multi-byte terminal function keys, and the X window system. Both turned Nagle off. BSD added `TCP_NODELAY` in 4.3BSD (1986) (p. 2).
- **2.1 Previous analyses (p. 2).** Crowcroft et al. found the problem in a TCP RPC system and traced it to how BSD's `sosend()` copies app data into the socket buffer. Heidemann (persistent HTTP) showed it happens when a response needs an **odd number of full segments plus one short final segment**. They call this **OF+SFS**. The receiver has ACKed an even number, holds the ACK for the last full one; Nagle holds the short final one. Nielsen et al. (HTTP/1.1 pipelining) disabled Nagle on both server and client.
- **2.2 Previous modifications (p. 2).** Minshall: delay only while a previously sent *short* packet is unACKed. Minshall et al. measured it; results "equivocal". This paper shows it fails when the app buffer is smaller than the MSS (p. 2).
- **2.3 Linux TCP_CORK (p. 3).** A "super-Nagle": while set, Linux never sends a segment smaller than MSS. Made for apps that build one message with several system calls. It does not fix OF+SFS for unmodified apps (p. 3).

### 3. Interaction between the Nagle and delayed-ACK algorithms (pp. 3–5)

- The "deadlock" is temporary: the receiver cannot wait more than 500 ms, and BSD caps it at 200 ms (p. 3).
- Setup for the figures: initial congestion window cwnd = 2 x MSS, bandwidth high enough to ignore (p. 3).
- **Figure 1 (p. 4), good case:** buffer exactly 4 x MSS. Segments A, B sent; receiver ACKs at once (two full segments); C, D sent at 1 RTT. Response at 2 RTT + server time.
- **Figure 2 (p. 4), stalled case:** buffer slightly less than 4 x MSS. A, B sent and ACKed. At 1 RTT, C (full) is sent, but D (short) is held by Nagle because C is unACKed. The receiver holds the ACK for C, waiting for a second segment. After up to 200 ms the receiver ACKs C, then D goes out. Response at 3 RTT + 200 ms + server time. So a *shorter* message can be up to RTT + 200 ms *slower* (p. 3).
- **BSD code quirk (p. 3, Figure 3 p. 4):** `sosend()` copies data in MCLBYTES chunks and calls `tcp_output()` each time. `tcp_output()` checks "idle" (all sent data ACKed) only once per call, then may send several packets. So messages shorter than min(cwnd, MCLBYTES) on an idle connection are not delayed. This makes the delay hard to predict, because cwnd and idleness change over time (p. 3).
- **3.1 Buffer tearing (pp. 3–5).** App buffers are powers of two; MSS is not (1460 on Ethernet). Example: Apache uses 4096-byte buffers. A 4100-byte message goes out as 1460, 1460, 1176, then the last 4 bytes wait under Nagle because the 1176 packet is not ACKed at once (p. 3). The same can happen when the socket send buffer is smaller than the message (p. 5). Kernel auto-tuning of buffers to about 2 x bandwidth-delay product can make the socket buffer small exactly on low-delay networks, where 200 ms hurts most (p. 5).
- **3.2 Phase-locking (p. 5).** In BSD the delayed-ACK timer is a free-running 200 ms clock tick, not a 200 ms wait from the deferral. One would expect delays spread evenly over 0–200 ms. But repeated requests between the same two hosts phase-lock to the tick. Example: responses normally take 5 ms; if 1 of 10 is delayed, the 10 still take about 200 ms total and the unlucky one waits close to 150 ms (p. 5). So simple experiments show non-uniform delays.
- **3.3 Prevalence in Web traffic (p. 5).** Model: a message is vulnerable if its length is between (2N+1) x MSS and (2N+2) x MSS (exclusive), but not if shorter than 2 x MSS or shorter than MCLBYTES. On the DEC trace (1,565,207 responses), 6.7% to 18.8% of responses are vulnerable, depending on MSS and MCLBYTES (Table 1, p. 5). Minshall et al. had reported 8.7% on a Usenet benchmark (p. 5).

### 4. When should one use the Nagle algorithm? (pp. 5–6)

Four uses of TCP (pp. 5–6):
1. One-way bulk transfer (FTP). Nagle works.
2. Telnet-style two-way (keystrokes, echo). Nagle works; this is what it was made for.
3. RPC-style request/response (NNTP, SMTP). **Problematic but fixable** by small changes to Nagle (p. 6).
4. Pipelined soft-realtime exchanges (X, NFS over TCP, P-HTTP). **Cannot be fixed**: the app wants every small message sent at once, which is the opposite of Nagle's goal. These apps should disable Nagle (p. 6).

- **4.1 Multi-byte keystrokes (p. 6).** A function key sends several bytes about 1 ms apart (9600 baud). The first byte goes; the receiver delays its ACK (nothing to echo yet); Nagle holds the second byte. Stevens used this to argue for disabling Nagle (case 4). The authors say a client could instead buffer a few ms and send the sequence as one packet (case 2).
- This sub-case is the closest match to our injected fault: one logical message sent with two small writes. See "Connection" below.

### 5. Proposed solutions (pp. 6–8)

- **5.1 Minshall (p. 6):** delay a short packet only if an earlier *short* packet is unACKed. Needs two 32-bit sequence variables per connection.
- **5.2 MSMV (p. 6):** one bit (`TF_SMALL_PREV`): delay a short packet only if the previous packet was short. Ignores short packets caused by tearing at MCLBYTES.
- **5.3 EOM, new (p. 6):** `sosend()` tells `tcp_output()` "end of message" with a flag; a short final segment of a message is never delayed. Only kicks in when `sosend()` called `tcp_output()` at least once before.
- **5.4 MORE (pp. 6–7):** if the socket buffer cannot hold the whole app buffer, hold short segments, because more data is coming. Combined as EOM+MORE (code in Figure 4, p. 8).
- **5.5 Borman (p. 7):** the Nagle decision is made once per `write()`: if the connection was idle on entry to `sosend()`, do not delay the final segment. Implemented from a mailing-list description, not from BSD/OS code (p. 7). They added MORE handling to it. Code in Figure 5 (p. 8).
- **5.6 DLDET, new (p. 7):** treat the stall as a deadlock or "bounded priority inversion". If a process is about to block reading from a TCP socket (in `soreceive()`), or block in `sosend()`, and the send side of the same socket is held by Nagle, force out the short segment. `tcp_output()` also checks the `SB_WAIT` flag (a process is blocked on the socket buffer). A one-bit counter stops a multi-threaded Telnet client (one thread always blocked reading) from sending every keystroke alone. Code in Figure 6 (p. 8).
- **5.6.1 Limits of DLDET (p. 7):**
  - Does **not** work for event-driven apps using `select()`/`poll()`, because they do not block on one socket and do not set `SB_WAIT` (p. 7). This is the common server design.
  - Fails when requests go out on one socket and replies come back on another.
  - May fail for multi-threaded apps that send a long message in several `write()` calls.
  - An explicit "end of message" system call could solve these; Linux `TCP_CORK` does roughly this "using twice as many system calls" (p. 7).

### 6. Benchmark methodology (pp. 7–9)

- No real application gave repeatable enough results, so they wrote `naglemark`, a synthetic client-server benchmark (p. 9). Knobs: response length (fixed steps or random), server `write()` buffer size, server socket send buffer size, requests per connection.
- Measure: elapsed time at the client from request sent to last response byte (p. 9).
- All variants are selectable per socket in one modified Tru64 kernel, so the same kernel binary is used for all (avoids instruction-cache differences; costs longer code paths) (p. 9).
- **Score (p. 9):** expected time = length / raw LAN rate + "an arbitrary 10 msec". Cutoff = 3 x expected. Score = % of samples above the cutoff.
  - Figure 7 (Nagle disabled): score 0.0%. Figure 8 (Nagle enabled): score 30.5% (p. 9).
  - They admit the score is too low for long messages (delayed samples can stay under the cutoff) and noisy for short ones (scheduling delays) (p. 9).
  - Sensitivity: cutoffs of 2x and 4x change the scores but "the relative rankings ... are essentially unchanged" (p. 9).
- Footnote 2 (p. 9): many Figure 8 samples sit at 100 ms; "We're not sure why", maybe the BSD 500 ms timer.

### 7. Experimental setup (p. 9)

- Each trial: 1000 transfers. Lengths 100 to 100,000 bytes in 100-byte steps (sequential) or uniform random 1–100,000 bytes. Either one connection per request or one connection for all. Trial types s, S, r, R (Table 2, p. 10).
- App buffer 4 KB (Apache's), 32 KB, 128 KB. Socket send buffer 16 KB (common default), 64 KB (largest without window scaling), 128 KB (p. 9).
- Two hosts directly connected: Ethernet 10 Mbit/s, MSS 1460, shared with light traffic (under 8 packets/s normally, some trials hit heavier load); FDDI 100 Mbit/s, MSS 4312, private (p. 9).
- 360 trials per network, repeated N times; tables show N = 10 (p. 9, p. 11). For each variant and buffer pair they report the **worst** of the four trial types (averaged over repetitions), then rank variants by their worst cell (p. 9).
- The client always uses traditional Nagle. Its Tru64-specific delayed-ACK behaviour was **switched off** to look like classic BSD (p. 9; explained in 9). MCLBYTES = 8192. Receiver buffer 32 KB. No other apps running (p. 9).

### 8. Results (pp. 9–12)

- Variation between repetitions is small: Ethernet only a few cells over 4% SD (some from busy shared Ethernet); FDDI none over 3% SD (p. 10).
- Trial order matters a lot inside a cell (MSMV, 4K app / 64K socket: 1.2% random+per-connection vs 12.6% sequential+single connection, p. 10), but using the best trial type instead of the worst would not change the ranking (p. 10).
- Per variant (pp. 10–12):
  - **Minshall:** good almost everywhere, except when app buffer < MSS and message > app buffer (Figure 9). The first `write()` sends a small segment on an idle link; the second small write waits for its ACK while the receiver waits for a second full segment. Recovers once length reaches app_buf + 2 x MSS (p. 10).
  - **MSMV:** better than Nagle, worse than Minshall; prone to buffer tearing; good only when both buffers exceed the message (Figure 10, p. 11).
  - **EOM:** same as Nagle when app buffer or message < MCLBYTES; good for larger messages except tearing just above the socket buffer size (Figure 11, p. 11).
  - **EOM+MORE, EOM+MORE+MSMV, MIN+MORE:** no real gain over their base variant (p. 11). Ethernet MIN+MORE beating MINSHALL may be an outlier from cross-traffic (p. 11).
  - **Borman:** fixes the case where the app buffer holds the whole message; no help when several `write()`s are needed (p. 12).
  - **DLDET:** "performs nearly perfectly" (p. 12).
- If one ignores app buffer < message, all variants are near-perfect except NAGLE and MSMV. So "applications should use sufficiently large buffers" (p. 12). These numbers are not shown ("Space does not permit", p. 12).
- **8.1 Throughput (p. 12):** linear regression of time vs length, slope in ns/byte. Results "inconclusive"; detailed results omitted. They did **not** count packets sent per trial (p. 12). So whether the variants keep Nagle's goal (few small packets) is not measured.

### 9. Modifying the delayed-ACK policy (pp. 12–14)

- Delayed ACK alone causes 200 ms stalls, without Nagle, when the sender's or receiver's socket buffer is smaller than 2 x MSS: the receiver never sees two full segments and always waits for the timer (p. 12). Example: FDDI with 8192-byte buffers gives 21,560 bytes/s on a 12.5 MB/s link (p. 12), about 0.17% of capacity. Jumbo frames (MSS 8960) make 16 KB buffers fall into this case (p. 12).
- Proposed fixes (p. 12): shorter or adaptive timeout (needs fine timers, maybe too costly for many connections); Nagle's idea to ACK every full segment unless reverse data flows, with a counter that adapts (untested); infer a small sender buffer.
- **Tru64 already infers it (p. 13):** the receiver tracks the largest gap between sender sequence number and its own ACK number; if at least one MSS and an ACK would open the window by at least half of it, it ACKs at once. They found this because it was "surprisingly difficult to trigger the delays" (p. 13). It is non-deterministic, especially early in a connection when cwnd is small.
- **Tables 6 and 7 (p. 14), inference on:** much of the Nagle delay goes away (NAGLE worst 20.8% Ethernet, 21.8% FDDI, vs 32.4% and 66.4% without). But variance is large: Ethernet many cells over 5% SD, some over 8%; FDDI many cells 10% to almost 20% SD (p. 13). And it makes MSMV *worse* when app buffer < MSS (FDDI MSMV 51.9% vs 34.6%), deterministically (p. 14). Worked example: msglength 12289 = 4096 x 3 + 1 on FDDI; the receiver ACKs the full segment early and then has to delay the ACK for the short one, which blocks the final 1 byte (p. 14).

### 10. Future work (pp. 14–15)

- Combine DLDET with Minshall or MSMV. Hard case: multi-threaded apps with small app buffers (p. 14).
- Only BSD-derived stacks were studied. "A brief examination of the Linux source code ... suggests that it will behave differently from BSD in this respect" (p. 14).
- Delayed-ACK changes look important (p. 14). EOM's MCLBYTES threshold is arbitrary (p. 14).
- All tests on a LAN; WAN RTTs of 100 ms or more would change things; WAN tests are hard to control (p. 15).

### 11. Summary and conclusions (p. 15)

- DLDET works where an app sends and receives on the same connection. Minshall works except with small app buffers. Other variants help but still delay in many cases. Small receiver changes reduce delays. Apps should use large `write()` buffers. With these fixes, there would be "almost no circumstances" where disabling Nagle helps (p. 15).

### 12. Acknowledgments, 13. References (p. 15)

- Earlier versions were rejected by CCR and several conferences (p. 15). 19 references, many are RFCs, mailing-list posts and personal communications.

## Tables and figures explained

All figures and tables were seen as page images.

- **Figures 1–2 (p. 4), timelines.** The heart of the mechanism. In Figure 2 the sender's held segment D and the receiver's held ACK wait on each other. The stall ends with a **bare ACK from the receiver**, after which the held data leaves at once. That is the signature our blueprint looks for.
- **Figure 3 (p. 4), BSD `tcp_output()` pseudocode.** Shows the actual send test: always send a full segment; send a short one only if (idle or `TF_NODELAY`) and it empties the buffer; or if it is at least half the peer's window; or if retransmitting. Useful to explain why some short sends are not held.
- **Table 1 (p. 5).** Fraction of real HTTP responses that are OF+SFS-vulnerable: 18.78% (MSS 1460, MCLBYTES ignored or 4096), 10.05% (MSS 1460, MCLBYTES "8196" in the table header, 8192 in the text), 6.71% (MSS 4312, all cases). Meaning: under their model, roughly 1 in 15 to 1 in 5 Web responses could pay a timer-length penalty. This is a length-based model, not measured delays.
- **Figures 7–8 (p. 10).** Elapsed time vs response length, 0–100 KB. Nagle off: a clean band between the expected line (red) and the 3x cutoff (green), score 0.0%. Nagle on: points stack in flat bands near 0.1 s and 0.2 s, independent of length, score 30.5%. The flat bands mean the delay comes from a timer, not from size or bandwidth. This "constant extra time regardless of size" is the same fingerprint as our 40.6–40.9 ms stalls.
- **Tables 2–3 (p. 10).** Names only: trial types s/S/r/R and 11 variant rows (text says ten choices, p. 9).
- **Table 4, Ethernet (p. 11).** Worst score per variant: MIN+MORE 1.4%, E+M+D 1.7%, OFF 1.7%, DLDET 1.9%, MINSHALL 2.6%, MSMV 17.9%, E+M+M 18.2%, EOM 31.9%, BORMAN 32.3%, NAGLE 32.4%, E+M 33.4%. NAGLE is bad in every buffer cell (28.3–32.4%). Others are bad mainly with the 4K app buffer. Note that OFF itself scores up to 1.7%, so about 1–2% is the noise floor of this score on Ethernet.
- **Table 5, FDDI (p. 11).** DLDET, E+M+D, OFF all 0.0%. MINSHALL 8.8% (only 4K app buffer). NAGLE 66.4% worst, and still 43.8–44.6% even with 128K buffers. On the faster link, two out of three transfers are delayed with 4K buffers, because the 200 ms timer is huge compared with the sub-ms transfer time.
- **Figures 9–12 (p. 13), all FDDI.** Fig. 9 Minshall (4K app, 16K socket): delays at 0.1 s and 0.2 s only for short messages (under about 13 KB), then clean. Figs. 10–12 MSMV, EOM, EOM+MORE+MSMV (32K app, 16K socket): delayed clusters at 0.1 and 0.2 s in narrow length windows near 32–36 KB, 64–68 KB and 96–100 KB, i.e. just past multiples of the 32K app buffer, which is buffer tearing.
- **Tables 6–7 (p. 14).** Same as 4–5 with the receiver inferring a small sender buffer. NAGLE improves to 20.8% / 21.8%. MSMV on FDDI gets worse (51.9%). Variances are large, so single cells are less reliable here than in Tables 4–5.

## Key findings to cite (with page numbers)

- Nagle plus delayed ACK makes a temporary deadlock broken only by the delayed-ACK timer, adding "delays on the order of hundreds of msec", "especially visible on LANs" (p. 1).
- The delayed-ACK timer is typically 200 ms, allowed up to 500 ms (p. 1); BSD caps it at 200 ms (p. 3).
- The classic trigger is a message of an odd number of full segments plus a short final segment (OF+SFS) (p. 2, p. 3).
- A slightly shorter message can be up to RTT + 200 ms slower than a slightly longer one (p. 3, Figure 2 p. 4).
- 6.7% to 18.8% of responses in a one-day DEC HTTP trace (1,565,207 responses) have OF+SFS-vulnerable lengths (Table 1, p. 5).
- With traditional Nagle, up to 32.4% (Ethernet) and 66.4% (FDDI) of transfers take more than 3x the expected time; with Nagle off, at most 1.7% and 0.0% (Tables 4–5, p. 11).
- Their deadlock-detection variant (DLDET) gets 1.9% (Ethernet) and 0.0% (FDDI), close to Nagle off (p. 11).
- Small app buffers (several `write()` calls per message) are the main remaining trigger; apps should use large write buffers (p. 12, p. 15).
- Delayed ACK alone stalls every exchange when a socket buffer is smaller than 2 x MSS: 21,560 bytes/s on a 12.5 MB/s FDDI link (p. 12).
- Repeated requests phase-lock to BSD's free-running 200 ms tick, so stalls are not uniformly spread (p. 5).
- DLDET cannot help `select()`/`poll()` event-driven servers (p. 7).

## Quotable sentences

> "the Nagle algorithm prevents the sender from transmitting more data until it receives an outstanding ACK, while the delayed ACK policy prevents the receiver from transmitting an ACK until more data arrives." (p. 1)

> "Sooner or later, the delayed-ACK timeout breaks the deadlock, but the result is to add delays on the order of hundreds of msec to operations that should complete much faster. These delays are especially visible on LANs or regional networks." (p. 1)

> "the delays usually attributed to the Nagle algorithm are in fact the result of a temporary deadlock between the TCP sender's Nagle algorithm, and the TCP receiver's delayed-ACK policy." (p. 3)

> "This makes it somewhat difficult to predict exactly when the Nagle algorithm will cause delays, since both cwnd and the 'idleness' of a connection are dynamic values." (p. 3)

> "applications should use large buffers for write() system calls whenever possible." (p. 15)

## Methodology weaknesses and things glossed over

- **One OS, one stack, one LAN.** Everything is Tru64 UNIX (BSD-derived) between two directly connected hosts (p. 9). They say Linux likely behaves differently (p. 14) and WAN was not tested (p. 15). For us this is the main gap: our runs are Linux containers.
- **Client receiver behaviour was changed by hand.** The Tru64 small-buffer inference was turned off on the client to "better represent a traditional BSD system" (p. 9). The main tables therefore describe an artificial receiver. With the real receiver (Tables 6–7) results vary a lot.
- **Arbitrary score.** The "10 msec" startup term and the 3x cutoff are "somewhat arbitrary" (p. 9). They checked 2x and 4x for rankings only. The score undercounts delays for long messages (p. 9).
- **Worst-cell aggregation.** Ranking by the single worst cell (p. 9) rewards robustness but hides typical behaviour. Best-case tables are described, not shown (p. 10).
- **The cost side is not measured.** They never count packets per trial (p. 12). The whole point of Nagle is fewer small packets, so the claim that variants do not "go against the original intention" (p. 15) is argued, not shown. Throughput results are "inconclusive" and omitted (p. 12).
- **Synthetic benchmark only** for the main result. No real application was found to be repeatable enough (p. 9). The DEC trace study (Table 1) is a length model, not measured stalls.
- **Small inconsistencies.** Text says ten variants (p. 9) but Table 3 and the result tables list 11. Text gives 360 trials per network then "324 x N trials" (p. 9). Table 1 header says MCLBYTES "8196" while the text says 8192 (p. 5). The 100 ms bands in Figure 8 are unexplained (footnote 2, p. 9).
- **Ethernet cross-traffic** was not controlled; some outliers are blamed on it after the fact (p. 9, p. 11, p. 12).
- **Repetitions** are N = 10, and SDs are summarised in prose, not shown per cell (p. 10, p. 13).
- **No timing of the stall itself.** The paper measures end-to-end elapsed time; it never measures the gap between the held segment and the releasing ACK. Our blueprint measures exactly that gap.

## Open questions the paper leaves

- How does Linux behave (its delayed-ACK timer, quick-ACK mode, `TCP_CORK`, autocorking)? (p. 14) Partly yes: our 10 labelled runs on Linux show the stall at 40.6–40.9 ms, not 200 ms, and with one fixed length (blueprint 20 RESULTS.md). That is consistent with a per-socket timer rather than BSD's free-running tick, but our runs do not prove which Linux code path was taken.
- How common is the stall in real request/response traffic, as measured delays rather than message-length models? (p. 5) Partly: our sweep over 293 non-fault runs found small numbers of such stalls (median 5 per run, one telemetry connection with 10 of 40.6 ms), so the interaction occurs at low rates in normal microservice traffic.
- How to handle event-driven `select()`/`poll()` servers (p. 7)? Not for us; we diagnose, we do not fix.
- What is the packet-count cost of each variant (p. 12)? No.
- Behaviour on WAN RTTs (p. 15)? No; our clusters are single-host.

## How we can use it

- **Related-work sentence (draft):** "The Nagle algorithm and TCP's delayed-ACK policy can hold each other in a temporary deadlock that only the delayed-ACK timer breaks, adding a fixed timer-length delay to request-response exchanges, most visibly on low-latency networks (Mogul & Minshall, year to verify)."
- **Method to borrow:**
  - The Figure 2 timeline as the blueprint's mechanism picture: data, silence, bare ACK from the receiver, then the held data at once.
  - The trigger list for the blueprint's "when to suspect": several small writes per message (app buffer < MSS, p. 10), OF+SFS message lengths (p. 2), socket buffer smaller than the message (p. 5), and socket buffers below 2 x MSS (p. 12).
  - The look-alike list for "problems that look similar": delayed ACK alone with tiny buffers (p. 12); phase-locked delays that look spread out (p. 5).
  - The idea of a fixed-time floor: Figures 7–8 show that a timer-caused delay is constant in message length. Our 100%-at-one-length rule is the trace-level version of that.
- **Kernel events and signals this mechanism implies a blueprint should check** (our mapping from the paper's mechanism to LTTng; the paper itself uses no tracing):
  - **Transmit events per connection (`net_dev_queue`, or `net_dev_xmit`)**, with length: find "small data segment out, silence, bare ACK in reverse, data out at once". The ACK must be data-free (payload length 0); a reply with data ending the silence means a slow server, not this fault (Figure 2, p. 4).
  - **Receive events (`netif_receive_skb` / `net_if_receive_skb`)** on the sender side: confirm the releasing ACK *arrived* just before the held data left. This makes the causal order explicit instead of relying only on the receiver's transmit.
  - **Stall length distribution:** a near-constant value equal to the delayed-ACK timer (BSD 200 ms, p. 3; our Linux runs 40.6–40.9 ms). Spread-out lengths point to loss or a slow path.
  - **Packet size vs MSS:** the held segment is less than one MSS; the segment before it was also short or the ACKed count is odd (OF+SFS, p. 2). Needs the MSS (from SYN packets, or assume 1448/1460 on Ethernet).
  - **Syscalls on the sender:** two or more `write`/`sendto`/`sendmsg`/`writev` calls per logical message with small sizes (pp. 6, 10). A single `writev` for header+body would avoid it.
  - **`setsockopt`** calls: `TCP_NODELAY` (disables Nagle; its presence on a connection rules this fault out for that sender), `TCP_CORK` (p. 3), `SO_SNDBUF`/`SO_RCVBUF` below 2 x MSS (delayed-ACK-only stall, p. 12). These are only visible if the socket was opened during the trace.
  - **Receiver thread state:** the client thread blocked in `recvfrom`/`read`/`epoll_wait` during the stall, sleeping (`sched_switch` prev_state = S) and no CPU, disk or net activity on either side. This is the "high-priority task blocked on a low-priority one" view of DLDET (p. 7) and separates it from CPU starvation.
  - **Timer events (`timer_start`, `timer_expire_entry`, or hrtimer equivalents):** a timer expiry on the receiver right before its bare ACK, with a fixed period, would directly show the delayed-ACK timer firing. On Linux this is the per-socket delack timer; matching it needs the timer function address and symbol lookup. This is optional and not in the current tool.
  - **Not needed:** no retransmissions (retransmits point to loss, Figure 3's retransmit path), no CPU saturation.
- **Compare with our results:** the paper predicts the delay equals the delayed-ACK timer and is independent of message size (Figures 2, 8). We see exactly one length (40.6–40.9 ms) on both apps, and stalls dominate the connection (46–82% of time waiting, BLUEPRINT.md). Our fault is the "two small writes per message" case, which the paper shows is the hardest for every fix except DLDET (Table 4, 4K app buffer column).
- **Weakness or reviewer comment of ours it helps fix:** a reviewer may ask why our timer is 40 ms when "the" delayed-ACK timer is 200 ms. This paper gives 200 ms for BSD (p. 3) and itself says Linux differs (p. 14); we need a Linux source (TCP_DELACK_MIN / ATO) to close this. It also supports our "TCP_NODELAY in one container as a control" design, since `TCP_NODELAY` is the classic switch (p. 2). No PLAN.md ids checked.

## Connection to: performance analysis with kernel tracing, observability data and agentic RCA

Direct link as a mechanism reference, not as a method. The fault it describes makes no CPU, disk or error signal: every resource is idle and requests are slow by one fixed timer. This is exactly the class of problem where metrics and logs say "healthy" and only packet timing in a kernel trace shows the cause. The paper's own key insight (that the delay belongs to two hosts, the sender's Nagle and the receiver's ACK) supports a cross-host, per-connection analysis of transmit and receive events. The paper uses no tracing and no RCA; its contribution to us is the causal chain, triggers and look-alikes that the blueprint encodes.

## To verify

- Year and venue: not printed in the PDF. Commonly listed as ACM SIGCOMM Computer Communication Review, vol. 31, no. 1, January 2001, pp. 6–20. Check against the ACM DL before citing; fill volume, number, pages and DOI from there.
- Whether the published version fixes the "ten vs 11 variants" and "360 vs 324" inconsistencies (p. 9).
- Linux delayed-ACK timer value and whether it is per-socket (not from this paper; needs a Linux source, e.g. kernel `include/net/tcp.h`).

## Terms

- Nagle algorithm: a TCP sender rule that holds a small packet until all earlier data has been acknowledged.
- Delayed ACK: a TCP receiver rule that waits a short time before acknowledging, hoping to attach the ACK to reply data.
- Delayed-ACK timer: the timer that forces a held ACK out; 200 ms in classic BSD, about 40 ms in our Linux runs.
- MSS (maximum segment size): the largest amount of data one TCP packet carries on a connection, for example 1460 bytes on Ethernet.
- OF+SFS: a message made of an odd number of full-size segments plus a short final segment, the classic trigger of the Nagle and delayed-ACK stall.
- TCP_NODELAY: a socket option that turns the Nagle algorithm off for one socket.
- TCP_CORK: a Linux socket option that stops TCP from sending any packet smaller than the MSS until the option is cleared.
- Buffer tearing: one message being split into extra small packets because an application or socket buffer is not a multiple of the MSS.
- Congestion window (cwnd): the sender's limit on how much unacknowledged data it may have in flight.
- Piggybacking: sending an ACK inside a data packet going the other way, instead of as its own packet.
- Phase-locking: repeated requests lining up with a periodic timer tick, so delays cluster at certain values instead of being spread evenly.
- Priority inversion: a high-priority task waiting on a low-priority one; the paper uses it to describe an application blocked on data that Nagle decided to hold.
- DLDET: the paper's proposed fix that sends a held small packet when the application is about to block reading from the same socket.
