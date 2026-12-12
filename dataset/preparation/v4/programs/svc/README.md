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

## Batch 5 additions (11-12-2026): the specification every language follows

Five new behaviours. Each one is OFF unless its environment setting is given, so every older family runs exactly
as before. All five languages must behave the same; where a language cannot, it is said here.

### 1. `V4_SERVER_SLEEP_MS=<n>` and the word `short_timeout` (family short_timeout)

- Setting (healthy runs too): the SERVER sleeps `n` ms in every request, after its normal work (a sleep, not CPU).
- Word `short_timeout`: the CLIENT's per-call timeout becomes 5 ms (it is 3 s normally; 20 ms with `V4_RETRY=1`).
  A call that times out counts in `errs`, the client closes that connection, and the next call opens a new one.
  No retry: one attempt per call, as without `V4_RETRY`.

### 2. `V4_STUCK=fifo|child` and the word `stuck_call` (family stuck_call)

- Setting only selects the kind; nothing changes until the word is on.
- Word `stuck_call`: each CLIENT worker, before its next request, makes ONE blocking call and stays in it:
  - `fifo`: open the named pipe `V4_FIFO` (default `/dev/shm/v4_fifo`) for READING (blocks until a writer opens it),
    then close it and carry on;
  - `child`: start the child process `sleep 1000000` and WAIT for it to exit, then carry on.
- No timeout around the blocking call. While blocked, a worker sends nothing, so `reqs` falls to 0 and `errs` stays 0.
- A worker blocks at most once per time the word is switched on: after its blocking call returns it sends requests
  again and does not block again until the word has been off and on again.
- Node: the client is asynchronous. `fifo`: `fs.open` (the callback or promise form, so the wait is in the thread
  pool, not the event loop). `child`: `child_process.spawn` and wait for the `exit` event. The stats line must keep
  printing every second.

### 3. `V4_LOCK_FILE=<path>` (family stale_lock; no word, the fault comes from outside)

- Each client worker `i` (0..3) takes its own lock file `<path>.<i>` before every request: create it with
  create-exclusive (`O_CREAT|O_EXCL`, mode 0644). If it exists (EEXIST), sleep 10 ms and try again, for ever.
  After the request (answered or failed) it removes the file.
- New stats field `lock_waits=<n>`: how many create attempts failed with "exists" in that second (0 normally).

### 4. `V4_SEM=1` and the word `sem_leak` (family sem_leak; C, Go and Python only)

- Setting (healthy runs too): on every 10th request the SERVER makes one System V semaphore set
  (`semget(IPC_PRIVATE, 1, IPC_CREAT | 0600)`) and removes it at once (`semctl(id, 0, IPC_RMID)`).
- Word `sem_leak`: it makes the set and does NOT remove it.
- New stats field `sem_errs=<n>`: `semget` calls that failed in that second.
- Go: raw system calls (`syscall.Syscall(syscall.SYS_SEMGET, ...)`, `SYS_SEMCTL`). Python: `ctypes` on libc.
  Java and Node do not implement this; they ignore the setting.

### 5. crash_loop program: the word `abort` in the flag file (family crash_signal)

- In `problems/crash_loop/<language>/`. Today ANY content of the flag file makes the worker print a fatal error and
  exit with code 1. New: if the content is the word `abort`, the worker instead runs normally for 2 seconds after
  its start and then dies on a fault signal:
  - C: write through a null pointer (SIGSEGV; use a `volatile` pointer so the compiler keeps it);
  - Python: `os.abort()`; Node: `process.abort()`; Go: `debug.SetTraceback("crash")` then `syscall.Kill(os.Getpid(), syscall.SIGABRT)` (measured: without the first call the Go runtime catches the signal and exits with code 2);
  - Java: an invalid memory write through `sun.misc.Unsafe` (`putAddress(0, 0)`), which makes the JVM crash.
- Any other content keeps today's behaviour (exit code 1 at once). The supervisor is unchanged: it restarts the
  worker 100 ms after any exit and counts it in `restarts`.

### Measured while implementing (11-12-2026)

- C, `short_timeout`: the socket receive timeout is rounded up to kernel ticks (5 ms became 8 to 12 ms), so only half the
  calls failed. The C client waits with `poll(fd, 5 ms)` in this mode. The other languages time out in their runtime.
