# gc_pause - a garbage-collected program whose live data fills its heap.
# The program allocates short-lived garbage all the time (about 64 MB/s) and runs a ticker that
# wants to run every 10 ms; it reports how late the ticker was (the longest delay in each second
# is the longest pause the program saw). With the fault on, it keeps a large set of live objects
# close to the heap limit, so the collector runs often and long (and, in Java and Node, stops
# every thread of the program while it works).
# Only the garbage-collected runtimes with a heap limit: Java (-Xmx256m), Go (GOMEMLIMIT=200MiB,
# GOGC=off) and Node (--max-old-space-size=256).
CAND="B4 (garbage-collection pauses, v4 controlled tier)"
MECH="64 MB/s of garbage; with the fault a live set near the heap limit (Java 190/256 MB, Go 150/200 MB, Node 190/256 MB)"
REMEDIATION="give the heap room above the live set (or shrink the live set); tune the collector for pause time"
LANGS="java go node"
SHORT=gcpause
export JAVA_OPTS="-Xms256m -Xmx256m" NODE_ARGS="--max-old-space-size=256" GOMEMLIMIT=200MiB GOGC=off
export LIVE_MB_java=190 LIVE_MB_go=150 LIVE_MB_node=190
KPI=pause_max_ms; KPI_DIR=up; KPI_FACTOR=3
