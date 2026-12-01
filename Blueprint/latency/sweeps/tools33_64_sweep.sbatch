clau#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=tools33-64-sweep
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=00:45:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/tools33-64-sweep-%j.out
# False-alarm sweep for the tools of blueprints 33-64 (57-64: the v4-only problems) on EVERY run of the dataset (895: v2, v3,
# v4 incl. the healthy twins and the v2 normal runs), found through dataset/catalog/runs.csv.
# A tool's own family is scored by its RESULTS.md; everything else here is a false-alarm test.
#
# Babeltrace is the costly step, so each run gets three wide slices, cut once (baseline and fault):
#   S10  10 s  sched_switch/waking/wakeup, fork/exit, every syscall entry, net_dev_queue
#   S20  20 s  sched_switch/waking/wakeup, net_dev_queue, the descriptor syscalls of tool 47,
#              sync/write/accept/wait/madvise/munmap syscalls and block_rq_issue (tools 57-64)
#   S60  60 s  fork/exit/free/exec, exit_group, DNS syscalls of tool 52 (55 s for v4: its baseline is 60 s)
# and each tool reads a grep of its own events from them - the same lines extract_slice.sh
# would give it, since that script filters babeltrace's text with the same `grep -E`.
# Windows: baseline 10/20 s from injection-40 s, fault from injection+30 s; 60 s: from
# injection-70 s and +20 s. A run with no injection time (v2 normal) uses trace start + 100 s.
# v3 and v4 kernel channels are gzipped on disk, so those runs are decompressed to a temporary copy.
# Tool only, no API. Resumable: a run whose .done marker exists is skipped.
#
#   PILOT=<run_id> bash tools33_64_sweep.sbatch     # one run, on the login node, as a test
set -uo pipefail
S=/scratch/yuvraj17/stratatrace
REPO=$S/repo; L=$REPO/Blueprint/latency
W=${W:-$S/work/sweep_tools33_64}
JOBS=${JOBS:-128}; JOBS_GZ=${JOBS_GZ:-64}     # a v3 run's temporary copy is 25-35 GB (64 at once: about 2.2 TB)
# 12 and 40 at once left the node 92% idle (one babeltrace per run); raised 30-11-2026. v3 runs beside v4+v2.
export BT2=$S/tools/bt21.sh
export TMPDIR="${SLURM_TMPDIR:-/tmp}/bt"; mkdir -p "$TMPDIR" "$W/out" "$W/k" "$W/tmp"
module load python/3.11 >/dev/null 2>&1 || true
X=$L/47_code_fd_leak/tools/extract_slice.sh
KEEP=$L/sweeps/keep_long_waits.py
E10='sched_switch|sched_waking|sched_wakeup|sched_process_fork|sched_process_exit|syscall_entry_|net_dev_queue'
EFD='syscall_exit_openat|syscall_exit_open|syscall_exit_socket|syscall_exit_accept|syscall_exit_dup|syscall_exit_epoll_create|syscall_exit_eventfd|syscall_exit_pipe|syscall_entry_close'
# read/recv/poll calls are NOT in the wide slice: on a busy service they are 96% of it (16.7 of 17 GB for
# 20 s of a Train Ticket run, 30-11-2026) and only tool 63 reads them - it gets its own filtered stream (cut_long)
ENEW='syscall_(entry|exit)_(fsync|fdatasync|sync_file_range|msync|syncfs|sync|write|pwrite64|writev|pwritev|accept)|block_rq_issue|syscall_entry_madvise|syscall_entry_munmap'
E20="sched_switch|sched_waking|sched_wakeup|net_dev_queue|$EFD|$ENEW"
EDNS='syscall_entry_sendto|syscall_entry_poll|syscall_exit_poll|syscall_entry_close|sched_process_exec'
E60='sched_process_fork|sched_process_exit|sched_process_free|sched_process_exec|syscall_entry_exit_group|syscall_entry_sendto|syscall_entry_poll|syscall_exit_poll|syscall_entry_close'

