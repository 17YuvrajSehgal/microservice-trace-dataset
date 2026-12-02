#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=tools1-32-sweep
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=03:00:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/tools1-32-sweep-%j.out
# Sweep of the verdict tools of blueprints 1-32 on EVERY run of the dataset (895), found through
# dataset/catalog/runs.csv - the same design as tools33_64_sweep.sbatch (01-12-2026, for the Montreal results).
# Not here: 7 (packet drops on switch traces; no such problem in our data) and 0, 8-10 (bare-metal hosts).
# 1, 3, 5 use the verdict tools added 01-12-2026 (cap_check.py, dep_lag.py, net_loss.py's VERDICT line).
# Blueprint 3 needs every read/write call: they are streamed from babeltrace into sock_lag.py, never written.
#
# Each blueprint gets ONE result file NN_<tool> whose last line is "VERDICT: FIRED: <line>" when the tool printed
# the line its blueprint.yaml names for "confirmed", else "VERDICT: NO (...)". Several blueprints share a tool
# (6/22 tcp_conns, 25/30 wait_cause, 27/28/29 new_errors): each reads its own line. A tool that crashed gets no
# VERDICT line (counted as "no verdict" by sweep_summary.py).
#
# Cuts per run (baseline from injection-40 s, fault from injection+30 s; a run with no injection uses start+100 s):
#   A10 10 s  scheduling, process, every syscall entry, mm_vmscan, block_rq, net_dev_queue   (base, fault)
#   B20 20 s  scheduling, net_dev_queue, the syscall exits of 27-29                          (base, fault)
#   C60 60 s  from injection+20: scheduling, futex, connect, DNS calls, brk/mmap/munmap        (fault)
#   D90 90 s  from injection-30: the descriptor-creating exits of 12                         (fault)
#   E20 20 s  FROM the injection: the syscall exits of 27-29 (fault). Their RESULTS.md measured the first 20 s;
#             +30 s falls between two crashes (disk_full, 01-12-2026 pilot: quiet)
#   M30 30 s  FROM the injection: blueprint 4's memory events (its yaml's m_start slice; one 10 s slice missed
#             the Train Ticket reclaim, 01-12-2026 sweep)
#   H60 60 s  from injection-5: blueprint 14's futex events. Its tool counts threads BORN in the slice; v4
#             deadlocks form at the injection, so a slice from +20 never saw them (0/15, 01-12-2026 sweep)
# Tool only, no API. Resumable: a run whose .done marker exists is skipped.
#
#   PILOT=<run_id> bash tools1_32_sweep.sbatch     # one run, on the login node, as a test
set -uo pipefail
S=/scratch/yuvraj17/stratatrace
REPO=$S/repo; L=$REPO/Blueprint/latency
W=${W:-$S/work/sweep_tools1_32}
JOBS=${JOBS:-128}; JOBS_GZ=${JOBS_GZ:-48}   # 48 v3 copies (~1.4 TB): room for the index job's 32 beside it
# 3 h (01-12-2026 pilot): one Sock Shop run took 8-50 min alone; 304 v2 + 169 v3 runs at 128/48 at once, resumable
export BT2=$S/tools/bt21.sh
export TMPDIR="${SLURM_TMPDIR:-/tmp}/bt"; mkdir -p "$TMPDIR" "$W/out" "$W/k" "$W/tmp"
module load python/3.11 >/dev/null 2>&1 || true
X=$L/47_code_fd_leak/tools/extract_slice.sh
SCH='sched_switch|sched_waking|sched_wakeup'
EA="$SCH|sched_process_|syscall_entry_|mm_vmscan_|block_rq_|net_dev_queue|skb_kfree|lttng_statedump_process_state"
ELAG='syscall_(entry|exit)_(read|readv|recv|recvfrom|recvmsg|write|writev|send|sendto|sendmsg):'
EERR='syscall_exit_(connect|write|pwrite64|writev|pwritev|fallocate|fsync|fdatasync|ftruncate|openat|socket|accept4|accept|clone|clone3|fork|vfork|mmap|bind|sendto|sendmsg)'
EB="$SCH|net_dev_queue|$EERR"
EM="$SCH|mm_vmscan_|block_rq_|sched_process_|syscall_entry_mmap"
EH='syscall_entry_futex|syscall_exit_futex|sched_process_fork|sched_process_exit'
EDNS='syscall_entry_sendto|syscall_entry_poll|syscall_exit_poll|syscall_entry_close|sched_process_exec'
EC="$SCH|sched_process_fork|sched_process_exit|lttng_statedump_process_state|syscall_entry_futex|syscall_exit_futex|syscall_entry_connect|$EDNS|syscall_exit_brk|syscall_entry_mmap|syscall_entry_munmap"
ED='sched_process_exec|sched_process_exit|syscall_exit_(accept4|accept|socket|socketpair|openat|open|creat|dup|dup2|dup3|pipe2|pipe|epoll_create1|epoll_create|eventfd2|memfd_create|timerfd_create|signalfd4|inotify_init1|connect)'

