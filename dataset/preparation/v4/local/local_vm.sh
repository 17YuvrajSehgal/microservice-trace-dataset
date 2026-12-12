#!/bin/bash
# local_vm.sh - a local Ubuntu 24.04 VM under QEMU/KVM inside WSL, for DEVELOPING and PILOTING v4 recipes (plan
# task T0.8, owner decision Q-030). The final dataset runs are collected on the GCP VMs. Every run made here is KEPT
# (owner, 12-12-2026) and may be used beside the VM runs, registered as its own campaign with this machine named: the
# laptop's hybrid cores, thermal slowdown and other programs make it a different machine, never a silent extra copy.
#
#   bash local_vm.sh create        # download the cloud image (once), make the disk and the cloud-init seed
#   bash local_vm.sh start | stop | status | ssh [cmd...]
#   bash local_vm.sh fetch         # copy every local run out of the VM to $V4L_DIR/runs (stop does it too)
#   bash local_vm.sh provision     # LTTng, toolchains, repo, v4 setup and builds, one pilot run (provision_local.sh)
#   bash local_vm.sh snapshot NAME | revert NAME | snapshots      # internal qcow2 snapshots; the VM must be stopped
#
# Needs (in WSL): qemu-system-x86 qemu-utils cloud-image-utils genisoimage, and the user in group kvm.
# Settings: V4L_DIR (~/v4local), V4L_CPUS (4), V4L_MEM (MB, 8192), V4L_DISK (80G), V4L_PORT (2222), V4L_KEY.
set -uo pipefail
D=${V4L_DIR:-$HOME/v4local}; CPUS=${V4L_CPUS:-4}; MEM=${V4L_MEM:-8192}; SIZE=${V4L_DISK:-80G}; PORT=${V4L_PORT:-2222}
KEY=${V4L_KEY:-$HOME/.ssh/id_ed25519}
IMG_URL=https://cloud-images.ubuntu.com/noble/current/noble-server-cloudimg-amd64.img
BASE=$D/noble-base.img DISK=$D/disk.qcow2 SEED=$D/seed.iso PID=$D/vm.pid
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# the GCP VMs use user 17yuv; the same name keeps the scripts' home paths identical
SSH="ssh -i $KEY -p $PORT -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5 17yuv@127.0.0.1"
running() { [[ -s $PID ]] && kill -0 "$(cat $PID)" 2> /dev/null; }

case "${1:-}" in
create)
    mkdir -p $D
    [[ -s $BASE ]] || { echo "[local] downloading the Ubuntu 24.04 cloud image"; curl -fL -o $BASE.part $IMG_URL && mv $BASE.part $BASE; } || exit 1
    [[ -e $DISK ]] && { echo "[local] $DISK exists; remove it to start over"; exit 1; }
    qemu-img create -q -f qcow2 -b $BASE -F qcow2 $DISK $SIZE
    cat > $D/user-data <<EOF
#cloud-config
hostname: v4-local
users:
  - name: 17yuv
    sudo: ALL=(ALL) NOPASSWD:ALL
    shell: /bin/bash
    ssh_authorized_keys:
      - $(cat $KEY.pub)
package_update: false
EOF
    cloud-localds $SEED $D/user-data
    echo "[local] disk $DISK ($SIZE, on top of the cloud image), seed $SEED; next: bash $0 start"
    ;;
start)
    running && { echo "[local] already running (pid $(cat $PID))"; exit 0; }
    qemu-system-x86_64 -enable-kvm -cpu host -smp $CPUS -m $MEM -name v4-local \
        -drive file=$DISK,if=virtio,format=qcow2 -drive file=$SEED,if=virtio,format=raw,readonly=on \
        -netdev user,id=n0,hostfwd=tcp:127.0.0.1:$PORT-:22 -device virtio-net-pci,netdev=n0 \
        -display none -serial file:$D/console.log -daemonize -pidfile $PID || exit 1
    echo -n "[local] booting ($CPUS vCPU, $MEM MB)"
    for i in $(seq 1 60); do $SSH true 2> /dev/null && { echo " - up after $((i * 5)) s"; exit 0; }; echo -n .; sleep 5; done
    echo " - no SSH after 5 min; see $D/console.log"; exit 1
    ;;
fetch)
    # local runs are kept (owner, 12-12-2026): copy every run folder out of the VM disk; files changed in the VM (a
    # re-score) overwrite the older copy; nothing is ever deleted here
    running || { echo "[local] start the VM first"; exit 1; }
    mkdir -p $D/runs
    # a run of the same name may be a NEW run (a re-pilot after the VM copy was pruned): compare the injection time and
    # move the older copy here aside first, so two runs are never mixed in one folder
    $SSH 'cd ~/local_pilot 2> /dev/null && for g in v4_*/v4_*_r[0-9]*/ground_truth.json; do [ -f "$g" ] && echo "$(dirname $g) $(grep -o "injection_start_utc\": \"[^\"]*" $g | cut -d\" -f3)"; done' |     while read -r r t; do
        old="$D/runs/$r/ground_truth.json"
        if [ -f "$old" ] && [ -n "$t" ] && ! grep -q "$t" "$old"; then
            mv "$D/runs/$r" "$D/runs/${r}_$(date -u -r "$old" +%Y%m%dT%H%M%S)"; echo "[local] older copy of $r moved aside"
        fi
    done
    $SSH 'cd ~/local_pilot 2> /dev/null && tar cf - .' | tar xf - -C $D/runs || { echo "[local] fetch FAILED"; exit 1; }
    date -u +%FT%TZ > $D/runs/.fetched
    echo "[local] runs in $D/runs: $(find $D/runs -mindepth 2 -maxdepth 2 -type d -name 'v4_*_r*' | wc -l) run folders, $(du -sh $D/runs | cut -f1)"
    ;;
stop)
    running || { echo "[local] not running"; exit 0; }
    bash "$0" fetch || { echo "[local] not stopping: the runs could not be copied out"; exit 1; }
    $SSH sudo poweroff 2> /dev/null
    for i in $(seq 1 30); do running || { echo "[local] stopped"; rm -f $PID; touch $PID.stopped; exit 0; }; sleep 2; done
    kill "$(cat $PID)"; sleep 2; rm -f $PID; echo "[local] stopped (killed after 60 s)"
    ;;
status) running && echo "[local] running, pid $(cat $PID), ssh port $PORT" || echo "[local] stopped" ;;
ssh) shift; exec $SSH "$@" ;;
provision)
    running || { echo "[local] start the VM first"; exit 1; }
    $SSH 'bash -s' < "$HERE/provision_local.sh"
    ;;
snapshot|revert)
    running && { echo "[local] stop the VM first (internal snapshots need it off)"; exit 1; }
    [[ -n "${2:-}" ]] || { echo "usage: $0 $1 NAME"; exit 1; }
    if [[ $1 == snapshot ]]; then qemu-img snapshot -c "$2" $DISK && echo "[local] snapshot $2 made"
    else
        # a revert drops everything made inside the VM since the snapshot; the runs must be out first
        [[ -f $D/runs/.fetched && $D/runs/.fetched -nt $PID.stopped ]] || { echo "[local] refused: run 'start' + 'stop' (which copies the runs out) before a revert"; exit 1; }
        qemu-img snapshot -a "$2" $DISK && echo "[local] reverted to $2"
    fi
    ;;
snapshots) qemu-img snapshot -l $DISK ;;
*) sed -n '2,15p' "$0"; exit 1 ;;
esac
