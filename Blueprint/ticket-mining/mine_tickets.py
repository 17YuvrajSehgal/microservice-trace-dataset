#!/usr/bin/env python3
"""Mine partner Jira tickets into generic, shareable problem records (plan task T0.0). Version 2.

The ticket file is under NDA. This script reads it ONLY on this machine and sends ticket
text ONLY to a local LLM server (OpenAI-compatible: LM Studio, vLLM). It refuses any
non-local server unless --allow-remote is given.

Per ticket:
  1. take summary + description + comments (history/activity repeat them, so they are skipped);
     a long ticket keeps its start, its end, and the log / trace / error lines from the middle
  2. keyword prefilter: keep tickets that look like performance / reliability problems
  3. the local model REWRITES the ticket as one generic record with SPECIFIC technical facts
  4. leak check, no model: names, ids, versions, addresses, copied text -> quarantined

Outputs in --out (default out_v2/, git-ignored):
  records_shareable.jsonl   the ONLY file to share: generic records that passed the leak check
  summary_shareable.json    counts only
  quarantine_local.jsonl    records that failed the leak check, with the reason. LOCAL ONLY
  id_map_local.tsv          record id <-> ticket id, status. LOCAL ONLY. Also the resume state

Usage:
  python mine_tickets.py TICKETS.json --dry-run                 # counts only, no model
  python mine_tickets.py TICKETS.json --limit 20                # pilot
  python mine_tickets.py TICKETS.json                           # full run (resumes if stopped)
  python mine_tickets.py TICKETS.json --review                  # LOCAL: which words blocked records, with counts
  python mine_tickets.py TICKETS.json --recheck --allow-file allow.txt   # release records blocked by harmless words
  python mine_tickets.py --self-test

allow.txt: words YOU judged harmless after --review (public tool names, common words), one per line.
deny.txt (--deny-file): words that must never be shared (company, product, card names), one per line.

Laptop (RTX 5060 8 GB, LM Studio, Gemma 4 E4B Q4_K_M; measured 10-12-2026: 18.6 s per real ticket):
  lms load google/gemma-4-e4b --gpu max -c 16384 --parallel 2 -y
  python mine_tickets.py TICKETS.json --base-url http://localhost:1235/v1
Cluster (vLLM, Qwen 27B on one H100): see run_on_nibi.sbatch; use --max-chars 120000 --workers 16.
"""
import argparse
import collections
import concurrent.futures
import errno
import json
import os
import random
import re
import signal
import sys
import time
import urllib.error
import urllib.request

NGRAM = 10  # this many consecutive words copied from the ticket -> quarantined

KEYWORDS = re.compile(
    r"\b(?:slow|latency|delay|time[- ]?out|hang|hung|stuck|freez|frozen|deadlock|livelock|watchdog|crash|reboot|"
    r"core ?dump|panic|oom|out of memory|leak|high cpu|cpu (usage|load|util)|cpu hog|starv|drop|packet loss|"
    r"lost|backlog|overflow|overrun|underrun|throughput|performance|degrad|jitter|stall|contention|"
    r"race condition|priority inver|interrupt|irq|schedul|thrash|swap|disk full|no space|fsync|exhaust|"
    r"unresponsive|spike|restart(ed|s|ing)? (loop|repeated|continu)|too many open|busy loop|100 ?%)", re.I)
# lines worth keeping from the middle of a long ticket: logs, traces, tool output, error codes
EVIDENCE = re.compile(
    r"Call Trace|kernel:|dmesg|^\s*\[\s*\d+\.\d+\]|backtrace|#\d+\s+0x|\bat .+\(.+:\d+\)|Segmentation fault|"
    r"oom|Out of memory|strace|perf |ftrace|lttng|/proc/|/sys/|errno|\bE[A-Z]{4,}\b|SIG[A-Z]+|signal \d+|"
    r"%cpu|load average|blocked for more than|soft lockup|hard lockup|rcu_sched|hung_task|watchdog|"
    r"\d+\s?(ms|usec|us|ns)\b|timed? ?out|No space|Too many|refused|unreachable|retransmi", re.I | re.M)

LAYERS = ["cpu_scheduling", "memory", "disk_filesystem", "network", "locking_concurrency", "interrupts_timers",
          "process_lifecycle", "dependency", "application_logic", "configuration", "hardware", "other"]
KINDS = ["slow_or_late", "hang_or_deadlock", "crash_or_restart", "resource_exhaustion", "drops_or_data_loss",
         "wrong_result", "not_a_problem"]
HOSTS = ["embedded_device", "bare_metal_server", "vm_or_container", "unknown"]
ENVS = ["product_software_on_device", "lab_or_test_system", "build_or_ci_infrastructure",
        "internal_tool_or_service", "unknown"]
DETAIL = ["mechanism_explained", "cause_named_only", "symptom_only"]
TEXT_FIELDS = ["symptom", "root_cause", "mechanism", "trigger", "frequency", "how_diagnosed", "fix",
               "reproduce_idea"]
LIST_FIELDS = {"technical_details": 12, "os_level_evidence": 10, "error_messages": 6}  # name -> max items
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": dict(
        {f: {"type": "string"} for f in TEXT_FIELDS},
        **{f: {"type": "array", "items": {"type": "string"}, "maxItems": n} for f, n in LIST_FIELDS.items()},
        is_problem={"type": "boolean"}, environment={"type": "string", "enum": ENVS},
        problem_kind={"type": "string", "enum": KINDS}, layer={"type": "string", "enum": LAYERS},
        host_type={"type": "string", "enum": HOSTS}, detail_level={"type": "string", "enum": DETAIL},
        kernel_trace_visible={"type": "string", "enum": ["yes", "no", "unsure"]},
        root_cause_confirmed={"type": "boolean"}),
}
SCHEMA["required"] = list(SCHEMA["properties"])

