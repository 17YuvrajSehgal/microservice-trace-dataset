# db_deadlock (Python, psycopg2). See ../problem.sh.
import os
import threading
import time

import psycopg2
import psycopg2.errors

flag = os.environ.get("V4_FLAG", "/dev/shm/v4_fault")
lock = threading.Lock()
cnt = {"commits": 0, "deadlocks": 0, "other_errors": 0}


def add(k):
    with lock:
        cnt[k] += 1


def worker(i):
    c = psycopg2.connect(dbname="v4")
    cur = c.cursor()
    while True:
        swap = i % 2 == 1 and os.path.exists(flag)
        a, b = (2, 1) if swap else (1, 2)
        try:
            cur.execute("UPDATE accounts SET bal = bal + 1 WHERE id = %s", (a,))
            time.sleep(0.002)
            cur.execute("UPDATE accounts SET bal = bal - 1 WHERE id = %s", (b,))
            c.commit()
            add("commits")
        except psycopg2.errors.DeadlockDetected:
            c.rollback()
            add("deadlocks")
        except psycopg2.Error:
            c.rollback()
            add("other_errors")


for i in range(8):
    threading.Thread(target=worker, args=(i,), daemon=True).start()
while True:
    time.sleep(1)
    with lock:
        print(f"stats commits={cnt['commits']} deadlocks={cnt['deadlocks']} other_errors={cnt['other_errors']}", flush=True)
        cnt.update(commits=0, deadlocks=0, other_errors=0)
