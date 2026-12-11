// crash_loop (C): supervisor and worker in one program (V4_ROLE=worker). See ../problem.sh.
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

// 0 = no flag file, 2 = the word "abort", 1 = anything else
static int flag_word(const char *flag) {
    if (access(flag, F_OK)) return 0;
    char w[64] = ""; FILE *f = fopen(flag, "r");
    if (f) { if (!fgets(w, sizeof w, f)) w[0] = 0; fclose(f); w[strcspn(w, "\r\n")] = 0; }
    return strcmp(w, "abort") ? 1 : 2;
}

static void worker(const char *flag) {
    struct timespec s; clock_gettime(CLOCK_MONOTONIC, &s);
    if (flag_word(flag) == 1) { fprintf(stderr, "worker %d: fatal: bad configuration, exiting\n", getpid()); exit(1); }
    printf("worker %d: up\n", getpid()); fflush(stdout);
    for (;;) {                       // the worker re-reads its configuration every 100 ms
        usleep(100000);
        int w = flag_word(flag);
        if (w == 1) { fprintf(stderr, "worker %d: fatal: bad configuration after reload, exiting\n", getpid()); exit(1); }
        struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
        // abort: 2 s after its start the worker dies on SIGSEGV (volatile keeps the null write)
        if (w == 2 && (t.tv_sec - s.tv_sec) + (t.tv_nsec - s.tv_nsec) / 1e9 >= 2.0) { volatile int *p = NULL; *p = 1; }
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
