#!/usr/bin/env python3
"""Mine partner Jira tickets into generic, shareable problem records (plan task T0.0).

The ticket file is under NDA. This script reads it ONLY on this machine and sends ticket
text ONLY to a local LLM server (LM Studio, OpenAI-compatible, default localhost:1235).
It refuses any non-local server unless --allow-remote is given.

Per ticket:
  1. take summary + description + comments (history/activity repeat them, so they are skipped)
  2. keyword prefilter: keep tickets that look like performance / reliability problems
  3. the local model REWRITES the ticket as one generic record (fixed JSON schema)
  4. leak check, no model: names, ids, versions, addresses, copied text -> quarantined

Outputs in --out (the whole folder is git-ignored):
  records_shareable.jsonl   the ONLY file to share: generic records that passed the leak check
  summary_shareable.json    counts only
  quarantine_local.jsonl    records that failed the leak check, with the reason. LOCAL ONLY
  id_map_local.tsv          record id <-> ticket id, status. LOCAL ONLY. Also the resume state

Usage:
  python mine_tickets.py TICKETS.json --dry-run                 # parse + prefilter counts, no model
  python mine_tickets.py TICKETS.json --limit 20                # pilot on 20 kept tickets
  python mine_tickets.py TICKETS.json --deny-file deny.txt      # full run (resumes if stopped)
  python mine_tickets.py --self-test

deny.txt: one word or phrase per line that must never appear in a shared record
(company name, product, card and chip names, site names). Keep that file local too.

Load the model first (measured on the RTX 5060 8 GB laptop with Gemma 4 E4B Q4_K_M: about 5-6 GB VRAM):
  lms load google/gemma-4-e4b --gpu max -c 16384 --parallel 2 -y
Measured: about 19 s per ticket with thinking, 8 s with --no-reasoning; 2 workers run side by side.

Model and GPU (8 GB VRAM laptop): a 7-9B model at Q4 (about 5-6 GB) with context 16k fits.
A 14B+ model at Q4 will not fit fully on the GPU and gets very slow; use Nibi for that.
One ticket is about 2-4k tokens in and 400 out: expect 10-30 s per kept ticket on the laptop.
"""
import argparse
import collections
import concurrent.futures
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

MAX_CHARS = 14000  # ticket text sent to the model (about 4k tokens); head of description + tail of comments
NGRAM = 10         # this many consecutive words copied from the ticket -> quarantined (7 flagged generic phrases)

KEYWORDS = re.compile(
    r"\b(?:slow|latency|delay|time[- ]?out|hang|hung|stuck|freez|frozen|deadlock|livelock|watchdog|crash|reboot|"
    r"core ?dump|panic|oom|out of memory|leak|high cpu|cpu (usage|load|util)|cpu hog|starv|drop|packet loss|"
    r"lost|backlog|overflow|overrun|underrun|throughput|performance|degrad|jitter|stall|contention|"
    r"race condition|priority inver|interrupt|irq|schedul|thrash|swap|disk full|no space|fsync|exhaust|"
    r"unresponsive|spike|restart(ed|s|ing)? (loop|repeated|continu)|too many open|busy loop|100 ?%)", re.I)  # \b: "hang" must not match inside "change"

LAYERS = ["cpu_scheduling", "memory", "disk_filesystem", "network", "locking_concurrency", "interrupts_timers",
          "process_lifecycle", "dependency", "application_code", "configuration", "hardware", "other"]
KINDS = ["performance", "hang_or_deadlock", "crash_or_restart", "resource_exhaustion", "drops_or_data_loss",
         "functional_bug", "not_a_problem"]
HOSTS = ["embedded_device", "bare_metal_server", "vm_or_container", "unknown"]
TEXT_FIELDS = ["symptom", "root_cause", "mechanism", "trigger", "os_signals", "how_diagnosed", "fix",
               "reproduce_idea"]
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": dict(
        {f: {"type": "string"} for f in TEXT_FIELDS},
        is_problem={"type": "boolean"}, problem_kind={"type": "string", "enum": KINDS},
        layer={"type": "string", "enum": LAYERS}, host_type={"type": "string", "enum": HOSTS},
        kernel_trace_visible={"type": "string", "enum": ["yes", "no", "unsure"]},
        root_cause_confirmed={"type": "boolean"},
        confidence={"type": "string", "enum": ["high", "medium", "low"]}),
}
SCHEMA["required"] = list(SCHEMA["properties"])

