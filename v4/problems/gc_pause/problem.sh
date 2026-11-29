# gc_pause - a garbage-collected program whose live data fills its heap.
# The program allocates short-lived garbage all the time (about 64 MB/s) and runs a ticker that
# wants to run every 10 ms; it reports how late the ticker was (the longest delay in each second
# is the longest pause the program saw). With the fault on, it keeps a large set of live objects
# close to the heap limit, so the collector runs often and long (and, in Java and Node, stops
# every thread of the program while it works).
# The live set also keeps changing (10 MB of it replaced every 100 ms), so the old generation fills
# and must be collected again and again.
# Only the garbage-collected runtimes with a heap limit: Java (-Xmx256m), Go (GOMEMLIMIT=200MiB,
# GOGC=off) and Node (--max-old-space-size=256).
CAND="B4 (garbage-collection pauses, v4 controlled tier)"
MECH="64 MB/s of garbage; with the fault a live set near the heap limit (Java 150/256 MB, Go 150/200 MB, Node 190/256 MB), 100 MB/s of it replaced"
REMEDIATION="give the heap room above the live set (or shrink the live set); tune the collector for pause time"
LANGS="java go node"
SHORT=gcpause
export JAVA_OPTS="-Xms256m -Xmx256m" NODE_ARGS="--max-old-space-size=256" GOMEMLIMIT=200MiB GOGC=off
export LIVE_MB_java=150 LIVE_MB_go=180 LIVE_MB_node=190
KPI=pause_max_ms; KPI_DIR=up; KPI_FACTOR=3
# CHANGED AFTER THE SMOKE TEST (29-11-2026): Java 190 MB ran out of memory; a live set that did not
# change cost Go and Node nothing (pauses 1.1 and 0.6 ms with and without). Go's collector runs beside
# the program instead of stopping it, so Go is checked on the program's CPU (the collector's work).
# Second smoke test: Java still ran out of memory (its 1 MB pieces are 'humongous' for G1: now 256 KB),
# and Go's CPU rose only 1.7 times with 150 of 200 MB live: now 180.
KPI_go=m:cpu_cores; KPI_DIR_go=up; KPI_FACTOR_go=2
