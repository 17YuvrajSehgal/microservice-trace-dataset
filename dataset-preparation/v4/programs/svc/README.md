# svc - one small service, five languages, many faults

A TCP server on port `V4_PORT` (9100) and its own client in the same process. Four client
workers each send one request every 10 ms (about 400 per second in total): the line
`R 1024\n`, answered with 1,024 bytes. A line starting `GET` is answered with 1 MB (for the slow
readers). Each request costs the server 0.1 ms of CPU.

Every second the program prints:

    stats reqs=<answered> p99_ms=<client latency> errs=<failed> calls=<requests the server got>
          calls_per_req=<calls/(reqs+errs): server calls per client request> accepted=<new connections> open_conns=<connections now>
          opens=<file_scan opens> file_errs=<temp files that could not be made>

The fault is the word in the flag file `V4_FLAG` (read every 100 ms; no file = no fault):

| word | what changes |
|---|---|
| `spin_loop` | every request spins 2 ms more on the CPU |
| `fd_leak` | every 10th request opens `/etc/passwd` and never closes it |
| `zombie_procs` | every 10th request starts a child that exits at once and is never waited for |
| `thread_leak` | every 10th request starts a thread that waits forever |
| `conn_churn` | the client opens a new connection for every request (no keep-alive) |
| `slow_accept` | the server waits 20 ms after each accepted connection |
| `slow_server` | every request sleeps 30 ms in the server |
| `file_scan` | every request also opens and reads 4 KB of the next file in `/usr/share/doc/*/copyright` (batch 4) |
| `bad_port` | the client drops its connection and dials port+1, where nothing listens, for every request (batch 4) |

Settings from the environment, the same in a family's fault and healthy runs:
`V4_BACKLOG` (listen backlog, 128), `V4_CHURN=1` (always a new connection per request),
`V4_WORK_US` (CPU per request, 100 µs), `V4_HOST` (the name or address the client dials, looked up for every new connection; default 127.0.0.1), `V4_TMP_DIR` (every 10th request makes and removes a 16-byte temp file there; a failure counts in `file_errs`), `V4_RETRY=1` (20 ms timeout and up to 3 retries per request), `V4_READ_FILE` (each request
also reads 64 KB at a random place in this file).

Faults from outside the program (SYN flood, port scan, slow readers, a real-time hog, CPU and
memory limits) need no word: the program runs as it is.