- The program never creates the FIFO; the recipe does. Lock wait time is not part of `p99_ms`.
- The word `abort` written while a worker is already up: C, Java, Python and Node crash that worker within 100 ms; the Go
  worker first leaves once with exit code 1 (its old reload path) and every later worker aborts after 2 s.
- Node on the VM (12-12-2026): Ubuntu's nodejs uses the system libuv 1.48, which opens files through io_uring; an
  asynchronous open of a FIFO with no writer then returns at once, so `stuck_call` (fifo) did not block. The recipe sets
  `UV_USE_IO_URING=0`. The laptop test missed it because the official Node build bundles its own libuv.
- `lock_waits` and `sem_errs` are always printed, 0 when the setting is absent.

### Stats line

Existing fields keep their order. New fields are added at the END of the line, in this order, only by the languages
that implement them: `lock_waits=<n>` (all five), `sem_errs=<n>` (C, Go, Python).

## T0.8 additions (12-12-2026)

### `V4_WATCH_DIR=<dir>` and the word `inotify_leak` (family inotify_limit, J6; C, Go, Python, Node)

- Setting (healthy runs too): on every 10th request the SERVER makes an empty file `<dir>/w_<pid>_<n>`, adds one inotify
  watch on it (`IN_MODIFY`), then removes the watch and the file.
- Word `inotify_leak`: the watch and the file are kept. With the user's watch limit lowered, `inotify_add_watch` then
  fails with ENOSPC.
- New stats field `watch_errs=<n>` at the end of the line: watches refused in that second (the file is removed then).
- Go: `syscall.InotifyAddWatch` / `InotifyRmWatch`. Python: `ctypes` on libc. Node: `fs.watch` (one inotify watch per
  watcher; `close()` removes it). Java is skipped: its `WatchService` watches folders, not files (owner rule: skip a
  language that needs a workaround).

### `V4_WORKSET_MB=<n>` and `V4_TOUCH_KB=<n>` (families mem_high J3, and later mmap_lock J1, direct_reclaim J4; C, Go, Python)

- `V4_WORKSET_MB`: at start the program maps `n` MB of anonymous memory and touches every page once; it holds it for
  the whole run.
- `V4_TOUCH_KB`: on every request the SERVER maps `n` KB of anonymous memory, touches every page and unmaps it, so each
  request makes a fresh memory charge in the kernel (C `mmap`/`munmap`, Go `syscall.Mmap`/`Munmap`, Python `mmap`).
- No fault word: the faults come from outside (memory.high, a neighbour). Java and Node are skipped: their runtimes
  keep their own heaps, so a request does not reach the kernel for memory (owner rule: skip a language that needs a
  workaround).

### `V4_ALLOC_KB=<n>` and the word `trim_storm` (family trim_storm, J2; C, Python)

- Setting (healthy runs too): on every request the SERVER allocates `n` KB with the C library's `malloc`, touches every
  page and frees it. With glibc's default (dynamic) thresholds the freed block stays in the program and is reused, so
  there are no new page faults.
