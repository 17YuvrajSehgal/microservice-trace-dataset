#!/bin/bash
# setup_vm.sh - prepare the collection VM for v4 runs. Safe to run again (every chain starts with it).
#   1. the toolchains for the five languages, stress-ng (CPU hogs), pigz
#   2. a small ext4 file system on a loop device at /mnt/v4io (io_stall freezes THIS, never the root)
#   3. stop every Docker container (Sock Shop), so v4 runs see only their program and the noise.
#      The list is kept in ~/v4_stopped_containers.txt; `docker start $(cat ...)` brings them back.
#      They come back by themselves after a reboot (restart: always), so every chain runs this first.
set -uo pipefail
need=""
for p in gcc golang-go openjdk-21-jdk-headless nodejs stress-ng pigz hping3 postgresql libpq-dev python3-psycopg2 dmsetup nfs-kernel-server nfs-common auditd strace; do dpkg -s "$p" > /dev/null 2>&1 || need="$need $p"; done
if [[ -n "$need" ]]; then
    echo "[setup] installing:$need"
    sudo DEBIAN_FRONTEND=noninteractive apt-get update -qq > /dev/null
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq $need > /dev/null || { echo "[setup] apt failed"; exit 1; }
fi
echo "[setup] gcc $(gcc -dumpversion), $(go version | cut -d' ' -f3), java $(java -version 2>&1 | head -1 | cut -d'"' -f2), node $(node --version), python $(python3 --version | cut -d' ' -f2)"

IMG=/var/lib/v4io.img MNT=/mnt/v4io
if ! mountpoint -q "$MNT"; then
    [[ -f "$IMG" ]] || { sudo truncate -s 2G "$IMG" && sudo mkfs.ext4 -q -F "$IMG"; }
    sudo mkdir -p "$MNT" && sudo mount -o loop "$IMG" "$MNT" && sudo chown "$USER" "$MNT"
fi
mountpoint -q "$MNT" && echo "[setup] $MNT mounted on $(findmnt -no SOURCE "$MNT")" || { echo "[setup] $MNT NOT mounted"; exit 1; }

# batch 2: a private veth link for the SYN flood (the flood comes from namespace v4ns, from an unused
# address, so the service's answers go nowhere and nothing leaves the VM)
if ! ip netns list | grep -q '^v4ns'; then
    sudo ip netns add v4ns && sudo ip link add v4a type veth peer name v4b && sudo ip link set v4b netns v4ns
    sudo ip addr add 10.250.0.1/24 dev v4a && sudo ip link set v4a up
    sudo ip netns exec v4ns ip addr add 10.250.0.2/24 dev v4b && sudo ip netns exec v4ns ip link set v4b up && sudo ip netns exec v4ns ip link set lo up
fi
echo "[setup] v4ns link: $(ip -br addr show v4a | awk '{print $3}')"
# batch 2: cgroup controllers for cpu_cap and mem_cap, and the file mem_cap reads
for c in cpu memory; do grep -qw $c /sys/fs/cgroup/cgroup.subtree_control || echo "+$c" | sudo tee /sys/fs/cgroup/cgroup.subtree_control > /dev/null; done
echo "[setup] cgroup controllers: $(cat /sys/fs/cgroup/cgroup.subtree_control)"
[[ -s /var/tmp/v4mem.bin ]] || head -c 512M /dev/urandom > /var/tmp/v4mem.bin
# batch 3 (08-12-2026): dm-delay under /mnt/v4io (slow_device), the io controller (io_cap), a swap file that is
# made here but switched on only by swap_thrash, and a 3 GB file a neighbour reads (page_cache_stolen)
sudo modprobe dm-delay && echo "[setup] dm-delay module loaded" || { echo "[setup] dm-delay NOT available on this kernel"; exit 1; }
grep -qw io /sys/fs/cgroup/cgroup.subtree_control || echo "+io" | sudo tee /sys/fs/cgroup/cgroup.subtree_control > /dev/null
echo "[setup] cgroup controllers: $(cat /sys/fs/cgroup/cgroup.subtree_control)"
if [[ ! -f /var/lib/v4swap.img ]]; then
    sudo fallocate -l 4G /var/lib/v4swap.img && sudo chmod 600 /var/lib/v4swap.img && sudo mkswap -q /var/lib/v4swap.img
fi
[[ -s /var/tmp/v4big.bin ]] || head -c 3G /dev/urandom > /var/tmp/v4big.bin
echo "[setup] swap file $(ls -lh /var/lib/v4swap.img | awk '{print $5}') (off), neighbour file $(ls -lh /var/tmp/v4big.bin | awk '{print $5}')"
# batch 4 (09-12-2026): a small ext4 file system with few inodes (inode_full) - 64 MB, 512 inodes - so a filler can
# take every inode while space stays free. wrong_dns uses the v4a link above (10.250.0.99 is unused on it).
IIMG=/var/lib/v4ino.img IMNT=/mnt/v4ino
if ! mountpoint -q "$IMNT"; then
    [[ -f "$IIMG" ]] || { sudo truncate -s 64M "$IIMG" && sudo mkfs.ext4 -q -F -N 512 "$IIMG"; }
    sudo mkdir -p "$IMNT" && sudo mount -o loop "$IIMG" "$IMNT" && sudo chown "$USER" "$IMNT"
fi
echo "[setup] $IMNT: $(df -i $IMNT | awk 'NR==2 {print $2 " inodes"}'), $(df -h $IMNT | awk 'NR==2 {print $2}')"
# batch 2: PostgreSQL for db_deadlock: database v4 with table accounts(id, bal), rows 1 and 2. The
# server is stopped here and started only by db_deadlock, so it is not extra noise in other runs.
sudo systemctl start postgresql
sudo -u postgres psql -qtc "SELECT 1 FROM pg_roles WHERE rolname='$USER'" | grep -q 1 || sudo -u postgres createuser -s "$USER"
psql -lqt | cut -d'|' -f1 | grep -qw v4 || createdb v4
psql -q -d v4 -c "CREATE TABLE IF NOT EXISTS accounts (id int PRIMARY KEY, bal int); INSERT INTO accounts VALUES (1, 0), (2, 0) ON CONFLICT DO NOTHING"
echo "[setup] postgres database v4: $(psql -d v4 -tAc 'SELECT count(*) FROM accounts') rows; server stopped until db_deadlock"
sudo systemctl stop postgresql
running=$(docker ps -q 2>/dev/null)
if [[ -n "$running" ]]; then
    docker ps --format '{{.Names}}' >> ~/v4_stopped_containers.txt
    sort -u -o ~/v4_stopped_containers.txt ~/v4_stopped_containers.txt
    docker stop $running > /dev/null && echo "[setup] stopped $(echo "$running" | wc -l) containers"
fi
echo "[setup] containers running now: $(docker ps -q | wc -l)"
# batch 5 (11-12-2026): the NFS server (slow_network_fs) and the audit daemon (audit_overhead) are installed above
# but must not run as extra noise in other runs: each problem starts and stops its own.
sudo systemctl stop nfs-kernel-server auditd 2> /dev/null; sudo systemctl disable nfs-kernel-server auditd > /dev/null 2>&1
sudo auditctl -e 0 > /dev/null 2>&1 || true
echo "[setup] NFS server and audit daemon: installed, stopped ($(command -v exportfs), $(command -v auditctl))"
