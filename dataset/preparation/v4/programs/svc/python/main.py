# svc (Python, a thread per connection). See ../README.md.
import ctypes
import fcntl
import mmap
import os
import random
import socket
import sys
import subprocess
import threading
import time

FLAG = os.environ.get("V4_FLAG", "/dev/shm/v4_fault")
PORT = int(os.environ.get("V4_PORT", "9100"))
BACKLOG = int(os.environ.get("V4_BACKLOG", "128"))
WORK_US = int(os.environ.get("V4_WORK_US", "100"))
CHURN = os.environ.get("V4_CHURN") == "1"
RETRY = os.environ.get("V4_RETRY") == "1"
READ = os.environ.get("V4_READ_FILE")
read_fd = os.open(READ, os.O_RDONLY) if READ else None
read_size = os.lseek(read_fd, 0, os.SEEK_END) if read_fd is not None else 0
READ_DROP = os.environ.get("V4_READ_DROP") == "1"    # T0.8 C8: drop the read pages after each read
LOGF = os.environ.get("V4_LOG_FILE")                   # T0.8 C6: one O_SYNC log line per request
log_fd = os.open(LOGF, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_SYNC, 0o644) if LOGF else None
BIG = b"x" * (1 << 20)
HOST = os.environ.get("V4_HOST") or "127.0.0.1"      # looked up on every new connection (batch 4: wrong_dns)
TMP = os.environ.get("V4_TMP_DIR") or None              # every 10th request: a small temp file (batch 4: inode_full)
FILES = [p for p in (os.path.join("/usr/share/doc", d, "copyright") for d in sorted(os.listdir("/usr/share/doc")))
         if os.access(p, os.R_OK)]                       # file_scan's list, in name order
SLEEP_MS = int(os.environ.get("V4_SERVER_SLEEP_MS") or 0)   # batch 5: the server sleeps in every request (short_timeout)
STUCK = os.environ.get("V4_STUCK")                       # batch 5: fifo or child, the kind of blocking call (stuck_call)
FIFO = os.environ.get("V4_FIFO") or "/dev/shm/v4_fifo"
LOCKF = os.environ.get("V4_LOCK_FILE") or None           # batch 5: a lock file per client worker (stale_lock)
libc = ctypes.CDLL(None, use_errno=True) if os.environ.get("V4_SEM") == "1" else None   # batch 5: sem_leak
WATCH = os.environ.get("V4_WATCH_DIR") or None       # T0.8 J6: an inotify watch on a new file every 10th request
ino = ctypes.CDLL(None, use_errno=True) if WATCH else None
ino_fd = ino.inotify_init1(0o4000 | 0o2000000) if ino else -1   # IN_NONBLOCK | IN_CLOEXEC
TOUCH = int(os.environ.get("V4_TOUCH_KB") or 0) << 10  # T0.8 J3/J1/J4: per request, map, touch and unmap anonymous memory
_ws_mb = int(os.environ.get("V4_WORKSET_MB") or 0)     # anonymous memory mapped and touched once at start, held
WORKSET = mmap.mmap(-1, _ws_mb << 20) if _ws_mb else None
ALLOC = int(os.environ.get("V4_ALLOC_KB") or 0) << 10  # T0.8 J2: per request a buffer from malloc, touched and freed
glibc = ctypes.CDLL(None) if ALLOC else None             # the word trim_storm sets the trim threshold to 0 (mallopt)
trim_on = False
FLOCKF = os.environ.get("V4_FLOCK_FILE") or None      # T0.8 J9: flock around each request; flock_hold sleeps 5 ms inside
for _i in range(0, (_ws_mb << 20), 4096):
    WORKSET[_i] = 1
mode = ""
lock = threading.Lock()
cnt = {"reqs": 0, "errs": 0, "calls": 0, "accepted": 0, "open": 0, "nth": 0, "opens": 0, "ferrs": 0, "tmpn": 0,
       "semn": 0, "lockw": 0, "semerrs": 0, "watchn": 0, "watcherrs": 0, "udplost": 0, "readerrs": 0}
lat = []
leaked = []


def add(k, n=1):
    with lock:
        cnt[k] += n
        return cnt[k]


def spin_us(us):
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < us / 1e6:
        pass