# full_cut / cut_long: "<date> <time>" secs out regex [filter] - babeltrace text of one window, grep'd and
# filtered. cut_long uses the packet-copy shortcut first and the full trace if babeltrace fails on it.
full_cut() {
  local ts=$1 len=$2 out=$3 ev=$4 filt=${5:-cat} end; end=$(date -u -d "$ts UTC + $len seconds" "+%Y-%m-%d %H:%M:%S")
  $BT2 --clock-gmt --begin "$ts" --end "$end" "$CTF" 2>/dev/null | { grep -E "$ev" || true; } | $filt > $out
}
cut_long() {
  local ts=$1 len=$2 out=$3 ev=$4 end; end=$(date -u -d "$ts UTC + $len seconds" "+%Y-%m-%d %H:%M:%S")
  python3 $(dirname $X)/idx_slice.py "$CTF" "$ts" "$end" $out.mini > /dev/null 2>&1
  if ! $BT2 --clock-gmt --begin "$ts" --end "$end" $out.mini 2>/dev/null | { grep -E "$ev" || true; } | python3 $KEEP > $out; then
    full_cut "$ts" $len $out "$ev" "python3 $KEEP"
  fi
  rm -rf $out.mini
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
  local day=${A:0:10} T=$W/tmp/$id; mkdir -p $T
  # each slice gets the DATE of its own start: a window that starts before midnight and an injection
  # after it are on different days (fixed 30-11-2026; io_stall C r1 got an empty baseline before)
  at() { local n=$1; if [ "${n#-}" != "$n" ]; then date -u -d "$A - ${n#-} seconds" "+%Y-%m-%d %H:%M:%S"; else date -u -d "$A + ${n#+} seconds" "+%Y-%m-%d %H:%M:%S"; fi; }
  local n60=60 b60=-70; [ "$env" = controlled ] && { n60=55; b60=-57; }
  bash $X "$CTF" $(at -40) 10 $T/b10 "$E10" >> $T/x.log 2>&1
  bash $X "$CTF" $(at +30) 10 $T/f10 "$E10" >> $T/x.log 2>&1
  bash $X "$CTF" $(at -40) 20 $T/b20 "$E20" >> $T/x.log 2>&1
  bash $X "$CTF" $(at +30) 20 $T/f20 "$E20" >> $T/x.log 2>&1
  bash $X "$CTF" $(at $b60) $n60 $T/b60 "$E60" >> $T/x.log 2>&1
  bash $X "$CTF" $(at +20) $n60 $T/f60 "$E60" >> $T/x.log 2>&1
  # a slice that came back empty is cut again from the FULL trace: the packet-copy shortcut (idx_slice)
  # failed on two large v2 memory runs (30-11-2026) while the full trace reads fine
  local s sl lb ts; for s in b10:10:-40:E10 f10:10:+30:E10 b20:20:-40:E20 f20:20:+30:E20 b60:$n60:$b60:E60 f60:$n60:+20:E60; do
    IFS=: read sl lb ts ev <<< "$s"
    [ -s $T/$sl ] && continue
    full_cut "$(at $ts)" $lb $T/$sl "${!ev}" cat >> $T/x.log 2>&1
  done
  # tool 63: only waits of 0.4 s or more are kept, streamed - the raw calls never touch the disk
  local EWT='syscall_(entry|exit)_(poll|ppoll|epoll_wait|epoll_pwait|select|pselect6|recvfrom|read):'
  cut_long "$(at -40)" 20 $T/b20.wt "$EWT" >> $T/x.log 2>&1
  cut_long "$(at +30)" 20 $T/f20.wt "$EWT" >> $T/x.log 2>&1
  [ -n "$tmpk" ] && rm -rf $tmpk
  for s in b10 f10 b20 f20 b60 f60; do [ -s $T/$s ] || { echo "SLICE FAILED $s ($(tail -1 $T/x.log))" > $O/FAILED; rm -rf $T; touch $O/.done; return; }; done
  g() { grep -E "$2" $T/$1 > $T/$1.$3; }          # one tool's events from a wide slice
  g b10 'sched_switch' sw; g f10 'sched_switch' sw
  g b10 'sched_process_fork|sched_process_exit' fe; g f10 'sched_process_fork|sched_process_exit' fe
  # tool 36 reads the wide 10 s slice itself: it acts only on sched_switch and syscall entries (the other
  # events only feed its name table), and a copy of all syscall entries was most of a run's peak space
  g b10 'net_dev_queue' net; g f10 'net_dev_queue' net
  g b20 'sched_switch|sched_waking|sched_wakeup' sch; g f20 'sched_switch|sched_waking|sched_wakeup' sch
  g b20 'net_dev_queue' net; g f20 'net_dev_queue' net
  g b20 "$EFD" fd; g f20 "$EFD" fd
  g b60 'sched_process_exec' ex; g f60 'sched_process_exec' ex
  g b60 'sched_process_fork|sched_process_exit|sched_process_free' fef; g f60 'sched_process_fork|sched_process_exit|sched_process_free' fef
  g f60 "$EDNS" dns
  g b60 'sched_process_exec|syscall_entry_exit_group|sched_process_exit' cr; g f60 'sched_process_exec|syscall_entry_exit_group|sched_process_exit' cr
  local ESY='syscall_(entry|exit)_(fsync|fdatasync|sync_file_range|msync|syncfs|sync):' EWR='syscall_(entry|exit)_(write|pwrite64|writev|pwritev|fsync|fdatasync):|block_rq_issue'
  g b20 "$ESY" syn; g f20 "$ESY" syn; g b20 "$EWR" wr; g f20 "$EWR" wr
  g b20 'syscall_(entry|exit)_accept' acc; g f20 'syscall_(entry|exit)_accept' acc
  g b20 'sched_switch|syscall_entry_madvise|syscall_entry_munmap' gc; g f20 'sched_switch|syscall_entry_madvise|syscall_entry_munmap' gc
  g b20 'sched_waking|sched_switch' ho; g f20 'sched_waking|sched_switch' ho
  local w=$T secs=20
  py() { local name=$1; shift; python3 "$@" > $O/$name 2>&1; }
  py 33_cpu_starved       $L/33_cpu_weight/tools/cpu_starved.py $w/b20.sch $w/f20.sch 20
  py 34_scan_fanout       $L/34_port_scan/tools/scan_fanout.py $w/f20.net 20 $w/b20.net
  py 35_thread_growth     $L/35_code_thread_leak/tools/thread_growth.py $w/b10.fe $w/f10.fe 10
  py 36_cpu_runs          $L/36_code_spin_loop/tools/cpu_runs.py $w/b10 $w/f10 10
  py 37_bytes_per_call    $L/37_code_large_payload/tools/bytes_per_call.py $w/f10.net 10 $w/b10.net
  py 39_rt_cpu            $L/39_rt_hog/tools/rt_cpu.py $w/b10.sw $w/f10.sw 10
  py 40_big_resends       $L/40_mtu_blackhole/tools/big_resends.py $w/f10.net 10 $w/b10.net
  py 41_log_errors        $L/41_login_bruteforce/tools/log_errors.py $R/logs $(date -u -d "$A + 20 seconds" +%Y-%m-%dT%H:%M:%SZ) 60
  py 42_new_programs      $L/42_unexpected_exec/tools/new_programs.py $w/b60.ex $w/f60.ex
  py 43_switch_rate       $L/43_code_ctxswitch_storm/tools/switch_rate.py $w/b10.sw $w/f10.sw 10
  py 44_zero_window       $L/44_slow_reader/tools/zero_window.py $w/f20.net 20 $w/b20.net
  py 45_conn_rate         $L/45_code_conn_churn/tools/conn_rate.py $w/f20.net 20 $w/b20.net
  py 46_pkt_order         $L/46_net_reorder/tools/pkt_order.py $w/f20.net 20 $w/b20.net
  py 47_fd_growth         $L/47_code_fd_leak/tools/fd_growth.py $w/b20.fd $w/f20.fd 20
  py 48_unreaped          $L/48_code_zombie_procs/tools/unreaped.py $w/b60.fef $w/f60.fef
  py 49_busy_sleep        $L/49_code_blocking_wait/tools/busy_sleep.py $w/b10.sw $w/f10.sw 10
  py 50_call_fanout       $L/50_code_chatty_calls/tools/call_fanout.py --slower-ok $w/f20.net 20 $w/b20.net
  py 51_dev_delay         $L/51_net_latency/tools/dev_delay.py $w/f20.net 20 $w/b20.net
  py 52_dns_retry         $L/52_dns_delay_jvm/tools/dns_retry.py $w/f60.dns $n60
  py 53_slow_answers      $L/53_slow_query/tools/slow_answers.py $w/f20.net $w/b20.net 20 $w/f10.sw $w/b10.sw 10
  py 54_breaker_cause     $L/54_code_rate_limit/tools/breaker_cause.py $R/logs $(date -u -d "$A + 20 seconds" +%Y-%m-%dT%H:%M:%SZ) 60
  py 55_paced_calls       $L/55_code_unbounded_queue/tools/paced_calls.py $w/f20.net 20 $w/b20.net
  py 56_half_open         $L/56_syn_flood/tools/half_open.py $w/f20.net 20 $w/b20.net
  py 57_sync_rate        $L/57_fsync_storm/tools/sync_rate.py $w/b20.syn $w/f20.syn 20
  py 58_io_freeze        $L/58_io_stall/tools/io_freeze.py $w/b20.wr $w/f20.wr 20
  py 59_accept_backlog   $L/59_listen_overflow/tools/accept_backlog.py $w/b20.acc $w/f20.acc 20
  py 60_crash_restarts   $L/60_crash_loop/tools/crash_restarts.py $w/b60.cr $w/f60.cr $n60
  py 61_gave_up          $L/61_retry_storm/tools/gave_up.py $w/f20.net 20 $w/b20.net
  py 62_gc_work          $L/62_gc_pause/tools/gc_work.py $w/b20.gc $w/f20.gc 20
  py 63_db_waits         $L/63_db_deadlock/tools/db_waits.py $w/b20.wt $w/f20.wt 20
  py 64_hand_off         $L/64_slow_consumer/tools/hand_off.py $w/b20.ho $w/f20.ho 20
  rm -rf $T; touch $O/.done
  echo "done $id $(date +%H:%M:%S)"
}
export -f one full_cut cut_long; export W L X KEEP E10 E20 E60 EFD EDNS ENEW BT2 TMPDIR