- Word `trim_storm`: the program calls `mallopt(M_MMAP_THRESHOLD, 64 MB)` and `mallopt(M_TRIM_THRESHOLD, 0)`, so every
  free gives the memory back to the kernel (heap shrink or `madvise(MADV_DONTNEED)`) and the next request faults it in
  again (glibc bug 17195's pattern). When the word goes, the trim threshold is set back to 64 MB.
- Python: `bytearray(n)` is above pymalloc's limit, so it comes from glibc `malloc`; `mallopt` through `ctypes`.
  Go, Java and Node use their own allocators (skipped).

### `V4_FLOCK_FILE=<path>` and the word `flock_hold` (family flock_contention, J9; C, Go, Python)

- Setting (healthy runs too): every CLIENT worker opens `<path>` once and takes `flock(LOCK_EX)` on it before each
  request (after the stale-lock file, before the latency clock starts) and `flock(LOCK_UN)` after it. Held for
  microseconds, so the workers seldom wait.
- Word `flock_hold`: the holder sleeps 5 ms inside the lock, so the other three wait in `flock`.
- Java (`FileLock` is per process) and Node (no `flock`) are skipped.

### The word `mmap_churn` (family mmap_lock, J1; C, Go, Python)

- One extra thread (started always, idle until the word) maps 1 MB of anonymous memory, touches every page and unmaps
  it, in a tight loop (64 KB with one page, the first version, made almost no contention). Each map and unmap takes the process's memory-map lock for writing.
- The recipe also sets `V4_TOUCH_KB`, so every request maps and unmaps memory too: the workers then wait for that
  lock inside their own `mmap`/`munmap` calls. (Since kernel 6.4, page faults mostly use per-VMA locks, so the
  contention is between the map and unmap calls, not the faults.)

### `V4_UDP=1` and the word `small_rcvbuf` (family udp_drops, J7; all five)

- Setting (healthy runs too): a sender thread sends 100 numbered 512-byte datagrams every 50 ms to port+2 on
  127.0.0.1; a receiver thread reads them and counts gaps in the numbers. The receiver's buffer is the default.
- Word `small_rcvbuf`: the receiver sets its receive buffer to 4 KB, so the bursts overflow it and the kernel drops
  datagrams at the socket; when the word goes it is set back to 106,496 bytes (the kernel doubles it to the default).
- New stats field `udp_lost=<n>` at the end of the line: datagrams missing in that second. Nothing reports an error.

### `V4_PREFORK=<n>` and the word `herd` (family accept_herd, J5; C, Python)

- Setting (healthy runs too): after `listen` the server forks `n` child processes; each waits on the shared listening
  socket (non-blocking) with `epoll` registered `EPOLLIN | EPOLLEXCLUSIVE`, so about one child wakes per connection,
  accepts it and serves it. The parent only runs the clients and the stats line. Children die with the parent.
- Word `herd` (read by each child every 100 ms): each child registers again WITHOUT `EPOLLEXCLUSIVE`, so every new
  connection wakes all children; all but one get EAGAIN from `accept`.
- New stats field `herd_misses=<n>` at the end: failed accepts of all children in that second (shared memory slots).
- Used with `V4_CHURN=1` (a new connection per request). Go, Java and Node manage epoll inside their runtimes (skipped).

### `V4_CACHE_KEYS=<n>` and the word `cache_flush` (family cache_stampede, E4; C, Go, Python)

- Setting (healthy runs too): each CLIENT request picks one of `n` keys at random; a key already in the client's
  shared cache is answered locally (counted in `reqs`, no server call), a miss calls the server and stores the key.
  Once warm, the server gets almost no calls (`calls` near 0).
- Word `cache_flush`: the main loop empties the cache every 5 s, so after each flush all workers miss at once and the
  server gets a burst of calls.

### `V4_LOG_FILE=<path>` (family slow_log_volume, C6) and `V4_READ_DROP=1` (family disk_read_errors, C8); C, Go, Python

- `V4_LOG_FILE`: the SERVER appends one short line per request to `<path>`, opened `O_APPEND | O_SYNC` (each write
  waits for the device). A failed write counts in `file_errs`.
- `V4_READ_DROP=1` (with `V4_READ_FILE`): after each 64 KB read the pages are dropped from the page cache
  (`posix_fadvise(DONTNEED)`), so every read goes to the device. New stats field `read_errs=<n>` at the end: reads
  that failed (EIO) in that second.
- No fault words: both faults are below the file system (device-mapper, `lib/dm.sh`).

### The words `neg_dentries` (family slab_growth, B7) and `slow_leak` (family slow_memory_leak, B1); C, Go, Python

- `neg_dentries`: one thread (idle without the word) calls `stat` on `/tmp/v4neg/n<pid>_<k>`, a new name each time;
  none exists, so each call leaves a negative dentry in the kernel's dentry cache (slab memory, charged to the
  program's memory group).
- `slow_leak`: once a second the program allocates 1 MB, touches it and keeps it (never freed).


### The word `wrong_results` (family wrong_results, E14; C only)

- The server answers `y` bytes instead of `x`, at the same speed; the client checks the first byte of every answer and
  counts the wrong ones in a new stats field `bad_answers=<n>` (C only, at the end of the line). A negative control:
  nothing changes in the kernel.

### The word `reexec` (family cold_start, B6; C, Go, Python)

- Every 15 s of its own life, the program replaces itself with a fresh copy of itself (`exec` of `/proc/self/exe`;
  the process id stays the same, so the collector and the sampler keep following it). The new copy starts from
  nothing: runtime start, imports, connections. C closes every inherited descriptor above stderr first (its sockets
  are not close-on-exec); Go and Python sockets are close-on-exec already. Java and Node have no exec of themselves.