PROMPT = """You will read ONE confidential engineering ticket from a company's internal bug tracker.

WHY: researchers outside the company build diagnosis methods for software performance and reliability
problems, using operating-system (Linux kernel) traces. They need the TECHNICAL SUBSTANCE of each real
problem, in enough detail to reproduce it on their own test machines. They must never learn anything that
identifies the company, its products, its customers, its people or its internal software. The ticket is
under a non-disclosure agreement.

YOUR JOB: write a new record of the technical problem, in your own words: generic in NAMES, specific in
TECHNICAL FACTS.

RULE 1 - NEVER WRITE ANY OF THESE, in any field:
- names of companies, customers, vendors, commercial products, platforms or projects
- names of people, teams, sites, labs or cities
- ticket ids, links, repository, branch or build names, internal file paths
- hardware names and numbers: card, board, chassis, chip, module, part numbers
- internal software names: the company's own programs, processes, threads, services, functions, scripts,
  log files, config keys
- versions, release names, serial numbers, IP or MAC addresses, hostnames, dates
A name is anything a stranger could type into a search engine or the company's systems to find this
company or this ticket.

RULE 2 - REPLACE EVERY SUCH NAME WITH ITS ROLE:
- hardware -> "a line card", "a control board", "a network device", "a storage device"
- an internal process or thread -> what it does: "the packet-forwarding thread", "a statistics daemon"
- an internal function -> "a function that walks the route table"
- a tool or product the company uses -> "a build server", "a code review system", "a relational database"
- a person, team, customer -> "an engineer", "the platform team", "a customer"
- a version -> "after a software upgrade", "in an older release"

RULE 3 - NEVER COPY sentences or long phrases from the ticket. Write new sentences.

RULE 4 - BE SPECIFIC. A vague overview is useless to the researchers. Extract every concrete technical
fact the ticket gives. PUBLIC operating-system names are not confidential: KEEP THEM EXACTLY.
Keep exactly:
- numbers: durations, percentages, counts, sizes, rates, priorities, timeouts, thresholds, CPU numbers
  ("waits of 30 ms", "CPU at 95 percent", "about 70 threads", "nice 0", "every 10 minutes", "after 2 hours")
- Linux system calls and library calls: futex, epoll_wait, read, write, fsync, connect, clone, mmap, malloc
- Linux kernel functions, kernel threads and subsystems seen in logs or stack traces: schedule_timeout,
  ksoftirqd, kswapd, rcu_sched, jbd2, the OOM killer, softirq NET_RX, the CFS scheduler, cgroups
- error codes, signals and standard error texts: ENOMEM, EAGAIN, -110, SIGKILL, signal 11,
  "No space left on device", "Too many open files", "task blocked for more than 120 seconds"
- thread and process states: running, runnable, sleeping, blocked on I/O (D state), zombie
- standard tools and what their output showed: top, ps, strace, perf, ftrace, LTTng, dmesg, vmstat, /proc
- protocols, file systems and public runtimes: TCP, UDP, NFS, ext4, tmpfs, the JVM, glibc, Python
Bad (too vague): "The process was slow because of resource contention."
Good (specific): "A worker thread spent up to 2 s blocked in fsync on an ext4 volume while a backup job
wrote 500 MB to the same device; dmesg showed 'task blocked for more than 120 seconds' in jbd2."

RULE 5 - DO NOT INVENT. Use only what the ticket says. If it does not say something, write "not stated"
(or an empty list). Do not guess a root cause, a number or a kernel detail.

THE FIELDS:
- is_problem: true only if the ticket describes a performance or reliability problem of running software
  (slow, late, hang, crash, restart, drops, leak, exhaustion). Requests, releases, merges, documentation,
  test setup, feature work and pure logic bugs with no performance or reliability effect are false.
- environment: where the problem happened.
  product_software_on_device = the company's product software running on its device or system;
  lab_or_test_system = a test bench, simulator or test framework;
  build_or_ci_infrastructure = compiling, version control, continuous integration, artifact storage;
  internal_tool_or_service = dashboards, databases, web services for internal use.
- problem_kind: slow_or_late, hang_or_deadlock, crash_or_restart, resource_exhaustion (memory, disk,
  descriptors, ports, queue), drops_or_data_loss, wrong_result.
- layer: where the ROOT CAUSE lives. cpu_scheduling (priorities, affinity, quotas, starvation), memory,
  disk_filesystem, network, locking_concurrency (locks, races, deadlocks), interrupts_timers,
  process_lifecycle (start, exit, restart, zombies), dependency (another service is slow or down),
  application_logic (inefficient or wrong code path), configuration, hardware, other.
- host_type: embedded_device, bare_metal_server, vm_or_container, unknown.
- symptom: what was observed, with its numbers, 1-3 sentences.
- root_cause: the cause, 1-3 sentences, or "not stated".
- mechanism: step by step, how the cause produced the symptom at the operating-system or application
  level, 2-4 sentences, or "not stated".
- trigger: the load, configuration, scale or event under which it appears, or "not stated".
- frequency: always, intermittent (how often), once, after how long, or "not stated".
- how_diagnosed: which tools or data the engineers used and what each showed, or "not stated".
- fix: what fixed it, with its values (new priority, new timeout, new limit), or "not stated".
- reproduce_idea: one or two sentences on how to reproduce this on a generic Linux machine with a small
  test program, or "not possible".
- technical_details: a list of the concrete facts from RULE 4, one short fact per item, each with its
  number or public name. Up to 12 items. This is the most important field. Empty list if the ticket has none.
- os_level_evidence: a list of what the ticket shows at operating-system level: scheduling and thread
  states, system calls, interrupts, memory and paging, block I/O and file system, network stack, kernel log
  messages, stack trace frames (public kernel and library functions only). Up to 10 items. Empty list if none.
- error_messages: standard operating-system or public-tool error texts and codes seen, without internal
  names or paths. Up to 6 items. Empty list if none.
- detail_level: mechanism_explained (the ticket explains how the cause leads to the symptom),
  cause_named_only (a cause is named but not explained), symptom_only.
- kernel_trace_visible: would a Linux kernel trace (scheduling, system calls, interrupts, block and network
  events) show the cause? yes / no / unsure.
- root_cause_confirmed: true only if the ticket says the cause was verified or the fix worked.
If is_problem is false: problem_kind "not_a_problem", every text field "n/a", every list empty.

BEFORE YOU ANSWER, CHECK YOUR RECORD TWICE:
1. Names: does any field contain a name from RULE 1? Replace it with its role.
2. Specifics: did you drop a number, a system call, a kernel function, an error code or a tool result that
   the ticket gives? Put it back into technical_details or os_level_evidence.
Then output only the JSON object.

TICKET:
<<<
{TICKET}
>>>"""

# ---------- reading tickets ----------

def read_tickets(path):
    """Yield ticket dicts from: concatenated JSON objects, a JSON array, or JSON lines."""
    # ponytail: whole file in memory; fine for a few GB of RAM, switch to chunked raw_decode if the file is larger
    text = open(path, encoding="utf-8", errors="replace").read()
    dec, i, n = json.JSONDecoder(), 0, len(text)
    while i < n:
        while i < n and text[i] in " \t\r\n,[]":
            i += 1
        if i >= n:
            break
        try:
            obj, i = dec.raw_decode(text, i)
        except json.JSONDecodeError:
            j = text.find("\n{", i + 1)  # skip a broken or placeholder object such as "{ ... }"
            if j < 0:
                break
            i = j
            continue
        for t in (obj if isinstance(obj, list) else [obj]):
            if isinstance(t, dict):
                yield t


def ticket_id(t, n):
    return str(t.get("jira_id") or t.get("key") or "row-%d" % n)


def ticket_text(t, max_chars=14000):
    """Summary + description + comments. A long ticket keeps its start, its end (the resolution) and the
    evidence lines (logs, traces, error codes) of the part that is cut."""
    m = t.get("metadata") or t
    head = "SUMMARY: %s\nTYPE: %s  PRIORITY: %s  RESOLUTION: %s\n" % (
        m.get("summary") or "", m.get("issue_type") or "", m.get("priority") or "", m.get("resolution") or "")
    body = "DESCRIPTION:\n%s\nCOMMENTS (latest last):\n%s" % (m.get("description") or "", m.get("comments_body") or "")
    room = max_chars - len(head)
    if len(body) <= room:
        return head + body
    a, z, e = int(room * 0.35), int(room * 0.45), int(room * 0.18)
    middle = body[a: len(body) - z]
    lines, used = [], 0
    for ln in middle.splitlines():
        if EVIDENCE.search(ln):
            ln = ln.strip()[:300]
            if used + len(ln) > e:
                break
            lines.append(ln)
            used += len(ln) + 1
    return (head + body[:a] + "\n[... part of the ticket left out; its log, trace and error lines follow ...]\n"
            + "\n".join(lines) + "\n[... end of the ticket ...]\n" + body[-z:])