# id path injection_start environment-kind, from the catalog; gzipped (v3, v4) runs apart
python3 - "$REPO/dataset/catalog/runs.csv" "$W" <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
root = "/scratch/yuvraj17/stratatrace/dataset/"
with open(sys.argv[2] + "/todo_plain.txt", "w") as p, open(sys.argv[2] + "/todo_gz.txt", "w") as g,      open(sys.argv[2] + "/todo_v4.txt", "w") as v:
    for r in rows:
        line = f'{r["run_id"]} {root}{r["path"]} {r["injection_start_utc"] if r["mode"] != "normal" else ""} {r["environment"].split("-")[0]}\n'
        (p if r["campaign"].startswith("v2") else v if r["campaign"].startswith("v4") else g).write(line)
PY
run_line() { set -- $1; if [ $# -eq 4 ]; then one "$1" "$2" "$3" "$4"; else one "$1" "$2" "" "$3"; fi; }
export -f run_line
if [ -n "${PILOT:-}" ]; then run_line "$(grep -h "^$PILOT " $W/todo_plain.txt $W/todo_gz.txt $W/todo_v4.txt)"; exit 0; fi
echo "node=$(hostname) plain=$(wc -l < $W/todo_plain.txt) (jobs $JOBS) v3=$(wc -l < $W/todo_gz.txt) (jobs $JOBS_GZ) v4=$(wc -l < $W/todo_v4.txt) (jobs $JOBS) start $(date +%H:%M:%S)"
for t in $L/{33..64}_*/tools/*.py; do case $(basename $t) in idx_*|victim_info.py) continue;; esac
  echo "$(basename $(dirname $(dirname $t)))/$(basename $t): $(python3 $t --selftest 2>&1 | tail -1 | cut -c1-60), sha256 $(sha256sum $t | cut -c1-16)"; done
( xargs -P "$JOBS_GZ" -a $W/todo_gz.txt -I{} bash -c 'run_line "{}"'; echo "v3 part done $(date +%H:%M:%S)" ) &
xargs -P "$JOBS" -a $W/todo_v4.txt -I{} bash -c 'run_line "{}"'     # v4 copies are about 1 GB
echo "v4 part done $(date +%H:%M:%S)"
xargs -P "$JOBS" -a $W/todo_plain.txt -I{} bash -c 'run_line "{}"'
echo "v2 part done $(date +%H:%M:%S)"
wait
echo "runs done=$(ls $W/out/*/.done | wc -l) failed=$(ls $W/out/*/FAILED 2>/dev/null | wc -l)"
rm -rf $W/tmp $W/k
echo "SWEEP DONE $(date +%H:%M:%S)"
