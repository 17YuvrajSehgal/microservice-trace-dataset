// svc (C, pthreads, a thread per connection). See ../README.md.
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <dirent.h>
#include <errno.h>
#include <netdb.h>
#include <fcntl.h>
#include <malloc.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/file.h>
#include <sys/prctl.h>
#include <sys/inotify.h>
#include <sys/ipc.h>
#include <sys/mman.h>
#include <sys/sem.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

enum { NONE, SPIN, FD, ZOMBIE, THREAD, CHURN, SLOW_ACCEPT, SLOW_SERVER, FILE_SCAN, BAD_PORT, SHORT_TIMEOUT, STUCK_CALL, SEM_LEAK, INOTIFY_LEAK, TRIM_STORM, FLOCK_HOLD, MMAP_CHURN, SMALL_RCVBUF, CACHE_FLUSH, NEG_DENTRIES, SLOW_LEAK, WRONG_RESULTS, REEXEC, NMODES };
static atomic_int mode;
static int port = 9100, backlog = 128, churn_env, retry_env, read_fd = -1, work_us = 100;
static off_t read_size;
static atomic_long reqs, errs, calls, accepted, open_conns, nth, opens, ferrs, tmpn;
static const char *host = "127.0.0.1", *tmp_dir;          // V4_HOST, V4_TMP_DIR (batch 4)
// batch 5: V4_SERVER_SLEEP_MS, V4_STUCK (1 fifo, 2 child), V4_FIFO, V4_LOCK_FILE, V4_SEM
static int sleep_ms, stuck, sem_env;
static const char *fifo = "/dev/shm/v4_fifo", *lock_file;
static atomic_long lock_waits, sem_errs, semn;
// T0.8 J6: V4_WATCH_DIR - every 10th request an inotify watch on a new empty file there, removed unless inotify_leak
static const char *watch_dir; static int ino_fd = -1; static atomic_long watch_errs, watchn;
// T0.8 J3/J1/J4: V4_WORKSET_MB (anonymous memory mapped and touched once at start, held), V4_TOUCH_KB (per request:
// map, touch and unmap that much anonymous memory, so every request makes a fresh memory charge)
static size_t touch_bytes; static char *workset;
// T0.8 J2: V4_ALLOC_KB - per request malloc, touch and free that much; the word trim_storm sets glibc's trim threshold
// to 0 (and keeps such blocks out of mmap), so every free hands the memory back and the next request faults it in
static size_t alloc_bytes;
// T0.8 J9: V4_FLOCK_FILE - every client worker takes flock(LOCK_EX) on that one file around each request; the word
// flock_hold makes the holder sleep 5 ms inside the lock
static const char *flock_file;
// T0.8 E4: V4_CACHE_KEYS=<n> - the client keeps an n-key cache in front of the server (a hit is answered locally,
// a miss calls the server and stores the key); the word cache_flush empties it every 5 s
static int cache_keys; static atomic_char cache[4096];
// T0.8 C6: V4_LOG_FILE - the server appends one log line per request with O_SYNC; C8: V4_READ_DROP=1 - after each
// read of V4_READ_FILE the pages are dropped from the cache (so the next read goes to the device); read_errs counts
// failed reads
static int log_fd = -1, read_drop; static atomic_long read_errs;
// T0.8 E14: the word wrong_results - the server answers 'y' bytes instead of 'x', at the same speed; the client
// checks the first byte of every answer and counts the wrong ones (bad_answers)
static char bad[1 << 20]; static atomic_long bad_answers;
// T0.8 J1: the word mmap_churn - one extra thread maps, touches and unmaps 64 KB in a tight loop, taking the
// process's memory-map lock for writing again and again (the workers' own mmap per request: V4_TOUCH_KB)
// T0.8 J7: V4_UDP=1 - a sender sends 100 numbered 512-byte datagrams every 50 ms to port+2 on 127.0.0.1; a receiver
// counts gaps in the numbers (udp_lost); the word small_rcvbuf sets the receiver's buffer to 4 KB
static int udp_on, udp_fd = -1; static atomic_long udp_lost;
static void *udp_rx(void *a) {
    (void)a; unsigned char b[2048]; long expect = -1;
    for (;;) {
        ssize_t n = recv(udp_fd, b, sizeof b, 0);
        if (n < 4) continue;
        long s = b[0] | b[1] << 8 | b[2] << 16 | (long)b[3] << 24;
        if (expect >= 0 && s > expect) atomic_fetch_add(&udp_lost, s - expect);
        expect = s + 1;
    }
    return NULL;
}
static void *udp_tx(void *a) {
    (void)a; int fd = socket(AF_INET, SOCK_DGRAM, 0); unsigned char b[512] = {0}; unsigned long seq = 0;
    struct sockaddr_in to = {.sin_family = AF_INET, .sin_port = htons(port + 2)}; to.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    for (;;) {
        for (int i = 0; i < 100; i++, seq++) { b[0] = seq; b[1] = seq >> 8; b[2] = seq >> 16; b[3] = seq >> 24; sendto(fd, b, sizeof b, 0, (struct sockaddr *)&to, sizeof to); }
        usleep(50000);
    }
    return NULL;
}
// T0.8 B7: the word neg_dentries - one thread looks up names that do not exist under /tmp/v4neg, each new (so each
// leaves a negative dentry in the kernel's cache, charged to the program's memory group)
static void *neg_lookup(void *a) {
    (void)a; char p[96]; unsigned long n = 0; struct stat st;
    for (;;) {
        if (atomic_load(&mode) != NEG_DENTRIES) { usleep(100000); continue; }
        snprintf(p, sizeof p, "/tmp/v4neg/n%d_%lu", getpid(), n++);
        stat(p, &st);
    }
    return NULL;
}
static void *churner(void *a) {
    (void)a;
    for (;;) {
        if (atomic_load(&mode) != MMAP_CHURN) { usleep(100000); continue; }
        // 1 MB, every page touched (changed after the local pilot: 64 KB with one page made almost no contention)
        char *b = mmap(NULL, 1 << 20, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (b != MAP_FAILED) { for (int i = 0; i < 1 << 20; i += 4096) b[i] = 1; munmap(b, 1 << 20); }
    }
    return NULL;
}
static char **files; static int nfiles;                    // file_scan: /usr/share/doc/*/copyright
static pthread_mutex_t lat_m = PTHREAD_MUTEX_INITIALIZER;
static double lat[40000];
static int nlat;
static char big[1 << 20];

static double now_ms(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
static void spin_us(long us) { double t0 = now_ms(); while ((now_ms() - t0) * 1000 < us) { } }
static int send_all(int fd, const char *b, size_t n) {
    while (n) { ssize_t k = send(fd, b, n, MSG_NOSIGNAL); if (k <= 0) return -1; b += k; n -= k; }
    return 0;
}
static void *forever(void *a) { for (;;) pause(); }

static void work(void) {
    atomic_fetch_add(&calls, 1);
    spin_us(work_us);
    if (read_fd >= 0) {
        static __thread char b[65536]; off_t o = (rand() % (read_size / 65536)) * 65536;
        if (pread(read_fd, b, sizeof b, o) < 0) atomic_fetch_add(&read_errs, 1);
        if (read_drop) posix_fadvise(read_fd, o, sizeof b, POSIX_FADV_DONTNEED);
    }
    if (log_fd >= 0) {
        char l[96]; int k = snprintf(l, sizeof l, "req %ld served\n", (long)atomic_load(&calls));
        if (write(log_fd, l, k) < 0) atomic_fetch_add(&ferrs, 1);
    }
    if (tmp_dir) {                                          // every 10th request: a small temp file, made and removed
        long n = atomic_fetch_add(&tmpn, 1);
        if (n % 10 == 0) {
            char p[512]; snprintf(p, sizeof p, "%s/svc_%d_%ld.tmp", tmp_dir, getpid(), n);
            int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
            if (f < 0) atomic_fetch_add(&ferrs, 1);
            else { if (write(f, "0123456789abcdef", 16) != 16) atomic_fetch_add(&ferrs, 1); close(f); unlink(p); }
        }
    }
    switch (atomic_load(&mode)) {
    case FILE_SCAN:
        if (nfiles) {
            static __thread char b[4096];
            int f = open(files[atomic_fetch_add(&nth, 1) % nfiles], O_RDONLY);
            if (f >= 0) { if (read(f, b, sizeof b) < 0) { } close(f); }
            atomic_fetch_add(&opens, 1);
        }
        break;
    case SPIN: spin_us(2000); break;
    case FD: if (atomic_fetch_add(&nth, 1) % 10 == 0) open("/etc/passwd", O_RDONLY); break;
    case ZOMBIE: if (atomic_fetch_add(&nth, 1) % 10 == 0 && fork() == 0) _exit(0); break;
    case THREAD: if (atomic_fetch_add(&nth, 1) % 10 == 0) { pthread_t t; pthread_create(&t, NULL, forever, NULL); pthread_detach(t); } break;
    case SLOW_SERVER: usleep(30000); break;
    }
    if (sem_env && atomic_fetch_add(&semn, 1) % 10 == 0) {  // every 10th request: a semaphore set, removed at once unless sem_leak
        int id = semget(IPC_PRIVATE, 1, IPC_CREAT | 0600);
        if (id < 0) atomic_fetch_add(&sem_errs, 1);
        else if (atomic_load(&mode) != SEM_LEAK) semctl(id, 0, IPC_RMID);
    }
    if (alloc_bytes) {
        char *b = malloc(alloc_bytes);
        if (b) { for (size_t i = 0; i < alloc_bytes; i += 4096) b[i] = 1; free(b); }
    }
    if (touch_bytes) {
        char *b = mmap(NULL, touch_bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (b != MAP_FAILED) { for (size_t i = 0; i < touch_bytes; i += 4096) b[i] = 1; munmap(b, touch_bytes); }
    }
    if (ino_fd >= 0) {
        long n = atomic_fetch_add(&watchn, 1);
        if (n % 10 == 0) {
            char p[512]; snprintf(p, sizeof p, "%s/w_%d_%ld", watch_dir, getpid(), n);
            int f = open(p, O_WRONLY | O_CREAT, 0644); if (f >= 0) close(f);
            int wd = inotify_add_watch(ino_fd, p, IN_MODIFY);
            if (wd < 0) { atomic_fetch_add(&watch_errs, 1); unlink(p); }
            else if (atomic_load(&mode) != INOTIFY_LEAK) { inotify_rm_watch(ino_fd, wd); unlink(p); }
        }
    }
    if (sleep_ms) usleep(sleep_ms * 1000);
}

static void *conn(void *a) {
    int fd = (int)(long)a;
    char buf[4096]; size_t have = 0;
    atomic_fetch_add(&open_conns, 1);
    for (;;) {
        ssize_t k = recv(fd, buf + have, sizeof buf - have - 1, 0);
        if (k <= 0) break;
        have += k; buf[have] = 0;
        char *line = buf, *nl;
        while ((nl = memchr(line, '\n', have - (line - buf)))) {
            *nl = 0;
            if (line[0] == 'R') { long n = atol(line + 2); work(); if (send_all(fd, atomic_load(&mode) == WRONG_RESULTS ? bad : big, n > 0 && n <= (long)sizeof big ? n : 1024)) goto out; }
            else if (!strncmp(line, "GET", 3)) { if (send_all(fd, big, sizeof big)) goto out; }
            line = nl + 1;
        }
        have -= line - buf; memmove(buf, line, have);
        if (have == sizeof buf - 1) have = 0;
    }
out:
    close(fd);
    atomic_fetch_sub(&open_conns, 1);
    return NULL;
}

// T0.8 J5: V4_PREFORK=<n> - after listen, n child processes wait on the listening socket with epoll and accept
// themselves (healthy: EPOLLEXCLUSIVE, one wakes per connection); the word herd makes each child register again
// without it, so every child wakes and all but one get EAGAIN from accept. Misses go to a shared slot per child.
static int prefork; static volatile long *herd_slots; static long herd_last;
static void herd_child(int s, int idx, const char *flag) {
    prctl(PR_SET_PDEATHSIG, SIGKILL);
    int ep = epoll_create1(0), cur = -1; double last = 0;
    for (;;) {
        double t = now_ms();
        if (t - last >= 100) {
            last = t; char w[64] = ""; FILE *f = fopen(flag, "r");
            if (f) { if (!fgets(w, sizeof w, f)) w[0] = 0; fclose(f); }
            w[strcspn(w, "\r\n")] = 0; int herd = !strcmp(w, "herd");
            if (herd != cur) {
                if (cur >= 0) epoll_ctl(ep, EPOLL_CTL_DEL, s, NULL);
                struct epoll_event ev = {.events = EPOLLIN | (herd ? 0 : EPOLLEXCLUSIVE), .data.fd = s};
                epoll_ctl(ep, EPOLL_CTL_ADD, s, &ev); cur = herd;
            }
        }
        struct epoll_event e;
        if (epoll_wait(ep, &e, 1, 100) <= 0) continue;
        int c = accept(s, NULL, NULL);
        if (c < 0) { if (errno == EAGAIN || errno == EWOULDBLOCK) herd_slots[idx]++; continue; }
        conn((void *)(long)c);
    }
}
static long herd_delta(void) {                             // J5: misses of all children since the last stats line
    if (!prefork) return 0;
    long sum = 0; for (int i = 0; i < prefork && i < 512; i++) sum += herd_slots[i];
    long d = sum - herd_last; herd_last = sum; return d;
}
static void *acceptor(void *a) {
    int s = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    struct sockaddr_in sa = {.sin_family = AF_INET, .sin_port = htons(port), .sin_addr.s_addr = INADDR_ANY};
    if (bind(s, (void *)&sa, sizeof sa) || listen(s, backlog)) { perror("listen"); exit(1); }
    if (prefork > 0) {                                      // J5: the children accept; this thread only waits
        fcntl(s, F_SETFL, fcntl(s, F_GETFL) | O_NONBLOCK);
        const char *flag = getenv("V4_FLAG") ? getenv("V4_FLAG") : "/dev/shm/v4_fault";
        for (int i = 0; i < prefork && i < 512; i++) if (fork() == 0) { herd_child(s, i, flag); _exit(0); }
        for (;;) pause();
    }
    for (;;) {
        int c = accept(s, NULL, NULL);
        if (c < 0) continue;
        atomic_fetch_add(&accepted, 1);
        if (atomic_load(&mode) == SLOW_ACCEPT) usleep(20000);
        pthread_t t; pthread_create(&t, NULL, conn, (void *)(long)c); pthread_detach(t);
    }
}

static int dial(int timeout_ms, int to_port) {
    // the address is looked up on every new connection (V4_HOST may be a name: wrong_dns)
    struct addrinfo hints = {.ai_family = AF_INET, .ai_socktype = SOCK_STREAM}, *ai;
    if (getaddrinfo(host, NULL, &hints, &ai)) return -1;
    struct sockaddr_in sa = *(struct sockaddr_in *)ai->ai_addr;
    freeaddrinfo(ai);
    sa.sin_port = htons(to_port);
    int s = socket(AF_INET, SOCK_STREAM, 0);
    struct timeval tv = {timeout_ms / 1000, (timeout_ms % 1000) * 1000}, ctv = {3, 0};
    setsockopt(s, SOL_SOCKET, SO_SNDTIMEO, &ctv, sizeof ctv);       // connect waits at most 3 s
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
    if (connect(s, (void *)&sa, sizeof sa)) { close(s); return -1; }
    return s;
}

static int one_request(int *fd, int timeout_ms, int to_port) {
    if (*fd < 0 && (*fd = dial(timeout_ms, to_port)) < 0) return -1;
    char b[1024]; size_t got = 0;
    if (send_all(*fd, "R 1024\n", 7)) goto bad;
    // short_timeout: the socket timeout is rounded up to kernel ticks (5 ms waited 8 to 12 ms at 250 Hz); poll is exact
    if (timeout_ms == 5 && poll(&(struct pollfd){.fd = *fd, .events = POLLIN}, 1, 5) <= 0) goto bad;
    while (got < sizeof b) { ssize_t k = recv(*fd, b, sizeof b - got, 0); if (k <= 0) goto bad; got += k; }
    if (b[0] != 'x') atomic_fetch_add(&bad_answers, 1);     // E14: the answer is wrong (the server sent 'y')
    return 0;
bad:
    close(*fd); *fd = -1; return -1;
}

static void *client(void *a) {
    int fd = -1, tmo = retry_env ? 20 : 3000, stuck_done = 0;
    char lock[600] = "";
    if (lock_file) snprintf(lock, sizeof lock, "%s.%d", lock_file, (int)(long)a);
    int flk = flock_file ? open(flock_file, O_RDWR | O_CREAT, 0644) : -1;   // J9: one open file per worker
    unsigned seed = (unsigned)(long)a * 7919u + 1u;
    double next = now_ms();
    for (;;) {
        next += 10;
        double d = next - now_ms();
        if (d > 0) usleep((useconds_t)(d * 1000)); else next = now_ms();
        int m = atomic_load(&mode), st = m == SHORT_TIMEOUT, want = st ? 5 : retry_env ? 20 : 3000;
        if (m != STUCK_CALL) stuck_done = 0;
        else if (stuck && !stuck_done) {                    // one blocking call, no timeout, once per time the word is on
            stuck_done = 1;
            if (stuck == 1) { int f = open(fifo, O_RDONLY); if (f >= 0) close(f); }
            else {
                pid_t p = fork();
                if (p == 0) { execlp("sleep", "sleep", "1000000", (char *)NULL); _exit(127); }
                if (p > 0) waitpid(p, NULL, 0);
            }
        }
        if (want != tmo) { tmo = want; if (fd >= 0) { close(fd); fd = -1; } }   // the timeout is set when dialling
        int ck = -1;
        if (cache_keys) {                                   // E4: a cache hit never reaches the server
            ck = rand_r(&seed) % cache_keys;
            if (atomic_load(&cache[ck])) { atomic_fetch_add(&reqs, 1); continue; }
        }
        if (*lock) {                                        // stale_lock: an existing lock file is waited for, for ever
            int lf;
            while ((lf = open(lock, O_WRONLY | O_CREAT | O_EXCL, 0644)) < 0 && errno == EEXIST) { atomic_fetch_add(&lock_waits, 1); usleep(10000); }
            if (lf >= 0) close(lf);
        }
        if (flk >= 0) { flock(flk, LOCK_EX); if (atomic_load(&mode) == FLOCK_HOLD) usleep(5000); }
        double t0 = now_ms();
        int ok = 0;
        // bad_port: a client set to the wrong port - it drops its connection and dials one where nothing listens
        int bad = atomic_load(&mode) == BAD_PORT;
        if (bad && fd >= 0) { close(fd); fd = -1; }
        for (int i = 0; i < (retry_env && !st ? 4 : 1) && !ok; i++) ok = one_request(&fd, tmo, bad ? port + 1 : port) == 0;
        if (*lock) unlink(lock);
        if (flk >= 0) flock(flk, LOCK_UN);
        if (churn_env || atomic_load(&mode) == CHURN) { if (fd >= 0) close(fd); fd = -1; }
        if (!ok) { atomic_fetch_add(&errs, 1); continue; }
        if (ck >= 0) atomic_store(&cache[ck], 1);
        atomic_fetch_add(&reqs, 1);
        pthread_mutex_lock(&lat_m); if (nlat < 40000) lat[nlat++] = now_ms() - t0; pthread_mutex_unlock(&lat_m);
    }
}

static int cmp(const void *x, const void *y) { double a = *(double *)x, b = *(double *)y; return (a > b) - (a < b); }
static int strcmp_ptr(const char **a, const char **b) { return strcmp(*a, *b); }

int main(void) {
    double t_start = now_ms();                             // T0.8 B6: this copy's start, for reexec
    const char *flag = getenv("V4_FLAG") ? getenv("V4_FLAG") : "/dev/shm/v4_fault";
    if (getenv("V4_PORT")) port = atoi(getenv("V4_PORT"));
    if (getenv("V4_WORK_US")) work_us = atoi(getenv("V4_WORK_US"));
    if (getenv("V4_BACKLOG")) backlog = atoi(getenv("V4_BACKLOG"));
    churn_env = getenv("V4_CHURN") && atoi(getenv("V4_CHURN"));
    retry_env = getenv("V4_RETRY") && atoi(getenv("V4_RETRY"));
    if (getenv("V4_READ_FILE") && (read_fd = open(getenv("V4_READ_FILE"), O_RDONLY)) >= 0) read_size = lseek(read_fd, 0, SEEK_END);
    if (getenv("V4_HOST") && *getenv("V4_HOST")) host = getenv("V4_HOST");
    if (getenv("V4_TMP_DIR") && *getenv("V4_TMP_DIR")) tmp_dir = getenv("V4_TMP_DIR");
    if (getenv("V4_SERVER_SLEEP_MS")) sleep_ms = atoi(getenv("V4_SERVER_SLEEP_MS"));
    if (getenv("V4_STUCK")) stuck = !strcmp(getenv("V4_STUCK"), "fifo") ? 1 : !strcmp(getenv("V4_STUCK"), "child") ? 2 : 0;
    if (getenv("V4_FIFO") && *getenv("V4_FIFO")) fifo = getenv("V4_FIFO");
    if (getenv("V4_LOCK_FILE") && *getenv("V4_LOCK_FILE")) lock_file = getenv("V4_LOCK_FILE");
    sem_env = getenv("V4_SEM") && atoi(getenv("V4_SEM"));
    if (getenv("V4_PREFORK") && (prefork = atoi(getenv("V4_PREFORK"))) > 0)
        herd_slots = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    udp_on = getenv("V4_UDP") && atoi(getenv("V4_UDP"));
    if (getenv("V4_LOG_FILE") && *getenv("V4_LOG_FILE")) log_fd = open(getenv("V4_LOG_FILE"), O_WRONLY | O_APPEND | O_CREAT | O_SYNC, 0644);
    read_drop = getenv("V4_READ_DROP") && atoi(getenv("V4_READ_DROP"));
    if (getenv("V4_CACHE_KEYS")) { cache_keys = atoi(getenv("V4_CACHE_KEYS")); if (cache_keys > 4096) cache_keys = 4096; }
    if (getenv("V4_FLOCK_FILE") && *getenv("V4_FLOCK_FILE")) flock_file = getenv("V4_FLOCK_FILE");
    if (getenv("V4_ALLOC_KB")) alloc_bytes = (size_t)atoi(getenv("V4_ALLOC_KB")) << 10;
    if (getenv("V4_TOUCH_KB")) touch_bytes = (size_t)atoi(getenv("V4_TOUCH_KB")) << 10;
    if (getenv("V4_WORKSET_MB") && atoi(getenv("V4_WORKSET_MB")) > 0) {
        size_t n = (size_t)atoi(getenv("V4_WORKSET_MB")) << 20;
        workset = mmap(NULL, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (workset != MAP_FAILED) for (size_t i = 0; i < n; i += 4096) workset[i] = 1;
    }
    if (getenv("V4_WATCH_DIR") && *getenv("V4_WATCH_DIR")) { watch_dir = getenv("V4_WATCH_DIR"); ino_fd = inotify_init1(IN_NONBLOCK | IN_CLOEXEC); }
    DIR *dd = opendir("/usr/share/doc");                   // file_scan's list, built once, in name order
    for (struct dirent *e; dd && (e = readdir(dd));) {
        if (e->d_name[0] == '.') continue;
        char p[600]; snprintf(p, sizeof p, "/usr/share/doc/%s/copyright", e->d_name);
        if (access(p, R_OK)) continue;
        files = realloc(files, (nfiles + 1) * sizeof *files); files[nfiles++] = strdup(p);
    }
    if (dd) closedir(dd);
    qsort(files, nfiles, sizeof *files, (int (*)(const void *, const void *))strcmp_ptr);
    signal(SIGPIPE, SIG_IGN);
    memset(big, 'x', sizeof big);
    memset(bad, 'y', sizeof bad);
    pthread_t t;
    pthread_create(&t, NULL, acceptor, NULL);
    pthread_create(&t, NULL, churner, NULL);
    pthread_create(&t, NULL, neg_lookup, NULL);
    if (udp_on && (udp_fd = socket(AF_INET, SOCK_DGRAM, 0)) >= 0) {
        struct sockaddr_in me = {.sin_family = AF_INET, .sin_port = htons(port + 2)}; me.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        if (bind(udp_fd, (struct sockaddr *)&me, sizeof me) == 0) { pthread_create(&t, NULL, udp_rx, NULL); pthread_create(&t, NULL, udp_tx, NULL); }
    }
    usleep(300000);
    for (int i = 0; i < 4; i++) pthread_create(&t, NULL, client, (void *)(long)i);
    const char *names[] = {"", "spin_loop", "fd_leak", "zombie_procs", "thread_leak", "conn_churn", "slow_accept", "slow_server",
                           "file_scan", "bad_port", "short_timeout", "stuck_call", "sem_leak", "inotify_leak", "trim_storm", "flock_hold", "mmap_churn", "small_rcvbuf", "cache_flush", "neg_dentries", "slow_leak", "wrong_results", "reexec"};
    for (int tick = 1;; tick++) {
        usleep(100000);
        char w[64] = ""; FILE *f = fopen(flag, "r");
        if (f) { if (!fgets(w, sizeof w, f)) w[0] = 0; fclose(f); w[strcspn(w, "\r\n")] = 0; }
        int m = NONE;
        for (int i = 1; i < NMODES; i++) if (f && !strcmp(w, names[i])) m = i;
        atomic_store(&mode, m);
        // T0.8 B6: the word reexec - replace this process with a fresh copy every 15 s (same pid: exec, not fork).
        // Sockets are not close-on-exec here, so every inherited descriptor above stderr is closed first.
        if (m == REEXEC && now_ms() - t_start >= 15000) {
            fflush(stdout);
            for (int fd = 3; fd < 4096; fd++) close(fd);
            execv("/proc/self/exe", (char *[]){"svc_c", NULL});
        }
        static double last_flush;                          // E4: empty the client cache every 5 s while the word is on
        if (cache_keys && m == CACHE_FLUSH && now_ms() - last_flush >= 5000) { for (int i = 0; i < cache_keys; i++) atomic_store(&cache[i], 0); last_flush = now_ms(); }
        static int small_on;                               // J7: the receiver's buffer follows the word
        if (udp_fd >= 0 && (m == SMALL_RCVBUF) != small_on) { small_on = m == SMALL_RCVBUF; int v = small_on ? 4096 : 106496; setsockopt(udp_fd, SOL_SOCKET, SO_RCVBUF, &v, sizeof v); }
        static int trim_on;                                // J2: switch glibc's trim behaviour with the word
        if (m == TRIM_STORM && !trim_on) { mallopt(M_MMAP_THRESHOLD, 64 << 20); mallopt(M_TRIM_THRESHOLD, 0); trim_on = 1; }
        else if (m != TRIM_STORM && trim_on) { mallopt(M_TRIM_THRESHOLD, 64 << 20); trim_on = 0; }
        if (tick % 10) continue;
        if (m == SLOW_LEAK) {                              // T0.8 B1: keep 1 MB more every second, touched, never freed
            char *b = malloc(1 << 20); if (b) memset(b, 1, 1 << 20);
        }
        pthread_mutex_lock(&lat_m);
        qsort(lat, nlat, sizeof(double), cmp);
        double p99 = nlat ? lat[nlat * 99 / 100] : 0; nlat = 0;
        pthread_mutex_unlock(&lat_m);
        long r = atomic_exchange(&reqs, 0), c = atomic_exchange(&calls, 0), e = atomic_exchange(&errs, 0);
        printf("stats reqs=%ld p99_ms=%.3f errs=%ld calls=%ld calls_per_req=%.2f accepted=%ld open_conns=%ld opens=%ld file_errs=%ld lock_waits=%ld sem_errs=%ld watch_errs=%ld udp_lost=%ld herd_misses=%ld read_errs=%ld bad_answers=%ld\n",
               r, p99, e, c, r + e ? (double)c / (r + e) : 0.0, atomic_exchange(&accepted, 0), atomic_load(&open_conns),
               atomic_exchange(&opens, 0), atomic_exchange(&ferrs, 0), atomic_exchange(&lock_waits, 0), atomic_exchange(&sem_errs, 0),
               atomic_exchange(&watch_errs, 0), atomic_exchange(&udp_lost, 0), herd_delta(), atomic_exchange(&read_errs, 0), atomic_exchange(&bad_answers, 0));
        fflush(stdout);
    }
}