# ---------- leak check (no model) ----------

GENERIC = set("""performance kernel linux network networking memory cpu software hardware platform security test
testing system systems storage database driver drivers firmware bug defect story task epic critical major minor
high medium low fixed resolved closed open done duplicate trivial blocker management control data other none
infrastructure tools build release documentation""".split())
SAFE_KEY_PREFIX = {"SHA", "UTF", "ISO", "IEEE", "RFC", "X86", "MD", "AES", "ARM", "CVE", "ARMV", "IPV", "UTC", "RS"}
PATTERNS = [
    ("ticket id", re.compile(r"\b([A-Z][A-Z0-9]{1,9})-\d+\b")),
    ("ip address", re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")),
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("url", re.compile(r"https?://|www\.", re.I)),
    ("mac address", re.compile(r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b", re.I)),
    ("version", re.compile(r"\b\d+\.\d+\.\d+")),
    ("hex id", re.compile(r"\b0x[0-9a-f]{9,}\b|\b[0-9a-f]{16,}\b", re.I)),
    ("path", re.compile(r"(?<![\w.])(?:/[\w.-]+){2,}")),
    ("date", re.compile(r"\b(?:19|20)\d\d[-/]\d{1,2}[-/]\d{1,2}\b")),
    ("part number", re.compile(r"\b\d{2,4}-\d{3,5}-\d{2,4}\b")),
    ("release number", re.compile(r"\b(?:releases?|versions?|baselines?|builds?|loads?)\s*\(?\s*v?\d{1,3}\.\d{1,3}\b", re.I)),
    ("file name", re.compile(r"\b[\w-]+\.(?:so|py|sh|ini|conf|cfg|xml|ya?ml|json|cpp|bb|mk|jar|ko|log|txt|csv|tgz|zip|rpm|deb)\b")),
    ("long option", re.compile(r"(?<![\w-])--[a-z][\w-]+")),
    ("build target name", re.compile(r"\b[a-z0-9_]+-[a-z0-9_]+-linux-[a-z0-9_]+\b")),
    ("host name", re.compile(r"\b[\w-]+(?:\.[\w-]+)*\.(?:cloud|com|net|org|local|internal|lan|corp|io)\b(?!\.[A-Za-z])")),
    ("container image", re.compile(r"\b[\w.-]+(?:/[\w.-]+)+:[\w][\w.-]*\b")),
    ("product number", re.compile(r"\b(?:release|product|series|model|platform)\s+\d{4}\b|\b\d{4}\s+(?:series|model|platform|family|shelf|chassis)\b", re.I)),
]
SAFE_MATCH = {"libc.so", "ld.so", "libpthread.so", "libm.so", "--help", "--version", "--force", "--verbose",
              "--all", "--depth", "--prune", "--timeout", "--retry", "--pid", "--no-verify",
              "--hard", "--soft", "--delete", "--force-sync", "--name-only", "--continue", "--no-clone-bundle",
              "--no-commit", "--allow-hooks", "--progress", "--optimized-fetch", "--refresh", "--cached", "--amend",
              "--insecure", "--format", "--delete-before", "--delete-after", "--no-walk", "--max-depth", "--init",
              "--recursive", "--no-pager", "--reference", "--skip", "--cherry-pick", "--rm", "--links",
              "--copy-links", "--exclude", "--retry-delay", "--tags", "--current-branch", "--groups", "--upgrade",
              "--abort", "--rebase", "--quiet", "--dry-run", "--detach", "--bare", "--mirror", "--shallow",
              "setup.py", "subprocess.py", "threading.py", "socket.py", "ssl.py"}
# what a mechanical clean-up writes in place of each kind of match
GENERIC_WORD = {"ticket id": "a ticket", "ip address": "an address", "email": "an address", "url": "a link ",
                "mac address": "an address", "version": "a version", "hex id": "an id", "path": "a path",
                "date": "a date", "part number": "a part number", "release number": "a release",
                "file name": "a file", "long option": "an option", "build target name": "a build target",
                "host name": "a host", "container image": "a container image", "product number": "a product"}
SAFE_PATH = re.compile(r"^/(proc|sys|dev)(/|$)")

# Public technology words that may appear in a shared record. Anything else that looks like a name and
# also appears in the ticket is blocked.
PUBLIC = set("""linux unix posix kernel cpu cpus tcp udp ip ipv4 ipv6 icmp dns http https tls ssl ssh nfs ram rom cli api
gc jvm cfs rt fifo rr numa smp smt mtu ack syn fin rst arp bgp ospf mpls vlan lag fpga asic dsp nic phy mac snmp crc ecc
dma usb ssd hdd raid os vm pid tid fd id io irq irqs oom rss vsz qos sdk rpc ipc db sql ci json xml yaml i2c spi uart pci
pcie nvme sata mmc emmc flash ntp ptp lldp stp sctp grpc rest java python go golang rust node nodejs perl bash shell
systemd journald syslog cron docker kubernetes cgroup cgroups ext4 ext3 ext2 xfs btrfs tmpfs jffs2 ubifs squashfs
overlayfs futex mutex semaphore spinlock rwlock rcu softirq hardirq ksoftirqd kworker kswapd kthreadd khugepaged jbd2
kcompactd migration watchdog strace ltrace perf ftrace lttng ebpf bpf gdb valgrind top htop vmstat iostat mpstat dmesg
tcpdump wireshark netstat sar ps free pmap lsof ss ethtool iperf malloc calloc realloc mmap munmap brk fsync fdatasync
fork vfork exec execve clone epoll select poll x86 x86_64 amd64 arm arm64 aarch64 mips powerpc ppc risc riscv lru tlb
mmu dram ddr sram bios uefi ethernet wifi lan wan vpn nat acl gpu led eeprom tcam sfp qsfp optical dwdm otn sonet sdh
serdes pll adc dac pwm gpio jtag mib yang netconf restconf telnet ftp sftp tftp scp glibc libc musl pthread pthreads
openssl zlib gcc clang llvm make cmake elf dwarf core coredump sigkill sigterm sigsegv sigabrt sigbus sigpipe sighup
net_rx net_tx sched_fifo sched_rr sched_other sched_batch sched_idle nohz hz vdso procfs sysfs debugfs kprobe uprobe
tracepoint hrtimer jiffies napi skb qdisc netfilter iptables nftables conntrack udev initrd initramfs grub uboot
sha1 sha256 sha512 md5 utf8 http2 ipsec l2 l3 l4 p50 p90 p95 p99 o_sync o_direct o_nonblock so_reuseaddr tcp_nodelay
ok no yes not stated possible n a
ns us ms sec min hz khz mhz ghz kb mb gb tb kib mib gib kbps mbps gbps pps iops""".split())
PUBLIC |= {v.lower() for v in errno.errorcode.values()} | {s.name.lower() for s in signal.Signals}
PUBLIC |= set("""read write open openat close stat fstat lstat lseek pread64 pwrite64 readv writev access pipe dup dup2
nanosleep clock_nanosleep getpid socket connect accept accept4 sendto recvfrom sendmsg recvmsg shutdown bind listen
setsockopt getsockopt wait4 waitpid kill fcntl flock ftruncate getdents getdents64 rename mkdir rmdir unlink readlink
chmod chown gettimeofday clock_gettime sched_yield sched_setaffinity sched_getaffinity sched_setscheduler
sched_switch sched_wakeup sched_waking mprotect madvise mlock munlock msync ioctl prctl epoll_wait epoll_pwait
epoll_ctl epoll_create eventfd timerfd_create timerfd_settime inotify_add_watch io_submit io_getevents io_uring_enter
sendfile splice getrandom setpriority getpriority rt_sigaction rt_sigprocmask sigaltstack exit_group set_tid_address
schedule schedule_timeout io_schedule do_sys_poll do_futex futex_wait futex_wake wait_event mutex_lock down_read
down_write up_read up_write page_fault do_page_fault handle_mm_fault try_to_free_pages shrink_slab out_of_memory
oom_kill_process balance_dirty_pages wait_on_page_writeback submit_bio blk_mq tcp_sendmsg tcp_recvmsg tcp_retransmit
net_rx_action do_softirq irq_exit copy_from_user copy_to_user vfs_read vfs_write vfs_fsync do_fsync ext4_sync_file
rcu_sched rcu_preempt hung_task soft_lockup hard_lockup""".split())
PUBLIC |= set("""interruptedexception eofexception typeerror importerror assertionerror ioexception valueerror
eai_noname arrayindexoutofboundsexception saxparseexception protocolerror runtimewarning sslhandshakeexception
communicationexception suncertpathbuilderexception noclassdeffounderror invalidtextrepresentation nonetype
__getitem__ __init__ integrityerror unicodedecodeerror unicodeencodeerror runtimeerror timeoutexception
deprecationwarning modulenotfounderror connectexception oserror sslcertverificationerror sockettimeoutexception
connectionreseterror certificate_verify_failed errno keyerror indexerror attributeerror nameerror filenotfounderror
permissionerror brokenpipeerror connectionrefusederror nullpointerexception outofmemoryerror stackoverflowerror
illegalstateexception illegalargumentexception classnotfoundexception filenotfoundexception socketexception
o_rdonly o_wronly o_rdwr o_creat o_excl o_trunc o_append o_cloexec o_directory o_largefile s_ifreg s_ifdir s_ififo
at_fdcwd st_mode st_size st_ino st_nlink stat64 lstat64 fstat64 fopen64 open64 recv_into inet_ntop inet_pton uint8
uint16 uint32 uint64 int8 int16 int32 int64 size_t ssize_t gfp_mask oom_score_adj futex_wait_queue_me
trace_do_page_fault netif_receive_skb_internal sys_ioctl sys_read sys_write sys_futex switch_root ld_preload
ld_library_path glibc_2 collect2 sysrq virbr0 ssh_exchange_identification lock_timeout egg_info ih_magic
luad_precall luav_execute lua_pcall lua psycopg2 sqlite3 postgresql mysql mongodb qemu kvm git lfs smtp tacacs
radius khtml gecko applewebkit chrome safari edg firefox win64 x64 url urls vms pids tids acls ips vcpus gcs
vmexits vmexit get post put head from err it pm am utc gmt jan feb mar apr may jun jul aug sep oct nov dec mon tue
wed thu fri sat sun el7 el8 el8uek red hat rhel centos ubuntu debian oracle useconcmarksweepgc useg1gc
xshowsettings powerpc e500 ascii unicode html css javascript""".split())
SAFE_TOKEN = re.compile(r"^(xm[sx]\d+[gmk]|[rxf]\d{1,2}|x[0-9a-f]{2}|u[0-9a-f]{4}|v\d|\d{2}p\d{2})$", re.I)
try:  # on Linux every kernel symbol name is public: allow them (kernel functions in stack traces)
    with open("/proc/kallsyms") as _f:
        PUBLIC |= {ln.split()[2].split(".")[0].lower() for ln in _f if len(ln.split()) >= 3}
except OSError:
    pass
UNIT = re.compile(r"^\d+(?:\.\d+)?(?:ns|us|ms|s|sec|min|h|hz|khz|mhz|ghz|b|kb|mb|gb|tb|kib|mib|gib|kbps|mbps|gbps|x|k|m|g|th|st|nd|rd)$",
                  re.I)
# standard error texts: their capital letters are not names
ERROR_TEXT = re.compile(
    r"No space left on device|Too many open files|Permission denied|Stale (NFS )?file handle|Connection refused|"
    r"Connection timed out|Connection reset by peer|Broken pipe|Out of memory|Cannot allocate memory|"
    r"Segmentation fault|Resource temporarily unavailable|Device or resource busy|Input/output error|"
    r"Operation not permitted|Read-only file system|Name or service not known|Network is unreachable|"
    r"No route to host|Bad file descriptor|No such file or directory|No such process|Killed|Aborted|Bus error|"
    r"Internal Server Error|Gateway Time-?out|Service Unavailable|Not Found|Unauthorized|Forbidden|Bad Gateway|"
    r"Call Trace|Kernel panic|Oops", re.I)


def _strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for x in v.values():
            yield from _strings(x)
    elif isinstance(v, list):
        for x in v:
            yield from _strings(x)


def sensitive_terms(t):
    """Words taken from the ticket's own id / people / project / version fields."""
    m = t.get("metadata") or t
    terms = set()
    for k in ("jira_id", "key", "id"):
        terms.update(_strings(t.get(k)))
    for k in ("project_id", "project_key", "project_name", "components", "labels", "fix_versions",
              "affects_versions", "found_in_load", "epic_link", "sprints", "attachments"):
        terms.update(_strings(m.get(k)))
    people = set(_strings(m.get("assignee"))) | set(_strings(m.get("reporter")))
    people.update(h.get("author") or "" for h in (m.get("history") or []) if isinstance(h, dict))
    for p in people:
        terms.add(p)
        terms.update(w for w in re.split(r"[\s,.@]+", p) if len(w) >= 4)
    return {x.strip() for x in terms if len(x.strip()) >= 3 and x.strip().lower() not in GENERIC}


def pieces(rec):
    """Every text of a record, one piece per field or list item (each piece starts a new sentence)."""
    out = [str(rec.get(f, "")) for f in TEXT_FIELDS]
    for f in LIST_FIELDS:
        out.extend(str(x) for x in rec.get(f) or [])
    return [p for p in out if p]


def name_like(piece, src_words, allow=frozenset()):
    """Words in one piece that look like internal names: odd shape, or a capitalised word taken from the ticket."""
    bad = []
    piece = re.sub(r"/(?:proc|sys|dev)(?:/[\w.-]+)*", " ", piece)   # public kernel paths are fine
    piece = ERROR_TEXT.sub(" ", piece)
    piece = re.sub(r"\b0x[0-9a-fA-F]{1,8}\b", " ", piece)          # masks and flags such as 0x4
    piece = re.sub(r"(?<![\w-])-[A-Za-z]\w{0,3}(?![\w-])", " ", piece)  # short flags such as -T, -j16, -fr
    piece = re.sub(r"[(\[\"'`]\s*", ". ", piece)                     # a quote or bracket starts a new "sentence"
    for sent in re.split(r"(?<=[.!?;:])\s+", piece):
        for i, w in enumerate(re.findall(r"[A-Za-z0-9_]+", sent)):
            lw = w.lower()
            if len(w) == 1 or lw in PUBLIC or lw in allow or UNIT.match(w) or w.isdigit() or SAFE_TOKEN.match(w):
                continue
            odd = ("_" in w or (re.search(r"[A-Za-z]", w) and re.search(r"\d", w))        # snake_case, letters+digits
                   or re.search(r"[a-z][A-Z]", w))                                         # camelCase
            base = w[:-1] if len(w) >= 3 and w.endswith("s") and w[:-1].isupper() else w   # "ABCs" -> "ABC"
            carried = ((base in src_words or w in src_words)
                       and (base.isupper() and len(base) >= 2 or (w[0].isupper() and i > 0)))  # ACRONYM, Name
            if odd or carried:
                bad.append(w)
    return bad


def leak_reasons(rec_pieces, source_text, terms, allow=frozenset()):
    """Return the list of reasons this record must not be shared (empty = clean)."""
    if isinstance(rec_pieces, str):
        rec_pieces = [rec_pieces]
    why = []
    src_words = set(re.findall(r"[A-Za-z0-9_]+", source_text))
    names = [w for p in rec_pieces for w in name_like(p, src_words, allow)]
    if names:
        why.append("looks like an internal name: " + ", ".join(sorted(set(names))[:8]))
    whole = " . ".join(rec_pieces)
    low = whole.lower()
    for term in terms:
        if term.lower() in allow:
            continue
        if re.search(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)", low):
            why.append("term from ticket fields or deny list")
            break
    for name, rx in PATTERNS:
        for mt in rx.finditer(whole):
            if name == "ticket id" and mt.group(1) in SAFE_KEY_PREFIX:
                continue
            if name == "path" and SAFE_PATH.match(mt.group(0)):
                continue
            if mt.group(0).lower() in SAFE_MATCH:
                continue
            why.append(name)
            break
    words = lambda s: re.findall(r"[a-z0-9_]+", s.lower())
    sw = words(source_text)
    grams = {tuple(sw[i:i + NGRAM]) for i in range(len(sw) - NGRAM + 1)}
    for p in rec_pieces:
        rw = words(p)
        if any(tuple(rw[i:i + NGRAM]) in grams for i in range(len(rw) - NGRAM + 1)):
            why.append("%d words copied from the ticket" % NGRAM)
            break
    return why

# ---------- local model ----------

def is_local(url):
    host = re.sub(r"^https?://", "", url).split("/")[0].rsplit(":", 1)[0].strip("[]")
    return host in ("localhost", "127.0.0.1", "::1")


def http_json(url, payload=None, timeout=300):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def ask_model(base, model, text, timeout, retries=3, reasoning=True, max_tokens=3000, prompt=None):
    body = {"model": model, "temperature": 0, "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt or PROMPT.replace("{TICKET}", text)}],
            "response_format": {"type": "json_schema",
                                "json_schema": {"name": "ticket_record", "strict": True, "schema": SCHEMA}}}
    if not reasoning:
        body["reasoning_effort"] = "none"                          # LM Studio
        body["chat_template_kwargs"] = {"enable_thinking": False}  # vLLM with a Qwen chat template
    last = None
    for attempt in range(retries):
        try:
            out = http_json(base + "/chat/completions", body, timeout)["choices"][0]["message"]["content"] or ""
            out = re.sub(r"<think>.*?</think>", "", out, flags=re.S)
            rec = json.loads(out[out.index("{"): out.rindex("}") + 1])
            return validate(rec)
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="replace")[:200]
            last = "HTTP %s" % e.code
            if e.code == 400 and "context" in detail.lower():
                raise RuntimeError("too long for the model's context")  # retrying cannot help
            if e.code == 400 and "response_format" in body:  # server without json_schema support
                del body["response_format"]
                continue
        except Exception as e:  # timeout, bad JSON, bad record
            last = type(e).__name__
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(last)


def validate(rec):
    out = {}
    for k, spec in SCHEMA["properties"].items():
        v = rec.get(k)
        if spec["type"] == "boolean":
            if not isinstance(v, bool):
                raise ValueError("field %s is not true/false" % k)
        elif spec["type"] == "array":
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                raise ValueError("field %s is not a list of texts" % k)
            v = [" ".join(x.split())[:400] for x in v if x.strip()][: spec["maxItems"]]
        elif "enum" in spec:
            if v not in spec["enum"]:
                raise ValueError("field %s has a value outside its list" % k)
        else:
            if not isinstance(v, str):
                raise ValueError("field %s is not text" % k)
            v = " ".join(v.split())[:1200]
        out[k] = v
    return out


REPAIR_PROMPT = """You wrote the JSON record below from a confidential engineering ticket. An automatic check found
that the record still contains confidential or copied material. Rewrite the record so that it passes.

PROBLEMS FOUND:
{PROBLEMS}

HOW TO FIX:
- A flagged word that is the company's own name for something (a program, process, thread, function, variable,
  config key, test, tool, product, board, team) -> replace it with a short description of its ROLE
  ("a statistics daemon", "a function that walks the route table", "a configuration option for the queue size").
- A flagged word that is only a capitalised ordinary word or a label -> write it in lower case, in a normal sentence.
- Version numbers, release names, hashes, commit ids, long hex ids -> remove them ("an older release", "a commit").
- File paths -> describe the file ("a configuration file", "a log directory"). Paths under /proc, /sys, /dev may stay.
- Copied text -> say the same thing in new words; never reuse a sentence of the ticket.
- KEEP every other fact exactly: numbers, durations, counts, Linux system calls, Linux kernel functions, error
  codes, signals, standard tools. Do not make the record vaguer than needed.
- Do not add anything new.
Output only the corrected JSON object, with the same fields.

RECORD:
{RECORD}"""


def describe_problems(why):
    out = []
    for x in why:
        if x.startswith("looks like an internal name: "):
            out.append("- these words look like internal names: " + x.split(": ", 1)[1])
        elif "copied" in x:
            out.append("- some sentences are copied from the ticket")
        elif x.startswith("term from"):
            out.append("- it contains the name of a person, project, component or version taken from the ticket's fields")
        else:
            out.append("- it contains a " + x)
    return "\n".join(out)


def repair(base, model, rec, why, text, terms, allow, timeout, max_tokens, tries=2):
    """Ask the local model to remove what the leak check found. Returns (record, remaining reasons)."""
    body_rec = {k: v for k, v in rec.items() if k in SCHEMA["properties"]}
    for _ in range(tries):
        prompt = REPAIR_PROMPT.replace("{PROBLEMS}", describe_problems(why)).replace(
            "{RECORD}", json.dumps(body_rec, ensure_ascii=False, indent=1))
        try:
            new = ask_model(base, model, None, timeout, reasoning=False, max_tokens=max_tokens, prompt=prompt)
        except RuntimeError:
            break
        body_rec = new
        why = leak_reasons(pieces(new), text, terms, allow)
        if not why:
            break
    return dict({k: v for k, v in rec.items() if k not in SCHEMA["properties"]}, **body_rec), why


# ---------- mechanical clean-up of blocked records (no model) ----------

def _copied(piece, grams):
    rw = re.findall(r"[a-z0-9_]+", piece.lower())
    return any(tuple(rw[i:i + NGRAM]) in grams for i in range(len(rw) - NGRAM + 1))


def sanitize_piece(piece, src_words, src_lower, terms, allow):
    """Replace everything the leak check would flag in one text by a generic word."""
    for name, rx in PATTERNS:
        def sub(mt, name=name):
            g = mt.group(0)
            if name == "ticket id" and mt.group(1) in SAFE_KEY_PREFIX:
                return g
            if name == "path" and SAFE_PATH.match(g):
                return g
            if g.lower() in SAFE_MATCH:
                return g
            return GENERIC_WORD[name]
        piece = rx.sub(sub, piece)
    for term in sorted(terms, key=len, reverse=True):
        if term.lower() not in allow:
            piece = re.sub(r"(?<!\w)" + re.escape(term) + r"(?!\w)", "a name", piece, flags=re.I)
    for w in sorted(set(name_like(piece, src_words, allow)), key=len, reverse=True):
        odd = "_" in w or (re.search(r"[A-Za-z]", w) and re.search(r"\d", w)) or re.search(r"[a-z][A-Z]", w)
        if odd:
            new = "an internal name"
        elif not w.isupper() and w.lower() in src_lower:
            new = w.lower()          # the ticket also uses it as an ordinary lower-case word
        else:
            new = "a component"
        piece = re.sub(r"(?<![\w])" + re.escape(w) + r"(?![\w])", new, piece)
    return piece


def sanitize_record(rec, text, terms, allow):
    """Clean one record in place of a model. Returns (record, remaining reasons)."""
    src_words = set(re.findall(r"[A-Za-z0-9_]+", text))
    src_lower = {w for w in src_words if w.islower()}
    sw = re.findall(r"[a-z0-9_]+", text.lower())
    grams = {tuple(sw[i:i + NGRAM]) for i in range(len(sw) - NGRAM + 1)}
    rec = dict(rec)
    for _ in range(2):
        for f in TEXT_FIELDS:
            rec[f] = sanitize_piece(str(rec.get(f, "")), src_words, src_lower, terms, allow)
        for f in LIST_FIELDS:
            items = [sanitize_piece(str(x), src_words, src_lower, terms, allow) for x in rec.get(f) or []]
            rec[f] = [x for x in items if not _copied(x, grams)]     # a copied list item is dropped
    rec["sanitized"] = True
    return rec, leak_reasons(pieces(rec), text, terms, allow)


def sanitize_mode(a, allow, deny):
    """--sanitize: check BOTH output files with the current rules and clean what fails. No model."""
    p_map = os.path.join(a.out, "id_map_local.tsv")
    p_q, p_s = os.path.join(a.out, "quarantine_local.jsonl"), os.path.join(a.out, "records_shareable.jsonl")
    rows = read_map(p_map)
    tid_of = {r[0]: r[1] for r in rows}
    load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []
    share, quar = load(p_s), load(p_q)
    src = load_sources(a.tickets, {tid_of.get(r["id"]) for r in share + quar}, a.max_chars)
    out_s, out_q, st, left = [], [], collections.Counter(), collections.Counter()
    for where, recs in (("shareable", share), ("quarantine", quar)):
        for r in recs:
            clean = {k: v for k, v in r.items() if k != "leak_reasons"}
            text, terms = src.get(tid_of.get(r["id"]), ("", set()))
            if not text:
                (out_s if where == "shareable" else out_q).append(r)
                st[where + ": ticket not found, left as it was"] += 1
                continue
            terms = terms | deny
            why = leak_reasons(pieces(clean), text, terms, allow)
            if not why:
                st[where + ": clean"] += 1
            else:
                clean, why = sanitize_record(clean, text, terms, allow)
                st[where + (": cleaned" if not why else ": still blocked")] += 1
            if why:
                for x in why:
                    left["name-like word" if x.startswith("looks like") else x] += 1
                out_q.append(dict(clean, leak_reasons=why))
            else:
                out_s.append(clean)
    for path, recs in ((p_s, out_s), (p_q, out_q)):
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(path + ".tmp", path)
    ok = {r["id"] for r in out_s}
    blocked = {r["id"] for r in out_q}
    with open(p_map + ".tmp", "w", encoding="utf-8") as f:
        for rid, tid, stt in rows:
            f.write("%s\t%s\t%s\n" % (rid, tid, "shared" if rid in ok else "quarantined" if rid in blocked else stt))
    os.replace(p_map + ".tmp", p_map)
    for k, v in sorted(st.items()):
        print("%6d  %s" % (v, k))
    print("now: %d shareable, %d blocked" % (len(out_s), len(out_q)))
    for k, v in left.most_common():
        print("  still blocked by: %5d  %s" % (v, k))

# ---------- local review of the quarantine ----------

def read_map(p_map):
    rows = []
    if os.path.exists(p_map):
        for line in open(p_map, encoding="utf-8"):
            rows.append((line.rstrip("\n").split("\t") + ["", ""])[:3])
    return rows


def load_sources(tickets, ids, max_chars):
    src = {}
    for n, t in enumerate(read_tickets(tickets), 1):
        tid = ticket_id(t, n)
        if tid in ids:
            src[tid] = (ticket_text(t, max_chars), sensitive_terms(t))
    return src


def review_or_recheck(a, allow, deny):
    """--review: print (on THIS screen only) the words that blocked records. --recheck: release clean ones."""
    p_map, p_q = os.path.join(a.out, "id_map_local.tsv"), os.path.join(a.out, "quarantine_local.jsonl")
    rows = read_map(p_map)
    tid_of = {r[0]: r[1] for r in rows}
    quar = [json.loads(l) for l in open(p_q, encoding="utf-8")] if os.path.exists(p_q) else []
    src = load_sources(a.tickets, {tid_of.get(r["id"]) for r in quar}, a.max_chars)
    words, kinds, keep, release, fix = collections.Counter(), collections.Counter(), [], [], []
    for r in quar:
        text, terms = src.get(tid_of.get(r["id"]), ("", set()))
        clean = {k: v for k, v in r.items() if k != "leak_reasons"}
        why = leak_reasons(pieces(clean), text, terms | deny, allow) if text else ["ticket not found"]
        for x in why:
            if x.startswith("looks like an internal name: "):
                words.update(x.split(": ", 1)[1].split(", "))
                kinds["name-like word"] += 1
            else:
                kinds[x] += 1
        fix.append((clean, why, text, terms | deny))
    if a.repair:
        model = a.model or http_json(a.base_url + "/models", timeout=15)["data"][0]["id"]
        def one(x):
            clean, why, text, terms = x
            if not why or not text:
                return clean, why
            rec, why = repair(a.base_url, model, clean, why, text, terms, allow, a.timeout, a.max_tokens)
            rec["repaired"] = True
            return rec, why
        with concurrent.futures.ThreadPoolExecutor(max(1, a.workers)) as ex:
            done_ = list(ex.map(one, fix))
        words, kinds = collections.Counter(), collections.Counter()
        for rec, why in done_:
            for x in why:
                kinds["name-like word" if x.startswith("looks like") else x] += 1
    else:
        done_ = [(c_, w_) for c_, w_, _t, _s in fix]
    for clean, why in done_:
        (release if not why else keep).append(dict(clean, leak_reasons=why) if why else clean)
    print("%d quarantined records: %d %s released, %d stay blocked" % (
        len(quar), len(release), "would be" if a.review else "are", len(keep)))
    for k, v in kinds.most_common():
        print("  %5d  blocked by: %s" % (v, k))
    if a.review:
        print("\nWords that block records (LOCAL ONLY - do not share this list). For each word decide:\n"
              "  harmless (a public tool, a common word) -> add it to allow.txt, then run --recheck --allow-file allow.txt\n"
              "  a real internal name                    -> leave it; those records stay blocked\n")
        for w, n in words.most_common(200):
            print("  %5d  %s" % (n, w))
        return
    with open(os.path.join(a.out, "records_shareable.jsonl"), "a", encoding="utf-8") as f:
        for r in release:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(p_q, "w", encoding="utf-8") as f:
        for r in keep:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    freed = {r["id"] for r in release}
    with open(p_map, "w", encoding="utf-8") as f:
        for rid, tid, st in rows:
            f.write("%s\t%s\t%s\n" % (rid, tid, "shared" if rid in freed else st))
    print("released %d records into records_shareable.jsonl" % len(release))

# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tickets", nargs="?", help="path to the ticket JSON file (stays on this machine)")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_v2"))
    ap.add_argument("--base-url", default="http://localhost:1235/v1", help="local model server")
    ap.add_argument("--model", default="", help="model id; default: the first model the server lists")
    ap.add_argument("--deny-file", help="words/phrases that must never appear in a shared record, one per line")
    ap.add_argument("--allow-file", help="words you judged harmless after --review, one per line")
    ap.add_argument("--limit", type=int, default=0, help="stop after this many tickets sent to the model")
    ap.add_argument("--no-prefilter", action="store_true", help="send every ticket to the model")
    ap.add_argument("--sample-dropped", type=int, default=0,
                    help="also send this many random tickets that the prefilter dropped (measures what it misses)")
    ap.add_argument("--dry-run", action="store_true", help="parse and prefilter only; no model call")
    ap.add_argument("--max-chars", type=int, default=14000,
                    help="ticket text sent to the model (4 chars are about 1 token); 120000 on a large-context model")
    ap.add_argument("--max-tokens", type=int, default=3000, help="answer length limit, thinking included")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--no-reasoning", action="store_true",
                    help="turn the model's thinking off: about 2x faster, less detail in the records")
    ap.add_argument("--workers", type=int, default=2,
                    help="tickets sent to the model at the same time; keep it <= the server's parallel setting")
    ap.add_argument("--no-repair", action="store_true",
                    help="do not ask the model to fix a record that fails the leak check")
    ap.add_argument("--repair", action="store_true",
                    help="go through the quarantine and ask the model to fix each record; clean ones are released")
    ap.add_argument("--review", action="store_true", help="LOCAL: list the words that blocked records; no model")
    ap.add_argument("--sanitize", action="store_true",
                    help="check both output files with the current rules and replace what fails by generic words; no model")
    ap.add_argument("--recheck", action="store_true", help="run the leak check again on the quarantine; no model")
    ap.add_argument("--allow-remote", action="store_true", help="allow a non-local server (e.g. an ssh tunnel)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.tickets:
        ap.error("give the ticket file path")
    if not is_local(a.base_url) and not a.allow_remote:
        sys.exit("Refusing %s: ticket text may only go to a model on this machine." % a.base_url)

    words_of = lambda p: {l.strip() for l in open(p, encoding="utf-8") if len(l.strip()) >= 2} if p else set()
    deny, allow = words_of(a.deny_file), frozenset(w.lower() for w in words_of(a.allow_file))
    os.makedirs(a.out, exist_ok=True)
    if a.sanitize:
        return sanitize_mode(a, allow, deny)
    if a.review or a.recheck or a.repair:
        return review_or_recheck(a, allow, deny)

    p_map = os.path.join(a.out, "id_map_local.tsv")
    done, next_id = {}, 1
    for rid, tid, status in read_map(p_map):
        if status != "model_error":          # a model error is tried again on the next run
            done[tid] = status
        if rid.startswith("R-"):
            next_id = max(next_id, int(rid[2:]) + 1)

    model = a.model
    if not a.dry_run and not model:
        try:
            model = http_json(a.base_url + "/models", timeout=15)["data"][0]["id"]
        except Exception as e:
            sys.exit("Cannot reach the local model server at %s (%s)." % (a.base_url, e))
    if model:
        print("model: %s" % model, file=sys.stderr)

    c = collections.Counter()
    work, dropped = [], []
    for n, t in enumerate(read_tickets(a.tickets), 1):
        c["tickets"] += 1
        tid = ticket_id(t, n)
        text = ticket_text(t, a.max_chars)
        if "part of the ticket left out" in text:
            c["longer than --max-chars (middle shortened)"] += 1
        if not a.no_prefilter and not KEYWORDS.search(text):
            c["dropped by prefilter"] += 1
            dropped.append((tid, t, text, "dropped_sample"))
            continue
        c["kept by prefilter"] += 1
        work.append((tid, t, text, "keyword"))
    if a.sample_dropped:
        random.Random(0).shuffle(dropped)     # fixed seed: the same sample on every run
        work += dropped[: a.sample_dropped]
    if a.dry_run:
        for k, v in sorted(c.items()):
            print("%6d  %s" % (v, k))
        return
    todo = []
    for tid, t, text, origin in work:
        if tid in done:
            c["already done: " + done[tid]] += 1
            continue
        if a.limit and len(todo) >= a.limit:
            break
        todo.append(("R-%05d" % next_id, tid, t, text, origin))
        next_id += 1

    def call(item):
        rid, tid, t, text, origin = item
        try:
            rec = ask_model(a.base_url, model, text, a.timeout, reasoning=not a.no_reasoning,
                            max_tokens=a.max_tokens)
        except RuntimeError as e:
            return e
        if not rec["is_problem"]:
            return rec
        rec = dict(id=rid, origin=origin, model=model, **rec)
        terms = sensitive_terms(t) | deny
        why = leak_reasons(pieces(rec), text, terms, allow)
        if why and not a.no_repair:
            rec, why = repair(a.base_url, model, rec, why, text, terms, allow, a.timeout, a.max_tokens)
            rec["repaired"] = True
        rec["_why"] = why
        return rec

    f_map = open(p_map, "a", encoding="utf-8")
    f_ok = open(os.path.join(a.out, "records_shareable.jsonl"), "a", encoding="utf-8")
    f_q = open(os.path.join(a.out, "quarantine_local.jsonl"), "a", encoding="utf-8")
    t0, sent = time.time(), 0
    with concurrent.futures.ThreadPoolExecutor(max(1, a.workers)) as ex:
        for (rid, tid, t, text, origin), rec in zip(todo, ex.map(call, todo)):
            sent += 1
            if isinstance(rec, RuntimeError):
                status = "model_error"
                c["model_error: %s" % rec] += 1
            elif not rec["is_problem"]:
                status = "not_a_problem"
            else:
                why = rec.pop("_why")
                if why:
                    status = "quarantined"
                    f_q.write(json.dumps(dict(rec, leak_reasons=why), ensure_ascii=False) + "\n")
                    f_q.flush()
                else:
                    status = "shared"
                    c["environment: " + rec["environment"]] += 1
                    f_ok.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    f_ok.flush()
            c[status] += 1
            f_map.write("%s\t%s\t%s\n" % (rid, tid, status))
            f_map.flush()
            if sent % 10 == 0:
                el = time.time() - t0
                print("%d of %d done, %.1f s per ticket, about %.0f min left" %
                      (sent, len(todo), el / sent, el / sent * (len(todo) - sent) / 60), file=sys.stderr, flush=True)

    json.dump(dict(sorted(c.items())), open(os.path.join(a.out, "summary_shareable.json"), "w"), indent=1)
    for k, v in sorted(c.items()):
        print("%6d  %s" % (v, k))
    print("\nShare ONLY: %s (read it first) and summary_shareable.json" %
          os.path.join(a.out, "records_shareable.jsonl"))


def self_test():
    two = '{"jira_id":"A-1","metadata":{"summary":"x"}}\n{\n ...\n}\n{"jira_id":"A-2","metadata":{"summary":"y"}}'
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_selftest.json")
    open(p, "w").write(two)
    try:
        assert [t["jira_id"] for t in read_tickets(p)] == ["A-1", "A-2"]
        open(p, "w").write('[{"jira_id":"B-1"},{"jira_id":"B-2"}]')
        assert len(list(read_tickets(p))) == 2
    finally:
        os.remove(p)
    t = {"jira_id": "PROJ-123", "metadata": {
        "summary": "slow", "project_key": "PROJ", "components": ["Falcon Core", "performance"],
        "assignee": "Jane Doering", "history": [{"author": "Sam Okafor"}], "fix_versions": ["R9.2"]}}
    terms = sensitive_terms(t)
    assert "Falcon Core" in terms and "Doering" in terms and "Okafor" in terms and "performance" not in terms
    src = "the forwarding thread on the falcon board waits behind sixty other threads of equal priority every time it wakes"
    ok = lambda s: leak_reasons([s], src, terms | {"Acme"})
    assert ok("A latency-sensitive thread waits up to 30 ms for a CPU on a line card; see /proc/sched_debug.") == []
    assert ok("Seen in PROJ-123 by an engineer.")          # ticket id + project key
    assert ok("Jane Doering found it.") and ok("The Falcon Core team fixed it.") and ok("An Acme device.")
    assert ok("Host 10.1.2.3 was slow.") and ok("Fixed in 4.2.1.") and ok("See /opt/app/conf/x.ini.")
    assert ok("it waits behind sixty other threads of equal priority every time it wakes up")  # copied text
    assert ok("SHA-256 and UTF-8 are fine, CPU at 95%.") == []
    assert ok("The pktfwd_tx thread was late.") and ok("Seen on the ZX900 card.") and ok("The ifMgr daemon hung.")
    src2 = "The Falcon blade and the QOSD daemon lost frames in Lyon. Error and Permission and Git were seen. OOM RSS TCP"
    lk = lambda *ps, allow=frozenset(): leak_reasons(list(ps), src2, set(), allow)
    assert lk("A board called Falcon lost frames.")          # capitalised word from the ticket
    assert lk("The QOSD process lost frames.")               # acronym from the ticket
    assert lk("The OOM killer ended a daemon after 2 h; RSS grew 40 MB per hour on ext4.",
              "A thread waited 30ms at nice 0 on x86_64 in futex_wait; errno EAGAIN, then SIGKILL.",
              "Error codes were returned.", "dmesg showed 'Permission denied' and (Error) lines") == []  # field starts
    assert lk("strace -T showed a mask of 0x4 on CPU 2; perf record --pid was used; column D was high.") == []
    src3 = "The ABC unit and XYZs failed in release 12.34 with part 123-4567-890 using --fastmode and libfoo.so on a build box. Build passed."
    lk3 = lambda *ps: leak_reasons(list(ps), src3, set())
    assert lk3("Part 123-4567-890 failed.") and lk3("Seen in release 12.34.") and lk3("It loads libfoo.so.")
    assert lk3("Run with --fastmode.") and lk3("Both XYZs failed.") and lk3("Target arm-foo-linux-gnueabi.")
    assert lk3("Cannot contact build7.lab.example.cloud.") and lk3("Image reg/team/os:2019-x not found.")
    assert lk3("Builds for the 1234 series failed.") and lk3("java.net.SocketTimeoutException after 1234 builds.") == []
    assert lk3("Run strace -T and git push --force; glibc loads libc.so; CPU at 9.77 percent.") == []
    dirty = dict({f: "n/a" for f in TEXT_FIELDS}, **{f: [] for f in LIST_FIELDS})
    dirty.update(symptom="Both XYZs failed in release 12.34 with part 123-4567-890; the Build passed.",
                 technical_details=["It loads libfoo.so with --fastmode.", "the abc unit and xyzs failed in release 12 34 with part 123"])
    cl, why = sanitize_record(dirty, src3, set(), frozenset())
    assert why == [] and "12.34" not in cl["symptom"] and "XYZs" not in cl["symptom"] and "build passed" in cl["symptom"], (cl, why)
    assert len(cl["technical_details"]) == 1 and "libfoo" not in cl["technical_details"][0]
    assert lk("The tool Lyon hung.") and lk("The tool Lyon hung.", allow=frozenset({"lyon"})) == []        # allow list
    assert is_local("http://localhost:1234/v1") and not is_local("https://api.example.com/v1")
    good = dict({f: "n/a" for f in TEXT_FIELDS}, **{f: [] for f in LIST_FIELDS}, is_problem=False,
                environment="unknown", problem_kind="not_a_problem", layer="other", host_type="unknown",
                detail_level="symptom_only", kernel_trace_visible="unsure", root_cause_confirmed=False)
    assert validate(good) == good
    try:
        validate(dict(good, layer="made up"))
        raise AssertionError("bad enum accepted")
    except ValueError:
        pass
    assert KEYWORDS.search("CPU usage at 100% then watchdog reboot") and not KEYWORDS.search("set up a new stream")
    long_t = {"metadata": {"summary": "s", "description": "start " + "filler line\n" * 3000 +
                           "kernel: task blocked for more than 120 seconds\n" + "filler line\n" * 3000,
                           "comments_body": "x" * 100 + " the fix worked"}}
    tx = ticket_text(long_t, 6000)
    assert len(tx) <= 6400 and "blocked for more than 120 seconds" in tx and tx.endswith("the fix worked")
    print("self-test passed")


if __name__ == "__main__":
    main()
