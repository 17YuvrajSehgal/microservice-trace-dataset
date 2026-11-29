# db_deadlock - two kinds of transaction lock the same two rows in opposite orders (PostgreSQL).
# Eight workers each run transactions that move one unit between rows 1 and 2 of a table: lock
# row 1, wait 2 ms, lock row 2, commit. With the fault on, half of the workers lock row 2 first.
# Two transactions then wait for each other; after deadlock_timeout (1 s) PostgreSQL aborts one
# with "deadlock detected" and the other goes on. Nothing hangs for good, but work stops for a
# second at a time and errors appear. The database server is the local PostgreSQL (setup_vm.sh).
# C (libpq) and Python (psycopg2) clients: the deadlock is in the database, the client language
# matters little.
CAND="E7 (database deadlock, v4 controlled tier)"
MECH="8 workers update rows 1 then 2 in one transaction; with the fault 4 of them update 2 then 1"
REMEDIATION="update rows in one fixed order (for example by id) in every transaction"
LANGS="c python"
SHORT=dbdeadlock
KPI=deadlocks; KPI_DIR=up; KPI_FACTOR=10
setup_run() {
    sudo systemctl start postgresql && sleep 2
    psql -q -d v4 -c "UPDATE accounts SET bal = 0" > /dev/null || { echo "[v4] PostgreSQL database v4 not ready: run v4/lib/setup_vm.sh"; exit 1; }
}
