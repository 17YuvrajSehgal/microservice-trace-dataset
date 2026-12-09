// svc (C, pthreads, a thread per connection). See ../README.md.
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <dirent.h>
#include <errno.h>
#include <netdb.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <pthread.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

enum { NONE, SPIN, FD, ZOMBIE, THREAD, CHURN, SLOW_ACCEPT, SLOW_SERVER, FILE_SCAN, BAD_PORT, NMODES };
static atomic_int mode;
static int port = 9100, backlog = 128, churn_env, retry_env, read_fd = -1, work_us = 100;
static off_t read_size;
static atomic_long reqs, errs, calls, accepted, open_conns, nth, opens, ferrs, tmpn;
static const char *host = "127.0.0.1", *tmp_dir;          // V4_HOST, V4_TMP_DIR (batch 4)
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
    if (read_fd >= 0) { static __thread char b[65536]; pread(read_fd, b, sizeof b, (rand() % (read_size / 65536)) * 65536); }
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
            if (line[0] == 'R') { long n = atol(line + 2); work(); if (send_all(fd, big, n > 0 && n <= (long)sizeof big ? n : 1024)) goto out; }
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

static void *acceptor(void *a) {
    int s = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    struct sockaddr_in sa = {.sin_family = AF_INET, .sin_port = htons(port), .sin_addr.s_addr = INADDR_ANY};
    if (bind(s, (void *)&sa, sizeof sa) || listen(s, backlog)) { perror("listen"); exit(1); }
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
    while (got < sizeof b) { ssize_t k = recv(*fd, b, sizeof b - got, 0); if (k <= 0) goto bad; got += k; }
    return 0;
bad:
    close(*fd); *fd = -1; return -1;
}

static void *client(void *a) {
    int fd = -1;
    double next = now_ms();
    for (;;) {
        next += 10;
        double d = next - now_ms();
        if (d > 0) usleep((useconds_t)(d * 1000)); else next = now_ms();
        double t0 = now_ms();
        int ok = 0;
        // bad_port: a client set to the wrong port - it drops its connection and dials one where nothing listens
        int bad = atomic_load(&mode) == BAD_PORT;
        if (bad && fd >= 0) { close(fd); fd = -1; }
        for (int i = 0; i < (retry_env ? 4 : 1) && !ok; i++) ok = one_request(&fd, retry_env ? 20 : 3000, bad ? port + 1 : port) == 0;
        if (churn_env || atomic_load(&mode) == CHURN) { if (fd >= 0) close(fd); fd = -1; }
        if (!ok) { atomic_fetch_add(&errs, 1); continue; }
        atomic_fetch_add(&reqs, 1);
        pthread_mutex_lock(&lat_m); if (nlat < 40000) lat[nlat++] = now_ms() - t0; pthread_mutex_unlock(&lat_m);
    }
}

static int cmp(const void *x, const void *y) { double a = *(double *)x, b = *(double *)y; return (a > b) - (a < b); }
static int strcmp_ptr(const char **a, const char **b) { return strcmp(*a, *b); }

int main(void) {
    const char *flag = getenv("V4_FLAG") ? getenv("V4_FLAG") : "/dev/shm/v4_fault";
    if (getenv("V4_PORT")) port = atoi(getenv("V4_PORT"));
    if (getenv("V4_WORK_US")) work_us = atoi(getenv("V4_WORK_US"));
    if (getenv("V4_BACKLOG")) backlog = atoi(getenv("V4_BACKLOG"));
    churn_env = getenv("V4_CHURN") && atoi(getenv("V4_CHURN"));
    retry_env = getenv("V4_RETRY") && atoi(getenv("V4_RETRY"));
    if (getenv("V4_READ_FILE") && (read_fd = open(getenv("V4_READ_FILE"), O_RDONLY)) >= 0) read_size = lseek(read_fd, 0, SEEK_END);
    if (getenv("V4_HOST") && *getenv("V4_HOST")) host = getenv("V4_HOST");
    if (getenv("V4_TMP_DIR") && *getenv("V4_TMP_DIR")) tmp_dir = getenv("V4_TMP_DIR");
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
    pthread_t t;
    pthread_create(&t, NULL, acceptor, NULL);
    usleep(300000);
    for (int i = 0; i < 4; i++) pthread_create(&t, NULL, client, NULL);
    const char *names[] = {"", "spin_loop", "fd_leak", "zombie_procs", "thread_leak", "conn_churn", "slow_accept", "slow_server",
                           "file_scan", "bad_port"};
    for (int tick = 1;; tick++) {
        usleep(100000);
        char w[64] = ""; FILE *f = fopen(flag, "r");
        if (f) { if (!fgets(w, sizeof w, f)) w[0] = 0; fclose(f); w[strcspn(w, "\r\n")] = 0; }
        int m = NONE;
        for (int i = 1; i < NMODES; i++) if (f && !strcmp(w, names[i])) m = i;
        atomic_store(&mode, m);
        if (tick % 10) continue;
        pthread_mutex_lock(&lat_m);
        qsort(lat, nlat, sizeof(double), cmp);
        double p99 = nlat ? lat[nlat * 99 / 100] : 0; nlat = 0;
        pthread_mutex_unlock(&lat_m);
        long r = atomic_exchange(&reqs, 0), c = atomic_exchange(&calls, 0), e = atomic_exchange(&errs, 0);
        printf("stats reqs=%ld p99_ms=%.3f errs=%ld calls=%ld calls_per_req=%.2f accepted=%ld open_conns=%ld opens=%ld file_errs=%ld\n",
               r, p99, e, c, r + e ? (double)c / (r + e) : 0.0, atomic_exchange(&accepted, 0), atomic_load(&open_conns),
               atomic_exchange(&opens, 0), atomic_exchange(&ferrs, 0));
        fflush(stdout);
    }
}