def work():
    add("calls")
    spin_us(WORK_US)
    if read_fd is not None:
        o = random.randrange(read_size // 65536) * 65536
        try:
            os.pread(read_fd, 65536, o)
        except OSError:
            add("readerrs")
        if READ_DROP:
            os.posix_fadvise(read_fd, o, 65536, os.POSIX_FADV_DONTNEED)
    if log_fd is not None:
        try:
            os.write(log_fd, f"req {cnt['calls']} served\n".encode())
        except OSError:
            add("ferrs")
    if TMP:
        n = add("tmpn") - 1
        if n % 10 == 0:
            p = os.path.join(TMP, f"svc_{os.getpid()}_{n}.tmp")
            try:
                with open(p, "wb") as f:
                    f.write(b"0123456789abcdef")
                os.unlink(p)
            except OSError:
                add("ferrs")
    m = mode
    if m == "file_scan" and FILES:
        try:
            with open(FILES[(add("nth") - 1) % len(FILES)], "rb") as f:
                f.read(4096)
        except OSError:
            pass
        add("opens")
    elif m == "spin_loop":
        spin_us(2000)
    elif m == "fd_leak" and add("nth") % 10 == 0:
        leaked.append(open("/etc/passwd"))
    elif m == "zombie_procs" and add("nth") % 10 == 0:
        if os.fork() == 0:                       # the child exits at once; nobody waits for it
            os._exit(0)
    elif m == "thread_leak" and add("nth") % 10 == 0:
        threading.Thread(target=threading.Event().wait, daemon=True).start()
    elif m == "slow_server":
        time.sleep(0.03)
    if libc and add("semn") % 10 == 0:
        i = libc.semget(0, 1, 0o1600)            # IPC_PRIVATE, one semaphore, IPC_CREAT | 0600
        if i < 0:
            add("semerrs")
        elif m != "sem_leak":
            libc.semctl(i, 0, 0)                 # IPC_RMID; sem_leak keeps the set
    if ALLOC:
        a = bytearray(ALLOC)                     # above pymalloc's limit, so glibc malloc underneath
        for i in range(0, ALLOC, 4096):
            a[i] = 1
        del a
    if TOUCH:
        b = mmap.mmap(-1, TOUCH)
        for i in range(0, TOUCH, 4096):
            b[i] = 1
        b.close()
    if ino_fd >= 0:
        n = add("watchn") - 1
        if n % 10 == 0:
            p = f"{WATCH}/w_{os.getpid()}_{n}"
            open(p, "w").close()
            wd = ino.inotify_add_watch(ino_fd, p.encode(), 2)   # IN_MODIFY
            if wd < 0:
                add("watcherrs")
                os.unlink(p)
            elif m != "inotify_leak":
                ino.inotify_rm_watch(ino_fd, wd)
                os.unlink(p)
    if SLEEP_MS:
        time.sleep(SLEEP_MS / 1e3)


def conn(s):
    add("open")
    try:
        f = s.makefile("rb")
        for line in f:
            if line.startswith(b"R"):
                try:
                    n = int(line[1:])
                except ValueError:
                    n = 1024
                n = n if 0 < n <= len(BIG) else 1024
                work()
                s.sendall(BIG[:n])
            elif line.startswith(b"GET"):
                s.sendall(BIG)
    except OSError:
        pass
    finally:
        s.close()
        add("open", -1)


PREFORK = int(os.environ.get("V4_PREFORK") or 0)     # T0.8 J5: pre-forked children accept with epoll; word herd
herd_slots = mmap.mmap(-1, 8 * 512) if PREFORK else None   # shared: one miss counter per child
herd_last = 0


def herd_child(ls, idx):
    global lock
    lock = threading.Lock()                    # a lock held by another thread at fork time would stay held here
    ctypes.CDLL(None).prctl(1, 9)              # PR_SET_PDEATHSIG, SIGKILL: die with the parent
    import select
    ep, cur, last = None, None, 0.0
    while True:
        now = time.monotonic()
        if now - last >= 0.1:
            last = now
            try:
                with open(FLAG) as f:
                    herd = f.read().strip() == "herd"
            except OSError:
                herd = False
            if herd != cur:                    # register again: EPOLLEXCLUSIVE cannot be changed in place
                if ep:
                    ep.close()
                ep = select.epoll()
                ep.register(ls.fileno(), select.EPOLLIN | (0 if herd else select.EPOLLEXCLUSIVE))
                cur = herd
        if not ep.poll(0.1, 1):
            continue
        try:
            s, _ = ls.accept()
        except BlockingIOError:                # woken for a connection another child took
            o = idx * 8
            herd_slots[o:o + 8] = (int.from_bytes(herd_slots[o:o + 8], "little") + 1).to_bytes(8, "little")
            continue
        s.setblocking(True)
        conn(s)


def herd_delta():
    global herd_last
    if not PREFORK:
        return 0
    total = sum(int.from_bytes(herd_slots[i * 8:i * 8 + 8], "little") for i in range(min(PREFORK, 512)))
    d, herd_last = total - herd_last, total
    return d


def acceptor():
    ls = socket.socket()
    ls.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    ls.bind(("0.0.0.0", PORT))
    ls.listen(BACKLOG)
    if PREFORK:                                # J5: the children accept; this thread only waits
        ls.setblocking(False)
        for i in range(min(PREFORK, 512)):
            if os.fork() == 0:
                herd_child(ls, i)
                os._exit(0)
        while True:
            time.sleep(3600)
    while True:
        s, _ = ls.accept()
        add("accepted")
        if mode == "slow_accept":
            time.sleep(0.02)
        threading.Thread(target=conn, args=(s,), daemon=True).start()


def client(i):
    c = None
    stuck = False                         # this worker already blocked for the current stuck_call
    nxt = time.monotonic()
    flk = os.open(FLOCKF, os.O_RDWR | os.O_CREAT, 0o644) if FLOCKF else None   # J9: one open file per worker
    while True:
        nxt += 0.01
        d = nxt - time.monotonic()
        if d > 0:
            time.sleep(d)
        else:
            nxt = time.monotonic()
        if mode != "stuck_call":
            stuck = False
        elif STUCK and not stuck:         # one blocking call with no timeout, once per time the word is switched on
            stuck = True
            try:
                if STUCK == "fifo":
                    os.close(os.open(FIFO, os.O_RDONLY))
                elif STUCK == "child":
                    subprocess.call(["sleep", "1000000"])
            except OSError:
                pass
        ck = -1
        if CACHE_KEYS:                    # E4: a cache hit never reaches the server
            ck = random.randrange(CACHE_KEYS)
            if cache[ck]:
                add("reqs")
                continue
        while LOCKF:
            try:
                os.close(os.open(f"{LOCKF}.{i}", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644))
                break
            except FileExistsError:       # somebody holds the lock: wait for ever
                add("lockw")
                time.sleep(0.01)
        if flk is not None:
            fcntl.flock(flk, fcntl.LOCK_EX)
            if mode == "flock_hold":
                time.sleep(0.005)
        t0 = time.monotonic()
        ok = False
        short = mode == "short_timeout"   # 5 ms per call, one attempt
        bad = mode == "bad_port"          # a client set to the wrong port: drop the connection, dial where nothing listens
        if bad and c:
            c.close()
            c = None
        for _ in range(4 if RETRY and not short else 1):
            try:
                if c is None:
                    c = socket.create_connection((HOST, PORT + 1 if bad else PORT), timeout=3)
                c.settimeout(0.005 if short else 0.02 if RETRY else 3)
                c.sendall(b"R 1024\n")
                got = 0
                while got < 1024:
                    b = c.recv(1024 - got)
                    if not b:
                        raise OSError("closed")
                    got += len(b)
                ok = True
                break
            except OSError:
                if c:
                    c.close()
                c = None
        if (CHURN or mode == "conn_churn") and c:
            c.close()
            c = None
        if LOCKF:
            os.unlink(f"{LOCKF}.{i}")
        if flk is not None:
            fcntl.flock(flk, fcntl.LOCK_UN)
        if not ok:
            add("errs")
            continue
        if ck >= 0:
            cache[ck] = 1
        add("reqs")
        with lock:
            lat.append((time.monotonic() - t0) * 1e3)


UDP = os.environ.get("V4_UDP") == "1"                 # T0.8 J7: a numbered UDP stream to port+2; word small_rcvbuf
udp_rs = None
CACHE_KEYS = int(os.environ.get("V4_CACHE_KEYS") or 0)   # T0.8 E4: a client cache; word cache_flush empties it every 5 s
cache = bytearray(CACHE_KEYS)
last_flush = 0.0
small_on = False


def udp_rx():
    expect = -1
    while True:
        d = udp_rs.recv(2048)
        if len(d) < 4:
            continue
        s = int.from_bytes(d[:4], "little")
        if expect >= 0 and s > expect:
            add("udplost", s - expect)
        expect = s + 1


def udp_tx():
    out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    seq = 0
    while True:
        for _ in range(100):
            out.sendto(seq.to_bytes(4, "little") + bytes(508), ("127.0.0.1", PORT + 2))
            seq = (seq + 1) & 0xFFFFFFFF
        time.sleep(0.05)


def churner():                            # T0.8 J1: word mmap_churn - map, touch and unmap 64 KB in a tight loop
    while True:
        if mode != "mmap_churn":
            time.sleep(0.1)
            continue
        b = mmap.mmap(-1, 1 << 20)            # 1 MB, every page touched (64 KB with one page made almost no contention)
        for i in range(0, 1 << 20, 4096):
            b[i] = 1
        b.close()


def neg_lookup():                         # T0.8 B7: word neg_dentries - stat names that do not exist, each new
    n = 0
    pid = os.getpid()
    while True:
        if mode != "neg_dentries":
            time.sleep(0.1)
            continue
        try:
            os.stat(f"/tmp/v4neg/n{pid}_{n}")
        except OSError:
            pass
        n += 1


leak = []                                 # T0.8 B1: word slow_leak keeps 1 MB more every second
threading.Thread(target=neg_lookup, daemon=True).start()
threading.Thread(target=acceptor, daemon=True).start()
threading.Thread(target=churner, daemon=True).start()
if UDP:
    udp_rs = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_rs.bind(("127.0.0.1", PORT + 2))
    threading.Thread(target=udp_rx, daemon=True).start()
    threading.Thread(target=udp_tx, daemon=True).start()
time.sleep(0.3)
for i in range(4):
    threading.Thread(target=client, args=(i,), daemon=True).start()
T_START = time.monotonic()                 # T0.8 B6: this copy's start, for reexec
tick = 0
while True:
    time.sleep(0.1)
    tick += 1
    try:
        with open(FLAG) as f:
            mode = f.read().strip()
    except OSError:
        mode = ""
    if CACHE_KEYS and mode == "cache_flush" and time.monotonic() - last_flush >= 5:   # E4
        cache[:] = bytes(CACHE_KEYS)
        last_flush = time.monotonic()
    if udp_rs and (mode == "small_rcvbuf") != small_on:   # J7: the receiver's buffer follows the word
        small_on = mode == "small_rcvbuf"
        udp_rs.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096 if small_on else 106496)
    # T0.8 B6: the word reexec - replace this process with a fresh copy every 15 s (same pid; Python's sockets are
    # not inherited across exec)
    if mode == "reexec" and time.monotonic() - T_START >= 15:
        sys.stdout.flush()
        os.execv(sys.executable, [sys.executable] + sys.argv)
    if glibc and (mode == "trim_storm") != trim_on:    # J2: M_MMAP_THRESHOLD -3, M_TRIM_THRESHOLD -1
        trim_on = mode == "trim_storm"
        if trim_on:
            glibc.mallopt(-3, 64 << 20)
            glibc.mallopt(-1, 0)
        else:
            glibc.mallopt(-1, 64 << 20)
    if tick % 10:
        continue
    if mode == "slow_leak":
        leak.append(bytearray(1 << 20))      # zero-filled, so every page is touched
    with lock:
        lat.sort()
        p99 = lat[len(lat) * 99 // 100] if lat else 0.0
        lat.clear()
        r, c, e, a, op, fe = cnt["reqs"], cnt["calls"], cnt["errs"], cnt["accepted"], cnt["opens"], cnt["ferrs"]
        lw, se, we, ul, re_ = cnt["lockw"], cnt["semerrs"], cnt["watcherrs"], cnt["udplost"], cnt["readerrs"]
        cnt.update(reqs=0, calls=0, errs=0, accepted=0, opens=0, ferrs=0, lockw=0, semerrs=0, watcherrs=0, udplost=0, readerrs=0)
        o = cnt["open"]
    print(f"stats reqs={r} p99_ms={p99:.3f} errs={e} calls={c} calls_per_req={(c / (r + e)) if r + e else 0:.2f} accepted={a} open_conns={o} opens={op} file_errs={fe} lock_waits={lw} sem_errs={se} watch_errs={we} udp_lost={ul} herd_misses={herd_delta()} read_errs={re_}", flush=True)