PROMPT = """You will read ONE confidential engineering ticket from a company's internal bug tracker.

WHY: researchers outside the company study which kinds of software performance and reliability problems
happen in practice. They may see the TECHNICAL PROBLEM only. They must never learn anything that identifies
the company, its products, its customers, its people or its internal software. The ticket is under a
non-disclosure agreement. One leaked name is a serious breach, so when in doubt, leave it out.

YOUR JOB: write a new, generic record of the technical problem, in your own words.

RULE 1 - NEVER WRITE ANY OF THESE, in any field:
- names of companies, customers, vendors, products, platforms or projects
- names of people, teams, sites, labs or cities
- ticket ids, links, file paths, repository, branch or build names
- hardware names and numbers: card, board, chassis, chip, module, part numbers
- internal software names: programs, processes, threads, services, functions, scripts, log files, config keys
- versions, release names, serial numbers, IP or MAC addresses, hostnames, dates
A name is anything a stranger could type into a search engine or the company's systems to find this
company or this ticket. Words with capital letters, digits or underscores inside them are almost always
names: do not write them.

RULE 2 - REPLACE EVERY NAME WITH ITS ROLE:
- a hardware name -> "a line card", "a control board", "a network device", "a storage device"
- a process or thread name -> what it does: "the packet-forwarding thread", "a statistics daemon",
  "a logging process", "a management service"
- a person or team -> "an engineer", "the platform team"
- a customer -> "a customer"
- a version -> "after a software upgrade", "in an older release"

RULE 3 - NEVER COPY. Do not reuse sentences or long phrases from the ticket. Write new sentences.

RULE 4 - KEEP THE TECHNICAL FACTS. These are what the researchers need:
- numbers that describe the problem: times, percentages, counts, sizes, priority values
  ("waits of 30 ms", "CPU at 95 percent", "about 70 threads", "nice 0", "after about 2 hours")
- public technology names are allowed and useful: Linux, kernel, TCP, UDP, CFS scheduler, futex, mutex,
  cgroup, ext4, systemd, softirq, OOM killer, Java, Python, and standard tools such as strace, perf, top.

RULE 5 - DO NOT INVENT. Use only what the ticket says. If the ticket does not state something, write
"not stated". Do not guess a root cause.

EXAMPLE OF THE REWRITING (an invented ticket, not the one below):
  Ticket text: "Bob from the Lyon lab saw the QX7 blade lose frames. ifmgr_poll was stuck 40 ms behind 55
  threads of statsd_agent on cpu 3."
  Good: "A frame-processing thread on a line card waited up to 40 ms for a CPU because about 55 threads of
  a statistics daemon ran on the same core."
  Bad: "ifmgr_poll on the QX7 blade waited behind statsd_agent."   (it keeps three names)

THE FIELDS:
- is_problem: true only if the ticket describes a performance or reliability problem of running software
  (slow, late, hang, crash, restart, drops, leak, exhaustion). Requests, releases, builds, documentation,
  test setup and feature work are false.
- problem_kind, layer, host_type: pick the closest value from the list.
- symptom: what was observed, 1-2 sentences.
- root_cause: the cause, 1-2 sentences, or "not stated".
- mechanism: how the cause produced the symptom at the operating-system or application level, 1-3 sentences,
  or "not stated".
- trigger: the load, configuration or event under which it appears, or "not stated".
- os_signals: what an operating-system-level observer could measure (a thread waiting for a CPU, a long
  system call, a thread blocked on a lock, page faults, interrupt load, retransmissions, error return
  codes), or "not stated".
- how_diagnosed: the kind of tools or data the engineers used, or "not stated".
- fix: what fixed it, in generic words, or "not stated".
- reproduce_idea: one sentence on how this could be reproduced on a generic Linux machine, or "not possible".
- kernel_trace_visible: would a Linux kernel trace (scheduling, system calls, interrupts, block and network
  events) show the cause? yes / no / unsure.
- root_cause_confirmed: true only if the ticket says the cause was verified or the fix worked.
- confidence: how sure you are that the record is correct.
If is_problem is false, set problem_kind to "not_a_problem" and every text field to "n/a".

BEFORE YOU ANSWER, CHECK YOUR RECORD: read each field again. If it contains any name from RULE 1, or any
word with a capital letter, digit or underscore inside it that is not a public technology name, replace
it with its role. Then output only the JSON object.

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


def ticket_text(t):
    m = t.get("metadata") or t
    desc = str(m.get("description") or "")
    com = str(m.get("comments_body") or "")
    head = "SUMMARY: %s\nTYPE: %s  PRIORITY: %s  RESOLUTION: %s\nDESCRIPTION:\n" % (
        m.get("summary") or "", m.get("issue_type") or "", m.get("priority") or "", m.get("resolution") or "")
    room = MAX_CHARS - len(head)
    d = desc[: room // 2]
    c = com[-(room - len(d)):] if com else ""  # the end of the comments holds the resolution
    return head + d + "\nCOMMENTS (latest last):\n" + c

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
    ("hex id", re.compile(r"\b0x[0-9a-f]{6,}\b|\b[0-9a-f]{12,}\b", re.I)),
    ("path", re.compile(r"(?<![\w.])(?:/[\w.-]+){2,}")),
    ("date", re.compile(r"\b(?:19|20)\d\d[-/]\d{1,2}[-/]\d{1,2}\b")),
]
SAFE_PATH = re.compile(r"^/(proc|sys|dev)(/|$)")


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


# Public technology words that may appear in a shared record. Anything else that looks like a name and
# also appears in the ticket is blocked (this replaces a hand-written deny list).
PUBLIC = set("""linux unix posix kernel cpu cpus tcp udp ip ipv4 ipv6 icmp dns http https tls ssl ssh nfs ram rom cli api
gc jvm cfs rt fifo rr numa smp smt mtu ack syn fin rst arp bgp ospf mpls vlan lag fpga asic dsp nic phy mac snmp crc ecc
dma usb ssd hdd raid os vm pid tid fd id io irq irqs oom rss qos sdk rpc ipc db sql ci json xml yaml i2c spi uart pci
pcie nvme sata mmc emmc flash ntp ptp lldp stp sctp grpc rest java python go golang rust node nodejs perl bash shell
systemd journald syslog cron docker kubernetes cgroup cgroups ext4 ext3 xfs btrfs tmpfs jffs2 ubifs futex mutex
semaphore spinlock rcu softirq hardirq ksoftirqd kworker kswapd strace ltrace perf ftrace lttng ebpf bpf gdb valgrind
top htop vmstat iostat mpstat dmesg tcpdump wireshark netstat sar ps free malloc mmap brk fsync fork exec clone epoll
select poll sigkill sigterm sigsegv enomem enospc emfile eagain etimedout econnrefused epipe x86 x86_64 arm arm64
aarch64 mips powerpc risc lru fifo tlb mmu dram ddr sram bios uefi watchdog ethernet wifi lan wan vpn nat acl ospf
gpu led eeprom tcam sfp qsfp optical dwdm otn sonet sdh serdes pll adc dac pwm gpio jtag mib yang netconf
restconf telnet ftp sftp tftp scp ok no yes not stated possible n a
ns us ms sec min hz khz mhz ghz kb mb gb tb kib mib gib kbps mbps gbps pps iops""".split())
UNIT = re.compile(r"^\d+(?:\.\d+)?(?:ns|us|ms|s|sec|min|h|hz|khz|mhz|ghz|b|kb|mb|gb|tb|kib|mib|gib|kbps|mbps|gbps|x|k|m|g|th|st|nd|rd)$",
                  re.I)


def name_like(record_text, source_text):
    """Words in the record that look like internal names: odd shape, or a capitalised word taken from the ticket."""
    src = set(re.findall(r"[A-Za-z0-9_]+", source_text))
    bad = []
    record_text = re.sub(r"/(?:proc|sys|dev)(?:/[\w.-]+)*", " ", record_text)  # public kernel paths are fine
    for sent in re.split(r"(?<=[.!?;:])\s+", record_text):
        for i, w in enumerate(re.findall(r"[A-Za-z0-9_]+", sent)):
            lw = w.lower()
            if lw in PUBLIC or UNIT.match(w) or w.isdigit():
                continue
            odd = ("_" in w or (re.search(r"[A-Za-z]", w) and re.search(r"\d", w))        # snake_case, letters+digits
                   or re.search(r"[a-z][A-Z]", w))                                         # camelCase
            carried = w in src and (w.isupper() and len(w) >= 2 or (w[0].isupper() and i > 0))  # ACRONYM or Name
            if odd or carried:
                bad.append(w)
    return bad


def leak_reasons(record_text, source_text, terms):
    """Return the list of reasons this record must not be shared (empty = clean)."""
    why = []
    names = name_like(record_text, source_text)
    if names:
        why.append("looks like an internal name: " + ", ".join(sorted(set(names))[:5]))
    low = record_text.lower()
    for term in terms:
        if re.search(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)", low):
            why.append("term from ticket fields or deny list")
            break
    for name, rx in PATTERNS:
        for mt in rx.finditer(record_text):
            if name == "ticket id" and mt.group(1) in SAFE_KEY_PREFIX:
                continue
            if name == "path" and SAFE_PATH.match(mt.group(0)):
                continue
            why.append(name)
            break
    words = lambda s: re.findall(r"[a-z0-9_]+", s.lower())
    sw = words(source_text)
    grams = {tuple(sw[i:i + NGRAM]) for i in range(len(sw) - NGRAM + 1)}
    rw = words(record_text)
    if any(tuple(rw[i:i + NGRAM]) in grams for i in range(len(rw) - NGRAM + 1)):
        why.append("%d words copied from the ticket" % NGRAM)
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


def ask_model(base, model, text, timeout, retries=3, reasoning=True):
    body = {"model": model, "temperature": 0, "max_tokens": 2000,
            "messages": [{"role": "user", "content": PROMPT.replace("{TICKET}", text)}],
            "response_format": {"type": "json_schema",
                                "json_schema": {"name": "ticket_record", "strict": True, "schema": SCHEMA}}}
    if not reasoning:
        body["reasoning_effort"] = "none"  # about 2x faster, but drops details (measured)
    last = None
    for attempt in range(retries):
        try:
            out = http_json(base + "/chat/completions", body, timeout)["choices"][0]["message"]["content"] or ""
            out = re.sub(r"<think>.*?</think>", "", out, flags=re.S)
            rec = json.loads(out[out.index("{"): out.rindex("}") + 1])
            return validate(rec)
        except urllib.error.HTTPError as e:
            last = "HTTP %s" % e.code
            if e.code == 400 and "response_format" in body:  # server without json_schema support
                del body["response_format"]
                continue
        except Exception as e:  # timeout, bad JSON, bad record
            last = "%s: %s" % (type(e).__name__, str(e)[:120])
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(last)


def validate(rec):
    out = {}
    for k, spec in SCHEMA["properties"].items():
        v = rec.get(k)
        if spec["type"] == "boolean":
            if not isinstance(v, bool):
                raise ValueError("field %s is not true/false" % k)
        elif "enum" in spec:
            if v not in spec["enum"]:
                raise ValueError("field %s has a value outside its list" % k)
        else:
            if not isinstance(v, str):
                raise ValueError("field %s is not text" % k)
            v = " ".join(v.split())[:600]
        out[k] = v
    return out

# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tickets", nargs="?", help="path to the ticket JSON file (stays on this machine)")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
    ap.add_argument("--base-url", default="http://localhost:1235/v1", help="LM Studio server")
    ap.add_argument("--model", default="", help="model id; default: the first model the server lists")
    ap.add_argument("--deny-file", help="words/phrases that must never appear in a shared record, one per line")
    ap.add_argument("--limit", type=int, default=0, help="stop after this many tickets sent to the model")
    ap.add_argument("--no-prefilter", action="store_true", help="send every ticket to the model")
    ap.add_argument("--dry-run", action="store_true", help="parse and prefilter only; no model call")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--no-reasoning", action="store_true",
                    help="turn the model's thinking off: about 2x faster, less detail in the records")
    ap.add_argument("--workers", type=int, default=2,
                    help="tickets sent to the model at the same time; keep it <= the model's parallel setting")
    ap.add_argument("--allow-remote", action="store_true", help="allow a non-local server (e.g. an ssh tunnel)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.tickets:
        ap.error("give the ticket file path")
    if not is_local(a.base_url) and not a.allow_remote:
        sys.exit("Refusing %s: ticket text may only go to a model on this machine." % a.base_url)

    deny = set()
    if a.deny_file:
        deny = {l.strip() for l in open(a.deny_file, encoding="utf-8") if len(l.strip()) >= 3}
    else:
        print("WARNING: no --deny-file. Add one with the company, product and card names.", file=sys.stderr)

    os.makedirs(a.out, exist_ok=True)
    p_map = os.path.join(a.out, "id_map_local.tsv")
    done, next_id = {}, 1
    if os.path.exists(p_map):
        for line in open(p_map, encoding="utf-8"):
            rid, tid, status = (line.rstrip("\n").split("\t") + ["", ""])[:3]
            done[tid] = status
            if rid.startswith("R-"):
                next_id = max(next_id, int(rid[2:]) + 1)

    model = a.model
    if not a.dry_run and not model:
        try:
            model = http_json(a.base_url + "/models", timeout=15)["data"][0]["id"]
        except Exception as e:
            sys.exit("Cannot reach the local model server at %s (%s). Start the LM Studio server, load a "
                     "model with GPU offload at maximum, and try again." % (a.base_url, e))
    if model:
        print("model: %s" % model, file=sys.stderr)

    c = collections.Counter()
    sent, work = 0, []
    f_map = open(p_map, "a", encoding="utf-8")
    f_ok = open(os.path.join(a.out, "records_shareable.jsonl"), "a", encoding="utf-8")
    f_q = open(os.path.join(a.out, "quarantine_local.jsonl"), "a", encoding="utf-8")
    t0 = time.time()
    for n, t in enumerate(read_tickets(a.tickets), 1):
        c["tickets"] += 1
        tid = str(t.get("jira_id") or t.get("key") or "row-%d" % n)
        text = ticket_text(t)
        if not a.no_prefilter and not KEYWORDS.search(text):
            c["dropped by prefilter"] += 1
            continue
        c["kept by prefilter"] += 1
        if a.dry_run:
            continue
        if tid in done:
            c["already done: " + done[tid]] += 1
            continue
        if a.limit and len(work) >= a.limit:
            break
        work.append(("R-%05d" % next_id, tid, t, text))
        next_id += 1

    def call(item):
        try:
            return ask_model(a.base_url, model, item[3], a.timeout, reasoning=not a.no_reasoning)
        except RuntimeError as e:
            return e

    with concurrent.futures.ThreadPoolExecutor(max(1, a.workers)) as ex:
        for (rid, tid, t, text), rec in zip(work, ex.map(call, work)):
            sent += 1
            if isinstance(rec, RuntimeError):
                status = "model_error"
                print("%s: model error (%s)" % (rid, rec), file=sys.stderr)
            elif not rec["is_problem"]:
                status = "not_a_problem"
            else:
                why = leak_reasons(" ".join(str(rec[f]) for f in TEXT_FIELDS), text, sensitive_terms(t) | deny)
                rec = dict(id=rid, **rec)
                if why:
                    status = "quarantined"
                    f_q.write(json.dumps(dict(rec, leak_reasons=why), ensure_ascii=False) + "\n")
                    f_q.flush()
                else:
                    status = "shared"
                    c["layer: " + rec["layer"]] += 1
                    f_ok.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    f_ok.flush()
            c[status] += 1
            f_map.write("%s\t%s\t%s\n" % (rid, tid, status))
            f_map.flush()
            if sent % 10 == 0:
                el = time.time() - t0
                print("%d of %d done, %.1f s per ticket, about %.0f min left" %
                      (sent, len(work), el / sent, el / sent * (len(work) - sent) / 60), file=sys.stderr)

    if not a.dry_run:
        json.dump(dict(sorted(c.items())), open(os.path.join(a.out, "summary_shareable.json"), "w"), indent=1)
    for k, v in sorted(c.items()):
        print("%6d  %s" % (v, k))
    if not a.dry_run:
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
    src = "the forwarding thread on the falcon board waits behind sixty other threads of equal priority every time"
    ok = lambda s: leak_reasons(s, src, terms | {"Acme"})
    assert ok("A latency-sensitive thread waits up to 30 ms for a CPU on a line card; see /proc/sched_debug.") == []
    assert ok("Seen in PROJ-123 by an engineer.")          # ticket id + project key
    assert ok("Jane Doering found it.") and ok("The Falcon Core team fixed it.") and ok("An Acme device.")
    assert ok("Host 10.1.2.3 was slow.") and ok("Fixed in 4.2.1.") and ok("See /opt/app/conf/x.ini.")
    assert ok("it waits behind sixty other threads of equal priority every time it wakes")  # copied text
    assert ok("SHA-256 and UTF-8 are fine, CPU at 95%.") == []
    assert ok("The pktfwd_tx thread was late.") and ok("Seen on the ZX900 card.") and ok("The ifMgr daemon hung.")
    src2 = "The Falcon blade and the QOSD daemon lost frames in Lyon"
    assert leak_reasons("A board called Falcon lost frames.", src2, set())      # capitalised word from the ticket
    assert leak_reasons("The QOSD process lost frames.", src2, set())           # acronym from the ticket
    assert leak_reasons("The OOM killer ended a daemon after 2 h; RSS grew 40 MB per hour on ext4. "
                        "A thread waited 30ms at nice 0 on x86_64. TCP retransmissions rose.", src2 + " OOM RSS TCP",
                        set()) == []
    assert is_local("http://localhost:1234/v1") and not is_local("https://api.example.com/v1")
    good = dict({f: "n/a" for f in TEXT_FIELDS}, is_problem=False, problem_kind="not_a_problem", layer="other",
                host_type="unknown", kernel_trace_visible="unsure", root_cause_confirmed=False, confidence="low")
    assert validate(good) == good
    try:
        validate(dict(good, layer="made up"))
        raise AssertionError("bad enum accepted")
    except ValueError:
        pass
    assert KEYWORDS.search("CPU usage at 100% then watchdog reboot") and not KEYWORDS.search("set up a new stream")
    print("self-test passed")


if __name__ == "__main__":
    main()
