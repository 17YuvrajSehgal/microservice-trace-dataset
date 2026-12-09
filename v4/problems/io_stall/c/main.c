// io_stall (C): append 4 KB and fsync every 5 ms, reporting how long each write+fsync took.
// See ../problem.sh.
// V4_BUFFERED=1 (batch 4, writeback_throttle): 1 MB per write, no fsync, every 1 ms (up to ~1 GB/s of dirty pages),
// at positions cycling over 256 MB so the file stays that size. Unset: the io_stall/fsync behaviour above, unchanged.
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static long now_ns(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1000000000L + t.tv_nsec; }

int main(void) {
    int buffered = getenv("V4_BUFFERED") && atoi(getenv("V4_BUFFERED"));
    int fd = open("/mnt/v4io/c.dat", O_WRONLY | O_CREAT | (buffered ? 0 : O_APPEND), 0644);
    if (fd < 0) { perror("open"); return 1; }
    static char buf[1 << 20];
    memset(buf, 'x', sizeof buf);
    long pos = 0, size = buffered ? (1L << 20) : 4096, step = buffered ? 1000000L : 5000000L;
    long ops = 0, sum = 0, mx = 0, next = now_ns(), report = next + 1000000000L;
    for (;;) {
        long t0 = now_ns();
        if (buffered) { if (pwrite(fd, buf, size, pos) < 0) perror("write"); pos = (pos + size) % (256L << 20); }
        else if (write(fd, buf, size) < 0 || fsync(fd) < 0) perror("write");
        long d = now_ns() - t0;
        ops++; sum += d; if (d > mx) mx = d;
        if (now_ns() >= report) {
            printf("stats ops=%ld op_avg_ms=%.3f op_max_ms=%.3f\n", ops, ops ? sum / 1e6 / ops : 0.0, mx / 1e6);
            fflush(stdout);
            ops = sum = mx = 0;
            report += 1000000000L;
            if (now_ns() > report) report = now_ns() + 1000000000L;
        }
        next += step;
        if (now_ns() > next) next = now_ns();
        struct timespec ts = {next / 1000000000L, next % 1000000000L};
        clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &ts, NULL);
    }
}
