#!/bin/bash
# provision_local.sh - runs INSIDE the local development VM (piped in by `local_vm.sh provision`). The same LTTng
# sequence as vm_bootstrap.sh (2.15 PPA, dkms, then depmod and a module load as proof), then the v4 setup and builds,
# then one pilot run of an existing problem as the gate. Safe to run again.
set -uo pipefail
echo "=== [1/4] packages: LTTng 2.15, kernel headers and extra modules (dm-delay), tools"
sudo DEBIAN_FRONTEND=noninteractive add-apt-repository -y ppa:lttng/stable-2.15 > /dev/null 2>&1
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq lttng-tools lttng-modules-dkms python3-lttngust babeltrace2 \
    "linux-headers-$(uname -r)" "linux-modules-extra-$(uname -r)" git jq curl python3-matplotlib stress-ng > /dev/null \
    || { echo "apt failed"; exit 1; }
sudo depmod -a
sudo modprobe lttng-tracer && echo "lttng-tracer loaded on $(uname -r)" || { echo "FATAL: lttng-tracer does not load"; exit 1; }
sudo usermod -aG tracing "$USER" 2> /dev/null

echo "=== [2/4] repository (no submodules: v4 does not need the apps)"
if [[ -d ~/microservice-trace-dataset/.git ]]; then git -C ~/microservice-trace-dataset pull -q --ff-only
else git clone -q https://github.com/17YuvrajSehgal/microservice-trace-dataset.git ~/microservice-trace-dataset; fi
git -C ~/microservice-trace-dataset log --oneline -1 | cut -c1-70
V4=~/microservice-trace-dataset/dataset/preparation/v4

echo "=== [3/4] v4 setup and builds"
bash $V4/lib/setup_vm.sh 2>&1 | tail -12
bash $V4/lib/build_all.sh 2>&1 | grep -v "^built" | tail -5
echo "programs built: $(find $V4/build -mindepth 2 -maxdepth 2 -type d | wc -l)"

echo "=== [4/4] gate: one pilot fault run (crash_loop, C) with the full kernel profile"
mkdir -p ~/local_pilot
V4_ARCHIVE=~/local_pilot V4_MANIFEST=~/local_pilot/manifest.csv bash $V4/lib/collect_v4.sh crash_loop c fault 1 > ~/local_pilot/gate.log 2>&1
tail -2 ~/local_pilot/gate.log | cut -c1-160
R=$(ls -d ~/local_pilot/v4_crash_loop/v4_crash_loop_c_fault_r1 2>/dev/null)
grep -E "^RESULT|MISSING|LOST" "$R/meta/check_profile.txt" 2>/dev/null | head -5
python3 -c "import json; d=json.load(open('$R/verification.json')); print('verification:', d['verdict'], d.get('before_median'), '->', d.get('during_median'))" 2>&1 | tail -1
echo "=== provision done $(date -u +%FT%TZ), kernel $(uname -r), $(nproc) vCPU, $(free -g | awk '/Mem/{print $2}') GB"
