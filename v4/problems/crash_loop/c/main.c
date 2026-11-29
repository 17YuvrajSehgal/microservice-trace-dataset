// crash_loop (C): supervisor and worker in one program (V4_ROLE=worker). See ../problem.sh.
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void worker(const char *flag) {
    if (access(flag, F_OK) == 0) { fprintf(stderr, "worker %d: fatal: bad configuration, exiting\n", getpid()); exit(1); }
    printf("worker %d: up\n", getpid()); fflush(stdout);
    for (;;) {                       // the worker re-reads its configuration every 100 ms
        usleep(100000);
        if (access(flag, F_OK) == 0) { fprintf(stderr, "worker %d: fatal: bad configuration after reload, exiting\n", getpid()); exit(1); }
    }
}

int main(void) {
    const char *flag = getenv("V4_FLAG") ? getenv("V4_FLAG") : "/dev/shm/v4_fault";
    const char *role = getenv("V4_ROLE");
    if (role && !strcmp(role, "worker")) worker(flag);
    const char *cmd = getenv("V4_CMD") ? getenv("V4_CMD") : "./crashloop_c";
    char exec_cmd[512]; snprintf(exec_cmd, sizeof exec_cmd, "exec %s", cmd);
    setenv("V4_ROLE", "worker", 1);
    pid_t child = -1; long restarts = 0; int up = 0;
    struct timespec t0; clock_gettime(CLOCK_MONOTONIC, &t0); double report = 1.0, restart_at = 0;
    for (;;) {
        struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
        double now = (t.tv_sec - t0.tv_sec) + (t.tv_nsec - t0.tv_nsec) / 1e9;
        if (child < 0 && now >= restart_at) {
            child = fork();
            if (child == 0) { execl("/bin/sh", "sh", "-c", exec_cmd, (char *)NULL); _exit(127); }
            up = 1;
        }
        if (child > 0 && waitpid(child, NULL, WNOHANG) == child) { child = -1; up = 0; restarts++; restart_at = now + 0.1; }
        if (now >= report) {
            printf("stats restarts=%ld worker_up=%d\n", restarts, up); fflush(stdout);
            restarts = 0; report += 1.0;
        }
        usleep(10000);
    }
}
