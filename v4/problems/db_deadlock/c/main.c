// BUILD: -I/usr/include/postgresql -lpq
// db_deadlock (C, libpq). See ../problem.sh.
#define _GNU_SOURCE
#include <libpq-fe.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static const char *flag;
static atomic_long commits, deadlocks, other_errors;

static int run(PGconn *c, const char *sql) {          // 0 ok, 1 deadlock, 2 other error
    PGresult *r = PQexec(c, sql);
    int st = PQresultStatus(r), rc = 0;
    if (st != PGRES_COMMAND_OK && st != PGRES_TUPLES_OK) {
        const char *code = PQresultErrorField(r, PG_DIAG_SQLSTATE);
        rc = code && !strcmp(code, "40P01") ? 1 : 2;
    }
    PQclear(r);
    return rc;
}

static void *worker(void *arg) {
    long id = (long)arg;
    PGconn *c = PQconnectdb("dbname=v4");
    if (PQstatus(c) != CONNECTION_OK) { fprintf(stderr, "connect: %s", PQerrorMessage(c)); return NULL; }
    for (;;) {
        int swap = (id % 2) && access(flag, F_OK) == 0;
        int a = swap ? 2 : 1, b = swap ? 1 : 2, rc;
        char q1[96], q2[96];
        snprintf(q1, sizeof q1, "UPDATE accounts SET bal = bal + 1 WHERE id = %d", a);
        snprintf(q2, sizeof q2, "UPDATE accounts SET bal = bal - 1 WHERE id = %d", b);
        if ((rc = run(c, "BEGIN")) == 0 && (rc = run(c, q1)) == 0) {
            usleep(2000);
            if ((rc = run(c, q2)) == 0) rc = run(c, "COMMIT");
        }
        if (rc == 0) atomic_fetch_add(&commits, 1);
        else { run(c, "ROLLBACK"); atomic_fetch_add(rc == 1 ? &deadlocks : &other_errors, 1); }
    }
}

int main(void) {
    flag = getenv("V4_FLAG") ? getenv("V4_FLAG") : "/dev/shm/v4_fault";
    pthread_t t;
    for (long i = 0; i < 8; i++) pthread_create(&t, NULL, worker, (void *)i);
    for (;;) {
        sleep(1);
        printf("stats commits=%ld deadlocks=%ld other_errors=%ld\n", atomic_exchange(&commits, 0), atomic_exchange(&deadlocks, 0), atomic_exchange(&other_errors, 0));
        fflush(stdout);
    }
}
