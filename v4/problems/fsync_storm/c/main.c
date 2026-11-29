// fsync_storm (C). See ../problem.sh.
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static double now_ms(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
static int cmp(const void *x, const void *y) { double a = *(double *)x, b = *(double *)y; return (a > b) - (a < b); }

int main(void) {
    const char *flag = getenv("V4_FLAG") ? getenv("V4_FLAG") : "/dev/shm/v4_fault";
    int fd = open("/mnt/v4io/c.log", O_WRONLY | O_CREAT | O_APPEND, 0644);
    if (fd < 0) { perror("open"); return 1; }
    char rec[256]; memset(rec, 'r', sizeof rec); rec[255] = '\n';
    double lat[2000]; int n = 0; long fsyncs = 0;
    double next = now_ms(), last_sync = next, report = next + 1000;
    int fault = 0;
    for (;;) {
        double t0 = now_ms();
        write(fd, rec, sizeof rec);
        if (fault || t0 - last_sync >= 1000) { fdatasync(fd); fsyncs++; last_sync = t0; }
        if (n < 2000) lat[n++] = now_ms() - t0;
        if (now_ms() >= report) {
            qsort(lat, n, sizeof(double), cmp);
            printf("stats writes=%d fsyncs=%ld write_p99_ms=%.3f fault=%d\n", n, fsyncs, n ? lat[n * 99 / 100] : 0.0, fault);
            fflush(stdout);
            n = 0; fsyncs = 0; report += 1000;
            if (now_ms() > report) report = now_ms() + 1000;
            fault = access(flag, F_OK) == 0;
        }
        next += 2;
        double d = next - now_ms();
        if (d > 0) usleep((useconds_t)(d * 1000)); else next = now_ms();
    }
}
