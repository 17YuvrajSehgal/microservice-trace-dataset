# cache_stampede - a cache in front of a slow service is emptied, and every client misses at once (E4; fault_catalog
# amendment 2026-12-12, plan task T0.8; design in research-docs/docs/t0_1-recipe-designs.md).
# Program: the shared svc (C, Go, Python). The client keeps a 256-key cache in front of the server, which needs 5 ms
# per call (V4_CACHE_KEYS, V4_SERVER_SLEEP_MS; healthy runs too): once warm, the server gets almost no calls. With
# the fault on (word cache_flush) the cache is emptied every 5 s (the design said 10 s; 5 s so the bursts fill enough
# seconds of the window to be checked): each time, all workers miss together and the server gets a burst of calls,
# then quiet again.
# Not retry_storm and not code_chatty_calls (the call rate is high all the time): here it comes in bursts after each
# flush.
CAND="E4 (cache stampede, v4 controlled tier)"
MECH="a 256-key client cache in front of a 5 ms server; with the fault the cache is emptied every 5 s"
REMEDIATION="refill the cache with one request per key (request coalescing), expire keys at random times, or refresh before expiry"
# Java and Node not built for this family (registered languages C, Go, Python)
LANGS="c go python"
SHORT=svc
PROGRAM=svc
export V4_CACHE_KEYS=256 V4_SERVER_SLEEP_MS=5
FAULT_MODE=cache_flush
# the mechanism: calls that reach the server per second, 90th percentile (most seconds have none; the bursts are the top)
KPI=calls; KPI_DIR=up; KPI_FACTOR=10; KPI_STAT=p90