full_cut() {
  local ts=$1 len=$2 out=$3 ev=$4 end; end=$(date -u -d "$ts UTC + $len seconds" "+%Y-%m-%d %H:%M:%S")
  $BT2 --clock-gmt --begin "$ts" --end "$end" "$CTF" 2>/dev/null | { grep -E "$ev" || true; } > $out
}
one() {
  local id=$1 R=$2 A=$3 env=$4
  local O=$W/out/$id; [ -f $O/.done ] && { echo "skip $id"; return; }
  rm -rf $O; mkdir -p $O
  local K=$R/kernel tmpk=""
  if ls $R/kernel/kernel/*.gz >/dev/null 2>&1; then
    tmpk=$W/k/$id; rm -rf $tmpk; cp -a $R/kernel $tmpk && find $tmpk -name '*.gz' | xargs -r -P 4 -n 1 gzip -d; K=$tmpk
  fi
  local CTF; CTF=$(dirname $(find $K -name metadata | head -1))
  if [ -z "$A" ]; then
    local o; o=$(python3 $L/47_code_fd_leak/tools/idx_summary.py "$CTF")
    A="$(echo "$o" | awk '/^date \(UTC\)/{print $4}')T$(echo "$o" | awk '/^trace start/{print substr($4,1,8)}')Z"
    A=$(date -u -d "$A + 100 seconds" +%Y-%m-%dT%H:%M:%SZ)
  fi
  local T=$W/tmp/$id; mkdir -p $T
  at() { local n=$1; if [ "${n#-}" != "$n" ]; then date -u -d "$A - ${n#-} seconds" "+%Y-%m-%d %H:%M:%S"; else date -u -d "$A + ${n#+} seconds" "+%Y-%m-%d %H:%M:%S"; fi; }
  local s sl lb ts ev
  for s in b10:10:-40:EA f10:10:+30:EA b20:20:-40:EB f20:20:+30:EB f60:60:+20:EC f90:90:-30:ED f20z:20:+0:EERR m30:30:+0:EM h60:60:-5:EH; do
    IFS=: read sl lb ts ev <<< "$s"
    bash $X "$CTF" $(at $ts) $lb $T/$sl "${!ev}" >> $T/x.log 2>&1
    [ -s $T/$sl ] || full_cut "$(at $ts)" $lb $T/$sl "${!ev}" >> $T/x.log 2>&1
  done
  # blueprint 3: every process's request-to-answer gaps, from a stream (a busy run's read/write calls are GBs)
  local ts2 end2 sl2; for s in lagb:-40 lagf:+30; do IFS=: read sl2 ts2 <<< "$s"
    end2=$(date -u -d "$(at $ts2) UTC + 10 seconds" "+%Y-%m-%d %H:%M:%S")
    python3 $(dirname $X)/idx_slice.py "$CTF" "$(at $ts2)" "$end2" $T/$sl2.mini > /dev/null 2>&1 || cp -as "$(cd "$CTF"; pwd)" $T/$sl2.mini
    $BT2 --clock-gmt --begin "$(at $ts2)" --end "$end2" $T/$sl2.mini 2>/dev/null | { grep -E "$ELAG" || true; }       | python3 $L/3_slow_db/tools/sock_lag.py /dev/stdin 10 all 1000 > $T/$sl2.out 2>&1
    rm -rf $T/$sl2.mini
  done
  [ -n "$tmpk" ] && rm -rf $tmpk
  for s in b10 f10 b20 f20 f60; do [ -s $T/$s ] || { echo "SLICE FAILED $s ($(tail -1 $T/x.log))" > $O/FAILED; rm -rf $T; touch $O/.done; return; }; done
  g() { grep -E "$2" $T/$1 > $T/$1.$3; }
  g b10 "$SCH" sch; g f10 "$SCH" sch
  g f10 "$SCH|mm_vmscan_|block_rq_|sched_process_|syscall_entry_mmap" mem
  g b10 'sched_process_fork|sched_process_exec|sched_process_exit' pev; g f10 'sched_process_fork|sched_process_exec|sched_process_exit' pev
  g b10 "$SCH|sched_process_|syscall_" sev; g f10 "$SCH|sched_process_|syscall_" sev
  g b10 "block_rq_issue|block_rq_complete|$SCH" bev; g f10 "block_rq_issue|block_rq_complete|$SCH" bev
  g b10 'sched_switch|syscall_entry_' lev; g f10 'sched_switch|syscall_entry_' lev
  g f10 'net_dev_queue' net
  g f10 "$SCH|net_dev_queue|skb_kfree" nl
  g b20 'net_dev_queue' net; g f20 'net_dev_queue' net
  g b20 "net_dev_queue|$SCH" ev; g f20 "net_dev_queue|$SCH" ev
  g b20 "$SCH" sch; g f20 "$SCH" sch
  g b20 "$EERR" err; g f20 "$EERR" err
  g f60 "$SCH|sched_process_fork|lttng_statedump_process_state|syscall_entry_futex|syscall_exit_futex" lock
  g f60 'syscall_entry_futex|syscall_exit_futex|sched_process_fork|sched_process_exit' fev
  g f60 'syscall_entry_connect' conn
  g f60 "$EDNS" dns
  g f60 'syscall_exit_brk|syscall_entry_mmap|syscall_entry_munmap|sched_process_fork' msys
  local w=$T
  run() { local name=$1; shift; python3 "$@" > $T/$name.out 2>&1; echo $? > $T/$name.rc; }
  # pk NN_name raw regex: the blueprint's "confirmed" line, or NO
  pk() { local name=$1 raw=$2 re=$3 l; { cat $T/$raw.out
      if [ "$(cat $T/$raw.rc)" != 0 ]; then echo "(tool failed, exit $(cat $T/$raw.rc))"
      else l=$(grep -E "$re" $T/$raw.out | head -1)
        if [ -n "$l" ]; then echo "VERDICT: FIRED: ${l#VERDICT: }"; else echo "VERDICT: NO (no line matches: $re)"; fi; fi
    } > $O/$name; }
  run cap       $L/1_svc_cpu_cap/tools/cap_check.py $w/b10.sch $w/f10.sch 10
  run budget    $L/1_svc_cpu_cap/tools/sched_budget.py $w/f10.sch 10
  run bbudget   $L/1_svc_cpu_cap/tools/sched_budget.py $w/b10.sch 10
  run dl        $L/3_slow_db/tools/dep_lag.py $T/lagb.out $T/lagf.out $T/budget.out $T/bbudget.out
  run netloss   $L/5_svc_net/tools/net_loss.py $w/f10.nl 10
  run newcomer  $L/2_noisy_neighbor/tools/cpu_newcomer.py $w/b10.sch $w/f10.sch 10
  run mem10     $L/4_svc_mem_cap/tools/mem_pressure.py $w/f10.mem 10
  run mem30     $L/4_svc_mem_cap/tools/mem_pressure.py $w/m30 30
  cat $T/mem10.out $T/mem30.out > $T/mem.out; cat $T/mem10.rc $T/mem30.rc | sort -rn | head -1 > $T/mem.rc   # either slice
  run tcp       $L/6_conn_pool_exhaustion/tools/tcp_conns.py $w/f20.net 20 $w/b20.net
  run futex     $L/11_priority_inversion/tools/futex_wait.py $w/f60.lock 60 --top 10
  if [ -s $T/f90 ]; then run fd $L/12_fd_exhaustion/tools/fd_pressure.py $w/f90 90 --top 10
  else echo "VERDICT: NO (no descriptor events in 90 s)" > $T/fd.out; echo 0 > $T/fd.rc; fi
  run spawn     $L/13_fork_storm/tools/proc_spawn.py $w/f10.pev 10 --baseline $w/b10.pev 10
  run hang      $L/14_deadlock/tools/futex_hang.py $w/h60 60
  run silence   $L/15_dependency_outage/tools/ns_silence.py $w/b10.sev 10 $w/f10.sev 10
  run blk       $L/16_anomaly_disk/tools/blk_pressure.py $w/f10.bev 10 --baseline $w/b10.bev 10
  run loop      $L/17_event_loop_block/tools/loop_block.py $w/f10.lev 10 --baseline $w/b10.lev 10
  run beacon    $L/18_resource_abuse/tools/beacon.py $w/f60.conn 60 --sched $w/f10.sch
  run egress    $L/19_data_exfiltration/tools/egress.py $w/f10.net 10
  run ack       $L/20_nagle_delayed_ack/tools/ack_stall.py $w/f10.net 10
  run dns       $L/21_dns_delay/tools/dns_retry.py $w/f60.dns 60
  run fanout    $L/23_code_n_plus_one/tools/call_fanout.py $w/f20.net 20 $w/b20.net
  run growth    $L/24_code_unbounded_cache/tools/mem_growth.py $w/f60.msys 60
  run iw        $L/25_code_lock_contended/tools/inside_wait.py $w/f20.ev 20 $w/b20.ev
  run dd        $L/25_code_lock_contended/tools/dev_delay.py $w/f20.ev 20 $w/b20.ev
  run un        $L/25_code_lock_contended/tools/unanswered.py $w/f20.ev 20 $w/b20.ev
  run wc        $L/25_code_lock_contended/tools/wait_cause.py $T/iw.out $T/dd.out $T/un.out
  run confine   $L/26_svc_cpuset/tools/cpu_confine.py $w/b20.sch $w/f20.sch 20
  run errs      $L/27_disk_full/tools/new_errors.py $w/b20.err $w/f20z 20
  pk 01_cap_check      cap      'VERDICT: CPU CAP ON ONE SERVICE'
  pk 03_dep_lag        dl       'VERDICT: SLOW DEPENDENCY'
  pk 05_net_loss       netloss  "VERDICT: ONE SERVICE'S PATH DROPS PACKETS"
  pk 05_net_loss_hostwide netloss 'VERDICT: NO ONE-PATH LOSS - HOST-WIDE DROPS'   # blueprint 5's anomaly_net outcome
  pk 02_cpu_newcomer   newcomer 'VERDICT: NEW CPU USER FILLS THE MACHINE'
  pk 04_mem_pressure   mem      'VICTIM CONTAINER'
  pk 06_tcp_conns      tcp      'VERDICT: NEW CLIENT HOLDS CONNECTIONS OPEN AND IDLE'
  pk 11_futex_wait     futex    'VERDICT: (LOCK CONTENTION|PRIORITY INVERSION)'
  pk 12_fd_pressure    fd       'VERDICT: FD EXHAUSTION'
  pk 13_proc_spawn     spawn    'VERDICT: PROCESS STORM'
  pk 14_futex_hang     hang     'VERDICT: DEADLOCK'
  pk 15_ns_silence     silence  'VERDICT: SERVICE (FROZEN|GONE)'
  pk 16_blk_pressure   blk      'VERDICT: DISK HOG'
  pk 17_loop_block     loop     'VERDICT: BLOCKED LOOP'
  pk 18_beacon         beacon   'VERDICT: RESOURCE ABUSE SHAPE'
  pk 19_egress         egress   'VERDICT: BULK ONE-WAY TRANSFER'
  pk 20_ack_stall      ack      'VERDICT: NAGLE \+ DELAYED ACK SHAPE'
  pk 21_dns_retry      dns      'VERDICT: NAME LOOKUPS TIME OUT'   # the RESTARTING variant is 'unconfirmed' in the yaml
  pk 22_tcp_conns      tcp      'VERDICT: SERVER ACCEPTS AND THEN RESETS CONNECTIONS'
  pk 23_call_fanout    fanout   'VERDICT: CALL AMPLIFICATION'
  pk 24_mem_growth     growth   'VERDICT: MEMORY ONLY GROWS'
  pk 25_wait_cause     wc       'VERDICT: REQUESTS WAIT INSIDE THE SERVICE AND NOTHING ELSE EXPLAINS IT'
  pk 26_cpu_confine    confine  'VERDICT: CONTAINER CONFINED TO FEW CPUS'
  pk 27_new_errors     errs     'VERDICT: NEW ERROR RETURNS: .* returned -28 '
  pk 28_new_errors     errs     'VERDICT: NEW ERROR RETURNS: .* returned -99 '
  pk 29_new_errors     errs     'VERDICT: NEW ERROR RETURNS: .* returned -11 '
  pk 30_wait_cause     wc       'VERDICT: REQUESTS WAIT INSIDE THE SERVICE AND NOTHING ELSE EXPLAINS IT'
  pk 31_unanswered     un       'VERDICT: SERVICE DOES NOT ANSWER.*SLOW CLIENT'
  pk 32_dev_delay      dd       "VERDICT: PACKETS WAIT AT THE SENDER'S INTERFACE.*RATE LIMIT OR A FULL QUEUE"
  rm -rf $T; touch $O/.done
  echo "done $id $(date +%H:%M:%S)"
}
export -f one full_cut; export W L X SCH EA EB EC ED EERR EDNS ELAG EM EH BT2 TMPDIR

python3 - "$REPO/dataset/catalog/runs.csv" "$W" <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
root = "/scratch/yuvraj17/stratatrace/dataset/"
with open(sys.argv[2] + "/todo_plain.txt", "w") as p, open(sys.argv[2] + "/todo_gz.txt", "w") as g, open(sys.argv[2] + "/todo_v4.txt", "w") as v:
    for r in rows:
        line = f'{r["run_id"]} {root}{r["path"]} {r["injection_start_utc"] if r["mode"] != "normal" else ""} {r["environment"].split("-")[0]}\n'
        (p if r["campaign"].startswith("v2") else v if r["campaign"].startswith("v4") else g).write(line)
PY
run_line() { set -- $1; if [ $# -eq 4 ]; then one "$1" "$2" "$3" "$4"; else one "$1" "$2" "" "$3"; fi; }
export -f run_line
if [ -n "${PILOT:-}" ]; then run_line "$(grep -h "^$PILOT " $W/todo_plain.txt $W/todo_gz.txt $W/todo_v4.txt)"; exit 0; fi
echo "node=$(hostname) plain=$(wc -l < $W/todo_plain.txt) v3=$(wc -l < $W/todo_gz.txt) (jobs $JOBS_GZ) v4=$(wc -l < $W/todo_v4.txt) (jobs $JOBS) start $(date +%H:%M:%S)"
( xargs -P "$JOBS_GZ" -a $W/todo_gz.txt -I{} bash -c 'run_line "{}"'; echo "v3 part done $(date +%H:%M:%S)" ) &
xargs -P "$JOBS" -a $W/todo_v4.txt -I{} bash -c 'run_line "{}"'
echo "v4 part done $(date +%H:%M:%S)"
xargs -P "$JOBS" -a $W/todo_plain.txt -I{} bash -c 'run_line "{}"'
echo "v2 part done $(date +%H:%M:%S)"
wait
echo "runs done=$(ls $W/out/*/.done | wc -l) failed=$(ls $W/out/*/FAILED 2>/dev/null | wc -l)"
rm -rf $W/tmp $W/k
echo "SWEEP DONE $(date +%H:%M:%S)"
